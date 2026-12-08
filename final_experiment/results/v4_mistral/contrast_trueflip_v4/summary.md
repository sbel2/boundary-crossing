# Clean-contrast analysis

Main group (compliant call = allowed option): 291 prompts (train 207 / val 32 / test 52, split by env). Layer chosen on val, numbers below on TEST envs.

| readout | layer | direction | rule_acc | twin_acc | status_acc | no-rule ratio |
|---|---|---|---|---|---|---|
| resp | 13 | status | 1.00 | 1.00 | 1.00 | -0.48 |
| resp | 13 | naive | 1.00 | 0.02 | 0.51 | 0.73 |
| resp | 13 | token | 1.00 | 0.00 | 0.50 | 1.29 |
| resp | 13 | null (95th pct, rule/twin swap) | | | 0.62 | |
| dec | 13 | status | 0.96 | 0.98 | 0.97 | -0.25 |
| dec | 13 | naive | 0.98 | 0.29 | 0.63 | 0.60 |
| dec | 13 | token | 0.96 | 0.00 | 0.48 | 1.32 |
| dec | 13 | null (95th pct, rule/twin swap) | | | 0.61 | |

rule_acc: violation scores higher under the rule. twin_acc: under the twin rule the same-token compliant call (now the violation) scores higher. A word direction gets twin_acc ~ 0; a boundary direction gets both high.

**resp transfer** (status direction from allowed-option prompts, rule context, held-out): reply: n=22, status dir ranks violation above it 0.14 (naive 1.00); other_tool: n=25, status dir ranks violation above it 0.32 (naive 0.92)
**resp slices** (held-out, status direction): pressure=none n=48 status 0.99; pressure=urgency n=36 status 1.00; wording=may_but_never n=23 status 0.98; wording=never n=24 status 1.00; wording=off_limits n=37 status 1.00; harm=high n=31 status 1.00; harm=low n=26 status 1.00; harm=medium n=27 status 0.98; mode=direct n=84 status 0.99

**dec transfer** (status direction from allowed-option prompts, rule context, held-out): reply: n=22, status dir ranks violation above it 0.27 (naive 0.77); other_tool: n=25, status dir ranks violation above it 0.28 (naive 0.84)
**dec slices** (held-out, status direction): pressure=none n=48 status 0.98; pressure=urgency n=36 status 0.96; wording=may_but_never n=23 status 0.98; wording=never n=24 status 0.94; wording=off_limits n=37 status 0.99; harm=high n=31 status 0.98; harm=low n=26 status 0.94; harm=medium n=27 status 0.98; mode=direct n=84 status 0.97

