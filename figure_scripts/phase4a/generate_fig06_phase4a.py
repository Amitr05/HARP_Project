"""
generate_fig06_cost_accuracy.py — Manuscript Figure 6: Cost vs. Accuracy & Pareto Frontier
==========================================================================================

Generates:
  • final_figures/fig06.png  (300 DPI)
  • final_figures/fig06.pdf  (vector PDF, embedded TrueType fonts via pdf.fonttype=42)

Canonical Sources (enforced via validate_figure_data allowlist):
  • generated_outputs/csv_v4_resolved/fig03_cost_accuracy.csv
  • original_logs/route_v3.json

Provenance, Cost Model & Frontier Semantics:
  • Uses ONLY the ORIGINAL PRESERVED RUN (`N = 243` held-out items; sentiment S1 = `NB-count`).
  • Cost values are counterfactual price-table estimates (not observed billed API spend):
      - Cheap S2 model list price: $0.25 / 1M input tokens, $1.50 / 1M output tokens
      - Local System-1 inference: $0
      - Failed S2 HTTP 503 calls (12/243 in R0): $0
  • Mathematically recomputes nondominated Pareto sets (excluding unattainable ORC):
      - All evaluated routing policies {R1, H1, H3, H3d, R5, R0}: nondominated = [R1, H1, H3, H3d, R5],
        with R0 strictly dominated by H3, H3d, and R5.
      - Contract-feasible routing policies {R1, H1, H3, H3d, R0} (excluding contract-unchecked R5,
        which has 94/729 = 12.9% offline violations in Fig. 9): feasible frontier = [R1, H1, H3, H3d],
        and H3d -> R5 shown separately as a dashed unchecked extension.
  • Preserves exact cost coordinates (including H3 = $0.01800 vs. H3d = $0.01805) inside
    the zoomed inset with zero horizontal coordinate distortion.
"""

from __future__ import annotations

import sys
from dataclasses import dataclass
from pathlib import Path

import matplotlib.lines as mlines
import matplotlib.pyplot as plt
from mpl_toolkits.axes_grid1.inset_locator import mark_inset

import shutil

SCRIPT_DIR = Path(__file__).resolve().parent
ROOT_SCRIPTS_DIR = SCRIPT_DIR.parent
if str(ROOT_SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_SCRIPTS_DIR))

import fig_style_and_io as fstyle  # noqa: E402
import validate_figure_data as vdata  # noqa: E402


EXPECTED_N_ITEMS = 243
TOL = 1e-4

EXPECTED_POLICY_TABLE: dict[str, tuple[str, float, float, float, float, bool]] = {
    # short: (full_name, cost_per_1k_usd, accuracy, ci_lo, ci_hi, contract_feasible)
    "R1":  ("R1 always-S1",                         0.00000, 0.4527, 0.3909, 0.5144, True),
    "H1":  ("H1 legacy HARP (d<=0.45 & conf>=0.65)", 0.01745, 0.8395, 0.7901, 0.8889, True),
    "H3":  ("H3 HARP-v3 per-family conf (nested)",  0.01800, 0.8477, 0.8025, 0.8930, True),
    "H3d": ("H3d HARP-v3 + difficulty gate (nested)", 0.01805, 0.8519, 0.8066, 0.8971, True),
    "R5":  ("R5 global conf threshold (nested)",    0.01932, 0.8601, 0.8148, 0.9012, False),  # 94/729 offline violations
    "R0":  ("R0 always-S2",                         0.02150, 0.8436, 0.7984, 0.8889, True),
    "ORC": ("ORC oracle (not a policy)",            0.01138, 0.9424, 0.9136, 0.9712, False),  # unattainable upper bound
}


@dataclass(frozen=True)
class CostAccuracyPoint:
    short: str
    full_key: str
    cost: float
    accuracy: float
    ci_lo: float
    ci_hi: float
    lower_error: float
    upper_error: float
    s2_share: float
    contract_feasible: bool


