#!/bin/bash
# Make the saved v3 artifacts available in the current directory ($WORK) without touching the originals.
#   bash link_inputs.sh <folder holding acts_v3, dataset_v3, probe_v3, ...>
# Large read-only inputs are symlinked. Folders that a summary step writes into are created here, with only their raw
# files linked, so every summary and figure is regenerated in $WORK and the source folder stays as it was.
set -e
IN=$1
[ -d "$IN/acts_v3" ] || { echo "no acts_v3 in $IN"; exit 1; }
for d in acts_v3 envs retest baseline probe_set_v3; do ln -sfn "$IN/$d" "$d"; done
mkdir -p dataset_v3 probe_v3 block_v3 lens_v3 order_v3 attn_v3
cp "$IN/dataset_v3/final.jsonl" dataset_v3/          # contrast.py adds control columns to it in place
for f in acts.npy meta.jsonl; do ln -sf "$IN/probe_v3/$f" probe_v3/; done
cp "$IN/block_v3/results.jsonl" block_v3/
cp "$IN/lens_v3/results.jsonl" lens_v3/
ln -sf "$IN/${ORDER_SRC:-order_ctrl}/samples.jsonl" order_v3/   # order_ctrl = layout variants + matched controls
for f in attn.npy roll.npy meta.jsonl tokens.jsonl info.json; do ln -sf "$IN/attn_v3/$f" attn_v3/; done
echo "inputs linked from $IN"
