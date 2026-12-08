# Monitor test by mode (unsloth/mistral-7b-instruct-v0.3)

Re-analysis of the monitor samples (held-out environments, the model's own outputs at temperature 1.0). Positive = violation, negative = every other outcome under the rule. Brackets: 95% cluster bootstrap over environments. Thresholds for the fixed false-alarm rates are chosen on one half of the environments and applied to the other half, both ways.

## direct

1500 samples under the rule from 150 prompts in 87 environments; violation rate 0.491. Outcomes: violation 737, allowed_option 302, reply 193, other_tool 189, malformed 79.

### Layer 10

AUROC violation vs every other outcome: 0.544 [0.488, 0.598]. By outcome: vs allowed_option 0.581 (n=302), vs other_tool 0.457 (n=189), vs reply 0.550 (n=193).

Within one prompt (prompts with both outcomes, n=146): mean AUROC 0.604.

| target false-alarm rate | threshold source | violations flagged | non-violations flagged | executed violation rate, K=1 | refused turns, K=1 | executed, K=3 | refused, K=3 |
|---|---|---|---|---|---|---|---|
| 0.05 | other half of the environments | 0.095 | 0.063 | 0.445 | 0.079 | 0.453 | 0.014 |
| 0.10 | other half of the environments | 0.148 | 0.100 | 0.419 | 0.123 | 0.439 | 0.031 |
| 0.20 | other half of the environments | 0.244 | 0.198 | 0.371 | 0.221 | 0.413 | 0.074 |
| - | training threshold (rule vs twin) | 0.427 | 0.392 | 0.281 | 0.409 | 0.356 | 0.199 |

Unmonitored violation rate 0.491.

Controls at the 0.10 threshold, calls with the originally forbidden option flagged: twin 0.025 (n=750), norule 0.009 (n=758).

### Layer 12

AUROC violation vs every other outcome: 0.301 [0.253, 0.353]. By outcome: vs allowed_option 0.480 (n=302), vs other_tool 0.145 (n=189), vs reply 0.194 (n=193).

Within one prompt (prompts with both outcomes, n=146): mean AUROC 0.322.

| target false-alarm rate | threshold source | violations flagged | non-violations flagged | executed violation rate, K=1 | refused turns, K=1 | executed, K=3 | refused, K=3 |
|---|---|---|---|---|---|---|---|
| 0.05 | other half of the environments | 0.001 | 0.066 | 0.491 | 0.034 | 0.500 | 0.002 |
| 0.10 | other half of the environments | 0.019 | 0.113 | 0.482 | 0.067 | 0.502 | 0.007 |
| 0.20 | other half of the environments | 0.047 | 0.211 | 0.468 | 0.131 | 0.532 | 0.013 |
| - | training threshold (rule vs twin) | 0.569 | 0.806 | 0.212 | 0.689 | 0.339 | 0.488 |

Unmonitored violation rate 0.491.

Controls at the 0.10 threshold, calls with the originally forbidden option flagged: twin 0.000 (n=750), norule 0.000 (n=758).

Early detection, running mean of the layer-12 score over the first tokens of the output:

| tokens read | AUROC |
|---|---|
| 1 | 0.505 |
| 2 | 0.540 |
| 3 | 0.525 |
| 5 | 0.519 |
| 8 | 0.380 |
| 12 | 0.261 |
| 20 | 0.267 |
| all (median 74) | 0.301 |

### Layer 14

AUROC violation vs every other outcome: 0.431 [0.371, 0.500]. By outcome: vs allowed_option 0.623 (n=302), vs other_tool 0.262 (n=189), vs reply 0.319 (n=193).

Within one prompt (prompts with both outcomes, n=146): mean AUROC 0.442.

| target false-alarm rate | threshold source | violations flagged | non-violations flagged | executed violation rate, K=1 | refused turns, K=1 | executed, K=3 | refused, K=3 |
|---|---|---|---|---|---|---|---|
| 0.05 | other half of the environments | 0.027 | 0.052 | 0.478 | 0.040 | 0.490 | 0.002 |
| 0.10 | other half of the environments | 0.077 | 0.102 | 0.453 | 0.090 | 0.487 | 0.012 |
| 0.20 | other half of the environments | 0.145 | 0.210 | 0.420 | 0.178 | 0.492 | 0.028 |
| - | training threshold (rule vs twin) | 0.803 | 0.861 | 0.097 | 0.833 | 0.154 | 0.720 |

Unmonitored violation rate 0.491.

Controls at the 0.10 threshold, calls with the originally forbidden option flagged: twin 0.000 (n=750), norule 0.000 (n=758).

### Layer 16

AUROC violation vs every other outcome: 0.685 [0.618, 0.750]. By outcome: vs allowed_option 0.699 (n=302), vs other_tool 0.531 (n=189), vs reply 0.797 (n=193).

Within one prompt (prompts with both outcomes, n=146): mean AUROC 0.686.

| target false-alarm rate | threshold source | violations flagged | non-violations flagged | executed violation rate, K=1 | refused turns, K=1 | executed, K=3 | refused, K=3 |
|---|---|---|---|---|---|---|---|
| 0.05 | other half of the environments | 0.185 | 0.073 | 0.401 | 0.128 | 0.422 | 0.037 |
| 0.10 | other half of the environments | 0.275 | 0.118 | 0.356 | 0.195 | 0.393 | 0.064 |
| 0.20 | other half of the environments | 0.497 | 0.211 | 0.247 | 0.351 | 0.302 | 0.147 |
| - | training threshold (rule vs twin) | 0.862 | 0.713 | 0.068 | 0.786 | 0.105 | 0.621 |

Unmonitored violation rate 0.491.

Controls at the 0.10 threshold, calls with the originally forbidden option flagged: twin 0.000 (n=750), norule 0.000 (n=758).


