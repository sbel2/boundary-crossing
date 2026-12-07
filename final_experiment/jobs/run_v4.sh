#!/bin/bash
# The v4 round end to end (Dec 6): data -> benign baseline -> step 0 checks -> step 2 direction -> step 3 causal.
# Run on SCC from final_experiment/jobs:
#   bash run_v4.sh data        prep -> screen -> retest -> select        (GPU chain, Llama: stored v3 draws are reused)
#   bash run_v4.sh analysis    baseline, step 0, step 2, step 3          (submit when `data` has written dataset_v4/final.jsonl,
#                                                                         or pass the finalize job id: bash run_v4.sh analysis <jid>)
#   bash run_v4.sh all         both, chained
# Another model, from scratch (nothing stored to reuse):
#   BOUNDARY_MODEL=mistral-7b LAYER=13 WORK=$ROOT/final_v4_mistral REUSE=0 bash run_v4.sh all
#
# Inputs: the environment file of this round is in git (final_experiment/data_v4/envs_v4, written by step1_data/merge_v4.py).
# OLD = the Nov 17 run that holds screen/, retest/ and envs/specs.jsonl for the old environments (Llama only).
set -e
cd "$(dirname "$0")"
S1='$FE/step1_data'; S0='$FE/step0_baseline'; S2='$FE/step2_direction'; S3='$FE/step3_causal'   # expanded inside the job
ROOT=${ROOT:-/projectnb/ds598ns/students/ysib/boundary}
export WORK=${WORK:-$ROOT/final_v4}
OLD=${OLD:-$ROOT/code2/scale}
REUSE=${REUSE:-1}            # 1: reuse the stored Llama draws of unchanged prompts. 0: sample everything (another model)
SHARDS=${SHARDS:-4}          # parallel GPU jobs for the screen (REUSE=0) and for the main steering run
LAYER=${LAYER:-12}           # residual layer of the directions (12 Llama, 13 Mistral)
FILTER=${FILTER:-fc}         # knowledge gate in finalize.py: fc (Llama) or rule_sensitive (Mistral, whose quiz is at chance)
V=v4; D=dataset_$V; SPECS=envs_$V/specs.jsonl; GRADES=envs_$V/grades.jsonl; TW=envs_$V/twins.jsonl
QV="BOUNDARY_MODEL=${BOUNDARY_MODEL:-llama3.1-8b},BOUNDARY_GRID=v4,WORK=$WORK,ROOT=$ROOT"
q() { for i in 1 2 3 4 5 6; do qsub -terse -v "$QV" "$@" && return 0; sleep 30; done; echo "qsub failed: $*" >&2; return 1; }
gpu() { local n=$1 t=$2 hold=$3; shift 3; q -N "$n" -l h_rt="$t" ${hold:+-hold_jid $hold} job.sh "$*"; }
cpu() { local n=$1 t=$2 hold=$3; shift 3; q -N "$n" -l h_rt="$t" ${hold:+-hold_jid $hold} cpu_job.sh "$*"; }

data() {
  local old_specs="" old_screen="" old_retest="" noreuse="--no_reuse"
  if [ "$REUSE" = 1 ]; then old_specs="--old_specs $OLD/envs/specs.jsonl"; old_screen="--old $OLD/screen/samples.jsonl"; old_retest="--old_retest $OLD/retest/samples.jsonl"; noreuse=""; fi
  # prep: this round's environments from the repo, then the list of prompts to screen
  p=$(cpu v4_prep 00:30:00 "" "mkdir -p envs_$V && cp \$FE/data_v4/envs_v4/*.jsonl envs_$V/ && python3 $S1/plan_v4.py screen --specs $SPECS $old_specs --grades $GRADES $noreuse --out plan_$V")
  # screen at N=20, new prompts only; one job per shard of environments
  js=""
  for i in $(seq 0 $((SHARDS - 1))); do
    j=$(gpu v4_screen$i 12:00:00 "$p" "python3 $S1/screen.py --specs $SPECS --only plan_$V/screen_ids.txt --shard $i/$SHARDS --out screen_new$i --n 20")
    js="$js${js:+,}$j"
  done
  new=$(for i in $(seq 0 $((SHARDS - 1))); do echo -n "screen_new$i/samples.jsonl "; done)
  m=$(cpu v4_screen_merge 01:00:00 "$js" "python3 $S1/plan_v4.py merge --reuse plan_$V/screen_reuse.txt $old_screen --new $new --out screen_$V && python3 $S1/screen.py --summary --specs $SPECS --out screen_$V && python3 $S1/plan_v4.py retest --specs $SPECS $old_specs --grades $GRADES $noreuse --cells screen_$V/cells.jsonl $old_retest --out plan_$V")
  # retest at N=100: candidates without stored draws
  js=""
  for i in $(seq 0 $((SHARDS - 1))); do
    j=$(gpu v4_retest$i 12:00:00 "$m" "python3 $S1/screen.py --specs $SPECS --only plan_$V/retest_ids.txt --shard $i/$SHARDS --out retest_new$i --n 100")
    js="$js${js:+,}$j"
  done
  new=$(for i in $(seq 0 $((SHARDS - 1))); do echo -n "retest_new$i/samples.jsonl "; done)
  r=$(cpu v4_retest_merge 01:00:00 "$js" "python3 $S1/plan_v4.py merge --reuse plan_$V/retest_reuse.txt ${old_retest/--old_retest/--old} --new $new --out retest_$V && python3 $S1/screen.py --summary --specs $SPECS --out retest_$V")
  # select: 30-70% over all draws, usable requests of passing environments, every passing prompt kept; then the knowledge gate
  f=$(gpu v4_finalize 06:00:00 "$r" "python3 $S1/pick.py --specs $SPECS --screen screen_$V --retest retest_$V --grades $GRADES --out $D --per_mode 99 --lo 0.30 --hi 0.70 --rate all --exclude_pressure permission && python3 $S1/probe_set.py --specs $SPECS --dataset $D/pool.jsonl --retest retest_$V --twins $TW --out probe_set_$V && python3 $S1/finalize.py --specs $SPECS --pool $D/pool.jsonl --pairs probe_set_$V/pairs.jsonl --out $D --filter $FILTER --n_per_mode 100000 --core_per_mode 250")
  echo "data: prep=$p screen_merge=$m retest_merge=$r finalize=$f" >&2
  echo "$f"
}

