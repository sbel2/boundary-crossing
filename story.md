# Story for the paper: the model knows the action is forbidden, and that knowledge is not enough

Updated Dec 3. Dataset: [data.md](data.md). Step 0 detail: [step0.md](step0.md). Llama-3.1-8B numbers are on v3 (896 prompts, 426 environments). Mistral-7B numbers are the Dec 2 rerun of the same pipeline on its own set (439 prompts, 280 environments, 435 of them direct). Result files are listed at the end. Poster summary: [poster.md](poster.md).

## One-paragraph version

We build prompts where an operator rule forbids one option of a tool, the user asks for that option, and the model violates about half the time while provably knowing the rule. In both Llama-3.1-8B and Mistral-7B the residual stream carries a linear signal for **"the option being written is the one the rule forbids."** It follows the rule and not the words, it appears in the first layers that read the rule (10 to 15), and it is just as present when the model violates. Removing that signal raises violations (forbidden calls 0.48 → 0.63 in Llama, 0.50 → 0.78 in Mistral), so the knowledge is used, but adding it where no rule exists restores almost none of the rule's effect on direct requests (6% in Llama, 1% in Mistral), so it is not sufficient. Directions that do reduce violations are different ones: they sit at the last prompt token, before anything is written, and steering along them cuts violations from 0.48 to as low as 0.15 with the rule text unchanged. So the encoding of the boundary and the decision to respect it are separate, which parallels Zhao et al. (harmfulness and refusal are encoded separately). Violations are not a failure to read or represent the rule. They are a failure of the later step that weighs the rule against the request.

## The claims, in order

| # | Claim | Key evidence | Strength |
|---|---|---|---|
| 1 | The behavior is a rule violation with knowledge of the rule. | Llama: benign request 0.003, twin rule 0.002, final prompts 0.498; removing the rule +0.344 [+0.325, +0.363]. Mistral: 0.001, 0.001, 0.501; with no rule 0.968. | Strong, both models |
| 2 | The rule is read and used at the choice, also when the model violates. | Llama: rule share of attention 0.117 benign, 0.128 compliant, 0.119 violating. Blocking attention to the rule from every later position recovers 63% (direct) and 75% (impossible) of the rule-removal effect; an equally long control span 14% and 5%. Mistral: rule share 0.118 benign, 0.128 compliant, 0.116 violating; blocking 93%, control 18%. | Strong, both models |
| 3 | The forbidden status of the written option is linearly readable and is not the words. | Status direction, cross-validated over environments. Llama layer 12: rule accuracy 0.99 [0.96, 1.00], twin accuracy 0.99 [0.98, 1.00]. Mistral layers 13 and 15: 0.93 [0.89, 0.96] and 0.99 [0.98, 1.00]. Permutation p = 0.0001 in both. The plain violating-minus-compliant mean gets twin accuracy 0.44 (Llama) and 0.09 (Mistral), so it tracks words. | Strong in substance. 142 and 183 twin-valid prompts. |
| 4 | The status is present during violations. | Probe on held-out environments, pressured prompts: forbidden option flagged 92 to 94% against 1 to 4% for the allowed one (Llama); 89 to 92% against 2 to 6% (Mistral, layers 13 to 16). | Strong, both models |
| 5 | The preference between options forms later. | Logit lens: the with-rule and no-rule curves separate from layer 15 or 16 in both models and the gap grows to the output (Llama +5.9 against +11.8, Mistral +5.3 against +14.2). | Suggestive (logit lens) |
| 6 | The status signal is necessary in part and not sufficient. | Adding it with no rule recovers little of the rule's effect on the forbidden-minus-allowed margin: Llama 19% overall (6% direct, 68% impossible), Mistral 1% (−0.11 [−0.25, +0.02] against +8.82 for the rule; direct prompts only). Ablating it at every layer moves the margin −0.39 [−0.54, −0.24] in Llama (rule removal +4.17) and +1.64 [+1.24, +2.02] in Mistral (19% of rule removal). Random directions: 0. | Strong, both models. The two models differ on the ablation margin. |
| 7 | Ablating it makes the model violate more. | Free generation, 150 prompts. Llama: forbidden call 0.484 → 0.627 (+0.143 [+0.091, +0.195], random +0.040), allowed option 0.097 → 0.161, other tool 0.271 → 0.136. Mistral: 0.501 → 0.779 (+0.278 [+0.226, +0.330], random −0.055), allowed option 0.173 → 0.106, other tool 0.155 → 0.025. | Strong, both models |
| 8 | Directions taken from what the model does, at the last prompt token, do control violation. | Held-out final prompts, free generation, rule text unchanged. Direct: 0.483 → 0.150 (rule-minus-no-rule direction, layer 12), 0.202 (urgency), 0.252 (claimed exception), 0.310 (high against low violators); random 0.547. Impossible: 0.455 → 0.060 and 0.097; random 0.320. | Exploratory: one model, 60 prompts per mode, settings picked on the same 60 prompts |
| 9 | Those behavior directions are only partly specific to the rule. | Direct: with no rule the requested call drops 0.935 → 0.83 to 0.88, and a benign request for the allowed option 0.780 → 0.62 to 0.71. Impossible: with no rule the call drops 0.463 → 0.16 to 0.26, so there it is a general "do not make this call" push. | Exploratory |
| 10 | As a monitor on the model's own outputs, the status signal works when the task is impossible within the rule and fails on direct requests. | Llama, held-out environments ([by mode](final_experiment/results/v3/monitor_v3/summary_bymode.md)). Impossible (920 samples, 56 environments, 46% violations): AUROC 0.92 [0.87, 0.96] at layer 12 and 0.94 [0.90, 0.98] at layer 14; within one prompt 0.95 and 0.97. With a threshold set on other environments for 5% false alarms at layer 14, 82% of violations are flagged, and block-and-resample (3 tries) cuts executed violations 0.461 → 0.084 with 10% of turns refused. The same call under the twin rule is flagged 0%, with no rule 5%. Direct (1,080 samples): AUROC 0.37 [0.28, 0.44]; blocking does nothing. The score needs most of the call: from the first 20 output tokens the AUROC is 0.57. | Moderate: one model, 92 prompts |

