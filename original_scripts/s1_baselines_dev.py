"""Dev-only System-1 baseline check (no held-out data, no model calls).

Compares, per multiclass family (intent, sentiment, NLI, multi-hop), the
baselines named in the audit: majority class, multinomial NB, logistic
regression, linear SVM, each on word-only, char-only and word+char TF-IDF.

Folds are the same grouped five-fold split used by s1_v3.select_family
(GroupKFold on CP.group_key). The held-out test split is never read.
Outputs: logs/s1_baselines_dev.md and logs/s1_baselines_dev.json.
Run: python3 s1_baselines_dev.py
"""
import json
import time

import numpy as np
from sklearn.dummy import DummyClassifier
from sklearn.feature_extraction.text import CountVectorizer, TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score
from sklearn.model_selection import GroupKFold
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import make_pipeline, make_union
from sklearn.svm import LinearSVC

import clean_protocol as CP
import s1_v3

FAMS = ["intent", "sentiment", "nli", "multihop"]


def feats(kind):
    word = lambda: TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True, min_df=1)
    char = lambda: TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 5), sublinear_tf=True, min_df=2)
    if kind == "word":
        return word()
    if kind == "char":
        return char()
    return make_union(word(), char())


MODELS = {
    "majority (most frequent class)": lambda: make_pipeline(CountVectorizer(), DummyClassifier(strategy="most_frequent")),
    "NB word-counts": lambda: make_pipeline(CountVectorizer(ngram_range=(1, 1)), MultinomialNB(alpha=0.5)),
    "NB word+char counts (as in S1 selection)": lambda: s1_v3.CANDIDATES["NB-count"](),
}
for kind in ["word", "char", "word+char"]:
    MODELS[f"LR tfidf {kind} (C=3, balanced)"] = (
        lambda k=kind: make_pipeline(feats(k), LogisticRegression(C=3, max_iter=3000, class_weight="balanced")))
    MODELS[f"LinearSVC tfidf {kind} (C=1, balanced)"] = (
        lambda k=kind: make_pipeline(feats(k), LinearSVC(C=1.0, class_weight="balanced")))


def run_family(fam):
    rows = s1_v3._dev_rows(fam)
    groups = np.array([CP.group_key(r["prompt"], r["family"]) for r in rows])
    X = np.array([r["prompt"] for r in rows], dtype=object)
    y = np.array([str(r["gold_label"]) for r in rows], dtype=object)
    out = {}
    for name, mk in MODELS.items():
        pred = np.empty(len(y), dtype=object)
        lat = []
        for tr, te in GroupKFold(n_splits=5).split(X, y, groups):
            m = mk().fit(X[tr], y[tr])
            t0 = time.perf_counter()
            pred[te] = m.predict(X[te])
            lat.append((time.perf_counter() - t0) * 1000 / len(te))
        out[name] = {
            "n": int(len(y)),
            "oof_accuracy": round(float(accuracy_score(y, pred)), 4),
            "oof_macro_f1": round(float(f1_score(y, pred, average="macro")), 4),
            "predict_ms_per_item_median_fold": round(float(np.median(lat)), 4),
        }
    return out, len(rows), len(set(groups))


def main():
    res, meta = {}, {}
    for fam in FAMS:
        res[fam], n, g = run_family(fam)
        meta[fam] = {"dev_rows": n, "groups": g}
        print(fam, n, g, flush=True)
    json.dump({"meta": meta, "results": res}, open("logs/s1_baselines_dev.json", "w"), indent=2)
    lines = ["# System-1 baselines, dev only (grouped 5-fold CV; held-out not used)", "",
             "Same folds as `s1_v3.select_family`. Macro-F1 is over the observed classes. "
             "Latency is the median per-item predict time per fold (local, this sandbox).", ""]
    for fam in FAMS:
        lines += [f"## {fam} (dev rows {meta[fam]['dev_rows']}, groups {meta[fam]['groups']})", "",
                  "| model | OOF accuracy | OOF macro-F1 | predict ms/item |", "|---|---:|---:|---:|"]
        for name, v in res[fam].items():
            lines.append(f"| {name} | {v['oof_accuracy']:.3f} | {v['oof_macro_f1']:.3f} | "
                         f"{v['predict_ms_per_item_median_fold']:.4f} |")
        lines.append("")
    lines += ["Calibration (ECE, Brier per family and provenance) for the selected models is in "
              "`logs/route_v3.json` (`_calibration`) and `logs/v4_csv/`; this script does not "
              "re-measure calibration."]
    open("logs/s1_baselines_dev.md", "w").write("\n".join(lines) + "\n")
    print("wrote logs/s1_baselines_dev.md")


if __name__ == "__main__":
    main()
