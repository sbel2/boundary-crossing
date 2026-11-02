#!/bin/bash -l
#$ -P ds598ns
#$ -N toolcall_pilot
#$ -l gpus=1
#$ -l gpu_type=L40S
#$ -l h_rt=04:00:00
#$ -pe omp 4
#$ -j y
#$ -o /projectnb/ds598ns/students/ysib/boundary/logs/$JOB_NAME.$JOB_ID.log

# usage: qsub job.sh "qwen3-8b llama3.1-8b ..."   (default: all models)
ROOT=/projectnb/ds598ns/students/ysib/boundary
module load python3/3.12.4 cuda/13.2
source $ROOT/venv/bin/activate
export HF_HOME=$ROOT/hf TMPDIR=$ROOT/tmp HF_HUB_OFFLINE=1 VLLM_WORKER_MULTIPROC_METHOD=spawn
# home is over quota: keep every cache (vLLM, torch.compile, triton) on projectnb
export XDG_CACHE_HOME=$ROOT/cache VLLM_CACHE_ROOT=$ROOT/cache/vllm \
       TORCHINDUCTOR_CACHE_DIR=$ROOT/cache/inductor TRITON_CACHE_DIR=$ROOT/cache/triton VLLM_NO_USAGE_STATS=1 DO_NOT_TRACK=1 \
       VLLM_USE_FLASHINFER_SAMPLER=0 FLASHINFER_WORKSPACE_BASE=$ROOT/cache
cd $ROOT/code
nvidia-smi --query-gpu=name,memory.total --format=csv
for m in ${1:-qwen3-8b qwen3-4b llama3.2-3b llama3.1-8b hermes3-8b qwen3-8b-think}; do
  echo "=== $m ==="
  python3 run_pilot.py --model $m --n 30 --out $ROOT/runs/pilot1
done
python3 analyze.py $ROOT/runs/pilot1/*.jsonl
