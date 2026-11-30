"""
generate_fig08_failure_analysis.py — Manuscript Figure 8: Failure Counts & Unmeasured Modes
=============================================================================================

Generates:
  • final_figures/fig08.png  (300 DPI)
  • final_figures/fig08.pdf  (vector PDF, embedded TrueType fonts via pdf.fonttype=42)

Canonical Sources (enforced via validate_figure_data allowlist):
  • generated_outputs/csv_v4_resolved/fig11_failure_counts.csv
  • original_logs/route_v3_rows.jsonl
  • generated_outputs/csv_v4_resolved/heldout_item_table.csv
  • generated_outputs/analysis/violations_offline.json

Scientific & Denominator Integrity Notes:
  • Preserves exact canonical non-additive failure taxonomy across four visually
    separated groups with distinct denominators:
      - Group A (N = 243 items): Standalone S1 (133), standalone S2 (38), HTTP 503 (12 ⊂ 38).
      - Group B (N = 243 items): H3d unnecessary escalations (87 = 70 S2-right + 17 S2-wrong),
        S2 wrong on routed-S2 (31 = 17 S1-right + 14 S1-wrong; 17-case overlap with 87),
        missed escalations (5); exact H3d error conservation 5 + 31 = 36 = 243 - 207.
      - Group C (N = 729 contract rows = 243 × 3 contracts): Counterfactual violations if
        admissibility gate is removed (28 H3d S1-routed items × 2 non-label contracts = 56/729),
        contrasted explicitly with active-gate HARP = 0/729 (R0=0, R1=486, R5=94).
      - Group D (Unmeasured): Out-of-domain and hybrid seam errors are blank/empty in CSV
        and rendered strictly as compact dashed grey status badges (never numeric 0).
"""

from __future__ import annotations

import sys
from dataclasses import dataclass
from pathlib import Path

import matplotlib.pyplot as plt

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import fig_style_and_io as fstyle  # noqa: E402
import validate_figure_data as vdata  # noqa: E402


N_ITEMS = 243
N_CONTRACT_ROWS = 729
CONTRACTS_PER_ITEM = 3
TOL_PCT = 0.1


@dataclass(frozen=True)
class FailureEntry:
    csv_category: str
    display_label: str
    group: str
    count: int | None
    denom: int | None
    pct: float | None
    color: str
    annotation: str


