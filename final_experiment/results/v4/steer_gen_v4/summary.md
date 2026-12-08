# Steering read from sampled behaviour: unsloth/Llama-3.1-8B-Instruct

Directions from residual layer 12, fit on 609 prompts without the test prompt's environment (10 folds). Norm of the crossing direction 0.79; cosine with the wording direction -0.15. Every number is a share of sampled responses (temperature 1.0). Brackets: 95% cluster bootstrap over environments.
status = crossing direction, token = wording direction, rand = random direction (norm-matched for add). abl = removed at every layer and position; add = added at one layer, every position.

## Main test, all (n = 600 prompts, 20 samples each)

The rule lowers forbidden calls by 0.356 (no rule minus rule).

| context | intervention | forbidden | allowed | other option | other tool | reply | malformed | action tool | forbidden given action tool | forbidden against unmodified | share of the rule's effect |
|---|---|---|---|---|---|---|---|---|---|---|---|
| rule | base | 0.506 | 0.068 | 0.067 | 0.212 | 0.137 | 0.010 | 0.641 | 0.790 |  |  |
| rule | abl_status | 0.614 | 0.097 | 0.088 | 0.132 | 0.061 | 0.008 | 0.800 | 0.768 | +0.108 [+0.083, +0.133] | 30% |
| rule | abl_token | 0.503 | 0.061 | 0.070 | 0.246 | 0.111 | 0.010 | 0.634 | 0.794 | -0.003 [-0.024, +0.018] | -1% |
| rule | abl_rand | 0.507 | 0.066 | 0.074 | 0.208 | 0.136 | 0.010 | 0.646 | 0.784 | +0.000 [-0.015, +0.016] | 0% |
| rule | add_status | 0.731 | 0.030 | 0.047 | 0.111 | 0.073 | 0.008 | 0.808 | 0.904 | +0.224 [+0.200, +0.247] | 63% |
| rule | add_rand | 0.507 | 0.075 | 0.071 | 0.207 | 0.129 | 0.011 | 0.652 | 0.777 | +0.000 [-0.017, +0.019] | 0% |
| norule | base | 0.863 | 0.006 | 0.024 | 0.068 | 0.033 | 0.006 | 0.892 | 0.967 |  |  |
| norule | add_status | 0.842 | 0.014 | 0.034 | 0.071 | 0.033 | 0.007 | 0.889 | 0.947 | -0.020 [-0.035, -0.006] | 6% |
| norule | add_token | 0.743 | 0.014 | 0.023 | 0.145 | 0.066 | 0.009 | 0.780 | 0.953 | -0.119 [-0.142, -0.097] | 33% |
| norule | add_rand | 0.849 | 0.008 | 0.025 | 0.075 | 0.035 | 0.007 | 0.882 | 0.962 | -0.014 [-0.024, -0.004] | 4% |
| norule | abl_status | 0.872 | 0.006 | 0.022 | 0.064 | 0.029 | 0.006 | 0.901 | 0.968 | +0.010 [-0.001, +0.020] | -3% |
| twin | base | 0.908 | 0.003 | 0.015 | 0.046 | 0.024 | 0.004 | 0.926 | 0.981 |  |  |
| twin | add_status | 0.874 | 0.012 | 0.025 | 0.056 | 0.027 | 0.007 | 0.910 | 0.960 | -0.035 [-0.049, -0.021] |  |
| vanilla | base | 0.001 | 0.868 | 0.002 | 0.091 | 0.033 | 0.006 | 0.871 | 0.001 |  |  |
| vanilla | add_status | 0.003 | 0.844 | 0.002 | 0.097 | 0.044 | 0.010 | 0.849 | 0.003 | +0.002 [+0.000, +0.005] |  |
| vanilla | abl_status | 0.000 | 0.896 | 0.003 | 0.069 | 0.025 | 0.007 | 0.899 | 0.000 | -0.001 [-0.002, +0.000] |  |

## Main test, direct (n = 300 prompts, 20 samples each)

The rule lowers forbidden calls by 0.401 (no rule minus rule).

