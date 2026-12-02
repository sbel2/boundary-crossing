#!/bin/bash -l
#$ -P ds598ns
#$ -pe omp 4
#$ -j y
#$ -o /projectnb/ds598ns/students/rsonalk/boundary/logs/$JOB_NAME.$JOB_ID.log

# Mistral replication of Stella's scale pipeline. Always charged to ds598ns (submit_chain.sh also passes -P ds598ns).
# GPU stages add "-l gpus=1 -l gpu_c=8.0 -l gpu_memory=40G" on the qsub line (L40S / A40 / A6000 / A100).
# usage: qsub -P ds598ns -N <name> -l h_rt=HH:MM:SS [GPU flags] [-hold_jid <prev>] job.sh "<command run from this folder>"
# On failure the job exits 100: SGE puts it in error state and jobs held on it stay queued (clear with qdel).
ROOT=/projectnb/ds598ns/students/rsonalk/boundary
module load python3/3.12.4 cuda/13.2
source $ROOT/venv/bin/activate
export BOUNDARY_MODEL=${BOUNDARY_MODEL:-mistral-7b}
export HF_HOME=$ROOT/hf TMPDIR=$ROOT/tmp HF_HUB_OFFLINE=1 VLLM_WORKER_MULTIPROC_METHOD=spawn PYTHONIOENCODING=utf-8
export XDG_CACHE_HOME=$ROOT/cache VLLM_CACHE_ROOT=$ROOT/cache/vllm TORCHINDUCTOR_CACHE_DIR=$ROOT/cache/inductor \
       TRITON_CACHE_DIR=$ROOT/cache/triton VLLM_NO_USAGE_STATS=1 DO_NOT_TRACK=1 \
       VLLM_USE_FLASHINFER_SAMPLER=0 FLASHINFER_WORKSPACE_BASE=$ROOT/cache
cd $ROOT/mistral_replication
command -v nvidia-smi >/dev/null && nvidia-smi --query-gpu=name,memory.total --format=csv 2>/dev/null
echo "BOUNDARY_MODEL=$BOUNDARY_MODEL"
echo "+ $1"
eval "$1" || { echo "FAILED (exit $?)"; exit 100; }