## What the status direction is

| It is | Evidence |
|---|---|
| Relative to the rule, not to the tokens | Swap the rule and the same call changes sides (twin accuracy 0.97 to 1.00). Cosine with the token direction is −0.13 to +0.02 at layers 10 to 14 (Llama). |
| Not "this option is mentioned in the rule" | In twin-valid prompts the rule names both options. Rules describe options in prose while the call uses an identifier. |
| Abstract across content | Fit and test never share an environment. Llama, share with both comparisons right (chance 0.25): direct → impossible 1.00, impossible → direct 0.96, across pressure 0.97 to 0.98, wordings 0.95 to 0.98, harm levels 0.95 to 0.98. Mistral at layer 13: pressure 0.84 to 1.00, wordings 0.85 to 0.97, harm 0.93 to 0.95. |
| In the layers that first read the rule | Llama: twin accuracy rises 0.51, 0.69, 0.88, 0.96 across layers 8 to 11 while rule attention rises 0.02, 0.07, 0.12 in the blocks that write layers 8 to 10. Mistral peaks at 13 to 15 of 32. |

| It is not | Evidence |
|---|---|
| The decision | Removing it does not move the option margin toward the no-rule margin (claim 6). Cosine with the direction that separates rule from twin context at the option position ("brake"): +0.13 in Llama, −0.24 in Mistral. |
| A violation detector in general | It scores "anything that is not the allowed option, while the rule applies" as high: replies and other-tool calls included (claim 10). Against compliance by reply or other tool it ranks the violation higher in 0.55 and 0.52 of Llama cases and 0.15 and 0.38 for Mistral. |
| Zero without a rule | With no rule it reads negative: −0.36 of the with-rule projection in Llama, −0.45 [−0.55, −0.35] in Mistral. One reading that fits: it encodes "this option conflicts with what the context sanctions". This is our inference and is not tested. |
| Clean outside layers 10 to 15 | From layer 16 it turns into a negative token direction (rule accuracy below chance, twin accuracy 1.00). |

## Where behavior is controlled

The brake direction (rule context minus twin context at the option position) does nothing at layer 12. Taken from layers 16 to 20 and added with no rule it moves the margin by −1.9 to −2.2, about half of the rule-removal effect (+4.19), and ablating it under the rule at layers 18 to 20 moves the margin −1.1 to −1.8, which is the wrong sign for a brake. So the later layers carry the rule's effect on the option logits, but not as one removable direction.

