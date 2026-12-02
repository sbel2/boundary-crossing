#!/bin/bash
# CPU analysis of Llama activations (runs/llama/acts), same steps as for Mistral:
#   twin-valid ("trueflip") ids (all, and direct-only) -> contrast_analysis. Figures: make_figures.sh.
# Run from Ria/scale_replication with a python that has numpy + matplotlib (system python 3.12 on SCC).
set -e
PY=${PY:-/share/pkg.8/python3/3.12.4/install/bin/python3}
L=runs/llama
$PY make_trueflip_ids.py --final $L/inputs/final.jsonl --specs $L/inputs/specs.jsonl --out $L/trueflip_ids.txt
grep "/direct" $L/trueflip_ids.txt > $L/trueflip_ids_direct.txt
echo "direct-only true-flip prompts: $(wc -l < $L/trueflip_ids_direct.txt)"
for v in "" "_direct"; do
  $PY contrast_analysis.py --acts $L/acts --out $L/contrast_trueflip$v --only_ids $L/trueflip_ids$v.txt
done
# figures: bash make_figures.sh
