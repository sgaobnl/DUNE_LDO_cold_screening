#!/usr/bin/env python3

import time
import pickle
import os
from typing import Dict, Any, List

from Keithley_2460_ctl import Keithley2460
from keysight_e36312a_ps import PS_CTL
from agilent_34970a_901a import Agilent34970A
from top_ana import top_ana

# ==========================================================
# Initialization / Shutdown
# ==========================================================

def init_instruments():
    RESOURCE = "USB0::0x05E6::0x2460::04600037::0::INSTR"

    smu = Keithley2460(resource=RESOURCE,
                       current_range=1.5,
                       voltage_limit=3.0)

    ps = PS_CTL()
    dmm = Agilent34970A(slot=1,
                        channels=[1, 2, 3, 4, 5],
                        nplc=10)

    return smu, ps, dmm


def safe_shutdown(smu, ps, dmm):
    try:
        smu.output_off()
    except:
        pass

    try:
        ps.off(channels=[1, 2, 3])
    except:
        pass

    try:
        smu.close()
    except:
        pass

    try:
        dmm.close()
    except:
        pass


# ==========================================================
# Step 2: Prepare SMU
# ==========================================================

def prepare_smu(smu):
    smuc = -0.001
    smu.output_on()
    smu.seti_measv(current=round(smuc,3), delay_s=1.0)
#    time.sleep(1)
    return smuc


# ==========================================================
# Step 3: Configure Power Supply
# ==========================================================

#def configure_ps(ps, ch1v, ch2v, ch3v, smu):
def configure_ps(ps, ch1v, ch2v, ch3v ):

    ps.set_channel(channel=2, voltage=round(ch2v,3), current=1)
    ps.set_channel(channel=1, voltage=round(ch1v,3), current=3)
    ps.set_channel(channel=3, voltage=round(ch3v,3), current=0.5)
    while True:
#        smu.measure_voltage()
        res = ps.measure()
        if (res[0][2] < 0.1) and (res[1][2] < 0.1) and (res[2][2] < 0.1) :
            break
        else:
            time.sleep(0.1)
    ps.on(channels=[1, 2, 3])
#    smu.measure_voltage()
    #print("Final V:", smu.measure_voltage())


# ==========================================================
# Step 4–6: SMU Current Sweep
# ==========================================================

def run_current_sweep(smu, ps, dmm,
                      ch1v_n, ch3v_n,
                      ch1v, ch3v,
                      ch2v,
                      result_d, BRD=(0.1,0.1)):

#with FEMB as load
#    smucs_l = [-0.001, -0.051, -0.101, -0.151, -0.201, -0.251, -0.301, -0.351, -0.401, -0.451, 
#               -0.501, -0.601, -0.701, -0.801,  
#               -0.002,0.051, 0.101, 0.151, 0.201, 0.251, 0.301, 0.351, 0.401, 0.451 ]
#    smucs_s = [-0.001, -0.201, -0.501, -0.801 ]

#no FEMB load
    smucs_l = [-0.001, -0.101, -0.201, -0.301, -0.401, -0.501, -0.601, -0.701, -0.801,  
               -0.901, -1.001, -1.1001,-1.201, -1.301, -1.401, -1.501]
#    smucs_l = [-0.001, -0.201, -0.401, -0.601, -0.801, -1.001, -1.201]
    #smucs_s = [-0.001, -0.501, -0.801, -1.001 ]
    smucs_s = [-0.001, -0.401, -0.601, -0.801 ]

    smuc = -0.001
    smu.seti_measv(current=round(smuc,3), delay_s=1.0)


    smuci = 0
    while True:
        if (round(ch1v,3) == round(3.0, 3)) and (round(ch3v,3) == round(0.825, 3)):
        #if (round(ch3v,3) == round(0.825, 3)):
            smucs = smucs_l
        else:
            smucs = smucs_s

        if smuci == 0:
            smuc = round(smucs[0],3)
            smu.seti_measv(current=round(smucs[0],3), delay_s=1.0)


        ps.set_channel(channel=1, voltage=round(ch1v,3), current=3)
        time.sleep(0.5)
        # Step 4
        data = dmm.read()

        # Step 5: update ch1v (interpreted as subtracting DMM ch102)
        dmm_val = data.get(102, 0.0)
        if (ch1v - dmm_val) < 0.5:
            ch1v_local = ch1v +ch1v - dmm_val
        else:
            ch1v_local = ch1v 
        
        ps.set_channel(channel=1, voltage=round(ch1v_local,3), current=3)

        #if smucs == smucs_s:
        #    time.sleep(3.0)
        #else:
        time.sleep(1.0)

        # Measurements
        psmeas = ps.measure()
        smu_v = smu.measure_voltage()
        dmmdata = dmm.read()

        # Store data
        record = {
            "timestamp": time.time(),
            "ch1v_index": ch1v_n,
            "ch3v_index": ch3v_n,
            "ch1v_set": ch1v,
            "ch1v_set_comp": ch1v_local,
            "ch3v_set": ch3v,
            "smu_current_set": smuc,
            "smu_voltage": smu_v,
            "ps_measure": psmeas,
            "dmm_data": dmmdata,
        }
        print (f'Vin={dmmdata[102]:.3f}v, PS_Cin ={psmeas[0][3]}A, Dmm_Cin={dmmdata[101]/abs(BRD[0]):.3f}A, DAC = {ch3v:.3f}v, LDOout={dmmdata[103]:.3f}v, smu_cur={smuc:.3f}A, dmm_cur={dmmdata[104]/abs(BRD[1]):.3f}A,')

        result_d.append(record)

        # Step 6
        #smuc -= 0.1
        smuci = smuci + 1

        if smuci < len(smucs): 
            smuc = smucs[smuci]
            smu.seti_measv(current=round(smuc,3), delay_s=1.0)
