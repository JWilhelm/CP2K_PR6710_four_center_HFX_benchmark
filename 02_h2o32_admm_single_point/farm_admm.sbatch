#!/bin/bash
#SBATCH -N 1
#SBATCH --ntasks-per-node=128
#SBATCH --cpus-per-task=1
#SBATCH --exclusive
#SBATCH -p normal
#SBATCH -t 04:00:00
#SBATCH --mem=0
# $LIST: one run folder per line, ending in _master or _pr; 4 runs at the same time, 8 MPI x 4 OMP each
module load DefaultModules toolchain/foss/2025b >/dev/null 2>&1
export B=/scratch/hpc-prf-dyncrys/eprop2d1_Jan/36_hfx_four_center_vs_rirs/0003_regtest_changes/bin
export OMP_NUM_THREADS=4 OMP_PLACES=cores OMP_PROC_BIND=close OPENBLAS_NUM_THREADS=1 OMP_STACKSIZE=256M
top=$PWD
xargs -P 4 -L 1 bash -c '
  d=$1; code=${d##*_}
  cd '"$top"'/$d || exit 0
  [ -e run.out ] && exit 0
  echo "$(date +%T) start $d"
  CP2K_DATA_DIR=$B/$code/data LD_LIBRARY_PATH=$B/$code:$LD_LIBRARY_PATH srun --exact --mem=56000M -n 8 -c 4 \
     --cpu-bind=cores $B/$code/cp2k.psmp -i run.inp -o run.out
  echo "$(date +%T) done $d"' _ < ${LIST:?set LIST}
