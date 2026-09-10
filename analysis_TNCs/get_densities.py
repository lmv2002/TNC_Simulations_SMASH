import pandas as pd
import numpy as np
import matplotlib
import matplotlib.pyplot as plt
import os
import re
import sys
import csv


def calculate_densities(file_path, box_max_lenght_from_origin, volume):
    inside_event = False
    list_times=[]
    list_energy_density=[]
    list_baryon_density=[]
    event_energy_density = 0.0
    event_baryon_density = 0.0

    with open(file_path, "r") as f:
        for line in f:

            line = line.strip()
            if not line:
                continue

            parts = line.split()

            # event start/end markers are in comment lines
            if parts[0] == "#":

                if "in" in parts:
                    inside_event = True
                    event_energy_density = 0.0
                    event_baryon_density = 0.0

                elif "out" in parts:
                    list_times.append(time)
                    list_energy_density.append(event_energy_density/volume)
                    list_baryon_density.append(event_baryon_density/volume)
                    event_energy_density= 0.0
                    event_baryon_density = 0.0
                
                elif "end" in parts:
                    inside_event = False
                    list_times.append(time)
                    list_energy_density.append(event_energy_density/volume)
                    list_baryon_density.append(event_baryon_density/volume)
                    event_energy_density = 0.0
                    event_baryon_density = 0.0
                continue

            # skip if not inside event
            if not inside_event:
                continue

            # regular particle row
            try:
                time = float(parts[0])
                x = float(parts[1])
                y = float(parts[2])
                z = float(parts[3])
                p0 = float(parts[5])
                baryon_number = float(parts[20])
                if (abs(x)<box_max_lenght_from_origin) and (abs(y)<box_max_lenght_from_origin) and (abs(z)<box_max_lenght_from_origin):
                    event_energy_density += p0
                    event_baryon_density += baryon_number
            except (ValueError, IndexError):
                continue
    return list_times, list_energy_density, list_baryon_density

def group_times_and_calculate_errors(list_times, list_energy_density, list_baryon_density, output_file):
    df = pd.DataFrame({'time': list_times, 'energy_density': list_energy_density, 'baryon_density': list_baryon_density})
    df_grouped = df.groupby("time").agg(
        energy_density_mean=("energy_density", "mean"), 
        energy_density_sem=("energy_density", "sem"),
        baryon_density_mean=("baryon_density", "mean"), 
        baryon_density_sem=("baryon_density", "sem")
    ).reset_index()
    df_grouped.to_csv(output_file, sep = ",", index = False, header = True)


def generate_csv_output(file_path_binary,file_path_triple,output_folder, box_max_lenght_from_origin):
    volume = (2*box_max_lenght_from_origin)**3


    list_times_dnc, list_energy_density_dnc, list_baryon_density_dnc = calculate_densities(file_path_binary, box_max_lenght_from_origin, volume)
    list_times_tnc, list_energy_density_tnc, list_baryon_density_tnc = calculate_densities(file_path_triple, box_max_lenght_from_origin, volume)

    
    match = re.search(r'coll(\d+_\d+)GeV(\d+)Events', file_path_triple)
    energy = match.group(1)
    events = match.group(2)
    output_file_dnc = output_folder + energy + "GeV_densities_per_event_"+events+"Events_dnc.csv"
    output_file_tnc = output_folder + energy + "GeV_densities_per_event_"+events+"Events_tnc.csv"

    group_times_and_calculate_errors(list_times_dnc, list_energy_density_dnc, list_baryon_density_dnc, output_file_dnc)
    group_times_and_calculate_errors(list_times_tnc, list_energy_density_tnc, list_baryon_density_tnc, output_file_tnc)



def main():

    file_path_triple = "/lustre/hyihp/lvelezal/oscar_after_list/Au3coll12_04GeV10EventsShiftstandard_after_list/particle_lists.oscar"
    file_path_binary = "/lustre/hyihp/lvelezal/twonucleievents/Au2coll12_04GeV10Events_poster/particle_lists.oscar"
    output_folder = "/lustre/hyihp/lvelezal/scripts/Densities_files_paper/"
    box_max_lenght_from_origin = 1.5

    generate_csv_output(file_path_binary,file_path_triple,output_folder, box_max_lenght_from_origin)




if __name__ == '__main__':
    main()