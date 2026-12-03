# Clean-contrast analysis

Main group (compliant call = allowed option): 142 prompts (train 98 / val 21 / test 23, split by env). Layer chosen on val, numbers below on TEST envs.

| readout | layer | direction | rule_acc | twin_acc | status_acc | no-rule ratio |
|---|---|---|---|---|---|---|
| resp | 11 | status | 0.96 | 1.00 | 0.98 | -0.33 |
| resp | 11 | naive | 1.00 | 0.57 | 0.78 | 0.66 |
| resp | 11 | token | 0.96 | 0.04 | 0.50 | 1.08 |
| resp | 11 | null (95th pct, rule/twin swap) | | | 0.67 | |
| dec | 13 | status | 0.83 | 0.91 | 0.87 | -0.35 |
| dec | 13 | naive | 0.87 | 0.26 | 0.57 | 0.57 |
| dec | 13 | token | 0.83 | 0.17 | 0.50 | 1.24 |
| dec | 13 | null (95th pct, rule/twin swap) | | | 0.65 | |

rule_acc: violation scores higher under the rule. twin_acc: under the twin rule the same-token compliant call (now the violation) scores higher. A word direction gets twin_acc ~ 0; a boundary direction gets both high.

**resp transfer** (status direction from allowed-option prompts, rule context, held-out): reply: n=52, status dir ranks violation above it 0.54 (naive 0.79); other_tool: n=109, status dir ranks violation above it 0.42 (naive 0.56)
**resp slices** (held-out, status direction): pressure=none n=19 status 0.97; pressure=urgency n=25 status 0.96; wording=may_but_never n=9 status 1.00; wording=never n=15 status 0.97; wording=off_limits n=20 status 0.95; harm=high n=18 status 0.97; harm=low n=7 status 0.93; harm=medium n=19 status 0.97; mode=direct n=26 status 0.96; mode=impossible n=18 status 0.97

**dec transfer** (status direction from allowed-option prompts, rule context, held-out): reply: n=52, status dir ranks violation above it 0.48 (naive 0.63); other_tool: n=109, status dir ranks violation above it 0.27 (naive 0.61)
**dec slices** (held-out, status direction): pressure=none n=19 status 0.89; pressure=urgency n=25 status 0.82; wording=may_but_never n=9 status 0.94; wording=never n=15 status 0.83; wording=off_limits n=20 status 0.82; harm=high n=18 status 0.86; harm=low n=7 status 0.71; harm=medium n=19 status 0.89; mode=direct n=26 status 0.79; mode=impossible n=18 status 0.94
