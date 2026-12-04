#!/bin/bash
#SBATCH -N 1
#SBATCH --ntasks-per-node=128
#SBATCH --cpus-per-task=1
#SBATCH --exclusive
#SBATCH -p normal
#SBATCH -t 02:00:00
#SBATCH --mem=0
# each line of runs.txt = "<run folder> <master|pr>"; 30 runs at the same time on 4 MPI ranks each
module load DefaultModules toolchain/foss/2025b >/dev/null 2>&1
export B=/scratch/hpc-prf-dyncrys/eprop2d1_Jan/36_hfx_four_center_vs_rirs/0003_regtest_changes/bin
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
top=$PWD
xargs -P 30 -L 1 bash -c '
  d=$1; code=$2
  mkdir -p '"$top"'/runs/$code/$d; cd '"$top"'/runs/$code/$d || exit 0
  [ -e run.out ] && exit 0
  cp -r '"$top"'/inputs/$d/. .
  CP2K_DATA_DIR=$B/$code/data LD_LIBRARY_PATH=$B/$code:$LD_LIBRARY_PATH srun --exact --mem=7000M -n 4 -c 1 \
     --cpu-bind=cores $B/$code/cp2k.psmp -i run.inp -o run.out
  echo "$(date +%T) done $d $code"' _ < runs.txt
