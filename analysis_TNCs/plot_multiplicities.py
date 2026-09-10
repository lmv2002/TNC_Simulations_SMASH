import pandas as pd
import numpy as np
import matplotlib
import matplotlib.pyplot as plt
import os
import re

def info_of_plot(plot_name, folder_name, list_input_file_path):
    os.makedirs(folder_name, exist_ok=True)
    #Create the file path
    file_path = os.path.join(folder_name, "info.txt")
    #Write text to the file
    with open(file_path, "w") as file:
        file.write("Files used for " + plot_name + " \n")
        file.write(list_input_file_path + "\n")

def plot_function(events, input_filepath, percent,title,output_folder):
    df_binary = pd.read_csv(input_filepath, sep=",", usecols = ["charge_binary"])
    df_triple_2and3collisions = pd.read_csv(input_filepath, sep=",", usecols = ["charge_triple_2and3collisions"])
    #df_triple_3collisions = pd.read_csv(input_filepath, sep=",", usecols = ["charge_triple_3collisions"])

    #calculate the x-% events with the highest multiplicity
    df_triple_2and3collisions=df_triple_2and3collisions.sort_values(by="charge_triple_2and3collisions", ascending = False)
    event_limit = int(events*percent)
    event_limitfive = int(events*0.05)
    charge_limit = df_triple_2and3collisions.iloc[event_limit,0]
    charge_limit_five = df_triple_2and3collisions.iloc[event_limitfive,0]

    up_bound = df_triple_2and3collisions["charge_triple_2and3collisions"].max()
    low_bound = df_triple_2and3collisions["charge_triple_2and3collisions"].min()
    steps = int((up_bound-low_bound)/15)
    #Binning the data for plotting
    bins = np.arange(low_bound, up_bound + steps, steps)
    bin_middles = (bins[:-1] + bins[1:]) / 2 

    print("Total simulated events: " +str(events))
    events_binary = int(len(df_binary[df_binary["charge_binary"]!=0.0]))
    print("Collisions in Au+Au:"+str(events_binary))
    events_2coll = int(len(df_triple_2and3collisions[df_triple_2and3collisions["charge_triple_2and3collisions"]!=0.0]))
    print("All collisions in Au+Au+Au: "+ str(events_2coll))
    #events_3coll = int(len(df_triple_3collisions[df_triple_3collisions["charge_triple_3collisions"]!=0.0]))
    #print("Triple collisions in Au+Au+Au:"+str(events_3coll))

    df_triple_2and3collisions["bins"] = pd.cut(df_triple_2and3collisions["charge_triple_2and3collisions"], bins = bins)
    df_triple_2and3collisions = df_triple_2and3collisions.groupby("bins", observed = False).count()/events_2coll 

    #df_triple_3collisions["bins"] = pd.cut(df_triple_3collisions["charge_triple_3collisions"], bins = bins)
    #df_triple_3collisions = df_triple_3collisions.groupby("bins", observed = False).count()/events_2coll 

    df_binary["bins"] = pd.cut(df_binary["charge_binary"], bins = bins)
    df_binary = df_binary.groupby("bins", observed = False).count()/events_binary 


    plt.figure(figsize=(30,20))
    matplotlib.rcParams['axes.labelsize'] = 30
    matplotlib.rcParams['axes.titlesize'] = 50
    line_width_ = 10
    
    #plt.plot(bin_middles, df_triple_3collisions["charge_triple_3collisions"], linewidth=line_width_, label=r"Au+Au+Au - only triple collisions", color = "red", linestyle = "dashed")
    plt.plot(bin_middles, df_triple_2and3collisions["charge_triple_2and3collisions"], linewidth=line_width_, label=r"Au+Au+Au - all collisions", color = "red")

    #plt.fill_between(bin_middles, df_triple_3collisions["charge_triple_3collisions"], df_triple_2and3collisions["charge_triple_2and3collisions"], alpha=0.3, color="red")
    
    plt.plot(bin_middles, df_binary["charge_binary"], linewidth=line_width_, label=r"Au+Au", color = "blue")

    plt.axvline(x = charge_limit, color = 'red',linewidth=line_width_, linestyle = "dashed")
    text = r"0.0-"+(str(percent*100))+r"%"
    plt.text(charge_limit+5, 0.1, text, fontsize=50, color = "red")

    plt.axvline(x = charge_limit_five, color = 'red',linewidth=line_width_, linestyle = "dashdot", alpha = 0.5)
    textfive = str(percent*100)+r"-5.0%"
    plt.text(charge_limit_five+5, 0.1, textfive, fontsize=50, color = "red", alpha = 0.5)

    plt.legend(loc = "lower left", fontsize=50)
    plt.grid()
    plt.xlabel(r"$N_{ch}$", fontsize=50)
    plt.ylabel(r"normalized number of events", fontsize=50)
    plt.yscale("log")
    #plt.xlim([0, 300])
    plt.xticks(fontsize=40)
    plt.yticks(fontsize=40)
    plt.tick_params(top=True, bottom=True, left=True, right=True, direction='in', which='both')
    plt.minorticks_on()
    
    # Add gridlines between ticks (both major and minor)
    plt.grid(which='major', linestyle='-', linewidth=0.75, alpha=0.7)
    plt.grid(which='minor', linestyle=':', linewidth=0.5, alpha=0.5)
    
    
    plt.title(title, fontsize=50)
    s_remove = [" ","$","\\","{","}",",","$","{","}","\$","=","^","."]
    for s in s_remove:
        title = title.replace(s, "")
    folder_name = output_folder + title + "/"
    info_of_plot(title, folder_name, input_filepath)    
    plt.tight_layout()
    final_path = folder_name+title
    if os.path.exists(final_path+".png"):
        final_path = final_path + "_new.png"
    plt.savefig(final_path+".png", format = 'png', dpi = 300)


def main():
    events = 50000
    percent = 0.0001 # 1 would be 100% class, 0.05 is 5% and so on
    input_filepath = "/lustre/hyihp/lvelezal/scripts/Multiplicities_files_paper/62_4GeV_Charge_per_event_50000Events.csv"
    match = re.search(r'/(\d+_\d+)GeV_Charge_per_event_(\d+)Events', input_filepath)
    title = r"Multiplicity of Au collisions at $\sqrt{s_{NN}}="+ str(match.group(1)).replace("_",".")+ r"$ GeV"
    output_folder = "/lustre/hyihp/lvelezal/images/Multiplicities/paper/"
    plot_function(events,input_filepath,percent,title,output_folder) 

if __name__ == '__main__':
    main()