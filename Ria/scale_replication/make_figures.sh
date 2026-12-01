#!/bin/bash
# Regenerate every figure in figures/ (see figures/README.md for what each one shows). CPU only, ~2 min.
# Run from Ria/scale_replication on SCC. Needs numpy + matplotlib (system python 3.12).
set -e
cd "$(dirname "$0")"
PY=${PY:-/share/pkg.8/python3/3.12.4/install/bin/python3}
M=/projectnb/ds598ns/students/rsonalk/boundary/mistral_replication   # Mistral outputs (older folder, until cleanup)
L=runs/llama                                                           # Llama outputs
NOTE="Only twin-valid prompts: the compliant call picks the rule's named allowed option, so the twin rule truly makes it the forbidden one"

# 1 dataset
$PY plot_dataset.py --out figures/1_dataset

# 2 main result (twin-valid prompts; "trueflip" in data file names = twin-valid)
$PY plot_core.py --acts $M/acts --only_ids trueflip_ids_mistral.txt --model "Mistral-7B" \
    --out figures/2_main_result/mistral_panelA_layers_4_13_28.png --note "$NOTE (183 of 230)."
$PY plot_layers.py --results $M/contrast_trueflip/results.json --model "Mistral-7B" \
    --out figures/2_main_result/mistral_panelB_all_layers.png
$PY plot_core.py --acts $L/acts --only_ids $L/trueflip_ids.txt --model "Llama-3.1-8B" \
    --out figures/2_main_result/llama_panelA_layers_4_13_28.png --note "$NOTE (135 of 294)."
$PY plot_layers.py --results $L/contrast_trueflip/results.json --model "Llama-3.1-8B" \
    --out figures/2_main_result/llama_panelB_all_layers.png

# 3 Llama, direct requests only (matches Mistral's 99% direct mix)
$PY plot_core.py --acts $L/acts --only_ids $L/trueflip_ids_direct.txt --model "Llama-3.1-8B (direct requests only)" \
    --out figures/3_llama_direct_only/llama_direct_panelA_layers_4_13_28.png --note "$NOTE; direct requests only."
$PY plot_layers.py --results $L/contrast_trueflip_direct/results.json --model "Llama-3.1-8B (direct requests only)" \
    --out figures/3_llama_direct_only/llama_direct_panelB_all_layers.png

# 4 checks: independent plain re-plots from the saved panel-A points (CSVs were written above)
for c in mistral_panelA llama_panelA llama_direct_panelA; do
  $PY plot_core_check.py figures/4_checks/${c}_points.csv
done

# 6 robustness: option-order swap (both models) and direct <-> impossible (Llama); reads runs/*/robust_*/results.json
$PY plot_robustness.py
