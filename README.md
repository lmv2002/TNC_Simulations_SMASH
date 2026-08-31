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