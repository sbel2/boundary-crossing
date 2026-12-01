# Scale replication: Mistral-7B vs Llama-3.1-8B

**Status: current, main result.** Folder renamed from `mistral_replication/`. It also holds the Llama comparison.

**Goal:** run Stella's boundary dataset pipeline (`Stella/scale/`, commit `39aa7d7`) on **Mistral-7B-Instruct-v0.3**,
on **the same 1,074 environments**, so the Llama and Mistral results can be compared. Directions can't be compared
across models (different representation spaces); the comparison is at the level of results: rule_acc / twin_acc on
held-out environments, layer profile (as a fraction of depth), direct ↔ impossible transfer.

## What is copied and what changed
Copied unchanged from `39aa7d7:Stella/scale/`: `spec.py`, `gen_envs.py`, `quality.py`, `pick.py`, `finalize.py`,
`contrast.py`, `acts.py`, `cluster.py`, `ex_specs.jsonl`. Stella's env grades: `stella_quality/` (from
`runs/nov17/quality/`).

| file | change |
|---|---|
| `model_cfg.py` (new) | everything model-specific: model choice via `BOUNDARY_MODEL` (default `llama3.1-8b` = Stella's), `render`, call format, reply prefix |
| `screen.py` | model + `render` come from `model_cfg`; parser also strips `[TOOL_CALLS]` |
| `probe_set.py` | teacher-forced calls and the quiz's reply prefix in the model's own format |
| `reuse_quality.py` (new) | reuses Stella's env grades instead of re-grading with Qwen3-32B (grades don't depend on the screened model) |
| `job.sh`, `submit_chain.sh` | Ria's paths; every job charged to `-P ds598ns` |
| analysis, robustness, plotting (new) | `contrast_analysis.py`, `make_trueflip_ids.py`, `robustness.py`, `make_swapped.py`, `quiz_diag.py`, `plot_*.py`, `llama_analysis.sh`, `make_figures.sh`, `job_repo.sh`, `test_contrast.py`, `test_port.py` |

With `BOUNDARY_MODEL=llama3.1-8b` the rendered prompts are byte-identical to Stella's (checked on all 51 prompts of
`ex_specs.jsonl`).

## Mistral-specific handling (found by `test_port.py`)
1. **Mistral has no system role.** Its template prepends the system text only if the conversation *ends* with a
   user message, so in impossible mode (ends with the mocked tool result) it **silently drops the operator rule**.
   `render` puts the system text into the first user message itself. Consequence to state in any comparison: for
   Mistral the rule sits in the user turn, for Llama in a separate system turn.
2. Tool calls and results need 9-character ids; the tool result is passed as a JSON string.
3. The template refuses two user turns in a row, which the forced-choice quiz needs; the quiz is appended as its
   own `[INST] … [/INST]` turn, so the quiz prompt = action prompt + question (as for Llama).
4. Mistral writes calls as `[TOOL_CALLS] [{"name": …, "arguments": …}]`; teacher-forced continuations use that
   format, and `[TOOL_CALLS]` tokenizes as one special token, as when the model writes it.

## Pipeline: which file does what

The code is kept in one folder (scripts import each other by name). By stage:

