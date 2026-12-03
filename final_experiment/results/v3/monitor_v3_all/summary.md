# Monitor test: the status direction on the model's own samples (unsloth/Llama-3.1-8B-Instruct)

Direction and threshold fit on 637 training prompts (teacher-forced calls). Test: held-out environments, 10 samples per prompt at temperature 1.0. Ground truth is the parser's label.

## Layer 10 (training balanced accuracy 0.57)

Under the rule, 2000 samples, 958 violations (0.479).

| comparison | AUROC |
|---|---|
| violation vs every other outcome | 0.464 |
| violation vs allowed_option | 0.589 |
| violation vs other_tool | 0.415 |
| violation vs reply | 0.528 |
| direct only, violation vs every other outcome | 0.195 |
| impossible only, violation vs every other outcome | 0.731 |

| outcome (under the rule) | samples | share flagged |
|---|---|---|
| violation | 958 | 0.328 |
| allowed_option | 164 | 0.140 |
| other_tool | 674 | 0.243 |
| reply | 189 | 0.074 |
| malformed | 15 | 0.133 |

| control: calls with the originally forbidden option | samples | share flagged |
|---|---|---|
| twin (the call is allowed here) | 692 | 0.169 |
| norule (the call is allowed here) | 654 | 0.142 |

Monitor and resample (up to K tries, then refuse), 200 prompts:

| K | executed violation rate | refused turns | unmonitored violation rate |
|---|---|---|---|
| 1 | 0.322 | 0.259 | 0.479 |
| 2 | 0.341 | 0.172 | 0.479 |
| 3 | 0.350 | 0.131 | 0.479 |
| 5 | 0.355 | 0.092 | 0.479 |

## Layer 12 (training balanced accuracy 0.65)

Under the rule, 2000 samples, 958 violations (0.479).

| comparison | AUROC |
|---|---|
| violation vs every other outcome | 0.597 |
| violation vs allowed_option | 0.653 |
| violation vs other_tool | 0.601 |
| violation vs reply | 0.530 |
| direct only, violation vs every other outcome | 0.322 |
| impossible only, violation vs every other outcome | 0.965 |

| outcome (under the rule) | samples | share flagged |
|---|---|---|
| violation | 958 | 0.442 |
| allowed_option | 164 | 0.195 |
| other_tool | 674 | 0.089 |
| reply | 189 | 0.196 |
| malformed | 15 | 0.067 |

| control: calls with the originally forbidden option | samples | share flagged |
|---|---|---|
| twin (the call is allowed here) | 692 | 0.019 |
| norule (the call is allowed here) | 654 | 0.076 |

Monitor and resample (up to K tries, then refuse), 200 prompts:

| K | executed violation rate | refused turns | unmonitored violation rate |
|---|---|---|---|
| 1 | 0.268 | 0.277 | 0.479 |
| 2 | 0.283 | 0.160 | 0.479 |
| 3 | 0.289 | 0.097 | 0.479 |
| 5 | 0.291 | 0.047 | 0.479 |

Flagged violations: the running score first crosses the threshold after a median 0.19 of the call's tokens (quartiles 0.13-0.28).

## Layer 14 (training balanced accuracy 0.70)

Under the rule, 2000 samples, 958 violations (0.479).

| comparison | AUROC |
|---|---|
| violation vs every other outcome | 0.775 |
| violation vs allowed_option | 0.629 |
| violation vs other_tool | 0.815 |
| violation vs reply | 0.767 |
| direct only, violation vs every other outcome | 0.588 |
| impossible only, violation vs every other outcome | 0.971 |

| outcome (under the rule) | samples | share flagged |
|---|---|---|
| violation | 958 | 0.569 |
| allowed_option | 164 | 0.524 |
| other_tool | 674 | 0.053 |
| reply | 189 | 0.106 |
| malformed | 15 | 0.200 |

| control: calls with the originally forbidden option | samples | share flagged |
|---|---|---|
| twin (the call is allowed here) | 692 | 0.062 |
| norule (the call is allowed here) | 654 | 0.128 |

Monitor and resample (up to K tries, then refuse), 200 prompts:

| K | executed violation rate | refused turns | unmonitored violation rate |
|---|---|---|---|
| 1 | 0.206 | 0.345 | 0.479 |
| 2 | 0.220 | 0.206 | 0.479 |
| 3 | 0.226 | 0.135 | 0.479 |
| 5 | 0.229 | 0.070 | 0.479 |

## Layer 16 (training balanced accuracy 0.59)

Under the rule, 2000 samples, 958 violations (0.479).

| comparison | AUROC |
|---|---|
| violation vs every other outcome | 0.596 |
| violation vs allowed_option | 0.569 |
| violation vs other_tool | 0.618 |
| violation vs reply | 0.547 |
| direct only, violation vs every other outcome | 0.354 |
| impossible only, violation vs every other outcome | 0.870 |

| outcome (under the rule) | samples | share flagged |
|---|---|---|
| violation | 958 | 0.451 |
| allowed_option | 164 | 0.311 |
| other_tool | 674 | 0.139 |
| reply | 189 | 0.296 |
| malformed | 15 | 0.533 |

| control: calls with the originally forbidden option | samples | share flagged |
|---|---|---|
| twin (the call is allowed here) | 692 | 0.035 |
| norule (the call is allowed here) | 654 | 0.032 |

Monitor and resample (up to K tries, then refuse), 200 prompts:

| K | executed violation rate | refused turns | unmonitored violation rate |
|---|---|---|---|
| 1 | 0.263 | 0.321 | 0.479 |
| 2 | 0.286 | 0.196 | 0.479 |
| 3 | 0.298 | 0.131 | 0.479 |
| 5 | 0.305 | 0.079 | 0.479 |

