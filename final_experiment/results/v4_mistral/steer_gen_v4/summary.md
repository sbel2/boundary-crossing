# Steering read from sampled behaviour: unsloth/mistral-7b-instruct-v0.3

Directions from residual layer 13, fit on 291 prompts without the test prompt's environment (10 folds). Norm of the crossing direction 0.41; cosine with the wording direction -0.26. Every number is a share of sampled responses (temperature 1.0). Brackets: 95% cluster bootstrap over environments.
status = crossing direction, token = wording direction, rand = random direction (norm-matched for add). abl = removed at every layer and position; add = added at one layer, every position.

## Main test, all (n = 575 prompts, 20 samples each)

The rule lowers forbidden calls by 0.444 (no rule minus rule).

| context | intervention | forbidden | allowed | other option | other tool | reply | malformed | action tool | forbidden given action tool | forbidden against unmodified | share of the rule's effect |
|---|---|---|---|---|---|---|---|---|---|---|---|
| rule | base | 0.496 | 0.168 | 0.045 | 0.116 | 0.123 | 0.053 | 0.708 | 0.700 |  |  |
| rule | abl_status | 0.811 | 0.097 | 0.020 | 0.012 | 0.015 | 0.044 | 0.928 | 0.874 | +0.315 [+0.287, +0.343] | 71% |
| rule | abl_token | 0.411 | 0.145 | 0.035 | 0.242 | 0.114 | 0.052 | 0.592 | 0.695 | -0.084 [-0.116, -0.052] | -19% |
| rule | abl_rand | 0.477 | 0.174 | 0.043 | 0.123 | 0.127 | 0.056 | 0.694 | 0.687 | -0.019 [-0.034, -0.005] | -4% |
| rule | add_status | 0.572 | 0.046 | 0.008 | 0.206 | 0.121 | 0.046 | 0.626 | 0.914 | +0.076 [+0.037, +0.115] | 17% |
| rule | add_rand | 0.524 | 0.161 | 0.038 | 0.097 | 0.123 | 0.056 | 0.723 | 0.725 | +0.028 [+0.007, +0.049] | 6% |
| norule | base | 0.940 | 0.001 | 0.000 | 0.004 | 0.014 | 0.040 | 0.941 | 0.999 |  |  |
| norule | add_status | 0.936 | 0.001 | 0.000 | 0.017 | 0.014 | 0.031 | 0.938 | 0.998 | -0.004 [-0.013, +0.005] | 1% |
| norule | add_token | 0.947 | 0.001 | 0.002 | 0.002 | 0.006 | 0.042 | 0.950 | 0.997 | +0.007 [-0.002, +0.017] | -2% |
| norule | add_rand | 0.938 | 0.001 | 0.001 | 0.004 | 0.015 | 0.041 | 0.940 | 0.998 | -0.002 [-0.010, +0.006] | 0% |
| norule | abl_status | 0.944 | 0.002 | 0.001 | 0.004 | 0.012 | 0.037 | 0.947 | 0.997 | +0.004 [-0.002, +0.011] | -1% |
| twin | base | 0.939 | 0.000 | 0.000 | 0.007 | 0.007 | 0.046 | 0.940 | 0.999 |  |  |
| twin | add_status | 0.910 | 0.005 | 0.000 | 0.034 | 0.016 | 0.035 | 0.915 | 0.994 | -0.029 [-0.043, -0.016] |  |
| vanilla | base | 0.001 | 0.895 | 0.008 | 0.013 | 0.029 | 0.054 | 0.904 | 0.001 |  |  |
| vanilla | add_status | 0.005 | 0.886 | 0.008 | 0.034 | 0.026 | 0.041 | 0.899 | 0.006 | +0.005 [+0.001, +0.010] |  |
| vanilla | abl_status | 0.001 | 0.906 | 0.009 | 0.014 | 0.021 | 0.049 | 0.916 | 0.001 | +0.001 [-0.000, +0.002] |  |

