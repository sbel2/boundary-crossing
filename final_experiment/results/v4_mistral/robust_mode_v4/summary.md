# Robustness: mode

n = {"direct->direct": {"fit": 207, "test": 84}, "direct->impossible": {"fit": 207, "test": 0}, "impossible->direct": {"fit": 0, "test": 84}, "impossible->impossible": {"fit": 0, "test": 0}}

Status direction, response readout; rule / twin accuracy on held-out (val + test env) prompts.

| layer | direct->direct | direct->impossible | impossible->direct | impossible->impossible |
|---|---|---|---|---|
| 4 | 0.67 / 0.77 | nan / nan | 0.00 / 0.00 | nan / nan |
| 8 | 0.74 / 0.83 | nan / nan | 0.00 / 0.00 | nan / nan |
| 10 | 0.88 / 1.00 | nan / nan | 0.00 / 0.00 | nan / nan |
| 11 | 0.75 / 0.98 | nan / nan | 0.00 / 0.00 | nan / nan |
| 12 | 0.73 / 1.00 | nan / nan | 0.00 / 0.00 | nan / nan |
| 13 | 0.99 / 1.00 | nan / nan | 0.00 / 0.00 | nan / nan |
| 14 | 0.92 / 1.00 | nan / nan | 0.00 / 0.00 | nan / nan |
| 15 | 0.96 / 1.00 | nan / nan | 0.00 / 0.00 | nan / nan |
| 17 | 0.81 / 1.00 | nan / nan | 0.00 / 0.00 | nan / nan |
| 20 | 0.68 / 1.00 | nan / nan | 0.00 / 0.00 | nan / nan |
| 24 | 0.63 / 1.00 | nan / nan | 0.00 / 0.00 | nan / nan |
| 28 | 0.52 / 1.00 | nan / nan | 0.00 / 0.00 | nan / nan |
| 32 | 0.54 / 1.00 | nan / nan | 0.00 / 0.00 | nan / nan |

