import pandas as pd
import numpy as np
import matplotlib
import matplotlib.pyplot as plt
import os
import re
import sys
import csv




def get_charge_per_event(file_path_binary,file_path_triple,output_folder, endtime, number_nucleons):
    ID_first_nucleus = np.arange(0,number_nucleons).tolist()
    ID_second_nucleus = np.arange(number_nucleons, 2*number_nucleons).tolist()
    ID_third_nucleus = np.arange(2*number_nucleons, 3*number_nucleons).tolist()
    event_charges_binary = []
    event_charges_triple_3collidingnuclei = []
    event_charges_triple_2and3collidingnuclei = []
    list_ID_binary = []
    list_ID_triple = []

    current_charge = 0.0
    inside_event = False
    with open(file_path_binary, "r") as f:
        for line in f:

            line = line.strip()
            if not line:
                continue

            parts = line.split()

            # event start/end markers are in comment lines
            if parts[0] == "#":

                if "out" in parts:
                    inside_event = True
                    current_charge = 0.0

                elif "end" in parts:
                    if (inside_event): 
                        if set(ID_first_nucleus).issubset(list_ID_binary) and set(ID_second_nucleus).issubset(list_ID_binary):
                            event_charges_binary.append(0)
                        else:
                            event_charges_binary.append(current_charge)
                    list_ID_binary.clear()
                    current_charge = 0.0
                    inside_event = False

                continue

            # skip if not inside event
            if not inside_event:
                continue

            # regular particle row
            try:
                time = float(parts[0])
                ncoll = int(parts[12])
                ID = int(parts[10])
                charge = int(parts[11])
                if (time == endtime):
                    list_ID_binary.append(ID)                
                    if (ncoll != 0) and (charge != 0):
                        current_charge += 1
            except (ValueError, IndexError):
                continue



    current_charge = 0.0
    inside_event = False
    with open(file_path_triple, "r") as f2:
        for line in f2:

            line = line.strip()
            if not line:
                continue

            parts = line.split()

            # event start/end markers are in comment lines
            if parts[0] == "#":

                if "out" in parts:
                    inside_event = True
                    current_charge = 0.0

                elif "end" in parts:
                    if (inside_event):
                        #I check how many nuclei actually collided
                        collided_nuclei = 3 #assume 3 collided at first, reduce this number based on IDs
                        if set(ID_first_nucleus).issubset(list_ID_triple): 
                            collided_nuclei -= 1
                        if set(ID_second_nucleus).issubset(list_ID_triple): 
                            collided_nuclei -= 1
                        if set(ID_third_nucleus).issubset(list_ID_triple): 
                            collided_nuclei -= 1
                        if collided_nuclei == 3:
                            event_charges_triple_3collidingnuclei.append(current_charge)
                            event_charges_triple_2and3collidingnuclei.append(current_charge)
                        elif collided_nuclei == 2:
                            event_charges_triple_2and3collidingnuclei.append(current_charge)
                            event_charges_triple_3collidingnuclei.append(0)
                        else:
                            event_charges_triple_3collidingnuclei.append(0)
                            event_charges_triple_2and3collidingnuclei.append(0)
                    list_ID_triple.clear()
                    current_charge = 0.0
                    inside_event = False

                continue

            # skip if not inside event
            if not inside_event:
                continue

            # regular particle row
            try:
                time = float(parts[0])
                ncoll = int(parts[12])
                ID = int(parts[10])
                charge = int(parts[11])
                if (time == endtime): 
                    list_ID_triple.append(ID)               
                    if (ncoll != 0) and (charge != 0):
                        current_charge += 1
            except (ValueError, IndexError):
                continue


    match = re.search(r'coll(\d+_\d+)GeV(\d+)Events', file_path_triple)
    energy = match.group(1)
    events = match.group(2)
    output_file = output_folder+"/" + energy + "GeV_Charge_per_event_"+events+"Events.csv"

    os.makedirs(output_folder, exist_ok=True)
    with open(output_file, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['charge_binary', 'charge_triple_2and3collisions', 'charge_triple_3collisions'])
        for binary, triple_2and3, triple_3 in zip(event_charges_binary, event_charges_triple_2and3collidingnuclei, event_charges_triple_3collidingnuclei):
            writer.writerow([binary, triple_2and3, triple_3])


def main():
    endtime = 300    
    number_nucleons = 197
    file_path_triple = "/lustre/hyihp/lvelezal/oscar_after_list/Au3coll62_4GeV50000EventsShiftstandardbrandom_after_list_nopandas/particle_lists.oscar"
    file_path_binary = "/lustre/hyihp/lvelezal/twonucleievents/Au2coll62_4GeV50000Events/particle_lists.oscar"
    output_folder = "/lustre/hyihp/lvelezal/scripts/Multiplicities_files_paper"

    get_charge_per_event(file_path_binary,file_path_triple,output_folder, endtime, number_nucleons)


if __name__ == '__main__':
    main()