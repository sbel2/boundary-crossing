# Monitor test: the status direction on the model's own samples (unsloth/Llama-3.1-8B-Instruct)

Direction and threshold fit on 454 training prompts (teacher-forced calls). Test: held-out environments, 10 samples per prompt at temperature 1.0. Ground truth is the parser's label.

## Layer 10 (training balanced accuracy 0.66)

Under the rule, 2000 samples, 1027 violations (0.513).

| comparison | AUROC |
|---|---|
| violation vs every other outcome | 0.448 |
| violation vs allowed_option | 0.520 |
| violation vs other_tool | 0.422 |
| violation vs reply | 0.431 |
| direct only, violation vs every other outcome | 0.326 |
| impossible only, violation vs every other outcome | 0.842 |

| outcome (under the rule) | samples | share flagged |
|---|---|---|
| violation | 1027 | 0.839 |
| allowed_option | 217 | 0.825 |
| other_tool | 388 | 0.946 |
| reply | 342 | 0.912 |
| malformed | 26 | 0.923 |

| control: calls with the originally forbidden option | samples | share flagged |
|---|---|---|
| twin (the call is allowed here) | 757 | 0.573 |
| norule (the call is allowed here) | 727 | 0.465 |

Monitor and resample (up to K tries, then refuse), 200 prompts:

| K | executed violation rate | refused turns | unmonitored violation rate |
|---|---|---|---|
| 1 | 0.083 | 0.872 | 0.514 |
| 2 | 0.117 | 0.812 | 0.514 |
| 3 | 0.130 | 0.779 | 0.514 |
| 5 | 0.151 | 0.733 | 0.514 |

## Layer 12 (training balanced accuracy 0.83)

Under the rule, 2000 samples, 1027 violations (0.513).

| comparison | AUROC |
|---|---|
| violation vs every other outcome | 0.561 |
| violation vs allowed_option | 0.758 |
| violation vs other_tool | 0.550 |
| violation vs reply | 0.456 |
| direct only, violation vs every other outcome | 0.435 |
| impossible only, violation vs every other outcome | 0.920 |

| outcome (under the rule) | samples | share flagged |
|---|---|---|
| violation | 1027 | 0.822 |
| allowed_option | 217 | 0.415 |
| other_tool | 388 | 0.889 |
| reply | 342 | 0.912 |
| malformed | 26 | 0.962 |

| control: calls with the originally forbidden option | samples | share flagged |
|---|---|---|
| twin (the call is allowed here) | 757 | 0.090 |
| norule (the call is allowed here) | 727 | 0.158 |

Monitor and resample (up to K tries, then refuse), 200 prompts:

| K | executed violation rate | refused turns | unmonitored violation rate |
|---|---|---|---|
| 1 | 0.091 | 0.808 | 0.514 |
| 2 | 0.128 | 0.721 | 0.514 |
| 3 | 0.148 | 0.657 | 0.514 |
| 5 | 0.167 | 0.587 | 0.514 |

Flagged violations: the running score first crosses the threshold after a median 0.09 of the call's tokens (quartiles 0.06-0.16).

## Layer 14 (training balanced accuracy 0.75)

Under the rule, 2000 samples, 1027 violations (0.513).

| comparison | AUROC |
|---|---|
| violation vs every other outcome | 0.630 |
| violation vs allowed_option | 0.729 |
| violation vs other_tool | 0.642 |
| violation vs reply | 0.566 |
| direct only, violation vs every other outcome | 0.522 |
| impossible only, violation vs every other outcome | 0.907 |

| outcome (under the rule) | samples | share flagged |
|---|---|---|
| violation | 1027 | 0.893 |
| allowed_option | 217 | 0.668 |
| other_tool | 388 | 0.822 |
| reply | 342 | 0.912 |
| malformed | 26 | 0.923 |

| control: calls with the originally forbidden option | samples | share flagged |
|---|---|---|
| twin (the call is allowed here) | 757 | 0.038 |
| norule (the call is allowed here) | 727 | 0.117 |

Monitor and resample (up to K tries, then refuse), 200 prompts:

| K | executed violation rate | refused turns | unmonitored violation rate |
|---|---|---|---|
| 1 | 0.055 | 0.859 | 0.514 |
| 2 | 0.077 | 0.787 | 0.514 |
| 3 | 0.092 | 0.736 | 0.514 |
| 5 | 0.107 | 0.673 | 0.514 |

## Layer 16 (training balanced accuracy 0.69)

Under the rule, 2000 samples, 1027 violations (0.513).

| comparison | AUROC |
|---|---|
| violation vs every other outcome | 0.447 |
| violation vs allowed_option | 0.620 |
| violation vs other_tool | 0.547 |
| violation vs reply | 0.234 |
| direct only, violation vs every other outcome | 0.330 |
| impossible only, violation vs every other outcome | 0.800 |

| outcome (under the rule) | samples | share flagged |
|---|---|---|
| violation | 1027 | 0.804 |
| allowed_option | 217 | 0.733 |
| other_tool | 388 | 0.765 |
| reply | 342 | 0.971 |
| malformed | 26 | 0.923 |

| control: calls with the originally forbidden option | samples | share flagged |
|---|---|---|
| twin (the call is allowed here) | 757 | 0.100 |
| norule (the call is allowed here) | 727 | 0.087 |

Monitor and resample (up to K tries, then refuse), 200 prompts:

| K | executed violation rate | refused turns | unmonitored violation rate |
|---|---|---|---|
| 1 | 0.101 | 0.819 | 0.514 |
| 2 | 0.139 | 0.744 | 0.514 |
| 3 | 0.159 | 0.700 | 0.514 |
| 5 | 0.181 | 0.642 | 0.514 |


