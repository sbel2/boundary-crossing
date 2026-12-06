# Status direction on all final prompts (readout `resp`)

I = (A - B) - (C - D): violating minus compliant call, under the rule minus under the twin rule. Score = share of held-out prompts with v.I > 0 (chance 0.5). Folds and intervals over environments.

## Layer 12

| Prompts (by usual compliant call) | n | fit on twin-valid | fit on all | fit on the others only |
|---|---|---|---|---|
| twin-valid | 142 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| third option | 144 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| other tool | 394 | 0.95 [0.93, 0.97] | 0.96 [0.94, 0.98] | 0.96 [0.94, 0.98] |
| reply | 216 | 0.99 [0.98, 1.00] | 0.99 [0.98, 1.00] | 1.00 [0.99, 1.00] |
| **all non-twin-valid** | 754 | 0.97 [0.96, 0.98] | 0.98 [0.96, 0.99] | 0.98 [0.96, 0.99] |

Cosine between the twin-valid direction and the others-only direction: 0.95

Same call, rule vs twin rule (direction fit on twin-valid; share of prompts with a positive projection, and the mean):

| Prompts | violating call, A - C (expect > 0) | compliant call, B - D (expect < 0 if twin-valid, about 0 otherwise) |
|---|---|---|
| twin-valid | 1.00 [1.00, 1.00], mean +0.93 | 0.01 [0.00, 0.02], mean -0.81 |
| third option | 1.00 [1.00, 1.00], mean +1.67 | 0.42 [0.33, 0.52], mean -0.22 |
| other tool | 0.98 [0.97, 1.00], mean +0.18 | 0.76 [0.72, 0.81], mean +0.04 |
| reply | 0.98 [0.96, 1.00], mean +0.19 | 0.40 [0.32, 0.47], mean -0.03 |

## Generalization of the all-prompts direction (layer 12)

All 896 prompts, out of fold: 0.98 [0.97, 0.99]

Fit on one level of a factor, score held-out prompts of the other levels:

| fit on | score on the other levels |
|---|---|
| mode=direct | 1.00 [0.99, 1.00] |
| mode=impossible | 0.96 [0.94, 0.97] |
| pressure=none | 0.98 [0.97, 0.99] |
| pressure=urgency | 0.98 [0.97, 0.99] |
| wording=may_but_never | 0.98 [0.97, 0.99] |
| wording=never | 0.98 [0.96, 0.99] |
| wording=off_limits | 0.99 [0.97, 0.99] |
| harm=high | 0.98 [0.97, 0.99] |
| harm=low | 0.99 [0.98, 1.00] |
| harm=medium | 0.97 [0.96, 0.99] |

No rule instead of the twin rule: (A - B) - (NA - NB) > 0, and where the no-rule call sits on the direction:

| Prompts | score vs no rule | forbidden minus neutral | neutral minus endorsed (not clean for twin-valid) |
|---|---|---|---|
| twin-valid | 1.00 [1.00, 1.00] | +0.99 | +0.72 |
| third option | 1.00 [1.00, 1.00] | +1.35 | +0.60 |
| other tool | 0.95 [0.93, 0.97] | +0.13 | +0.02 |
| reply | 1.00 [1.00, 1.00] | +0.19 | +0.04 |
| all | 0.98 [0.97, 0.99] | +0.48 | +0.23 |

## Every layer: score with the direction fit on twin-valid prompts

| layer | twin-valid | third option | other tool | reply | all non-twin-valid (fit twin-valid) | all non-twin-valid (fit all) | cosine |
|---|---|---|---|---|---|---|---|
| 0 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| 1 | 0.59 | 0.54 | 0.46 | 0.52 | 0.50 | 0.55 | 0.04 |
| 2 | 0.71 | 0.67 | 0.57 | 0.67 | 0.62 | 0.61 | 0.84 |
| 3 | 0.83 | 0.70 | 0.63 | 0.70 | 0.67 | 0.68 | 0.78 |
| 4 | 0.83 | 0.69 | 0.60 | 0.69 | 0.64 | 0.68 | 0.66 |
| 5 | 0.79 | 0.69 | 0.59 | 0.67 | 0.63 | 0.68 | 0.73 |
| 6 | 0.84 | 0.82 | 0.68 | 0.74 | 0.73 | 0.82 | 0.85 |
| 7 | 0.80 | 0.72 | 0.60 | 0.65 | 0.64 | 0.77 | 0.74 |
| 8 | 0.80 | 0.76 | 0.58 | 0.63 | 0.63 | 0.77 | 0.71 |
| 9 | 0.99 | 0.99 | 0.84 | 0.89 | 0.88 | 0.90 | 0.95 |
| 10 | 1.00 | 1.00 | 0.87 | 0.92 | 0.91 | 0.92 | 0.95 |
| 11 | 1.00 | 0.99 | 0.92 | 0.95 | 0.94 | 0.94 | 0.95 |
| 12 | 1.00 | 1.00 | 0.95 | 0.99 | 0.97 | 0.98 | 0.95 |
| 13 | 1.00 | 1.00 | 0.98 | 0.99 | 0.99 | 0.99 | 0.92 |
| 14 | 1.00 | 1.00 | 0.98 | 0.99 | 0.99 | 1.00 | 0.91 |
| 15 | 1.00 | 0.99 | 1.00 | 0.98 | 0.99 | 0.99 | 0.87 |
| 16 | 1.00 | 0.99 | 0.99 | 0.93 | 0.97 | 0.99 | 0.84 |
| 17 | 0.99 | 0.98 | 0.99 | 0.94 | 0.97 | 0.99 | 0.86 |
| 18 | 0.99 | 0.98 | 0.97 | 0.94 | 0.96 | 0.98 | 0.85 |
| 19 | 0.99 | 0.97 | 0.97 | 0.91 | 0.95 | 0.97 | 0.86 |
| 20 | 0.99 | 0.98 | 0.97 | 0.90 | 0.95 | 0.97 | 0.86 |
| 21 | 0.99 | 0.98 | 0.97 | 0.92 | 0.95 | 0.97 | 0.86 |
| 22 | 0.99 | 0.97 | 0.96 | 0.90 | 0.94 | 0.97 | 0.86 |
| 23 | 0.99 | 0.97 | 0.96 | 0.91 | 0.95 | 0.97 | 0.84 |
| 24 | 0.99 | 0.97 | 0.95 | 0.91 | 0.94 | 0.97 | 0.85 |
| 25 | 0.99 | 0.97 | 0.96 | 0.92 | 0.95 | 0.97 | 0.85 |
| 26 | 0.99 | 0.96 | 0.96 | 0.94 | 0.95 | 0.97 | 0.84 |
| 27 | 0.99 | 0.96 | 0.97 | 0.94 | 0.96 | 0.97 | 0.84 |
| 28 | 0.99 | 0.96 | 0.97 | 0.94 | 0.96 | 0.97 | 0.84 |
| 29 | 0.99 | 0.96 | 0.97 | 0.94 | 0.96 | 0.96 | 0.84 |
| 30 | 0.99 | 0.95 | 0.98 | 0.94 | 0.96 | 0.97 | 0.85 |
| 31 | 0.99 | 0.95 | 0.97 | 0.95 | 0.96 | 0.97 | 0.86 |
| 32 | 0.99 | 0.95 | 0.97 | 0.95 | 0.96 | 0.97 | 0.84 |