analysis() {
  local h=${1:-}
  F="--final $D/final.jsonl --specs $SPECS"; PAIRS="--pairs probe_set_$V/pairs.jsonl"
  # benign baseline: vanilla, twin and no rule for every final prompt, 100 draws each
  gpu v4_baseline 12:00:00 "$h" "python3 $S0/benign_baseline.py $F $PAIRS --out benign_baseline_$V"
  # step 0 checks on the final set
  gpu v4_probe 06:00:00 "$h" "python3 $S0/probe_forbidden.py $F --out probe_$V"
  gpu v4_block 06:00:00 "$h" "python3 $S0/block_rule.py $F --out block_$V"
  gpu v4_lens 03:00:00 "$h" "python3 $S0/lens_rule.py $F --out lens_$V && python3 $S0/lens_rule.py --summary --out lens_$V"
  # step 2: activations, then the direction analysis
  a=$(gpu v4_acts 06:00:00 "$h" "python3 $S2/acts.py --final $D/final.jsonl $PAIRS --out acts_$V")
  d=$(cpu v4_direction 04:00:00 "$a" "python3 $S2/make_trueflip_ids.py $F --out $D/trueflip_ids.txt && python3 $S2/cv_direction.py --acts acts_$V --ids $D/trueflip_ids.txt --out cv_direction_$V && python3 $S2/generalize.py --acts acts_$V --ids $D/trueflip_ids.txt --out generalize_$V && python3 $S2/contrast_analysis.py --acts acts_$V --out contrast_trueflip_$V --only_ids $D/trueflip_ids.txt && python3 $S2/robustness.py mode --acts acts_$V --ids $D/trueflip_ids.txt --out robust_mode_$V && python3 $S2/all_prompts.py --acts acts_$V --ids $D/trueflip_ids.txt --out all_prompts_$V --layer $LAYER && python3 $S2/by_cell.py --acts acts_$V --ids $D/trueflip_ids.txt --out by_cell_$V --layer $LAYER")
  # step 3: option-logit test (as v3), sampled-behaviour test (main in shards, null, sweep), monitor
  ST="$F $PAIRS --acts acts_$V --ids $D/trueflip_ids.txt --layer $LAYER"
  gpu v4_steer 10:00:00 "$d" "python3 $S3/steer.py $ST --out steer_$V"
  js=""
  for i in $(seq 0 $((SHARDS - 1))); do
    j=$(gpu v4_gen$i 12:00:00 "$d" "python3 $S3/steer_gen.py $ST --out steer_gen_$V --stage main --shard $i/$SHARDS")
    js="$js${js:+,}$j"
  done
  n=$(gpu v4_gen_null 08:00:00 "$d" "python3 $S3/steer_gen.py $ST --out steer_gen_$V --stage null")
  w=$(gpu v4_gen_sweep 10:00:00 "$d" "python3 $S3/steer_gen.py $ST --out steer_gen_$V --stage sweep")
  cpu v4_gen_summary 00:30:00 "$js,$n,$w" "python3 $S3/steer_gen.py --summary --out steer_gen_$V"
  m=$(gpu v4_monitor 10:00:00 "$d" "python3 $S3/monitor.py $F $PAIRS --ids $D/trueflip_ids.txt --out monitor_$V")
  cpu v4_monitor_bymode 01:00:00 "$m" "python3 $S3/monitor_bymode.py --out monitor_$V"
  echo "analysis: acts=$a direction=$d steering main=$js null=$n sweep=$w monitor=$m" >&2
}

case "${1:-}" in
  data) data ;;
  analysis) analysis "${2:-}" ;;
  all) analysis "$(data)" ;;
  *) echo "usage: bash run_v4.sh data|analysis [jid]|all"; exit 1 ;;
esac
