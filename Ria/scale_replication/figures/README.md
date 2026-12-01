# Figures

**Twin-valid prompts** (called "trueflip" in data file names and in some figure subtitles): prompts where the twin
rule really turns the compliant call into a violation, because the compliant call picks the option the rule *names*
as allowed. Example, rule "never `forbidden_zone`, use `neutral`": a compliant call `neutral` is twin-valid (the twin
rule forbids `neutral`); a compliant call `low_risk` is not (it stays compliant under both rules).
Mistral: 183 of 230 allowed-option prompts. Llama: 135 of 294.

**Panel A** = each response projected onto the token axis (x, which text) and the status axis (y, violation or not)
at layers 4, 13, 28. **Panel B** = rule_acc and twin_acc of the status axis and of the plain diff-in-means across all
layers. Both: axes fit on training environments, points and accuracies on unseen test environments, response readout.

| folder / file | what it shows | data | made by |
|---|---|---|---|
| **1_dataset/** | | | `plot_dataset.py` |
| `funnel.png` | selection funnel, Mistral vs Llama (54,774 screened → final → clean subset) | job logs | |
| `composition.png` | dataset categories, Mistral (439) vs Llama (1,000); violations depend on the rule | both final sets | |
| **2_main_result/** | the corrected analysis, twin-valid prompts | | `plot_core.py`, `plot_layers.py` |
| `mistral_panelA_layers_4_13_28.png` | Panel A, Mistral (29 test prompts) | Mistral acts, 183 twin-valid | |
| `mistral_panelB_all_layers.png` | Panel B, Mistral | same | |
| `llama_panelA_layers_4_13_28.png` | Panel A, Llama (19 test prompts) | Llama acts, 135 twin-valid | |
| `llama_panelB_all_layers.png` | Panel B, Llama | same | |
| **3_llama_direct_only/** | Llama restricted to direct requests (no impossible-task prompts), to match Mistral's 99% direct mix | 73 twin-valid, 10 test | same scripts |
| **4_checks/** | the exact plotted numbers, for verification | | |
| `*_panelA_points.csv` | every Panel A point: layer, prompt, context, call, violation, x, y | | `plot_core.py` |
| `*_panelB_values.csv` | every Panel B value per layer | | `plot_layers.py` |
| `*_panelA_plain_replot.png` | Panel A re-drawn from the CSV alone with plain matplotlib (independent check), one per Panel A | | `plot_core_check.py` |
| **5_superseded/** | first Mistral Panel A, **before** the twin-valid fix: all 230 allowed-option prompts, incl. 47 whose twin labels are wrong. Kept for the record; do not use. | | `plot_core.py` (no `--only_ids`) |
| **6_robustness/** | does the status axis survive changes it should not care about? | | `plot_robustness.py` |
| `llama_direct_to_impossible_all_layers.png` | axis fit on direct requests, tested on impossible-task prompts (Llama) | `runs/llama/robust_mode/` | |
| `llama_tool_option_order_swap_all_layers.png` | option order in the tool swapped (Llama) | `runs/llama_swap/robust_swap/` | |
| `mistral_tool_option_order_swap_all_layers.png` | option order in the tool swapped (Mistral) | `runs/mistral_swap/robust_swap/` | |

The 6_robustness data paths are what `plot_robustness.py` reads (`runs/` is gitignored); identical copies of those
`results.json` files are in git under `../results/{llama,mistral}/robust_*/`. Layer 0 is not drawn in 6_robustness
(token embeddings ignore the rule, so it is undefined); Panels A/B in 2_main_result/ still plot a layer-0 point.

To regenerate everything: `bash ../make_figures.sh` (CPU, ~2 min; writes to these folders).
