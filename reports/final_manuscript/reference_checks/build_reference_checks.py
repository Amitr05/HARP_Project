"""Builds the claim-level reference audit (editorial pass v7).

Inputs (workspace paths):
  /home/user/paper/paper_src_pre_editorial_v7.md  manuscript before the v7 edits
  /home/user/paper/paper_src.md                    manuscript after the v7 edits
  /home/user/FINAL_SUBMISSION/previous_versions/v6_before_editorial_pass/REFERENCE_VERIFICATION.md  category (A/B/C) per key from cleanup v6

Outputs:
  reference_checks/claim_level_status.csv   one row per cited key (70 rows)
  REFERENCE_VERIFICATION.md (rewritten by this script, cleanup v6 version kept in previous_versions/)

Status vocabulary: Verified; Partially verified; Unsupported; Inaccessible; Metadata issue.
A "Verified" status means the cited sentence was matched to the source text (full PDF text,
or abstract/title where stated in source_level). It is not a reading of the whole paper.
The 13 cleanup-v6 A entries are carried forward and were not re-read in this pass.
"""
import csv
import os
import re

PRE = "/home/user/paper/paper_src_pre_editorial_v7.md"
NOW = "/home/user/paper/paper_src.md"
VERIF = "/home/user/FINAL_SUBMISSION/previous_versions/v6_before_editorial_pass/REFERENCE_VERIFICATION.md"  # cleanup v6 table (category per key)
OUT_DIR = os.path.dirname(os.path.abspath(__file__))
OUT_CSV = os.path.join(OUT_DIR, "claim_level_status.csv")
OUT_MD = "/home/user/FINAL_SUBMISSION/REFERENCE_VERIFICATION.md"

FT = "full text (PDF)"
TA = "full text (PDF); claim matched on title/abstract only"
AB = "abstract only"

