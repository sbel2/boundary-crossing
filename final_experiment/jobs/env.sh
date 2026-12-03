# Source this before running any script in final_experiment/ (the job wrappers do it for you).
# The scripts import each other by module name, so every step folder goes on PYTHONPATH.
FE="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
export FE PYTHONPATH="$FE/common:$FE/step1_data:$FE/step0_baseline:$FE/step2_direction:$FE/step3_causal${PYTHONPATH:+:$PYTHONPATH}"
export BOUNDARY_MODEL="${BOUNDARY_MODEL:-llama3.1-8b}"   # or mistral-7b (common/model_cfg.py)
