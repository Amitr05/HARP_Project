"""Phase 4A Scientific Consistency Validation Suite.

Verifies:
  1. All 13 canonical source SHA-256 digests match the immutable baseline.
  2. Synchronized TABLES/ files match their canonical Phase 4A / csv_v4_resolved sources.
  3. Phase 3B figures 2, 5, 8 remain unmodified and byte-identical in paper_build/figures/.
  4. Revised Phase 4A Figures 1, 3, 4, 6, 7, 9 exist as PNG/PDF pairs in final_figures_phase4a/
     and identical PNGs in paper_build/figures_phase4a/.
  5. Rendered Phase 4A vector PDFs contain expected corrected text (no stale nested-CV or
     unqualified 94/729 mixing).
"""

from __future__ import annotations

import csv
import hashlib
import json
import sys
from dataclasses import dataclass
from pathlib import Path

import pymupdf as fitz  # PyMuPDF

SCRIPT_DIR = Path(__file__).resolve().parent
ROOT_SCRIPTS_DIR = SCRIPT_DIR.parent
if str(ROOT_SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_SCRIPTS_DIR))

import validate_figure_data as vdata  # noqa: E402


EXPECTED_CANONICAL_SHA256 = {
    "original_logs/route_v3.json": "0CA5B5449DB4C084FFAEFDA57F6AD0F1ADBF242A3BAA0DB72A6C0C9284A37517",
    "original_logs/route_v3_rows.jsonl": "0F1CCC1CAF98103B8547F9AD7864A77BEEDC3FC4C648CA7256537EEEB7978CCA",
    "original_logs/route_v3_paired.json": "79D14CA520DC5DC2003BA6B646E0A44E05DA0C2828DD23795DDB2C803AF55F2E",
    "original_logs/s1_selection.json": "812BA5F90AAB1DB1125D0442EAD135A838744FF5AC3121486A94179E754F43A6",
    "original_logs/clean_split_manifest.json": "1952BAD0DDE0C9F1242776FA7BF0FB6FC87AF8D4515AC42470149262CF378B95",
    "generated_outputs/csv_v4_resolved/heldout_item_table.csv": "BF44BE30907E40063373511F6D097639ADE7A4703F72D504C7B7ED430056FC11",
    "generated_outputs/csv_v4_resolved/fig02_accuracy_by_source.csv": "F761EEF73123452699D56D4E392E10D299E134FD2A2ED2480C88B00C30FA1614",
    "generated_outputs/csv_v4_resolved/fig03_cost_accuracy.csv": "96B4D6EDBC269366A159663DE77A2215AF0AFB7F31C0BA2B63C7675A41A9C39F",
    "generated_outputs/csv_v4_resolved/fig10_bootstrap.csv": "E625317D56FE5D200108B45151170FD75A1510F56CEDE36614260202C47A504E",
    "generated_outputs/csv_v4_resolved/fig11_failure_counts.csv": "02E28953A54F37DCEE3FFC674512B41F1123C33888555151FABCBBF2EEC5AA03",
    "generated_outputs/csv_v4_resolved/fig12_ablation.csv": "0AB754313BCDB5C4F0F2CF3D5E2FCDE44C70249051EB580E9E6DC68DC573BD65",
    "generated_outputs/analysis/violations_offline.json": "B506CA780D57AFCF9D9147AEDC5AA10377BE53CE3BD84F815624E09DB2C64303",
    "datasets/bench_v02_items_provenance.jsonl": "F3A124EE6D9D731A64ADE667F3D90E509821925B8D45F14DBDD60C2E630DCB3D",
}


@dataclass
class CheckResult:
    check_id: str
    status: str
    detail: str


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()


