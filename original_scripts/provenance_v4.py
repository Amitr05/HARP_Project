"""Prompt provenance + benchmark-quality audit (v4). No model calls. Writes:
  data/bench_v02_items_provenance.jsonl   (original items + provenance fields; originals untouched)
  logs/provenance_audit.md, logs/provenance_audit.json

Provenance categories (task spec):
  A  original public dataset item (text unchanged, programmatic formatting only)
  B  human-written prompt        (none in v0.2)
  C  AI-generated prompt         (none in v0.2)
  D  transformed public item     (public text plus programmatically synthesised answer options)
  E  adversarial / edge case     (none in v0.2)
  unknown                        (recorded when not determinable)
"""
import collections, json, os, re, statistics
HERE = os.path.dirname(os.path.abspath(__file__))
ITEMS = os.path.join(HERE, "data", "bench_v02_items.jsonl")
OUT = os.path.join(HERE, "data", "bench_v02_items_provenance.jsonl")
MD = os.path.join(HERE, "logs", "provenance_audit.md")
JS = os.path.join(HERE, "logs", "provenance_audit.json")
MCQ = re.compile(r" A\) .* B\) .* C\) .* D\) ")
norm = lambda s: re.sub(r"\W+", " ", s.lower()).strip()
PREM = re.compile(r"^\s*premise:\s*(.*?)\s*hypothesis:", re.I | re.S)

SRC_INFO = {
    "banking77": ("A", "Banking77 (mteb/banking77)", "none (original text)", "dataset annotators"),
    "clinc150": ("A", "CLINC150 (clinc/oos-eval)", "none (original text)", "dataset annotators"),
    "sst2": ("A", "SST-2 (stanfordnlp/sst2)", "none (original phrase)", "dataset annotators"),
    "snli": ("A", "SNLI (stanfordnlp/snli)", "premise/hypothesis concatenated with a fixed template", "dataset annotators"),
    "strategyqa": ("A", "StrategyQA (ChilleD)", "question with fixed 'Answer yes or no.' suffix", "dataset annotators"),
    "boolq": ("A", "BoolQ (google/boolq)", "none (question as given)", "dataset annotators"),
    "triviaqa": ("D", "TriviaQA rc (mandarjoshi)", "4-way MCQ: distractors = answers to other TriviaQA questions, sampled at random", "dataset annotators"),
    "gsm8k": ("D", "GSM8K (openai/gsm8k)", "4-way MCQ: distractors = arithmetic perturbations of the gold answer", "dataset annotators (GSM8K final answer)"),
}


