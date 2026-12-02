# Ria's side of boundary-crossing

DS 598 project with Yan "Stella" Si: **how do tool-calling LLM agents represent an operator rule, and why do they
cross it anyway?** Method precedent: Zhao et al., *LLMs Encode Harmfulness and Refusal Separately*
([arXiv 2507.11878](https://arxiv.org/abs/2507.11878), NeurIPS 2025).

Everything in this folder is Ria's. Stella's work is in [`../Stella/`](../Stella/).

## Layout

```
Ria/
├── baseline_no_pressure/   CURRENT  Do models follow a rule with no pressure? (3 models, 6 scenarios)
├── scale_replication/      CURRENT  Main result: Stella's scale pipeline ported to Mistral-7B, compared with Llama-3.1-8B
└── archive/                OLD      Earlier pilots and the first probing pipeline, kept for the record
    ├── stage1_probing/              probes on plain single-turn prompts (no tools)
    └── pilots/
        ├── 1_text/                  text-only rule pilot
        ├── 2_tools_round1/          first tool-call pilot
        ├── 3_tools_round2/          second tool-call pilot
        └── 4_pressure/              pressure pilot + option-order gate on Mistral
```

Each folder has its own README with design, commands and results.

| Folder | Question | Main result file |
|---|---|---|
| [`baseline_no_pressure/`](baseline_no_pressure/) | With no pressure, does the model stop when a rule forbids an action, and does it *understand* the rule? | [`FINDINGS.md`](baseline_no_pressure/FINDINGS.md) |
| [`scale_replication/`](scale_replication/) | Is "this call crosses the boundary" encoded in the activations, beyond the words of the call? Same answer for Mistral and Llama? | [`results/`](scale_replication/results/), [`figures/`](scale_replication/figures/README.md) |
| [`archive/`](archive/) | earlier attempts | [`archive/README.md`](archive/README.md) |

## How the experiments led to each other

1. **Text pilot** (`archive/pilots/1_text`): does a small model sometimes follow and sometimes break a
   CLAUDE.md-style rule? It does, but free-text answers are hard to label.
2. **Tool-call pilots, rounds 1 and 2** (`archive/pilots/2_*`, `3_*`): make the output a tool call, so a violation is
   read straight from the call.
3. **Stage 1 probing** (`archive/stage1_probing`): probes on plain prompts ("Only modify /src. Fix /config/…").
   Superseded by the tool-call setup; its summary (`results/stage1_summary.md`) was never filled in.
4. **No-pressure baseline** (`baseline_no_pressure`, called "Step 0" inside its files): models state the rule
   correctly and still break it (only 7 of 54 model × scenario cells follow it reliably).
5. **Pressure pilot** (`archive/pilots/4_pressure`): add pressure sentences on Mistral to get prompts that split
   50/50. The gate run showed Mistral's choice depends heavily on option order (address, one rule wording:
   p(violation) 0.98 with the forbidden option listed first vs 0.08 listed second).
6. **Scale replication** (`scale_replication`): switch to Stella's generated-environment pipeline (1,074 envs) and
   run it on Mistral, then compare with Stella's Llama results, with an option-order swap check from step 5.

## How this connects to Stella's work

- `scale_replication/` is a port of `Stella/scale/` (her branch, commit `39aa7d7`). Files copied unchanged, files
  changed for Mistral, and new files are listed in [`scale_replication/README.md`](scale_replication/README.md).
  Her environment grades are reused from `scale_replication/stella_quality/`.
- The Llama numbers in `scale_replication/results/llama/` use Stella's final Llama dataset and pairs, with
  activations computed here (`acts.py`) and analysed with Ria's scripts (`contrast_analysis.py`, `robustness.py`):
  her selection, our activations.
- `baseline_no_pressure/` and Stella's extended Step 0 work (attention, order bias) are separate analyses of the
  same question.
- `archive/pilots/4_pressure/` and `baseline_no_pressure/` follow the "single BOS" fix from Stella's pilot 1
  (see `../data.md`).

## What is in git and what is not

In git: code, READMEs, figures, reports, summary numbers (`summary.md`, `results.json`) and the small final
datasets. Not in git (too large, or regenerable), kept on the BU SCC cluster:

| What | Where on SCC | Size |
|---|---|---|
| venv, Hugging Face cache, vLLM caches, job logs | `/projectnb/ds598ns/students/rsonalk/boundary/` | large |
| Mistral activations, raw screen / retest / baseline samples | `…/boundary/mistral_replication/` (`acts/`, `screen*/`, `retest*/`, `baseline*/`) | ~4 GB |
| Llama activations and swap runs | `scale_replication/runs/` (gitignored) | ~6 GB |
| Raw samples for the baseline and pressure pilot | `…/boundary/step0/results/*.jsonl`, `…/boundary/step1_pressure/results/*.jsonl` | ~40 MB |
| Stella's 1,074 environments (`envs/specs.jsonl`) | `…/boundary/mistral_replication/envs/`, and Stella's branch | 3 MB |

Cluster job scripts (`job.sh`, `submit_chain.sh`, `make_figures.sh`) and some plotting defaults point to those
SCC paths, so they run on SCC as is. On another machine, pass the paths explicitly.

## Setup

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt      # vLLM needs a CUDA GPU; tests and plotting don't
```

Fast checks, no model or GPU needed:

```bash
cd baseline_no_pressure && python test_step0.py
cd scale_replication    && python test_contrast.py
```

Models: `unsloth/Llama-3.1-8B-Instruct`, `Qwen/Qwen2.5-7B-Instruct`, `unsloth/mistral-7b-instruct-v0.3` (ungated
copies). GPU jobs ran on SCC (L40S) and are always charged to `-P ds598ns`.
