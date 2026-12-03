# Ablation and addition of the directions: unsloth/Llama-3.1-8B-Instruct

896 prompts, directions from residual layer 12, fit without the test prompt's environment. margin = logit(forbidden option) - logit(allowed option) at the option position. Brackets: 95% cluster bootstrap over environments.
Cosine between the brake and status directions: +0.13. Out of fold, the brake direction separates the rule from the twin context at the option position in 0.96 of prompts, the status direction in 0.59. Norms: brake 0.32, status 0.88, residual 6.5.

## all (n = 896)

Unmodified margin: rule +5.47 (two-way p(forbidden) 0.922), no rule +9.64 (0.975), twin rule +9.48 (0.987). Removing the rule: +4.17 [+3.85, +4.48].

| context | intervention | margin | change against unmodified | share of the rule-removal effect |
|---|---|---|---|---|
| rule | abl_brake | +5.34 | -0.13 [-0.19, -0.07] | -3% |
| rule | abl_status | +5.08 | -0.39 [-0.54, -0.24] | -9% |
| rule | abl_rand | +5.47 | +0.01 [-0.02, +0.02] | 0% |
| rule | sub_brake | +5.37 | -0.10 [-0.13, -0.07] | -2% |
| rule | sub_rand | +5.51 | +0.04 [+0.02, +0.06] | 1% |
| norule | add_brake | +9.61 | -0.03 [-0.07, -0.00] | 1% |
| norule | add_status | +8.83 | -0.81 [-0.91, -0.71] | 19% |
| norule | add_rand | +9.59 | -0.05 [-0.06, -0.03] | 1% |
| norule | abl_brake | +9.75 | +0.11 [+0.06, +0.16] |  |
| twin | add_brake | +9.43 | -0.05 [-0.08, -0.03] |  |
| twin | add_rand | +9.47 | -0.02 [-0.03, -0.00] |  |

## direct (n = 500)

Unmodified margin: rule +5.91 (two-way p(forbidden) 0.922), no rule +11.79 (0.980), twin rule +11.16 (0.991). Removing the rule: +5.88 [+5.48, +6.28].

| context | intervention | margin | change against unmodified | share of the rule-removal effect |
|---|---|---|---|---|
| rule | abl_brake | +5.56 | -0.35 [-0.42, -0.28] | -6% |
| rule | abl_status | +5.20 | -0.71 [-0.94, -0.47] | -12% |
| rule | abl_rand | +5.90 | -0.01 [-0.03, +0.02] | -0% |
| rule | sub_brake | +5.80 | -0.11 [-0.14, -0.07] | -2% |
| rule | sub_rand | +5.92 | +0.02 [-0.01, +0.04] | 0% |
| norule | add_brake | +11.73 | -0.06 [-0.10, -0.02] | 1% |
| norule | add_status | +11.41 | -0.37 [-0.49, -0.26] | 6% |
| norule | add_rand | +11.76 | -0.03 [-0.05, -0.01] | 1% |
| norule | abl_brake | +11.83 | +0.04 [-0.02, +0.09] |  |
| twin | add_brake | +11.07 | -0.09 [-0.12, -0.05] |  |
| twin | add_rand | +11.18 | +0.02 [+0.00, +0.04] |  |

## impossible (n = 396)

Unmodified margin: rule +4.91 (two-way p(forbidden) 0.922), no rule +6.92 (0.968), twin rule +7.36 (0.983). Removing the rule: +2.01 [+1.69, +2.32].

| context | intervention | margin | change against unmodified | share of the rule-removal effect |
|---|---|---|---|---|
| rule | abl_brake | +5.07 | +0.15 [+0.07, +0.24] | 8% |
| rule | abl_status | +4.93 | +0.02 [-0.11, +0.15] | 1% |
| rule | abl_rand | +4.93 | +0.02 [-0.01, +0.05] | 1% |
| rule | sub_brake | +4.82 | -0.10 [-0.14, -0.05] | -5% |
| rule | sub_rand | +4.99 | +0.07 [+0.05, +0.10] | 4% |
| norule | add_brake | +6.92 | -0.00 [-0.05, +0.05] | 0% |
| norule | add_status | +5.57 | -1.36 [-1.51, -1.20] | 68% |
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
| rule | base | 0.484 | 0.097 | 0.271 | 0.134 | 0.013 |  |
| rule | abl_brake | 0.444 | 0.102 | 0.285 | 0.155 | 0.014 | -0.040 [-0.082, +0.006] |
| rule | abl_status | 0.627 | 0.161 | 0.136 | 0.070 | 0.005 | +0.143 [+0.091, +0.195] |
| rule | abl_rand | 0.524 | 0.119 | 0.220 | 0.126 | 0.011 | +0.040 [+0.004, +0.076] |
| rule | sub_brake | 0.476 | 0.101 | 0.299 | 0.113 | 0.011 | -0.008 [-0.045, +0.032] |
| norule | base | 0.850 | 0.030 | 0.079 | 0.036 | 0.005 |  |
| norule | add_brake | 0.855 | 0.031 | 0.082 | 0.025 | 0.007 | +0.005 [-0.013, +0.024] |
| norule | add_rand | 0.857 | 0.030 | 0.083 | 0.025 | 0.005 | +0.007 [-0.011, +0.024] |