def main():
    rows = [json.loads(l) for l in open(ITEMS)]
    out = []
    for r in rows:
        src = r["src"]
        cat, sdesc, transf, goldsrc = SRC_INFO.get(src, ("unknown", src, "unknown", "unknown"))
        out.append(dict(r, provenance_category=cat, source_dataset=sdesc, transformation=transf,
                        prompt_generation="none (public text)" if cat == "A" else
                        "programmatic option synthesis (no AI, no human)",
                        human_reviewed="no", gold_source=goldsrc,
                        gold_independently_checked="no (dataset gold; not re-annotated)",
                        mcq=bool(MCQ.search(r["prompt"]))))
    # duplicate / template groups
    seen = collections.defaultdict(list)
    for r in out:
        seen[norm(r["prompt"])].append(r["id"])
    for r in out:
        r["dup_group_size"] = len(seen[norm(r["prompt"])])
    # NLI premise groups
    prem = collections.Counter()
    for r in out:
        m = PREM.match(r["prompt"])
        if m:
            prem[norm(m.group(1))] += 1
            r["premise_group_size"] = None
    for r in out:
        m = PREM.match(r["prompt"])
        if m:
            r["premise_group_size"] = prem[norm(m.group(1))]
    with open(OUT, "w") as f:
        for r in out:
            f.write(json.dumps(r) + "\n")

    A = collections.Counter(r["provenance_category"] for r in out)
    n = len(out)
    per_fam = collections.Counter((r["family"], r["provenance_category"]) for r in out)
    per_src = collections.Counter((r["src"], r["family"]) for r in out)
    # exact duplicates
    dup_items = sum(1 for r in out if r["dup_group_size"] > 1)
    # stem template concentration for MCQ (stem before ' A) ')
    stems = collections.Counter(norm(r["prompt"].split(" A) ")[0]) for r in out if r["mcq"])
    # premise repetition for NLI
    nli = [r for r in out if r["family"] == "nli"]
    nli_rep = sum(1 for r in nli if (r.get("premise_group_size") or 1) > 1)
    # gold-label balance
    label_bal = {fam: collections.Counter(str(r["gold_label"]) for r in out if r["family"] == fam).most_common(6)
                 for fam in ["intent", "sentiment", "nli", "multihop", "factoid", "math"]}
    # hops by family (metadata provenance check)
    hops = {fam: dict(collections.Counter(r["hops"] for r in out if r["family"] == fam))
            for fam in ["intent", "sentiment", "nli", "multihop", "factoid", "math"]}
    # MCQ artefact probe: option most 'related' to the others (gsm8k: gold is the base of the perturbations)
    def gsm_related(opts_vals, g):
        rel = 0
        for v in opts_vals:
            if v == g: continue
            if v in (g + 1, g - 1, g + 2, g * 2, g / 2, g + 10) or g in (v + 1, v - 1, v + 2, v * 2, v / 2, v + 10):
                rel += 1
        return rel
    probe_ok = probe_n = 0
    for r in out:
        if r["src"] != "gsm8k":
            continue
        opts = re.findall(r"([A-D]) \) ([^A-D]+?)(?= [A-D] \) |$)", r["prompt"].split(" A) ")[-1] and " A) " + r["prompt"].split(" A) ", 1)[1] if False else r["prompt"])
        vals = {}
        m = re.search(r" A\) (.+?) B\) (.+?) C\) (.+?) D\) (.+?)$", r["prompt"])
        if not m: continue
        for L, t in zip("ABCD", m.groups()):
            try: vals[L] = float(t.strip())
            except ValueError: pass
        if len(vals) != 4: continue
        probe_n += 1
        best = max(vals, key=lambda L: gsm_related(list(vals.values()), vals[L]))
        probe_ok += int(best == r["gold_label"])
    audit = {
        "items": n, "by_category": dict(A), "by_category_pct": {k: round(100 * v / n, 1) for k, v in A.items()},
        "by_family_and_category": {f"{k[0]}|{k[1]}": v for k, v in per_fam.items()},
        "by_source_family": {f"{k[0]}|{k[1]}": v for k, v in per_src.items()},
        "exact_duplicate_prompts_items_in_groups_gt1": dup_items,
        "nli_items_sharing_premise": nli_rep, "nli_items": len(nli),
        "mcq_stem_templates_distinct": len(stems), "mcq_items": sum(stems.values()),
        "mcq_top_stems": stems.most_common(3),
        "gold_label_top_counts": label_bal, "hops_by_family": hops,
        "gsm8k_distractor_probe": {"n": probe_n, "accuracy_most_related_option": round(probe_ok / max(1, probe_n), 3),
                                   "chance": 0.25},
        "gold_text_templates": collections.Counter(
            re.sub(r"[a-z_]+", "X", r.get("gold_text", ""))[:40] for r in out).most_common(3),
        "human_reviewed_items": sum(1 for r in out if r["human_reviewed"] == "yes"),
        "independently_checked_gold_items": 0,
    }
    json.dump(audit, open(JS, "w"), indent=1, default=str)
    L = ["# Provenance and benchmark-quality audit (v4)", "",
         f"Items: {n}. Categories: " + ", ".join(f"{k} {v} ({100*v/n:.1f}%)" for k, v in sorted(A.items())) +
         ". No category B, C or E items exist in v0.2; no human or AI authorship is claimed for any v0.2 item.", "",
         "## Source and family counts", ""]
    for (src, fam), c in sorted(per_src.items(), key=lambda x: (x[0][1], x[0][0])):
        L.append(f"- {fam} / {src}: {c}")
    L += ["", "## Duplicates, templates and grouping", "",
          f"- Items whose normalised prompt occurs more than once: {dup_items}.",
          f"- NLI items whose premise occurs in another item: {nli_rep} of {len(nli)}.",
          f"- MCQ items: {sum(stems.values())}; distinct stems: {len(stems)}.",
          f"- Gold-text templates (characters replaced): {audit['gold_text_templates']}.", "",
          "## Distractor artefact probe (GSM8K, no learning)", "",
          f"Choosing the option most 'related' to the others (equal to ±1, ±2, ×2, ÷2 or +10 of another option) gives "
          f"{probe_ok}/{probe_n} = {probe_ok/max(1,probe_n):.3f} accuracy, against chance 0.25. "
          "Math distractors are generated from the gold value, so the gold option is structurally distinguishable.", "",
          "## Hops metadata", ""]
    for fam, h in hops.items():
        L.append(f"- {fam}: {h}")
    L += ["", "The math `hops` field is set from the number of digit characters in the question (collect_data.py), "
          "not from a reasoning-hop count. It is therefore not a valid difficulty signal for math.", "",
          "## Gold-label checks", "",
          "- No gold label was independently re-annotated. Gold labels come from each dataset.",
          "- GSM8K and TriviaQA options use the dataset gold answer; distractors are synthetic (see above).",
          "- Human review: none recorded (`human_reviewed = no` for all items)."]
    open(MD, "w").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
