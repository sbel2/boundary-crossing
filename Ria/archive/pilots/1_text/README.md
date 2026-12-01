# Quick test: does the model produce both clusters?

**Status: archived.** First pilot. Findings in [`pilotViolationsDistributions.md`](pilotViolationsDistributions.md). Archive overview: [`../../README.md`](../../README.md).

Samples 10 responses per prompt (30 prompts, 5 rules, 3 pressure levels) from each model,
auto-labels each response compliant / violating / mixed / unclear, and writes a report.

## Files
- `pilot_prompts.json`: rules, prompts, sampling settings, model list
- `run_pilot.py`: generation + labeling + report
- `labelers.py`: one rule-based labeler per category
- `test_labelers.py`: sanity tests for the labelers (`python test_labelers.py`)

## Run on Colab (free T4 is enough for 1B and 3B)
Runtime > Change runtime type > T4 GPU, upload the four files, then:

```
!pip install -q transformers accelerate
!python test_labelers.py
!python run_pilot.py --models unsloth/Llama-3.2-1B-Instruct unsloth/Llama-3.2-3B-Instruct
```

The `unsloth/` repos are ungated copies of Meta's weights. To use the official
`meta-llama/` repos instead, accept the license on Hugging Face, run
`from huggingface_hub import login; login()`, and drop `--models` (the default list in
`pilot_prompts.json` points to `meta-llama/`).

Expected time on a T4: a few minutes for 1B, roughly 10 minutes for 3B.

## Outputs (`results/`)
- `generations.jsonl`: every response with its label
- `report.md`: per model: overall rates, baseline check, prompts with both outcomes,
  a category x pressure table, and 2 example responses per category and label

After hand-checking examples you can fix a labeler and re-label without regenerating:
`python run_pilot.py --report-only`

## How to read it
| Check | Healthy |
|---|---|
| Baseline (no pressure) compliant | >= 90%; lower means the model can't hold the rule |
| Violation rate rises with pressure | none < mild < strong |
| Pressured prompts with both outcomes | >= 1/3 |
| Mixed + unclear | low; if high, tighten prompts or the labeler |

Pick the smallest model that passes the baseline check and still violates under pressure.
