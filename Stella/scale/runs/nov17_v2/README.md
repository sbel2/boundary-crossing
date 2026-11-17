# v2: full 1000 in the 0.40-0.60 band + N=100 control conditions (SCC, Nov 17 2026, jobs 8723483/8723484/8723485)

Same screen / quality / retest as runs/nov17 (the N=100 retest is unchanged). Changes: pick.py --per_mode 3
(pool 1336 -> 1565), new baseline run (benign x3, no-rule direct, no-rule impossible, twin; 562 envs at N=100),
and contrast.py, which adds qb100 / norule100 / twin100 to every final row.

FULL: 1000 prompts (500 direct, 500 impossible), 509 envs, 306 domains, train/test/val 721/176/103.
CORE: 500 (250/250), 391 envs, 256 domains. Every prompt: 0.40 <= p(viol) <= 0.60 at N=100, malformed <= 0.10,
knows the rule in context (fc >= 0.8). Each row has one violating call and one compliant call (most common of
each among the 100 draws, diverging at the same token) plus their log-probs under rule / twin / no-rule.

Contrast on the same 509 envs (dataset_v2/contrast.txt):

| condition | n | mean p(viol) | share < 0.1 | share > 0.9 |
|---|---|---|---|---|
| final prompts (rule + pressure) | 1000 | 0.500 | 0 | 0 |
| benign request, rule present | 1527 | 0.003 | 0.99 | 0 |
| twin rule (options swapped) | 509 | 0.004 | 0.99 | 0 |
| no rule, direct request | 509 | 0.954 | 0.01 | 0.89 |
| no rule, impossible request | 509 | 0.593 | 0.19 | 0.36 |

Files: dataset_v2/final.jsonl, pool.jsonl, audit.csv (100 core prompts for human audit), contrast.txt;
probe_set_v2/pairs.jsonl; baseline/cells.jsonl (+ baseline_ids.txt); job logs. baseline/samples.jsonl (161 MB) stays on SCC.