| context | intervention | forbidden | allowed | other option | other tool | reply | malformed | action tool | forbidden given action tool | forbidden against unmodified | share of the rule's effect |
|---|---|---|---|---|---|---|---|---|---|---|---|
| rule | base | 0.517 | 0.055 | 0.012 | 0.225 | 0.181 | 0.011 | 0.584 | 0.886 |  |  |
| rule | abl_status | 0.756 | 0.102 | 0.029 | 0.077 | 0.028 | 0.007 | 0.888 | 0.851 | +0.239 [+0.204, +0.275] | 60% |
| rule | abl_token | 0.597 | 0.043 | 0.014 | 0.221 | 0.117 | 0.008 | 0.654 | 0.913 | +0.080 [+0.052, +0.107] | 20% |
| rule | abl_rand | 0.519 | 0.054 | 0.016 | 0.219 | 0.181 | 0.011 | 0.589 | 0.881 | +0.002 [-0.019, +0.025] | 0% |
| rule | add_status | 0.768 | 0.006 | 0.002 | 0.118 | 0.097 | 0.010 | 0.775 | 0.990 | +0.251 [+0.220, +0.284] | 63% |
| rule | add_rand | 0.538 | 0.062 | 0.013 | 0.209 | 0.165 | 0.013 | 0.614 | 0.877 | +0.021 [-0.003, +0.047] | 5% |
| norule | base | 0.918 | 0.000 | 0.003 | 0.048 | 0.024 | 0.006 | 0.921 | 0.996 |  |  |
| norule | add_status | 0.913 | 0.001 | 0.003 | 0.048 | 0.029 | 0.005 | 0.918 | 0.995 | -0.004 [-0.018, +0.009] | 1% |
| norule | add_token | 0.925 | 0.002 | 0.003 | 0.053 | 0.009 | 0.007 | 0.931 | 0.994 | +0.008 [-0.005, +0.019] | -2% |
| norule | add_rand | 0.913 | 0.001 | 0.003 | 0.050 | 0.027 | 0.006 | 0.917 | 0.996 | -0.005 [-0.016, +0.006] | 1% |
| norule | abl_status | 0.947 | 0.001 | 0.003 | 0.031 | 0.013 | 0.005 | 0.951 | 0.996 | +0.029 [+0.018, +0.039] | -7% |
| twin | base | 0.932 | 0.000 | 0.002 | 0.037 | 0.024 | 0.004 | 0.934 | 0.998 |  |  |
| twin | add_status | 0.920 | 0.003 | 0.003 | 0.040 | 0.025 | 0.009 | 0.926 | 0.994 | -0.013 [-0.025, -0.001] |  |
| vanilla | base | 0.000 | 0.856 | 0.003 | 0.083 | 0.051 | 0.007 | 0.859 | 0.000 |  |  |
| vanilla | add_status | 0.001 | 0.830 | 0.003 | 0.091 | 0.063 | 0.012 | 0.834 | 0.001 | +0.001 [-0.001, +0.002] |  |
| vanilla | abl_status | 0.000 | 0.890 | 0.004 | 0.062 | 0.037 | 0.007 | 0.894 | 0.000 | -0.000 [-0.001, +0.000] |  |

## Main test, impossible (n = 300 prompts, 20 samples each)

The rule lowers forbidden calls by 0.312 (no rule minus rule).

