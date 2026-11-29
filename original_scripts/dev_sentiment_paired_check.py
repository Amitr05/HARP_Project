"""Dev-only paired comparison of the two sentiment models (added in the discrepancy-resolution pass).

Purpose: quantify the out-of-fold difference between the SELECTED sentiment model (NB-count, from
s1_v3.CANDIDATES) and the NB word-counts baseline reported in logs/s1_baselines_dev.md, which is NOT
in the selection grid. This script does not change any selection and reads no held-out (test) data.

Same rows and folds as s1_v3.select_family / s1_baselines_dev.py:
  rows   = s1_v3._dev_rows("sentiment")            (336 dev rows)
  folds  = GroupKFold(5) on CP.group_key(prompt, family)

Outputs (new files; no existing file is overwritten):
  logs/dev_sentiment_paired_check.json
  logs/dev_sentiment_paired_check.md
Run: python3 dev_sentiment_paired_check.py
"""
import json

import numpy as np
from scipy.stats import binomtest
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.metrics import accuracy_score, f1_score
from sklearn.model_selection import GroupKFold
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import make_pipeline

import clean_protocol as CP
import s1_v3

B = 10000
SEED = 0
MODELS = {
    "NB-count (selected; in selection grid)": lambda: s1_v3.CANDIDATES["NB-count"](),
    "NB word-counts (baseline; outside grid)": lambda: make_pipeline(
        CountVectorizer(ngram_range=(1, 1)), MultinomialNB(alpha=0.5)),
}


def main():
    rows = s1_v3._dev_rows("sentiment")
    groups = np.array([CP.group_key(r["prompt"], r["family"]) for r in rows])
    X = np.array([r["prompt"] for r in rows], dtype=object)
    y = np.array([str(r["gold_label"]) for r in rows], dtype=object)
    oof = {k: np.empty(len(y), dtype=object) for k in MODELS}
    for tr, te in GroupKFold(n_splits=5).split(X, y, groups):
        for k, mk in MODELS.items():
            oof[k][te] = mk().fit(X[tr], y[tr]).predict(X[te])

    names = list(MODELS)
    a, b = names[0], names[1]
    corr = {k: (oof[k] == y).astype(int) for k in names}
    n = len(y)
    summary = {}
    for k in names:
        summary[k] = {"n": n,
                      "oof_accuracy": round(float(accuracy_score(y, oof[k])), 4),
                      "oof_macro_f1": round(float(f1_score(y, oof[k], average="macro")), 4)}

    # paired bootstrap over dev rows (difference = word-counts minus selected)
    rng = np.random.default_rng(SEED)
    d_acc, d_f1 = [], []
    for _ in range(B):
        idx = rng.integers(0, n, n)
        d_acc.append(corr[b][idx].mean() - corr[a][idx].mean())
        d_f1.append(f1_score(y[idx], oof[b][idx], average="macro")
                    - f1_score(y[idx], oof[a][idx], average="macro"))
    d_acc, d_f1 = np.array(d_acc), np.array(d_f1)
    obs_acc = corr[b].mean() - corr[a].mean()
    obs_f1 = summary[b]["oof_macro_f1"] - summary[a]["oof_macro_f1"]

    # exact McNemar on discordant rows
    n_b_only = int(((corr[b] == 1) & (corr[a] == 0)).sum())
    n_a_only = int(((corr[a] == 1) & (corr[b] == 0)).sum())
    p_mcnemar = float(binomtest(n_b_only, n_b_only + n_a_only, 0.5).pvalue) if n_b_only + n_a_only else 1.0

    out = {
        "status": "measured; dev-only exploratory post-hoc comparison; selection NOT changed; no test data read",
        "folds": "GroupKFold(5) on CP.group_key, identical to s1_v3.select_family",
        "models": summary,
        "difference_word_counts_minus_selected": {
            "accuracy": round(float(obs_acc), 4),
            "accuracy_ci95_paired_bootstrap": [round(float(np.percentile(d_acc, 2.5)), 4),
                                               round(float(np.percentile(d_acc, 97.5)), 4)],
            "macro_f1": round(float(obs_f1), 4),
            "macro_f1_ci95_paired_bootstrap": [round(float(np.percentile(d_f1, 2.5)), 4),
                                               round(float(np.percentile(d_f1, 97.5)), 4)],
            "bootstrap_resamples": B, "seed": SEED,
            "share_of_resamples_with_word_counts_ahead_macroF1": round(float((d_f1 > 0).mean()), 4),
        },
        "discordant_rows": {"word_counts_only_correct": n_b_only, "selected_only_correct": n_a_only,
                            "exact_mcnemar_p": round(p_mcnemar, 4)},
    }
    json.dump(out, open("logs/dev_sentiment_paired_check.json", "w"), indent=2)
    d = out["difference_word_counts_minus_selected"]
    lines = [
        "# Dev-only paired check: sentiment NB-count (selected) vs NB word-counts (baseline)", "",
        "Measured, dev only (336 rows, grouped 5-fold OOF, identical folds to the selection). "
        "No test data read. Selection unchanged. Exploratory post-hoc comparison.", "",
        "| model | OOF accuracy | OOF macro-F1 |", "|---|---:|---:|",
    ]
    for k in names:
        lines.append(f"| {k} | {summary[k]['oof_accuracy']:.4f} | {summary[k]['oof_macro_f1']:.4f} |")
    lines += ["",
              f"Difference (word-counts minus selected): accuracy {d['accuracy']:+.4f} "
              f"(95% paired bootstrap {d['accuracy_ci95_paired_bootstrap'][0]:+.4f} to "
              f"{d['accuracy_ci95_paired_bootstrap'][1]:+.4f}); macro-F1 {d['macro_f1']:+.4f} "
              f"(95% {d['macro_f1_ci95_paired_bootstrap'][0]:+.4f} to {d['macro_f1_ci95_paired_bootstrap'][1]:+.4f}).",
              f"Word-counts is ahead on macro-F1 in {100*d['share_of_resamples_with_word_counts_ahead_macroF1']:.1f}% of "
              f"{B} resamples.",
              f"Discordant rows: word-counts only correct {n_b_only}, selected only correct {n_a_only}; "
              f"exact McNemar p = {p_mcnemar:.4f}.", ""]
    open("logs/dev_sentiment_paired_check.md", "w").write("\n".join(lines))
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
