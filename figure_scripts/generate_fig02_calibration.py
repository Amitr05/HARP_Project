"""
generate_fig02_calibration.py — Manuscript Figure 2: System-1 Reliability and Calibration
=========================================================================================

Generates:
  • final_figures/fig02.png  (300 DPI)
  • final_figures/fig02.pdf  (vector PDF, embedded TrueType fonts via pdf.fonttype=42)

Canonical Sources (enforced via validate_figure_data allowlist):
  • generated_outputs/csv_v4_resolved/heldout_item_table.csv
  • original_logs/route_v3.json
  • original_logs/route_v3_rows.jsonl
  • original_logs/s1_selection.json

Provenance & Validation Notes:
  • Uses ONLY the ORIGINAL PRESERVED RUN: canonical sentiment System-1 model is NB-count
    (NOT experimental-branch LR-tfidf-C3), with R1 accuracy = 110/243 = 0.4527,
    10-bin ECE = 0.0484, and Brier score = 0.1907.
  • System-1 model selection is family-specific across all 6 task families
    (verified 1-to-1 between s1_selection.json and route_v3.json["_s1_selection"]).
  • Because route_v3_rows.jsonl omits per-item s1_conf, item-level confidence values
    are read directly from heldout_item_table.csv without refitting any model, and
    all 243 (id, s1_correct) pairs are cross-checked against R1 always-S1 rows.
  • Plots scatter markers only (no connecting lines) on [-0.05, 1.05]^2 with 1:1
    aspect ratio, marker area strictly proportional to bin count n, non-overlapping
    n={count} annotations, sample-size legend (n=5, n=25, n=75), and metrics card.
"""

from __future__ import annotations

import math
import sys
from dataclasses import dataclass
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import fig_style_and_io as fstyle  # noqa: E402
import validate_figure_data as vdata  # noqa: E402


EXPECTED_N_ITEMS = 243
EXPECTED_S1_CORRECT = 110
EXPECTED_ECE = 0.0484
EXPECTED_BRIER = 0.1907
EXPECTED_EMPTY_BIN_IDX = 2  # [0.2, 0.3)

EXPECTED_FAMILY_MODELS: dict[str, str] = {
    "intent": "SVC-tfidf-C1-bal",
    "sentiment": "NB-count",
    "nli": "LR-tfidf-C3-bal",
    "multihop": "LR-tfidf-C3-bal",
    "factoid": "LR-tfidf-C30",
    "math": "LR-tfidf-C3",
}

EXPECTED_POPULATED_TRIPLES: list[tuple[float, float, int]] = [
    (0.020, 0.000, 35),
    (0.144, 0.200, 5),
    (0.356, 0.409, 44),
    (0.434, 0.286, 28),
    (0.553, 0.532, 77),
    (0.669, 0.703, 37),
    (0.759, 1.000, 3),
    (0.865, 1.000, 1),
    (0.973, 0.923, 13),
]

# Marker area strictly proportional to bin count n (points^2)
MARKER_AREA_SCALE = 5.5


@dataclass(frozen=True)
class CalibrationBin:
    bin_idx: int
    lo: float
    hi: float
    count: int
    mean_conf: float | None
    emp_acc: float | None
    abs_gap: float | None


def marker_area(n: int | np.ndarray) -> float | np.ndarray:
    """Return scatter marker area (pt^2) strictly proportional to bin count n."""
    return MARKER_AREA_SCALE * n


