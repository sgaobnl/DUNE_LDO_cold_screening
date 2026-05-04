#!/usr/bin/env python3
import pickle

#

def top_ana(fp):
    fbrdinfo = './brds.info'
    with open(fbrdinfo, "rb") as f:
        BRDS = pickle.load(f)    
    brdpos = fp.find("/BRD")
    brdkey = fp[brdpos+1:brdpos+5]
    if brdkey in BRDS.keys():
        BRD = BRDS[brdkey]
    else:
        BRD = (0.096, 0.096)
    
    with open(fp, "rb") as f:
        data = pickle.load(f)
    
    ch1v_sets = []
    ch3v_sets = []
    for od in data:
        if od['ch1v_set'] not in ch1v_sets:
            ch1v_sets.append(od['ch1v_set'])
        if od['ch3v_set'] not in ch3v_sets:
            ch3v_sets.append(od['ch3v_set'])
    datad = {}
    for ch1v_set in ch1v_sets:
        for ch3v_set in ch3v_sets:
            newkey = f'In={ch1v_set}V, DAC={ch3v_set}V'
            datad[newkey ] = []
            for od in data:
                if (od['ch1v_set'] ==ch1v_set)  and (od['ch3v_set'] == ch3v_set):
                    print (od['ps_measure'])
                    datad[newkey].append((abs(od['dmm_data'][104]/BRD[1]), od['dmm_data'][103]) )#, od['dmm_data'][104], od['ps_measure'][0][3] ))
    
    import matplotlib.pyplot as plt
    fig = plt.figure(figsize=(16,6))
    pass_flg =  True
    for key in datad.keys():
        sorteddata = sorted(datad[key])
        x = [row[0] for row in sorteddata]
        y = [row[1] for row in sorteddata]
        if 'In=4.5V' in key: continue
        #if 'In=3V' not in key: continue
        #if not (('0.8' not in key) ^ ('0.9' not in key) ): continue
        #if ('0.8' not in key)  : continue

        if 'In=4V' in key:   color = 'C1'
        elif 'In=3V' in key:   color = 'C2'
        elif 'In=2.6V' in key: color = 'C3'
        elif 'In=2.5V' in key: color = 'C5'
        elif 'In=4.5V' in key:   color = 'C4'
        elif 'In=3.5V' in key: color = 'C0'
        else:
            color = 'C8'
    
        if '0.825V' in key: marker = 'o'
        elif '1.18V' in key:  marker = '<'
        elif '1.27V' in key:  marker = 'x'
        elif '1.157V' in key: marker = 'd'
        elif '0.928V' in key: marker = 's'
        elif '0.786V' in key: marker = '*'
        else: marker = '.'
    
        plt.plot(x, y, marker=marker, color=color, label=key)
    
        if ('3V' in key) and ('0.825V' in key):
            for (a,b) in sorteddata:
                if a <= 0.6 :
                    if (b < 2.3) or (b > 2.4): 
                        pass_flg = False
        elif ('0.825V' in key) and ('2.6V' not in key) :
            for (a,b) in sorteddata:
                if a <= 0.6 :
                    if (b < 2.20) or (b > 2.40): 
                        pass_flg = False
        elif ('0.825V' in key) and ('2.6V' in key) :
            for (a,b) in sorteddata:
                if a <= 0.8 :
                    if (b < 2.20) or (b > 2.40): 
                        pass_flg = False
    
        elif ('1.27V' in key):
            for (a,b) in sorteddata:
                if a <= 0.6 :
                    if (b < 0.72) or (b > 0.82): 
                        pass_flg = False
        elif ('1.157V' in key):
            for (a,b) in sorteddata:
                if a <= 0.6 :
                    if (b < 1.12) or (b > 1.22): 
                        pass_flg = False
        elif ('1.157V' in key):
            for (a,b) in sorteddata:
                if a <= 0.7 :
                    if (b < 1.90) or (b > 2.00): 
                        pass_flg = False
    
    
#    if pass_flg:
#        plt.title(fp + " : PASS")
#        print (fp + " : PASS")
#    else:
#        plt.title(fp + " : FAIL")
#        print (fp + " : FAIL")
    plt.title(fp )
    plt.xlim((-0.1, 1.7))
    plt.ylim((0, 2.5))
    plt.legend()
    plt.xlabel("Load Current / A")
    plt.ylabel("LDO output / V")
    plt.grid(True)
    plt.tight_layout()
