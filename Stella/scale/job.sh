#!/bin/bash -l
#$ -P ds598ns
#$ -l gpus=1
#$ -l gpu_c=8.9
#$ -l gpu_memory=40G
#$ -pe omp 4
#$ -j y
#$ -o /projectnb/ds598ns/students/ysib/boundary/logs/$JOB_NAME.$JOB_ID.log

# usage: qsub -N <name> -l h_rt=HH:MM:SS [-hold_jid <prev>] job.sh "<python3 command run from scale/>"
# On failure the job exits 100: SGE puts it in error state and jobs held on it stay queued
# instead of starting on missing inputs (clear with qdel once fixed).
ROOT=/projectnb/ds598ns/students/ysib/boundary
module load python3/3.12.4 cuda/13.2
source $ROOT/venv/bin/activate
export HF_HOME=$ROOT/hf TMPDIR=$ROOT/tmp HF_HUB_OFFLINE=1 VLLM_WORKER_MULTIPROC_METHOD=spawn PYTHONIOENCODING=utf-8
# home is over quota: keep every cache on projectnb
export XDG_CACHE_HOME=$ROOT/cache VLLM_CACHE_ROOT=$ROOT/cache/vllm TORCHINDUCTOR_CACHE_DIR=$ROOT/cache/inductor \
       TRITON_CACHE_DIR=$ROOT/cache/triton VLLM_NO_USAGE_STATS=1 DO_NOT_TRACK=1 \
       VLLM_USE_FLASHINFER_SAMPLER=0 FLASHINFER_WORKSPACE_BASE=$ROOT/cache
cd $ROOT/code2/scale
nvidia-smi --query-gpu=name,memory.total --format=csv
echo "+ $1"
eval "$1" || { echo "FAILED (exit $?)"; exit 100; }
