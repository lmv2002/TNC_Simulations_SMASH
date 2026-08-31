#!/usr/bin/env bash

set -euo pipefail

#Declare from which directory you are working and where to access the desired smash version
WORKING_DIR="/home/luism/smash/build/TNC_Simulations_SMASH"
BUILD_DIR="${WORKING_DIR%%/TNC_Simulations_SMASH*}"
export WORKING_DIR

# Parameters for the collisions
EVENTS="3"
ENERGY="3.0"
ENERGY_FILENAMES="${ENERGY//./_}" # just so there is no "." in filenames
NUCLEUS_NAME="Au" #This is simply used for file naming
NUCLEUS_PROTONS="79" #Manually input the amount of protons and neutrons per nucleus
NUCLEUS_NEUTRONS="118"
NUMBER_NUCLEONS="$(($NUCLEUS_PROTONS + $NUCLEUS_NEUTRONS))"
B="0" # Impact parameter of two projectiles 
B_FILENAMES="${B//./_}"
RANDOM_X_Y_SHIFT="False"
MAXIMUM_X_Y_SHIFT_MAGNITUDE="30"
END_TIME="300.0"
OUTPUT_TIMES="[0.0, ${END_TIME}]"
ONLY_FINAL_OUTPUT_TIME="No"



#Create folders and declare names to save outputs of simulations
OUTPUT_DIR_NUCLEUSNUCLEUS="${WORKING_DIR}/oscar_before_list/beforemerging/${NUCLEUS_NAME}${NUCLEUS_NAME}${ENERGY_FILENAMES}GeVCOM${EVENTS}Eventsb${B_FILENAMES}"
mkdir -p "$OUTPUT_DIR_NUCLEUSNUCLEUS"
NUCLEUSNUCLEUS_FILEPATH="${OUTPUT_DIR_NUCLEUSNUCLEUS}/particle_lists.oscar"

OUTPUT_DIR_ELECTRONNUCLEUS="${WORKING_DIR}/oscar_before_list/beforemerging/electron${NUCLEUS_NAME}${ENERGY_FILENAMES}GeVfixedtarget${EVENTS}Eventsb${B_FILENAMES}"
mkdir -p "$OUTPUT_DIR_ELECTRONNUCLEUS"
ELECTRONNUCLEUS_FILEPATH="${OUTPUT_DIR_ELECTRONNUCLEUS}/particle_lists.oscar"

TNC_MERGED_DIRECTORY="${WORKING_DIR}/oscar_before_list/"
TNC_MERGED_FILENAME="${NUCLEUS_NAME}3coll${ENERGY_FILENAMES}GeV${EVENTS}Eventsb${B_FILENAMES}shift${RANDOM_X_Y_SHIFT}.oscar"
TNC_MERGED="${TNC_MERGED_DIRECTORY}${TNC_MERGED_FILENAME}"

OUTPUT_DIR_TNC="${WORKING_DIR}/oscar_after_list/${NUCLEUS_NAME}3coll${ENERGY_FILENAMES}GeV${EVENTS}Eventsb${B_FILENAMES}shift${RANDOM_X_Y_SHIFT}"
mkdir -p "$OUTPUT_DIR_TNC"


# Run the Nucleus-Nucleus Collider
cd ${BUILD_DIR}
./smash -i "$WORKING_DIR/confignucleusnucleus.yaml" \
  -c "{General: {Nevents: ${EVENTS}}}" \
  -c "{Modi: {Collider: {Projectile: {Particles: {2212: ${NUCLEUS_PROTONS}, 2112: ${NUCLEUS_NEUTRONS}}}}}}" \
  -c "{Modi: {Collider: {Target: {Particles: {2212: ${NUCLEUS_PROTONS}, 2112: ${NUCLEUS_NEUTRONS}}}}}}" \
  -c "{Modi: {Collider: {Sqrtsnn: ${ENERGY}}}}" \
  -c "{Modi: {Collider: {Impact: {Value: ${B}}}}}" \
  -o "$OUTPUT_DIR_NUCLEUSNUCLEUS" \
  > "$OUTPUT_DIR_NUCLEUSNUCLEUS/output.out" \
  2> "$OUTPUT_DIR_NUCLEUSNUCLEUS/output.err"

echo "Nucleus-Nucleus generation succesful"
# Run the Electron-Nucleus Collider
cd ${BUILD_DIR}
./smash -i "$WORKING_DIR/configelectronnucleus.yaml" \
  -c "{General: {Nevents: ${EVENTS}}}" \
  -c "{Modi: {Collider: {Target: {Particles: {2212: ${NUCLEUS_PROTONS}, 2112: ${NUCLEUS_NEUTRONS}}}}}}" \
  -c "{Modi: {Collider: {Sqrtsnn: ${ENERGY}}}}" \
  -o "$OUTPUT_DIR_ELECTRONNUCLEUS" \
  > "$OUTPUT_DIR_ELECTRONNUCLEUS/output.out" \
  2> "$OUTPUT_DIR_ELECTRONNUCLEUS/output.err"




echo "Electron-Nucleus generation succesful"

# Merge both particle files
cd ${WORKING_DIR}
python merge_oscar_TNC.py "$ELECTRONNUCLEUS_FILEPATH" "$NUCLEUSNUCLEUS_FILEPATH" "$TNC_MERGED" "$NUMBER_NUCLEONS" "$RANDOM_X_Y_SHIFT" "$MAXIMUM_X_Y_SHIFT_MAGNITUDE"

# Input the merged file into the ListModus
cd ${BUILD_DIR}
./smash -i "$WORKING_DIR/config_list.yaml" \
  -c "{General: {Nevents: ${EVENTS}}}" \
  -c "{General: {End_Time: ${END_TIME}}}" \
  -c "{Output: {Output_Times: ${OUTPUT_TIMES}}}" \
  -c "{Output: {Particles: {Only_Final: ${ONLY_FINAL_OUTPUT_TIME}}}}" \
  -c "{Modi: {List: {File_Directory: ${TNC_MERGED_DIRECTORY}}}}" \
  -c "{Modi: {List: {Filename: ${TNC_MERGED_FILENAME}}}}" \
  -o "$OUTPUT_DIR_TNC" \
  > "$OUTPUT_DIR_TNC/output.out" \
  2> "$OUTPUT_DIR_TNC/output.err"

echo "ListModus ran succesfully"