#            if round(smuc,3) == round(-0.002,3) and  (round(ch1v,3) == round(3.0, 3)) and (round(ch3v,3) == round(0.825, 3)):
#                ps.set_channel(channel=2, voltage=round(0,3), current=1)
#                ps.set_channel(channel=1, voltage=round(0,3), current=3)
#                ps.set_channel(channel=3, voltage=round(0,3), current=0.5)
#                ps.off(channels=[1, 2, 3])
#                time.sleep(3)
#                configure_ps(ps, ch1v, ch2v, ch3v,smu)
#            continue
        else:
            smuc = -0.001
            smu.seti_measv(current=round(smuc,3), delay_s=1.0)

            ps.set_channel(channel=2, voltage=round(0,3), current=1)
            ps.set_channel(channel=1, voltage=round(0,3), current=3)
            ps.set_channel(channel=3, voltage=round(0,3), current=0.5)
            ps.off(channels=[1, 2, 3])
            break


# ==========================================================
# Main Control Flow (Implements Step 7 EXACTLY)
# ==========================================================

def run_sequence_RT():

    ch1vs = [3.5]
    ch3vs = [0.825] #output 0.8, 1.1, 1.2, 2.0, 2.3, 2.5V

    smu, ps, dmm = init_instruments()
    try:
        smu.output_off()
        ps.off(channels=[1, 2, 3])

        prepare_smu(smu)
        
        ch1v_n = 0
        ch3v_n = 0

        ch1v = ch1vs[ch1v_n]
        ch2v = 4.8
        ch3v = ch3vs[ch3v_n]

        configure_ps(ps, ch1v, ch2v, ch3v)

        smuc = -0.101
        seti, measv = smu.seti_measv(current=round(smuc,3), delay_s=1.0)

        print (measv)
        if (measv >= 2) and (measv <= 2.5):
            print ('LDO output voltage at RT is in range')
        else:
            pass
            raise ValueError("Error: LDO output voltage at RT is out of range")

    except ValueError as e:
        print (e)
        safe_shutdown(smu, ps, dmm)
        yorn = input ("Exit!(Y/N): ")
        if 'y' in yorn or 'Y' in yorn:
            exit()
        else:
            pass
    finally:
        # Step 8
        safe_shutdown(smu, ps, dmm)



