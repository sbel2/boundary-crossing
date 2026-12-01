#!/bin/bash
cd /projectnb/ds598ns/students/ysib/boundary/code2/scale || exit 1
date
timeout 10 qstat -u ysib | awk 'NR <= 2 || $1 == 9049752 || $1 == 9048060'
for f in attn_toy_20261201/attention/report/summary.txt order_v3/summary.txt; do
  if test -s "$f"; then echo "$f ready"; else echo "$f pending"; fi
done
