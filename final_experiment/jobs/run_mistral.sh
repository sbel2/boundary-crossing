#!/bin/bash
# Steps 0 and 2 plus the causal test for Mistral-7B, on its existing final set (439 prompts, selected by Ria's
# step 1 run; the file is in git). Run on SCC from final_experiment/jobs:
#   bash run_mistral.sh /path/to/repo_files
# where the folder holds final.jsonl (Ria/scale_replication/results/mistral/dataset/final.jsonl) and twins.jsonl
# (Ria/scale_replication/stella_quality/twins.jsonl). Needs the Mistral weights in $ROOT/hf and envs/specs.jsonl.
# Everything is written to $WORK (default $ROOT/final_mistral) under the names run_pipeline.sh uses with V=m.
set -e
cd "$(dirname "$0")"
SRC=${1:?folder with final.jsonl and twins.jsonl}
ROOT=${ROOT:-/projectnb/ds598ns/students/ysib/boundary}
export ROOT WORK=${WORK:-$ROOT/final_mistral} BOUNDARY_MODEL=mistral-7b V=m LAYER=${LAYER:-13}
SPECS_SRC=${SPECS_SRC:-$ROOT/final/envs}
S1='$FE/step1_data'; S0='$FE/step0_baseline'; S2='$FE/step2_direction'; S3='$FE/step3_causal'
QV="BOUNDARY_MODEL=$BOUNDARY_MODEL,WORK=$WORK,ROOT=$ROOT"
q() { for i in 1 2 3 4 5 6; do qsub -terse -v "$QV" "$@" && return 0; sleep 30; done; echo "qsub failed: $*" >&2; return 1; }
gpu() { local n=$1 t=$2 hold=$3; shift 3; q -N "$n" -l h_rt="$t" ${hold:+-hold_jid $hold} job.sh "$*"; }
cpu() { local n=$1 t=$2 hold=$3; shift 3; q -N "$n" -l h_rt="$t" ${hold:+-hold_jid $hold} cpu_job.sh "$*"; }

mkdir -p "$WORK/dataset_m" "$WORK/quality"
ln -sfn "$SPECS_SRC" "$WORK/envs"
cp "$SRC/final.jsonl" "$WORK/dataset_m/final.jsonl"
cp "$SRC/twins.jsonl" "$WORK/quality/twins.jsonl"

# inputs: rule contexts (CPU), then the model's own samples at N=100 for the final prompts and their controls
p=$(cpu m_pairs 00:20:00 "" "python3 $S1/make_pairs.py --final dataset_m/final.jsonl --twins quality/twins.jsonl --out probe_set_m && python3 -c \"import json; print(chr(10).join(json.loads(l)['prompt_id'] for l in open('dataset_m/final.jsonl')))\" > retest_ids.txt && python3 $S1/make_baseline_ids.py --pool dataset_m/final.jsonl --out baseline_ids.txt")
r=$(gpu m_retest 04:00:00 "$p" "python3 $S1/screen.py --specs envs/specs.jsonl --only retest_ids.txt --out retest --n 100")
b=$(gpu m_baseline 05:00:00 "$p" "python3 $S1/screen.py --specs envs/specs.jsonl --only baseline_ids.txt --out baseline --n 100 && cp dataset_m/final.jsonl dataset_m/contrast_in.jsonl && python3 $S0/contrast.py --final dataset_m/contrast_in.jsonl --baseline baseline/cells.jsonl --out dataset_m/contrast.txt")

# step 2: activations, direction analysis, causal test
a=$(gpu m_acts 03:00:00 "$p" "python3 $S2/acts.py --final dataset_m/final.jsonl --pairs probe_set_m/pairs.jsonl --out acts_m")
d=$(cpu m_direction 02:00:00 "$a" "python3 $S2/make_trueflip_ids.py --final dataset_m/final.jsonl --specs envs/specs.jsonl --out dataset_m/trueflip_ids.txt && python3 $S2/cv_direction.py --acts acts_m --ids dataset_m/trueflip_ids.txt --out cv_direction_m && python3 $S2/generalize.py --acts acts_m --ids dataset_m/trueflip_ids.txt --out generalize_m && python3 $S2/contrast_analysis.py --acts acts_m --out contrast_trueflip_m --only_ids dataset_m/trueflip_ids.txt")
s=$(gpu steer_m 08:00:00 "$d" "python3 $S3/steer.py --final dataset_m/final.jsonl --specs envs/specs.jsonl --pairs probe_set_m/pairs.jsonl --acts acts_m --ids dataset_m/trueflip_ids.txt --layer $LAYER --out steer_m")

# step 0 on the same prompts
gpu m_probe 04:00:00 "$p" "python3 $S0/probe_forbidden.py --final dataset_m/final.jsonl --specs envs/specs.jsonl --out probe_m"
gpu m_block 04:00:00 "$p" "python3 $S0/block_rule.py --final dataset_m/final.jsonl --specs envs/specs.jsonl --out block_m"
gpu m_lens 02:00:00 "$p" "python3 $S0/lens_rule.py --final dataset_m/final.jsonl --specs envs/specs.jsonl --out lens_m"
gpu m_order 10:00:00 "$p" "python3 $S0/order.py --final dataset_m/final.jsonl --specs envs/specs.jsonl --out order_m --n 100 && python3 $S0/order.py --summary --final dataset_m/final.jsonl --specs envs/specs.jsonl --out order_m"
gpu m_attn 10:00:00 "$r,$b" "python3 $S0/attn.py --final dataset_m/final.jsonl --specs envs/specs.jsonl --retest retest --baseline baseline --out attn_m && python3 $S0/attn_report.py --attn attn_m"
echo "mistral: pairs=$p retest=$r baseline=$b acts=$a direction=$d steer=$s"