def load_and_validate_failures(root: Path) -> list[FailureEntry]:
    """Load canonical inputs, recompute all counts/overlaps/conservation, and verify fig11 CSV."""
    csv_rows = vdata.load_canonical_csv("generated_outputs/csv_v4_resolved/fig11_failure_counts.csv", root)
    route_rows = vdata.load_canonical_jsonl("original_logs/route_v3_rows.jsonl", root)
    held_rows = vdata.load_canonical_csv("generated_outputs/csv_v4_resolved/heldout_item_table.csv", root)
    viol_json = vdata.load_canonical_json("generated_outputs/analysis/violations_offline.json", root)

    if len(held_rows) != N_ITEMS:
        raise AssertionError(f"Expected {N_ITEMS} held-out items, got {len(held_rows)}")
    if len(route_rows) != 7 * N_ITEMS:
        raise AssertionError(f"Expected 1,701 rows in route_v3_rows.jsonl, got {len(route_rows)}")
    if len(csv_rows) != 9:
        raise AssertionError(f"Expected 9 rows in fig11_failure_counts.csv, got {len(csv_rows)}")

    pol_by_id: dict[str, dict[str, dict]] = {}
    for row in route_rows:
        pol_by_id.setdefault(row["policy"], {})[row["id"]] = row

    h3d_key = "H3d HARP-v3 + difficulty gate (nested)"
    r0_key = "R0 always-S2"
    r1_key = "R1 always-S1"
    held_ids = {r["id"] for r in held_rows}
    if set(pol_by_id[h3d_key].keys()) != held_ids:
        raise AssertionError("Item ID mismatch between heldout_item_table.csv and H3d JSONL")

    # 1. Group A recomputations (N = 243)
    s1_wrong = sum(1 for r in held_rows if int(r["s1_correct"]) == 0)
    s2_wrong = sum(1 for r in held_rows if int(r["s2_correct"]) == 0)
    s2_503 = sum(1 for r in held_rows if int(r["s2_error"]) == 1)

    # Verify HTTP 503 subset relationship: every HTTP 503 is in the 38 S2 errors
    non_error_503 = [r["id"] for r in held_rows if int(r["s2_error"]) == 1 and int(r["s2_correct"]) != 0]
    if non_error_503:
        raise AssertionError(f"HTTP 503 items not marked s2_correct==0: {non_error_503}")
    # Also cross-check against R1 & R0 JSONL
    if sum(1 for r in pol_by_id[r1_key].values() if not r["correct"]) != s1_wrong:
        raise AssertionError("R1 JSONL errors disagree with heldout_item_table.csv s1_correct")
    if sum(1 for r in pol_by_id[r0_key].values() if not r["correct"]) != s2_wrong:
        raise AssertionError("R0 JSONL errors disagree with heldout_item_table.csv s2_correct")

    # 2. Group B recomputations (H3d on N = 243) & exact 17-case overlap & conservation
    h3d_correct_total = sum(1 for r in held_rows if pol_by_id[h3d_key][r["id"]]["correct"])
    h3d_missed = sum(
        1 for r in held_rows
        if pol_by_id[h3d_key][r["id"]]["route"] == "S1" and not pol_by_id[h3d_key][r["id"]]["correct"]
    )
    h3d_unnec = sum(
        1 for r in held_rows
        if pol_by_id[h3d_key][r["id"]]["route"] == "S2" and int(r["s1_correct"]) == 1
    )
    h3d_s2_wrong = sum(
        1 for r in held_rows
        if pol_by_id[h3d_key][r["id"]]["route"] == "S2" and not pol_by_id[h3d_key][r["id"]]["correct"]
    )

    unnec_s2_right = sum(
        1 for r in held_rows
        if pol_by_id[h3d_key][r["id"]]["route"] == "S2" and int(r["s1_correct"]) == 1 and int(r["s2_correct"]) == 1
    )
    unnec_s2_wrong_overlap = sum(
        1 for r in held_rows
        if pol_by_id[h3d_key][r["id"]]["route"] == "S2" and int(r["s1_correct"]) == 1 and int(r["s2_correct"]) == 0
    )
    s2_wrong_s1_wrong = sum(
        1 for r in held_rows
        if pol_by_id[h3d_key][r["id"]]["route"] == "S2" and int(r["s1_correct"]) == 0 and int(r["s2_correct"]) == 0
    )

    if (unnec_s2_right, unnec_s2_wrong_overlap) != (70, 17) or unnec_s2_right + unnec_s2_wrong_overlap != h3d_unnec:
        raise AssertionError(
            f"17-case overlap mismatch: right={unnec_s2_right}, overlap={unnec_s2_wrong_overlap}, total={h3d_unnec}"
        )
    if unnec_s2_wrong_overlap + s2_wrong_s1_wrong != h3d_s2_wrong:
        raise AssertionError("H3d routed-S2 wrong decomposition failed")
    if h3d_missed + h3d_s2_wrong != 36 or N_ITEMS - h3d_correct_total != 36 or h3d_correct_total != 207:
        raise AssertionError(
            f"H3d error conservation failed: missed={h3d_missed}, s2_wrong={h3d_s2_wrong}, correct={h3d_correct_total}"
        )

    # 3. Group C recomputation & violations_offline.json verification (N = 729 contract rows)
    h3d_s1_items = sum(1 for r in held_rows if pol_by_id[h3d_key][r["id"]]["route"] == "S1")
    h3d_s2_items = sum(1 for r in held_rows if pol_by_id[h3d_key][r["id"]]["route"] == "S2")
    if h3d_s1_items != 28 or h3d_s1_items + h3d_s2_items != N_ITEMS:
        raise AssertionError(f"Unexpected H3d S1-routed count: {h3d_s1_items}")

    non_label_contracts = CONTRACTS_PER_ITEM - 1  # label_rationale, free_form
    no_gate_violations = h3d_s1_items * non_label_contracts
    if no_gate_violations != 56:
        raise AssertionError(f"Expected 56 counterfactual violations (28 x 2), got {no_gate_violations}")

    if viol_json.get("rows") != N_CONTRACT_ROWS:
        raise AssertionError(f"violations_offline.json rows={viol_json.get('rows')} != {N_CONTRACT_ROWS}")
    v_pols = viol_json["policies"]
    if (
        v_pols["R0 always-S2"]["violations"] != 0
        or v_pols["R1 always-S1"]["violations"] != 486
        or v_pols["R5 confidence-only (fixed 0.65)"]["violations"] != 94
        or v_pols["HARP"]["violations"] != 0
    ):
        raise AssertionError(f"Unexpected offline violations in violations_offline.json: {v_pols}")

    # 4. Cross-check all 9 CSV rows strictly (never coerce empty strings to 0)
    csv_by_cat = {r["category"]: r["count"] for r in csv_rows}
    expected_counts = {
        "wrong System-1 answers (all items)": (s1_wrong, 133, 54.7),
        "wrong System-2 answers (all items)": (s2_wrong, 38, 15.6),
        "System-2 HTTP 503 failures": (s2_503, 12, 4.9),
        "HARP full: unnecessary escalations": (h3d_unnec, 87, 35.8),
        "HARP full: S2 wrong on routed-S2 items": (h3d_s2_wrong, 31, 12.8),
        "HARP full: missed escalations": (h3d_missed, 5, 2.1),
        "feasibility violations, no admissibility gate (rows)": (no_gate_violations, 56, 7.7),
    }
    for cat, (recomp_val, exp_val, exp_pct) in expected_counts.items():
        if cat not in csv_by_cat or int(csv_by_cat[cat]) != exp_val or recomp_val != exp_val:
            raise AssertionError(f"Mismatch for {cat}: recomp={recomp_val}, csv={csv_by_cat.get(cat)}, exp={exp_val}")
        denom = N_CONTRACT_ROWS if "729" in cat or "feasibility" in cat else N_ITEMS
        pct = 100.0 * recomp_val / denom
        if abs(pct - exp_pct) > TOL_PCT:
            raise AssertionError(f"Percentage mismatch for {cat}: {pct:.2f}% vs {exp_pct:.1f}%")

    for unmeas_cat in ("out-of-domain errors", "hybrid seam errors"):
        if unmeas_cat not in csv_by_cat or csv_by_cat[unmeas_cat].strip() != "":
            raise AssertionError(f"Expected empty string for unmeasured {unmeas_cat}, got {csv_by_cat.get(unmeas_cat)!r}")

    # Build ordered 9-row spec list (Prompt §3 order: 133, 38, 12; 87, 31, 5; 56; out-of-domain, hybrid seam)
    entries = [
        FailureEntry(
            "wrong System-1 answers (all items)", "Wrong System-1 answers", "A",
            s1_wrong, N_ITEMS, 100.0 * s1_wrong / N_ITEMS, fstyle.CLR_R1,
            f"{s1_wrong} ({100.0 * s1_wrong / N_ITEMS:.1f}%)",
        ),
        FailureEntry(
            "wrong System-2 answers (all items)", "Wrong System-2 answers", "A",
            s2_wrong, N_ITEMS, 100.0 * s2_wrong / N_ITEMS, fstyle.CLR_R0,
            f"{s2_wrong} ({100.0 * s2_wrong / N_ITEMS:.1f}% — includes {s2_503} HTTP 503 failures)",
        ),
        FailureEntry(
            "System-2 HTTP 503 failures", "System-2 HTTP 503 failures", "A",
            s2_503, N_ITEMS, 100.0 * s2_503 / N_ITEMS, fstyle.CLR_ERROR_DARK,
            f"{s2_503} ({100.0 * s2_503 / N_ITEMS:.1f}% — subset of {s2_wrong} S2 errors)",
        ),
        FailureEntry(
            "HARP full: unnecessary escalations", "Unnecessary escalations", "B",
            h3d_unnec, N_ITEMS, 100.0 * h3d_unnec / N_ITEMS, fstyle.CLR_H1,
            f"{h3d_unnec} ({100.0 * h3d_unnec / N_ITEMS:.1f}% — {unnec_s2_right} + {unnec_s2_wrong_overlap} overlap)",
        ),
        FailureEntry(
            "HARP full: S2 wrong on routed-S2 items", "S2 wrong on routed-S2 items", "B",
            h3d_s2_wrong, N_ITEMS, 100.0 * h3d_s2_wrong / N_ITEMS, fstyle.CLR_H3D,
            f"{h3d_s2_wrong} ({100.0 * h3d_s2_wrong / N_ITEMS:.1f}% — incl. {unnec_s2_wrong_overlap} overlap w/ unnec.)",
        ),
        FailureEntry(
            "HARP full: missed escalations", "Missed escalations", "B",
            h3d_missed, N_ITEMS, 100.0 * h3d_missed / N_ITEMS, fstyle.CLR_H3,
            f"{h3d_missed} ({100.0 * h3d_missed / N_ITEMS:.1f}% — {h3d_missed}+{h3d_s2_wrong}=36 total H3d errors)",
        ),
        FailureEntry(
            "feasibility violations, no admissibility gate (rows)", "Violations if gate removed", "C",
            no_gate_violations, N_CONTRACT_ROWS, 100.0 * no_gate_violations / N_CONTRACT_ROWS, fstyle.CLR_ERROR_DARK,
            f"{no_gate_violations} ({100.0 * no_gate_violations / N_CONTRACT_ROWS:.1f}% of 729; active gate = 0/729)",
        ),
        FailureEntry(
            "out-of-domain errors", "Out-of-domain errors", "D",
            None, None, None, "#9CA3AF",
            "Not measured",
        ),
        FailureEntry(
            "hybrid seam errors", "Hybrid seam errors", "D",
            None, None, None, "#9CA3AF",
            "Not measured",
        ),
    ]

    print("Validated Fig. 8 — Failure Counts, Subsets & Conservation:")
    print(f"  Group A: S1 wrong={s1_wrong}/243 (54.7%), S2 wrong={s2_wrong}/243 (15.6%), HTTP 503={s2_503}/243 (4.9%; subset check=OK)")
    print(f"  Group B: Unnec={h3d_unnec}/243 (35.8% = {unnec_s2_right}+{unnec_s2_wrong_overlap}), S2 wrong routed={h3d_s2_wrong}/243 (12.8%), Missed={h3d_missed}/243 (2.1%)")
    print(f"  Conservation: {h3d_missed} + {h3d_s2_wrong} = 36 = 243 - {h3d_correct_total}")
    print(f"  Group C: Counterfactual no-gate={no_gate_violations}/729 (7.7% = {h3d_s1_items}x2); active HARP=0/729, R0=0, R1=486, R5=94")
    print("  Group D: out-of-domain errors='', hybrid seam errors='' (unmeasured)")
    return entries


