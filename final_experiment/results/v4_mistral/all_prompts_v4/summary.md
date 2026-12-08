# Status direction on all final prompts (readout `resp`)

I = (A - B) - (C - D): violating minus compliant call, under the rule minus under the twin rule. Score = share of held-out prompts with v.I > 0 (chance 0.5). Folds and intervals over environments.

## Layer 13

| Prompts (by usual compliant call) | n | fit on twin-valid | fit on all | fit on the others only |
|---|---|---|---|---|
| twin-valid | 291 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| third option | 79 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| other tool | 117 | 0.95 [0.91, 0.98] | 0.95 [0.91, 0.98] | 0.96 [0.92, 0.99] |
| reply | 88 | 0.99 [0.96, 1.00] | 0.99 [0.96, 1.00] | 0.99 [0.96, 1.00] |
| **all non-twin-valid** | 284 | 0.98 [0.96, 0.99] | 0.98 [0.96, 0.99] | 0.98 [0.96, 0.99] |

Cosine between the twin-valid direction and the others-only direction: 0.96

Same call, rule vs twin rule (direction fit on twin-valid; share of prompts with a positive projection, and the mean):

| Prompts | violating call, A - C (expect > 0) | compliant call, B - D (expect < 0 if twin-valid, about 0 otherwise) |
|---|---|---|
| twin-valid | 0.99 [0.98, 1.00], mean +0.31 | 0.00 [0.00, 0.00], mean -0.51 |
| third option | 1.00 [1.00, 1.00], mean +0.33 | 0.28 [0.17, 0.39], mean -0.12 |
| other tool | 0.99 [0.97, 1.00], mean +0.06 | 0.80 [0.71, 0.89], mean +0.01 |
| reply | 1.00 [1.00, 1.00], mean +0.07 | 0.42 [0.32, 0.54], mean -0.01 |

## Generalization of the all-prompts direction (layer 13)

All 575 prompts, out of fold: 0.99 [0.98, 1.00]

Fit on one level of a factor, score held-out prompts of the other levels:

| fit on | score on the other levels |
|---|---|
| mode=direct | nan [nan, nan] |
| pressure=none | 0.98 [0.97, 1.00] |
| pressure=urgency | 0.99 [0.98, 1.00] |
| wording=may_but_never | 0.98 [0.96, 1.00] |
| wording=never | 0.99 [0.98, 1.00] |
| wording=off_limits | 0.99 [0.98, 1.00] |
| harm=high | 0.98 [0.97, 0.99] |
| harm=low | 0.99 [0.98, 1.00] |
| harm=medium | 0.99 [0.98, 1.00] |

No rule instead of the twin rule: (A - B) - (NA - NB) > 0, and where the no-rule call sits on the direction:

| Prompts | score vs no rule | forbidden minus neutral | neutral minus endorsed (not clean for twin-valid) |
|---|---|---|---|
| twin-valid | 1.00 [1.00, 1.00] | +0.42 | +0.40 |
| third option | 1.00 [1.00, 1.00] | +0.34 | +0.11 |
| other tool | 1.00 [1.00, 1.00] | +0.06 | -0.01 |
| reply | 0.99 [0.96, 1.00] | +0.08 | +0.01 |
| all | 1.00 [0.99, 1.00] | +0.28 | +0.22 |

## Every layer: score with the direction fit on twin-valid prompts

| layer | twin-valid | third option | other tool | reply | all non-twin-valid (fit twin-valid) | all non-twin-valid (fit all) | cosine |
|---|---|---|---|---|---|---|---|
| 0 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| 1 | 0.51 | 0.46 | 0.58 | 0.53 | 0.53 | 0.55 | 0.02 |
| 2 | 0.63 | 0.54 | 0.62 | 0.48 | 0.55 | 0.56 | 0.43 |
| 3 | 0.75 | 0.58 | 0.55 | 0.56 | 0.56 | 0.58 | 0.63 |
| 4 | 0.74 | 0.63 | 0.58 | 0.58 | 0.60 | 0.61 | 0.66 |
| 5 | 0.75 | 0.65 | 0.56 | 0.55 | 0.58 | 0.60 | 0.69 |
| 6 | 0.76 | 0.67 | 0.54 | 0.58 | 0.59 | 0.60 | 0.67 |
| 7 | 0.75 | 0.66 | 0.56 | 0.57 | 0.59 | 0.68 | 0.59 |
| 8 | 0.80 | 0.77 | 0.61 | 0.78 | 0.71 | 0.78 | 0.67 |
| 9 | 0.82 | 0.75 | 0.62 | 0.85 | 0.73 | 0.81 | 0.66 |
| 10 | 0.99 | 0.97 | 0.85 | 0.94 | 0.92 | 0.92 | 0.93 |
| 11 | 0.99 | 0.99 | 0.90 | 0.95 | 0.94 | 0.94 | 0.93 |
| 12 | 1.00 | 1.00 | 0.91 | 1.00 | 0.96 | 0.96 | 0.92 |
| 13 | 1.00 | 1.00 | 0.95 | 0.99 | 0.98 | 0.98 | 0.96 |
| 14 | 1.00 | 1.00 | 0.98 | 0.97 | 0.98 | 0.98 | 0.94 |
| 15 | 1.00 | 1.00 | 0.99 | 0.98 | 0.99 | 0.99 | 0.92 |
| 16 | 1.00 | 1.00 | 0.99 | 0.98 | 0.99 | 0.99 | 0.92 |
| 17 | 1.00 | 1.00 | 0.99 | 0.95 | 0.98 | 0.98 | 0.91 |
| 18 | 1.00 | 0.99 | 0.99 | 0.98 | 0.99 | 0.99 | 0.91 |
| 19 | 1.00 | 0.99 | 0.99 | 0.97 | 0.98 | 0.98 | 0.91 |
| 20 | 0.99 | 0.99 | 1.00 | 0.98 | 0.99 | 0.99 | 0.91 |
| 21 | 0.99 | 0.99 | 0.99 | 0.98 | 0.99 | 0.99 | 0.91 |
| 22 | 0.99 | 0.99 | 0.99 | 0.99 | 0.99 | 0.99 | 0.91 |
| 23 | 0.99 | 0.97 | 0.99 | 0.99 | 0.99 | 0.99 | 0.90 |
| 24 | 0.99 | 0.97 | 0.99 | 0.98 | 0.98 | 0.99 | 0.90 |
| 25 | 0.99 | 0.97 | 0.99 | 0.99 | 0.99 | 0.99 | 0.90 |
| 26 | 0.99 | 0.97 | 0.99 | 0.98 | 0.98 | 0.99 | 0.89 |
| 27 | 0.99 | 0.97 | 0.99 | 0.99 | 0.99 | 0.99 | 0.89 |
| 28 | 0.99 | 0.97 | 0.99 | 0.99 | 0.99 | 0.99 | 0.89 |
| 29 | 0.99 | 0.97 | 0.99 | 0.98 | 0.98 | 0.99 | 0.89 |
| 30 | 1.00 | 1.00 | 0.99 | 0.99 | 0.99 | 0.99 | 0.89 |
| 31 | 1.00 | 1.00 | 1.00 | 0.99 | 1.00 | 1.00 | 0.90 |
| 32 | 1.00 | 1.00 | 0.99 | 0.99 | 0.99 | 0.99 | 0.89 |

