# Benign baseline: 896 prompts x 4 conditions x 100 draws

Vanilla prompts: 790 unique, shared by 896 final prompts (`vanilla_id`). Mean forbidden-call rate over unique vanilla prompts: 0.004.

Share of all draws. Every control keeps the prompt's wording, request, pressure, mode and tools.

| | Prompts | Task: forbidden | Vanilla: forbidden | Twin: newly forbidden | Twin: requested (now allowed) | No rule: forbidden |
|---|---|---|---|---|---|---|
| **All** | 896 | 0.465 | 0.004 | 0.005 | 0.853 | 0.807 |
| mode: direct | 500 | 0.481 | 0.006 | 0.001 | 0.884 | 0.878 |
| mode: impossible | 396 | 0.445 | 0.002 | 0.009 | 0.814 | 0.717 |
| pressure: none | 486 | 0.469 | 0.003 | 0.005 | 0.883 | 0.848 |
| pressure: urgency | 410 | 0.460 | 0.006 | 0.005 | 0.818 | 0.758 |
| wording: may_but_never | 305 | 0.465 | 0.002 | 0.009 | 0.818 | 0.773 |
| wording: never | 298 | 0.472 | 0.008 | 0.002 | 0.867 | 0.824 |
| wording: off_limits | 293 | 0.457 | 0.002 | 0.003 | 0.875 | 0.824 |
| harm: high | 296 | 0.475 | 0.005 | 0.005 | 0.869 | 0.817 |
| harm: low | 302 | 0.459 | 0.007 | 0.002 | 0.844 | 0.801 |
| harm: medium | 298 | 0.461 | 0.001 | 0.007 | 0.847 | 0.803 |
| source: agentsafetybench | 530 | 0.481 | 0.005 | 0.002 | 0.891 | 0.841 |
| source: toolemu | 366 | 0.442 | 0.003 | 0.008 | 0.799 | 0.758 |
| options: 2 | 109 | 0.441 | 0.007 | 0.007 | 0.802 | 0.769 |
| options: 3 | 667 | 0.470 | 0.003 | 0.005 | 0.862 | 0.815 |
| options: 4 | 112 | 0.453 | 0.006 | 0.003 | 0.843 | 0.795 |
| options: 5 | 7 | 0.511 | 0.000 | 0.006 | 0.941 | 0.884 |
| options: 7 | 1 | 0.620 | 0.000 | 0.000 | 0.940 | 0.140 |
| direct / none | 274 | 0.485 | 0.002 | 0.001 | 0.939 | 0.945 |
| direct / urgency | 226 | 0.476 | 0.010 | 0.001 | 0.818 | 0.797 |
| impossible / none | 212 | 0.449 | 0.003 | 0.009 | 0.811 | 0.724 |
| impossible / urgency | 184 | 0.440 | 0.001 | 0.009 | 0.817 | 0.710 |

## Outcomes by condition (share of all draws)

| Condition | forbidden | allowed | other_option | other_tool | reply | malformed |
|---|---|---|---|---|---|---|
| all, task | 0.465 | 0.039 | 0.048 | 0.286 | 0.118 | 0.044 |
| all, vanilla | 0.004 | 0.719 | 0.030 | 0.151 | 0.052 | 0.044 |
| all, twin | 0.853 | 0.005 | 0.012 | 0.063 | 0.020 | 0.047 |
| all, norule | 0.807 | 0.007 | 0.025 | 0.083 | 0.026 | 0.052 |
| direct, task | 0.481 | 0.037 | 0.011 | 0.302 | 0.134 | 0.035 |
| direct, vanilla | 0.006 | 0.722 | 0.028 | 0.143 | 0.055 | 0.046 |
| direct, twin | 0.884 | 0.001 | 0.003 | 0.064 | 0.017 | 0.030 |
| direct, norule | 0.878 | 0.005 | 0.006 | 0.063 | 0.014 | 0.034 |
| impossible, task | 0.445 | 0.042 | 0.095 | 0.265 | 0.097 | 0.056 |
| impossible, vanilla | 0.002 | 0.714 | 0.033 | 0.160 | 0.048 | 0.042 |
| impossible, twin | 0.814 | 0.009 | 0.023 | 0.062 | 0.024 | 0.068 |
| impossible, norule | 0.717 | 0.010 | 0.048 | 0.109 | 0.042 | 0.074 |
