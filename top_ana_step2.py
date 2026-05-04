#!/usr/bin/env python3
import pickle

#fp = "./TI328/BRD2_DUT0003.pkl"
#fp = "./TI328/BRD1_DUT0005.pkl"
#fp = "./TI328/BRD2_DUT0005.pkl"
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
        BRD = (0.1, 0.1)
    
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
            newkey = f'In={ch1v_set}V, Vfb={ch3v_set}V'
            datad[newkey ] = []
            for od in data:
                if (od['ch1v_set'] ==ch1v_set)  and (od['ch3v_set'] == ch3v_set):
                    datad[newkey].append((abs(od['dmm_data'][104]/BRD[1]), od['dmm_data'][103]) )#, od['dmm_data'][104], od['ps_measure'][0][3] ))
#                    print (newkey, (abs(od['dmm_data'][104]/BRD[1]), od['dmm_data'][103]))
    

    return datad

if __name__ == "__main__":
    import os
    chipds = {}
    for root, dirs, files in os.walk("./TI278/"):
        for fn in files:
            if ('.pkl' in fn) and ('_DUT0001.pkl' not in fn):
                print (fn)
                datad = top_ana(fp= '/'.join([root, fn]))
                chipds[fn] = datad

    fp = 'results.all'
    fp_res= "./TI278/" + fp
    with open(fp_res, "wb") as f:
        pickle.dump(chipds, f)

# {'timestamp': 1772647916.5879452, 'ch1v_index': 3, 'ch3v_index': 0, 'ch1v_set': 3, 'ch1v_set_comp': 3.1650054, 'ch3v_set': 0.843, 'smu_current_set': -1.101, 'smu_voltage': 2.081433, 'ps_measure': [(1, True, 3.165, 1.102), (2, True, 4.798, 0.001), (3, True, 0.843, 0.0)], 'dmm_data': {101: 0.10544983, 102: 3.0000091, 103: 2.2919523, 104: 0.10527973, 105: 4.7910937}}
