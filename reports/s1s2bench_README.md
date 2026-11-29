# S1S2-Bench + HARP — implementation

The benchmark and routing algorithm for *"Typed Fast and Slow: Admissibility-Aware Routing
between a System-1 Decision Model and System-2 LLMs"*. Pure Python (matplotlib for figures).
No API keys needed for the pilot — mock adapters stand in for Jev and LLMs.

## Run it

```bash
cd /home/user/s1s2bench
python3 test_all.py       # unit tests — the load-bearing one: FVR(HARP)==0, FVR(difficulty-only)>0
python3 collect_data.py   # pull public datasets (cached in data/raw/) -> data/bench_v02_items.jsonl
python3 run_v02.py        # full v0.2 run: 1135 real items x 3 contracts x 9 routers
                          # -> logs/v02_log.jsonl, logs/v02_summary.md, figures/v02/*
python3 pilot.py          # v0.1 offline pilot on the sample bench (no network)
```

## Layout

| File | What it is |
|---|---|
| `bench.py` | Contracts, admissibility predicate A(z,k), paired-contract renderer, 24 sample items |
| `adapters.py` | MockS1 (typed, Jev-shaped), MockLLM (generative tiers), Hybrid-H3, validator, real-API slots |
| `runner.py` | Two-pass evaluation: pass A mechanisms, pass B router simulation + retry-tax accounting |
| `harp.py` | HARP rule (admissibility → difficulty → confidence) + R0–R3 baselines |
| `metrics.py` | M1–M15: quality, FVR, retry tax, true cost, regret, routing accuracy, rho_eps, ECE, bootstrap |
| `test_all.py` | Unit tests |
| `pilot.py` | End-to-end pilot run |
| `figs.py` | Figs 4 / 11 / 14 from real logs |
| `cells.yaml` | v0.1 cell grid: families, substrates, licences, counts |
| `collect_data.py` | v0.2 data collection: HF datasets-server + GitHub (CLINC), paired-contract render, licence ledger, train pools |
| `textmodel.py` | **TrainedS1** (NB word+char 3-5gram, per-family softmax temperature) + **TrainedMCQ** binary (stem,option) matcher |
| `llm_adapters.py` | `OpenAICompatLLM` (env: S1S2_LLM_API_BASE/KEY/MODEL/PRICE_IN/OUT), `JevAdapter` slot |
| `learn_router.py` | pure-python logreg difficulty model (d-hat), held-out fitted |
| `run_v02.py` | v0.2 full run: pass A + 9 routers R0-R8 + summary tables + figure suite |
| `figs2.py` | extended figure suite (quality/cost by family, ECDF, FVR, router plane, win-rate...) |

## What is real and what is mock (v0.2)

- **Real:** 1135 public-dataset items (Banking77, CLINC150, SST-2, SNLI, TriviaQA, StrategyQA,
  BoolQ, GSM8K) with licence ledger; **trained** typed S1 (NB + MCQ matcher, real held-out
  accuracy and calibrated confidence, ECE 0.09); contracts, admissibility, routing rules,
  validator, retry-tax accounting, every metric formula, the log schema, the figure pipeline.
- **Mock:** the S2 mechanisms' *behaviour* (accuracy profiles anchored to published numbers:
  67.8%/67.9% GPT-5.6 Terra/Sol shape per family) and unit prices (public vendor table).
  **v0.2 numbers validate the pipeline and the metric semantics; they are not findings.**
  Swap in `OpenAICompatLLM` / `JevAdapter` (env-driven, already built) when keys arrive —
  nothing downstream changes.
- Utility: U = Q - 0.5*C/C_ref - 0.2*L/L_ref - 0.5*Risk, Risk=1 when a decision completed
  only via a forced retry after a contract-feasibility violation.

## Status map vs the paper

- §3 Problem formulation → `bench.py` + `harp.py` (formalised) ✓
- §4 S1S2-Bench → `cells.yaml` + `bench.py` (sample = v0.1 seed set) ✓ / real datasets pending
- §5 Routing policies → `harp.py` (HARP + baselines) ✓ / R4–R8 pending
- §6–7 Experiments → `pilot.py` + `metrics.py` (pipeline) ✓ / real runs pending keys

## v3 (current, leak-free) — start here

The earlier v2 numbers are superseded. The stand-in was trained on pool rows that overlapped held-out prompts. See `logs/leak_audit.md`.

- `REPRODUCE_v3.md`: run order and inputs.
- `REPORT_v3.md`: baseline vs final comparison, the 80% analysis, limitations, checklist.
- `clean_protocol.py`: grouped split and leak audit.
- `s1_v3.py`: dev-only System-1 selection and calibration.
- `route_v3.py`: nested-CV routing on the 243 held-out items.
- `paired_diff.py`, `violations_offline.py`, `distractor_audit.py`, `fig_v3.py`: statistics and figures.
- `requirements.txt`: pinned free packages.

Legacy (v2) files remain for traceability: `textmodel.py`, `real_figures.py`, `run_v02.py`, `hybrid_free.py`, `real_fig10_hybrid.py`. Do not use them for final numbers.
