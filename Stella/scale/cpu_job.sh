#!/bin/bash -l
#$ -P ds598ns
#$ -pe omp 8
#$ -l mem_per_core=6G
#$ -j y
#$ -o /projectnb/ds598ns/students/ysib/boundary/logs/$JOB_NAME.$JOB_ID.log
ROOT=/projectnb/ds598ns/students/ysib/boundary
module load python3/3.12.4
source $ROOT/venv/bin/activate
export MPLCONFIGDIR=$ROOT/cache/mpl XDG_CACHE_HOME=$ROOT/cache TMPDIR=$ROOT/tmp PYTHONIOENCODING=utf-8 OMP_NUM_THREADS=8
cd $ROOT/code2/scale
echo "+ $1"
eval "$1" || { echo "FAILED (exit $?)"; exit 100; }
