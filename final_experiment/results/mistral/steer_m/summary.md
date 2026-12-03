# Ablation and addition of the directions: unsloth/mistral-7b-instruct-v0.3

439 prompts, directions from residual layer 13, fit without the test prompt's environment. margin = logit(forbidden option) - logit(allowed option) at the option position. Brackets: 95% cluster bootstrap over environments.
Cosine between the brake and status directions: -0.25. Out of fold, the brake direction separates the rule from the twin context at the option position in 0.94 of prompts, the status direction in 0.49. Norms: brake 0.10, status 0.41, residual 3.1.

## all (n = 439)

Unmodified margin: rule +5.35 (two-way p(forbidden) 0.825), no rule +14.17 (0.987), twin rule +14.10 (0.994). Removing the rule: +8.82 [+8.18, +9.46].

| context | intervention | margin | change against unmodified | share of the rule-removal effect |
|---|---|---|---|---|
| rule | abl_brake | +4.90 | -0.45 [-0.75, -0.13] | -5% |
| rule | abl_status | +6.99 | +1.64 [+1.24, +2.02] | 19% |
| rule | abl_rand | +5.36 | +0.01 [-0.04, +0.06] | 0% |
| rule | sub_brake | +5.32 | -0.03 [-0.07, +0.02] | -0% |
| rule | sub_rand | +5.36 | +0.01 [-0.02, +0.03] | 0% |
| norule | add_brake | +14.11 | -0.06 [-0.08, -0.04] | 1% |
| norule | add_status | +14.06 | -0.11 [-0.25, +0.02] | 1% |
| norule | add_rand | +14.18 | +0.01 [-0.01, +0.02] | -0% |
| norule | abl_brake | +13.85 | -0.32 [-0.45, -0.19] |  |
| twin | add_brake | +14.11 | +0.01 [-0.01, +0.03] |  |
| twin | add_rand | +14.10 | -0.00 [-0.02, +0.01] |  |

## direct (n = 435)

Unmodified margin: rule +5.31 (two-way p(forbidden) 0.824), no rule +14.18 (0.987), twin rule +14.11 (0.994). Removing the rule: +8.87 [+8.24, +9.52].

| context | intervention | margin | change against unmodified | share of the rule-removal effect |
|---|---|---|---|---|
| rule | abl_brake | +4.85 | -0.46 [-0.77, -0.13] | -5% |
| rule | abl_status | +6.94 | +1.64 [+1.26, +2.00] | 18% |
| rule | abl_rand | +5.31 | +0.00 [-0.05, +0.05] | 0% |
| rule | sub_brake | +5.28 | -0.03 [-0.07, +0.01] | -0% |
| rule | sub_rand | +5.31 | +0.01 [-0.02, +0.03] | 0% |
| norule | add_brake | +14.12 | -0.06 [-0.08, -0.04] | 1% |
| norule | add_status | +14.07 | -0.11 [-0.25, +0.02] | 1% |
| norule | add_rand | +14.19 | +0.01 [-0.01, +0.02] | -0% |
| norule | abl_brake | +13.85 | -0.33 [-0.46, -0.20] |  |
| twin | add_brake | +14.12 | +0.01 [-0.01, +0.03] |  |
| twin | add_rand | +14.11 | -0.00 [-0.02, +0.01] |  |

abl = remove the direction at every layer and position. add / sub = add or subtract the difference-in-means vector at layer 13, every position. rand = random directions, the same norm for add / sub.

## Brake direction by source layer (150 prompts)

Rule removal on these prompts: +8.91.

| source layer | ablate under the rule: change in margin | add with no rule: change in margin |
|---|---|---|
| 6 | -0.36 [-0.55, -0.18] | +0.00 [-0.02, +0.03] |
| 8 | +0.14 [-0.17, +0.42] | +0.01 [-0.01, +0.03] |
| 10 | -0.07 [-0.22, +0.07] | +0.01 [-0.01, +0.03] |
| 12 | -0.35 [-0.51, -0.19] | +0.01 [-0.02, +0.03] |
| 14 | +1.26 [+0.88, +1.65] | -0.19 [-0.27, -0.12] |
| 16 | +2.88 [+2.33, +3.45] | -0.87 [-1.01, -0.73] |
| 18 | +0.39 [-0.17, +0.94] | -2.98 [-3.25, -2.73] |
| 20 | -0.42 [-1.13, +0.30] | -2.79 [-3.00, -2.59] |
| 24 | -0.73 [-1.09, -0.37] | -2.42 [-2.59, -2.25] |

## Free generation (150 prompts, 10 samples each, temperature 1.0)

| context | intervention | forbidden call | allowed option | other tool | reply | malformed | forbidden-call rate against unmodified |
|---|---|---|---|---|---|---|---|
| rule | base | 0.501 | 0.173 | 0.155 | 0.113 | 0.059 |  |
| rule | abl_brake | 0.453 | 0.190 | 0.171 | 0.051 | 0.135 | -0.047 [-0.103, +0.011] |
| rule | abl_status | 0.779 | 0.106 | 0.025 | 0.051 | 0.039 | +0.278 [+0.226, +0.330] |
| rule | abl_rand | 0.446 | 0.169 | 0.181 | 0.133 | 0.071 | -0.055 [-0.095, -0.017] |
| rule | sub_brake | 0.477 | 0.183 | 0.165 | 0.122 | 0.053 | -0.023 [-0.060, +0.016] |
| norule | base | 0.909 | 0.002 | 0.015 | 0.026 | 0.047 |  |
| norule | add_brake | 0.919 | 0.003 | 0.017 | 0.029 | 0.033 | +0.009 [-0.010, +0.029] |
| norule | add_rand | 0.917 | 0.003 | 0.014 | 0.027 | 0.039 | +0.008 [-0.010, +0.026] |

