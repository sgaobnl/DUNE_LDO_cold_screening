#!/usr/bin/env python3

import time
import pickle
import os
from typing import Dict, Any, List

from Keithley_2460_ctl import Keithley2460
from keysight_e36312a_ps import PS_CTL
from agilent_34970a_901a import Agilent34970A


# ==========================================================
# Initialization / Shutdown
# ==========================================================

def init_instruments():
    RESOURCE = "USB0::0x05E6::0x2460::04600037::0::INSTR"

    smu = Keithley2460(resource=RESOURCE,
                       current_range=1.5,
                       voltage_limit=5.0)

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
    time.sleep(1)
    return smuc


# ==========================================================
# Step 3: Configure Power Supply
# ==========================================================

def configure_ps(ps, ch1v, ch2v, ch3v, smu):
    ps.set_channel(channel=2, voltage=round(ch2v,3), current=1)
    ps.set_channel(channel=1, voltage=round(ch1v,3), current=3)
    ps.set_channel(channel=3, voltage=round(ch3v,3), current=0.5)
    while True:
        smu.measure_voltage()
        res = ps.measure()
        if (res[0][2] < 0.1) and (res[1][2] < 0.1) and (res[2][2] < 0.1) :
            break
        else:
            time.sleep(0.1)
    ps.on(channels=[1, 2, 3])
    smu.measure_voltage()
    #print("Final V:", smu.measure_voltage())


# ==========================================================
# Step 4–6: SMU Current Sweep
# ==========================================================

def run_current_sweep(smu, ps, dmm,
                      ch1v_n, ch3v_n,
                      ch1v, ch3v,
                      result_d, SMU_Range=1.6):

    smuc = -0.001
    smu.seti_measv(current=round(smuc,3), delay_s=1.0)

    while True:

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
        print (f'set = {ch3v}v, output={dmmdata[103]}v, current={smuc}A')

        result_d.append(record)

        # Step 6
        smuc -= 0.1

        if abs(smuc) < SMU_Range: 
            smu.seti_measv(current=round(smuc,3), delay_s=1.0)
            continue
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
    ch3vs = [0.843] #output 0.8, 1.1, 1.2, 2.0, 2.3, 2.5V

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

        configure_ps(ps, ch1v, ch2v, ch3v,smu)

        smuc = -0.101
        seti, measv = smu.seti_measv(current=round(smuc,3), delay_s=1.0)

        print (measv)
        if (measv >= 2) and (measv <= 2.5):
            print ('LDO output voltage at RT is in range')
        else:
            raise ValueError("Error: LDO output voltage at RT is out of range")

    except ValueError as e:
        print (e)
        safe_shutdown(smu, ps, dmm)
        print ("Exit!")
        exit()
    finally:
        # Step 8
        safe_shutdown(smu, ps, dmm)



def run_sequence(fp = './'):

    ####ch1vs = [3.5, 4, 3, 2.6]
    ####ch3vs = [0.843, 1.27, 1.157, 0.928, 0.786]
    #ch1vs = [3.5, 4, 4.5, 3, 2.6]
    ch1vs = [3.5, ]
    ch3vs = [0.843, 1.27, 1.157, 0.928, 0.786]

    #ch1vs = [3.5]
    #ch3vs = [0.843] 
    #ch1vs = [3, 2.5]
    #ch3vs = [0.843, 0.786]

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

            # Step 3
            ch1v = ch1vs[ch1v_n]
            ch2v = 4.8
            ch3v = ch3vs[ch3v_n]

            configure_ps(ps, ch1v, ch2v, ch3v,smu)
            #print("Final V:", smu.measure_voltage())

            # Step 4–6
            run_current_sweep(smu, ps, dmm,
                              ch1v_n, ch3v_n,
                              ch1v, ch3v,
                              result_d, SMU_Range=1.6)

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

    print("Done.")


# ==========================================================
# Entry
# ==========================================================

if __name__ == "__main__":

    root = './'
    bn = input ('Please input batch number printed on the chip e.g. TI148 : ') 
    bn = bn.replace(" ", "")

    fp = root + "/"+ bn + "/"

    if not os.path.exists(fp):
        os.makedirs(fp)

    for r, ds, fs in os.walk(fp):
        break

    dutno = 1
    while True:
        if f'DUT{dutno:04d}.pkl' not in fs:
            fn = fp + "/" + f'DUT{dutno:04d}.pkl'
            print (fn)
            break
        else:
            dutno += 1

    run_sequence_RT()

    print ('please submerge DUT under LN2')
    while True:
        print ('please submerge DUT under LN2')
        y = input ("please input 'c' and click 'Enter' key to continue cold test: ")
        if 'c' in y or 'C' in y:
            break

    run_sequence(fp = fn)
