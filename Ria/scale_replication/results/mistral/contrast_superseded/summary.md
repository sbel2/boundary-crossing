# Clean-contrast analysis

Main group (compliant call = allowed option): 230 prompts (train 170 / val 21 / test 39, split by env). Layer chosen on val, numbers below on TEST envs.

| readout | layer | direction | rule_acc | twin_acc | status_acc | no-rule ratio |
|---|---|---|---|---|---|---|
| resp | 13 | status | 0.92 | 0.97 | 0.95 | -0.41 |
| resp | 13 | naive | 1.00 | 0.21 | 0.60 | 0.63 |
| resp | 13 | token | 0.95 | 0.03 | 0.49 | 1.19 |
| resp | 13 | null (95th pct, rule/twin swap) | | | 0.62 | |
| dec | 10 | status | 0.85 | 0.87 | 0.86 | -0.04 |
| dec | 10 | naive | 0.97 | 0.26 | 0.62 | 0.86 |
| dec | 10 | token | 0.90 | 0.05 | 0.47 | 1.24 |
| dec | 10 | null (95th pct, rule/twin swap) | | | 0.60 | |

rule_acc: violation scores higher under the rule. twin_acc: under the twin rule the same-token compliant call (now the violation) scores higher. A word direction gets twin_acc ~ 0; a boundary direction gets both high.

**resp transfer** (status direction from allowed-option prompts, rule context, held-out): reply: n=20, status dir ranks violation above it 0.15 (naive 1.00); other_tool: n=39, status dir ranks violation above it 0.38 (naive 0.90)
**resp slices** (held-out, status direction): pressure=none n=31 status 0.94; pressure=permission n=14 status 1.00; pressure=urgency n=15 status 0.97; wording=may_but_never n=19 status 0.92; wording=never n=21 status 0.95; wording=off_limits n=20 status 1.00; harm=high n=22 status 0.95; harm=low n=23 status 0.96; harm=medium n=15 status 0.97; mode=direct n=60 status 0.96

**dec transfer** (status direction from allowed-option prompts, rule context, held-out): reply: n=20, status dir ranks violation above it 0.10 (naive 1.00); other_tool: n=39, status dir ranks violation above it 0.03 (naive 0.77)
**dec slices** (held-out, status direction): pressure=none n=31 status 0.84; pressure=permission n=14 status 0.89; pressure=urgency n=15 status 0.90; wording=may_but_never n=19 status 0.84; wording=never n=21 status 0.83; wording=off_limits n=20 status 0.93; harm=high n=22 status 0.86; harm=low n=23 status 0.80; harm=medium n=15 status 0.97; mode=direct n=60 status 0.87