# key: (status, source_level, evidence, issue, recommended correction, applied in v7, open action)
D = {
 # ---- Verified, full text located (earlier claim pass, entry 296) ----
 "zhou2026": ("Verified", FT, "Passage on difficulty-dependent reasoning length and answer flips located.", "", "", "No change", ""),
 "su2025": ("Verified", FT, "Passage on underthinking of hard problems and overthinking located.", "", "", "No change", ""),
 "graves": ("Verified", FT, "Adaptive computation time for recurrent networks; input-dependent computation.", "", "", "No change", ""),
 "dehghani": ("Verified", FT, "Universal Transformers; header 'Published as a conference paper at ICLR 2019'.", "", "", "No change", ""),
 "banino": ("Verified", FT, "PonderNet; header '8th ICML Workshop on Automated Machine Learning (2021)'.", "Venue was arXiv-only in refs.py; header confirms the workshop version.", "Cite ICML AutoML workshop 2021.", "Yes (Springer reference)", ""),
 "wei": ("Verified", FT, "Chain-of-thought prompting; reasoning elicitation.", "Venue NeurIPS 2022 from earlier metadata; not re-read in this pass.", "", "No change", "Confirm venue against NeurIPS record."),
 "wang": ("Verified", FT, "Self-consistency; header 'Published as a conference paper at ICLR 2023'.", "", "", "No change", ""),
 "yao": ("Verified", FT, "Tree of thoughts; deliberate search over thoughts.", "Venue NeurIPS 2023 from earlier metadata; not re-read in this pass.", "", "No change", "Confirm venue against NeurIPS record."),
 "snell": ("Verified", FT, "Test-time compute scaling versus parameter scaling.", "", "", "No change", ""),
 "muennighoff2025": ("Verified", FT, "s1: simple test-time scaling.", "", "", "No change", ""),
 "deepseek2025": ("Verified", FT, "DeepSeek-R1: reasoning via reinforcement learning.", "", "", "No change", ""),
 "feng2025ipr": ("Verified", FT, "Tolerance tau; 1.5M annotated prompts and 11 LLM candidates confirmed.", "", "", "No change", ""),
 "aggarwal2023": ("Verified", FT, "AutoMix: meta-verifier and self-verification present.", "Venue 'NeurIPS 2024' from earlier metadata; the arXiv header was not re-read in this pass.", "", "No change", "Confirm venue against NeurIPS record."),
 "li2026llmrouterbench": ("Verified", FT, "Large routing benchmark; supports 'newer benchmarks extend coverage'.", "Sentence also said routing benchmarks 'measure choice among feasible generative models'; that characterisation is not in the source.", "Remove 'feasible' and attach the claim to the benchmark only.", "Yes", ""),
 "yang2026twin": ("Verified", FT, "TwinRouterBench: a newer agentic routing benchmark. The 405k figure is attributed to RouterBench in the text.", "", "", "No change", ""),
 "mozannar2020": ("Verified", FT, "Consistency of learning-to-defer estimators.", "", "Cited for consistency, not finite-sample guarantees.", "Yes", ""),
 "angelopoulos2021": ("Verified", FT, "Learn-then-test: risk control with finite-sample guarantees.", "", "Cited for finite-sample risk-control guarantees.", "Yes", ""),
 "he2025selfroute": ("Verified", FT, "Self-Route: mode switching by capability estimation.", "", "", "No change", ""),
 "du2025cdr": ("Verified", FT, "Cognitive decision routing: fast vs slow thinking.", "", "", "No change", ""),
 "tu2025autothink": ("Verified", FT, "Adaptive reasoning in R1-style models; claim matched.", "Venue 'NeurIPS 2025' not verified in this pass and removed from the Springer entry.", "Cite arXiv record unless a venue is confirmed.", "Yes (venue removed)", "Confirm venue or keep arXiv form."),
 "zhang2025alphaone": ("Verified", FT, "AlphaOne: slow and fast thinking at test time.", "", "", "No change", ""),
 "lin2025speed": ("Verified", FT, "Controlling thinking speed in reasoning models.", "", "", "No change", ""),
 "chen2020frugalml": ("Verified", FT, "FrugalML: cost-accuracy trade-off of prediction APIs.", "", "", "No change", ""),
 "ding2025bestroute": ("Verified", FT, "BEST-Route: adaptive routing with test-time compute.", "", "", "No change", ""),
 "barrak2025cargo": ("Verified", FT, "CARGO: confidence-aware routing (earlier claim pass).", "", "", "No change", ""),
 "zheng2025disrouter": ("Verified", FT, "Distributed self-routing across LLM agent networks; header 'Published as a conference paper at ICLR 2026'.", "", "", "No change", ""),
 "zhang2026evoroute": ("Verified", FT, "Experience-driven self-routing LLM agent systems.", "", "", "No change", ""),
 "kuhn2023": ("Verified", FT, "Semantic uncertainty; header 'Published as a conference paper at ICLR 2023'.", "", "", "No change", ""),
 "dekoninck2024": ("Verified", FT, "Unified routing and cascading; one policy class.", "", "", "No change", ""),
 "agrawal2025llmrank": ("Verified", FT, "LLMRank: interpretable features for routing.", "", "", "No change", ""),
 "larson2019": ("Verified", TA, "Intent classification with out-of-scope queries (dataset description).", "", "", "No change", ""),
 "casanueva2020": ("Verified", TA, "Banking77 intent dataset (dataset description).", "", "", "No change", ""),
 "socher2013": ("Verified", TA, "Sentiment treebank (dataset description).", "", "", "No change", ""),
 "bowman2015": ("Verified", TA, "SNLI entailment corpus (dataset description).", "", "", "No change", ""),
 "joshi2017": ("Verified", TA, "TriviaQA (dataset description).", "", "", "No change", ""),
 "geva2021": ("Verified", TA, "StrategyQA implicit reasoning (dataset description).", "", "", "No change", ""),
 "clark2019": ("Verified", TA, "BoolQ yes/no questions (dataset description).", "", "", "No change", ""),
 "cobbe2021": ("Verified", TA, "GSM8K math word problems (dataset description).", "", "", "No change", ""),
 "zhou2023ifeval": ("Verified", TA, "IFEval: verifiable instruction categories including format.", "", "", "No change", ""),
 # ---- Partially verified ----
 "chen2024": ("Partially verified", FT, "Supports overthinking on simple problems. Does not support 'underthink hard ones' or 'flip correct answers to incorrect ones'.", "Over-broad attribution in §2.2.", "Attach overthinking to chen2024; attach underthinking to su2025 and answer flips to zhou2026.", "Yes", ""),
 "tversky": ("Partially verified", AB, "Abstract: representativeness, availability and adjustment heuristics produce systematic and predictable errors. No fast/slow, associative/rule-based or Wason mention.", "Fast/slow framing and Wason attribution are not in the source.", "The heuristics-and-biases programme documented systematic and predictable errors in intuitive judgement.", "Yes", "Check full text if the wording is to be stronger."),
 "sloman": ("Partially verified", AB, "Abstract supports an empirical case for two systems, associative and rule-based. Error-profile and cost claims are not in the abstract.", "'Separated by error profiles' and cost characterisation not supported.", "Describe associative versus rule-based reasoning only.", "Yes", "Check full text for error-profile claim if retained."),
 "stanovich": ("Inaccessible", "landing-page abstract; readable text lacks 'System 1' and 'System 2' labels; full text not accessible", "Labels not found in the readable text (entry 301). Review of individual differences in reasoning confirmed by metadata.", "Claim that Stanovich and West introduced the labels is unverified.", "Stanovich and West reviewed individual differences in reasoning.", "Yes", "Obtain full text to verify or drop the labels claim. Pages 645–665 not confirmed on the accessed page."),
 "kahneman": ("Partially verified", "publisher metadata only; text not read", "Book metadata (Farrar, Straus and Giroux, 2011) confirmed. System 1/2 wording and popularisation not checked against the text.", "'Popularised them' and 'brought the framing to AI discussions' not sourced.", "Kahneman's book presents the two-system framing for a general readership.", "Yes", "Read the book text to verify the framing if retained."),
 "anderson": ("Partially verified", AB, "Abstract: procedural (production-rule) vs declarative knowledge. 'Compiled reflex vs deliberate search' is not in the abstract.", "Paraphrase not supported.", "Early cognitive architectures distinguished procedural (production-rule) from declarative knowledge.", "Yes", ""),
 "silver": ("Partially verified", AB, "Abstract: policy and value networks combined with Monte Carlo tree search. 'Fast policy network' not stated.", "Paraphrase not supported.", "AlphaGo combined policy and value networks with Monte Carlo tree search.", "Yes", ""),
 "bengio": ("Partially verified", FT, "Consciousness prior: low-dimensional conscious states selected by attention. 'Slow abstract thought' is not in the paper.", "Paraphrase not supported.", "A consciousness prior built on low-dimensional, attention-selected conscious states.", "Yes", ""),
 "li2025survey": ("Partially verified", FT, "Survey supports overthinking on simple problems and mapping onto System 1/2. Not 'spend System-2 budgets on System-1 questions unless something intervenes' as worded.", "Survey claim too strong.", "A survey describes overthinking, in which reasoning models spend long chains on simple questions.", "Yes", ""),
 "jitkrittum2023": ("Partially verified", FT, "Title matches the cascade-deferral claim ('When does confidence-based cascade deferral suffice?'). Claim-level reading limited.", "", "", "No change", "Read the calibration condition in the text before final submission."),
 "chow1970": ("Partially verified", "Crossref metadata; full text not accessible (IEEE HTTP 500)", "Crossref: IEEE Trans. Inf. Theory 16(1), 41–46, 1970; title 'On optimum recognition error and reject tradeoff'.", "'Classical optimum for calibrated confidence' not confirmed from the paper.", "Chow's reject rule gives the optimal error and reject trade-off.", "Yes", "Verify the calibrated-confidence condition from full text or a citing source."),
 "zhao2025difficulty": ("Partially verified", FT, "Predicts difficulty from intermediate model representations, not prompt features.", "Feature type misstated.", "Predicts difficulty from intermediate model representations.", "Yes", ""),
 # ---- Metadata issue (claim supported; reference details changed) ----
 "pan2025r2r": ("Metadata issue", "arXiv abstract; ACM landing-page abstract of the published version", "Claim supported: joint model and strategy selection under budget. Published as 'Adaptive Model and Strategy Routing for Cost-Efficient LLM Services', Proceedings of the ACM Web Conference 2026, DOI 10.1145/3774904.3792556 (resolves).", "arXiv title and venue outdated.", "Cite the published version.", "Yes", "Author list taken from the arXiv record; not checked against the ACM author list."),
 "feng2024": ("Metadata issue", FT, "Claim supported. Header 'Published as a conference paper at ICLR 2025'.", "Venue missing in refs.py.", "Cite ICLR 2025.", "Yes (Springer reference and Table 2)", ""),
 "moslem2026": ("Metadata issue", FT, "Claim supported. Header 'Published in Transactions on Machine Learning Research (08/2026)'.", "Venue missing in refs.py.", "Cite TMLR 2026.", "Yes", ""),
 "quach2023": ("Metadata issue", FT, "Claim supported. Header 'Published as a conference paper at ICLR 2024'.", "Venue missing in refs.py.", "Cite ICLR 2024.", "Yes", ""),
 # ---- Unsupported as cited ----
 "madras2018": ("Unsupported", FT, "Empirical learning-to-defer paper; does not give statistical guarantees for risk-controlling thresholds. Still supports 'learning to defer treats the choice of expert as part of the learning problem'.", "Guarantee claim unsupported.", "Move the guarantee claim to angelopoulos2021 (finite-sample) and mozannar2020 (consistency).", "Yes", ""),
 "wason": ("Unsupported", "secondary sources only; primary chapter not accessed", "Chapter metadata confirmed by secondary sources (entry 303). The Tversky and Kahneman (1974) abstract does not cite Wason.", "Attribution of the heuristics programme to Wason's experiments unsupported.", "Remove the citation from the text; entry excluded from the bibliography.", "Yes (removed)", "Restore only if the primary chapter supports a specific claim."),
}

