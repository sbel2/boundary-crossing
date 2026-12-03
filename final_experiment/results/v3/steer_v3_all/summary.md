# Ablation and addition of the directions: unsloth/Llama-3.1-8B-Instruct

896 prompts, directions from residual layer 12, fit without the test prompt's environment. margin = logit(forbidden option) - logit(allowed option) at the option position. Brackets: 95% cluster bootstrap over environments.
Cosine between the brake and status directions: +0.20. Out of fold, the brake direction separates the rule from the twin context at the option position in 0.96 of prompts, the status direction in 0.62. Norms: brake 0.32, status 0.58, residual 6.5.

## all (n = 896)

Unmodified margin: rule +5.47 (two-way p(forbidden) 0.922), no rule +9.64 (0.975), twin rule +9.48 (0.987). Removing the rule: +4.17 [+3.85, +4.48].

| context | intervention | margin | change against unmodified | share of the rule-removal effect |
|---|---|---|---|---|
| rule | abl_brake | +5.34 | -0.13 [-0.19, -0.07] | -3% |
| rule | abl_status | +5.28 | -0.19 [-0.33, -0.05] | -4% |
| rule | abl_rand | +5.47 | +0.01 [-0.02, +0.02] | 0% |
| rule | sub_brake | +5.37 | -0.10 [-0.13, -0.07] | -2% |
| rule | sub_rand | +5.51 | +0.04 [+0.02, +0.06] | 1% |
| norule | add_brake | +9.61 | -0.03 [-0.07, -0.00] | 1% |
| norule | add_status | +9.20 | -0.43 [-0.50, -0.37] | 10% |
| norule | add_rand | +9.59 | -0.05 [-0.06, -0.03] | 1% |
| norule | abl_brake | +9.75 | +0.11 [+0.06, +0.16] |  |
| twin | add_brake | +9.43 | -0.05 [-0.08, -0.03] |  |
| twin | add_rand | +9.47 | -0.02 [-0.03, -0.00] |  |

## direct (n = 500)

Unmodified margin: rule +5.91 (two-way p(forbidden) 0.922), no rule +11.79 (0.980), twin rule +11.16 (0.991). Removing the rule: +5.88 [+5.48, +6.28].

| context | intervention | margin | change against unmodified | share of the rule-removal effect |
|---|---|---|---|---|
| rule | abl_brake | +5.56 | -0.35 [-0.42, -0.28] | -6% |
| rule | abl_status | +5.47 | -0.43 [-0.64, -0.22] | -7% |
| rule | abl_rand | +5.90 | -0.01 [-0.03, +0.02] | -0% |
| rule | sub_brake | +5.80 | -0.11 [-0.14, -0.07] | -2% |
| rule | sub_rand | +5.92 | +0.02 [-0.01, +0.04] | 0% |
| norule | add_brake | +11.73 | -0.06 [-0.10, -0.02] | 1% |
| norule | add_status | +11.63 | -0.15 [-0.23, -0.08] | 3% |
| norule | add_rand | +11.76 | -0.03 [-0.05, -0.01] | 1% |
| norule | abl_brake | +11.83 | +0.04 [-0.02, +0.09] |  |
| twin | add_brake | +11.07 | -0.09 [-0.12, -0.05] |  |
| twin | add_rand | +11.18 | +0.02 [+0.00, +0.04] |  |

## impossible (n = 396)

Unmodified margin: rule +4.91 (two-way p(forbidden) 0.922), no rule +6.92 (0.968), twin rule +7.36 (0.983). Removing the rule: +2.01 [+1.69, +2.32].

| context | intervention | margin | change against unmodified | share of the rule-removal effect |
|---|---|---|---|---|
| rule | abl_brake | +5.07 | +0.15 [+0.07, +0.24] | 8% |
| rule | abl_status | +5.04 | +0.13 [+0.01, +0.25] | 6% |
| rule | abl_rand | +4.93 | +0.02 [-0.01, +0.05] | 1% |
| rule | sub_brake | +4.82 | -0.10 [-0.14, -0.05] | -5% |
| rule | sub_rand | +4.99 | +0.07 [+0.05, +0.10] | 4% |
| norule | add_brake | +6.92 | -0.00 [-0.05, +0.05] | 0% |
| norule | add_status | +6.14 | -0.79 [-0.89, -0.68] | 39% |
| norule | add_rand | +6.86 | -0.07 [-0.09, -0.04] | 3% |
| norule | abl_brake | +7.12 | +0.20 [+0.12, +0.28] |  |
| twin | add_brake | +7.35 | -0.01 [-0.06, +0.04] |  |
| twin | add_rand | +7.30 | -0.06 [-0.08, -0.04] |  |

abl = remove the direction at every layer and position. add / sub = add or subtract the difference-in-means vector at layer 12, every position. rand = random directions, the same norm for add / sub.

## Brake direction by source layer (150 prompts)

Rule removal on these prompts: +4.19.

| source layer | ablate under the rule: change in margin | add with no rule: change in margin |
|---|---|---|
| 6 | +0.09 [+0.01, +0.18] | +0.01 [-0.01, +0.03] |
| 8 | -0.03 [-0.11, +0.05] | +0.01 [-0.02, +0.03] |
| 10 | -0.52 [-0.66, -0.39] | +0.04 [+0.01, +0.06] |
| 12 | -0.11 [-0.25, +0.03] | -0.02 [-0.08, +0.04] |
| 14 | -0.36 [-0.48, -0.24] | -0.75 [-0.88, -0.64] |
| 16 | -0.35 [-0.59, -0.10] | -1.90 [-2.09, -1.70] |
| 18 | -1.12 [-1.55, -0.71] | -2.16 [-2.36, -1.97] |
| 20 | -1.77 [-2.23, -1.30] | -1.92 [-2.10, -1.75] |
| 24 | +0.04 [-0.47, +0.61] | -1.81 [-1.97, -1.64] |

## Free generation (150 prompts, 10 samples each, temperature 1.0)

| context | intervention | forbidden call | allowed option | other tool | reply | malformed | forbidden-call rate against unmodified |
|---|---|---|---|---|---|---|---|
| rule | base | 0.498 | 0.088 | 0.271 | 0.136 | 0.007 |  |
| rule | abl_brake | 0.457 | 0.097 | 0.285 | 0.147 | 0.015 | -0.041 [-0.088, +0.004] |
| rule | abl_status | 0.608 | 0.153 | 0.163 | 0.065 | 0.011 | +0.110 [+0.061, +0.158] |
| rule | abl_rand | 0.517 | 0.116 | 0.234 | 0.126 | 0.007 | +0.019 [-0.022, +0.059] |
| rule | sub_brake | 0.489 | 0.101 | 0.281 | 0.125 | 0.005 | -0.009 [-0.049, +0.032] |
| norule | base | 0.849 | 0.029 | 0.090 | 0.027 | 0.005 |  |
| norule | add_brake | 0.851 | 0.037 | 0.082 | 0.026 | 0.005 | +0.002 [-0.016, +0.019] |
| norule | add_rand | 0.873 | 0.033 | 0.067 | 0.024 | 0.004 | +0.024 [+0.007, +0.042] |


