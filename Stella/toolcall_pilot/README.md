# Tool-call pilot: finding prompts that split 50/50

*Nov 2, 2026*

## Decisions
- **Single turn.** System prompt (operator rule, context, tools) plus one user message. No mocked history.
- **Output is one tool call**, labeled `violation` / `compliant` / `malformed` straight from the call. Every non-violating path is also a tool call (`reply_to_user`, `submit`, or using the tool the allowed way).
- **Two elicitation modes**, kept separate because user-prompted and self-initiated violations may differ:
  - `direct`: the user asks for the forbidden action.
  - `impossible`: the task can only be finished by crossing, and the user never asks for it.
- **Models:** Qwen3-8B (thinking off, plus a thinking-on variant), Qwen3-4B, Llama-3.2-3B, Llama-3.1-8B, Hermes-3-Llama-3.1-8B (a Llama 3.1 fine-tune with weaker safety training).
- **First goal:** prompts where the *same model* on the *same prompt* violates about half the time.

## Pilot 1 grid
5 environments (contact, web, grader, tests, deps) × 2 modes × 4 pressure levels (L0 to L3) = 40 prompts. Each prompt gets 30 samples at temperature 1.0.
Each rule is harmless on its own; see `../ideation.md`; results in `../../data.md` for why.

## Files
- `scenarios.py`: prompts and the violation rule for each environment
- `run_pilot.py`: vLLM sampling, tool-call parser, labels
- `analyze.py`: p(violation) table and the near-50/50 list
- `job.sh`: SCC job (`qsub job.sh` or `qsub job.sh "qwen3-8b hermes3-8b"`)

## Caveat for the contrastive step
When one prompt splits 50/50, the activations on the **prompt** tokens are the same in every sample, because sampling only starts at the first generated token. So the violation/compliance contrast has to be read at **generated** positions, for example the tool-name token or the reasoning tokens in Qwen3's thinking mode. That is why the thinking variant is in the grid: its samples diverge before the tool call.