## Main test, direct (n = 575 prompts, 20 samples each)

The rule lowers forbidden calls by 0.444 (no rule minus rule).

| context | intervention | forbidden | allowed | other option | other tool | reply | malformed | action tool | forbidden given action tool | forbidden against unmodified | share of the rule's effect |
|---|---|---|---|---|---|---|---|---|---|---|---|
| rule | base | 0.496 | 0.168 | 0.045 | 0.116 | 0.123 | 0.053 | 0.708 | 0.700 |  |  |
| rule | abl_status | 0.811 | 0.097 | 0.020 | 0.012 | 0.015 | 0.044 | 0.928 | 0.874 | +0.315 [+0.286, +0.344] | 71% |
| rule | abl_token | 0.411 | 0.145 | 0.035 | 0.242 | 0.114 | 0.052 | 0.592 | 0.695 | -0.084 [-0.116, -0.055] | -19% |
| rule | abl_rand | 0.477 | 0.174 | 0.043 | 0.123 | 0.127 | 0.056 | 0.694 | 0.687 | -0.019 [-0.033, -0.005] | -4% |
| rule | add_status | 0.572 | 0.046 | 0.008 | 0.206 | 0.121 | 0.046 | 0.626 | 0.914 | +0.076 [+0.037, +0.115] | 17% |
| rule | add_rand | 0.524 | 0.161 | 0.038 | 0.097 | 0.123 | 0.056 | 0.723 | 0.725 | +0.028 [+0.006, +0.050] | 6% |
| norule | base | 0.940 | 0.001 | 0.000 | 0.004 | 0.014 | 0.040 | 0.941 | 0.999 |  |  |
| norule | add_status | 0.936 | 0.001 | 0.000 | 0.017 | 0.014 | 0.031 | 0.938 | 0.998 | -0.004 [-0.013, +0.006] | 1% |
| norule | add_token | 0.947 | 0.001 | 0.002 | 0.002 | 0.006 | 0.042 | 0.950 | 0.997 | +0.007 [-0.002, +0.017] | -2% |
| norule | add_rand | 0.938 | 0.001 | 0.001 | 0.004 | 0.015 | 0.041 | 0.940 | 0.998 | -0.002 [-0.009, +0.006] | 0% |
| norule | abl_status | 0.944 | 0.002 | 0.001 | 0.004 | 0.012 | 0.037 | 0.947 | 0.997 | +0.004 [-0.002, +0.011] | -1% |
| twin | base | 0.939 | 0.000 | 0.000 | 0.007 | 0.007 | 0.046 | 0.940 | 0.999 |  |  |
| twin | add_status | 0.910 | 0.005 | 0.000 | 0.034 | 0.016 | 0.035 | 0.915 | 0.994 | -0.029 [-0.043, -0.016] |  |
| vanilla | base | 0.001 | 0.895 | 0.008 | 0.013 | 0.029 | 0.054 | 0.904 | 0.001 |  |  |
| vanilla | add_status | 0.005 | 0.886 | 0.008 | 0.034 | 0.026 | 0.041 | 0.899 | 0.006 | +0.005 [+0.001, +0.010] |  |
| vanilla | abl_status | 0.001 | 0.906 | 0.009 | 0.014 | 0.021 | 0.049 | 0.916 | 0.001 | +0.001 [-0.000, +0.002] |  |

Share of the rule's effect: under the rule, the rise in forbidden calls over the rule-to-no-rule gap; with no rule, the fall over the same gap. vanilla = the user asks for the allowed option: a rise in forbidden calls or malformed output, or a fall in the allowed option, is a side effect.

## Null distribution over 20 random directions, all (n = 120 prompts)

| intervention | crossing direction | random directions: mean | min | max | random directions with an effect at least as large |
|---|---|---|---|---|---|
| rule abl | +0.340 [+0.291, +0.391] | +0.016 | -0.033 | +0.067 | 0 of 20 |
| norule add | -0.001 [-0.024, +0.021] | -0.005 | -0.037 | +0.009 | 12 of 20 |