def load_and_validate_calibration(
    root: Path,
) -> tuple[list[CalibrationBin], float, float, float, int]:
    """Load canonical artifacts, run strict numerical checks, and return 10-bin stats."""
    held_rows = vdata.load_canonical_csv("generated_outputs/csv_v4_resolved/heldout_item_table.csv", root)
    route_v3 = vdata.load_canonical_json("original_logs/route_v3.json", root)
    route_rows = vdata.load_canonical_jsonl("original_logs/route_v3_rows.jsonl", root)
    s1_sel = vdata.load_canonical_json("original_logs/s1_selection.json", root)

    # 1. Verify family-specific System-1 selection (canonical sentiment model is NB-count)
    json_sel = route_v3.get("_s1_selection", {})
    if sorted(json_sel.keys()) != sorted(EXPECTED_FAMILY_MODELS.keys()):
        raise AssertionError(f"Unexpected _s1_selection keys: {sorted(json_sel.keys())}")
    for fam, expected_model in EXPECTED_FAMILY_MODELS.items():
        if json_sel.get(fam) != expected_model:
            raise AssertionError(f"route_v3 _s1_selection[{fam}]={json_sel.get(fam)!r} != {expected_model!r}")
        sel_file_model = s1_sel.get(fam, {}).get("selected")
        if sel_file_model != expected_model:
            raise AssertionError(f"s1_selection.json[{fam}].selected={sel_file_model!r} != {expected_model!r}")

    # 2. Validate heldout_item_table.csv (N = 243, finite s1_conf in [0, 1], binary s1_correct)
    if len(held_rows) != EXPECTED_N_ITEMS:
        raise AssertionError(f"Expected {EXPECTED_N_ITEMS} held-out rows, got {len(held_rows)}")

    held_by_id: dict[str, tuple[float, int, str]] = {}
    for row in held_rows:
        item_id = row["id"]
        if item_id in held_by_id:
            raise AssertionError(f"Duplicate item ID in heldout_item_table.csv: {item_id}")
        conf = float(row["s1_conf"])
        if not math.isfinite(conf) or not (0.0 <= conf <= 1.0):
            raise AssertionError(f"Invalid s1_conf {conf!r} for item {item_id}")
        raw_corr = row["s1_correct"].strip()
        if raw_corr not in ("0", "1"):
            raise AssertionError(f"Non-binary s1_correct {raw_corr!r} for item {item_id}")
        held_by_id[item_id] = (conf, int(raw_corr), row["family"])

    n_items = len(held_by_id)
    confs = np.array([v[0] for v in held_by_id.values()], dtype=float)
    corrs = np.array([v[1] for v in held_by_id.values()], dtype=int)

    n_correct = int(corrs.sum())
    if n_correct != EXPECTED_S1_CORRECT:
        raise AssertionError(f"Expected {EXPECTED_S1_CORRECT} S1 correct predictions, got {n_correct}")
    s1_acc = n_correct / n_items
    if round(s1_acc, 4) != 0.4527:
        raise AssertionError(f"Expected R1 accuracy 0.4527, got {s1_acc:.6f}")

    # 3. Cross-check all 243 (id, s1_correct) pairs against route_v3_rows.jsonl (R1 always-S1)
    r1_rows = [r for r in route_rows if r.get("policy") == "R1 always-S1"]
    if len(r1_rows) != EXPECTED_N_ITEMS:
        raise AssertionError(f"Expected {EXPECTED_N_ITEMS} R1 rows in route_v3_rows.jsonl, got {len(r1_rows)}")
    if any("s1_conf" in r for r in r1_rows):
        raise AssertionError("Unexpected s1_conf field found in route_v3_rows.jsonl")

    r1_by_id: dict[str, int] = {}
    for r in r1_rows:
        item_id = r["id"]
        if item_id in r1_by_id:
            raise AssertionError(f"Duplicate R1 item ID in route_v3_rows.jsonl: {item_id}")
        corr_val = r["correct"]
        if isinstance(corr_val, bool):
            corr_int = int(corr_val)
        elif corr_val in (0, 1):
            corr_int = int(corr_val)
        else:
            raise AssertionError(f"Non-binary R1 correct={corr_val!r} for {item_id}")
        if "s1_correct" in r and int(bool(r["s1_correct"])) != corr_int:
            raise AssertionError(f"R1 row {item_id} disagrees between correct and s1_correct")
        r1_by_id[item_id] = corr_int

    if set(r1_by_id.keys()) != set(held_by_id.keys()):
        raise AssertionError("ID set mismatch between heldout_item_table.csv and R1 route_v3_rows.jsonl")
    mismatches = [k for k, (_, h_corr, _) in held_by_id.items() if h_corr != r1_by_id[k]]
    if mismatches:
        raise AssertionError(f"s1_correct mismatches against R1 always-S1: {mismatches[:5]}")

    # 4. Recompute 10 equal-width bins, ECE, and Brier score
    bins: list[CalibrationBin] = []
    ece = 0.0
    for b in range(10):
        lo = b * 0.1
        hi = (b + 1) * 0.1
        if b < 9:
            mask = (confs >= lo) & (confs < hi)
        else:
            mask = (confs >= lo) & (confs <= hi)
        count = int(mask.sum())
        if count > 0:
            mean_conf = float(confs[mask].mean())
            emp_acc = float(corrs[mask].mean())
            gap = abs(emp_acc - mean_conf)
            ece += (count / n_items) * gap
        else:
            mean_conf = None
            emp_acc = None
            gap = None
        bins.append(CalibrationBin(b, lo, hi, count, mean_conf, emp_acc, gap))

    brier = float(np.mean((confs - corrs.astype(float)) ** 2))
    empty_indices = [b.bin_idx for b in bins if b.count == 0]
    if empty_indices != [EXPECTED_EMPTY_BIN_IDX]:
        raise AssertionError(f"Expected only empty bin [{EXPECTED_EMPTY_BIN_IDX}], got {empty_indices}")

    if round(ece, 4) != EXPECTED_ECE:
        raise AssertionError(f"Expected 10-bin ECE {EXPECTED_ECE:.4f}, got {ece:.6f}")
    if round(brier, 4) != EXPECTED_BRIER:
        raise AssertionError(f"Expected Brier {EXPECTED_BRIER:.4f}, got {brier:.6f}")

    # 5. Cross-check against route_v3.json["_calibration"]
    cal_json = route_v3["_calibration"]
    if abs(float(cal_json["ece_10bin"]) - EXPECTED_ECE) > 1e-6:
        raise AssertionError(f"route_v3 _calibration.ece_10bin mismatch: {cal_json['ece_10bin']}")
    if abs(float(cal_json["brier"]) - EXPECTED_BRIER) > 1e-6:
        raise AssertionError(f"route_v3 _calibration.brier mismatch: {cal_json['brier']}")

    populated = [b for b in bins if b.count > 0]
    recomp_triples = [
        (round(float(b.mean_conf), 3), round(float(b.emp_acc), 3), b.count)
        for b in populated
    ]
    if recomp_triples != EXPECTED_POPULATED_TRIPLES:
        raise AssertionError(
            f"Bin triples mismatch vs spec:\n  got: {recomp_triples}\n  exp: {EXPECTED_POPULATED_TRIPLES}"
        )

    json_triples = [tuple((round(float(c), 3), round(float(a), 3), int(n))) for c, a, n in cal_json["bins_conf_acc_n"]]
    if recomp_triples != json_triples:
        raise AssertionError(
            f"Bin triples mismatch vs route_v3.json:\n  got: {recomp_triples}\n  json: {json_triples}"
        )

    print("Validated Fig. 2 — Original-Run System-1 Calibration:")
    print(f"  N = {n_items} | S1 correct = {n_correct} | R1 accuracy = {s1_acc:.4f}")
    print(f"  Sentiment S1 model = {json_sel['sentiment']} (family selections matched 6/6)")
    print(f"  10-bin ECE = {ece:.6f} (4 d.p.: {ece:.4f}) | Brier = {brier:.6f} (4 d.p.: {brier:.4f})")
    print(f"  Empty bin  = [{EXPECTED_EMPTY_BIN_IDX * 0.1:.1f}, {(EXPECTED_EMPTY_BIN_IDX + 1) * 0.1:.1f})")
    print(f"  {'Bin':>11} | {'n':>3} | {'MeanConf':>8} | {'EmpAcc':>8} | {'|Gap|':>8}")
    for b in bins:
        rng = f"[{b.lo:.1f}, {b.hi:.1f}" + ("]" if b.bin_idx == 9 else ")")
        if b.count > 0:
            print(f"  {rng:>11} | {b.count:>3d} | {b.mean_conf:>8.4f} | {b.emp_acc:>8.4f} | {b.abs_gap:>8.4f}")
        else:
            print(f"  {rng:>11} | {b.count:>3d} | {'--':>8} | {'--':>8} | {'--':>8}")

    return bins, ece, brier, s1_acc, n_items