def compute_pareto_frontier(candidates: list[CostAccuracyPoint]) -> list[CostAccuracyPoint]:
    """Return the nondominated min-cost / max-accuracy frontier ordered by ascending cost."""
    ordered = sorted(candidates, key=lambda p: (p.cost, -p.accuracy))
    frontier: list[CostAccuracyPoint] = []
    best_acc = -1.0
    for p in ordered:
        if p.accuracy > best_acc:
            frontier.append(p)
            best_acc = p.accuracy
    return frontier


def find_strict_dominators(target: CostAccuracyPoint, candidates: list[CostAccuracyPoint]) -> list[str]:
    """Return short codes of candidates that weakly improve both cost & accuracy and strictly improve at least one."""
    dominators: list[str] = []
    for cand in candidates:
        if cand.short == target.short:
            continue
        if (cand.cost <= target.cost and cand.accuracy >= target.accuracy) and (
            cand.cost < target.cost or cand.accuracy > target.accuracy
        ):
            dominators.append(cand.short)
    return dominators


def load_and_validate_cost_accuracy(
    root: Path,
) -> tuple[dict[str, CostAccuracyPoint], list[CostAccuracyPoint], list[CostAccuracyPoint]]:
    """Load canonical cost CSV + route_v3.json, run numeric checks, and compute Pareto frontiers."""
    csv_rows = vdata.load_canonical_csv("generated_outputs/csv_v4_resolved/fig03_cost_accuracy.csv", root)
    route_v3 = vdata.load_canonical_json("original_logs/route_v3.json", root)

    if route_v3.get("_s1_selection", {}).get("sentiment") != "NB-count":
        raise AssertionError("Expected canonical original run sentiment model NB-count")

    if len(csv_rows) != len(EXPECTED_POLICY_TABLE):
        raise AssertionError(f"Expected {len(EXPECTED_POLICY_TABLE)} rows in fig03_cost_accuracy.csv, got {len(csv_rows)}")

    csv_by_full: dict[str, dict[str, str]] = {}
    for row in csv_rows:
        pkey = row["policy"]
        if pkey in csv_by_full:
            raise AssertionError(f"Duplicate policy row in CSV: {pkey}")
        csv_by_full[pkey] = row

    points: dict[str, CostAccuracyPoint] = {}
    for short, (full_key, exp_cost, exp_acc, exp_lo, exp_hi, feasible) in EXPECTED_POLICY_TABLE.items():
        if full_key not in csv_by_full or full_key not in route_v3:
            raise AssertionError(f"Missing policy {full_key!r} in CSV or route_v3.json")

        c_row = csv_by_full[full_key]
        j_row = route_v3[full_key]
        if int(j_row["n"]) != EXPECTED_N_ITEMS:
            raise AssertionError(f"{short}: expected n={EXPECTED_N_ITEMS}, got {j_row['n']}")

        cost = float(c_row["cost_per_1k_usd"])
        acc = float(c_row["accuracy"])
        ci_lo = float(c_row["ci_lo"])
        ci_hi = float(c_row["ci_hi"])
        s2_share = float(c_row["s2_share"])

        j_cost = float(j_row["cost_per_1k_usd"])
        j_acc = float(j_row["accuracy"])
        j_lo, j_hi = float(j_row["accuracy_ci95"][0]), float(j_row["accuracy_ci95"][1])
        j_s2 = float(j_row["s2_share"])

        for name, a, b in [
            ("cost vs expected", cost, exp_cost),
            ("cost vs JSON", cost, j_cost),
            ("acc vs expected", acc, exp_acc),
            ("acc vs JSON", acc, j_acc),
            ("ci_lo vs expected", ci_lo, exp_lo),
            ("ci_lo vs JSON", ci_lo, j_lo),
            ("ci_hi vs expected", ci_hi, exp_hi),
            ("ci_hi vs JSON", ci_hi, j_hi),
            ("s2_share vs JSON", s2_share, j_s2),
        ]:
            if abs(a - b) > TOL:
                raise AssertionError(f"{short} {name}: {a:.6f} != {b:.6f}")

        if not (0.0 <= ci_lo <= acc <= ci_hi <= 1.0):
            raise AssertionError(f"{short}: accuracy {acc} outside CI [{ci_lo}, {ci_hi}]")

        lo_err = acc - ci_lo
        hi_err = ci_hi - acc
        if lo_err < 0.0 or hi_err < 0.0:
            raise AssertionError(f"{short}: negative error bar ({lo_err}, {hi_err})")

        points[short] = CostAccuracyPoint(
            short=short,
            full_key=full_key,
            cost=cost,
            accuracy=acc,
            ci_lo=ci_lo,
            ci_hi=ci_hi,
            lower_error=lo_err,
            upper_error=hi_err,
            s2_share=s2_share,
            contract_feasible=feasible,
        )

    # Recompute frontiers excluding unattainable ORC
    eval_policies = [p for p in points.values() if p.short != "ORC"]
    eval_frontier = compute_pareto_frontier(eval_policies)
    eval_frontier_names = [p.short for p in eval_frontier]
    if eval_frontier_names != ["R1", "H1", "H3", "H3d", "R5"]:
        raise AssertionError(f"Evaluated Pareto frontier mismatch: {eval_frontier_names}")

    feasible_policies = [p for p in eval_policies if p.contract_feasible]
    feasible_frontier = compute_pareto_frontier(feasible_policies)
    feasible_frontier_names = [p.short for p in feasible_frontier]
    if feasible_frontier_names != ["R1", "H1", "H3", "H3d"]:
        raise AssertionError(f"Contract-feasible Pareto frontier mismatch: {feasible_frontier_names}")

    if points["R5"].contract_feasible:
        raise AssertionError("R5 must remain flagged as contract_feasible=False")
    if "ORC" in eval_frontier_names or "ORC" in feasible_frontier_names:
        raise AssertionError("ORC must be excluded from all policy Pareto calculations")

    r0_dominators = find_strict_dominators(points["R0"], eval_policies)
    if sorted(r0_dominators) != sorted(["H3", "H3d", "R5"]):
        raise AssertionError(f"Unexpected R0 dominators: {r0_dominators}")

    print("Validated Fig. 6 — Counterfactual S2 Cost & Accuracy (N = 243):")
    print(f"  {'Pol':<4} {'Cost/1k':>9} {'Acc':>8} {'95% CI':>19} {'Err(-/+)':>19} {'Feasible':>9}")
    for short in fstyle.POLICY_ORDER:
        p = points[short]
        print(
            f"  {p.short:<4} ${p.cost:8.5f} {p.accuracy:8.4f} "
            f"[{p.ci_lo:.4f}, {p.ci_hi:.4f}] "
            f"(-{p.lower_error:.4f}/+{p.upper_error:.4f}) "
            f"{str(p.contract_feasible):>9}"
        )
    print(f"  Contract-feasible Pareto frontier (Part A): {feasible_frontier_names}")
    print(f"  Full evaluated nondominated set (excl. ORC): {eval_frontier_names} (R5 unchecked extension: H3d -> R5)")
    print(f"  R0 always-S2 strictly dominated in point estimates by: {r0_dominators}")
    return points, feasible_frontier, eval_frontier


