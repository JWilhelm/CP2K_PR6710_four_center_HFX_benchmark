#!/bin/bash
#SBATCH -N 1
#SBATCH --ntasks-per-node=128
#SBATCH --exclusive
#SBATCH -p normal
#SBATCH -t 03:00:00
#SBATCH --mem=0
# CP2K benchmark QS_single_node/H2O-hyb (64 H2O, PBE0 truncated 2 A, ADMM cpFIT3, TZV2P), RUN_TYPE ENERGY_FORCE;
# master and PR side by side, 16 MPI x 4 OMP each
module load DefaultModules toolchain/foss/2025b >/dev/null 2>&1
B=/scratch/hpc-prf-dyncrys/eprop2d1_Jan/36_hfx_four_center_vs_rirs/0003_regtest_changes/bin
export OMP_NUM_THREADS=4 OMP_PLACES=cores OMP_PROC_BIND=close OPENBLAS_NUM_THREADS=1 OMP_STACKSIZE=256M
for code in master pr; do
  mkdir -p $code; cp H2O-hyb.inp $code/
  (cd $code && CP2K_DATA_DIR=$B/$code/data LD_LIBRARY_PATH=$B/$code:$LD_LIBRARY_PATH srun --exact --mem=120000M -n 16 -c 4 \
     --cpu-bind=cores $B/$code/cp2k.psmp -i H2O-hyb.inp -o run.out) &
done
wait
