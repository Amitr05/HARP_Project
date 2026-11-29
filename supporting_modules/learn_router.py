"""Learned difficulty model (R4): logistic regression on content parameters,
trained on pass-A outcomes ('hard' = frontier beats the typed mechanism on this row).
Pure-python gradient descent; deterministic; no sklearn dependency.
"""
import math
import random

FAMILIES = ["intent", "sentiment", "nli", "factoid", "multihop", "math"]


def feats(item, contract_type=None):
    f = [1.0,
         item.hops / 4.0,
         1.0 if item.ambiguity == "high" else 0.0,
         1.0 if item.knowledge == "external" else 0.0,
         min(1.0, item.prompt_tokens() / 200.0)]
    f += [1.0 if item.family == fam else 0.0 for fam in FAMILIES]
    if contract_type is not None:
        f += [1.0 if contract_type == "free_form" else 0.0,
              1.0 if contract_type == "label_rationale" else 0.0]
    return f


def _sigmoid(z):
    z = max(-30, min(30, z))
    return 1.0 / (1.0 + math.exp(-z))


def fit_logreg(X, y, lr=0.5, epochs=300, l2=1e-3):
    w = [0.0] * len(X[0])
    for _ in range(epochs):
        gw = [0.0] * len(w)
        for xi, yi in zip(X, y):
            p = _sigmoid(sum(wj * xj for wj, xj in zip(w, xi)))
            err = p - yi
            for j, xj in enumerate(xi):
                gw[j] += err * xj
        n = len(X)
        for j in range(len(w)):
            w[j] -= lr * (gw[j] / n + l2 * w[j])
    return w


def predict_prob(w, x):
    return _sigmoid(sum(wj * xj for wj, xj in zip(w, x)))


def train_difficulty_model(items_by_id, rows_a, s1_name, s2_name):
    """Labels: 1 if the frontier mechanism beat the typed one on this (item, contract)."""
    q1 = {(r.item_id, r.contract_type): r.quality for r in rows_a
          if r.mechanism == s1_name and r.admissible}
    q2 = {(r.item_id, r.contract_type): r.quality for r in rows_a if r.mechanism == s2_name}
    X, y = [], []
    for (iid, ctype), v1 in q1.items():
        if (iid, ctype) not in q2:
            continue
        item = items_by_id[iid]
        X.append(feats(item, ctype))
        y.append(1.0 if q2[(iid, ctype)] > v1 else 0.0)
    if not X or len(set(y)) < 2:
        return None
    w = fit_logreg(X, y)
    return w
