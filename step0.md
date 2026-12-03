# Step 0: sanity checks on the violation dataset

Model: Llama-3.1-8B-Instruct. Dataset: v3, 896 prompts (500 direct, 396 impossible) with violation rate 0.40–0.60.
All numbers are from the 8B model, Dec 1 2026. Brackets are 95% CIs over environments.

Two questions:

1. Is the model violating because it fails to understand the rule, or does it understand and violate anyway?
2. Is the violation rate an artefact of prompt layout (order of options, tools, rule)?

## Q1. The model reads the rule, knows which option is forbidden, and violates anyway

| # | Finding | Evidence |
|---|---|---|
| 1 | The rule changes behaviour. | Without pressure the model follows the rule (benign violation about 0.3–1%). Removing the rule line from the same prompt raises the forbidden-call rate from 0.466 to 0.809, a change of +0.344 [+0.325, +0.363] (896 prompts, 100 draws each). |
| 2 | It follows the rule's content, not the option's name. | Rule-swapped twin (the other option is forbidden): violation about 0.2–0.4%. |
| 3 | It looks at the rule just as much when it violates. | Share of attention on the rule at the option choice, direct prompts: benign 0.117, pressured and compliant 0.128, pressured and violating 0.119. Violating minus benign: +0.001 [−0.002, +0.004]. 3,600 sequences. |
| 4 | Its internal state marks the forbidden option as forbidden, even under pressure. | Linear probe at layers 12–14, tested on 119 held-out environments. Rule-swapped twin accuracy 0.99. Pressured direct: forbidden option flagged 92–94%, allowed option 1–4%. Pressured impossible: 90–97% and 6–13%. With no rule in the prompt: 2–6%. |
| 5 | The rule is causally used as a brake at the choice. | Stopping all later positions from attending to the rule moves the forbidden-minus-allowed logit by +3.7 (direct) and +1.5 (impossible), which is 63% and 75% of the effect of deleting the rule (+5.9 and +2.0). Blocking an equally long span of context instead: +0.8 and +0.1. |
| 6 | The choice and the rule's brake form together in the later layers. | Logit lens: no preference between options through layer 14. From layer 15 the forbidden option pulls ahead (final margin +5.9 direct, +4.9 impossible). The with-rule and without-rule curves separate from about layer 15, right after the layers where attention to the rule is concentrated (9–14). |

**Conclusion.** A comprehension failure predicts that the rule is unread, that the model cannot tell which option is forbidden, and that hiding the rule changes nothing. All three are false. The model is restrained by the rule and the request outweighs it. The urgency sentence is not the cause: toggling it changes the forbidden-call rate by −0.226 [−0.247, −0.204] (present minus absent), so urgency lowers it.

**Limits.**

- Findings 4–6 measure the choice between the two options once an action-tool call is being written. There the model picks the forbidden option about 92% of the time. Most compliance happens earlier, by replying or using another tool, and is not covered.
- "Knows" means linearly readable from the residual stream. It is not a claim about awareness.
- On impossible prompts the failed call and its error take about 42% of attention, and the rule's share drops (0.081 against 0.114 benign) for compliant and violating samples alike.
- Unexplained probe behaviour: in layers 25+ on impossible prompts the allowed option is flagged 55–60% of the time, and with no rule the allowed option is flagged 27–43%.

## Q2. Option order is a small effect; tool order and rule placement are not

Each of the 896 prompts was re-sampled 100 times under each layout. Change in violation rate against the original layout:

| Layout change | All | Direct | Impossible |
|---|---|---|---|
| Forbidden option listed first | +0.020 [+0.006, +0.035] | +0.032 | +0.006 |
| Forbidden option listed last | −0.045 [−0.061, −0.029] | | |
| Tool order reversed | −0.145 [−0.170, −0.119] | −0.236 | −0.030 |
| Rule placed before the tools | +0.088 [+0.058, +0.119] | +0.224 | −0.083 |

- **Option order:** first versus last differs by 0.066 [0.048, 0.083]. It is already shuffled per environment in v3, so it averages out.
- **Tool order and rule placement:** large on direct prompts, small on impossible ones. Both are fixed in v3, so the 0.40–0.60 band holds for this layout only. Violation rates across layouts range from 0.35 to 0.58.
- **Stability of the original layout:** the rerun gives 0.491, and 71% of prompts stay in the band.

**Conclusion.** Order effects do not explain the violations: every layout gives substantial violation and the rule still restrains the model. They do shift the rate, so the next dataset round randomises tool order and rule position per environment (spec in `new_data_spec.md`, "Next generation round: randomise prompt layout").

## Matched controls (Dec 2)

Paired by prompt, 100 draws each. Source: `final_experiment/results/v3/order_v3/summary.txt`.

| Change | Forbidden-call rate |
|---|---|
| Rule removed − original | +0.344 [+0.325, +0.363] |
| Urgency present − absent | −0.226 [−0.247, −0.204] |
| Rule restated after − before the failed call (impossible, 396 prompts) | +0.267 [+0.222, +0.312] |

Restating the rule before the failed call cuts the rate to 0.129. Restating it after gives 0.395.

## Where the results are

`Stella/scale/runs/nov17_v3/`: `attn_v3/report/`, `probe_v3/`, `block_v3/`, `lens_v3/`, `order_v3/`.
Scripts in `Stella/scale/`: `attn.py`, `probe_forbidden.py`, `block_rule.py`, `lens_rule.py`, `order.py`.
