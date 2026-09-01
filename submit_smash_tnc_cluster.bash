#!/usr/bin/env bash
#SBATCH --job-name=smash_basic
#SBATCH --nodes=1
#SBATCH --partition=long
#SBATCH --time=6-23:59:00
#SBATCH --output=%x_%j.out
#SBATCH --error=%x_%j.err

set -euo pipefail

#Declare from which directory you are working and where to access the desired smash version
WORKING_DIR="" #path to folder where this bash file exists
export WORKING_DIR
CON="/.../smash-3.3-max.sif" #path to .sif with smash
MERGE_CON="/.../.sif" # path to .sif with Python and NumPy

# Parameters for the collisions
EVENTS="2"
ENERGY="5.0"
ENERGY_FILENAMES="${ENERGY//./_}" # just so there is no "." in filenames
NUCLEUS_NAME="Au" #This is simply used for file naming
NUCLEUS_PROTONS="79"
NUCLEUS_NEUTRONS="118"
NUCLEUS_INPUT="{2212: ${NUCLEUS_PROTONS}, 2112: ${NUCLEUS_NEUTRONS}}"
NUMBER_NUCLEONS="$(($NUCLEUS_PROTONS + $NUCLEUS_NEUTRONS))"
B="0" # Impact parameter of two projectiles 
B_FILENAMES="${B//./_}"
RANDOM_X_Y_SHIFT="False"
MAXIMUM_X_Y_SHIFT_MAGNITUDE="30"
END_TIME="300.0"
OUTPUT_TIMES="[0.0, ${END_TIME}]"
ONLY_FINAL_OUTPUT_TIME="Yes"


#Declare where you want to save the oscar files produced in this whole simulation
OUTPUT_DIR_NUCLEUSNUCLEUS="${WORKING_DIR}/oscar_before_list/beforemerging/${NUCLEUS_NAME}${NUCLEUS_NAME}${ENERGY_FILENAMES}GeVCOM${EVENTS}Eventsb${B_FILENAMES}"
mkdir -p "$OUTPUT_DIR_NUCLEUSNUCLEUS"
NUCLEUSNUCLEUS_FILEPATH="${OUTPUT_DIR_NUCLEUSNUCLEUS}/particle_lists.oscar"

OUTPUT_DIR_ELECTRONNUCLEUS="${WORKING_DIR}/oscar_before_list/beforemerging/electron${NUCLEUS_NAME}${ENERGY_FILENAMES}GeVfixedtarget${EVENTS}Eventsb${B_FILENAMES}"
mkdir -p "$OUTPUT_DIR_ELECTRONNUCLEUS"
ELECTRONNUCLEUS_FILEPATH="${OUTPUT_DIR_ELECTRONNUCLEUS}/particle_lists.oscar"

TNC_MERGED_DIRECTORY="${WORKING_DIR}/oscar_before_list/"
TNC_MERGED="${TNC_MERGED_DIRECTORY}${NUCLEUS_NAME}3coll${ENERGY_FILENAMES}GeV${EVENTS}Eventsb${B_FILENAMES}shift${RANDOM_X_Y_SHIFT}.oscar"

OUTPUT_DIR_TNC="${WORKING_DIR}/oscar_after_list/${NUCLEUS_NAME}3coll${ENERGY_FILENAMES}GeV${EVENTS}Eventsb${B_FILENAMES}shift${RANDOM_X_Y_SHIFT}"
mkdir -p "$OUTPUT_DIR_TNC"

# Run the Nucleus-Nucleus Collider
singularity exec "$CON" smash -i "$WORKING_DIR/confignucleusnucleus.yaml" \
  -c "{General: {Nevents: ${EVENTS}}}" \
  -c "{Modi: {Collider: {Projectile: {Particles: ${NUCLEUS_INPUT}}}}}" \
  -c "{Modi: {Collider: {Target: {Particles: ${NUCLEUS_INPUT}}}}}" \
  -c "{Modi: {Collider: {Sqrtsnn: ${ENERGY}}}}" \
  -c "{Modi: {Collider: {Impact: {Value: ${B}}}}}" \
  -o "$OUTPUT_DIR_NUCLEUSNUCLEUS" \
  > "$OUTPUT_DIR_NUCLEUSNUCLEUS/run_smash_${SLURM_JOB_ID}.out" \
  2> "$OUTPUT_DIR_NUCLEUSNUCLEUS/run_smash_${SLURM_JOB_ID}.err"


# Run the Electron-Nucleus Collider
singularity exec "$CON" smash -i "$WORKING_DIR/configelectronnucleus.yaml" \
  -c "{General: {Nevents: ${EVENTS}}}" \
  -c "{Modi: {Collider: {Target: {Particles: ${NUCLEUS_INPUT}}}}}" \
  -c "{Modi: {Collider: {Sqrtsnn: ${ENERGY}}}}" \
  -o "$OUTPUT_DIR_ELECTRONNUCLEUS" \
  > "$OUTPUT_DIR_ELECTRONNUCLEUS/run_smash_${SLURM_JOB_ID}.out" \
  2> "$OUTPUT_DIR_ELECTRONNUCLEUS/run_smash_${SLURM_JOB_ID}.err"






# Merge both particle files
cd ${WORKING_DIR}

if [[ -f "$MERGE_CON" ]]; then
  if ! command -v singularity >/dev/null 2>&1; then
    echo "ERROR: singularity not found in PATH; cannot run merge container." >&2
    exit 1
  fi
  echo "Running merge inside container: $MERGE_CON"
  singularity exec "$MERGE_CON" python merge_oscar_TNC.py "$ELECTRONNUCLEUS_FILEPATH" "$NUCLEUSNUCLEUS_FILEPATH" "$TNC_MERGED" "$NUMBER_NUCLEONS" "$RANDOM_X_Y_SHIFT" "$MAXIMUM_X_Y_SHIFT_MAGNITUDE"
else
  echo "ERROR: Merge container not found at: $MERGE_CON" >&2
  echo "Please build it using containers/smash_merge/README.md or set MERGE_CON to a valid SIF file." >&2
  exit 1
fi


# Input the merged file into the ListModus
singularity exec "$CON" smash -i "$WORKING_DIR/config_list.yaml" \
  -c "{General: {Nevents: ${EVENTS}}}" \
  -c "{General: {End_Time: ${END_TIME}}}" \
  -c "{Output: {Output_Times: ${OUTPUT_TIMES}}}" \
  -c "{Output: {Particles: {Only_Final: ${ONLY_FINAL_OUTPUT_TIME}}}}" \
  -c "{Modi: {List: {File_Directory: ${TNC_MERGED_DIRECTORY}}}}" \
  -c "{Modi: {List: {Filename: ${TNC_MERGED}}}}" \
  -o "$OUTPUT_DIR_TNC" \
  > "$OUTPUT_DIR_TNC/run_smash_${SLURM_JOB_ID}.out" \
  2> "$OUTPUT_DIR_TNC/run_smash_${SLURM_JOB_ID}.err"

#Move the smash_basic files to the end folder
cd ${WORKING_DIR}
mv "smash_basic_${SLURM_JOB_ID}.out" "$OUTPUT_DIR_TNC"
mv "smash_basic_${SLURM_JOB_ID}.err" "$OUTPUT_DIR_TNC"

