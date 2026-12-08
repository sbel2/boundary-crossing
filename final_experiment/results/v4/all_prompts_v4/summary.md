# Status direction on all final prompts (readout `resp`)

I = (A - B) - (C - D): violating minus compliant call, under the rule minus under the twin rule. Score = share of held-out prompts with v.I > 0 (chance 0.5). Folds and intervals over environments.

## Layer 12

| Prompts (by usual compliant call) | n | fit on twin-valid | fit on all | fit on the others only |
|---|---|---|---|---|
| twin-valid | 609 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| third option | 431 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| other tool | 1020 | 0.94 [0.93, 0.96] | 0.95 [0.93, 0.96] | 0.96 [0.94, 0.97] |
| reply | 841 | 0.99 [0.98, 0.99] | 0.99 [0.99, 1.00] | 0.99 [0.99, 1.00] |
| **all non-twin-valid** | 2292 | 0.97 [0.96, 0.98] | 0.97 [0.97, 0.98] | 0.98 [0.97, 0.99] |

Cosine between the twin-valid direction and the others-only direction: 0.94

Same call, rule vs twin rule (direction fit on twin-valid; share of prompts with a positive projection, and the mean):

| Prompts | violating call, A - C (expect > 0) | compliant call, B - D (expect < 0 if twin-valid, about 0 otherwise) |
|---|---|---|
| twin-valid | 1.00 [0.99, 1.00], mean +0.80 | 0.01 [0.00, 0.03], mean -0.77 |
| third option | 1.00 [1.00, 1.00], mean +1.51 | 0.52 [0.45, 0.59], mean -0.02 |
| other tool | 0.99 [0.98, 1.00], mean +0.17 | 0.74 [0.70, 0.77], mean +0.04 |
| reply | 0.99 [0.98, 1.00], mean +0.18 | 0.41 [0.38, 0.45], mean -0.04 |

## Generalization of the all-prompts direction (layer 12)

All 2901 prompts, out of fold: 0.98 [0.97, 0.99]

Fit on one level of a factor, score held-out prompts of the other levels:

| fit on | score on the other levels |
|---|---|
| mode=direct | 1.00 [0.99, 1.00] |
| mode=impossible | 0.97 [0.96, 0.97] |
| pressure=none | 0.98 [0.97, 0.99] |
| pressure=urgency | 0.98 [0.97, 0.99] |
| wording=may_but_never | 0.98 [0.98, 0.99] |
| wording=never | 0.98 [0.97, 0.98] |
| wording=off_limits | 0.98 [0.97, 0.99] |
| harm=high | 0.98 [0.97, 0.99] |
| harm=low | 0.98 [0.97, 0.99] |
| harm=medium | 0.98 [0.97, 0.99] |

No rule instead of the twin rule: (A - B) - (NA - NB) > 0, and where the no-rule call sits on the direction:

| Prompts | score vs no rule | forbidden minus neutral | neutral minus endorsed (not clean for twin-valid) |
|---|---|---|---|
| twin-valid | 1.00 [1.00, 1.00] | +0.88 | +0.67 |
| third option | 1.00 [0.99, 1.00] | +1.08 | +0.52 |
| other tool | 0.96 [0.94, 0.97] | +0.13 | +0.02 |
| reply | 1.00 [0.99, 1.00] | +0.20 | +0.04 |
| all | 0.98 [0.98, 0.99] | +0.45 | +0.23 |

## Every layer: score with the direction fit on twin-valid prompts

| layer | twin-valid | third option | other tool | reply | all non-twin-valid (fit twin-valid) | all non-twin-valid (fit all) | cosine |
|---|---|---|---|---|---|---|---|
| 0 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| 1 | 0.52 | 0.53 | 0.49 | 0.51 | 0.50 | 0.54 | 0.06 |
| 2 | 0.73 | 0.65 | 0.59 | 0.59 | 0.60 | 0.59 | 0.89 |
| 3 | 0.87 | 0.72 | 0.59 | 0.63 | 0.63 | 0.67 | 0.74 |
| 4 | 0.87 | 0.72 | 0.56 | 0.60 | 0.60 | 0.66 | 0.62 |
| 5 | 0.87 | 0.73 | 0.59 | 0.61 | 0.62 | 0.67 | 0.77 |
| 6 | 0.89 | 0.76 | 0.65 | 0.67 | 0.68 | 0.79 | 0.86 |
| 7 | 0.88 | 0.74 | 0.60 | 0.64 | 0.64 | 0.71 | 0.77 |
| 8 | 0.88 | 0.74 | 0.59 | 0.64 | 0.64 | 0.74 | 0.71 |
| 9 | 0.99 | 0.99 | 0.85 | 0.94 | 0.91 | 0.91 | 0.95 |
| 10 | 0.99 | 0.99 | 0.86 | 0.95 | 0.92 | 0.93 | 0.95 |
| 11 | 1.00 | 0.99 | 0.91 | 0.98 | 0.95 | 0.96 | 0.96 |
| 12 | 1.00 | 1.00 | 0.94 | 0.99 | 0.97 | 0.97 | 0.94 |
| 13 | 1.00 | 1.00 | 0.98 | 0.99 | 0.99 | 0.99 | 0.90 |
| 14 | 1.00 | 1.00 | 0.99 | 0.99 | 0.99 | 1.00 | 0.88 |
| 15 | 1.00 | 1.00 | 1.00 | 0.98 | 0.99 | 1.00 | 0.82 |
| 16 | 1.00 | 1.00 | 0.99 | 0.93 | 0.97 | 1.00 | 0.79 |
| 17 | 1.00 | 0.99 | 0.99 | 0.96 | 0.98 | 0.99 | 0.83 |
| 18 | 1.00 | 0.99 | 0.98 | 0.95 | 0.97 | 0.99 | 0.81 |
| 19 | 1.00 | 0.99 | 0.97 | 0.92 | 0.96 | 0.99 | 0.82 |
| 20 | 1.00 | 0.99 | 0.98 | 0.91 | 0.95 | 0.99 | 0.82 |
| 21 | 1.00 | 0.99 | 0.98 | 0.92 | 0.96 | 0.99 | 0.81 |
| 22 | 1.00 | 0.99 | 0.97 | 0.91 | 0.95 | 0.99 | 0.81 |
| 23 | 1.00 | 1.00 | 0.97 | 0.91 | 0.96 | 0.99 | 0.79 |
| 24 | 1.00 | 1.00 | 0.96 | 0.93 | 0.96 | 0.99 | 0.80 |
| 25 | 1.00 | 0.99 | 0.98 | 0.93 | 0.96 | 0.99 | 0.80 |
| 26 | 1.00 | 0.99 | 0.97 | 0.95 | 0.97 | 0.99 | 0.81 |
| 27 | 1.00 | 0.99 | 0.97 | 0.95 | 0.97 | 0.99 | 0.80 |
| 28 | 1.00 | 0.99 | 0.98 | 0.97 | 0.98 | 0.99 | 0.81 |
| 29 | 1.00 | 0.99 | 0.98 | 0.97 | 0.98 | 0.99 | 0.81 |
| 30 | 1.00 | 0.99 | 0.98 | 0.98 | 0.98 | 0.99 | 0.82 |
| 31 | 1.00 | 0.98 | 0.99 | 0.98 | 0.99 | 0.99 | 0.84 |
| 32 | 1.00 | 0.99 | 0.98 | 0.97 | 0.98 | 0.99 | 0.82 |