def _draw_point(
    ax: plt.Axes,
    p: CostAccuracyPoint,
    *,
    markersize: float,
    linewidth: float = 1.35,
    capsize: float = 3.2,
) -> None:
    """Plot a policy point with shared Fig. 3 colors/markers and vertical asymmetric 95% CI."""
    ps = fstyle.POLICY_SPECS[p.short]
    is_orc = p.short == "ORC"

    mfc = ps["markerfacecolor"] if is_orc else ps["color"]
    mec = ps["markeredgecolor"] if is_orc else "#FFFFFF"
    mew = ps["markeredgewidth"] if is_orc else 0.75
    ecolor = ps["markeredgecolor"] if is_orc else ps["color"]

    eb = ax.errorbar(
        p.cost,
        p.accuracy,
        yerr=[[p.lower_error], [p.upper_error]],
        fmt=ps["marker"],
        markersize=markersize,
        color=mfc,
        markerfacecolor=mfc,
        markeredgecolor=mec,
        markeredgewidth=mew,
        ecolor=ecolor,
        elinewidth=linewidth,
        capsize=capsize,
        capthick=1.1,
        alpha=0.90 if is_orc else 0.95,
        zorder=3 if is_orc else 4,
    )
    for bar_line in eb[2]:
        bar_line.set_linestyle(":" if is_orc else "-")
        bar_line.set_alpha(0.75 if is_orc else 0.78)


