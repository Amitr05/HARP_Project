# Reproducing the v3 results (leak-free protocol)

Cost: ₹0. None of the v3 scripts makes a network or model call. They read files in this folder.
Runtime on 2 CPUs: about 6 minutes in total (System-1 selection is the slow step).

## Setup
    pip install -r requirements.txt

## Run order (each step reads the output of the step before)
    python3 clean_protocol.py        # leak audit -> logs/leak_audit.md, logs/clean_split_manifest.json
    python3 s1_v3.py                 # dev-only System-1 selection -> logs/s1_selection.{json,md}
    python3 route_v3.py              # nested-CV routing on the 243 held-out items -> logs/route_v3.json, route_v3_summary.md, route_v3_rows.jsonl
    python3 paired_diff.py           # paired bootstrap vs always-S2 -> logs/route_v3_paired.{md,json}
    python3 violations_offline.py    # feasibility violations per router (no S2 needed) -> logs/violations_offline*.{json,md}
    python3 distractor_audit.py      # MCQ distractor heuristics -> logs/distractor_audit.md
    python3 fig_v3.py                # v3 figures -> ../paper/figures/v3_*.png (superseded v2 figures moved to superseded_v2/)
    cd ../paper && python3 build_docx.py   # manuscript -> S1S2_routing_paper.docx

## Inputs
- `data/bench_v02_items.jsonl`: 1,135 items with split labels (train 892, test 243).
- `data/train_pool.jsonl`: downloaded training pool (2,448 rows). Pool rows that touch held-out groups are removed by `clean_protocol.py`.
- `logs/pilot_live_log.jsonl`: real cheap-model S2 answers for the 243 held-out items (one row per item; 12 HTTP 503 errors counted as wrong).

## Legacy scripts (superseded; kept for traceability, do not use for final numbers)
- `textmodel.py`, `real_figures.py`, `run_v02.py` (v2 stand-in, trained including leaky pool rows).
- `real_fig10_hybrid.py`, `hybrid_free.py` (hybrid explanation run; its S1 labels came from the v2 stand-in).
- `real_fig05_violations.py` (reads the v2 violation file; `violations_offline.py` was rewritten to use the v3 models).

## What is not reproducible here
- Jev typed model: no free access; not run.
- Cheap-model S2 answers: already collected in `logs/pilot_live_log.jsonl`. Re-running them needs a Gemini key and free-tier quota; the v3 numbers depend on the stored answers, not on a new call.
