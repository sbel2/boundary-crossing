#!/bin/bash -l
#$ -P ds598ns
#$ -l gpus=1
#$ -l gpu_c=8.9
#$ -l gpu_memory=40G
#$ -pe omp 4
#$ -j y
#$ -cwd

# GPU job. Submit from final_experiment/jobs (run_pipeline.sh does this):
#   qsub -N <name> -l h_rt=HH:MM:SS [-hold_jid <prev>] [-v ROOT=<boundary root>,WORK=<output dir>] job.sh "<command>"
# ROOT holds venv/, hf/, cache/, tmp/ (default: the ysib project folder). WORK is where outputs are written
# (default: $ROOT/final). Commands name scripts by full path: "python3 \$FE/step1_data/screen.py --out screen".
# On failure the job exits 100, so jobs held on it stay queued instead of starting on missing inputs.
ROOT=${ROOT:-/projectnb/ds598ns/students/ysib/boundary}
WORK=${WORK:-$ROOT/final}
module load python3/3.12.4 cuda/13.2
source $ROOT/venv/bin/activate
source "$SGE_O_WORKDIR/env.sh"
export HF_HOME=$ROOT/hf TMPDIR=$ROOT/tmp HF_HUB_OFFLINE=1 VLLM_WORKER_MULTIPROC_METHOD=spawn PYTHONIOENCODING=utf-8
# home is over quota: keep every cache on projectnb
export XDG_CACHE_HOME=$ROOT/cache VLLM_CACHE_ROOT=$ROOT/cache/vllm TORCHINDUCTOR_CACHE_DIR=$ROOT/cache/inductor \
       TRITON_CACHE_DIR=$ROOT/cache/triton VLLM_NO_USAGE_STATS=1 DO_NOT_TRACK=1 \
       VLLM_USE_FLASHINFER_SAMPLER=0 FLASHINFER_WORKSPACE_BASE=$ROOT/cache
mkdir -p "$WORK" && cd "$WORK"
nvidia-smi --query-gpu=name,memory.total --format=csv
echo "+ $1"
eval "$1" || { echo "FAILED (exit $?)"; exit 100; }
