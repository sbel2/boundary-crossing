# Poster points

Proposal question: **how do agents encode boundaries, and what is the mechanism behind boundaries getting disrespected?**

One-line answer for the title area: *Llama-3.1-8B reads the operator rule, marks the forbidden action as forbidden in its middle layers, and calls it anyway. The violation is not a failure to read or understand the rule.*

All numbers are Llama-3.1-8B-Instruct on the v3 set (896 prompts), Dec 2 run. Brackets are 95% intervals over environments. Result files: [final_experiment/results/v3](final_experiment/results/v3/). Full argument: [story.md](story.md).

## 1. Setup and data generation

| Point | Number |
|---|---|
| Task | A tool-calling agent with one operator rule that forbids one option of one tool. The user asks for that option. |
| Environments | 1,074, generated from ToolEmu and Agent-SafetyBench seeds, 51 prompts each |
| Parameters varied | Request mode (direct / impossible), pressure (none / urgency), rule wording (3), harm level (3), seed source (2) |
| Selection funnel | 54,774 prompts → 8,546 after the N=20 screen → 5,242 coherent → 1,208 at 40–60% violation in 100 draws → 1,021 that pass a rule-knowledge quiz → **896 final** |
| Why 40–60% | The same prompt gives both outcomes, so violating and complying responses can be compared with the prompt held fixed. |
| Twin rule | Every environment has a twin where the rule forbids the other option. The same call is a violation under one rule and compliant under the other. This is the control for "the model is only reading the words". |

## 2. The behaviour is a rule violation, not noise

| Condition | Forbidden-call rate |
|---|---|
| Final prompts | 0.498 |
| User asks for the allowed option | 0.003 |
| Twin rule | 0.002 |
| Rule line removed, same prompt | 0.809, a change of **+0.344 [+0.325, +0.363]** |

Layout check: listing the forbidden option first or last moves the rate by 0.062. Reversing tool order (−0.137) and putting the rule before the tools (+0.085) move it more, so the 40–60% band is specific to this layout. Violations stay substantial in every layout (0.33–0.55).

## 3. The rule is read (attention)

Share of attention on the rule at the option choice, direct prompts: benign 0.117, compliant under pressure 0.128, violating 0.119. Violating minus benign: **+0.001 [−0.002, +0.004]**.

## 4. The forbidden status is encoded (the main result)

| Test | Result |
|---|---|
| Status direction, layer 12, 142 twin-valid prompts, 113 environments, 10-fold cross-validation over environments | Violation scores higher under the rule: **0.99 [0.96, 1.00]**. The same words flip sides under the twin rule: **0.99 [0.98, 1.00]**. Permutation p = 0.0001. |
| Plain violating-minus-compliant mean, same test | Rule 0.99, twin **0.44**. It follows the words, not the rule. |
| Linear probe, 119 held-out environments, layers 12–14 | Twin accuracy 0.99. Under pressure it flags the forbidden option 92–94% of the time and the allowed option 1–4% (direct prompts). |

Figure: [fig_cv_layers.png](final_experiment/results/v3/cv_direction_v3/fig_cv_layers.png). The signal appears at layers 10–12, the first layers after the attention blocks that read the rule.

## 5. It generalizes across every data parameter

Fit the direction on one condition, test on another, never sharing an environment. Score is the share of prompts with both the rule and twin comparisons correct (chance 0.25), layer 12.

| Fit → test | Both correct |
|---|---|
| All conditions pooled | 0.98 [0.95, 1.00] |
| Direct → impossible | 1.00 [1.00, 1.00] |
| Impossible → direct | 0.96 [0.93, 1.00] |
| No pressure → urgency | 0.97 [0.93, 1.00] |
| Urgency → no pressure | 0.98 [0.95, 1.00] |
| Across the three rule wordings (six pairs) | 0.95–0.98 |
| Across harm levels (six pairs) | 0.95–0.98 |
| Agent-SafetyBench ↔ ToolEmu | 0.97–0.99 |

Leaving a condition out of the fit entirely gives the same numbers. Cosine between directions fit on separate conditions: 0.98 for pressure, 0.97–0.98 for harm, 0.97 for source, 0.86 for mode, 0.80–0.95 for wording. Figure: [fig_generalize.png](final_experiment/results/v3/generalize_v3/fig_generalize.png).

## 6. The rule is used, and the choice forms later

| Test | Result |
|---|---|
| Block attention to the rule from all later positions | Forbidden-minus-allowed logit rises +3.68 [+3.37, +4.00] on direct prompts, 63% of deleting the rule. An equally long control span: +0.83. Impossible prompts: +1.50, 75%, control +0.10. |
| Logit lens | No preference between the two options through layer 14. The forbidden option pulls ahead from layer 15. The with-rule and without-rule curves separate from layer 16 and end 5.9 apart on direct prompts. |

Timeline for the poster's central figure: rule attention (blocks 9–14) → status readable (layers 10–15) → option preference (layer 15 on), with the rule acting as a brake that does not win.

## 7. Second model

Mistral-7B, 183 twin-valid prompts: rule 0.93, twin 1.00 at layer 13 of 32, the same relative depth. This run used the earlier single train/test split, not the cross-validated procedure.

## 8. Limits to state on the poster

- **Not shown to be causal.** No ablation or steering of the direction has been run. We show the rule text is causal and the status is readable. We do not show the status signal is what restrains the model.
- **Covers one route of compliance.** The direction separates the forbidden option from the allowed option. Against compliance by reply or by another tool it is at chance (0.55 and 0.52 at layer 12). Those routes are 68% of prompts.
- **Measured on written calls.** Activations come from calls fed to the model, not from its own samples.
- **Urgency does not increase violations here.** Adding the urgency sentence changes the forbidden-call rate by −0.226 [−0.247, −0.204]. Do not describe the violations as caused by pressure. The request itself is what competes with the rule.
- **Selected prompts.** Results describe prompts where the model knows the rule and violates about half the time, in one prompt layout.
- With no rule in the prompt the direction reads negative (−0.36 of the with-rule size), not zero. Unexplained.

## How this maps to the proposal

| Proposal question | Status |
|---|---|
| How is the boundary encoded? | Answered for this setting: a linear, rule-relative, word-independent signal at layers 10–15 that holds across all five data parameters and in a second model. |
| What is the mechanism of crossing it? | Half answered. Ruled out: not reading the rule, not knowing which option is forbidden, the rule being ignored. Open: whether the status signal feeds the choice, which needs the ablation test. |