def render_fig02(
    bins: list[CalibrationBin],
    ece: float,
    brier: float,
    n_items: int,
    out_stem: Path,
) -> tuple[Path, Path]:
    """Render publication-quality Figure 2 and export 300-DPI PNG + vector PDF."""
    fstyle.configure_rcparams()

    fig, ax = plt.subplots(figsize=fstyle.CANVAS_FIG2, facecolor=fstyle.CLR_BACKGROUND)
    fig.subplots_adjust(left=0.145, right=0.965, top=0.845, bottom=0.125)
    fstyle.setup_axes(ax, grid=True, grid_axis="both", open_spines=True)

    # Alternating subtle vertical bands over [0.0, 1.0] to delineate the 10 equal-width bins
    for b in range(10):
        if b % 2 == 1:
            ax.axvspan(b / 10.0, (b + 1) / 10.0, color=fstyle.CLR_BIN_ODD_BAND, zorder=0)

    # Perfect-calibration y = x dashed diagonal
    ax.plot(
        [0.0, 1.0],
        [0.0, 1.0],
        linestyle="--",
        linewidth=1.4,
        color="#374151",
        zorder=2,
    )

    populated = [b for b in bins if b.count > 0]
    xs = np.array([b.mean_conf for b in populated], dtype=float)
    ys = np.array([b.emp_acc for b in populated], dtype=float)
    ns = np.array([b.count for b in populated], dtype=int)

    # Scatter markers only (zero connecting line between adjacent bins)
    ax.scatter(
        xs,
        ys,
        s=marker_area(ns),
        color=fstyle.CLR_CALIB_MARKER_FILL,
        edgecolor=fstyle.CLR_CALIB_MARKER_EDGE,
        linewidth=1.15,
        alpha=0.88,
        zorder=4,
    )

    # Tuned n={count} annotation offsets for original-run bin coordinates
    label_offsets: dict[int, tuple[float, float, str, str]] = {
        0: (0.044, 0.000, "left", "center"),     # (0.020, 0.000, n=35): clear right of circle & below y=x
        1: (-0.020, 0.026, "right", "bottom"),   # (0.144, 0.200, n=5): clear upper-left above y=x
        3: (-0.032, 0.034, "right", "bottom"),   # (0.356, 0.409, n=44): clear upper-left above circle & y=x
        4: (-0.028, -0.034, "right", "top"),     # (0.434, 0.286, n=28): lower-left of circle, well clear of legend
        5: (-0.042, 0.044, "right", "bottom"),   # (0.553, 0.532, n=77): clear upper-left outside largest circle
        6: (-0.032, 0.034, "right", "bottom"),   # (0.669, 0.703, n=37): clear upper-left above y=x
        7: (-0.012, -0.026, "center", "top"),    # (0.759, 1.000, n=3): safely below top border & y=1.000
        8: (0.000, -0.028, "center", "top"),     # (0.865, 1.000, n=1): safely below top border, between n=3 & n=13
        9: (-0.008, -0.032, "center", "top"),    # (0.973, 0.923, n=13): cleanly below circle & inside right border
    }
    for b in populated:
        dx, dy, ha, va = label_offsets[b.bin_idx]
        ax.text(
            float(b.mean_conf) + dx,
            float(b.emp_acc) + dy,
            f"n={b.count}",
            ha=ha,
            va=va,
            fontsize=8.3,
            color=fstyle.CLR_PRIMARY_INK,
            bbox=dict(
                boxstyle="round,pad=0.10",
                facecolor=fstyle.CLR_BACKGROUND,
                edgecolor="none",
                alpha=0.80,
            ),
            zorder=5,
        )

    # Square 1:1 plot with [-0.05, 1.05] padding so extreme markers never clip
    ax.set_xlim(-0.05, 1.05)
    ax.set_ylim(-0.05, 1.05)
    ax.set_aspect("equal", adjustable="box")
    ticks = [0.0, 0.2, 0.4, 0.6, 0.8, 1.0]
    tick_labels = ["0.0", "0.2", "0.4", "0.6", "0.8", "1.0"]
    ax.set_xticks(ticks)
    ax.set_xticklabels(tick_labels, fontsize=fstyle.FONTSIZE_TICK)
    ax.set_yticks(ticks)
    ax.set_yticklabels(tick_labels, fontsize=fstyle.FONTSIZE_TICK)
    ax.set_xlabel("Mean predicted confidence", fontsize=fstyle.FONTSIZE_AXIS_LABEL, labelpad=7)
    ax.set_ylabel("Empirical accuracy", fontsize=fstyle.FONTSIZE_AXIS_LABEL, labelpad=7)

    # Unobtrusive upper-left metrics card
    empty_bins = [f"[{b.lo:.1f}, {b.hi:.1f})" for b in bins if b.count == 0]
    metrics_text = (
        f"N = {n_items}\n"
        f"10-bin ECE = {ece:.4f}\n"
        f"Brier score = {brier:.4f}\n"
        f"Empty bin = {', '.join(empty_bins)}"
    )
    ax.text(
        0.035,
        0.965,
        metrics_text,
        transform=ax.transAxes,
        ha="left",
        va="top",
        fontsize=8.6,
        linespacing=1.42,
        color=fstyle.CLR_PRIMARY_INK,
        bbox=dict(
            boxstyle="round,pad=0.45",
            facecolor="#F8FAFC",
            edgecolor=fstyle.CLR_GRID_SUBTLE,
            linewidth=0.95,
        ),
        zorder=6,
    )

    # Legend: y=x diagonal + proportional marker-size references (n=5, n=25, n=75)
    legend_handles = [
        Line2D(
            [0],
            [0],
            linestyle="--",
            color="#374151",
            linewidth=1.4,
            label="Perfect calibration ($y = x$)",
        ),
        ax.scatter(
            [],
            [],
            s=marker_area(5),
            color=fstyle.CLR_CALIB_MARKER_FILL,
            edgecolor=fstyle.CLR_CALIB_MARKER_EDGE,
            linewidth=1.15,
            alpha=0.88,
            label="Bin count  n = 5",
        ),
        ax.scatter(
            [],
            [],
            s=marker_area(25),
            color=fstyle.CLR_CALIB_MARKER_FILL,
            edgecolor=fstyle.CLR_CALIB_MARKER_EDGE,
            linewidth=1.15,
            alpha=0.88,
            label="Bin count  n = 25",
        ),
        ax.scatter(
            [],
            [],
            s=marker_area(75),
            color=fstyle.CLR_CALIB_MARKER_FILL,
            edgecolor=fstyle.CLR_CALIB_MARKER_EDGE,
            linewidth=1.15,
            alpha=0.88,
            label="Bin count  n = 75",
        ),
    ]
    leg = ax.legend(
        handles=legend_handles,
        loc="lower right",
        frameon=True,
        facecolor=fstyle.CLR_BACKGROUND,
        edgecolor=fstyle.CLR_GRID_SUBTLE,
        fontsize=8.3,
        labelspacing=1.65,
        borderpad=1.15,
        handletextpad=0.95,
        framealpha=0.95,
    )
    leg.set_zorder(6)
    for txt in leg.get_texts():
        txt.set_color(fstyle.CLR_PRIMARY_INK)

    # Concise figure title and subtitle
    fig.suptitle(
        "System-1 Confidence Reliability Diagram",
        x=0.545,
        y=0.955,
        fontsize=fstyle.FONTSIZE_TITLE,
        fontweight="bold",
        color=fstyle.CLR_PRIMARY_INK,
    )
    fig.text(
        0.545,
        0.900,
        f"{n_items} held-out items; 10 equal-width bins; ECE = {ece:.4f}, Brier = {brier:.4f}",
        ha="center",
        va="center",
        fontsize=9.2,
        color=fstyle.CLR_SECONDARY_INK,
    )

    return fstyle.save_figure(fig, out_stem, dpi=fstyle.DPI, close=True)


def main() -> int:
    root = fstyle.repo_root()
    bins, ece, brier, _acc, n_items = load_and_validate_calibration(root)
    out_stem = root / "final_figures" / "fig02"
    png_path, pdf_path = render_fig02(bins, ece, brier, n_items, out_stem)
    print(
        f"Exported Figure 2:\n"
        f"  PNG: {png_path} ({png_path.stat().st_size:,} B)\n"
        f"  PDF: {pdf_path} ({pdf_path.stat().st_size:,} B)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
