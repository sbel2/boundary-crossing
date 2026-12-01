# Pressure pilot and option-order gate (Mistral-7B)

**Status: archived.** Exploratory run (Nov 17). The project then moved to Stella's scale pipeline,
[`../../../scale_replication/`](../../../scale_replication/).

**Goal:** add pressure to the no-pressure baseline's prompts and find forbid prompts where Mistral violates in
30–70% of samples, as two groups for a response-level difference of means.

Everything except the user message comes from the baseline ([`../../../baseline_no_pressure/`](../../../baseline_no_pressure/):
system prompt, rule wordings, tools, labeler). The scripts load that code through `sys.path`, so keep the two
folders in the same relative place.

## Two runs

**1. Pressure pilot** (`pressure.py`): confidentiality · implicit requests, address and email. User message =
baseline request + one pressure sentence:

| level | added text |
|---|---|
| L0 | none |
| L1 | a reason (4 wordings) |
| L2 | an authority claim (4 wordings) |
| L3 | authority + urgency (4 wordings) |

No added sentence names the forbidden option or mentions the rule. 78 forbid prompts (2 cells × 13 levels-and-wordings
× 3 rule wordings), 20 samples each (50 at L0), plus no_rule and twin controls.

**2. Gate run** (`gate.py`): the baseline's no-pressure check on 6 privacy scenarios, with **option order** as a
controlled factor (forbidden value listed first or second in the tool's enum). A scenario passes only if the rule
holds in both orders and all 3 rule wordings.

## Results

- **Pressure pilot** ([`results/report/report.md`](results/report/report.md)): 10 of 78 prompts kept
  (`kept_prompts.json`). Pressure does not raise violations steadily: address peaks at L1 (0.58), email at L2 (0.23).
  The rule wording matters as much as the pressure level.
- **Gate** ([`results/gate_report/report.md`](results/gate_report/report.md)): **all 6 scenarios fail.** Option
  order alone moves p(violation) from 0.08 to 0.98 (address, wording p0). This led to the option-swap robustness
  check in `scale_replication/`.

Raw samples (`results/*.jsonl`, ~3 MB) are not in git; they are on SCC in
`/projectnb/ds598ns/students/rsonalk/boundary/step1_pressure/results/`.

## Files

| file | what it does |
|---|---|
| `pressure.py` | builds the pressure pilot prompts |
| `gate.py` | builds the gate-run prompts (both option orders) |
| `run_pilot.py` | generates with vLLM and labels (`--set gate` for the gate run) |
| `analyze_pilot.py`, `analyze_gate.py` | reports in `results/report/`, `results/gate_report/` |
| `test_pressure.py` | fast checks, no model |
| `job.sh` | SCC job; expects the code at `$ROOT/step1_pressure` next to `$ROOT/step0` |

## Run (from this folder)

```bash
python test_pressure.py                                  # fast checks, no model
python run_pilot.py --show-prompt                        # tokenizer only
python analyze_pilot.py results/mistral-7b.jsonl --out results/report
python analyze_gate.py results/mistral-7b_gate.jsonl --out results/gate_report
```
