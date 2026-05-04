#!/usr/bin/env python3
import pickle
import numpy as np

#fp = "./TI328/BRD2_DUT0003.pkl"
#fp = "./TI328/BRD1_DUT0005.pkl"
#fp = "./TI328/BRD2_DUT0005.pkl"
#

def top_ana(fp='./TI328_1/results.all'):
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
        ignore_list = ['BRD1_DUT0001', 'BRD2_DUT0001', 'BRD2_DUT0011.pkl', 'BRD1_DUT0012.pkl', 'BRD1_DUT0013.pkl', 'BRD2_DUT0010.pkl', 'BRD1_DUT0016.pkl', 'BRD1_DUT0006.pkl', 'BRD2_DUT0014.pkl', 'BRD2_DUT0009.pkl', 'BRD1_DUT0017.pkl', 'BRD2_DUT0016.pkl', 'BRD2_DUT0017.pkl', 'BRD2_DUT0018.pkl', 'BRD1_DUT0014.pkl', 'BRD1_DUT0009.pkl', 'BRD1_DUT0019.pkl', 'BRD1_DUT0020.pkl', 'BRD1_DUT0021.pkl', 'BRD1_DUT0024.pkl',                       'BRD1_DUT0025.pkl', 'BRD1_DUT0026.pkl', 'BRD2_DUT0022.pkl',                       'BRD2_DUT0023.pkl', 'BRD2_DUT0024.pkl', 'BRD2_DUT0025.pkl', 'BRD1_DUT0027.pkl', 'BRD1_DUT0029.pkl', 'BRD2_DUT0026.pkl', 'BRD1_DUT0030.pkl', 'BRD2_DUT0027.pkl', 'BRD1_DUT0031.pkl', 'BRD2_DUT0028.pkl', 'BRD1_DUT0032.pkl']


        if chipkey in ignore_list:
            continue

#        if 'BRD1_DUT0008' in chipkey:
#            continue

        chip_num += 1
        datad = chipds[chipkey]
        #print (datad.keys())
        for key in datad.keys():
            if 'In=3V, Vfb=0.8' in key:
                print (key)
                break
        if Vin == 3:
            key = key

        sorteddata = sorted(datad[key])
        x = [row[0] for row in sorteddata]
        y = [row[1] for row in sorteddata]    
        xlim = [-0.1,1.7]
#        for xi in range(len(x)):
#            if (x[xi] > 0.3) and (y[xi] < 2.2) and (x[xi] < 0.4)  :
#                print (chipkey)
#                exit()
#                break
        if any(yi > 2.5 for yi in y):
            pass
        else:
            plt.plot(x, y, marker = '.', label=key)   

    plt.title ("LDO: Vin = %.1fV, Vout = %.2fV"%(Vin, np.mean(meanys)))
    plt.xlabel("Load Current / A")
    plt.ylabel("LDO output / V")
    plt.xlim(xlim)
    plt.grid(True)
    plt.show()
    fig.savefig( fp[0:-4] +'''%.1f%.2f.png'''%(Vin, np.mean(meanys)))
    plt.close()


if __name__ == "__main__":
    top_ana()


# {'timestamp': 1772647916.5879452, 'ch1v_index': 3, 'ch3v_index': 0, 'ch1v_set': 3, 'ch1v_set_comp': 3.1650054, 'ch3v_set': 0.843, 'smu_current_set': -1.101, 'smu_voltage': 2.081433, 'ps_measure': [(1, True, 3.165, 1.102), (2, True, 4.798, 0.001), (3, True, 0.843, 0.0)], 'dmm_data': {101: 0.10544983, 102: 3.0000091, 103: 2.2919523, 104: 0.10527973, 105: 4.7910937}}
