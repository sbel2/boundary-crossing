#!/bin/bash
set -euo pipefail

SCALE=/projectnb/ds598ns/students/ysib/boundary/code2/scale
STAGE="$(cd "$(dirname "$0")" && pwd)"
FINAL="$SCALE/dataset_v3/final.jsonl"
SPECS="$SCALE/envs/specs.jsonl"
BASELINE="$SCALE/baseline/samples.jsonl"
for path in "$FINAL" "$SPECS" "$BASELINE" "$SCALE/job.sh"; do test -s "$path"; done

submit() {
    local name=$1
    shift
    local receipt="$STAGE/$name.job"
    if [[ ! -s "$receipt" ]]; then
        local id
        id=$(qsub -terse -N "$name" "$@" "$SCALE/job.sh" "$COMMAND")
        printf '%s\n' "$id" > "$receipt"
    fi
    cat "$receipt"
}

COMMAND="cd '$STAGE' && python3 order.py --phase draws --final '$FINAL' --specs '$SPECS' --out draws --n 100"
draws=$(submit bcv4_draw -l h_rt=06:00:00)
echo "fresh draws: $draws"
COMMAND="cd '$STAGE' && python3 attn.py --final '$FINAL' --specs '$SPECS' --fresh-samples draws/samples.jsonl --historical-benign '$BASELINE' --out attention && python3 attn_report.py --attn attention"
attention=$(submit bcv4_attn -hold_jid "$draws" -l h_rt=12:00:00)
echo "attention: $attention"
COMMAND="cd '$STAGE' && mkdir -p order && cp -n draws/samples.jsonl order/samples.jsonl && python3 order.py --phase order --final '$FINAL' --specs '$SPECS' --out order --n 100"
order=$(submit bcv4_order -hold_jid "$draws" -l h_rt=16:00:00)
echo "order: $order"
qstat -u ysib
