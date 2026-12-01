#!/bin/bash
set -eu
stage=/projectnb/ds598ns/students/ysib/boundary/code2/scale/attn_toy_20261201
cd "$stage"
if [[ ! -s toy.job ]]; then
  for attempt in 1 2 3; do
    if job=$(qsub -terse -N bcv4_toy -l h_rt=00:35:00 -o "$stage/toy.log" "$stage/toy_job.sh"); then
      printf '%s\n' "$job" > toy.job
      break
    fi
    if timeout 12 qstat -u ysib | grep -Eq '[[:space:]]bcv4_toy[[:space:]]'; then
      timeout 12 qstat -u ysib | awk '$3 == "bcv4_toy" { print $1; exit }' > toy.job
      break
    fi
    sleep 5
  done
fi
printf "8B lens pilot job: "; cat toy.job
root=/projectnb/ds598ns/students/ysib/boundary
timeout 12 qstat -u ysib || true
if [ -f "$root/code2/scale/order_v3/summary.txt" ]; then
  head -40 "$root/code2/scale/order_v3/summary.txt"
fi
