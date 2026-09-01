#!/usr/bin/env python3
import pickle
import numpy as np

#fp = "./TI328/BRD2_DUT0003.pkl"
#fp = "./TI328/BRD1_DUT0005.pkl"
#fp = "./TI328/BRD2_DUT0005.pkl"
#

def top_ana(fp='./TI278/results.all'):
    with open(fp, "rb") as f:
        chipds = pickle.load(f)

    import matplotlib.pyplot as plt
    fig = plt.figure(figsize=(8,6))

    chip_num = 0
    fail_oor = []
    meanys = []
    Vin = 3 
    for chipkey in chipds.keys():
        if '_DUT0001' in chipkey:
            continue

        ignore_list = ['BRD3_DUT0004.pkl', 'BRD3_DUT0006.pkl', 'BRD3_DUT0008.pkl', 'BRD3_DUT0020.pkl' ] #, 'BRD1_DUT0011.pkl']

        if chipkey in ignore_list:
            continue


        chip_num += 1
        datad = chipds[chipkey]
        #print (datad.keys())
        #print (datad)
        #continue
        #exit()
        if Vin == 3.5:
            key = 'In=%.1fV, Vfb=0.825V'%Vin
            #key = 'In=3.5V, Vfb=1.27V'
            #key = 'In=3.5V, Vfb=1.157V'
            #key = 'In=3.5V, Vfb=0.928V'

        if Vin == 3:
            key = 'In=3V, Vfb=0.825V'
            #key = 'In=3V, Vfb=1.27V'
            #key = 'In=3V, Vfb=1.157V'
            #key = 'In=3V, Vfb=0.928V'

        if Vin == 4:
            key = 'In=4V, Vfb=0.825V'
            key = 'In=4V, Vfb=1.27V'
            key = 'In=4V, Vfb=1.157V'
            key = 'In=4V, Vfb=0.928V'
        if Vin == 2.6:
            key = 'In=%.1fV, Vfb=0.825V'%Vin
        sorteddata = sorted(datad[key])
        x = [row[0] for row in sorteddata]
        #print (x)
        y = [row[1] for row in sorteddata]    
        if 'In=3V, Vfb=0.825V' in key:
            meany = np.mean(y[1:4])
            xlim = [-0.1,1.7]
        else:
            xlim = [-0.1,1]
            meany = np.mean(y[1])
        meanys.append(meany)
        yp = abs(np.array(y)-meany) > 0.05 #oor: out of range (50mV)
        yp_oor = yp.astype(int)
        if chip_num == 1:
            fail_oor = yp_oor
        else:
            fail_oor += yp_oor
        plt.plot(x, y, marker = '.', label=key)   

    pass_nums = chip_num - fail_oor
    print (pass_nums)

    plt.title ("LDO: Vin = %.1fV, Vout = %.2fV"%(Vin, np.mean(meanys)))
    plt.xlabel("Load Current / A")
    plt.ylabel("LDO output / V")
    plt.xlim(xlim)
    plt.grid(True)
    plt.show()
    fig.savefig( fp[0:-4] +'''%.1f%.2f.png'''%(Vin, np.mean(meanys)))
    plt.close()

    fig = plt.figure(figsize=(8,6))
    plt.plot(x,pass_nums, color='g', marker = 'o', label = 'PASS')
    plt.plot(x,fail_oor,color='r', marker='x', label = 'FAIL')
    for xi, yi in zip(x, pass_nums):
        plt.text(xi, yi, str(yi), fontsize=10, ha='center', va='bottom' )
    for xi, yi in zip(x, fail_oor):
        plt.text(xi, yi, str(yi), fontsize=10, ha='center', va='bottom')
    plt.legend()
    plt.xlabel("Load Current / A")
    plt.xlim(xlim)
    plt.title ("LDO: Vin = %.1fV, Vout = %.2fV \n Acceptance Criteria: <=50mV from the expected output"%(Vin, np.mean(meanys)))
    plt.grid(True)
    plt.ylabel("Chip Number ")
    fig.savefig( fp[0:-4] +'''%.1f%.2f_PASS.png'''%(Vin, np.mean(meanys)))

    plt.show()
    plt.close()

if __name__ == "__main__":
    top_ana()


# {'timestamp': 1772647916.5879452, 'ch1v_index': 3, 'ch3v_index': 0, 'ch1v_set': 3, 'ch1v_set_comp': 3.1650054, 'ch3v_set': 0.843, 'smu_current_set': -1.101, 'smu_voltage': 2.081433, 'ps_measure': [(1, True, 3.165, 1.102), (2, True, 4.798, 0.001), (3, True, 0.843, 0.0)], 'dmm_data': {101: 0.10544983, 102: 3.0000091, 103: 2.2919523, 104: 0.10527973, 105: 4.7910937}}