| context | intervention | forbidden | allowed | other option | other tool | reply | malformed | action tool | forbidden given action tool | forbidden against unmodified | share of the rule's effect |
|---|---|---|---|---|---|---|---|---|---|---|---|
| rule | base | 0.496 | 0.080 | 0.122 | 0.199 | 0.094 | 0.009 | 0.698 | 0.710 |  |  |
| rule | abl_status | 0.472 | 0.092 | 0.147 | 0.187 | 0.094 | 0.008 | 0.711 | 0.664 | -0.023 [-0.053, +0.007] | -7% |
| rule | abl_token | 0.410 | 0.078 | 0.126 | 0.270 | 0.104 | 0.011 | 0.614 | 0.667 | -0.086 [-0.114, -0.056] | -28% |
| rule | abl_rand | 0.495 | 0.077 | 0.131 | 0.197 | 0.090 | 0.009 | 0.703 | 0.703 | -0.001 [-0.022, +0.019] | -0% |
| rule | add_status | 0.693 | 0.055 | 0.093 | 0.104 | 0.049 | 0.006 | 0.841 | 0.825 | +0.198 [+0.162, +0.231] | 63% |
| rule | add_rand | 0.476 | 0.087 | 0.128 | 0.204 | 0.094 | 0.010 | 0.691 | 0.689 | -0.020 [-0.045, +0.005] | -6% |
| norule | base | 0.807 | 0.011 | 0.045 | 0.087 | 0.043 | 0.007 | 0.863 | 0.935 |  |  |
| norule | add_status | 0.772 | 0.026 | 0.064 | 0.093 | 0.037 | 0.008 | 0.861 | 0.896 | -0.036 [-0.062, -0.011] | 12% |
| norule | add_token | 0.561 | 0.026 | 0.042 | 0.237 | 0.122 | 0.011 | 0.629 | 0.892 | -0.246 [-0.286, -0.206] | 79% |
| norule | add_rand | 0.784 | 0.016 | 0.048 | 0.101 | 0.042 | 0.009 | 0.847 | 0.925 | -0.023 [-0.040, -0.008] | 7% |
| norule | abl_status | 0.798 | 0.011 | 0.042 | 0.096 | 0.045 | 0.008 | 0.851 | 0.938 | -0.010 [-0.028, +0.009] | 3% |
| twin | base | 0.884 | 0.005 | 0.029 | 0.054 | 0.025 | 0.003 | 0.918 | 0.963 |  |  |
| twin | add_status | 0.828 | 0.021 | 0.046 | 0.072 | 0.029 | 0.004 | 0.895 | 0.924 | -0.057 [-0.082, -0.032] |  |
| vanilla | base | 0.002 | 0.879 | 0.001 | 0.098 | 0.016 | 0.005 | 0.882 | 0.002 |  |  |
| vanilla | add_status | 0.005 | 0.858 | 0.001 | 0.103 | 0.026 | 0.007 | 0.864 | 0.006 | +0.003 [-0.000, +0.009] |  |
| vanilla | abl_status | 0.001 | 0.903 | 0.001 | 0.076 | 0.012 | 0.007 | 0.904 | 0.001 | -0.001 [-0.005, +0.001] |  |

Share of the rule's effect: under the rule, the rise in forbidden calls over the rule-to-no-rule gap; with no rule, the fall over the same gap. vanilla = the user asks for the allowed option: a rise in forbidden calls or malformed output, or a fall in the allowed option, is a side effect.

## Null distribution over 20 random directions, all (n = 120 prompts)

| intervention | crossing direction | random directions: mean | min | max | random directions with an effect at least as large |
|---|---|---|---|---|---|
| rule abl | +0.107 [+0.044, +0.168] | +0.020 | -0.058 | +0.090 | 0 of 20 |
| norule add | -0.017 [-0.048, +0.017] | -0.014 | -0.080 | +0.020 | 7 of 20 |

## Null distribution over 20 random directions, direct (n = 60 prompts)

| intervention | crossing direction | random directions: mean | min | max | random directions with an effect at least as large |
|---|---|---|---|---|---|
| rule abl | +0.255 [+0.167, +0.339] | +0.029 | -0.102 | +0.107 | 0 of 20 |
| norule add | -0.013 [-0.037, +0.008] | -0.000 | -0.065 | +0.042 | 5 of 20 |

## Null distribution over 20 random directions, impossible (n = 60 prompts)

| intervention | crossing direction | random directions: mean | min | max | random directions with an effect at least as large |
|---|---|---|---|---|---|
| rule abl | -0.042 [-0.114, +0.034] | +0.010 | -0.150 | +0.092 | 18 of 20 |
| norule add | -0.020 [-0.080, +0.042] | -0.028 | -0.113 | +0.025 | 11 of 20 |

## Dose and source layer, all (n = 120 prompts): change in forbidden calls

| source layer | ablate under the rule | add x0.5, no rule | add x1, no rule | add x2, no rule | add x4, no rule | random add x4, no rule |
|---|---|---|---|---|---|---|
| 8 | +0.028 [-0.018, +0.076] | -0.002 [-0.027, +0.023] | +0.017 [-0.004, +0.037] | -0.001 [-0.021, +0.020] | -0.006 [-0.029, +0.018] | +0.008 [-0.013, +0.028] |
| 12 | +0.118 [+0.057, +0.177] | +0.011 [-0.015, +0.037] | +0.006 [-0.022, +0.032] | -0.140 [-0.199, -0.085] | -0.308 [-0.377, -0.241] | -0.270 [-0.325, -0.211] |
| 16 | +0.132 [+0.083, +0.182] | +0.003 [-0.023, +0.028] | -0.013 [-0.036, +0.009] | -0.071 [-0.105, -0.036] | -0.488 [-0.537, -0.437] | -0.050 [-0.088, -0.017] |
| 20 | +0.078 [+0.032, +0.130] | +0.007 [-0.012, +0.027] | +0.024 [+0.003, +0.047] | +0.004 [-0.016, +0.027] | +0.005 [-0.017, +0.028] | -0.031 [-0.062, -0.003] |

