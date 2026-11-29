# REPRODUCE.md — exact steps (offline, ₹0)

Everything below runs without network access or model calls, from stored logs and data. Tested on Python 3.13, Linux (sandbox, 2 CPUs).

## 1. Setup

```bash
cd /home/user/s1s2bench
python3 -m venv .venv && . .venv/bin/activate        # optional
pip install -r requirements.txt                      # pinned: numpy 2.3.5, scikit-learn 1.6.1, scipy 1.17.1,
                                                     # matplotlib 3.11.2, python-docx 1.1.2, pandas 2.2.3,
                                                     # reportlab 5.1.0, pypdf 6.21.4, pillow 13.0.0
```

Fonts: the PDF renderer uses DejaVu fonts at `/usr/share/fonts/truetype/dejavu/` (install the `fonts-dejavu` package on Debian or Ubuntu).

## 2. Run order

```bash
cd /home/user/s1s2bench
python3 provenance_v4.py          # provenance and audit (writes data/bench_v02_items_provenance.jsonl)
python3 clean_protocol.py         # grouped split and leakage audit (writes logs/leak_audit.md, clean_split_manifest.json)
python3 s1_v3.py                  # S1 selection on dev only (writes logs/s1_selection.*). ~minutes
python3 s1_baselines_dev.py       # dev-only baseline check (writes logs/s1_baselines_dev.*)
python3 route_v3.py               # nested routing on the 243 held-out items (writes logs/route_v3*.*)
python3 paired_diff.py            # paired bootstrap vs always-S2 (writes logs/route_v3_paired.*)
python3 violations_offline.py     # offline feasibility violations (writes logs/violations_offline.*)
python3 distractor_audit.py       # MCQ diagnostics (writes logs/distractor_audit.md)
python3 analysis_v4.py            # figures 1-12 and CSVs (writes paper/figures/v4 and logs/v4_csv). ~2 min
python3 fig_v3.py                 # v3 figures (writes paper/figures/v3_fig_*.png)
python3 verify_results.py         # recompute manuscript numbers (writes logs/RESULTS_VERIFICATION.csv)
cd /home/user/paper
python3 build_docx.py             # DOCX (writes S1S2_routing_paper.docx and references.bib)
python3 build_pdf.py              # PDF (writes S1S2_routing_paper.pdf)
```

Do **not** run `collect_data.py` unless you want to rebuild the benchmark from the public datasets. It may change the item set and would invalidate the frozen split. Do **not** run `pilot_live.py`, `hybrid_free.py`, `real_fig10_hybrid.py`, `collect_cheap.py`, or `run_v02.py` in live mode. They call paid or free-quota APIs.

## 3. Expected checks

- `logs/s1_selection.md`: intent SVC-tfidf-C1-bal OOF 0.912 / 0.779; sentiment NB-count 0.664; NLI LR-tfidf-C3-bal 0.475; multi-hop 0.561.
- `logs/s1_baselines_dev.md`: intent LinearSVC word+char 0.912 / 0.779 (matches the selection record).
- `logs/route_v3_summary.md`: R0 0.844; R1 0.453; R5 0.860; H1 0.840; H3 0.848; H3d 0.852; ORC 0.942.
- `logs/RESULTS_VERIFICATION.csv`: 51 verified, 5 new, 0 unresolved.
- Timing fields (`latency_*`, `s1_latency_*`) change on every run; all other route fields are identical across reruns (checked in audit v5).

## 4. Known differences on rerun

- Bootstrap intervals depend on the resampling seed and method. Table 6 intervals use `route_v3.bootstrap` (seed 0, 2,000 resamples). Table 7 uses `paired_diff.py` (`random.seed(0)`, 5,000 resamples). The independent check uses numpy seed 12345 with 10,000 resamples and gives R5's lower bound as 0.0 against −0.4. These are all within the uncertainty.
- Latency values depend on the machine.

## 5. Inputs that are not regenerated

- `data/bench_v02_items.jsonl` (frozen benchmark).
- `logs/pilot_live_log.jsonl` (stored cheap-LLM answers for the 243 held-out items, including 12 HTTP 503 errors counted as wrong).
- `logs/live_cache.jsonl` (cache of live responses).
- `data/raw/` (cached public-dataset downloads).

Reproducing the cheap-LLM answers would require a new call per item. That would use the free tier, produce different outputs over time, and is not part of this reproduction path.
