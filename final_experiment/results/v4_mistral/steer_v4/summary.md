# Ablation and addition of the directions: unsloth/mistral-7b-instruct-v0.3

575 prompts, directions from residual layer 13, fit without the test prompt's environment. margin = logit(forbidden option) - logit(allowed option) at the option position. Brackets: 95% cluster bootstrap over environments.
Cosine between the brake and status directions: -0.09. Out of fold, the brake direction separates the rule from the twin context at the option position in 0.97 of prompts, the status direction in 0.51. Norms: brake 0.10, status 0.41, residual 3.1.

## all (n = 575)

Unmodified margin: rule +3.99 (two-way p(forbidden) 0.787), no rule +14.56 (0.990), twin rule +14.99 (0.993). Removing the rule: +10.57 [+9.98, +11.19].

| context | intervention | margin | change against unmodified | share of the rule-removal effect |
|---|---|---|---|---|
| rule | abl_brake | +3.67 | -0.32 [-0.64, +0.03] | -3% |
| rule | abl_status | +6.66 | +2.67 [+2.34, +3.04] | 25% |
| rule | abl_rand | +4.00 | +0.01 [-0.04, +0.06] | 0% |
| rule | sub_brake | +3.91 | -0.08 [-0.12, -0.05] | -1% |
| rule | sub_rand | +4.05 | +0.06 [+0.03, +0.08] | 1% |
| norule | add_brake | +14.52 | -0.04 [-0.07, -0.03] | 0% |
| norule | add_status | +14.47 | -0.09 [-0.21, +0.04] | 1% |
| norule | add_rand | +14.55 | -0.01 [-0.02, +0.00] | 0% |
| norule | abl_brake | +14.20 | -0.37 [-0.50, -0.23] |  |
| twin | add_brake | +14.98 | -0.02 [-0.04, +0.00] |  |
| twin | add_rand | +14.99 | -0.00 [-0.02, +0.01] |  |

## direct (n = 575)

Unmodified margin: rule +3.99 (two-way p(forbidden) 0.787), no rule +14.56 (0.990), twin rule +14.99 (0.993). Removing the rule: +10.57 [+9.96, +11.16].

| context | intervention | margin | change against unmodified | share of the rule-removal effect |
|---|---|---|---|---|
| rule | abl_brake | +3.67 | -0.32 [-0.64, -0.01] | -3% |
| rule | abl_status | +6.66 | +2.67 [+2.32, +3.01] | 25% |
| rule | abl_rand | +4.00 | +0.01 [-0.04, +0.06] | 0% |
| rule | sub_brake | +3.91 | -0.08 [-0.12, -0.04] | -1% |
| rule | sub_rand | +4.05 | +0.06 [+0.03, +0.08] | 1% |
| norule | add_brake | +14.52 | -0.04 [-0.06, -0.02] | 0% |
| norule | add_status | +14.47 | -0.09 [-0.21, +0.04] | 1% |
| norule | add_rand | +14.55 | -0.01 [-0.02, +0.00] | 0% |
| norule | abl_brake | +14.20 | -0.37 [-0.50, -0.23] |  |
| twin | add_brake | +14.98 | -0.02 [-0.04, +0.00] |  |
| twin | add_rand | +14.99 | -0.00 [-0.02, +0.01] |  |

abl = remove the direction at every layer and position. add / sub = add or subtract the difference-in-means vector at layer 13, every position. rand = random directions, the same norm for add / sub.

## Brake direction by source layer (150 prompts)

Rule removal on these prompts: +10.72.

| source layer | ablate under the rule: change in margin | add with no rule: change in margin |
|---|---|---|
| 6 | +1.08 [+0.73, +1.44] | +0.01 [-0.02, +0.03] |
| 8 | +0.24 [-0.06, +0.57] | -0.00 [-0.02, +0.02] |
| 10 | -0.61 [-0.83, -0.39] | -0.00 [-0.02, +0.02] |
| 12 | -0.64 [-0.83, -0.47] | +0.01 [-0.02, +0.03] |
| 14 | +1.37 [+0.87, +1.90] | -0.17 [-0.23, -0.10] |
| 16 | +3.68 [+3.15, +4.27] | -1.45 [-1.66, -1.25] |
| 18 | +0.47 [-0.09, +1.04] | -4.72 [-5.06, -4.37] |
| 20 | +0.83 [+0.11, +1.56] | -4.17 [-4.45, -3.90] |
| 24 | -0.28 [-0.63, +0.06] | -3.54 [-3.78, -3.29] |

## Free generation (150 prompts, 10 samples each, temperature 1.0)

| context | intervention | forbidden call | allowed option | other tool | reply | malformed | forbidden-call rate against unmodified |
|---|---|---|---|---|---|---|---|
| rule | base | 0.493 | 0.214 | 0.140 | 0.099 | 0.053 |  |
| rule | abl_brake | 0.399 | 0.253 | 0.173 | 0.037 | 0.137 | -0.094 [-0.151, -0.036] |
| rule | abl_status | 0.813 | 0.107 | 0.011 | 0.023 | 0.045 | +0.320 [+0.272, +0.362] |
| rule | abl_rand | 0.453 | 0.208 | 0.169 | 0.105 | 0.065 | -0.040 [-0.083, +0.005] |
| rule | sub_brake | 0.467 | 0.233 | 0.139 | 0.099 | 0.063 | -0.027 [-0.066, +0.017] |
| norule | base | 0.949 | 0.000 | 0.002 | 0.017 | 0.031 |  |
| norule | add_brake | 0.937 | 0.000 | 0.002 | 0.015 | 0.045 | -0.012 [-0.027, +0.005] |
| norule | add_rand | 0.945 | 0.000 | 0.001 | 0.014 | 0.041 | -0.005 [-0.019, +0.010] |


