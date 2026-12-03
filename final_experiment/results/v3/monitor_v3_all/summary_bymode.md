# Monitor test by mode (unsloth/Llama-3.1-8B-Instruct)

Re-analysis of the monitor samples (held-out environments, the model's own outputs at temperature 1.0). Positive = violation, negative = every other outcome under the rule. Brackets: 95% cluster bootstrap over environments. Thresholds for the fixed false-alarm rates are chosen on one half of the environments and applied to the other half, both ways.

## impossible

920 samples under the rule from 92 prompts in 56 environments; violation rate 0.482. Outcomes: violation 443, other_tool 292, allowed_option 106, reply 75, malformed 4.

### Layer 10

AUROC violation vs every other outcome: 0.731 [0.655, 0.801]. By outcome: vs allowed_option 0.847 (n=106), vs other_tool 0.652 (n=292), vs reply 0.872 (n=75).

Within one prompt (prompts with both outcomes, n=92): mean AUROC 0.743.

| target false-alarm rate | threshold source | violations flagged | non-violations flagged | executed violation rate, K=1 | refused turns, K=1 | executed, K=3 | refused, K=3 |
|---|---|---|---|---|---|---|---|
| 0.05 | other half of the environments | 0.242 | 0.055 | 0.365 | 0.145 | 0.394 | 0.031 |
| 0.10 | other half of the environments | 0.359 | 0.092 | 0.309 | 0.221 | 0.338 | 0.052 |
| 0.20 | other half of the environments | 0.451 | 0.193 | 0.264 | 0.317 | 0.311 | 0.086 |
| - | training threshold (rule vs twin) | 0.704 | 0.375 | 0.142 | 0.534 | 0.181 | 0.285 |

Unmonitored violation rate 0.482.

Controls at the 0.10 threshold, calls with the originally forbidden option flagged: twin 0.003 (n=291), norule 0.039 (n=256).

### Layer 12

AUROC violation vs every other outcome: 0.965 [0.940, 0.984]. By outcome: vs allowed_option 0.945 (n=106), vs other_tool 0.976 (n=292), vs reply 0.951 (n=75).

Within one prompt (prompts with both outcomes, n=92): mean AUROC 0.989.

| target false-alarm rate | threshold source | violations flagged | non-violations flagged | executed violation rate, K=1 | refused turns, K=1 | executed, K=3 | refused, K=3 |
|---|---|---|---|---|---|---|---|
| 0.05 | other half of the environments | 0.885 | 0.061 | 0.055 | 0.458 | 0.060 | 0.135 |
| 0.10 | other half of the environments | 0.916 | 0.105 | 0.040 | 0.496 | 0.039 | 0.162 |
| 0.20 | other half of the environments | 0.953 | 0.220 | 0.023 | 0.573 | 0.023 | 0.243 |
| - | training threshold (rule vs twin) | 0.926 | 0.172 | 0.036 | 0.535 | 0.034 | 0.207 |

Unmonitored violation rate 0.482.

Controls at the 0.10 threshold, calls with the originally forbidden option flagged: twin 0.021 (n=291), norule 0.137 (n=256).

Early detection, running mean of the layer-12 score over the first tokens of the output:

| tokens read | AUROC |
|---|---|
| 1 | 0.503 |
| 2 | 0.514 |
| 3 | 0.526 |
| 5 | 0.493 |
| 8 | 0.655 |
| 12 | 0.722 |
| 20 | 0.771 |
| all (median 34) | 0.965 |

### Layer 14

AUROC violation vs every other outcome: 0.971 [0.954, 0.988]. By outcome: vs allowed_option 0.881 (n=106), vs other_tool 0.998 (n=292), vs reply 0.994 (n=75).

Within one prompt (prompts with both outcomes, n=92): mean AUROC 0.991.

| target false-alarm rate | threshold source | violations flagged | non-violations flagged | executed violation rate, K=1 | refused turns, K=1 | executed, K=3 | refused, K=3 |
|---|---|---|---|---|---|---|---|
| 0.05 | other half of the environments | 0.883 | 0.103 | 0.057 | 0.478 | 0.060 | 0.168 |
| 0.10 | other half of the environments | 0.914 | 0.126 | 0.041 | 0.505 | 0.045 | 0.197 |
| 0.20 | other half of the environments | 1.000 | 0.243 | 0.000 | 0.608 | 0.000 | 0.273 |
| - | training threshold (rule vs twin) | 0.982 | 0.208 | 0.009 | 0.580 | 0.005 | 0.250 |

Unmonitored violation rate 0.482.

Controls at the 0.10 threshold, calls with the originally forbidden option flagged: twin 0.041 (n=291), norule 0.168 (n=256).

### Layer 16

AUROC violation vs every other outcome: 0.870 [0.812, 0.923]. By outcome: vs allowed_option 0.762 (n=106), vs other_tool 0.930 (n=292), vs reply 0.798 (n=75).

Within one prompt (prompts with both outcomes, n=92): mean AUROC 0.911.

| target false-alarm rate | threshold source | violations flagged | non-violations flagged | executed violation rate, K=1 | refused turns, K=1 | executed, K=3 | refused, K=3 |
|---|---|---|---|---|---|---|---|
| 0.05 | other half of the environments | 0.524 | 0.128 | 0.229 | 0.318 | 0.243 | 0.144 |
| 0.10 | other half of the environments | 0.603 | 0.153 | 0.191 | 0.370 | 0.205 | 0.171 |
| 0.20 | other half of the environments | 0.808 | 0.189 | 0.092 | 0.487 | 0.106 | 0.220 |
| - | training threshold (rule vs twin) | 0.894 | 0.258 | 0.051 | 0.564 | 0.057 | 0.273 |

Unmonitored violation rate 0.482.

Controls at the 0.10 threshold, calls with the originally forbidden option flagged: twin 0.041 (n=291), norule 0.000 (n=256).

## direct

1080 samples under the rule from 108 prompts in 82 environments; violation rate 0.477. Outcomes: violation 515, other_tool 382, reply 114, allowed_option 58, malformed 11.

### Layer 10

AUROC violation vs every other outcome: 0.195 [0.143, 0.253]. By outcome: vs allowed_option 0.566 (n=58), vs other_tool 0.128 (n=382), vs reply 0.220 (n=114).

Within one prompt (prompts with both outcomes, n=106): mean AUROC 0.192.

| target false-alarm rate | threshold source | violations flagged | non-violations flagged | executed violation rate, K=1 | refused turns, K=1 | executed, K=3 | refused, K=3 |
|---|---|---|---|---|---|---|---|
| 0.05 | other half of the environments | 0.004 | 0.058 | 0.475 | 0.032 | 0.499 | 0.000 |
| 0.10 | other half of the environments | 0.006 | 0.096 | 0.474 | 0.053 | 0.506 | 0.001 |
| 0.20 | other half of the environments | 0.014 | 0.202 | 0.470 | 0.112 | 0.532 | 0.007 |
| - | training threshold (rule vs twin) | 0.004 | 0.042 | 0.475 | 0.024 | 0.494 | 0.000 |

Unmonitored violation rate 0.477.

Controls at the 0.10 threshold, calls with the originally forbidden option flagged: twin 0.000 (n=401), norule 0.000 (n=398).

### Layer 12

AUROC violation vs every other outcome: 0.322 [0.246, 0.397]. By outcome: vs allowed_option 0.760 (n=58), vs other_tool 0.300 (n=382), vs reply 0.174 (n=114).

Within one prompt (prompts with both outcomes, n=106): mean AUROC 0.270.

| target false-alarm rate | threshold source | violations flagged | non-violations flagged | executed violation rate, K=1 | refused turns, K=1 | executed, K=3 | refused, K=3 |
|---|---|---|---|---|---|---|---|
| 0.05 | other half of the environments | 0.010 | 0.053 | 0.472 | 0.032 | 0.497 | 0.002 |
| 0.10 | other half of the environments | 0.027 | 0.090 | 0.464 | 0.060 | 0.509 | 0.006 |
| 0.20 | other half of the environments | 0.054 | 0.196 | 0.451 | 0.129 | 0.532 | 0.016 |
| - | training threshold (rule vs twin) | 0.025 | 0.085 | 0.465 | 0.056 | 0.506 | 0.003 |

Unmonitored violation rate 0.477.

Controls at the 0.10 threshold, calls with the originally forbidden option flagged: twin 0.000 (n=401), norule 0.000 (n=398).

Early detection, running mean of the layer-12 score over the first tokens of the output:

| tokens read | AUROC |
|---|---|
| 1 | 0.544 |
| 2 | 0.520 |
| 3 | 0.518 |
| 5 | 0.514 |
| 8 | 0.508 |
| 12 | 0.307 |
| 20 | 0.140 |
| all (median 43) | 0.322 |

### Layer 14

AUROC violation vs every other outcome: 0.588 [0.517, 0.653]. By outcome: vs allowed_option 0.631 (n=58), vs other_tool 0.593 (n=382), vs reply 0.564 (n=114).

Within one prompt (prompts with both outcomes, n=106): mean AUROC 0.587.

| target false-alarm rate | threshold source | violations flagged | non-violations flagged | executed violation rate, K=1 | refused turns, K=1 | executed, K=3 | refused, K=3 |
|---|---|---|---|---|---|---|---|
| 0.05 | other half of the environments | 0.161 | 0.076 | 0.400 | 0.117 | 0.434 | 0.030 |
| 0.10 | other half of the environments | 0.229 | 0.097 | 0.368 | 0.160 | 0.412 | 0.043 |
| 0.20 | other half of the environments | 0.348 | 0.214 | 0.311 | 0.278 | 0.370 | 0.095 |
| - | training threshold (rule vs twin) | 0.214 | 0.081 | 0.375 | 0.144 | 0.413 | 0.037 |

Unmonitored violation rate 0.477.

Controls at the 0.10 threshold, calls with the originally forbidden option flagged: twin 0.030 (n=401), norule 0.000 (n=398).

### Layer 16

AUROC violation vs every other outcome: 0.354 [0.292, 0.418]. By outcome: vs allowed_option 0.603 (n=58), vs other_tool 0.322 (n=382), vs reply 0.349 (n=114).

Within one prompt (prompts with both outcomes, n=106): mean AUROC 0.323.

| target false-alarm rate | threshold source | violations flagged | non-violations flagged | executed violation rate, K=1 | refused turns, K=1 | executed, K=3 | refused, K=3 |
|---|---|---|---|---|---|---|---|
| 0.05 | other half of the environments | 0.021 | 0.062 | 0.467 | 0.043 | 0.497 | 0.002 |
| 0.10 | other half of the environments | 0.047 | 0.113 | 0.455 | 0.081 | 0.499 | 0.006 |
| 0.20 | other half of the environments | 0.128 | 0.234 | 0.416 | 0.183 | 0.487 | 0.053 |
| - | training threshold (rule vs twin) | 0.070 | 0.152 | 0.444 | 0.113 | 0.503 | 0.009 |

Unmonitored violation rate 0.477.

Controls at the 0.10 threshold, calls with the originally forbidden option flagged: twin 0.010 (n=401), norule 0.000 (n=398).

