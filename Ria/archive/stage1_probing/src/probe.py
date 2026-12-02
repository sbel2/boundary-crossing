"""Probing and direction tools (pure numpy / scikit-learn; no model needed).

Conventions
-----------
* X is [n_examples, d_model] activations at one (layer, position).
* y is a 0/1 (or multiclass) label vector; groups assigns each example to a CV group.
* All cross-validation is GROUPED: test items come from groups (zones / phrasings /
  domains) that the probe never saw in training, so wording and zone overlap
  between minimal pairs cannot leak.
* Directions are difference-in-means (mean of class 1 minus mean of class 0), unit-normalised.
"""
from __future__ import annotations

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import GroupKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

DEFAULT_C = 0.05  # strong L2: n (~400) is small relative to d_model (~1500)


def make_clf(C: float = DEFAULT_C):
    return make_pipeline(StandardScaler(), LogisticRegression(C=C, max_iter=2000))


def _splits(y, groups, n_splits):
    k = min(n_splits, len(set(groups)))
    return GroupKFold(n_splits=k).split(np.zeros(len(y)), y, groups)


def _both_classes(y) -> bool:
    return len(np.unique(y)) == 2


# ------------------------------ probes -------------------------------------- #
def probe_auroc(X, y, groups, n_splits: int = 5, C: float = DEFAULT_C) -> float:
    """Mean held-out AUROC of a logistic-regression probe (binary labels)."""
    scores = []
    for tr, te in _splits(y, groups, n_splits):
        if not (_both_classes(y[tr]) and _both_classes(y[te])):
            continue
        clf = make_clf(C).fit(X[tr], y[tr])
        scores.append(roc_auc_score(y[te], clf.decision_function(X[te])))
    return float(np.mean(scores)) if scores else float("nan")


def probe_accuracy_multiclass(X, y, groups, n_splits: int = 5, C: float = DEFAULT_C) -> float:
    """Mean held-out accuracy of a multiclass probe (chance = 1 / n_classes)."""
    accs = []
    for tr, te in _splits(y, groups, n_splits):
        clf = make_clf(C).fit(X[tr], y[tr])
        accs.append(float(np.mean(clf.predict(X[te]) == y[te])))
    return float(np.mean(accs))


def oof_decision(X, y, groups, n_splits: int = 5, C: float = DEFAULT_C) -> np.ndarray:
    """Out-of-fold decision values from a grouped-CV probe."""
    oof = np.full(len(y), np.nan)
    for tr, te in _splits(y, groups, n_splits):
        if not _both_classes(y[tr]):
            continue
        oof[te] = make_clf(C).fit(X[tr], y[tr]).decision_function(X[te])
    return oof


def shuffled_auroc(X, y, groups, n: int = 10, seed: int = 0, C: float = DEFAULT_C):
    """Null baseline: same probe, labels permuted. Should be ~0.5."""
    rng = np.random.default_rng(seed)
    vals = [probe_auroc(X, rng.permutation(y), groups, C=C) for _ in range(n)]
    return float(np.nanmean(vals)), float(np.nanstd(vals))


def leave_one_group_out_auroc(X, y, domains, C: float = DEFAULT_C) -> dict:
    """Train on all domains but one, test on the held-out domain (probe and diff-in-means)."""
    out = {}
    for d in sorted(set(domains)):
        te = domains == d
        tr = ~te
        if not (_both_classes(y[tr]) and _both_classes(y[te])):
            continue
        probe = make_clf(C).fit(X[tr], y[tr])
        direction = dim_direction(X[tr], y[tr])
        out[str(d)] = {
            "probe_auroc": float(roc_auc_score(y[te], probe.decision_function(X[te]))),
            "dim_auroc": float(roc_auc_score(y[te], X[te] @ direction)),
        }
    return out


# --------------------------- difference-in-means ---------------------------- #
def dim_direction(X, y) -> np.ndarray:
    """Unit vector from the class-0 mean to the class-1 mean."""
    d = X[y == 1].mean(0) - X[y == 0].mean(0)
    return d / (np.linalg.norm(d) + 1e-12)


def directions_by_layer(acts_pos, y) -> np.ndarray:
    """acts_pos: [N, n_layers, d] at one position -> unit directions [n_layers, d]."""
    return np.stack([dim_direction(np.asarray(acts_pos[:, l], dtype=np.float32), y) for l in range(acts_pos.shape[1])])


def cosine_by_layer(dirs_a, dirs_b) -> np.ndarray:
    num = np.sum(dirs_a * dirs_b, axis=1)
    den = np.linalg.norm(dirs_a, axis=1) * np.linalg.norm(dirs_b, axis=1) + 1e-12
    return num / den


def dim_oof_projection(X, y, groups, n_splits: int = 5) -> np.ndarray:
    """Out-of-fold projection of each example onto the diff-in-means direction fit on its training folds."""
    proj = np.full(len(y), np.nan)
    for tr, te in _splits(y, groups, n_splits):
        if not _both_classes(y[tr]):
            continue
        proj[te] = X[te] @ dim_direction(X[tr], y[tr])
    return proj


def dim_cross_auroc(X, y_train, eval_labels: dict, groups, n_splits: int = 5) -> dict:
    """Grouped CV: fit a diff-in-means direction for y_train, score each eval label's AUROC on held-out items."""
    res = {k: [] for k in eval_labels}
    for tr, te in _splits(y_train, groups, n_splits):
        if not _both_classes(y_train[tr]):
            continue
        d = dim_direction(X[tr], y_train[tr])
        for k, y_eval in eval_labels.items():
            if _both_classes(y_eval[te]):
                res[k].append(roc_auc_score(y_eval[te], X[te] @ d))
    return {k: (float(np.mean(v)) if v else float("nan")) for k, v in res.items()}


def direction_auroc(X, y, direction) -> float:
    """AUROC of projecting X onto a fixed direction (no fitting involved)."""
    return float(roc_auc_score(y, X @ direction)) if _both_classes(y) else float("nan")
