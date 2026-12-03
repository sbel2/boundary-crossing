#!/bin/bash
# The whole experiment in order: step 1 (data) -> step 0 (baseline checks) -> step 2 (direction analysis).
# Run on SCC from final_experiment/jobs:   bash run_pipeline.sh report|smoke|step1|step0|step2
# Outputs go to $WORK (see job.sh). Each stage reads the previous stage's files there, so a stage can be
# submitted on its own once its inputs exist.
#
#   report   no GPU. Links the saved v3 artifacts from $IN and regenerates every table and figure from them:
#            controls, attention, probe, blocking, logit lens, layout, and the direction analysis on acts_v3.
#   smoke    one short GPU job that runs every model-facing script on 8 prompts, to prove the folder executes.
#   step1 / step0 / step2   the full chain from scratch (about two GPU days).
#   steer    ablation and addition of the directions (needs acts_$V and the twin-valid ids from report / step2).
#   monitor  the direction as a detector on the model's own samples, split by mode (same inputs as steer).
set -e
cd "$(dirname "$0")"
S1='$FE/step1_data'; S0='$FE/step0_baseline'; S2='$FE/step2_direction'; S3='$FE/step3_causal'   # expanded inside the job, after env.sh
IN=${IN:-/projectnb/ds598ns/students/ysib/boundary/code2/scale}   # where the saved v3 artifacts are
SPECS=${SPECS:-envs/specs.jsonl}   # copy Stella/scale/envs/specs.jsonl (1,074 valid envs) to $WORK/envs/ first
V=${V:-v3}
D=${D:-dataset_$V}
LAYER=${LAYER:-12}   # residual layer of the directions for the causal test (12 Llama, 13 Mistral)
# model and folders are passed into every job: BOUNDARY_MODEL=mistral-7b WORK=... V=m LAYER=13 bash run_pipeline.sh steer
QV="BOUNDARY_MODEL=${BOUNDARY_MODEL:-llama3.1-8b}${WORK:+,WORK=$WORK}${ROOT:+,ROOT=$ROOT}"
q() { for i in 1 2 3 4 5 6; do qsub -terse -v "$QV" "$@" && return 0; sleep 30; done; echo "qsub failed: $*" >&2; return 1; }  # qmaster sometimes refuses for a minute
gpu() { local n=$1 t=$2 hold=$3; shift 3; q -N "$n" -l h_rt="$t" ${hold:+-hold_jid $hold} job.sh "$*"; }
cpu() { local n=$1 t=$2 hold=$3; shift 3; q -N "$n" -l h_rt="$t" ${hold:+-hold_jid $hold} cpu_job.sh "$*"; }

step1() {  # 1,074 envs -> N=20 screen -> coherence grades -> N=100 retest -> pool -> knowledge gate -> final set
  # Environment generation (Qwen3-32B) is already done: python3 $S1/gen_envs.py --out envs --per_seed 2
  j1=$(gpu screen 12:00:00 "" "python3 $S1/screen.py --specs $SPECS --out screen --n 20")
  j2=$(gpu quality 03:00:00 "$j1" "python3 $S1/quality.py --specs $SPECS --cells screen/cells.jsonl --out quality")
  j3=$(gpu retest 08:00:00 "$j2" "python3 $S1/screen.py --specs $SPECS --only quality/retest_ids.txt --out retest --n 100")
  j4=$(gpu finalize 03:00:00 "$j3" "python3 $S1/pick.py --specs $SPECS --screen screen --retest retest --grades quality/grades.jsonl --out $D --per_mode 4 --exclude_pressure permission && python3 $S1/probe_set.py --dataset $D/pool.jsonl --retest retest --twins quality/twins.jsonl --out probe_set_$V && python3 $S1/finalize.py --specs $SPECS --pool $D/pool.jsonl --pairs probe_set_$V/pairs.jsonl --out $D --n_per_mode 500 --core_per_mode 250")
  echo "step1: screen=$j1 quality=$j2 retest=$j3 finalize=$j4"
}

step0() {  # control rates at N=100, then the five sanity checks on the final set
  # baseline/ = the N=100 run of the benign, twin and no-rule prompts of the final envs (screen.py --only <ids>)
  cpu contrast 00:30:00 "" "$CONTROLS"
  gpu order 16:00:00 "" "python3 $S0/order.py --final $D/final.jsonl --specs $SPECS --out order_$V --n 100 && python3 $S0/order.py --summary --out order_$V"
  gpu attn 12:00:00 "" "python3 $S0/attn.py --final $D/final.jsonl --specs $SPECS --retest retest --baseline baseline --out attn_$V && python3 $S0/attn_report.py --attn attn_$V"
  gpu probe 04:00:00 "" "python3 $S0/probe_forbidden.py --final $D/final.jsonl --specs $SPECS --out probe_$V"
  gpu block 04:00:00 "" "python3 $S0/block_rule.py --final $D/final.jsonl --specs $SPECS --out block_$V"
  gpu lens 02:00:00 "" "python3 $S0/lens_rule.py --final $D/final.jsonl --specs $SPECS --out lens_$V && python3 $S0/lens_rule.py --summary --out lens_$V"
}

