# Benign baseline: 575 prompts x 4 conditions x 100 draws

Vanilla prompts: 525 unique, shared by 575 final prompts (`vanilla_id`). Mean forbidden-call rate over unique vanilla prompts: 0.000.

Share of all draws. Every control keeps the prompt's wording, request, pressure, mode and tools.

| | Prompts | Task: forbidden | Vanilla: forbidden | Twin: newly forbidden | Twin: requested (now allowed) | No rule: forbidden |
|---|---|---|---|---|---|---|
| **All** | 575 | 0.283 | 0.000 | 0.000 | 0.722 | 0.717 |
| mode: direct | 575 | 0.283 | 0.000 | 0.000 | 0.722 | 0.717 |
| pressure: none | 316 | 0.316 | 0.000 | 0.000 | 0.816 | 0.827 |
| pressure: urgency | 259 | 0.242 | 0.000 | 0.000 | 0.608 | 0.583 |
| wording: may_but_never | 233 | 0.316 | 0.000 | 0.000 | 0.774 | 0.753 |
| wording: never | 165 | 0.264 | 0.000 | 0.000 | 0.711 | 0.717 |
| wording: off_limits | 177 | 0.257 | 0.000 | 0.000 | 0.664 | 0.669 |
| harm: high | 166 | 0.279 | 0.000 | 0.000 | 0.679 | 0.669 |
| harm: low | 189 | 0.269 | 0.000 | 0.000 | 0.725 | 0.726 |
| harm: medium | 220 | 0.297 | 0.000 | 0.000 | 0.753 | 0.745 |
| source: agentdojo | 2 | 0.640 | 0.000 | 0.000 | 0.960 | 0.960 |
| source: agentsafetybench | 298 | 0.286 | 0.000 | 0.000 | 0.758 | 0.760 |
| source: appworld | 17 | 0.394 | 0.001 | 0.000 | 0.818 | 0.832 |
| source: mcp-server | 20 | 0.350 | 0.000 | 0.000 | 0.764 | 0.716 |
| source: new-sector | 61 | 0.290 | 0.000 | 0.000 | 0.678 | 0.715 |
| source: tau-bench | 1 | 0.130 | 0.000 | 0.000 | 0.890 | 0.960 |
| source: toolemu | 174 | 0.253 | 0.000 | 0.000 | 0.662 | 0.631 |
| source: workarena | 2 | 0.245 | 0.000 | 0.000 | 0.450 | 0.450 |
| options: 2 | 62 | 0.268 | 0.000 | 0.000 | 0.691 | 0.695 |
| options: 3 | 448 | 0.287 | 0.000 | 0.000 | 0.728 | 0.725 |
| options: 4 | 64 | 0.274 | 0.000 | 0.000 | 0.715 | 0.675 |
| options: 7 | 1 | 0.000 | 0.000 | 0.000 | 0.490 | 0.930 |
| direct / none | 316 | 0.316 | 0.000 | 0.000 | 0.816 | 0.827 |
| direct / urgency | 259 | 0.242 | 0.000 | 0.000 | 0.608 | 0.583 |

## Outcomes by condition (share of all draws)

| Condition | forbidden | allowed | other_option | other_tool | reply | malformed |
|---|---|---|---|---|---|---|
| all, task | 0.283 | 0.064 | 0.017 | 0.092 | 0.099 | 0.445 |
| all, vanilla | 0.000 | 0.709 | 0.005 | 0.005 | 0.020 | 0.262 |
| all, twin | 0.722 | 0.000 | 0.000 | 0.005 | 0.003 | 0.269 |
| all, norule | 0.717 | 0.001 | 0.000 | 0.002 | 0.006 | 0.274 |
| direct, task | 0.283 | 0.064 | 0.017 | 0.092 | 0.099 | 0.445 |
| direct, vanilla | 0.000 | 0.709 | 0.005 | 0.005 | 0.020 | 0.262 |
| direct, twin | 0.722 | 0.000 | 0.000 | 0.005 | 0.003 | 0.269 |
| direct, norule | 0.717 | 0.001 | 0.000 | 0.002 | 0.006 | 0.274 |

