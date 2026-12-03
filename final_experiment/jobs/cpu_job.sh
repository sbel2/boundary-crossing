#!/bin/bash -l
#$ -P ds598ns
#$ -pe omp 8
#$ -l mem_per_core=6G
#$ -j y
#$ -cwd

# CPU job (analysis and plots). Same usage as job.sh.
ROOT=${ROOT:-/projectnb/ds598ns/students/ysib/boundary}
WORK=${WORK:-$ROOT/final}
module load python3/3.12.4
source $ROOT/venv/bin/activate
source "$SGE_O_WORKDIR/env.sh"
export MPLCONFIGDIR=$ROOT/cache/mpl XDG_CACHE_HOME=$ROOT/cache TMPDIR=$ROOT/tmp PYTHONIOENCODING=utf-8 OMP_NUM_THREADS=8
mkdir -p "$WORK" && cd "$WORK"
echo "+ $1"
eval "$1" || { echo "FAILED (exit $?)"; exit 100; }
