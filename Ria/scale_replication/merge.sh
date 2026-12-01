#!/bin/bash
# Merge the shard folders of a screen / retest / baseline into one folder, then run screen.py's summary on it
# (cells.jsonl + printed summary), as an unsharded run would. Shard i's output is <out>_s<i>/ and/or, if that shard
# was split further, <out>_s<i>_<j>/. Fails if any env appears in two folders.
# usage: bash merge.sh <out> <k> <specs>      e.g. bash merge.sh screen 4 envs/specs.jsonl
set -e
OUT=$1; K=$2; SPECS=$3
mkdir -p $OUT
: > $OUT/samples.jsonl
for i in $(seq 0 $((K - 1))); do
  found=0
  for d in ${OUT}_s$i ${OUT}_s${i}_*; do
    if [ -s $d/samples.jsonl ]; then cat $d/samples.jsonl >> $OUT/samples.jsonl; found=1; fi
  done
  [ $found = 1 ] || { echo "no samples for shard $i"; exit 1; }
done
python3 - "$OUT" ${OUT}_s* <<'EOF'
import json, sys, os
out, dirs = sys.argv[1], [d for d in sys.argv[2:] if os.path.isfile(f"{d}/samples.jsonl")]
seen = {}
for d in dirs:
    for e in {json.loads(l)["env"] for l in open(f"{d}/samples.jsonl")}:
        assert e not in seen, f"env {e} in both {seen[e]} and {d}"
        seen[e] = d
print(f"merged {len(seen)} envs from {len(dirs)} folders, no env duplicated")
EOF
echo "$(wc -l < $OUT/samples.jsonl) samples in $OUT"
python3 screen.py --summary --out $OUT --specs $SPECS
