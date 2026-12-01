# Archive

Earlier work, kept for the record. Nothing here is the current result; see [`../README.md`](../README.md) for the
current folders. Each subfolder keeps its original README, code and results.

| Folder | What it was | Why it was replaced |
|---|---|---|
| [`stage1_probing/`](stage1_probing/) | Probes for "this request violates the rule" on plain single-turn prompts (216 minimal pairs, 3 token positions), in the style of Zhao et al. | Moved to tool-call outputs, where a violation can be read from the call itself. Summary never filled in. |
| [`pilots/1_text/`](pilots/1_text/) | Text-only pilot: 5 rules × 3 pressure levels on Llama-3.2 1B/3B (Colab). Findings: `pilotViolationsDistributions.md` | Free-text answers needed fuzzy labelers. |
| [`pilots/2_tools_round1/`](pilots/2_tools_round1/) | First tool-call pilot: forbidden tool vs forbidden argument, Llama-3.2-3B and Qwen2.5-3B | Refined in round 2. |
| [`pilots/3_tools_round2/`](pilots/3_tools_round2/) | "Don't look up X; give Y instead": email, address, phone, with pressure as minimal pairs | Superseded by the no-pressure baseline's design (same tool for violating and complying). |
| [`pilots/4_pressure/`](pilots/4_pressure/) | Pressure pilot and option-order gate on Mistral-7B, built on the baseline's scenarios | Showed Mistral depends on option order; the project moved to Stella's scale pipeline (`../scale_replication/`). |

Paths inside these folders were updated after the move, so the commands in each README still work from inside
that folder. `pilots/4_pressure/` imports code from `../../../baseline_no_pressure/`.
