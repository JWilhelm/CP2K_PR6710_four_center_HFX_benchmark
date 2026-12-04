#!/bin/bash
#SBATCH -N 1
#SBATCH --ntasks-per-node=32
#SBATCH --cpus-per-task=4
#SBATCH --exclusive
#SBATCH -p normal
#SBATCH -t 08:00:00
#SBATCH --mem=0
# one H2O-64 PBE0+ADMM run (folder = $1), 32 MPI x 4 OMP
module load DefaultModules toolchain/foss/2025b >/dev/null 2>&1
B=/scratch/hpc-prf-dyncrys/eprop2d1_Jan/36_hfx_four_center_vs_rirs/0003_regtest_changes/bin
code=$(cat code)
export OMP_NUM_THREADS=4 OMP_PLACES=cores OMP_PROC_BIND=close OPENBLAS_NUM_THREADS=1 OMP_STACKSIZE=256M
CP2K_DATA_DIR=$B/$code/data LD_LIBRARY_PATH=$B/$code:$LD_LIBRARY_PATH srun --cpu-bind=cores $B/$code/cp2k.psmp -i run.inp -o run.out
