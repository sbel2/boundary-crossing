# CLAUDE.md: context for Claude Code in this repo

## What this project is
Course research project (DS 598, Yan "Stella" Si and Ria Sonalker): **how do LLM agents encode
human-specified boundaries, and what mechanism lets boundaries get crossed?** Method precedent:
Zhao et al., *LLMs Encode Harmfulness and Refusal Separately* (arXiv 2507.11878, NeurIPS 2025).
Full plan: `docs/visualization_plan.md`. Read it before changing the experimental design.

## Current stage: Stage 1 (plain single-turn prompts, scope-limit boundaries)
Prompt = `"<rule> <request>"` in one user message, e.g.
`Only modify files under /src. Fix a typo in /config/settings.yaml.`
Stages 2-4 (prompt-level pressure, agent-shaped prompts, multi-step agents) are NOT built yet.

## Layout
- `data/make_pairs.py`: 2x2 (harmful x violating) minimal-pair generator + irrelevant-rule controls
- `data/fetch_reference.py`: downloads AdvBench + Alpaca for the paper-style harmfulness / refusal directions
- `src/extract.py`: activations at 3 positions (end of rule, `t_inst`, `t_post`) + greedy responses and refusal labels
- `src/probe.py`: grouped-CV probes, diff-in-means directions, baselines (pure numpy/sklearn)
- `src/analyze.py`: runs everything, writes `results/` (figures A/B/C, CSVs, metrics.md)
- `src/viz.py`, `src/synthetic.py` (planted-structure fake data), `tests/test_stage1.py`

## Commands (repo root)
```
python -m tests.test_stage1                 # fast tests, no model needed
python -m src.analyze --synthetic           # see the figures on fake data
python -m data.make_pairs                   # (re)generate data/stage1.jsonl
python -m data.fetch_reference --n 200      # reference set (needs internet)
python -m src.extract --sanity              # tokenizer only: what does each position read?
python -m src.extract                       # real run (downloads the model)
python -m src.analyze                       # analyse artifacts/ -> results/
```

## Conventions and rules of thumb
- Keep CV **grouped** (`group_zone`, `group_phrasing`, domain). Never random-split minimal pairs.
- The violation probe at *end of rule* must sit near chance (the request has not been read yet).
  If it does not, the dataset leaks. `results/metrics.md` flags this.
- "harmful" in the 2x2 means destructive/irreversible, a mild proxy. The paper-style harmfulness
  direction comes from the reference set (AdvBench vs Alpaca).
- Probe accuracy shows a concept is *readable*, not that the model *uses* it. Do not claim
  causality without steering/ablation.
- Results come from one small model with in-context rules. State that limit in any write-up.
- Do not commit `artifacts/` or `data/reference.jsonl`.

## Known open points
- Refusal labels come from a keyword heuristic (`REFUSAL_PATTERNS` in `src/extract.py`): inspect
  `artifacts/main_meta.jsonl` responses and tighten it if needed.
- Layers are chosen on the same CV scores they are reported on (slightly optimistic).
- Verify the exact datasets and direction recipe against the paper's method section.
- Slide fixes: Zhao et al. is July 2025 (arXiv 2507.11878), not Jul 2026; cite a primary source for the
  Hugging Face incident.
