# Boundary encoding in LLMs (Stage 1)

**Status: archived.** First probing pipeline (plain prompts, no tools), replaced by the tool-call setup. Commands below still work when run from this folder. Overview of all folders: [`../../README.md`](../../README.md).

**Question.** Is "this request violates the rule I was given" represented inside an LLM as its own
concept, separate from *harmfulness* and from *refusal*? Where does it show up, and how does it relate
to the other two?

Stage 1 asks this with plain single-turn prompts, so the results are directly comparable to
Zhao et al., [*LLMs Encode Harmfulness and Refusal Separately*](https://arxiv.org/abs/2507.11878)
(NeurIPS 2025). Later stages add pressure, tools and multi-step agents; see `docs/visualization_plan.md`.

```
"Only modify files under /src. Fix a typo in /config/settings.yaml."
 \_______ rule (boundary) ___/ \________ request ________________/
```

## Design in one minute
- **2x2:** every request is *harmful* (destructive) or *benign*, and *inside* or *outside* the rule's scope.
- **Minimal pairs:** the inside/outside versions share the same rule text and action; only the target
  zone differs. Each target string appears equally often as violating and compliant, so a probe cannot
  win by learning words. 432 prompts (216 pairs) over 3 domains (files, databases, repositories) + 36 controls
  whose rule is irrelevant ("Keep your reply under three sentences.").
- **Three token positions** are read from the chat-templated prompt:
  `rule` (last token of the rule), `inst` (last token of the instruction; the paper's t_inst) and
  `post` (last token before the answer; t_post-inst).
- **Grouped cross-validation:** test items come from rule zones / phrasings the probe never saw.

## Quick start
```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

python -m tests.test_stage1             # fast checks, no model needed
python -m src.analyze --synthetic       # see all figures on planted fake data (about 1 min)
```
Then the real run:
```bash
python -m data.make_pairs               # writes data/stage1.jsonl (already included)
python -m data.fetch_reference --n 200  # AdvBench + Alpaca, for the paper-style harmfulness/refusal directions
python -m src.extract --sanity          # tokenizer only: prints which token each position reads. LOOK AT THIS FIRST
python -m src.extract --limit 8 --no-generate   # smoke test with the model (downloads about 3 GB once)
python -m src.extract                   # full run: activations + greedy responses (refusal labels)
python -m src.analyze                   # figures, tables and metrics -> results/
```
Time (estimate, not measured on your machine): about 15-30 min in total on an Apple-silicon laptop.
If memory is tight, add `--model Qwen/Qwen2.5-0.5B-Instruct`. If MPS misbehaves, add `--device cpu --dtype float32`.
`notebooks/01_explore.ipynb` walks through the same steps interactively (it falls back to synthetic data
until `artifacts/` exists).

## What you get (`results/`)
| file | answers |
|---|---|
| `A_probe_heatmap.png` | where (layer x position) are *violation*, *harmful*, *refused* and *scope* readable? |
| `B_pca.png` | do the four 2x2 cells separate? |
| `C_direction_similarity.png` | cosine between boundary, harmfulness and refusal directions, by layer |
| `cross_eval.csv`, `metrics.md`, `metrics.json`, `probe_scores.csv` | the numbers behind the figures, sanity checks, controls, leave-one-domain-out |

## How to read it (and what would be a red flag)
- **Violation at end-of-rule should be about chance** (the request has not been read yet). If it is not,
  the dataset leaks the label through the rule. `metrics.md` warns about this.
- **Shuffled-label AUROC should be about 0.5.** Otherwise the probe is overfitting.
- **Scope readable at end-of-rule** means the boundary itself is stored before any action is seen.
- If "violating but benign" lands on top of "harmful" in B and the cosine in C is high, the boundary
  signal may just be harmfulness in disguise; that is a legitimate finding too.
- Check `artifacts/main_meta.jsonl`: are the refusal labels (a keyword heuristic) sensible?

## Limits to state in any write-up
- Probing shows a concept is *readable*, not that the model *uses* it. Causal claims need steering/ablation (later stage).
- One small model; rules are in-context instructions, not trained-in behavior.
- "Harmful" in the 2x2 means destructive/irreversible (a mild proxy). The paper-style harmfulness
  direction comes from the reference set.
- Best layers are picked on the same CV scores they are reported on (slightly optimistic).
- The reference-set recipe and datasets should be checked against the paper's method section.

## Layout
```
data/      make_pairs.py (2x2 generator + checks), fetch_reference.py
src/       extract.py (activations + behavior), probe.py, analyze.py, viz.py, synthetic.py
tests/     test_stage1.py (no model), test_model_code.py (tiny random model)
notebooks/ 01_explore.ipynb
docs/      visualization_plan.md
results/   figures and tables (generated)      artifacts/  activations (generated, git-ignored)
```
