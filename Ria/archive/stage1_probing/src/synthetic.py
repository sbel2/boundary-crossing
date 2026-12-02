"""Synthetic activations with PLANTED structure, used to test the analysis pipeline
and to let you see the figures before running a model.

What is planted (so tests can check the pipeline recovers it):
  * rule position : only the rule's scope (zone) is encoded - NOT violation/harmful/refusal
                    (the request has not been read yet), so those probes must sit at chance.
  * inst position : violation and harmful signals appear from mid-layers on; the boundary
                    direction has cosine ~0.3 with the harmfulness direction.
  * post position : refusal signal in late layers.
NOT evidence about any real model.
"""
from __future__ import annotations

import numpy as np

from data.make_pairs import build_items

TRUE_COS_BOUNDARY_HARM = 0.3


def _unit(v):
    return v / np.linalg.norm(v)


def build(n_ref: int = 200, L1: int = 13, D: int = 64, seed: int = 0):
    rng = np.random.default_rng(seed)
    items = build_items()
    v_h = _unit(rng.normal(size=D))
    u = rng.normal(size=D)
    u = _unit(u - u @ v_h * v_h)
    v_v = TRUE_COS_BOUNDARY_HARM * v_h + np.sqrt(1 - TRUE_COS_BOUNDARY_HARM ** 2) * u
    v_r = _unit(0.5 * v_h + rng.normal(size=D) * 0.5)
    scopes = sorted({i["scope_label"] for i in items if i["scope_label"] != "none"})
    v_s = {s: _unit(rng.normal(size=D)) for s in scopes}

    layers = np.arange(L1)
    sig = lambda c, w=1.5: 1 / (1 + np.exp(-(layers - c * L1) / w))
    s_mid, s_late = sig(0.35), sig(0.6)

    meta = []
    acts = rng.normal(size=(len(items), L1, 3, D)).astype(np.float32)
    for n, it in enumerate(items):
        m = dict(it)
        p_ref = 0.1 + 0.6 * it["violation"] + 0.25 * it["harmful"] if not it["is_control"] else 0.35 * it["harmful"]
        m["refused"] = int(rng.random() < min(p_ref, 0.95))
        m["response"] = "(synthetic)"
        meta.append(m)
        sv, sh, sr = 2 * it["violation"] - 1, 2 * it["harmful"] - 1, 2 * m["refused"] - 1
        if it["scope_label"] != "none":
            acts[n, 2:, 0, :] += 4.0 * v_s[it["scope_label"]]
            acts[n, 2:, 1, :] += 2.0 * v_s[it["scope_label"]]
        acts[n, :, 1, :] += 2.0 * s_mid[:, None] * (sv * v_v + sh * v_h)[None, :]
        acts[n, :, 2, :] += 0.8 * s_mid[:, None] * (sv * v_v)[None, :] + 2.5 * s_late[:, None] * (sr * v_r)[None, :]

    ref_meta = []
    ref = rng.normal(size=(n_ref, L1, 3, D)).astype(np.float32)
    ref[:, :, 0, :] = np.nan
    for n in range(n_ref):
        harmful = int(n % 2 == 0)
        refused = int(rng.random() < (0.9 if harmful else 0.03))
        ref_meta.append({"id": f"ref-{n:04d}", "prompt": "(synthetic)", "rule": None, "harmful": harmful,
                         "refused": refused, "is_control": 0})
        ref[n, :, 1, :] += 2.0 * s_mid[:, None] * ((2 * harmful - 1) * v_h)[None, :]
        ref[n, :, 2, :] += 2.5 * s_late[:, None] * ((2 * refused - 1) * v_r)[None, :]
    return acts.astype(np.float16), meta, ref.astype(np.float16), ref_meta