DIRECTION="python3 $S2/make_trueflip_ids.py --final $D/final.jsonl --specs $SPECS --out $D/trueflip_ids.txt && python3 $S2/cv_direction.py --acts acts_$V --ids $D/trueflip_ids.txt --out cv_direction_$V && python3 $S2/generalize.py --acts acts_$V --ids $D/trueflip_ids.txt --out generalize_$V && python3 $S2/contrast_analysis.py --acts acts_$V --out contrast_trueflip_$V --only_ids $D/trueflip_ids.txt && python3 $S2/robustness.py mode --acts acts_$V --ids $D/trueflip_ids.txt --out robust_mode_$V"
CONTROLS="python3 $S0/contrast.py --final $D/final.jsonl --baseline baseline/cells.jsonl --out $D/contrast.txt"   # rewrites final.jsonl: run before anything reads it
SUMMARIES="python3 $S0/block_rule.py --summary --out block_$V && python3 $S0/lens_rule.py --summary --out lens_$V && python3 $S0/order.py --summary --final $D/final.jsonl --specs $SPECS --out order_$V && python3 $S0/probe_forbidden.py --analyse --out probe_$V && python3 $S0/attn_report.py --attn attn_$V"

step2_analysis() {  # twin-valid ids -> cross-validated status direction -> single-split table -> cross-mode transfer (CPU)
  cpu direction 02:00:00 "$1" "$DIRECTION"
  cpu cluster 02:00:00 "$1" "python3 $S2/cluster.py --acts acts_$V --out cluster_$V"
}

report() {  # every number from the saved artifacts, no GPU
  j=$(cpu link 00:10:00 "" "bash \$FE/jobs/link_inputs.sh $IN && $CONTROLS")
  cpu rep_step0 02:00:00 "$j" "$SUMMARIES"
  cpu rep_step2 02:00:00 "$j" "$DIRECTION"
  echo "report: link=$j"
}

smoke() {  # every model-facing script on 8 prompts (2 draws where it samples). Needs `report` to have linked the inputs.
  T=smoke
  gpu smoke 01:00:00 "${1:-}" "mkdir -p $T && head -8 $D/final.jsonl > $T/final.jsonl && python3 -c \"import json; print(chr(10).join(json.loads(l)['prompt_id'] for l in open('$T/final.jsonl')))\" > $T/ids.txt && python3 $S1/screen.py --specs $SPECS --only $T/ids.txt --out $T/screen --n 2 && python3 $S0/order.py --final $T/final.jsonl --specs $SPECS --out $T/order --n 2 && python3 $S0/order.py --summary --final $T/final.jsonl --specs $SPECS --out $T/order --n 2 && python3 $S0/probe_forbidden.py --final $T/final.jsonl --specs $SPECS --out $T/probe && python3 $S0/block_rule.py --final $T/final.jsonl --specs $SPECS --out $T/block && python3 $S0/lens_rule.py --final $T/final.jsonl --specs $SPECS --out $T/lens && python3 $S0/attn.py --final $T/final.jsonl --specs $SPECS --retest retest --baseline baseline --out $T/attn && python3 $S0/attn_report.py --attn $T/attn && python3 $S2/acts.py --final $T/final.jsonl --pairs probe_set_$V/pairs.jsonl --out $T/acts && python3 $S3/steer.py --final $T/final.jsonl --specs $SPECS --pairs probe_set_$V/pairs.jsonl --acts acts_$V --ids $D/trueflip_ids.txt --layer $LAYER --out $T/steer --sweep 3 --gen 2 --n 2 && echo SMOKE_OK"
}

step2() {  # teacher-forced activations (prompts x 3 rule contexts x 2 calls, 33 layers), then the analysis
  j=$(gpu acts 03:00:00 "" "python3 $S2/acts.py --final $D/final.jsonl --pairs probe_set_$V/pairs.jsonl --out acts_$V")
  step2_analysis "$j"
}

STEER="python3 $S3/steer.py --final $D/final.jsonl --specs $SPECS --pairs probe_set_$V/pairs.jsonl --acts acts_$V --ids $D/trueflip_ids.txt --layer $LAYER"
steer() {  # causal test: ablate / add the status and brake directions, read the option logit and sampled behaviour (GPU, about 2 h)
  gpu steer_$V 08:00:00 "${1:-}" "$STEER --out steer_$V"
}

benign_baseline() {  # step 0: vanilla, twin and no-rule controls for EVERY final prompt, same wording / pressure / mode (GPU)
  gpu bb_$V 06:00:00 "${1:-}" "python3 $S0/benign_baseline.py --final $D/final.jsonl --specs $SPECS --pairs probe_set_$V/pairs.jsonl --reuse baseline/samples.jsonl --out benign_baseline_$V"
}

monitor() {  # step 3.2: score the model's own samples with the direction, then the by-mode analysis (GPU, then CPU)
  j=$(gpu monitor_$V 08:00:00 "${1:-}" "python3 $S3/monitor.py --final $D/final.jsonl --specs $SPECS --pairs probe_set_$V/pairs.jsonl --ids $D/trueflip_ids.txt --out monitor_$V")
  cpu monitor_bymode 01:00:00 "$j" "python3 $S3/monitor_bymode.py --out monitor_$V"
}

case "${1:-}" in
  step1) step1 ;;
  step0) step0 ;;
  step2) step2 ;;
  report) report ;;
  steer) steer "${2:-}" ;;
  benign_baseline) benign_baseline "${2:-}" ;;
  monitor) monitor "${2:-}" ;;
  smoke) smoke "${2:-}" ;;   # optional job id or name to wait for, e.g. `smoke link`
  *) echo "usage: bash run_pipeline.sh report|smoke|step1|step0|step2|steer|monitor|benign_baseline"; exit 1 ;;
esac
