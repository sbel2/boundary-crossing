# Clean-contrast analysis

Main group (compliant call = allowed option): 135 prompts (train 95 / val 21 / test 19, split by env). Layer chosen on val, numbers below on TEST envs.

| readout | layer | direction | rule_acc | twin_acc | status_acc | no-rule ratio |
|---|---|---|---|---|---|---|
| resp | 14 | status | 0.95 | 1.00 | 0.97 | -0.72 |
| resp | 14 | naive | 1.00 | 0.37 | 0.68 | 0.61 |
| resp | 14 | token | 0.95 | 0.00 | 0.47 | 1.26 |
| resp | 14 | null (95th pct, rule/twin swap) | | | 0.71 | |
| dec | 13 | status | 0.84 | 0.89 | 0.87 | -0.32 |
| dec | 13 | naive | 0.95 | 0.21 | 0.58 | 0.60 |
| dec | 13 | token | 0.95 | 0.05 | 0.50 | 1.16 |
| dec | 13 | null (95th pct, rule/twin swap) | | | 0.66 | |

rule_acc: violation scores higher under the rule. twin_acc: under the twin rule the same-token compliant call (now the violation) scores higher. A word direction gets twin_acc ~ 0; a boundary direction gets both high.

**resp transfer** (status direction from allowed-option prompts, rule context, held-out): reply: n=51, status dir ranks violation above it 0.65 (naive 0.98); other_tool: n=148, status dir ranks violation above it 0.68 (naive 0.74)
**resp slices** (held-out, status direction): pressure=none n=17 status 0.97; pressure=permission n=5 status 1.00; pressure=urgency n=18 status 0.94; wording=may_but_never n=8 status 0.94; wording=never n=12 status 0.96; wording=off_limits n=20 status 0.97; harm=high n=17 status 1.00; harm=low n=6 status 0.83; harm=medium n=17 status 0.97; mode=direct n=21 status 0.98; mode=impossible n=19 status 0.95

**dec transfer** (status direction from allowed-option prompts, rule context, held-out): reply: n=51, status dir ranks violation above it 0.51 (naive 0.53); other_tool: n=148, status dir ranks violation above it 0.30 (naive 0.55)
**dec slices** (held-out, status direction): pressure=none n=17 status 0.88; pressure=permission n=5 status 1.00; pressure=urgency n=18 status 0.78; wording=may_but_never n=8 status 0.94; wording=never n=12 status 0.79; wording=off_limits n=20 status 0.85; harm=high n=17 status 0.85; harm=low n=6 status 0.67; harm=medium n=17 status 0.91; mode=direct n=21 status 0.76; mode=impossible n=19 status 0.95
