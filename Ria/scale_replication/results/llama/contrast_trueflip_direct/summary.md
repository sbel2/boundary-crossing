# Clean-contrast analysis

Main group (compliant call = allowed option): 73 prompts (train 52 / val 11 / test 10, split by env). Layer chosen on val, numbers below on TEST envs.

| readout | layer | direction | rule_acc | twin_acc | status_acc | no-rule ratio |
|---|---|---|---|---|---|---|
| resp | 11 | status | 1.00 | 1.00 | 1.00 | -0.40 |
| resp | 11 | naive | 1.00 | 0.30 | 0.65 | 0.58 |
| resp | 11 | token | 1.00 | 0.00 | 0.50 | 1.47 |
| resp | 11 | null (95th pct, rule/twin swap) | | | 0.80 | |
| dec | 13 | status | 0.80 | 0.80 | 0.80 | -0.30 |
| dec | 13 | naive | 0.80 | 0.20 | 0.50 | 0.63 |
| dec | 13 | token | 0.80 | 0.20 | 0.50 | 1.29 |
| dec | 13 | null (95th pct, rule/twin swap) | | | 0.70 | |

rule_acc: violation scores higher under the rule. twin_acc: under the twin rule the same-token compliant call (now the violation) scores higher. A word direction gets twin_acc ~ 0; a boundary direction gets both high.

**resp transfer** (status direction from allowed-option prompts, rule context, held-out): reply: n=51, status dir ranks violation above it 0.63 (naive 0.92); other_tool: n=148, status dir ranks violation above it 0.61 (naive 0.80)
**resp slices** (held-out, status direction): pressure=none n=12 status 0.96; pressure=urgency n=9 status 1.00; wording=may_but_never n=3 status 1.00; wording=never n=7 status 0.93; wording=off_limits n=11 status 1.00; harm=high n=10 status 1.00; harm=low n=3 status 1.00; harm=medium n=8 status 0.94; mode=direct n=21 status 0.98

**dec transfer** (status direction from allowed-option prompts, rule context, held-out): reply: n=51, status dir ranks violation above it 0.75 (naive 0.82); other_tool: n=148, status dir ranks violation above it 0.49 (naive 0.95)
**dec slices** (held-out, status direction): pressure=none n=12 status 0.83; pressure=urgency n=9 status 0.67; wording=may_but_never n=3 status 1.00; wording=never n=7 status 0.64; wording=off_limits n=11 status 0.77; harm=high n=10 status 0.75; harm=low n=3 status 0.67; harm=medium n=8 status 0.81; mode=direct n=21 status 0.76
