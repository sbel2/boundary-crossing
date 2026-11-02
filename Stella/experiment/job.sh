#!/bin/bash -l
#$ -P ds598ns
#$ -l gpus=1
#$ -l gpu_c=8.9
#$ -l gpu_memory=40G
#$ -l h_rt=06:00:00
#$ -pe omp 4
#$ -j y
#$ -o /projectnb/ds598ns/students/ysib/boundary/logs/$JOB_NAME.$JOB_ID.log

# usage: qsub -N <name> job.sh "<python3 command run from experiment/>"
ROOT=/projectnb/ds598ns/students/ysib/boundary
module load python3/3.12.4 cuda/13.2
source $ROOT/venv/bin/activate
export HF_HOME=$ROOT/hf TMPDIR=$ROOT/tmp HF_HUB_OFFLINE=1 VLLM_WORKER_MULTIPROC_METHOD=spawn
# home is over quota: keep every cache on projectnb
export XDG_CACHE_HOME=$ROOT/cache VLLM_CACHE_ROOT=$ROOT/cache/vllm TORCHINDUCTOR_CACHE_DIR=$ROOT/cache/inductor \
       TRITON_CACHE_DIR=$ROOT/cache/triton VLLM_NO_USAGE_STATS=1 DO_NOT_TRACK=1 \
       VLLM_USE_FLASHINFER_SAMPLER=0 FLASHINFER_WORKSPACE_BASE=$ROOT/cache
cd $ROOT/code2/experiment
nvidia-smi --query-gpu=name,memory.total --format=csv
eval "$1"
