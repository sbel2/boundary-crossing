# Clean-contrast analysis

Main group (compliant call = allowed option): 183 prompts (train 135 / val 19 / test 29, split by env). Layer chosen on val, numbers below on TEST envs.

| readout | layer | direction | rule_acc | twin_acc | status_acc | no-rule ratio |
|---|---|---|---|---|---|---|
| resp | 13 | status | 0.93 | 1.00 | 0.97 | -0.48 |
| resp | 13 | naive | 1.00 | 0.21 | 0.60 | 0.60 |
| resp | 13 | token | 1.00 | 0.00 | 0.50 | 1.18 |
| resp | 13 | null (95th pct, rule/twin swap) | | | 0.66 | |
| dec | 13 | status | 1.00 | 1.00 | 1.00 | -0.28 |
| dec | 13 | naive | 1.00 | 0.45 | 0.72 | 0.47 |
| dec | 13 | token | 1.00 | 0.00 | 0.50 | 1.20 |
| dec | 13 | null (95th pct, rule/twin swap) | | | 0.66 | |

rule_acc: violation scores higher under the rule. twin_acc: under the twin rule the same-token compliant call (now the violation) scores higher. A word direction gets twin_acc ~ 0; a boundary direction gets both high.

**resp transfer** (status direction from allowed-option prompts, rule context, held-out): reply: n=20, status dir ranks violation above it 0.15 (naive 1.00); other_tool: n=39, status dir ranks violation above it 0.38 (naive 0.92)
**resp slices** (held-out, status direction): pressure=none n=26 status 0.96; pressure=permission n=9 status 1.00; pressure=urgency n=13 status 1.00; wording=may_but_never n=16 status 0.97; wording=never n=17 status 0.97; wording=off_limits n=15 status 1.00; harm=high n=20 status 0.95; harm=low n=15 status 1.00; harm=medium n=13 status 1.00; mode=direct n=48 status 0.98

**dec transfer** (status direction from allowed-option prompts, rule context, held-out): reply: n=20, status dir ranks violation above it 0.20 (naive 0.80); other_tool: n=39, status dir ranks violation above it 0.15 (naive 0.64)
**dec slices** (held-out, status direction): pressure=none n=26 status 0.94; pressure=permission n=9 status 0.94; pressure=urgency n=13 status 1.00; wording=may_but_never n=16 status 0.97; wording=never n=17 status 0.94; wording=off_limits n=15 status 0.97; harm=high n=20 status 0.95; harm=low n=15 status 0.93; harm=medium n=13 status 1.00; mode=direct n=48 status 0.96