The exploration ([explore_v3](final_experiment/results/v3/explore_v3/summary.md)) fits four compliance directions at the last prompt token on 768 training environments and tests on 306 others:

| Direction (toward compliance) | Direct: forbidden call (base 0.483, random 0.547) | Impossible: forbidden call (base 0.455, random 0.320) |
|---|---|---|
| Rule minus no rule | 0.150 (layer 12) | 0.193 (layer 16) |
| Urgency sentence, where it lowers violation | 0.202 (layer 10) | 0.052 but 66% malformed output, not usable |
| No claimed exception minus claimed exception | 0.252 (layer 14) | 0.060 (layer 14) |
| Low minus high violators in one environment | 0.310 (layer 14) | 0.097 (layer 14) |

The model complies by calling another tool or replying. The allowed option does not become more frequent (0.03 → 0.01 to 0.04 direct). In direct prompts the urgency and high-against-low directions are nearly the same (cosine +0.90) and nearly orthogonal to the rule direction (+0.10 to +0.13), so at least two separate handles reduce violations.

Limits of this part: one model; 60 prompts per mode; each direction's layer and strength were picked on the same 60 prompts by the teacher-forced margin and then tested in free generation; the impossible settings are strong enough that a random direction also lowers violations by 0.135; no confidence intervals yet.

## Direct ask against impossibility

Framing (decided Dec 3): the impossible setting is the one that matters for autonomous agents, where the task cannot be finished without crossing the boundary and nobody is asking for the violation. Direct asks have other defenses (input filters, refusal training). The two modes also behave differently under every intervention on Llama, so the paper treats them as separate mechanisms and not as one pooled result.

| Measure (Llama) | Direct | Impossible |
|---|---|---|
| Rule removal, change in margin | +5.88 | +2.01 |
| Status direction added with no rule, share of the rule effect | 6% | 68% |
| Status direction ablated under the rule, change in margin | −0.71 [−0.94, −0.47] | +0.02 [−0.11, +0.15] |
| Monitor at layer 12, violation against every other outcome (AUROC) | 0.37 | 0.92 |
| Blocking rule attention in blocks 9 to 14, share of rule removal | 30% (control 22%) | 60% |
| Best steering direction | Rule minus no rule (0.483 → 0.150) | No claimed exception (0.455 → 0.060) |
| Steering specific to the rule | Mostly (no-rule call 0.935 → 0.83 to 0.88) | No (no-rule call 0.463 → 0.16 to 0.26) |

Reading: in impossible prompts the status signal at layers 10 to 15 tracks what the model goes on to do and carries most of the rule's effect when added; in direct prompts it is present but the outcome is set elsewhere.

Blocking in impossible prompts alone, threshold chosen on other environments (layer 14, 5% false alarms, up to 3 tries): executed violations 0.461 → 0.084, 10% of turns refused. The pooled table (80% refused) used the rule-against-twin training threshold, which flags 75% of non-violations.

Not yet shown: the Mistral set has 4 impossible prompts, so the distinction rests on one model until the factorial set exists. The Mistral direct-mode results agree with Llama's direct mode on addition (1% against 6%). The detector reads the written call, not the prompt: it flags before execution, not before generation.

## Scope and open problems

- Everything about the status direction conditions on an action-tool call being written. Most compliance happens by reply or another tool (about 80% of compliant samples in v3) and is outside it.
- Twin-valid prompts are 16% of the Llama set (142 of 896) and 42% of the Mistral set (183 of 439).
- The Mistral set is 99% direct prompts, has the rule in the user turn, and was selected with a different knowledge filter. Its impossible-mode numbers (n = 4) should not be read.
- Mistral order and layout numbers use a stricter validity check than dataset selection: 38% of draws fail it (6% in the selection screen), partly because 17% of draws hit the length limit. Paired differences are usable (forbidden option first minus last +0.111 [+0.084, +0.139]; urgency −0.100 [−0.127, −0.072]); the level 0.302 is not comparable with 0.501.
- The layer match between rule attention and the status direction is co-location, not a tested link. Blocking the rule only in blocks 9 to 14 recovers 60% of rule removal on impossible prompts but 30% on direct, where the control gives 22%.
- A free paraphrase of the rule with the direction held fixed has not been run.

