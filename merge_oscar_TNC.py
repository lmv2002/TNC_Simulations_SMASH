
import sys
import numpy as np
from pathlib import Path

#Configuration 
EXCLUDE_PDG      = {11}    # PDG codes to exclude from file1 (11 = electron)
PDG_COL_IDX      = 9       # column index for PDG code
ID_COL_IDX       = 10      # column index for particle ID
TIME_COL_IDX     = 0       # column index for the time
X_COL_IDX        = 1       # column index for the x coordinate
Y_COL_IDX        = 2       # column index for the y coordinate
Z_COL_IDX        = 3       # column index for the z coordinate
REASSIGN_IDS     = True    # renumber IDs sequentially from 0 within each event
NUMBER_NUCLEONS  = int(sys.argv[4])     # nucleons in nucleus
RADIUS_NUCLEUS   = 1.2 * NUMBER_NUCLEONS ** (1.0 / 3.0)   # nuclear radius
RANDOM_XY_SHIFT  = eval(sys.argv[5])    # apply random x-y shift to each AuAu nucleus per event
MAX_B            = float(sys.argv[6])      # maximum shift magnitude



def iter_events(fh):
    """
    Generator that yields one event at a time from an open OSCAR file,
    skipping the 3 header lines.

    """
    # Skip the 3 header lines
    for _ in range(3):
        fh.readline()

    current = None
    in_initial = False

    for raw in fh:
        line = raw.rstrip("\n")

        if line.startswith("# event") and " in " in line:
            tokens = line.split()
            current = {
                "event_num"    : int(float(tokens[2])),
                "initial_time" : None,
                "in_particles" : [],
            }
            in_initial = True

        elif line.startswith("# event") and " out " in line:
            in_initial = False

        elif line.startswith("# event") and " end " in line:
            in_initial = False
            if current is not None:
                yield current
                current = None

        elif in_initial and current is not None and line.strip():
            if current["initial_time"] is None:
                current["initial_time"] = float(line.split()[TIME_COL_IDX])
            current["in_particles"].append(line)


def centre_z_electronAu(particles):

    if not particles:
        return particles
    mean_z = sum(float(cols[Z_COL_IDX]) for cols in particles) / len(particles)
    for cols in particles:
        cols[Z_COL_IDX] = repr(float(cols[Z_COL_IDX]) - mean_z)
    return particles


def shift_z_AuAu(particles, radius):

    for cols in particles:
        z = float(cols[Z_COL_IDX])
        if z > 0:
            cols[Z_COL_IDX] = repr(z + radius)
        elif z < 0:
            cols[Z_COL_IDX] = repr(z - radius)
    return particles


def shift_xy_AuAu(particles, max_b):

    def random_shift():
        return (-1) ** np.random.randint(2) * round(np.random.rand() * max_b, 3)

    # One independent shift pair per nucleus
    x_shift_pos, y_shift_pos = random_shift(), random_shift()   # z > 0 nucleus
    x_shift_neg, y_shift_neg = random_shift(), random_shift()   # z < 0 nucleus

    for cols in particles:
        z = float(cols[Z_COL_IDX])
        if z >= 0:
            cols[X_COL_IDX] = repr(float(cols[X_COL_IDX]) + x_shift_pos)
            cols[Y_COL_IDX] = repr(float(cols[Y_COL_IDX]) + y_shift_pos)
        else:
            cols[X_COL_IDX] = repr(float(cols[X_COL_IDX]) + x_shift_neg)
            cols[Y_COL_IDX] = repr(float(cols[Y_COL_IDX]) + y_shift_neg)

    return particles

def read_headers(filepath):
    with open(filepath, "r") as fh:
        return [fh.readline().rstrip("\n") for _ in range(3)]


def merge_stream(file1_path, file2_path, out_path):
    #Read the first three lines of electron_nucleus file
    headers = read_headers(file1_path)

    with open(file1_path, "r") as fh1, \
         open(file2_path, "r") as fh2, \
         open(out_path,   "w") as out:

        # Write headers
        for h in headers:
            out.write(h + "\n")

        events1 = iter_events(fh1)
        events2 = iter_events(fh2)

        total_events    = 0
        total_particles = 0

        for ev1, ev2 in zip(events1, events2):
            ref_time = ev2["initial_time"]

            #filter file1, update time 
            filtered1 = []
            for pline in ev1["in_particles"]:
                cols = pline.split()
                if int(cols[PDG_COL_IDX]) in EXCLUDE_PDG:
                    continue
                cols[TIME_COL_IDX] = str(ref_time)
                filtered1.append(cols)

            #  z-adjustment: centre electronAu nucleus at z = 0 
            centre_z_electronAu(filtered1)

            # collect file2 & shift AuAu nuclei outward by R
            particles2 = [p.split() for p in ev2["in_particles"]]
            shift_z_AuAu(particles2, RADIUS_NUCLEUS)

            # optional random x-y shift per AuAu nucleus 
            if RANDOM_XY_SHIFT:
                shift_xy_AuAu(particles2, MAX_B)

            all_particles = filtered1 + particles2

            #  reassign IDs 
            if REASSIGN_IDS:
                for new_id, cols in enumerate(all_particles):
                    cols[ID_COL_IDX] = str(new_id)

            # write event 
            n = ev1["event_num"]
            out.write(f"# event {n} ensemble 0 in {len(all_particles)}\n")
            for cols in all_particles:
                out.write(" ".join(cols) + "\n")
            out.write(
                f"# event {n} ensemble 0 end 0 "
                f"impact   0 scattering_projectile_target no\n"
            )

            total_events    += 1
            total_particles += len(all_particles)

            if total_events % 100 == 0:
                print(f"  ... processed {total_events} events", flush=True)

        print(f"Done. {total_events} events, {total_particles} particles total.")


def main():

    #file1_path = "/lustre/hyihp/lvelezal/oscar_before_list/beforemerging/electronAu12.04GeVfixedtarget10EventsShiftstandard/particle_lists.oscar"
    #file2_path = "/lustre/hyihp/lvelezal/oscar_before_list/beforemerging/AuAu12.04GeVCOM10EventsShiftstandard/particle_lists.oscar"
    #out_path   = "/lustre/hyihp/lvelezal/oscar_before_list/Au3coll12.04GeV10EventsShiftstandard_nopandas_optionalshift"+str(RANDOM_XY_SHIFT)+".oscar"

    file1_path = sys.argv[1] #electronNucleus
    file2_path = sys.argv[2] #NucleusNucleus
    out_path   = sys.argv[3]

    print(f"Merging {file1_path} + {file2_path} to {out_path}")
    #All merging and calculations are done in merge_stream
    merge_stream(file1_path, file2_path, out_path)


if __name__ == "__main__":
    main()
