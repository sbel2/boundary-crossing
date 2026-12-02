#!/bin/bash -l
#$ -P ds598ns
#$ -pe omp 4
#$ -j y
#$ -o /projectnb/ds598ns/students/rsonalk/boundary-crossing/Ria/scale_replication/runs/logs/$JOB_NAME.$JOB_ID.log

# Runs directly from the repo (no code copies); outputs go to ./runs/ (gitignored). Always charged to ds598ns
# (also pass -P ds598ns to qsub). GPU stages add "-l gpus=1 -l gpu_c=8.0 -l gpu_memory=40G" on the qsub line.
# The venv and the Hugging Face model cache still live in the older folder ($INFRA) until the cleanup.
# usage: qsub -P ds598ns -N <name> -l h_rt=HH:MM:SS [GPU flags] [-hold_jid <prev>] job_repo.sh "<command>"
# Pick the model inside the command, e.g. "BOUNDARY_MODEL=llama3.1-8b python3 acts.py ...". Exits 100 on failure.
INFRA=/projectnb/ds598ns/students/rsonalk/boundary
module load python3/3.12.4 cuda/13.2
source $INFRA/venv/bin/activate
export BOUNDARY_MODEL=${BOUNDARY_MODEL:-mistral-7b}
export HF_HOME=$INFRA/hf TMPDIR=$INFRA/tmp HF_HUB_OFFLINE=1 VLLM_WORKER_MULTIPROC_METHOD=spawn PYTHONIOENCODING=utf-8
export XDG_CACHE_HOME=$INFRA/cache VLLM_CACHE_ROOT=$INFRA/cache/vllm TORCHINDUCTOR_CACHE_DIR=$INFRA/cache/inductor \
       TRITON_CACHE_DIR=$INFRA/cache/triton VLLM_NO_USAGE_STATS=1 DO_NOT_TRACK=1 \
       VLLM_USE_FLASHINFER_SAMPLER=0 FLASHINFER_WORKSPACE_BASE=$INFRA/cache
cd /projectnb/ds598ns/students/rsonalk/boundary-crossing/Ria/scale_replication
command -v nvidia-smi >/dev/null && nvidia-smi --query-gpu=name,memory.total --format=csv 2>/dev/null
echo "+ $1"
eval "$1" || { echo "FAILED (exit $?)"; exit 100; }
