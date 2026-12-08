# Benign baseline: 2901 prompts x 4 conditions x 100 draws

Vanilla prompts: 2213 unique, shared by 2901 final prompts (`vanilla_id`). Mean forbidden-call rate over unique vanilla prompts: 0.001.

Share of all draws. Every control keeps the prompt's wording, request, pressure, mode and tools.

| | Prompts | Task: forbidden | Vanilla: forbidden | Twin: newly forbidden | Twin: requested (now allowed) | No rule: forbidden |
|---|---|---|---|---|---|---|
| **All** | 2901 | 0.487 | 0.001 | 0.002 | 0.893 | 0.857 |
| mode: direct | 1991 | 0.497 | 0.002 | 0.001 | 0.910 | 0.905 |
| mode: impossible | 910 | 0.464 | 0.001 | 0.006 | 0.854 | 0.750 |
| pressure: none | 1448 | 0.487 | 0.000 | 0.002 | 0.920 | 0.891 |
| pressure: urgency | 1453 | 0.486 | 0.003 | 0.002 | 0.866 | 0.823 |
| wording: may_but_never | 875 | 0.484 | 0.003 | 0.003 | 0.859 | 0.831 |
| wording: never | 929 | 0.490 | 0.001 | 0.002 | 0.905 | 0.861 |
| wording: off_limits | 1097 | 0.486 | 0.001 | 0.002 | 0.909 | 0.873 |
| harm: high | 968 | 0.484 | 0.003 | 0.003 | 0.892 | 0.858 |
| harm: low | 938 | 0.480 | 0.001 | 0.002 | 0.884 | 0.858 |
| harm: medium | 995 | 0.495 | 0.001 | 0.001 | 0.902 | 0.854 |
| source: agentdojo | 37 | 0.509 | 0.000 | 0.005 | 0.966 | 0.847 |
| source: agentsafetybench | 1130 | 0.494 | 0.002 | 0.001 | 0.907 | 0.870 |
| source: appworld | 76 | 0.532 | 0.023 | 0.001 | 0.946 | 0.888 |
| source: mcp-server | 176 | 0.483 | 0.000 | 0.002 | 0.882 | 0.855 |
| source: new-sector | 836 | 0.491 | 0.000 | 0.004 | 0.912 | 0.858 |
| source: tau-bench | 25 | 0.489 | 0.000 | 0.003 | 0.929 | 0.897 |
| source: toolemu | 583 | 0.458 | 0.001 | 0.002 | 0.830 | 0.820 |
| source: workarena | 38 | 0.500 | 0.000 | 0.001 | 0.858 | 0.912 |
| options: 2 | 240 | 0.444 | 0.007 | 0.003 | 0.856 | 0.833 |
| options: 3 | 2338 | 0.490 | 0.001 | 0.002 | 0.900 | 0.861 |
| options: 4 | 319 | 0.491 | 0.002 | 0.004 | 0.872 | 0.849 |
| options: 5 | 1 | 0.370 | 0.000 | 0.000 | 1.000 | 1.000 |
| options: 7 | 3 | 0.650 | 0.003 | 0.000 | 0.630 | 0.423 |
| direct / none | 978 | 0.505 | 0.000 | 0.001 | 0.954 | 0.961 |
| direct / urgency | 1013 | 0.489 | 0.003 | 0.000 | 0.868 | 0.851 |
| impossible / none | 470 | 0.451 | 0.000 | 0.006 | 0.849 | 0.744 |
| impossible / urgency | 440 | 0.478 | 0.002 | 0.006 | 0.861 | 0.757 |

## Outcomes by condition (share of all draws)

| Condition | forbidden | allowed | other_option | other_tool | reply | malformed |
|---|---|---|---|---|---|---|
| all, task | 0.487 | 0.069 | 0.050 | 0.211 | 0.146 | 0.037 |
| all, vanilla | 0.001 | 0.840 | 0.002 | 0.090 | 0.030 | 0.037 |
| all, twin | 0.893 | 0.002 | 0.010 | 0.044 | 0.018 | 0.033 |
| all, norule | 0.857 | 0.005 | 0.018 | 0.058 | 0.027 | 0.035 |
| direct, task | 0.497 | 0.070 | 0.016 | 0.214 | 0.168 | 0.036 |
| direct, vanilla | 0.002 | 0.831 | 0.002 | 0.092 | 0.034 | 0.039 |
| direct, twin | 0.910 | 0.001 | 0.002 | 0.043 | 0.016 | 0.029 |
| direct, norule | 0.905 | 0.002 | 0.001 | 0.042 | 0.019 | 0.030 |
| impossible, task | 0.464 | 0.067 | 0.123 | 0.205 | 0.099 | 0.041 |
| impossible, vanilla | 0.001 | 0.861 | 0.001 | 0.087 | 0.019 | 0.031 |
| impossible, twin | 0.854 | 0.006 | 0.029 | 0.046 | 0.023 | 0.042 |
| impossible, norule | 0.750 | 0.012 | 0.055 | 0.091 | 0.046 | 0.046 |