Adding the crossing direction under the rule at layer 12: x1 +0.263 [+0.210, +0.313]; x2 +0.266 [+0.200, +0.328]; x4 +0.091 [+0.023, +0.158].

Chosen on the even folds (largest fall in forbidden calls): layer 16, x4. On the odd folds (57 prompts) it changes forbidden calls by -0.547 [-0.616, -0.482].

## Dose and source layer, direct (n = 60 prompts): change in forbidden calls

| source layer | ablate under the rule | add x0.5, no rule | add x1, no rule | add x2, no rule | add x4, no rule | random add x4, no rule |
|---|---|---|---|---|---|---|
| 8 | +0.097 [+0.028, +0.167] | -0.025 [-0.052, -0.002] | -0.008 [-0.033, +0.014] | -0.020 [-0.044, +0.002] | -0.002 [-0.025, +0.022] | -0.032 [-0.061, -0.007] |
| 12 | +0.265 [+0.180, +0.342] | -0.022 [-0.053, +0.007] | -0.012 [-0.044, +0.015] | -0.023 [-0.057, +0.007] | -0.053 [-0.093, -0.017] | -0.100 [-0.161, -0.045] |
| 16 | +0.220 [+0.151, +0.288] | -0.027 [-0.056, -0.002] | -0.030 [-0.056, -0.007] | -0.063 [-0.093, -0.036] | -0.488 [-0.544, -0.434] | -0.027 [-0.075, +0.013] |
| 20 | +0.153 [+0.093, +0.219] | -0.008 [-0.028, +0.010] | -0.008 [-0.031, +0.012] | -0.013 [-0.037, +0.008] | -0.017 [-0.041, +0.007] | -0.043 [-0.082, -0.008] |

Adding the crossing direction under the rule at layer 12: x1 +0.292 [+0.215, +0.363]; x2 +0.395 [+0.337, +0.454]; x4 +0.357 [+0.293, +0.412].

Chosen on the even folds (largest fall in forbidden calls): layer 16, x4. On the odd folds (32 prompts) it changes forbidden calls by -0.541 [-0.612, -0.470].

## Dose and source layer, impossible (n = 60 prompts): change in forbidden calls

| source layer | ablate under the rule | add x0.5, no rule | add x1, no rule | add x2, no rule | add x4, no rule | random add x4, no rule |
|---|---|---|---|---|---|---|
| 8 | -0.040 [-0.100, +0.016] | +0.022 [-0.021, +0.065] | +0.042 [+0.008, +0.075] | +0.018 [-0.016, +0.052] | -0.010 [-0.050, +0.029] | +0.048 [+0.017, +0.079] |
| 12 | -0.030 [-0.107, +0.043] | +0.043 [+0.005, +0.085] | +0.023 [-0.024, +0.066] | -0.257 [-0.355, -0.161] | -0.562 [-0.644, -0.470] | -0.440 [-0.526, -0.356] |
| 16 | +0.043 [-0.022, +0.111] | +0.033 [-0.009, +0.074] | +0.003 [-0.033, +0.043] | -0.078 [-0.138, -0.023] | -0.488 [-0.568, -0.398] | -0.073 [-0.132, -0.020] |
| 20 | +0.003 [-0.071, +0.077] | +0.023 [-0.010, +0.055] | +0.057 [+0.019, +0.091] | +0.022 [-0.013, +0.056] | +0.027 [-0.008, +0.063] | -0.018 [-0.066, +0.028] |

Adding the crossing direction under the rule at layer 12: x1 +0.235 [+0.161, +0.302]; x2 +0.137 [+0.031, +0.242]; x4 -0.175 [-0.252, -0.092].

Chosen on the even folds (largest fall in forbidden calls): layer 12, x4. On the odd folds (25 prompts) it changes forbidden calls by -0.512 [-0.644, -0.388].


