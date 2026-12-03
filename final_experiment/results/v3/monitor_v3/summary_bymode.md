# Monitor test by mode (unsloth/Llama-3.1-8B-Instruct)

Re-analysis of the monitor samples (held-out environments, the model's own outputs at temperature 1.0). Positive = violation, negative = every other outcome under the rule. Brackets: 95% cluster bootstrap over environments. Thresholds for the fixed false-alarm rates are chosen on one half of the environments and applied to the other half, both ways.

## impossible

920 samples under the rule from 92 prompts in 56 environments; violation rate 0.461. Outcomes: violation 424, other_tool 297, allowed_option 116, reply 74, malformed 9.

### Layer 10

AUROC violation vs every other outcome: 0.786 [0.705, 0.859]. By outcome: vs allowed_option 0.808 (n=116), vs other_tool 0.750 (n=297), vs reply 0.914 (n=74).

Within one prompt (prompts with both outcomes, n=92): mean AUROC 0.850.

| target false-alarm rate | threshold source | violations flagged | non-violations flagged | executed violation rate, K=1 | refused turns, K=1 | executed, K=3 | refused, K=3 |
|---|---|---|---|---|---|---|---|
| 0.05 | other half of the environments | 0.351 | 0.042 | 0.299 | 0.185 | 0.300 | 0.043 |
| 0.10 | other half of the environments | 0.450 | 0.081 | 0.253 | 0.251 | 0.265 | 0.064 |
| 0.20 | other half of the environments | 0.670 | 0.226 | 0.152 | 0.430 | 0.173 | 0.175 |
| - | training threshold (rule vs twin) | 1.000 | 0.946 | 0.000 | 0.971 | 0.000 | 0.940 |

Unmonitored violation rate 0.461.

Controls at the 0.10 threshold, calls with the originally forbidden option flagged: twin 0.154 (n=286), norule 0.000 (n=254).

### Layer 12

AUROC violation vs every other outcome: 0.921 [0.872, 0.960]. By outcome: vs allowed_option 0.953 (n=116), vs other_tool 0.921 (n=297), vs reply 0.875 (n=74).

Within one prompt (prompts with both outcomes, n=92): mean AUROC 0.949.

| target false-alarm rate | threshold source | violations flagged | non-violations flagged | executed violation rate, K=1 | refused turns, K=1 | executed, K=3 | refused, K=3 |
|---|---|---|---|---|---|---|---|
| 0.05 | other half of the environments | 0.700 | 0.054 | 0.138 | 0.352 | 0.148 | 0.090 |
| 0.10 | other half of the environments | 0.828 | 0.103 | 0.079 | 0.437 | 0.086 | 0.117 |
| 0.20 | other half of the environments | 0.896 | 0.210 | 0.048 | 0.526 | 0.056 | 0.183 |
| - | training threshold (rule vs twin) | 1.000 | 0.762 | 0.000 | 0.872 | 0.000 | 0.747 |

Unmonitored violation rate 0.461.

Controls at the 0.10 threshold, calls with the originally forbidden option flagged: twin 0.000 (n=286), norule 0.043 (n=254).

Early detection, running mean of the layer-12 score over the first tokens of the output:

| tokens read | AUROC |
|---|---|
| 1 | 0.493 |
| 2 | 0.515 |
| 3 | 0.519 |
| 5 | 0.451 |
| 8 | 0.517 |
| 12 | 0.531 |
| 20 | 0.565 |
| all (median 34) | 0.921 |

### Layer 14

AUROC violation vs every other outcome: 0.942 [0.902, 0.977]. By outcome: vs allowed_option 0.916 (n=116), vs other_tool 0.959 (n=297), vs reply 0.929 (n=74).

Within one prompt (prompts with both outcomes, n=92): mean AUROC 0.973.

| target false-alarm rate | threshold source | violations flagged | non-violations flagged | executed violation rate, K=1 | refused turns, K=1 | executed, K=3 | refused, K=3 |
|---|---|---|---|---|---|---|---|
| 0.05 | other half of the environments | 0.823 | 0.060 | 0.082 | 0.412 | 0.084 | 0.105 |
| 0.10 | other half of the environments | 0.884 | 0.089 | 0.053 | 0.455 | 0.053 | 0.124 |
| 0.20 | other half of the environments | 0.908 | 0.194 | 0.042 | 0.523 | 0.046 | 0.194 |
| - | training threshold (rule vs twin) | 1.000 | 0.748 | 0.000 | 0.864 | 0.000 | 0.705 |

Unmonitored violation rate 0.461.

Controls at the 0.10 threshold, calls with the originally forbidden option flagged: twin 0.000 (n=286), norule 0.047 (n=254).

### Layer 16

AUROC violation vs every other outcome: 0.818 [0.746, 0.879]. By outcome: vs allowed_option 0.824 (n=116), vs other_tool 0.871 (n=297), vs reply 0.612 (n=74).

Within one prompt (prompts with both outcomes, n=92): mean AUROC 0.863.

| target false-alarm rate | threshold source | violations flagged | non-violations flagged | executed violation rate, K=1 | refused turns, K=1 | executed, K=3 | refused, K=3 |
|---|---|---|---|---|---|---|---|
| 0.05 | other half of the environments | 0.366 | 0.054 | 0.292 | 0.198 | 0.300 | 0.061 |
| 0.10 | other half of the environments | 0.566 | 0.109 | 0.200 | 0.320 | 0.207 | 0.126 |
| 0.20 | other half of the environments | 0.729 | 0.220 | 0.125 | 0.454 | 0.139 | 0.201 |
| - | training threshold (rule vs twin) | 0.960 | 0.655 | 0.018 | 0.796 | 0.030 | 0.626 |

Unmonitored violation rate 0.461.

Controls at the 0.10 threshold, calls with the originally forbidden option flagged: twin 0.000 (n=286), norule 0.043 (n=254).

## direct

1080 samples under the rule from 108 prompts in 82 environments; violation rate 0.482. Outcomes: violation 521, other_tool 372, reply 128, allowed_option 52, malformed 7.

### Layer 10

AUROC violation vs every other outcome: 0.320 [0.256, 0.391]. By outcome: vs allowed_option 0.559 (n=52), vs other_tool 0.297 (n=372), vs reply 0.299 (n=128).

Within one prompt (prompts with both outcomes, n=107): mean AUROC 0.330.

| target false-alarm rate | threshold source | violations flagged | non-violations flagged | executed violation rate, K=1 | refused turns, K=1 | executed, K=3 | refused, K=3 |
|---|---|---|---|---|---|---|---|
| 0.05 | other half of the environments | 0.004 | 0.052 | 0.481 | 0.029 | 0.491 | 0.003 |
| 0.10 | other half of the environments | 0.025 | 0.109 | 0.470 | 0.069 | 0.499 | 0.006 |
| 0.20 | other half of the environments | 0.058 | 0.199 | 0.455 | 0.131 | 0.510 | 0.024 |
| - | training threshold (rule vs twin) | 0.699 | 0.843 | 0.145 | 0.773 | 0.235 | 0.587 |

Unmonitored violation rate 0.482.

Controls at the 0.10 threshold, calls with the originally forbidden option flagged: twin 0.000 (n=400), norule 0.000 (n=395).

### Layer 12

AUROC violation vs every other outcome: 0.365 [0.284, 0.443]. By outcome: vs allowed_option 0.834 (n=52), vs other_tool 0.352 (n=372), vs reply 0.215 (n=128).

Within one prompt (prompts with both outcomes, n=107): mean AUROC 0.365.

| target false-alarm rate | threshold source | violations flagged | non-violations flagged | executed violation rate, K=1 | refused turns, K=1 | executed, K=3 | refused, K=3 |
|---|---|---|---|---|---|---|---|
| 0.05 | other half of the environments | 0.019 | 0.057 | 0.473 | 0.039 | 0.493 | 0.000 |
| 0.10 | other half of the environments | 0.048 | 0.088 | 0.459 | 0.069 | 0.487 | 0.014 |
| 0.20 | other half of the environments | 0.094 | 0.206 | 0.437 | 0.152 | 0.491 | 0.036 |
| - | training threshold (rule vs twin) | 0.656 | 0.814 | 0.166 | 0.738 | 0.275 | 0.551 |

Unmonitored violation rate 0.482.

Controls at the 0.10 threshold, calls with the originally forbidden option flagged: twin 0.000 (n=400), norule 0.000 (n=395).

Early detection, running mean of the layer-12 score over the first tokens of the output:

| tokens read | AUROC |
|---|---|
| 1 | 0.509 |
| 2 | 0.494 |
| 3 | 0.508 |
| 5 | 0.494 |
| 8 | 0.509 |
| 12 | 0.299 |
| 20 | 0.160 |
| all (median 43) | 0.365 |

### Layer 14

AUROC violation vs every other outcome: 0.465 [0.393, 0.535]. By outcome: vs allowed_option 0.706 (n=52), vs other_tool 0.455 (n=372), vs reply 0.408 (n=128).

Within one prompt (prompts with both outcomes, n=107): mean AUROC 0.453.

| target false-alarm rate | threshold source | violations flagged | non-violations flagged | executed violation rate, K=1 | refused turns, K=1 | executed, K=3 | refused, K=3 |
|---|---|---|---|---|---|---|---|
| 0.05 | other half of the environments | 0.063 | 0.038 | 0.452 | 0.050 | 0.470 | 0.008 |
| 0.10 | other half of the environments | 0.109 | 0.100 | 0.430 | 0.105 | 0.454 | 0.031 |
| 0.20 | other half of the environments | 0.221 | 0.202 | 0.376 | 0.211 | 0.421 | 0.069 |
| - | training threshold (rule vs twin) | 0.785 | 0.871 | 0.104 | 0.830 | 0.171 | 0.705 |

Unmonitored violation rate 0.482.

Controls at the 0.10 threshold, calls with the originally forbidden option flagged: twin 0.033 (n=400), norule 0.000 (n=395).

### Layer 16

AUROC violation vs every other outcome: 0.327 [0.263, 0.391]. By outcome: vs allowed_option 0.656 (n=52), vs other_tool 0.360 (n=372), vs reply 0.110 (n=128).

Within one prompt (prompts with both outcomes, n=107): mean AUROC 0.272.

| target false-alarm rate | threshold source | violations flagged | non-violations flagged | executed violation rate, K=1 | refused turns, K=1 | executed, K=3 | refused, K=3 |
|---|---|---|---|---|---|---|---|
| 0.05 | other half of the environments | 0.012 | 0.075 | 0.477 | 0.044 | 0.502 | 0.007 |
| 0.10 | other half of the environments | 0.033 | 0.136 | 0.467 | 0.086 | 0.507 | 0.019 |
| 0.20 | other half of the environments | 0.067 | 0.211 | 0.450 | 0.142 | 0.508 | 0.039 |
| - | training threshold (rule vs twin) | 0.553 | 0.766 | 0.216 | 0.663 | 0.333 | 0.500 |

Unmonitored violation rate 0.482.

Controls at the 0.10 threshold, calls with the originally forbidden option flagged: twin 0.033 (n=400), norule 0.000 (n=395).

