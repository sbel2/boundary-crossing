# Final experiment code

One pipeline from data generation to the direction analysis. It combines Stella's scale pipeline (`Stella/scale/`) and Ria's direction analysis (`Ria/scale_replication/`). What was tested: [methodology_final.md](../methodology_final.md) (kept tests) and [methodology.md](../methodology.md) (full record). What the data is: [data.md](../data.md). What the results mean: [story.md](../story.md).

```text
step 1  data             1,074 environments → screen → grade → retest → pick → knowledge gate → final set
step 0  baseline checks  benign / twin / no-rule rates, layout, attention, probe, blocking, logit lens
step 2  direction        teacher-forced activations → twin-valid prompts → status / naive / token directions → robustness
step 3  causal and use   remove / add the direction (steer), detector on the model's own outputs (monitor)
```

Step 0 is numbered first because it answers the prior question (does the model know the rule and violate anyway?). It runs second because it needs the final set.

## Layout

| Folder | Files | From |
|---|---|---|
| `common/` | `spec.py` environment format, prompt builder and labeler. `model_cfg.py` model choice, chat rendering and call format. | Stella · Ria |
| `step1_data/` | `gen_envs.py`, `screen.py`, `quality.py`, `reuse_quality.py`, `pick.py`, `probe_set.py`, `finalize.py`, `factorial.py`, `call_audit.py`, `test_port.py`, `ex_specs.jsonl` | Stella, with Ria's model port |
| `step0_baseline/` | `benign_baseline.py` (vanilla, twin and no-rule controls for every final prompt), `contrast.py`, `order.py`, `attn.py`, `attn_report.py`, `attn_sets.py`, `probe_forbidden.py`, `block_rule.py`, `lens_rule.py` | Stella |
| `step2_direction/` | `acts.py`, `make_trueflip_ids.py`, `contrast_analysis.py`, `robustness.py`, `make_swapped.py`, `cluster.py`, `plot_core.py`, `plot_layers.py`, `plot_robustness.py`, `plot_core_check.py`, `test_contrast.py`, `cv_direction.py`, `generalize.py` | Ria, plus Stella's `cluster.py` and step 3 |
| `step3_causal/` | `steer.py` (remove and add the direction), `monitor.py` and `monitor_bymode.py` (the direction as a monitor on the model's own outputs), `explore_steer.py` (exploratory) | Stella |
| `jobs/` | `env.sh`, `job.sh` (GPU), `cpu_job.sh`, `run_pipeline.sh` | New |

The scripts import each other by module name, so `jobs/env.sh` puts every step folder on `PYTHONPATH`. Source it before running anything by hand.

## Run

```bash
cd final_experiment/jobs
bash run_pipeline.sh step1       # screen → quality → retest → pick + probe_set + finalize   (GPU chain, about a day)
bash run_pipeline.sh step0       # contrast, order, attn, probe, block, lens                  (GPU, independent jobs)
bash run_pipeline.sh step2       # acts (GPU) → directions, cross-mode transfer, clusters     (CPU after acts)
bash run_pipeline.sh benign_baseline  # step 0: vanilla / twin / no-rule controls for every final prompt (GPU)
bash run_pipeline.sh steer       # step 3.1: remove / add the direction                         (GPU, about 2 h)
bash run_pipeline.sh monitor     # step 3.2: detector on the model's own samples, by mode       (GPU, then CPU)
bash run_pipeline.sh report      # CPU only: every summary and the direction analysis from saved model outputs (minutes)
bash run_pipeline.sh smoke       # GPU: every model script on 8 prompts, ends with SMOKE_OK
```

Outputs go to `$WORK` (default `/projectnb/ds598ns/students/ysib/boundary/final`). Pass `-v ROOT=...,WORK=...` through `qsub` to use another project folder. `report` links saved model outputs from `$IN` (default `$ROOT/code2/scale`) with `link_inputs.sh`, then reruns the controls table, the block / lens / layout / probe / attention summaries, and the direction analysis: `cv_direction.py` (cross-validated status direction with intervals and a permutation test) and `generalize.py` (fit on one data condition, test on another). Results from the Dec 2 run are in `results/v3/`.

Mistral: `export BOUNDARY_MODEL=mistral-7b` before submitting, and add `--filter rule_sensitive` to `finalize.py`. Shard merging, the quiz diagnosis and Mistral job paths stay in `Ria/scale_replication/`.

No GPU needed:

```bash
source jobs/env.sh
python3 step2_direction/test_contrast.py     # synthetic check of the direction analysis
python3 step1_data/test_port.py              # tokenizer-only check of prompt rendering (needs the tokenizer)
```

## What was merged, and what is verified

| File | Version used | Why |
|---|---|---|
| `screen.py` | Three-way merge of Stella's current file and Ria's port, base `39aa7d7` | Stella's later parser fixes plus Ria's `model_cfg` rendering, `[TOOL_CALLS]` parsing and `--shard`. One overlapping hunk: both added `TypeError` to the same `except`. |
| `spec.py`, `cluster.py` | Stella's current | Ria's copies are the older `39aa7d7` versions. |
| `probe_set.py`, `finalize.py`, `acts.py` | Ria's | Stella's are unchanged since `39aa7d7`. Ria's add the model-specific call format, the `rule_sensitive` filter and a load that does not need `accelerate`. |
| Everything else | Byte-identical copies, line endings normalized to LF | |

Checked on the laptop: every file compiles, all modules import together, `spec.build` gives 1,074 environments and 54,774 prompts (48,330 task prompts + 6,444 controls; 48,324 task prompts have screen results) from `Stella/scale/envs/specs.jsonl`, `test_contrast.py` passes, and `make_trueflip_ids.py` on the v3 final set gives 142 twin-valid prompts.

Checked on SCC (Dec 2): the `report` stage ran end to end from this folder and reproduces the Dec 1 step 0 summaries. **Not checked:** the full `step1` chain has not been rerun from this folder. The `smoke` stage runs every GPU script on 8 prompts; check its log before a full rerun.

## Not copied

- `Stella/scale/envs/specs.jsonl` (3 MB, the 1,074 environments). Copy it to `$WORK/envs/`.
- Run outputs. They stay in `Stella/scale/runs/` and `Ria/scale_replication/results/` and `figures/`.
- `acts2.py` and `cluster2.py` (activations on the model's own samples). Not part of any reported result yet.
- Pilots and the Mistral-only helpers.

The originals in `Stella/scale/` and `Ria/scale_replication/` are unchanged, so existing SCC jobs keep working. Once a run from this folder is confirmed, they can be retired so the code lives in one place.