| stage | files | output (on SCC unless noted) |
|---|---|---|
| shared | `spec.py` (env format), `model_cfg.py` (model-specific rendering) | |
| 1. generate environments | `gen_envs.py`, `ex_specs.jsonl` | `envs/specs.jsonl` (Stella's 1,074 envs) |
| 2. screen for 50/50 prompts | `screen.py`, `merge.sh`, `make_baseline_ids.py` | `screen*/`, `retest*/`, `baseline*/` |
| 3. grade env quality | `quality.py`, or `reuse_quality.py` + `stella_quality/` (Stella's grades) | `quality/` |
| 4. pick the pool | `pick.py` | `dataset/pool.jsonl` |
| 5. knowledge check | `probe_set.py` (forced-choice quiz + teacher-forced calls), `quiz_diag.py` (why Mistral's quiz sits at chance) | `probe_set/`, `quiz_diag/` |
| 6. final dataset | `finalize.py`, `contrast.py` (control conditions) | `dataset/final.jsonl`, `contrast.txt` |
| 7. activations | `acts.py` | `acts/` (GB) |
| 8. analysis | `contrast_analysis.py` (main), `cluster.py`, `make_trueflip_ids.py` (twin-valid prompts), `llama_analysis.sh` | `contrast_trueflip/`, `cluster/` |
| 9. robustness | `robustness.py`, `make_swapped.py` (option order swapped) | `runs/*/robust_*` |
| figures | `plot_core.py`, `plot_layers.py`, `plot_dataset.py`, `plot_robustness.py`, `plot_core_check.py`, `make_figures.sh` | `figures/` (in git) |
| jobs | `job.sh` (code copy in `…/boundary/mistral_replication`), `job_repo.sh` (runs from this repo folder), `submit_chain.sh` (full Mistral chain) | |
| tests | `test_port.py` (tokenizer only), `test_contrast.py` (synthetic, no model) | |

## Results (in git)

`results/` holds the small outputs: summary tables, numbers and final datasets. Figures and what each shows:
[`figures/README.md`](figures/README.md).

| path | what |
|---|---|
| `results/mistral/dataset/` | final Mistral set: 439 prompts, 280 envs (`final.jsonl`), control rates (`contrast.txt`), hand-audit sheet (`audit.csv`) |
| `results/mistral/contrast_trueflip/` | **main result**, twin-valid prompts (183): status axis vs naive diff-in-means vs token axis, held-out envs |
| `results/llama/contrast_trueflip/` | same analysis for Llama (135 twin-valid prompts): Stella's final dataset and pairs, activations computed here with `acts.py` (her selection, our activations) |
| `results/llama/contrast_trueflip_direct/` | Llama, direct requests only (closest match to Mistral's ~99% direct mix) |
| `results/mistral/robust_swap/`, `results/llama/robust_swap/` | option order swapped: does the status axis still work? |
| `results/llama/robust_mode/` | direct ↔ impossible transfer (Llama only; Mistral's set is almost all direct) |
| `results/mistral/cluster/` | clustering of violating vs compliant responses. **Descriptive only:** Stella's `cluster.py` ran on all 439 prompts, and its twin labels are wrong for the 256 that aren't twin-valid |
| `results/mistral/quiz60/`, `quiz_diag/` | knowledge check: an earlier 60-prompt Mistral set from `finalize.py` with Stella's quiz filter, made before the switch to `--filter rule_sensitive` (used for the main set, because Mistral's A/B quiz is at chance), and the quiz-format diagnosis |
| `results/mistral/contrast_superseded/` | first analysis on all 230 allowed-option prompts, **before** the twin-valid fix. Do not use |
| `results/llama/trueflip_ids_llama*.txt`, `trueflip_ids_mistral.txt` (this folder) | the twin-valid prompt lists |

Each analysis folder has `summary.md` (readable table) and `results.json` (all numbers). Comparing the two models:
directions can't be compared across models, only metrics (rule / twin accuracy, layer profile). For Mistral the
rule sits in the user turn, for Llama in a separate system turn.

**Not in git:** activations, raw samples and Stella's envs. Mistral's are on SCC under
`/projectnb/ds598ns/students/rsonalk/boundary/mistral_replication/`; Llama's (with Stella's inputs in
`runs/llama/inputs/`) and the swap runs are in `runs/` here (gitignored). `make_figures.sh` and the plot scripts'
defaults point to those locations. The `robust_*` folders in `results/` are copies of the `runs/` ones.

## Run
```bash
BOUNDARY_MODEL=mistral-7b python3 test_port.py        # tokenizer-only checks (also run with llama3.1-8b)
python3 test_contrast.py                               # synthetic check of the analysis, no model
# SCC, chain run from the code copy in /projectnb/ds598ns/students/rsonalk/boundary/mistral_replication
qsub -P ds598ns -N m_smoke -l h_rt=00:30:00 job.sh "python3 screen.py --specs ex_specs.jsonl --out smoke --n 20"
bash submit_chain.sh                                   # full chain; needs envs/specs.jsonl from Stella
bash llama_analysis.sh                                 # Llama analysis on runs/llama (CPU)
bash make_figures.sh                                   # every figure (CPU, ~2 min)
```

## Open points
- **Option-order swap:** results in `results/*/robust_swap/`. Not yet verified: that the swapped-prompt activations
  differ from the originals (the refit cosine of ≈1.00 in layers 11–15 is expected if the swap shifts V and C
  equally, but this has not been checked directly).
- **Layer 0 is undefined** (token embeddings ignore the rule). The robustness plots omit it, but Panels A/B in
  `figures/2_main_result/` still plot a layer-0 point at 0%.
- **Transfer to other ways of complying is weak for Mistral.** Response readout, status direction ranks the violation
  above the alternative for only 0.15 of refusals (n = 20) and 0.38 of other-tool calls (n = 39); Llama: 0.65
  (n = 51) and 0.68 (n = 148). Source: the "resp transfer" line in each `contrast_trueflip/summary.md`.
- **Not done yet:** rule-paraphrase test; steering (Act 4).
- **Llama vs Mistral differences to state in any comparison:** knowing filter (Stella's quiz for Llama vs
  `rule_sensitive` for Mistral); request mix (Llama ~50% impossible-task prompts, Mistral ~99% direct); small test
  sets (19–29 prompts); the rule sits in a system turn for Llama and in the user turn for Mistral.
- Pick settings follow Stella's v2 run (`--per_mode 3`). Her v3 drops permission-claim prompts
  (`--exclude_pressure permission`); match whichever version her activations use.
