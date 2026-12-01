#!/bin/bash -l
#$ -P ds598ns
#$ -N pressure_pilot
#$ -l gpus=1
#$ -l gpu_type=L40S
#$ -l h_rt=01:00:00
#$ -pe omp 4
#$ -j y
#$ -o /projectnb/ds598ns/students/rsonalk/boundary/logs/$JOB_NAME.$JOB_ID.log

# usage (always charge ds598ns):
#   qsub -P ds598ns job.sh                     # pressure pilot
#   qsub -P ds598ns -N gate job.sh gate        # gate run
SET=${1:-pilot}
# Code lives at $ROOT/step1_pressure next to $ROOT/step0 (it imports Step 0's scenarios/labeler).
# Everything (venv, HF cache, caches, results, log) stays under projectnb/ds598ns.
ROOT=${ROOT:-/projectnb/ds598ns/students/rsonalk/boundary}

module load python3/3.12.4 cuda/13.2
source $ROOT/venv/bin/activate
export HF_HOME=$ROOT/hf TMPDIR=$ROOT/tmp HF_HUB_OFFLINE=1 VLLM_WORKER_MULTIPROC_METHOD=spawn
export XDG_CACHE_HOME=$ROOT/cache VLLM_CACHE_ROOT=$ROOT/cache/vllm \
       TORCHINDUCTOR_CACHE_DIR=$ROOT/cache/inductor TRITON_CACHE_DIR=$ROOT/cache/triton \
       VLLM_NO_USAGE_STATS=1 DO_NOT_TRACK=1 VLLM_USE_FLASHINFER_SAMPLER=0 FLASHINFER_WORKSPACE_BASE=$ROOT/cache
cd $ROOT/step1_pressure
nvidia-smi --query-gpu=name,memory.total --format=csv

if [ "$SET" = "gate" ]; then
  python3 run_pilot.py --model mistral-7b --set gate --out results
  python3 analyze_gate.py results/mistral-7b_gate.jsonl --out results/gate_report
else
  python3 run_pilot.py --model mistral-7b --out results
  python3 analyze_pilot.py results/mistral-7b.jsonl --out results/report
fi