def run_sequence(BRD=(0.1,0.1), fp = './'):

    if 'DUT0001' in fp:
        #while True:
        #    print ("New test board? Please perform sensing R calibration run, please remove FEMB from SMU (orange banana plug)")
        #    yorn = input ("Is the orange banana plug removed? (Y/N)? : ")
        #    if 'y' in yorn or 'Y' in yorn:
        #        cfm = input ("type in 'confirm' : ")
        #        if 'confirm' in cfm:
        #            break
        ch1vs = [3.5,]
        ch3vs = [0.825] #0.843 --> 2.27V at cold
    else:
        ch1vs = [4, 3, 3.5,   2.6]
        ch3vs = [0.825, 1.27, 1.157, 0.928]
        #ch3vs = [0.825, 1.27, 0.928, 0.786]
    #ch3vs = [0.825, 1.27, 1.157, 0.928, 0.786]
    #ch3vs = [0.825, 1.27, 1.157, 0.928, 0.786]

    result_d: List[Dict[str, Any]] = []

    smu, ps, dmm = init_instruments()

    try:
        # Step 1
        smu.output_off()
        ps.off(channels=[1, 2, 3])

        # Step 2
        prepare_smu(smu)
        

        # ==========================================
        # Step 7 index-controlled loop
        # ==========================================
        ch1v_n = 0
        ch3v_n = 0

        while True:
            smu.output_off()
            time.sleep(2)
            prepare_smu(smu)

            # Step 3
            ch1v = ch1vs[ch1v_n]
            ch2v = 4.8
            ch3v = ch3vs[ch3v_n]

            configure_ps(ps, ch1v, ch2v, ch3v)
            #print("Final V:", smu.measure_voltage())

            # Step 4–6
            run_current_sweep(smu, ps, dmm,
                              ch1v_n, ch3v_n,
                              ch1v, ch3v,
                              ch2v,
                              result_d, BRD=BRD)

            # ======================================
            # Step 7 (CORRECTED AS REQUESTED)
            # ======================================
            ch3v_n = ch3v_n + 1

            if ch3v_n >= len(ch3vs):
                ch3v_n = 0
                ch1v_n = ch1v_n + 1

                if ch1v_n >= len(ch1vs):
                    break   # Jump to Step 8

                else:
                    continue   # Jump to Step 3
            else:
                continue       # Jump to Step 3

    finally:
        # Step 8
        safe_shutdown(smu, ps, dmm)
        with open(fp , "wb") as f:
            pickle.dump(result_d, f)

        if 'DUT0001' in fp:
            for result in result_d:
                if abs(result['smu_current_set']) > 0.6: #1A output 
                    rsin = abs(round(result['dmm_data'][101]/result['smu_current_set'], 3))
                    rsout = abs(round(result['dmm_data'][104]/result['smu_current_set'],3))
                    break
            fbrdinfo = './brds.info'
            with open(fbrdinfo, "rb") as f:
                BRDS = pickle.load(f)    
            pos = fp.find("_DUT0001")
            BRDS[fp[pos-4:pos]] = (rsin, rsout)
            with open(fbrdinfo , "wb") as f:
                pickle.dump(BRDS, f)

            print ("Calibration is one. Please rerun python top.py!")
            exit()
            #while True:
            #    print ("please reconnect FEMB to SMU (orange banana plug)")
            #    yorn = input ("Is the orange banana plug inserted? (Y/N)? : ")
            #    if 'y' in yorn or 'Y' in yorn:
            #        cfm = input ("type in 'confirm' : ")
            #        if 'confirm' in cfm:
            #            print ("Please rerun python top.py!")
            #            break

    #return result_d

    print("Data collection is done.")


# ==========================================================
# Entry
# ==========================================================

if __name__ == "__main__":
    root = './'
    fbrdinfo = './brds.info'
#    BRDS = {'BRD1': (0.0959, 0.0957) }
#    with open(fbrdinfo , "wb") as f:
#        pickle.dump(BRDS, f)
#    exit()

    #bn = input ('Please input batch number printed on the chip e.g. TI148 : ') 
    #bn = "TI328"
    #bn = "TI278"
    bn = "TI368"
    print (f"Regulator Batch: {bn}")
    bn = bn.replace(" ", "")
    fp = root + "/"+ bn + "/"

    if not os.path.exists(fp):
        os.makedirs(fp)

    for r, ds, fs in os.walk(fp):
        break

    with open(fbrdinfo, "rb") as f:
        BRDS = pickle.load(f)    

    brdno = int(input ('Please input Test Board Number (1-10): ') )
    if brdno > 10 or brdno < 0:
        exit()
    else:
        brdkey = f'BRD{brdno}'
        if brdkey in BRDS.keys():
            BRD = BRDS[brdkey]
        else:
            BRD = (0.1, 0.1)


    dutno = 1
    while True:
        if f'BRD{brdno}_DUT{dutno:04d}.pkl' not in fs:
            fn = fp + "/" + f'BRD{brdno}_DUT{dutno:04d}.pkl'
            print (fn)
            break
        else:
            dutno += 1

#    run_sequence_RT()

    print ('please submerge DUT under LN2')
    while True:
        print ('please submerge DUT under LN2')
        y = input ("please input 'c' and click 'Enter' key to continue cold test: ")
        if 'c' in y or 'C' in y:
            time.sleep(20)
            break

    run_sequence(BRD=BRD, fp = fn)

    print (fn)
    if top_ana(fp= fn):
        print ("Please put the chip into good tray after warm-up!")
    else:
        print ("Please put the chip into bad tray after warm-up!")
        print ("Please mark the bad chip!")

    print ("Please restart the scrpt for the next chip...")