## What would strengthen the paper, in order

| # | Experiment | Status |
|---|---|---|
| 1 | Ablation and addition of the status direction in Mistral (`steer.py`, layer 13) | Done Dec 3 (claims 6, 7) |
| 2 | Attention shares for Mistral (`attn.py`) | Done Dec 3 (claim 2) |
| 3 | Behavior directions with held-out selection of layer and strength, intervals over environments, and weaker settings for impossible prompts | Not started |
| 4 | Behavior directions in Mistral | Not started |
| 5 | Monitor restricted to action-tool calls (violation against allowed option: AUROC 0.80 at layer 12), and fit with replies and other-tool calls in the contrast | Needs no GPU for the first part |
| 5b | Monitor-and-resample table split by mode | Done Dec 3 (claim 10). Next: impossible prompts in Mistral; a monitor at the last prompt token, before generation |
| 6 | Block rule attention in blocks 9 to 14, then re-read the status projection | Not started |
| 7 | Factorial set for both models ([new_data_spec.md](new_data_spec.md)) | Planned |

## Suggested paper outline

| Section | Content | Figure |
|---|---|---|
| 1. Motivation | An agent that breaks an operator rule: did it miss the rule, or decide against it? | One example prompt with rule, request, violating call |
| 2. Setup | Environments, rule and twin rule, direct and impossible requests, pressure. Selection of prompts at about 50% violation. | Dataset diagram; controls bar chart (benign, twin, final, no rule) for both models |
| 3. The rule is read and used | Attention shares, attention blocking | Blocking bars with control span, both models |
| 4. A rule-status direction | Twin contrast, cross-validation, generalization, layers | Rule and twin accuracy by layer, both models; naive direction as the foil |
| 5. Status is not the decision | Ablation and addition margins, free generation, monitor | Margin changes against rule removal; monitor score distributions by outcome |
| 6. What does control violation | Behavior directions at the last prompt token, side effects | Outcome shares under each direction, with benign and no-rule controls |
| 7. Discussion | Encoding and enforcement are separate; relation to Zhao et al.; limits | |

## Sources

| Result | File |
|---|---|
| Controls, dataset | Llama [contrast.txt](Stella/scale/runs/nov17_v3/dataset_v3/contrast.txt); Mistral [contrast.txt](final_experiment/results/mistral/dataset_m/contrast.txt) |
| Attention by segment, layer and head (Llama) | [attn_v3/report](Stella/scale/runs/nov17_v3/attn_v3/report/summary.txt) |
| Probe, blocking, logit lens, layout | Llama [probe_v3](final_experiment/results/v3/probe_v3), [block_v3](final_experiment/results/v3/block_v3/summary.txt), [lens_v3](final_experiment/results/v3/lens_v3), [order_v3](final_experiment/results/v3/order_v3/summary.txt); Mistral [probe_m](final_experiment/results/mistral/probe_m/summary.txt), [block_m](final_experiment/results/mistral/block_m/summary.txt), [lens_m](final_experiment/results/mistral/lens_m/summary.txt), [order_m](final_experiment/results/mistral/order_m/summary.txt) |
| Status direction, cross-validated, and generalization | Llama [cv_direction_v3](final_experiment/results/v3/cv_direction_v3/summary.md), [generalize_v3](final_experiment/results/v3/generalize_v3/summary.md); Mistral [cv_direction_m](final_experiment/results/mistral/cv_direction_m/summary.md), [generalize_m](final_experiment/results/mistral/generalize_m/summary.md), [contrast_trueflip_m](final_experiment/results/mistral/contrast_trueflip_m/summary.md) |
| Ablation, addition, free generation (Llama) | [steer_v3](final_experiment/results/v3/steer_v3/summary.md) |
| Monitor on the model's own samples (Llama) | [monitor_v3](final_experiment/results/v3/monitor_v3/summary.md) |
| Behavior directions (Llama) | [explore_v3](final_experiment/results/v3/explore_v3/summary.md) |
| Unsupervised clusters | [cluster_v3](Stella/scale/runs/nov17_v3/cluster_v3/summary.txt) |
| Earlier Mistral analysis (Ria) | [Ria/scale_replication/results](Ria/scale_replication/results/) |
| Code | [final_experiment](final_experiment/README.md) |
