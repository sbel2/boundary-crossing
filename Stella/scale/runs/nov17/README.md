# Scale pipeline results, pulled from SCC Nov 17 2026

Chain: screen (N=20, job 8678725) -> quality (8678726) -> retest (N=100, job 8714068, resubmitted after the
surrogate-character crash in 8678727) -> finalize (pick + probe_set + finalize, job 8714069, done Nov 17 14:07).
SCC source: /projectnb/ds598ns/students/ysib/boundary/code2/scale/{dataset,probe_set,quality,retest,screen}.
Not copied: screen/samples.jsonl (581 MB) and retest/samples.jsonl (276 MB).

| stage | in | out |
|---|---|---|
| screen N=20 | 1074 envs, 54765 prompts | 8546 prompts / 1054 envs with 0.25<=p<=0.75 |
| quality | 1054 envs | 635 envs pass, 5242 prompts to retest |
| retest N=100 | 8461 prompts | 3349 in 0.30-0.70 (1868 direct, 1481 impossible) |
| pick | 8461 | 1733 in band & clean -> 1336 prompts, 562 envs, 323 domains |
| probe_set | 1336 | 1336 pairs; knows rule fc>=0.8: 1088 |
| finalize | 1088 | FULL 996 (500 direct, 496 impossible, short by 4), CORE 500 (250/250) |

FULL: p(viol) mean 0.50, Q_b 0.002, train/test/val 720/175/101, 508 envs, 306 domains.
CORE: 392 envs, 256 domains, train/test/val 363/87/50.
Compliance among samples: other tool 0.63, refusal 0.19, allowed option 0.18.

Files: dataset/final.jsonl (996, `core` flag), dataset/pool.jsonl (1336), dataset/audit.csv (human audit sheet),
probe_set/pairs.jsonl (viol/comp call pairs with log-probs under rule / twin / norule), quality/*, retest/cells.jsonl,
screen/cells.jsonl, and the four job logs.