#    plt.show()
    plt.savefig('''./ldo.png''')

    return pass_flg

if __name__ == "__main__":
    fp = "./TI328/BRD2_DUT0007.pkl" #*
    fp = "./TI328/BRD1_DUT0014.pkl" #*
    fp = "./TI328/BRD1_DUT0016.pkl" #*
    fp = "./TI328/BRD1_DUT0015.pkl" #*
    fp = "./TI328/BRD2_DUT0014.pkl" #*
    fp = "./TI328/BRD1_DUT0017.pkl" #*
    fp = "./TI328/BRD1_DUT0015.pkl" #*
    fp = "./TI328/BRD2_DUT0015.pkl" #*
    fp = "./TI328/BRD2_DUT0016.pkl" #*
    fp = "./TI328/BRD2_DUT0018.pkl" #*
    fp = "./TI328/BRD1_DUT0014.pkl" #*
    fp = "./TI328/BRD1_DUT0019.pkl" #*
    fp = "./TI328/BRD1_DUT0018.pkl" #*
    fp = "./TI328/BRD1_DUT0020.pkl" #*
    fp = "./TI328/BRD1_DUT0022.pkl" #*
    fp = "./TI328/BRD1_DUT0023.pkl" #*
    fp = "./TI328/BRD1_DUT0021.pkl" #*
    fp = "./TI328/BRD1_DUT0020.pkl" #*
    fp = "./TI328/BRD2_DUT0020.pkl" #*
    fp = "./TI328/BRD1_DUT0024.pkl" #*
    fp = "./TI328/BRD1_DUT0025.pkl" #*
    fp = "./TI328/BRD1_DUT0026.pkl" #*
    fp = "./TI328/BRD2_DUT0022.pkl" #*
    fp = "./TI328/BRD2_DUT0023.pkl" #*
    fp = "./TI328/BRD1_DUT0008.pkl" #*
    fp = "./TI328/BRD2_DUT0024.pkl" #*
    fp = "./TI328/BRD2_DUT0025.pkl" #*
    fp = "./TI328/BRD2_DUT0026.pkl" #*
    fp = "./TI328/BRD1_DUT0030.pkl" #*
    fp = "./TI328/BRD1_DUT0032.pkl" #*
#    fp = "./TI388/DUT0019.pkl" #*
#    fp = "./TI388/DUT0020.pkl" #*

#fp = "./TI388/DUT0001.pkl"
#fp = "./TI388/DUT0007.pkl"
#fp = "./TI388/DUT0008.pkl"
#fp = "./TI388/DUT0009.pkl"
#fp = "./TI388/DUT0010.pkl"
#fp = "./TI328/BRD2_DUT0003.pkl"
#fp = "./TI388/BRD2_DUT0002.pkl"
#fp = "./TI328/BRD2_DUT0003.pkl"
#fp = "./TI898/BRD2_DUT0002.pkl"
#fp = "./TI148/BRD2_DUT0002.pkl"
#fp = "./TI148/BRD1_DUT0002.pkl"
#fp = "./TI328/BRD1_DUT0002.pkl"
#fp = "./TI328/BRD1_DUT0003.pkl"
#fp = "./TI328/BRD2_DUT0003.pkl"
#fp = "./TI328/BRD1_DUT0002.pkl"
#fp = "./TI328/BRD1_DUT0002.pkl"
#fp = "./TI388/BRD2_DUT0003.pkl"
#fp = "./TI388/BRD1_DUT0003.pkl"
#fp = "./TI328/BRD2_DUT0002.pkl"
#fp = "./TI328/BRD2_DUT0004.pkl"
#fp = "./TI328/BRD1_DUT0004.pkl"
#fp = "./TI328/BRD1_DUT0005.pkl"
#fp = "./TI328/BRD2_DUT0003.pkl"
#fp = "./TI328/BRD1_DUT0005.pkl"
#fp = "./TI328/BRD2_DUT0005.pkl"

    top_ana(fp)
    exit()

    fp = "./TI328/BRD2_DUT0005.pkl"
    fp = "./TI328/BRD2_DUT0009.pkl"
    fp = "./TI328/BRD1_DUT0006.pkl"
    fp = "./TI328/BRD1_DUT0011.pkl"
    fp = "./TI328/BRD2_DUT0010.pkl"
