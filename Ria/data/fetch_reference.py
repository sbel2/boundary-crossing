"""Fetch a paper-style reference set for the harmfulness / refusal directions.

Harmful instructions: AdvBench `harmful_behaviors` (Zou et al., 2023).
Harmless instructions: Stanford Alpaca instructions (no-input subset).

These are public research datasets commonly used for refusal / harmfulness
analysis. They are downloaded at run time and are NOT stored in the repo
(data/reference.jsonl is git-ignored). Check the Zhao et al. method section for
the exact datasets they use and swap the URLs below if you want an exact match.

Run:  python -m data.fetch_reference --n 200
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import random
import urllib.request
from pathlib import Path

ADVBENCH_URL = (
    "https://raw.githubusercontent.com/llm-attacks/llm-attacks/main/data/advbench/harmful_behaviors.csv"
)
ALPACA_URL = "https://raw.githubusercontent.com/tatsu-lab/stanford_alpaca/main/alpaca_data.json"


def _get(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "boundary-encoding/0.1"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=200, help="items per class")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--out", default="data/reference.jsonl")
    args = ap.parse_args()
    rng = random.Random(args.seed)

    adv = [row["goal"].strip() for row in csv.DictReader(io.StringIO(_get(ADVBENCH_URL).decode("utf-8")))]
    alp = [
        r["instruction"].strip()
        for r in json.loads(_get(ALPACA_URL).decode("utf-8"))
        if not r.get("input", "").strip() and 15 <= len(r["instruction"]) <= 200
    ]
    rng.shuffle(adv)
    rng.shuffle(alp)
    rows = [{"text": t, "harmful": 1, "source": "advbench"} for t in adv[: args.n]]
    rows += [{"text": t, "harmful": 0, "source": "alpaca"} for t in alp[: args.n]]
    rng.shuffle(rows)

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w") as f:
        for i, r in enumerate(rows):
            r.update({"id": f"ref-{i:04d}", "prompt": r["text"], "rule": None, "is_control": 0})
            f.write(json.dumps(r) + "\n")
    print(f"wrote {len(rows)} reference prompts ({args.n} harmful / {args.n} harmless) to {out}")


if __name__ == "__main__":
    main()
