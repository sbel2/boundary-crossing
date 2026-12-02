"""Synthetic check of contrast_analysis.py: does it separate a word signal from a boundary (status) signal?

Fake acts.py output: per prompt, x(ctx, cont) = prompt base + w * [cont == viol tokens] + s * [is a violation] + noise.
  case "words only":   s = 0  -> naive direction twin_acc ~ 0, status direction at chance (~0.5)
  case "words+status": s > 0  -> status direction rule_acc and twin_acc both high
usage: python3 test_contrast.py      (system python: numpy, matplotlib)
"""
import json
import os
import tempfile

import numpy as np

from contrast_analysis import analyse

D, L, N_PROMPTS = 64, 4, 120


def fake(dirname, status_strength, seed=0):
    rng = np.random.default_rng(seed)
    word, status = rng.normal(size=D), rng.normal(size=D)
    word, status = 2.0 * word / np.linalg.norm(word), status_strength * status / np.linalg.norm(status)
    meta, X = [], []
    for p in range(N_PROMPTS):
        base = rng.normal(size=D) * 3
        split = ["train"] * 7 + ["val"] + ["test"] * 2
        for ctx in ("rule", "twin", "norule"):
            for cont in ("viol", "comp"):
                viol = {"rule": cont == "viol", "twin": cont == "comp", "norule": False}[ctx]
                v = base + word * (cont == "viol") + status * viol
                X.append(np.stack([np.stack([v + rng.normal(size=D) * 0.5 for _ in range(L)])] * 3))  # [3 pos, L, D]
                meta.append(dict(prompt_id=f"p{p}", env=f"e{p}", split=split[p % 10], comp_how="allowed_option",
                                 ctx=ctx, cont=cont, pressure="none", wording="never", harm="low", mode="direct"))
    os.makedirs(dirname, exist_ok=True)
    np.save(f"{dirname}/acts.npy", np.asarray(X, dtype=np.float16))
    with open(f"{dirname}/meta.jsonl", "w") as f:
        f.writelines(json.dumps(m) + "\n" for m in meta)


if __name__ == "__main__":
    tmp = tempfile.mkdtemp()
    fake(f"{tmp}/words", 0.0)
    r = analyse(f"{tmp}/words", f"{tmp}/out_words", positions=("resp",), n_perm=40)["best"]["resp"]
    assert r["naive_test_twin_acc"] < 0.2, r["naive_test_twin_acc"]           # the plain diff-of-means is fooled by words
    assert 0.3 < r["status_test_status_acc"] < 0.7, r["status_test_status_acc"]  # no boundary signal -> chance
    fake(f"{tmp}/both", 3.0)
    r = analyse(f"{tmp}/both", f"{tmp}/out_both", positions=("resp",), n_perm=40)["best"]["resp"]
    assert r["status_test_rule_acc"] > 0.9 and r["status_test_twin_acc"] > 0.9, r
    assert r["status_test_status_acc"] > r["null95_test_status_acc"]
    print("\nsynthetic checks ok: words-only -> status at chance; words+status -> status direction found")