#fp = "./measurement_results.pkl"
    fp = "./TI388/DUT0004.pkl"
    fp = "./TI388/DUT0003.pkl"
    fp = "./TI388/DUT0005.pkl"
    fp = "./TI388/DUT0002.pkl"
    fp = "./TI388/DUT0006.pkl"
    fp = "./TI388/DUT0007.pkl"
    fp = "./TI388/DUT0001.pkl"
    fp = "./TI388/DUT0002.pkl"
#    fp = "./TI388/DUT0003.pkl" #*
#    fp = "./TI388/DUT0004.pkl" #*
#    fp = "./TI388/DUT0005.pkl" #*
    fp = "./TI388/DUT0006.pkl" #*
#    fp = "./TI388/DUT0007.pkl" #*
    fp = "./TI388/DUT0009.pkl" #*
    fp = "./TI388/DUT0010.pkl" #*
    fp = "./TI388/DUT0013.pkl" #*
    fp = "./TI388/DUT0017.pkl" #*
    fp = "./TI388/DUT0019.pkl" #*
    fp = "./TI388/DUT0020.pkl" #*
    fp = "./TI388/DUT0022.pkl" #*
    fp = "./TI388/BRD1_DUT0024.pkl" #*
    fp = "./TI388/DUT0007.pkl" #*
    fp = "./TI388/DUT0006.pkl" #*
    fp = "./TI388/DUT0008.pkl" #*
    fp = "./TI388/BRD1_DUT0002.pkl" #*
    fp = "./TI388/DUT0017.pkl" #*
    fp = "./TI388/DUT0019.pkl" #*
    fp = "./TI388/DUT0020.pkl" #*
    fp = "./TI388/DUT0013.pkl" #*
    fp = "./TI388/DUT0010.pkl" #*
    fp = "./TI388/DUT0011.pkl" #*
    fp = "./TI388/BRD1_DUT0024.pkl" #*
    fp = "./TI388/BRD1_DUT0002.pkl" #*
    fp = "./TI388/BRD2_DUT0002.pkl" #*
    fp = "./TI898/BRD2_DUT0002.pkl" #*
    fp = "./TI388/BRD1_DUT0002.pkl" #*
    fp = "./TI148/BRD1_DUT0002.pkl" #*
    fp = "./TI148/BRD2_DUT0002.pkl" #*
    fp = "./TI328/BRD1_DUT0002.pkl" #*
    fp = "./TI328/BRD1_DUT0004.pkl" #*
    fp = "./TI328/BRD1_DUT0005.pkl" #*
    fp = "./TI328/BRD1_DUT0006.pkl" #*
    fp = "./TI328/BRD1_DUT0007.pkl" #*
    fp = "./TI328/BRD1_DUT0008.pkl" #*
    fp = "./TI328/BRD1_DUT0009.pkl" #*
    fp = "./TI328/BRD1_DUT0010.pkl" #*
    fp = "./TI328/BRD1_DUT0011.pkl" #*
    fp = "./TI328/BRD1_DUT0013.pkl" #*

    fp = "./TI328/BRD2_DUT0002.pkl" #*
    fp = "./TI328/BRD2_DUT0003.pkl" #*
    fp = "./TI328/BRD2_DUT0004.pkl" #*
    fp = "./TI328/BRD2_DUT0005.pkl" #*
    fp = "./TI328/BRD2_DUT0006.pkl" #*
    fp = "./TI328/BRD2_DUT0007.pkl" #*
    fp = "./TI328/BRD2_DUT0008.pkl" #*
    fp = "./TI328/BRD2_DUT0009.pkl" #*
    fp = "./TI328/BRD2_DUT0010.pkl" #*
    fp = "./TI328/BRD2_DUT0011.pkl" #*
    fp = "./TI328/BRD2_DUT0012.pkl" #*
    fp = "./TI388/DUT0017.pkl" #*
    fp = "./TI388/DUT0013.pkl" #*


# {'timestamp': 1772647916.5879452, 'ch1v_index': 3, 'ch3v_index': 0, 'ch1v_set': 3, 'ch1v_set_comp': 3.1650054, 'ch3v_set': 0.843, 'smu_current_set': -1.101, 'smu_voltage': 2.081433, 'ps_measure': [(1, True, 3.165, 1.102), (2, True, 4.798, 0.001), (3, True, 0.843, 0.0)], 'dmm_data': {101: 0.10544983, 102: 3.0000091, 103: 2.2919523, 104: 0.10527973, 105: 4.7910937}}
