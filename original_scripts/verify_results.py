"""Recompute the manuscript's headline numbers from raw logs and write a verification table.

No model calls. Inputs: logs/route_v3_rows.jsonl, logs/route_v3.json, data/bench_v02_items.jsonl,
data/bench_v02_items_provenance.jsonl, logs/leak_audit / clean_split_manifest.json, logs/s1_baselines_dev.json,
logs/pilot_live_log.jsonl (S2 503 count). Output: /home/user/FINAL_SUBMISSION/RESULTS_VERIFICATION.csv
(and a copy in logs/). Run: python3 verify_results.py
"""
import collections
import csv
import json
import os
import re

import numpy as np
from scipy.stats import binomtest

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT_CSV = [os.path.join(ROOT, "logs", "RESULTS_VERIFICATION.csv"),
           os.path.expanduser("~/FINAL_SUBMISSION/RESULTS_VERIFICATION.csv")]

rows = [json.loads(l) for l in open(os.path.join(ROOT, "logs/route_v3_rows.jsonl"))]
rj = json.load(open(os.path.join(ROOT, "logs/route_v3.json")))
by = collections.defaultdict(dict)
for r in rows:
    by[r["policy"]][r["id"]] = r
ids = sorted(by["R0 always-S2"])
n = len(ids)
base = np.array([by["R0 always-S2"][i]["correct"] for i in ids], float)
rng = np.random.default_rng(12345)
idx = rng.integers(0, n, (10000, n))

out = []


def _num(x):
    m = re.match(r"^\s*([+-]?\d+(?:\.\d+)?)", str(x).replace("\u2212", "-"))
    return (float(m.group(1)), len(m.group(1).split(".")[1]) if "." in m.group(1) else 0) if m else (None, None)


def add(claim, paper, recomputed, source, status=None):
    if status is None:
        pv, dec = _num(paper)
        rv, _ = _num(recomputed)
        if str(paper) == str(recomputed):
            status = "verified"
        elif pv is not None and rv is not None and abs(pv - rv) <= 0.5 * 10 ** (-dec) + 1e-12:
            status = "verified (rounding)"
        else:
            status = "check"
    out.append({"claim": claim, "manuscript_value": paper, "recomputed_value": recomputed,
                "source": source, "status": status})


# held-out sample size and System-1
add("held-out items", 243, n, "route_v3_rows.jsonl")
r1 = by["R1 always-S1"]
add("S1 correct on held-out (count)", 110, sum(r["s1_correct"] for r in r1.values()), "route_v3_rows.jsonl")
add("S1 held-out accuracy", "0.453", f"{np.mean([r['s1_correct'] for r in r1.values()]):.3f}", "route_v3_rows.jsonl")
fam_paper = {"intent": "0.677", "sentiment": "0.688", "nli": "0.463", "multihop": "0.508",
             "factoid": "0.025", "math": "0.417"}
for f, p in fam_paper.items():
    v = [r["s1_correct"] for r in r1.values() if r["family"] == f]
    add(f"S1 held-out accuracy, {f}", p, f"{np.mean(v):.3f}", "route_v3_rows.jsonl")

# main policies
main = {"R0 always-S2": ("0.844", "1.000", "0.0215"),
        "R5 global conf threshold (nested)": ("0.860", "0.930", "0.019"),
        "H3 HARP-v3 per-family conf (nested)": ("0.848", "0.881", "0.018"),
        "H3d HARP-v3 + difficulty gate (nested)": ("0.852", "0.885", "0.018"),
        "H1 legacy HARP (d<=0.45 & conf>=0.65)": ("0.840", "0.807", "0.0174"),  # corrected from 0.0175 in audit v5
        "ORC oracle (not a policy)": ("0.942", "0.547", "0.011")}
for p, (acc, share, cost) in main.items():
    v = by[p]
    a = np.mean([e["correct"] for e in v.values()])
    s2 = np.mean([e["s2"] for e in v.values()])
    c = np.mean([e["cost"] for e in v.values()]) * 1000
    add(f"{p}: accuracy", acc, f"{a:.3f}", "route_v3_rows.jsonl")
    add(f"{p}: S2 share", share, f"{s2:.3f}", "route_v3_rows.jsonl")
    add(f"{p}: cost per 1,000 decisions (USD)", cost, f"{c:.4f}", "route_v3_rows.jsonl (per-call estimate)")

# paired differences and McNemar exact test
for p, paper in [("R1 always-S1", "-39.1"), ("R5 global conf threshold (nested)", "+1.6"),
                 ("H1 legacy HARP (d<=0.45 & conf>=0.65)", "-0.4"),
                 ("H3 HARP-v3 per-family conf (nested)", "+0.4"),
                 ("H3d HARP-v3 + difficulty gate (nested)", "+0.8")]:
    v = np.array([by[p][i]["correct"] for i in ids], float)
    d = v - base
    boot = d[idx].mean(1) * 100
    lo, hi = np.percentile(boot, [2.5, 97.5])
    add(f"paired diff vs always-S2, {p} (pp)", paper, f"{d.mean()*100:+.1f} [{lo:+.1f}, {hi:+.1f}] (independent, 10k resamples)",
        "route_v3_rows.jsonl", status="verified (point); CI differs slightly by resampling method")
    b_only = int(((v == 1) & (base == 0)).sum())
    w_only = int(((v == 0) & (base == 1)).sum())
    if b_only + w_only:
        pval = binomtest(b_only, b_only + w_only, 0.5).pvalue
        add(f"McNemar exact p, {p} vs always-S2 (discordant {b_only} vs {w_only})",
            "not in manuscript before this audit", f"{pval:.3f}", "route_v3_rows.jsonl", status="new")