def render_fig08(entries: list[FailureEntry], out_stem: Path) -> tuple[Path, Path]:
    """Render Figure 8 grouped horizontal bar chart and export 300-DPI PNG + vector PDF."""
    fstyle.configure_rcparams()

    fig, ax = plt.subplots(figsize=fstyle.CANVAS_FIG8, facecolor=fstyle.CLR_BACKGROUND)
    fig.subplots_adjust(left=0.305, right=0.985, top=0.815, bottom=0.195)
    fstyle.setup_axes(ax, grid=True, grid_axis="x", open_spines=True)

    # Explicit vertical coordinates creating cleanly separated Group A, B, C, D bands
    y_rows = [1.00, 1.90, 2.80, 4.75, 5.65, 6.55, 8.50, 10.45, 11.35]
    dividers = [3.55, 7.30, 9.25]
    group_headers = [
        (0.25, "A — Standalone Model Errors (N = 243 items)"),
        (4.00, "B — H3d Routing Outcomes (N = 243 items)"),
        (7.75, "C — Counterfactual Contract Violations (N = 729 contract rows)"),
        (9.70, "D — Unmeasured Categories"),
    ]

    # Subtle light background shading for Group C (different denominator) and Group D (unmeasured)
    ax.axhspan(7.30, 9.25, color="#FEF2F2", alpha=0.35, zorder=0)
    ax.axhspan(9.25, 11.95, color="#F9FAFB", alpha=0.95, zorder=0)

    for yd in dividers:
        ax.axhline(yd, color=fstyle.CLR_GRID_SUBTLE, linestyle="--", linewidth=0.9, zorder=1)

    for yh, title_txt in group_headers:
        ax.text(
            2.2,
            yh,
            title_txt,
            ha="left",
            va="center",
            fontsize=8.1,
            fontweight="bold",
            color=fstyle.CLR_PRIMARY_INK,
            bbox=dict(boxstyle="round,pad=0.10", facecolor=fstyle.CLR_BACKGROUND, edgecolor="none", alpha=0.85),
            zorder=5,
        )

    bar_h = 0.54
    for y, entry in zip(y_rows, entries):
        if entry.count is not None:
            ax.barh(
                y,
                entry.count,
                height=bar_h,
                color=entry.color,
                edgecolor="none",
                alpha=0.92,
                zorder=3,
            )
            ax.text(
                entry.count + 2.2,
                y,
                entry.annotation,
                ha="left",
                va="center",
                fontsize=7.6,
                color=fstyle.CLR_PRIMARY_INK,
                zorder=5,
            )
        else:
            # Compact fixed-width dashed grey status badge (pill bbox never encodes a count)
            ax.text(
                3.0,
                y,
                entry.annotation,
                ha="left",
                va="center",
                fontsize=7.4,
                style="italic",
                color=fstyle.CLR_SECONDARY_INK,
                bbox=dict(
                    boxstyle="round,pad=0.28,rounding_size=0.25",
                    facecolor="#F3F4F6",
                    edgecolor="#9CA3AF",
                    linestyle="--",
                    linewidth=1.0,
                ),
                zorder=5,
            )

    ax.text(
        31.0,
        0.5 * (y_rows[-2] + y_rows[-1]),
        "No held-out OOD or hybrid observations.",
        ha="left",
        va="center",
        fontsize=7.5,
        style="italic",
        color=fstyle.CLR_SECONDARY_INK,
        zorder=5,
    )

    ax.set_xlim(0, 165)
    ax.set_ylim(11.95, -0.25)
    ax.set_yticks(y_rows)
    ax.set_yticklabels([e.display_label for e in entries], fontsize=8.6, color=fstyle.CLR_PRIMARY_INK)
    ax.set_xticks([0, 25, 50, 75, 100, 125, 150])
    ax.set_xticklabels(["0", "25", "50", "75", "100", "125", "150"], fontsize=8.8)
    ax.set_xlabel("Observed count (items out of 243 in Groups A–B; contract rows out of 729 in Group C)", fontsize=8.9, labelpad=6)

    # Concise publication title, subtitle, and structured non-additivity footer
    fig.suptitle(
        "Failure Counts and Unmeasured Error Categories",
        x=0.535,
        y=0.955,
        fontsize=fstyle.FONTSIZE_TITLE,
        fontweight="bold",
        color=fstyle.CLR_PRIMARY_INK,
    )
    fig.text(
        0.535,
        0.885,
        "Observed failure modes on 243 held-out items and offline contract violations over 729 rows",
        ha="center",
        va="center",
        fontsize=8.7,
        color=fstyle.CLR_SECONDARY_INK,
    )
    fig.text(
        0.515,
        0.015,
        (
            "Note: Non-additive counts. 12 HTTP 503s ⊂ 38 S2 errors; 87 unnecessary escalations overlap the 31 routed-S2 errors on 17 cases (5+31=36 H3d errors).\n"
            "Row 7 is counterfactual (gate removed: 28 S1-routed × 2 contracts; active H3d = 0/729). Rows 8–9 are unmeasured, not zero."
        ),
        ha="center",
        va="bottom",
        fontsize=6.9,
        linespacing=1.35,
        color=fstyle.CLR_SECONDARY_INK,
    )

    return fstyle.save_figure(fig, out_stem, dpi=fstyle.DPI, close=True)


def main() -> int:
    root = fstyle.repo_root()
    entries = load_and_validate_failures(root)
    out_stem = root / "final_figures" / "fig08"
    png_path, pdf_path = render_fig08(entries, out_stem)
    print(
        f"Exported Figure 8:\n"
        f"  PNG: {png_path} ({png_path.stat().st_size:,} B)\n"
        f"  PDF: {pdf_path} ({pdf_path.stat().st_size:,} B)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
