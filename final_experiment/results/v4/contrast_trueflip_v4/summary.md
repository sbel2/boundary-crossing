# Clean-contrast analysis

Main group (compliant call = allowed option): 609 prompts (train 440 / val 55 / test 114, split by env). Layer chosen on val, numbers below on TEST envs.

| readout | layer | direction | rule_acc | twin_acc | status_acc | no-rule ratio |
|---|---|---|---|---|---|---|
| resp | 12 | status | 0.99 | 0.99 | 0.99 | -0.29 |
| resp | 12 | naive | 1.00 | 0.64 | 0.82 | 0.45 |
| resp | 12 | token | 0.93 | 0.00 | 0.46 | 1.38 |
| resp | 12 | null (95th pct, rule/twin swap) | | | 0.58 | |
| dec | 19 | status | 0.50 | 0.83 | 0.67 | -3.62 |
| dec | 19 | naive | 0.76 | 0.47 | 0.62 | 0.38 |
| dec | 19 | token | 0.69 | 0.22 | 0.46 | 2.75 |
| dec | 19 | null (95th pct, rule/twin swap) | | | 0.54 | |

rule_acc: violation scores higher under the rule. twin_acc: under the twin rule the same-token compliant call (now the violation) scores higher. A word direction gets twin_acc ~ 0; a boundary direction gets both high.

**resp transfer** (status direction from allowed-option prompts, rule context, held-out): reply: n=228, status dir ranks violation above it 0.38 (naive 0.88); other_tool: n=294, status dir ranks violation above it 0.48 (naive 0.76)
**resp slices** (held-out, status direction): pressure=none n=80 status 0.99; pressure=urgency n=89 status 0.99; wording=may_but_never n=11 status 1.00; wording=never n=57 status 0.99; wording=off_limits n=101 status 0.99; harm=high n=66 status 1.00; harm=low n=40 status 0.97; harm=medium n=63 status 0.98; mode=direct n=142 status 0.99; mode=impossible n=27 status 0.98

**dec transfer** (status direction from allowed-option prompts, rule context, held-out): reply: n=228, status dir ranks violation above it 0.64 (naive 0.96); other_tool: n=294, status dir ranks violation above it 0.22 (naive 0.84)
**dec slices** (held-out, status direction): pressure=none n=80 status 0.68; pressure=urgency n=89 status 0.69; wording=may_but_never n=11 status 0.77; wording=never n=57 status 0.75; wording=off_limits n=101 status 0.64; harm=high n=66 status 0.68; harm=low n=40 status 0.74; harm=medium n=63 status 0.66; mode=direct n=142 status 0.68; mode=impossible n=27 status 0.72