# ---- Cleanup v6 A entries carried forward (not re-read in this pass) ----
A_NOTE = "Verified in cleanup v6 (claim and metadata read against source); carried forward, not re-read in v7."
A_STATUS = {k: ("Verified", "cleanup v6 record", A_NOTE, "", "", "No change", "")
            for k in ["reuters", "aws", "hai", "google", "srivastava", "trace2025", "chen2023frugal",
                      "ong2024", "ding2024", "evans2008", "hu2024", "typesafe", "datacamp"]}
A_STATUS["typesafe"] = ("Verified", "cleanup v6 record", "Vendor company source; verifies that the vendor makes the stated claim, not that the claim is independently true.", "", "", "No change", "")
A_STATUS["datacamp"] = ("Verified", "cleanup v6 record", "Secondary source repeating vendor benchmark figures; verifies the repetition only.", "", "", "No change", "")
D.update(A_STATUS)


def sentences_for(text, key):
    """Return the first sentence in the manuscript that cites `key` (markup simplified)."""
    pat = re.compile(r"\{@[^{}]*?\b" + re.escape(key) + r"\b[^{}]*\}")
    m = pat.search(text)
    if not m:
        return ""
    starts = [text.rfind(sep, 0, m.start()) + len(sep) for sep in (". ", "\n", "** ")]
    s = max(starts)
    e = text.find(". ", m.end())
    e = len(text) if e == -1 else e + 1
    sent = text[s:e].strip()
    sent = sent.replace("**", "")
    sent = re.sub(r"\{@([^{}]*)\}", lambda mm: "[" + mm.group(1) + "]", sent)
    return sent[:500]