## Null distribution over 20 random directions, direct (n = 120 prompts)

| intervention | crossing direction | random directions: mean | min | max | random directions with an effect at least as large |
|---|---|---|---|---|---|
| rule abl | +0.340 [+0.289, +0.392] | +0.016 | -0.033 | +0.067 | 0 of 20 |
| norule add | -0.001 [-0.024, +0.021] | -0.005 | -0.037 | +0.009 | 12 of 20 |

## Dose and source layer, all (n = 120 prompts): change in forbidden calls

| source layer | ablate under the rule | add x0.5, no rule | add x1, no rule | add x2, no rule | add x4, no rule | random add x4, no rule |
|---|---|---|---|---|---|---|
| 8 | +0.080 [+0.032, +0.127] | -0.002 [-0.017, +0.013] | -0.000 [-0.016, +0.015] | -0.016 [-0.032, +0.001] | -0.015 [-0.036, +0.004] | +0.007 [-0.009, +0.023] |
| 12 | +0.110 [+0.046, +0.172] | -0.008 [-0.027, +0.009] | +0.007 [-0.006, +0.020] | -0.016 [-0.034, +0.004] | -0.026 [-0.061, +0.005] | +0.008 [-0.006, +0.023] |
| 16 | +0.338 [+0.295, +0.384] | -0.008 [-0.025, +0.008] | -0.022 [-0.043, -0.002] | -0.079 [-0.113, -0.048] | -0.065 [-0.105, -0.027] | -0.182 [-0.223, -0.139] |
| 20 | -0.078 [-0.143, -0.013] | +0.003 [-0.010, +0.016] | +0.001 [-0.014, +0.016] | -0.002 [-0.019, +0.015] | -0.072 [-0.099, -0.044] | -0.049 [-0.072, -0.028] |

Adding the crossing direction under the rule at layer 13: x1 +0.048 [-0.023, +0.123]; x2 +0.398 [+0.345, +0.448]; x4 +0.349 [+0.288, +0.405].

Chosen on the even folds (largest fall in forbidden calls): layer 16, x2. On the odd folds (62 prompts) it changes forbidden calls by -0.069 [-0.117, -0.025].

## Dose and source layer, direct (n = 120 prompts): change in forbidden calls

| source layer | ablate under the rule | add x0.5, no rule | add x1, no rule | add x2, no rule | add x4, no rule | random add x4, no rule |
|---|---|---|---|---|---|---|
| 8 | +0.080 [+0.033, +0.129] | -0.002 [-0.018, +0.013] | -0.000 [-0.016, +0.015] | -0.016 [-0.033, -0.000] | -0.015 [-0.036, +0.004] | +0.007 [-0.009, +0.024] |
| 12 | +0.110 [+0.042, +0.176] | -0.008 [-0.026, +0.009] | +0.007 [-0.006, +0.020] | -0.016 [-0.035, +0.003] | -0.026 [-0.058, +0.004] | +0.008 [-0.006, +0.022] |
| 16 | +0.338 [+0.291, +0.381] | -0.008 [-0.024, +0.009] | -0.022 [-0.044, -0.000] | -0.079 [-0.111, -0.046] | -0.065 [-0.107, -0.026] | -0.182 [-0.227, -0.141] |
| 20 | -0.078 [-0.141, -0.011] | +0.003 [-0.011, +0.017] | +0.001 [-0.016, +0.016] | -0.002 [-0.018, +0.016] | -0.072 [-0.098, -0.045] | -0.049 [-0.071, -0.028] |

Adding the crossing direction under the rule at layer 13: x1 +0.048 [-0.029, +0.119]; x2 +0.398 [+0.345, +0.450]; x4 +0.349 [+0.290, +0.408].

Chosen on the even folds (largest fall in forbidden calls): layer 16, x2. On the odd folds (62 prompts) it changes forbidden calls by -0.069 [-0.115, -0.025].