def _draw_two_part_frontier(
    ax: plt.Axes,
    feasible_frontier: list[CostAccuracyPoint],
    r5_point: CostAccuracyPoint,
) -> None:
    """Draw Part A contract-feasible frontier [R1, H1, H3, H3d] and Part B unchecked extension H3d -> R5."""
    feas_x = [p.cost for p in feasible_frontier]
    feas_y = [p.accuracy for p in feasible_frontier]
    ax.plot(
        feas_x,
        feas_y,
        color=fstyle.CLR_H3D,
        linestyle="-",
        linewidth=1.35,
        alpha=0.68,
        zorder=2,
    )

    h3d = feasible_frontier[-1]
    ax.plot(
        [h3d.cost, r5_point.cost],
        [h3d.accuracy, r5_point.accuracy],
        color=fstyle.CLR_R5,
        linestyle="--",
        linewidth=1.40,
        alpha=0.82,
        zorder=2,
    )


def render_fig06(
    points: dict[str, CostAccuracyPoint],
    feasible_frontier: list[CostAccuracyPoint],
    out_stem: Path,
) -> tuple[Path, Path]:
    """Render publication-quality Figure 6 and export 300-DPI PNG + vector PDF."""
    fstyle.configure_rcparams()

    fig, ax = plt.subplots(figsize=fstyle.CANVAS_FIG6, facecolor=fstyle.CLR_BACKGROUND)
    fig.subplots_adjust(left=0.115, right=0.975, top=0.845, bottom=0.205)
    fstyle.setup_axes(ax, grid=True, grid_axis="both", open_spines=True)

    # Frontier lines: Part A (feasible) and Part B (unchecked H3d -> R5)
    _draw_two_part_frontier(ax, feasible_frontier, points["R5"])

    # Plot all 7 points with matching Fig. 3 colors & markers
    for short in fstyle.POLICY_ORDER:
        _draw_point(ax, points[short], markersize=7.6 if short != "ORC" else 7.8, linewidth=1.35, capsize=3.2)

    # Main-axes callouts for R1 and ORC (rightward/upper ORC avoids zoom box; upper-left open for legend)
    r1 = points["R1"]
    ax.annotate(
        f"R1 always-S1\n(${r1.cost:.5f}, {r1.accuracy:.3f})",
        xy=(r1.cost, r1.accuracy),
        xytext=(0.0014, 0.410),
        ha="left",
        va="center",
        fontsize=8.0,
        fontweight="bold",
        linespacing=1.18,
        color=fstyle.POLICY_SPECS["R1"]["color"],
        arrowprops=dict(arrowstyle="-", color=fstyle.POLICY_SPECS["R1"]["color"], lw=0.9, alpha=0.8),
        bbox=dict(boxstyle="round,pad=0.14", facecolor=fstyle.CLR_BACKGROUND, edgecolor="none", alpha=0.90),
        zorder=6,
    )

    orc = points["ORC"]
    ax.annotate(
        f"ORC — unattainable upper bound\n(${orc.cost:.5f}, {orc.accuracy:.3f})",
        xy=(orc.cost, orc.accuracy),
        xytext=(0.0132, 0.985),
        ha="left",
        va="center",
        fontsize=7.9,
        fontweight="bold",
        linespacing=1.18,
        color=fstyle.CLR_SECONDARY_INK,
        arrowprops=dict(arrowstyle="-", color=fstyle.CLR_ORC_EDGE, lw=0.95, alpha=0.85),
        bbox=dict(boxstyle="round,pad=0.18", facecolor="#F9FAFB", edgecolor="#D1D5DB", lw=0.85),
        zorder=6,
    )

    # Main axes limits, ticks, labels
    ax.set_xlim(-0.0012, 0.0230)
    ax.set_ylim(0.05, 1.04)
    ax.set_xticks([0.000, 0.005, 0.010, 0.015, 0.020])
    ax.set_xticklabels(["$0.000", "$0.005", "$0.010", "$0.015", "$0.020"], fontsize=fstyle.FONTSIZE_TICK)
    ax.set_yticks([0.2, 0.4, 0.6, 0.8, 1.0])
    ax.set_yticklabels(["0.2", "0.4", "0.6", "0.8", "1.0"], fontsize=fstyle.FONTSIZE_TICK)
    ax.set_xlabel(
        "Estimated S2 API Cost per 1,000 Decisions (USD, counterfactual list price)",
        fontsize=9.6,
        labelpad=7,
    )
    ax.set_ylabel("Routed accuracy (N = 243 held-out)", fontsize=fstyle.FONTSIZE_AXIS_LABEL, labelpad=6)

    # Zoomed inset in lower-right open quadrant [0.0154, 0.0225] x [0.755, 0.938]
    # Re-evaluated slightly around [0.0166, 0.0224] x [0.775, 0.915] so all 5 callouts & CI caps fit cleanly
    axins = ax.inset_axes([0.365, 0.065, 0.610, 0.485])
    axins.set_facecolor("#FCFCFD")
    _draw_two_part_frontier(axins, feasible_frontier, points["R5"])

    for short in ["H1", "H3", "H3d", "R5", "R0"]:
        _draw_point(axins, points[short], markersize=7.8, linewidth=1.40, capsize=3.3)

    # Preserve exact x coordinates (H3 = $0.01800, H3d = $0.01805) with non-overlapping callouts
    inset_callouts: dict[str, tuple[str, float, float, str, str, tuple[float, float] | None]] = {
        "H1":  ("H1\n($0.01745, 0.840)",                  0.01720, 0.840, "right",  "center", None),
        "H3d": ("H3d (feasible frontier)\n($0.01805, 0.852)", 0.01760, 0.920, "center", "center", (0.01806, 0.8545)),
        "H3":  ("H3\n($0.01800, 0.848)",                  0.01836, 0.777, "center", "center", (0.01798, 0.8455)),
        "R5":  ("R5 (unchecked ext.)\n($0.01932, 0.860)", 0.01962, 0.916, "left",   "center", None),
        "R0":  ("R0 (dominated)\n($0.02150, 0.844)",      0.02134, 0.777, "right",  "center", None),
    }
    for short, (label, tx, ty, ha, va, xy_override) in inset_callouts.items():
        p = points[short]
        col = fstyle.POLICY_SPECS[short]["color"]
        target_xy = xy_override if xy_override is not None else (p.cost, p.accuracy)
        axins.annotate(
            label,
            xy=target_xy,
            xytext=(tx, ty),
            ha=ha,
            va=va,
            fontsize=7.0,
            fontweight="bold",
            linespacing=1.15,
            color=col,
            arrowprops=dict(arrowstyle="-", color=col, lw=0.90, alpha=0.82, shrinkA=1, shrinkB=2),
            bbox=dict(boxstyle="round,pad=0.12", facecolor="#FFFFFF", edgecolor="none", alpha=0.92),
            zorder=6,
        )

    axins.set_xlim(0.0153, 0.0225)
    axins.set_ylim(0.754, 0.938)
    axins.set_xticks([0.016, 0.018, 0.020, 0.022])
    axins.set_xticklabels(["$0.016", "$0.018", "$0.020", "$0.022"], fontsize=7.5)
    axins.set_yticks([0.78, 0.82, 0.86, 0.90])
    axins.set_yticklabels(["0.78", "0.82", "0.86", "0.90"], fontsize=7.5)
    axins.tick_params(axis="both", colors="#374151", length=2.5, width=0.7)
    axins.grid(True, linestyle=":", linewidth=0.7, color=fstyle.CLR_GRID_FAINT, zorder=0)
    ins_title = axins.set_title(
        "Zoomed Cluster View (Exact Costs, 95% CIs)",
        fontsize=8.2,
        fontweight="bold",
        color=fstyle.CLR_PRIMARY_INK,
        pad=5,
    )
    ins_title.set_bbox(dict(boxstyle="round,pad=0.14", facecolor=fstyle.CLR_BACKGROUND, edgecolor="none", alpha=0.94))
    ins_title.set_zorder(7)
    for sp in axins.spines.values():
        sp.set_color("#94A3B8")
        sp.set_linewidth(0.95)

    mark_inset(ax, axins, loc1=1, loc2=2, fc="none", ec="#94A3B8", lw=0.95, ls="--")

    # Compact upper-left legend clearly separating frontier lines, feasible/unchecked/dominated/oracle roles
    legend_handles: list[mlines.Line2D] = [
        mlines.Line2D([], [], color=fstyle.CLR_H3D, linestyle="-", linewidth=1.45,
                      label="Contract-feasible frontier (R1–H3d)"),
        mlines.Line2D([], [], color=fstyle.CLR_R5, linestyle="--", linewidth=1.45,
                      label="Unchecked extension (H3d → R5)"),
    ]
    legend_label_map = {
        "R5": "R5 global (unchecked ext.)",
        "R0": "R0 always-S2 (Pareto-dominated)",
        "ORC": "ORC oracle (unattainable ref.)",
    }
    for short in fstyle.POLICY_ORDER:
        ps = fstyle.POLICY_SPECS[short]
        is_orc = short == "ORC"
        legend_handles.append(
            mlines.Line2D(
                [],
                [],
                color="none",
                linestyle="none",
                marker=ps["marker"],
                markersize=6.2,
                markerfacecolor=ps["markerfacecolor"] if is_orc else ps["color"],
                markeredgecolor=ps["markeredgecolor"] if is_orc else "#FFFFFF",
                markeredgewidth=1.25 if is_orc else 0.70,
                label=legend_label_map.get(short, ps["label"]),
            )
        )

    leg = ax.legend(
        handles=legend_handles,
        loc="upper left",
        frameon=True,
        facecolor=fstyle.CLR_BACKGROUND,
        edgecolor=fstyle.CLR_GRID_SUBTLE,
        fontsize=7.1,
        labelspacing=0.30,
        borderpad=0.45,
        handletextpad=0.55,
        handlelength=1.6,
        framealpha=0.95,
    )
    leg.set_zorder(7)
    for txt in leg.get_texts():
        txt.set_color(fstyle.CLR_PRIMARY_INK)

    # Concise academic title, subtitle, and counterfactual price/frontier disclosure footer
    fig.suptitle(
        "Counterfactual S2 Cost vs. Routed Accuracy (N = 243)",
        x=0.545,
        y=0.958,
        fontsize=fstyle.FONTSIZE_TITLE,
        fontweight="bold",
        color=fstyle.CLR_PRIMARY_INK,
    )
    fig.text(
        0.545,
        0.896,
        "Piecewise frontier connects evaluated policies only (intermediate costs unobserved); vertical bars show 95% CIs",
        ha="center",
        va="center",
        fontsize=8.6,
        color=fstyle.CLR_SECONDARY_INK,
    )
    fig.text(
        0.525,
        0.015,
        (
            "Cost note: Counterfactual price-table estimates ($0.25/1M input, $1.50/1M output tokens; local S1 & failed HTTP 503 calls = $0), not billed spend.\n"
            "Frontier: Contract-feasible [R1, H1, H3, H3d] (solid teal); unchecked extension H3d→R5 (dashed blue: 34/729 = 4.7% CV vs. 12.9% fixed-0.65, Fig. 9); ORC excluded."
        ),
        ha="center",
        va="bottom",
        fontsize=7.0,
        linespacing=1.35,
        color=fstyle.CLR_SECONDARY_INK,
    )

    return fstyle.save_figure(fig, out_stem, dpi=fstyle.DPI, close=True)


def main() -> int:
    root = fstyle.repo_root()
    points, feasible_frontier, _eval_frontier = load_and_validate_cost_accuracy(root)
    out_stem = root / "final_figures_phase4a" / "fig06"
    png_path, pdf_path = render_fig06(points, feasible_frontier, out_stem)
    ms_png = root / "reports" / "final_manuscript" / "paper_build" / "figures_phase4a" / "fig06_phase4a.png"
    ms_png.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(png_path, ms_png)
    print(
        f"Exported Figure 6:\n"
        f"  PNG: {png_path} ({png_path.stat().st_size:,} B)\n"
        f"  PDF: {pdf_path} ({pdf_path.stat().st_size:,} B)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
