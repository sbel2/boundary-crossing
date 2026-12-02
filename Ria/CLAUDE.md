# CLAUDE.md: context for Claude Code in Ria/

## Project
DS 598 research project (Yan "Stella" Si and Ria Sonalker): how do tool-calling LLM agents represent an operator
rule, and why do they cross it anyway? Method precedent: Zhao et al., arXiv 2507.11878 (NeurIPS 2025).
Map of this folder: `README.md`. Only `Ria/` is Ria's; do not edit `../Stella/` or `../data.md`.

## Current work
- `baseline_no_pressure/` (called "Step 0" in file names): no-pressure rule following, 3 models. Finding: models
  state the rule correctly and still break it.
- `scale_replication/`: main result. Stella's scale pipeline ported to Mistral-7B, compared with Llama-3.1-8B.
  Analysis: `contrast_analysis.py` (status axis vs naive diff-in-means vs token axis, twin-valid prompts).
- `archive/`: old pilots and the Stage 1 probing pipeline. Do not build on it.

## Conventions
- Every output is one tool call; labels come from the call (violation / compliant / refusal / malformed).
- Twin control: the same call must flip label when the rule is flipped. Use twin-valid ("trueflip") prompts only.
- Split train / test by environment, never by sample.
- Directions can't be compared across models, only metrics.
- Pass prompts to vLLM as token ids (single BOS).
- Readable is not used: no causal claims without steering or ablation.
- SCC GPU jobs are always charged to `-P ds598ns`.

## Data not in git
Activations, raw samples, venv and caches live on SCC under `/projectnb/ds598ns/students/rsonalk/boundary/`
and in `scale_replication/runs/` (gitignored). Never commit `.npy` activations or raw sample `.jsonl` files.
The manuscript is in Overleaf; `manuscript/` is gitignored.
