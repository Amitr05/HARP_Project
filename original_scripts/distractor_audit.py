"""Diagnostic: option-level frequency heuristics on dev MCQ items (no model, no held-out data).
Shows the benchmark artefact that makes learned MCQ matchers near or below chance."""
import os, collections
import clean_protocol as CP
import s1_v3 as S
HERE = os.path.dirname(os.path.abspath(__file__))
held, dev, pool, _ = CP.build()
out = ["# Distractor audit (dev MCQ rows, heuristics, no model)", "",
       "Heuristics pick one option per item with no learning. Chance is 0.25 for four options.", "",
       "| family | n | longest option | most-frequent option text | least-frequent option text | stem-word overlap |",
       "|---|---|---|---|---|---|"]
for fam in ["factoid", "math"]:
    rows = [d for d in dev if d["family"] == fam]
    freq = collections.Counter(t for d in rows for _, t in S.parse_options(d["prompt"]))
    def acc(fn):
        return sum(fn(d) == d["gold_label"] for d in rows) / len(rows)
    longest = lambda d: max(S.parse_options(d["prompt"]), key=lambda lt: len(lt[1]))[0]
    most = lambda d: max(S.parse_options(d["prompt"]), key=lambda lt: freq[lt[1]])[0]
    least = lambda d: min(S.parse_options(d["prompt"]), key=lambda lt: freq[lt[1]])[0]
    import re
    def ov(d):
        st = set(re.findall(r"\w+", S.stem_of(d["prompt"]).lower()))
        return max(S.parse_options(d["prompt"]), key=lambda lt: len(st & set(re.findall(r"\w+", lt[1].lower()))))[0]
    out.append(f"| {fam} | {len(rows)} | {acc(longest):.3f} | {acc(most):.3f} | {acc(least):.3f} | {acc(ov):.3f} |")
open(os.path.join(HERE, "logs", "distractor_audit.md"), "w").write("\n".join(out) + "\n")
print("\n".join(out))