def run_checks() -> list[CheckResult]:
    root = vdata.repo_root()
    checks: list[CheckResult] = []

    # 1. Canonical hashes
    hashes = vdata.compute_canonical_hashes(root=root)
    mismatches = [
        k for k, v in EXPECTED_CANONICAL_SHA256.items()
        if hashes.get(k, {}).get("sha256") != v
    ]
    checks.append(
        CheckResult(
            "P4A-CANON-13",
            "PASS" if not mismatches else "FAIL",
            "All 13 canonical source SHA-256 digests unchanged"
            if not mismatches
            else f"Mismatches: {mismatches}",
        )
    )

    # 2. Synchronized TABLES files
    table_pairs = [
        ("TABLES/fig10_bootstrap.csv", "generated_outputs/csv_v4_resolved/fig10_bootstrap.csv"),
        ("TABLES/fig09_latency.csv", "generated_outputs/csv_v4_resolved/fig09_latency.csv"),
        ("TABLES/RESULTS_VERIFICATION.csv", "original_logs/RESULTS_VERIFICATION.csv"),
        ("TABLES/fig12_ablation.csv", "generated_outputs/phase4a/fig12_ablation_phase4a.csv"),
    ]
    for tbl_rel, src_rel in table_pairs:
        tbl_p = root / "reports" / "final_manuscript" / tbl_rel
        src_p = root / src_rel
        ok = tbl_p.exists() and src_p.exists() and _sha(tbl_p) == _sha(src_p)
        checks.append(
            CheckResult(
                f"P4A-SYNC-{tbl_p.stem}",
                "PASS" if ok else "FAIL",
                f"{tbl_rel} matches {src_rel} ({_sha(tbl_p)[:12]}...)"
                if ok
                else f"Sync mismatch between {tbl_rel} and {src_rel}",
            )
        )

    # 3. Phase 4A derived ablation & responder metrics
    abl_p = root / "generated_outputs" / "phase4a" / "fig12_ablation_phase4a.csv"
    with abl_p.open(encoding="utf-8", newline="") as f:
        abl_rows = list(csv.DictReader(f))
    r5_row = [r for r in abl_rows if r["variant"] == "Global threshold instead of per-family (R5)"][0]
    ok_abl = (
        len(abl_rows) == 6
        and r5_row["violations_729"] == "34"
        and abs(float(r5_row["feasibility_violations"].split()[0]) - 0.047) < 1e-4
    )
    checks.append(
        CheckResult(
            "P4A-ABL-R5",
            "PASS" if ok_abl else "FAIL",
            f"fig12_ablation_phase4a.csv R5 row reconciles 34/729 (rate={r5_row['feasibility_violations'].split()[0]})",
        )
    )

    metrics_p = root / "generated_outputs" / "phase4a" / "phase4a_metrics_recomputed.json"
    metrics = json.loads(metrics_p.read_text(encoding="utf-8"))
    by_s = {p["short"]: p for p in metrics["policies"]}
    ok_resp = (
        metrics["http_503_items"] == 12
        and metrics["responding_items"] == 231
        and by_s["R0"]["correct_responding"] == 205
        and by_s["R5"]["correct_responding"] == 206
        and by_s["H3d"]["correct_responding"] == 204
        and by_s["H3"]["correct_responding"] == 203
        and by_s["H1"]["correct_responding"] == 200
        and by_s["H1"]["cost_per_1k_5dp"] == "0.01745"
    )
    checks.append(
        CheckResult(
            "P4A-RESP-231",
            "PASS" if ok_resp else "FAIL",
            "231 responding-item sensitivity & 5dp costs verified (R0=205, R5=206, H3d=204, H3=203, H1=200/$0.01745)",
        )
    )

    # 4. Untouched Figures 2, 5, 8
    untouched = [
        (2, "reports/final_manuscript/paper_build/figures/v3_fig_reliability.png"),
        (5, "reports/final_manuscript/paper_build/figures/v4/fig02_accuracy_by_source.png"),
        (8, "reports/final_manuscript/paper_build/figures/v4/fig11_failure_analysis.png"),
    ]
    for fig_num, ms_rel in untouched:
        ff_png = root / "final_figures" / f"fig0{fig_num}.png"
        ms_png = root / ms_rel
        no_p4a = not (root / "final_figures_phase4a" / f"fig0{fig_num}.png").exists()
        ok_u = ff_png.exists() and ms_png.exists() and _sha(ff_png) == _sha(ms_png) and no_p4a
        checks.append(
            CheckResult(
                f"P4A-UNMOD-FIG0{fig_num}",
                "PASS" if ok_u else "FAIL",
                f"Fig {fig_num} untouched & byte-identical between final_figures and {ms_rel}",
            )
        )

    # 5. Revised Phase 4A Figures 1, 3, 4, 6, 7, 9 PNG/PDF parity and PDF text verification
    pdf_expectations = {
        1: (["grouped 5-fold CV", "chars/4", "v3 S1=$0"], ["nested-CV"]),
        3: (["grouped 5-fold CV", "34/729 = 4.7%", "94/729 = 12.9%"], ["nested 5-fold CV"]),
        4: (["34/729 = 4.7%", "94/729 = 12.9%"], []),
        6: (["solid teal", "dashed blue", "34/729 = 4.7%", "12.9% fixed-0.65"], []),
        7: (["34/729 = 4.7%", "94/729 = 12.9%"], []),
        9: (["34/729 (4.7%)*", "94/729 (12.9%)", "Fold-wise grouped-CV"], ["Nested-CV"]),
    }
    for fig_num, (must_have, must_not) in pdf_expectations.items():
        ff_png = root / "final_figures_phase4a" / f"fig0{fig_num}.png"
        ff_pdf = root / "final_figures_phase4a" / f"fig0{fig_num}.pdf"
        ms_png = root / "reports" / "final_manuscript" / "paper_build" / "figures_phase4a" / f"fig0{fig_num}_phase4a.png"
        exists_ok = ff_png.exists() and ff_pdf.exists() and ms_png.exists()
        parity_ok = exists_ok and (_sha(ff_png) == _sha(ms_png)) and ff_png.stat().st_size > 50_000
        pdf_text = ""
        text_ok = False
        if ff_pdf.exists():
            doc = fitz.open(str(ff_pdf))
            pdf_text = "\n".join(page.get_text("text") for page in doc)
            doc.close()
            norm = " ".join(pdf_text.split())
            has_all = all(s in norm for s in must_have)
            lacks_bad = all(b not in norm for b in must_not)
            text_ok = has_all and lacks_bad
        ok_fig = parity_ok and text_ok
        checks.append(
            CheckResult(
                f"P4A-FIG0{fig_num}",
                "PASS" if ok_fig else "FAIL",
                (
                    f"Fig {fig_num} PNG/PDF valid & parity OK ({ff_png.stat().st_size:,} B); "
                    f"PDF text checks={must_have}"
                )
                if ok_fig
                else f"Fig {fig_num} failed: parity={parity_ok}, text_ok={text_ok}",
            )
        )

    return checks


def main() -> int:
    checks = run_checks()
    print("HARP Phase 4A Data, Table & Figure Validation")
    print("=" * 78)
    fails = 0
    for c in checks:
        if c.status != "PASS":
            fails += 1
        print(f"{c.check_id:<18} {c.status:<6} {c.detail}")
    print("=" * 78)
    print(f"Summary: total={len(checks)} | PASS={len(checks) - fails} | FAIL={fails}")
    return 1 if fails else 0


if __name__ == "__main__":
    raise SystemExit(main())
