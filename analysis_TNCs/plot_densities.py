import pandas as pd
import numpy as np
import matplotlib
import matplotlib.pyplot as plt
import os
import re

def info_of_plot(plot_name, output_folder, tnc_filepath,dnc_filepath ,t0_triple,t0_double,tmax):
    os.makedirs(output_folder, exist_ok=True)
    #Create the file path
    file_path = os.path.join(output_folder, "info.txt")
    #Write text to the file
    with open(file_path, "w") as file:
        file.write("Files used for " + plot_name + " \n")
        for input in [tnc_filepath, dnc_filepath]:
            file.write(input + "\n")
        file.write("t0_triple:  " + str(t0_triple) + " \n")
        file.write("t0_double:  " + str(t0_double) + " \n")
        file.write("tmax:  " + str(tmax) + " \n")


def make_plots(tnc_filepath,dnc_filepath, output_folder, title, t0_triple, t0_double, tmax):
    df_tnc = pd.read_csv(tnc_filepath, sep=",")
    df_dnc = pd.read_csv(dnc_filepath, sep=",")

    #first determine the maxima to be used in the plots
    list_maxn = [df_tnc["baryon_density_mean"].max(), df_dnc["baryon_density_mean"].max()]
    ratio_maxn = float(list_maxn[0])/float(list_maxn[1])
    list_maxe = [df_tnc["energy_density_mean"].max(), df_dnc["energy_density_mean"].max()]
    ratio_maxe = float(list_maxe[0])/float(list_maxe[1])
    ymax_ndensity = max(list_maxn)
    ymax_ndensity = ymax_ndensity + (0.25*ymax_ndensity)
    ymax_edensity = max(list_maxe)
    ymax_edensity = ymax_edensity + (0.25*ymax_edensity)
    ymin = 0

    # Shift times to see plots better
    df_tnc["time"] = df_tnc["time"]  + t0_triple
    df_dnc["time"] = df_dnc["time"]  + t0_double



    size_points = 20
    plt.figure(figsize=(30, 20))
    #first plot
    plt.subplot(2,2,1)
    plt.errorbar(df_tnc["time"], df_tnc["baryon_density_mean"], yerr = df_tnc["baryon_density_sem"], ecolor = "red", color = "red", marker = "s", markersize = size_points)

    plt.xlim([0, tmax])
    plt.ylim([ymin, ymax_ndensity])
    plt.ylabel(r"$[\mathrm{fm}^{-3}]$", fontsize = 40)
    plt.xlabel(r"$t-t_{0}$ [fm]", fontsize = 40)
    plt.legend([r"$n_{B,3\mathrm{Au}}$"], fontsize = 60, loc='upper right')
    
    

    plt.xticks(fontsize = 40)
    plt.yticks(fontsize = 40)
    plt.tick_params(top=True, bottom=True, left=True, right=True, direction='in', which='both')
    plt.minorticks_on()

    # Add gridlines between ticks (both major and minor)
    plt.grid(which='major', linestyle='-', linewidth=0.75, alpha=0.7)
    plt.grid(which='minor', linestyle=':', linewidth=0.5, alpha=0.5)

    #second plot
    plt.subplot(2,2,2)
    plt.errorbar(df_dnc["time"], df_dnc["baryon_density_mean"], yerr = df_dnc["baryon_density_sem"], ecolor = "blue", color = "blue", marker = "s", markersize = size_points)

    plt.xlim([0, tmax])
    plt.ylim([ymin, ymax_ndensity])
    plt.ylabel(r"$[\mathrm{fm}^{-3}]$", fontsize = 40)
    plt.xlabel(r"$t-t_{0}$ [fm]", fontsize = 40)
    plt.legend([r"$n_{B,2\mathrm{Au}}$"], fontsize = 60, loc='upper right')

    plt.xticks(fontsize = 40)
    plt.yticks(fontsize = 40)
    plt.tick_params(top=True, bottom=True, left=True, right=True, direction='in', which='both')
    plt.minorticks_on()

    # Add gridlines between ticks (both major and minor)
    plt.grid(which='major', linestyle='-', linewidth=0.75, alpha=0.7)
    plt.grid(which='minor', linestyle=':', linewidth=0.5, alpha=0.5)

    #third plot
    plt.subplot(2,2,3)
    plt.errorbar(df_tnc["time"], df_tnc["energy_density_mean"], yerr = df_tnc["energy_density_sem"], ecolor = "green", color = "green", marker = "o", markersize = size_points)

    plt.xlim([0, tmax])
    plt.ylim([ymin, ymax_edensity])
    plt.ylabel(r"$[\frac{\mathrm{GeV}}{\mathrm{fm}^{3}}]$", fontsize = 40)
    plt.xlabel(r"$t-t_{0}$ [fm]", fontsize = 40)
    plt.legend([r"$\epsilon_{3\mathrm{Au}}$"], fontsize = 60, loc='upper right')


    plt.xticks(fontsize = 40)
    plt.yticks(fontsize = 40)
    plt.tick_params(top=True, bottom=True, left=True, right=True, direction='in', which='both')
    plt.minorticks_on()

    # Add gridlines between ticks (both major and minor)
    plt.grid(which='major', linestyle='-', linewidth=0.75, alpha=0.7)
    plt.grid(which='minor', linestyle=':', linewidth=0.5, alpha=0.5)

    #fourth plot
    plt.subplot(2,2,4)
    plt.errorbar(df_dnc["time"], df_dnc["energy_density_mean"], yerr = df_dnc["energy_density_sem"], ecolor = "orange", color = "orange", marker = "o", markersize = size_points)

    plt.xlim([0, tmax])
    plt.ylim([ymin, ymax_edensity])
    plt.ylabel(r"$[\frac{\mathrm{GeV}}{\mathrm{fm}^{3}}]$", fontsize = 40)
    plt.xlabel(r"$t-t_{0}$ [fm]", fontsize = 40)
    plt.legend([r"$\epsilon_{2\mathrm{Au}}$"], fontsize = 60, loc='upper right')

    plt.xticks(fontsize = 40)
    plt.yticks(fontsize = 40)
    plt.tick_params(top=True, bottom=True, left=True, right=True, direction='in', which='both')
    plt.minorticks_on()

    # Add gridlines between ticks (both major and minor)
    plt.grid(which='major', linestyle='-', linewidth=0.75, alpha=0.7)
    plt.grid(which='minor', linestyle=':', linewidth=0.5, alpha=0.5)

    plt.suptitle(title, fontsize = 50)
    s_remove = [" ","$","\\","{","}",",","=","^",".","$","=",","]
    for s in s_remove:
        title = title.replace(s, "")
    output_folder = output_folder + title +"/"
    info_of_plot(title, output_folder, tnc_filepath,dnc_filepath ,t0_triple,t0_double,tmax)    
    plt.tight_layout()
    final_path = output_folder+title
    if os.path.exists(final_path+".png"):
        final_path = final_path + "_new.png"
    plt.savefig(final_path+".png", format = 'png', dpi = 300)
    plt.close()

def main():
    tnc_filepath = "/lustre/hyihp/lvelezal/scripts/Densities_files_paper/3_0GeV_densities_per_event_10Events_tnc.csv"
    dnc_filepath = "/lustre/hyihp/lvelezal/scripts/Densities_files_paper/3_0GeV_densities_per_event_10Events_dnc.csv"
    output_folder = "/lustre/hyihp/lvelezal/images/Thermodynamics/paper/"
    # Change title name if you have other energies
    title = r"Thermodynamics of Au collisions in the central cell, $\sqrt{s}= 3.0$ GeV, b = 0 fm"

    # Adjust depending on the energy at hand to make plots more visible
    t0_double = 2.0
    t0_triple = -5.0
    tmax = 25

    make_plots(tnc_filepath,dnc_filepath, output_folder, title, t0_triple, t0_double, tmax)



if __name__ == '__main__':
    main()

