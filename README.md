# Triple Nuclear Collisions in SMASH

This repository enables the simulation of Triple Nuclear Collisions (TNCs) in SMASH (Simulating Many Accelerated Strongly-interacting Hadrons) [Phys. Rev. C 94, 054905 (2016)](https://arxiv.org/abs/1606.06642). 

## Prerequisites

You must have built [SMASH](https://github.com/smash-transport/smash). You also need a virtual environment with NumPy.

## How to simulate TNCs

Go inside the `smash/build` folder in SMASH and clone this repository:
```console
git clone https://github.com/lmv2002/TNC_Simulations_SMASH
```

Inside the `submit_smash_tnc.sh` file you can adjust the directory filepaths and collision parameters as desired.

Finally, you simply have to run the `submit_smash_tnc.sh` file:
```console
bash submit_smash_tnc.sh
```

### Notes
After the first time you run the program, two `oscar_before_list` and `oscar_after_list` folders will be created. All files before the input in the List Modus are in `oscar_before_list`. The final result of the TNCs will be in `oscar_after_list` after the simulation ends.