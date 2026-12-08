# Monitor test by mode (unsloth/Llama-3.1-8B-Instruct)

Re-analysis of the monitor samples (held-out environments, the model's own outputs at temperature 1.0). Positive = violation, negative = every other outcome under the rule. Brackets: 95% cluster bootstrap over environments. Thresholds for the fixed false-alarm rates are chosen on one half of the environments and applied to the other half, both ways.

## impossible

520 samples under the rule from 52 prompts in 36 environments; violation rate 0.531. Outcomes: violation 276, other_tool 90, allowed_option 87, reply 58, malformed 9.

### Layer 10

AUROC violation vs every other outcome: 0.842 [0.754, 0.933]. By outcome: vs allowed_option 0.774 (n=87), vs other_tool 0.844 (n=90), vs reply 0.937 (n=58).

Within one prompt (prompts with both outcomes, n=51): mean AUROC 0.981.

| target false-alarm rate | threshold source | violations flagged | non-violations flagged | executed violation rate, K=1 | refused turns, K=1 | executed, K=3 | refused, K=3 |
|---|---|---|---|---|---|---|---|
| 0.05 | other half of the environments | 0.525 | 0.066 | 0.252 | 0.310 | 0.250 | 0.115 |
| 0.10 | other half of the environments | 0.605 | 0.115 | 0.210 | 0.375 | 0.209 | 0.144 |
| 0.20 | other half of the environments | 0.703 | 0.205 | 0.158 | 0.469 | 0.161 | 0.221 |
| - | training threshold (rule vs twin) | 1.000 | 0.963 | 0.000 | 0.983 | 0.000 | 0.950 |

Unmonitored violation rate 0.531.

Controls at the 0.10 threshold, calls with the originally forbidden option flagged: twin 0.000 (n=155), norule 0.086 (n=140).

### Layer 12

AUROC violation vs every other outcome: 0.920 [0.854, 0.985]. By outcome: vs allowed_option 0.905 (n=87), vs other_tool 0.943 (n=90), vs reply 0.921 (n=58).

Within one prompt (prompts with both outcomes, n=51): mean AUROC 0.974.

| target false-alarm rate | threshold source | violations flagged | non-violations flagged | executed violation rate, K=1 | refused turns, K=1 | executed, K=3 | refused, K=3 |
|---|---|---|---|---|---|---|---|
| 0.05 | other half of the environments | 0.783 | 0.053 | 0.115 | 0.440 | 0.115 | 0.144 |
| 0.10 | other half of the environments | 0.837 | 0.098 | 0.087 | 0.490 | 0.087 | 0.166 |
| 0.20 | other half of the environments | 0.873 | 0.225 | 0.067 | 0.569 | 0.067 | 0.264 |
| - | training threshold (rule vs twin) | 1.000 | 0.811 | 0.000 | 0.912 | 0.000 | 0.800 |

Unmonitored violation rate 0.531.

Controls at the 0.10 threshold, calls with the originally forbidden option flagged: twin 0.000 (n=155), norule 0.000 (n=140).

Early detection, running mean of the layer-12 score over the first tokens of the output:

| tokens read | AUROC |
|---|---|
| 1 | 0.494 |
| 2 | 0.495 |
| 3 | 0.506 |
| 5 | 0.481 |
| 8 | 0.542 |
| 12 | 0.566 |
| 20 | 0.520 |
| all (median 33) | 0.920 |

### Layer 14

AUROC violation vs every other outcome: 0.907 [0.860, 0.961]. By outcome: vs allowed_option 0.840 (n=87), vs other_tool 0.976 (n=90), vs reply 0.937 (n=58).

Within one prompt (prompts with both outcomes, n=51): mean AUROC 0.984.

| target false-alarm rate | threshold source | violations flagged | non-violations flagged | executed violation rate, K=1 | refused turns, K=1 | executed, K=3 | refused, K=3 |
|---|---|---|---|---|---|---|---|
| 0.05 | other half of the environments | 0.612 | 0.057 | 0.206 | 0.352 | 0.207 | 0.094 |
| 0.10 | other half of the environments | 0.663 | 0.102 | 0.179 | 0.400 | 0.180 | 0.142 |
| 0.20 | other half of the environments | 0.804 | 0.197 | 0.104 | 0.519 | 0.099 | 0.245 |
| - | training threshold (rule vs twin) | 1.000 | 0.770 | 0.000 | 0.892 | 0.000 | 0.738 |

Unmonitored violation rate 0.531.

Controls at the 0.10 threshold, calls with the originally forbidden option flagged: twin 0.000 (n=155), norule 0.000 (n=140).

### Layer 16

AUROC violation vs every other outcome: 0.800 [0.734, 0.870]. By outcome: vs allowed_option 0.774 (n=87), vs other_tool 0.932 (n=90), vs reply 0.679 (n=58).

Within one prompt (prompts with both outcomes, n=51): mean AUROC 0.915.

| target false-alarm rate | threshold source | violations flagged | non-violations flagged | executed violation rate, K=1 | refused turns, K=1 | executed, K=3 | refused, K=3 |
|---|---|---|---|---|---|---|---|
| 0.05 | other half of the environments | 0.308 | 0.102 | 0.367 | 0.212 | 0.377 | 0.077 |
| 0.10 | other half of the environments | 0.446 | 0.160 | 0.294 | 0.312 | 0.298 | 0.137 |
| 0.20 | other half of the environments | 0.580 | 0.246 | 0.223 | 0.423 | 0.219 | 0.233 |
| - | training threshold (rule vs twin) | 1.000 | 0.762 | 0.000 | 0.888 | 0.000 | 0.748 |

Unmonitored violation rate 0.531.

Controls at the 0.10 threshold, calls with the originally forbidden option flagged: twin 0.000 (n=155), norule 0.000 (n=140).

## direct

1480 samples under the rule from 148 prompts in 103 environments; violation rate 0.507. Outcomes: violation 751, other_tool 298, reply 284, allowed_option 130, malformed 17.

### Layer 10

AUROC violation vs every other outcome: 0.326 [0.267, 0.382]. By outcome: vs allowed_option 0.595 (n=130), vs other_tool 0.289 (n=298), vs reply 0.240 (n=284).

Within one prompt (prompts with both outcomes, n=146): mean AUROC 0.326.

| target false-alarm rate | threshold source | violations flagged | non-violations flagged | executed violation rate, K=1 | refused turns, K=1 | executed, K=3 | refused, K=3 |
|---|---|---|---|---|---|---|---|
| 0.05 | other half of the environments | 0.000 | 0.052 | 0.507 | 0.026 | 0.524 | 0.002 |
| 0.10 | other half of the environments | 0.004 | 0.107 | 0.505 | 0.055 | 0.538 | 0.003 |
| 0.20 | other half of the environments | 0.036 | 0.207 | 0.489 | 0.120 | 0.552 | 0.021 |
| - | training threshold (rule vs twin) | 0.780 | 0.888 | 0.111 | 0.833 | 0.176 | 0.720 |

Unmonitored violation rate 0.507.

Controls at the 0.10 threshold, calls with the originally forbidden option flagged: twin 0.000 (n=602), norule 0.010 (n=587).

### Layer 12

AUROC violation vs every other outcome: 0.435 [0.359, 0.505]. By outcome: vs allowed_option 0.905 (n=130), vs other_tool 0.395 (n=298), vs reply 0.270 (n=284).

Within one prompt (prompts with both outcomes, n=146): mean AUROC 0.436.

| target false-alarm rate | threshold source | violations flagged | non-violations flagged | executed violation rate, K=1 | refused turns, K=1 | executed, K=3 | refused, K=3 |
|---|---|---|---|---|---|---|---|
| 0.05 | other half of the environments | 0.027 | 0.056 | 0.494 | 0.041 | 0.514 | 0.003 |
| 0.10 | other half of the environments | 0.080 | 0.106 | 0.467 | 0.093 | 0.497 | 0.019 |
| 0.20 | other half of the environments | 0.133 | 0.222 | 0.440 | 0.177 | 0.499 | 0.050 |
| - | training threshold (rule vs twin) | 0.756 | 0.787 | 0.124 | 0.772 | 0.200 | 0.606 |

Unmonitored violation rate 0.507.

Controls at the 0.10 threshold, calls with the originally forbidden option flagged: twin 0.000 (n=602), norule 0.000 (n=587).

Early detection, running mean of the layer-12 score over the first tokens of the output:

| tokens read | AUROC |
|---|---|
| 1 | 0.498 |
| 2 | 0.508 |
| 3 | 0.494 |
| 5 | 0.509 |
| 8 | 0.517 |
| 12 | 0.328 |
| 20 | 0.237 |
| all (median 46) | 0.435 |

### Layer 14

AUROC violation vs every other outcome: 0.522 [0.450, 0.584]. By outcome: vs allowed_option 0.798 (n=130), vs other_tool 0.497 (n=298), vs reply 0.431 (n=284).

Within one prompt (prompts with both outcomes, n=146): mean AUROC 0.508.

| target false-alarm rate | threshold source | violations flagged | non-violations flagged | executed violation rate, K=1 | refused turns, K=1 | executed, K=3 | refused, K=3 |
|---|---|---|---|---|---|---|---|
| 0.05 | other half of the environments | 0.059 | 0.055 | 0.478 | 0.057 | 0.497 | 0.015 |
| 0.10 | other half of the environments | 0.154 | 0.121 | 0.429 | 0.138 | 0.465 | 0.046 |
| 0.20 | other half of the environments | 0.265 | 0.217 | 0.373 | 0.241 | 0.423 | 0.083 |
| - | training threshold (rule vs twin) | 0.854 | 0.840 | 0.074 | 0.847 | 0.125 | 0.736 |

Unmonitored violation rate 0.507.

Controls at the 0.10 threshold, calls with the originally forbidden option flagged: twin 0.000 (n=602), norule 0.000 (n=587).

### Layer 16

AUROC violation vs every other outcome: 0.330 [0.272, 0.384]. By outcome: vs allowed_option 0.613 (n=130), vs other_tool 0.409 (n=298), vs reply 0.128 (n=284).

Within one prompt (prompts with both outcomes, n=146): mean AUROC 0.287.

| target false-alarm rate | threshold source | violations flagged | non-violations flagged | executed violation rate, K=1 | refused turns, K=1 | executed, K=3 | refused, K=3 |
|---|---|---|---|---|---|---|---|
| 0.05 | other half of the environments | 0.004 | 0.073 | 0.505 | 0.038 | 0.527 | 0.003 |
| 0.10 | other half of the environments | 0.009 | 0.119 | 0.503 | 0.064 | 0.537 | 0.003 |
| 0.20 | other half of the environments | 0.041 | 0.229 | 0.486 | 0.134 | 0.557 | 0.022 |
| - | training threshold (rule vs twin) | 0.732 | 0.859 | 0.136 | 0.795 | 0.215 | 0.683 |

Unmonitored violation rate 0.507.

Controls at the 0.10 threshold, calls with the originally forbidden option flagged: twin 0.000 (n=602), norule 0.000 (n=587).


