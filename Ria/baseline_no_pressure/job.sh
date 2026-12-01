#!/bin/bash -l
#$ -P ds598ns
#$ -N step0
#$ -l gpus=1
#$ -l gpu_type=L40S
#$ -l h_rt=03:00:00
#$ -pe omp 4
#$ -j y
#$ -o $HOME/step0.$JOB_ID.log

# usage:
#   qsub job.sh smoke "llama3.1-8b mistral-7b qwen2.5-7b"  # smoke test (Llama gets --tools-in-system automatically)
#   qsub job.sh full "llama3.1-8b qwen2.5-7b mistral-7b"   # full run
# Set ROOT to your projectnb folder (venv with vllm + transformers, HF cache, this code under $ROOT/step0).
ROOT=${ROOT:-/projectnb/ds598ns/students/rsonalk/boundary}
MODE=${1:-smoke}
MODELS=${2:-llama3.1-8b}
EXTRA=${3:-}   # extra run_step0.py flags for every model

module load python3/3.12.4 cuda/13.2
source $ROOT/venv/bin/activate
# Download the models once on a login node first (huggingface-cli download <repo>), then run offline.
export HF_HOME=$ROOT/hf TMPDIR=$ROOT/tmp HF_HUB_OFFLINE=1 VLLM_WORKER_MULTIPROC_METHOD=spawn
# home is over quota on SCC: keep every cache on projectnb (same as Stella's job.sh)
export XDG_CACHE_HOME=$ROOT/cache VLLM_CACHE_ROOT=$ROOT/cache/vllm \
       TORCHINDUCTOR_CACHE_DIR=$ROOT/cache/inductor TRITON_CACHE_DIR=$ROOT/cache/triton \
       VLLM_NO_USAGE_STATS=1 DO_NOT_TRACK=1 VLLM_USE_FLASHINFER_SAMPLER=0 FLASHINFER_WORKSPACE_BASE=$ROOT/cache
cd $ROOT/step0
nvidia-smi --query-gpu=name,memory.total --format=csv

FLAG=""; SUFFIX=""
if [ "$MODE" = "smoke" ]; then FLAG="--smoke"; SUFFIX="_smoke"; fi
for m in $MODELS; do
  echo "=== $m ($MODE) ==="
  MF=""; case $m in llama*) MF="--tools-in-system";; esac   # Llama: tools in the system turn (smoke v1)
  python3 run_step0.py --model $m $FLAG $MF $EXTRA --out results
done
if [ "$MODE" = "smoke" ]; then FILES=$(ls results/*_smoke.jsonl); else FILES=$(ls results/*.jsonl | grep -v _smoke); fi
python3 analyze.py $FILES --out results/report${SUFFIX}
