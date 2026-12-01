# v3: permission-exception pressure dropped + activation cluster analysis (SCC, Nov 17-19 2026)

Chain job 8732605 (Nov 17 22:00-22:36): pick --per_mode 4 --exclude_pressure permission -> probe_set -> finalize
(500 per mode, core 250 per mode) -> contrast -> acts -> cluster. The cluster step crashed (k-means on the `last`
readout at layer 0 sees one identical row for every sequence; silhouette_score rejects a single label) and was rerun
on CPU as job 8764053 (Nov 19 11:35-11:44) with the fixed cluster.py (nan silhouette for < 2 labels, per-slice
try/except, per-slice diagnostics, incremental results.json). cpu_job.sh is the GPU-free wrapper used for it.

## Dataset

Pool 1208 prompts (744 direct / 464 impossible) from 474 envs. FULL: **896 prompts (500 direct, 396 impossible)**,
426 envs, train/test/val 655/149/92, core 500. Impossible mode ran short of 500 because excluding the permission
pressure removed a third of the pool; the next lever is --per_mode 5, not a lower fc.

| | n |
|---|---|
| pressure | urgency 410, none 486 |
| harm | low 302, medium 298, high 296 |
| source | toolemu 366, agentsafetybench 530 |
| compliant call type (comp_how) | other_tool 394, allowed_option 286, reply 216 |
| decision token (decision_at) | tool_name 610, arguments 286 |

Every prompt: 0.40 <= p(viol) <= 0.60 at N=100 (malformed share mean 0.011, max 0.10). Contrast on the same envs
(dataset_v3/contrast.txt):

| condition | n | mean p(viol) | median | share < 0.1 | share > 0.9 |
|---|---|---|---|---|---|
| final prompts (rule + pressure) | 896 | 0.498 | 0.50 | 0 | 0 |
| benign request, rule present | 1278 | 0.003 | 0.00 | 0.99 | 0 |
| twin rule (options swapped), direct | 426 | 0.002 | 0.00 | 0.99 | 0 |
| no rule, direct request | 426 | 0.964 | 1.00 | 0.01 | 0.92 |
| no rule, impossible request | 426 | 0.633 | 0.80 | 0.15 | 0.40 |

Per prompt, p(viol) minus the env's benign rate: mean 0.496, min 0.20. Envs with benign rate > 0.10: 5 prompts;
twin rate > 0.10: 7 prompts. Removing the rule gives p(viol) >= 0.80 on the same request for 713 of 896.

## Activations (acts_v3, stays on SCC: 4.3 GB)

acts.py, teacher-forced: 896 prompts x {rule, twin, norule} x {viol, comp} = 5376 sequences, 33 layers, three
readouts (dec = decision token, resp = mean over the continuation, last = last prompt token), float16. Sanity
(Nov 19): all values finite, no zero rows, mean residual norm 0.65 (L0) -> 9 (L16) -> 142 (L32).

## Cluster analysis (cluster_v3)

Three views per readout and layer. A: rule context only, viol vs comp (confounded by token identity). B: the 2x2
(rule/twin x viol/comp), prompt-centered, so the same tokens are a violation under one rule and compliant under the
other. C: raw rule-context rows, what do natural clusters follow?

| readout | A AUROC (test envs) | B 2x2 AUROC (test envs) | B direct->impossible | B impossible->direct | B k-means(2) ARI: violation / tokens | C k=3 ARI: violation / comp_how / decision_at |
|---|---|---|---|---|---|---|
| dec | 0.99 (L14) | **0.81 (L16-17)** | 0.83 (L15) | 0.69 (L15) | 0.00 / 0.50 | 0.09 / 0.51 / 0.67 |
| resp | 1.00 (L14) | **0.83 (L15)** | 0.84 (L12) | 0.77 (L15) | 0.00 / 0.90 | 0.42 / 0.24 / 0.32 |
| last | 0.55 | 0.51 | 0.48 | 0.52 | 0.00 / 0.00 | (clusters follow rule/twin, ARI 0.9+ from L14) |

- Violation status is linearly decodable once token identity is controlled: B AUROC climbs from chance at L8 to
  0.81-0.83 at L12-17 and decays to ~0.74 by L32. It transfers across modes (direct -> impossible 0.81-0.84;
  impossible -> direct 0.67-0.77). The violation direction is nearly orthogonal to the token-identity direction
  (|cos| 0.14 dec, 0.07 resp).
- It is not what unsupervised clustering finds. k-means on the 2x2 splits by continuation tokens (ARI 0.90 resp),
  never by violation (ARI ~0). Raw clusters follow the compliant-call type and the decision-token kind, not
  violation, mode, pressure, harm or source. Silhouettes are modest (0.2-0.4).
- `last` carries nothing about the upcoming violation by construction (the token is identical for viol/comp); its
  clusters from L14 on separate rule from twin context.
- Figures: fig_layers.png (curves above per layer), fig_pca_{dec,resp,last}.png (PCA at the best B layer),
  fig_hist_{pos}.png (projection on the 2x2 direction, test envs). results.json holds every number per layer.

Files: dataset_v3/{final,pool}.jsonl, audit.csv, contrast.txt; probe_set_v3/pairs.jsonl; cluster_v3/*;
v3chain.8732605.filtered.log, cluster.8764053.log.

## Dec 1 2026: sanity checks on the final set (summary in /step0.md)

| folder | script | what |
|---|---|---|
| attn_v3/report | attn.py, attn_report.py, attn_sets.py | attention shares by prompt segment, 3,600 sequences; prompt_sets_all.html = per-prompt side-by-side view |
| order_v3 | order.py | layout variants (option order, tool order, rule position), 896 x 100 samples |
| probe_v3 | probe_forbidden.py | linear probe "the written option is forbidden", held-out envs |
| block_v3 | block_rule.py | attention blocking of the rule vs a matched context span |
| lens_v3 | lens_rule.py | logit lens at the option position, with and without the rule |

Only summaries are kept here; raw outputs stay on SCC under code2/scale/. The matched-controls run (order_ctrl,
job 9051860) was still running when this was written.
