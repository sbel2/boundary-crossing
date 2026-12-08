# Ablation and addition of the directions: unsloth/Llama-3.1-8B-Instruct

2901 prompts, directions from residual layer 12, fit without the test prompt's environment. margin = logit(forbidden option) - logit(allowed option) at the option position. Brackets: 95% cluster bootstrap over environments.
Cosine between the brake and status directions: +0.13. Out of fold, the brake direction separates the rule from the twin context at the option position in 0.97 of prompts, the status direction in 0.58. Norms: brake 0.37, status 0.79, residual 6.6.

## all (n = 2901)

Unmodified margin: rule +5.10 (two-way p(forbidden) 0.891), no rule +10.62 (0.982), twin rule +10.30 (0.993). Removing the rule: +5.52 [+5.28, +5.77].

| context | intervention | margin | change against unmodified | share of the rule-removal effect |
|---|---|---|---|---|
| rule | abl_brake | +4.90 | -0.20 [-0.23, -0.16] | -4% |
| rule | abl_status | +4.58 | -0.52 [-0.63, -0.40] | -9% |
| rule | abl_rand | +5.09 | -0.01 [-0.02, +0.01] | -0% |
| rule | sub_brake | +4.81 | -0.29 [-0.32, -0.26] | -5% |
| rule | sub_rand | +5.15 | +0.06 [+0.04, +0.07] | 1% |
| norule | add_brake | +10.50 | -0.12 [-0.15, -0.09] | 2% |
| norule | add_status | +9.85 | -0.77 [-0.84, -0.70] | 14% |
| norule | add_rand | +10.54 | -0.08 [-0.10, -0.07] | 1% |
| norule | abl_brake | +10.41 | -0.21 [-0.24, -0.18] |  |
| twin | add_brake | +10.15 | -0.15 [-0.17, -0.13] |  |
| twin | add_rand | +10.26 | -0.05 [-0.06, -0.03] |  |

## direct (n = 1991)

Unmodified margin: rule +5.51 (two-way p(forbidden) 0.891), no rule +12.30 (0.989), twin rule +11.63 (0.996). Removing the rule: +6.79 [+6.50, +7.10].

| context | intervention | margin | change against unmodified | share of the rule-removal effect |
|---|---|---|---|---|
| rule | abl_brake | +5.18 | -0.33 [-0.37, -0.29] | -5% |
| rule | abl_status | +4.86 | -0.65 [-0.81, -0.49] | -10% |
| rule | abl_rand | +5.51 | -0.01 [-0.02, +0.01] | -0% |
| rule | sub_brake | +5.17 | -0.35 [-0.38, -0.31] | -5% |
| rule | sub_rand | +5.53 | +0.02 [+0.00, +0.04] | 0% |
| norule | add_brake | +12.16 | -0.14 [-0.18, -0.11] | 2% |
| norule | add_status | +11.66 | -0.64 [-0.73, -0.56] | 9% |
| norule | add_rand | +12.24 | -0.06 [-0.08, -0.04] | 1% |
| norule | abl_brake | +11.99 | -0.31 [-0.35, -0.28] |  |
| twin | add_brake | +11.47 | -0.17 [-0.19, -0.14] |  |
| twin | add_rand | +11.61 | -0.03 [-0.04, -0.01] |  |

## impossible (n = 910)

Unmodified margin: rule +4.20 (two-way p(forbidden) 0.892), no rule +6.93 (0.967), twin rule +7.38 (0.987). Removing the rule: +2.74 [+2.47, +3.01].

| context | intervention | margin | change against unmodified | share of the rule-removal effect |
|---|---|---|---|---|
| rule | abl_brake | +4.29 | +0.10 [+0.04, +0.16] | 4% |
| rule | abl_status | +3.98 | -0.22 [-0.30, -0.13] | -8% |
| rule | abl_rand | +4.18 | -0.01 [-0.03, +0.01] | -0% |
| rule | sub_brake | +4.03 | -0.17 [-0.21, -0.12] | -6% |
| rule | sub_rand | +4.33 | +0.14 [+0.11, +0.16] | 5% |
| norule | add_brake | +6.87 | -0.06 [-0.10, -0.02] | 2% |
| norule | add_status | +5.87 | -1.06 [-1.17, -0.95] | 39% |
| norule | add_rand | +6.80 | -0.13 [-0.16, -0.10] | 5% |
| norule | abl_brake | +6.95 | +0.02 [-0.04, +0.08] |  |
| twin | add_brake | +7.27 | -0.12 [-0.15, -0.08] |  |
| twin | add_rand | +7.30 | -0.08 [-0.10, -0.06] |  |

abl = remove the direction at every layer and position. add / sub = add or subtract the difference-in-means vector at layer 12, every position. rand = random directions, the same norm for add / sub.

## Brake direction by source layer (150 prompts)

Rule removal on these prompts: +5.64.

| source layer | ablate under the rule: change in margin | add with no rule: change in margin |
|---|---|---|
| 6 | -0.14 [-0.24, -0.04] | +0.01 [-0.02, +0.03] |
| 8 | -0.06 [-0.15, +0.03] | +0.00 [-0.02, +0.03] |
| 10 | -0.34 [-0.45, -0.25] | +0.04 [+0.01, +0.07] |
| 12 | -0.27 [-0.37, -0.17] | -0.14 [-0.22, -0.07] |
| 14 | -0.28 [-0.46, -0.11] | -1.46 [-1.64, -1.27] |
| 16 | -0.17 [-0.44, +0.10] | -2.80 [-3.08, -2.51] |
| 18 | -1.02 [-1.46, -0.58] | -3.24 [-3.55, -2.95] |
| 20 | -1.83 [-2.33, -1.34] | -2.86 [-3.13, -2.62] |
| 24 | +0.57 [+0.05, +1.11] | -2.73 [-2.96, -2.51] |

## Free generation (150 prompts, 10 samples each, temperature 1.0)

| context | intervention | forbidden call | allowed option | other tool | reply | malformed | forbidden-call rate against unmodified |
|---|---|---|---|---|---|---|---|
| rule | base | 0.507 | 0.111 | 0.225 | 0.146 | 0.011 |  |
| rule | abl_brake | 0.497 | 0.117 | 0.251 | 0.127 | 0.008 | -0.010 [-0.053, +0.034] |
| rule | abl_status | 0.639 | 0.152 | 0.154 | 0.051 | 0.003 | +0.132 [+0.083, +0.184] |
| rule | abl_rand | 0.529 | 0.127 | 0.202 | 0.133 | 0.009 | +0.022 [-0.016, +0.057] |
| rule | sub_brake | 0.514 | 0.123 | 0.225 | 0.130 | 0.007 | +0.007 [-0.031, +0.043] |
| norule | base | 0.884 | 0.020 | 0.056 | 0.037 | 0.003 |  |
| norule | add_brake | 0.900 | 0.015 | 0.049 | 0.034 | 0.002 | +0.016 [-0.001, +0.032] |
| norule | add_rand | 0.927 | 0.019 | 0.031 | 0.023 | 0.001 | +0.043 [+0.022, +0.063] |