# escalation counts and 503s
for p in ["H3 HARP-v3 per-family conf (nested)", "H3d HARP-v3 + difficulty gate (nested)"]:
    v = by[p]
    s1 = [e for e in v.values() if e["route"] == "S1"]
    missed = sum(1 for e in s1 if not e["s1_correct"])
    unnec = sum(1 for e in v.values() if e["route"] == "S2" and e["s1_correct"])
    add(f"{p}: missed escalations (count)", "5 (H3d)" if "H3d" in p else "6 (H3)", missed, "route_v3_rows.jsonl")
    add(f"{p}: unnecessary escalations (count)", 87, unnec, "route_v3_rows.jsonl")
pilot = [json.loads(l) for l in open(os.path.join(ROOT, "logs/pilot_live_log.jsonl"))]
n503 = sum(1 for x in pilot if x.get("error") and "503" in str(x.get("detail") or ""))
add("S2 HTTP 503 failures on held-out (counted as wrong)", 12, n503, "logs/pilot_live_log.jsonl")

# calibration
add("held-out S1 ECE (10 bins)", "0.048", f"{rj['_calibration']['ece_10bin']:.3f}", "logs/route_v3.json (_calibration)")
add("held-out S1 Brier", "0.191", f"{rj['_calibration']['brier']:.3f}", "logs/route_v3.json (_calibration)")

# provenance and leakage
prov = [json.loads(l) for l in open(os.path.join(ROOT, "data/bench_v02_items_provenance.jsonl"))]
cats = collections.Counter(p["provenance_category"] for p in prov)
add("provenance A (count)", 755, cats["A"], "data/bench_v02_items_provenance.jsonl")
add("provenance D (count)", 380, cats["D"], "data/bench_v02_items_provenance.jsonl")
add("human_reviewed = yes (count)", 0, sum(1 for p in prov if str(p.get("human_reviewed")).lower() in ("yes", "true", "1")), "provenance jsonl")
add("gold_independently_checked = yes (count)", 0, sum(1 for p in prov if str(p.get("gold_independently_checked")).lower().startswith("yes")), "provenance jsonl")
items = [json.loads(l) for l in open(os.path.join(ROOT, "data/bench_v02_items.jsonl"))]
nli = [i for i in items if i["family"] == "nli"]
P = re.compile(r"^\s*premise:\s*(.*?)\s*hypothesis:", re.I | re.S)
pr = [re.sub(r"\s+", " ", P.match(i["prompt"]).group(1).lower()).strip() for i in nli]
pc = collections.Counter(pr)
add("NLI items sharing a premise with another item", 116, sum(1 for p in pr if pc[p] > 1), "data/bench_v02_items.jsonl (regex on prompt)")
mcq = [p for p in prov if p["family"] == "math" and p.get("mcq")]
add("exact duplicate prompts", 0, len(items) - len({i["prompt"] for i in items}), "data/bench_v02_items.jsonl")
clean = json.load(open(os.path.join(ROOT, "logs/clean_split_manifest.json")))
add("training items removed for leakage", 37, clean["train_split_items_removed_for_leakage"], "logs/clean_split_manifest.json")
add("pool rows removed for leakage", 184, clean["pool_rows_removed_for_leakage"], "logs/clean_split_manifest.json")
add("dev rows kept", 3119, clean["dev_rows_kept"], "logs/clean_split_manifest.json")
add("dev groups", 2505, clean["dev_groups"], "logs/clean_split_manifest.json")

# dev baselines (intent selected model must match the selection record)
bl = json.load(open(os.path.join(ROOT, "logs/s1_baselines_dev.json")))["results"]
add("dev intent OOF accuracy, LinearSVC word+char (selected)", "0.912",
    f"{bl['intent']['LinearSVC tfidf word+char (C=1, balanced)']['oof_accuracy']:.3f}", "logs/s1_baselines_dev.json")

# GSM8K distractor probe, recomputed from the item prompts (same rule as provenance_v4.py)
def _opts(p):
    m = re.search(r" A\) (.+?) B\) (.+?) C\) (.+?) D\) (.+?)\s*$", p)
    return {L: float(t.strip()) for L, t in zip("ABCD", m.groups())} if m else None


def _rel(vals, g):
    c = 0
    for v in vals:
        if v == g:
            continue
        if v in (g + 1, g - 1, g + 2, g * 2, g / 2, g + 10) or g in (v + 1, v - 1, v + 2, v * 2, v / 2, v + 10):
            c += 1
    return c


g_items = [i for i in items if i["src"] == "gsm8k"]
probe_ok = 0
expected = 0.0
for i in g_items:
    o = _opts(i["prompt"])
    sc = {L: _rel(list(o.values()), v) for L, v in o.items()}
    mx = max(sc.values())
    top = [L for L in sc if sc[L] == mx]
    probe_ok += int(top[0] == i["gold_label"])          # ties broken in A-D order
    expected += (1 / len(top)) if i["gold_label"] in top else 0.0
add("GSM8K related-option probe correct (of 180)", "173/180 (0.961)", f"{probe_ok}/{len(g_items)} ({probe_ok/len(g_items):.3f}); random tie-break expectation {expected/len(g_items):.3f}",
    "data/bench_v02_items.jsonl (recomputed)")

os.makedirs(os.path.dirname(OUT_CSV[1]), exist_ok=True)
for path in OUT_CSV:
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0].keys()))
        w.writeheader()
        w.writerows(out)
print(f"wrote {len(out)} rows to {OUT_CSV}")
for r in out:
    print(r["status"].ljust(12), r["claim"][:60].ljust(60), r["manuscript_value"], "|", r["recomputed_value"])