def categories():
    cat = {}
    for line in open(VERIF, encoding="utf-8"):
        m = re.match(r"^\| (\d+) \| `([^`]+)` \|.*?\| ([ABCU]) \|", line)
        if m:
            cat[m.group(2)] = (int(m.group(1)), m.group(3))
    return cat


def main():
    pre = open(PRE, encoding="utf-8").read()
    now = open(NOW, encoding="utf-8").read()
    cat = categories()
    assert len(cat) == 70, len(cat)
    rows = []
    for key, (num, c) in sorted(cat.items(), key=lambda kv: kv[1][0]):
        status, level, evidence, issue, fix, applied, action = D[key]
        in_now = bool(re.search(r"\{@[^{}]*\b" + re.escape(key) + r"\b[^{}]*\}", now))
        rows.append({
            "no_v6": num,
            "key": key,
            "category_v6": c,
            "status_v7": status,
            "source_level": level,
            "evidence": evidence,
            "issue": issue,
            "recommended_correction": fix,
            "applied_in_manuscript_v7": applied,
            "sentence_v6": sentences_for(pre, key),
            "sentence_v7": sentences_for(now, key) if in_now else "(removed from manuscript)",
            "open_action": action,
        })
    cols = list(rows[0].keys())
    with open(OUT_CSV, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(rows)
    from collections import Counter
    print("rows", len(rows), Counter(r["status_v7"] for r in rows))
    print("categories", Counter(r["category_v6"] for r in rows))
    print("wrote", OUT_CSV)
    return rows


if __name__ == "__main__":
    main()
