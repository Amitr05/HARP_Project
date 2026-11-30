"""
generate_fig03_routing.py — Manuscript Figure 3: Routed Accuracy vs. System-2 Share
===================================================================================

Generates:
  • final_figures/fig03.png  (300 DPI)
  • final_figures/fig03.pdf  (vector PDF, embedded TrueType fonts via pdf.fonttype=42)

Canonical Sources (enforced via validate_figure_data allowlist):
  • original_logs/route_v3.json
  • original_logs/route_v3_rows.jsonl
  • original_logs/route_v3_paired.json

Provenance & Design Notes:
  • Uses ONLY the ORIGINAL PRESERVED RUN (`NB-count` for sentiment; N = 243 held-out
    items; 1,701 total evaluation rows across all 7 policies).
  • Plots all 7 policies on a full [~0, 1] S2-share vs. accuracy canvas using the shared
    colours/markers in fig_style_and_io.py, with vertical asymmetric 95% bootstrap CIs,
    a 0.80 accuracy target reference, and a two-row compact legend above the axes.
  • Explicitly distinguishes ORC as an unattainable oracle upper bound (hollow diamond +
    dotted CI) and R5 as a contract-unchecked comparator (94/729 = 12.9% offline
    violations; see Fig. 9).
  • Includes a zoomed inset via `inset_axes` + `mark_inset` resolving the tight cluster
    {H1, H3, H3d, R5, R0} without distorting statistical comparability.
"""

from __future__ import annotations

import math
import sys
from dataclasses import dataclass
from pathlib import Path

import matplotlib.lines as mlines
import matplotlib.pyplot as plt
from mpl_toolkits.axes_grid1.inset_locator import inset_axes, mark_inset

import shutil

SCRIPT_DIR = Path(__file__).resolve().parent
ROOT_SCRIPTS_DIR = SCRIPT_DIR.parent
if str(ROOT_SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_SCRIPTS_DIR))

import fig_style_and_io as fstyle  # noqa: E402
import validate_figure_data as vdata  # noqa: E402


EXPECTED_N_ITEMS = 243
EXPECTED_ROWS_TOTAL = 1701
TOL = 1e-4

# Authoritative original-run policy metrics (route_v3.json + spec Table 5)
EXPECTED_POLICY_DATA: dict[str, tuple[str, float, float, float, float]] = {
    # short: (full_json_key, s2_share, accuracy, ci_lo, ci_hi)
    "R0": ("R0 always-S2", 1.0000, 0.8436, 0.7984, 0.8889),
    "R1": ("R1 always-S1", 0.0000, 0.4527, 0.3909, 0.5144),
    "R5": ("R5 global conf threshold (nested)", 0.9300, 0.8601, 0.8148, 0.9012),
    "H1": ("H1 legacy HARP (d<=0.45 & conf>=0.65)", 0.8066, 0.8395, 0.7901, 0.8889),
    "H3": ("H3 HARP-v3 per-family conf (nested)", 0.8807, 0.8477, 0.8025, 0.8930),
    "H3d": ("H3d HARP-v3 + difficulty gate (nested)", 0.8848, 0.8519, 0.8066, 0.8971),
    "ORC": ("ORC oracle (not a policy)", 0.5473, 0.9424, 0.9136, 0.9712),
}

EXPECTED_PAIRED_VS_R0: dict[str, tuple[float, float, float, int, int, float]] = {
    # full_key: (diff_pp, ci_lo_pp, ci_hi_pp, b_better, c_worse, exact_mcnemar_p)
    "R1 always-S1": (-39.09, -47.33, -30.86, 24, 119, 0.000),
    "R5 global conf threshold (nested)": (1.65, -0.41, 3.70, 5, 1, 0.219),
    "H1 legacy HARP (d<=0.45 & conf>=0.65)": (-0.41, -4.12, 3.29, 9, 10, 1.000),
    "H3 HARP-v3 per-family conf (nested)": (0.41, -2.47, 3.29, 7, 6, 1.000),
    "H3d HARP-v3 + difficulty gate (nested)": (0.82, -2.06, 3.70, 7, 5, 0.774),
}


@dataclass(frozen=True)
class PolicyPoint:
    short: str
    full_key: str
    n: int
    s2_share: float
    accuracy: float
    ci_lo: float
    ci_hi: float
    lower_error: float
    upper_error: float
    recomputed_s2: float
    recomputed_acc: float


def _exact_mcnemar_p(b: int, c: int) -> float:
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    tail = sum(math.comb(n, i) for i in range(k + 1)) * (0.5 ** n)
    return min(1.0, 2.0 * tail)


def load_and_validate_routing(root: Path) -> dict[str, PolicyPoint]:
    """Load canonical original-run JSON/JSONL/paired files and run strict assertions."""
    route_v3 = vdata.load_canonical_json("original_logs/route_v3.json", root)
    route_rows = vdata.load_canonical_jsonl("original_logs/route_v3_rows.jsonl", root)
    route_paired = vdata.load_canonical_json("original_logs/route_v3_paired.json", root)

    # Confirm original preserved run sentiment selection
    s1_sent = route_v3.get("_s1_selection", {}).get("sentiment")
    if s1_sent != "NB-count":
        raise AssertionError(f"Expected canonical sentiment model NB-count, got {s1_sent!r}")

    if len(route_rows) != EXPECTED_ROWS_TOTAL:
        raise AssertionError(f"Expected {EXPECTED_ROWS_TOTAL} JSONL rows, got {len(route_rows)}")

    # Group row records by policy and verify ID alignment
    rows_by_policy: dict[str, dict[str, dict]] = {}
    for row in route_rows:
        rows_by_policy.setdefault(row["policy"], {})[row["id"]] = row

    points: dict[str, PolicyPoint] = {}
    for short in fstyle.POLICY_ORDER:
        full_key, exp_s2, exp_acc, exp_lo, exp_hi = EXPECTED_POLICY_DATA[short]
        if full_key not in route_v3:
            raise AssertionError(f"Missing expected policy {full_key!r} in route_v3.json")

        entry = route_v3[full_key]
        n = int(entry["n"])
        if n != EXPECTED_N_ITEMS:
            raise AssertionError(f"{short}: expected n={EXPECTED_N_ITEMS}, got {n}")

        s2_share = float(entry["s2_share"])
        acc = float(entry["accuracy"])
        ci = entry["accuracy_ci95"]
        if len(ci) != 2:
            raise AssertionError(f"{short}: malformed accuracy_ci95 {ci!r}")
        ci_lo, ci_hi = float(ci[0]), float(ci[1])

        if abs(s2_share - exp_s2) > TOL:
            raise AssertionError(f"{short}: s2_share {s2_share:.6f} != expected {exp_s2:.4f}")
        if abs(acc - exp_acc) > TOL:
            raise AssertionError(f"{short}: accuracy {acc:.6f} != expected {exp_acc:.4f}")
        if abs(ci_lo - exp_lo) > TOL or abs(ci_hi - exp_hi) > TOL:
            raise AssertionError(
                f"{short}: CI [{ci_lo:.4f}, {ci_hi:.4f}] != expected [{exp_lo:.4f}, {exp_hi:.4f}]"
            )

        lower_err = acc - ci_lo
        upper_err = ci_hi - acc
        if lower_err < 0.0 or upper_err < 0.0:
            raise AssertionError(f"{short}: negative error bar ({lower_err}, {upper_err})")
        if not (0.0 <= s2_share <= 1.0) or not (0.0 <= ci_lo <= acc <= ci_hi <= 1.0):
            raise AssertionError(f"{short}: ordering/domain invalid ({s2_share}, {ci_lo}, {acc}, {ci_hi})")

        # Cross-check against route_v3_rows.jsonl
        pol_map = rows_by_policy.get(full_key, {})
        if len(pol_map) != EXPECTED_N_ITEMS:
            raise AssertionError(f"{short}: expected {EXPECTED_N_ITEMS} rows in JSONL, got {len(pol_map)}")
        re_acc = sum(1 for r in pol_map.values() if r["correct"]) / EXPECTED_N_ITEMS
        re_s2 = sum(1 for r in pol_map.values() if r["s2"]) / EXPECTED_N_ITEMS
        if abs(re_acc - acc) > TOL or abs(re_s2 - s2_share) > TOL:
            raise AssertionError(
                f"{short}: JSONL recomputation ({re_s2:.4f}, {re_acc:.4f}) != JSON ({s2_share:.4f}, {acc:.4f})"
            )

        points[short] = PolicyPoint(
            short=short,
            full_key=full_key,
            n=n,
            s2_share=s2_share,
            accuracy=acc,
            ci_lo=ci_lo,
            ci_hi=ci_hi,
            lower_error=lower_err,
            upper_error=upper_err,
            recomputed_s2=re_s2,
            recomputed_acc=re_acc,
        )

    # Cross-check paired stats vs R0 always-S2
    r0_map = rows_by_policy["R0 always-S2"]
    item_ids = sorted(r0_map.keys())
    for full_key, (ediff, elo, ehi, eb, ec, ep) in EXPECTED_PAIRED_VS_R0.items():
        if list(route_paired[full_key]) != [ediff, elo, ehi, eb, ec]:
            raise AssertionError(f"Paired mismatch in route_v3_paired.json for {full_key}")
        pol_map = rows_by_policy[full_key]
        diffs = [
            (1 if pol_map[i]["correct"] else 0) - (1 if r0_map[i]["correct"] else 0)
            for i in item_ids
        ]
        b_cnt = sum(1 for d in diffs if d == 1)
        c_cnt = sum(1 for d in diffs if d == -1)
        mean_pp = round(100.0 * sum(diffs) / EXPECTED_N_ITEMS, 2)
        p_val = round(_exact_mcnemar_p(b_cnt, c_cnt), 3)
        if (b_cnt, c_cnt, mean_pp, p_val) != (eb, ec, ediff, round(ep, 3)):
            raise AssertionError(
                f"Paired recomputation mismatch for {full_key}: "
                f"got {(b_cnt, c_cnt, mean_pp, p_val)} vs {(eb, ec, ediff, round(ep, 3))}"
            )

    print("Validated Fig. 3 — Original-Run Routing Points (N = 243):")
    print(f"  {'Pol':<4} {'S2Share':>8} {'Acc':>8} {'95% CI':>19} {'Err(-/+)':>19} {'Recomp(S2,Acc)':>18}")
    for short in fstyle.POLICY_ORDER:
        p = points[short]
        print(
            f"  {p.short:<4} {p.s2_share:8.4f} {p.accuracy:8.4f} "
            f"[{p.ci_lo:.4f}, {p.ci_hi:.4f}] "
            f"(-{p.lower_error:.4f}/+{p.upper_error:.4f}) "
            f"({p.recomputed_s2:.4f}, {p.recomputed_acc:.4f})"
        )
    print("  Paired checks vs R0 passed (adaptive McNemar p >= 0.219; all adaptive 95% CIs include 0).")
    return points


def _draw_policy_point(
    ax: plt.Axes,
    p: PolicyPoint,
    *,
    markersize: float,
    linewidth: float = 1.35,
    capsize: float = 3.2,
) -> None:
    """Plot a single policy with shared fig_style_and_io styling and asymmetric vertical CI."""
    ps = fstyle.POLICY_SPECS[p.short]
    is_orc = p.short == "ORC"

    mfc = ps["markerfacecolor"] if is_orc else ps["color"]
    mec = ps["markeredgecolor"] if is_orc else "#FFFFFF"
    mew = ps["markeredgewidth"] if is_orc else 0.75
    ecolor = ps["markeredgecolor"] if is_orc else ps["color"]

    eb = ax.errorbar(
        p.s2_share,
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
        alpha=0.90 if is_orc else 0.94,
        zorder=3 if is_orc else 4,
    )
    for bar_line in eb[2]:
        bar_line.set_linestyle(":" if is_orc else "-")
        bar_line.set_alpha(0.75 if is_orc else 0.78)


def render_fig03(points: dict[str, PolicyPoint], out_stem: Path) -> tuple[Path, Path]:
    """Render publication-quality Figure 3 with zoomed cluster inset and export PNG + PDF."""
    fstyle.configure_rcparams()

    fig, ax = plt.subplots(figsize=fstyle.CANVAS_FIG3, facecolor=fstyle.CLR_BACKGROUND)
    fig.subplots_adjust(left=0.105, right=0.975, top=0.775, bottom=0.175)
    fstyle.setup_axes(ax, grid=True, grid_axis="both", open_spines=True)

    # Dashed 0.80 accuracy target line on main axes
    ax.axhline(0.80, linestyle="--", linewidth=1.15, color=fstyle.CLR_ERROR_DARK, alpha=0.72, zorder=1)
    ax.text(
        0.015,
        0.812,
        "0.80 accuracy target",
        ha="left",
        va="bottom",
        fontsize=8.3,
        fontweight="bold",
        color="#991B1B",
        bbox=dict(boxstyle="round,pad=0.14", facecolor=fstyle.CLR_BACKGROUND, edgecolor="none", alpha=0.88),
        zorder=5,
    )

    # Plot all 7 policies on main [~0, 1] x [~0, 1] axes
    for short in fstyle.POLICY_ORDER:
        _draw_policy_point(
            ax,
            points[short],
            markersize=7.6 if short != "ORC" else 7.8,
            linewidth=1.35,
            capsize=3.2,
        )

    # Direct callouts for isolated main-panel points (R1 and ORC)
    r1 = points["R1"]
    ax.annotate(
        f"R1 always-S1\n({r1.s2_share:.3f}, {r1.accuracy:.3f})",
        xy=(r1.s2_share, r1.accuracy),
        xytext=(0.048, r1.accuracy),
        ha="left",
        va="center",
        fontsize=8.2,
        fontweight="bold",
        linespacing=1.20,
        color=fstyle.POLICY_SPECS["R1"]["color"],
        arrowprops=dict(arrowstyle="-", color=fstyle.POLICY_SPECS["R1"]["color"], lw=0.9, alpha=0.8),
        bbox=dict(boxstyle="round,pad=0.16", facecolor=fstyle.CLR_BACKGROUND, edgecolor="none", alpha=0.90),
        zorder=6,
    )

    orc = points["ORC"]
    ax.annotate(
        f"ORC ({orc.s2_share:.3f}, {orc.accuracy:.3f})\nOracle upper bound\n(not a deployable policy)",
        xy=(orc.s2_share, orc.accuracy),
        xytext=(0.470, 0.942),
        ha="right",
        va="center",
        fontsize=8.0,
        fontweight="bold",
        linespacing=1.22,
        color=fstyle.CLR_SECONDARY_INK,
        arrowprops=dict(arrowstyle="-", color=fstyle.CLR_ORC_EDGE, lw=0.95, alpha=0.85),
        bbox=dict(boxstyle="round,pad=0.22", facecolor="#F9FAFB", edgecolor="#D1D5DB", lw=0.85),
        zorder=6,
    )

    # Main axes limits (~[0, 1] on both dimensions), ticks, labels
    ax.set_xlim(-0.05, 1.05)
    ax.set_ylim(-0.04, 1.05)
    ticks = [0.0, 0.2, 0.4, 0.6, 0.8, 1.0]
    tick_labels = ["0.0", "0.2", "0.4", "0.6", "0.8", "1.0"]
    ax.set_xticks(ticks)
    ax.set_xticklabels(tick_labels, fontsize=fstyle.FONTSIZE_TICK)
    ax.set_yticks(ticks)
    ax.set_yticklabels(tick_labels, fontsize=fstyle.FONTSIZE_TICK)
    ax.set_xlabel("System-2 share (fraction escalated to S2)", fontsize=fstyle.FONTSIZE_AXIS_LABEL, labelpad=6)
    ax.set_ylabel("Routed accuracy (N = 243 held-out)", fontsize=fstyle.FONTSIZE_AXIS_LABEL, labelpad=6)

    # Zoomed inset in empty bottom-right space resolving {H1, H3, H3d, R5, R0}
    # Limits expanded slightly around [0.74, 1.022] x [0.775, 0.918] to give CI caps & callouts clean clearance
    axins = ax.inset_axes([0.33, 0.065, 0.645, 0.575])
    axins.set_facecolor("#FCFCFD")
    axins.axhline(0.80, linestyle="--", linewidth=1.10, color=fstyle.CLR_ERROR_DARK, alpha=0.72, zorder=1)
    axins.text(
        0.724,
        0.794,
        "0.80 target",
        ha="left",
        va="top",
        fontsize=7.6,
        fontweight="bold",
        color="#991B1B",
        bbox=dict(boxstyle="round,pad=0.08", facecolor="#FCFCFD", edgecolor="none", alpha=0.90),
        zorder=5,
    )

    cluster_abbrs = ["H1", "H3", "H3d", "R5", "R0"]
    for short in cluster_abbrs:
        _draw_policy_point(axins, points[short], markersize=7.8, linewidth=1.40, capsize=3.4)

    # Carefully tuned callouts for canonical original-run coordinates:
    # H1 left; H3 lower-left away from H3d bar; H3d upper-left; R5 above-right (flagged unchecked); R0 lower-left of 1.00
    inset_labels: dict[str, tuple[str, float, float, str, str]] = {
        "H1":  ("H1\n(0.807, 0.840)", 0.790, 0.842, "right", "center"),
        "H3":  ("H3\n(0.881, 0.848)", 0.844, 0.822, "center", "center"),
        "H3d": ("H3d\n(0.885, 0.852)", 0.844, 0.883, "center", "center"),
        "R5":  ("R5 (unchecked)\n(0.930, 0.860)", 0.964, 0.918, "center", "center"),
        "R0":  ("R0\n(1.000, 0.844)", 0.985, 0.783, "right", "center"),
    }
    for short, (text, tx, ty, ha, va) in inset_labels.items():
        p = points[short]
        col = fstyle.POLICY_SPECS[short]["color"]
        axins.annotate(
            text,
            xy=(p.s2_share, p.accuracy),
            xytext=(tx, ty),
            ha=ha,
            va=va,
            fontsize=7.4,
            fontweight="bold",
            linespacing=1.15,
            color=col,
            arrowprops=dict(arrowstyle="-", color=col, lw=0.90, alpha=0.82, shrinkA=1, shrinkB=2),
            bbox=dict(boxstyle="round,pad=0.14", facecolor="#FFFFFF", edgecolor="none", alpha=0.92),
            zorder=6,
        )

    axins.set_xlim(0.718, 1.028)
    axins.set_ylim(0.766, 0.936)
    axins.set_xticks([0.75, 0.80, 0.85, 0.90, 0.95, 1.00])
    axins.set_yticks([0.78, 0.82, 0.86, 0.90])
    axins.tick_params(axis="both", labelsize=7.7, colors="#374151", length=2.5, width=0.7)
    axins.grid(True, linestyle=":", linewidth=0.7, color=fstyle.CLR_GRID_FAINT, zorder=0)
    axins_title = axins.set_title(
        "Zoomed Cluster View (95% Bootstrap CIs)",
        fontsize=8.5,
        fontweight="bold",
        color=fstyle.CLR_PRIMARY_INK,
        pad=5,
    )
    axins_title.set_bbox(
        dict(boxstyle="round,pad=0.14", facecolor=fstyle.CLR_BACKGROUND, edgecolor="none", alpha=0.94)
    )
    axins_title.set_zorder(7)
    for sp in axins.spines.values():
        sp.set_color("#94A3B8")
        sp.set_linewidth(0.95)

    # Connect zoomed inset cleanly to [0.718, 1.028] x [0.766, 0.936] box on main plot
    mark_inset(ax, axins, loc1=1, loc2=2, fc="none", ec="#94A3B8", lw=0.95, ls="--")

    # Compact two-row legend strictly above the plot area
    legend_handles: list[mlines.Line2D] = []
    legend_label_overrides = {
        "R5": "R5 global (unchecked)",
        "ORC": "ORC oracle (upper bound, non-deployable)",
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
                markersize=7.0 if is_orc else 7.2,
                markerfacecolor=ps["markerfacecolor"] if is_orc else ps["color"],
                markeredgecolor=ps["markeredgecolor"] if is_orc else "#FFFFFF",
                markeredgewidth=1.35 if is_orc else 0.75,
                label=legend_label_overrides.get(short, ps["label"]),
            )
        )

    leg = ax.legend(
        handles=legend_handles,
        loc="lower center",
        bbox_to_anchor=(0.50, 1.015),
        ncol=4,
        frameon=False,
        columnspacing=1.10,
        handletextpad=0.35,
        handlelength=1.15,
        fontsize=8.0,
    )
    for txt in leg.get_texts():
        txt.set_color(fstyle.CLR_PRIMARY_INK)

    # Concise title, subtitle, and bottom provenance/significance note
    fig.suptitle(
        "Routed Accuracy vs. System-2 Share",
        x=0.540,
        y=0.962,
        fontsize=fstyle.FONTSIZE_TITLE,
        fontweight="bold",
        color=fstyle.CLR_PRIMARY_INK,
    )
    fig.text(
        0.540,
        0.908,
        "243 held-out items; grouped 5-fold CV (fold-wise τ); 95% bootstrap CIs",
        ha="center",
        va="center",
        fontsize=9.0,
        color=fstyle.CLR_SECONDARY_INK,
    )
    fig.text(
        0.515,
        0.015,
        (
            "Note: R5 is contract-unchecked (fold-wise CV τ=0.70: 34/729 = 4.7% violations vs. fixed-0.65: 94/729 = 12.9%, Fig. 9); ORC is non-deployable.\n"
            "No adaptive policy differs significantly from R0 always-S2 (all paired 95% bootstrap CIs include 0; exact McNemar p ≥ 0.219)."
        ),
        ha="center",
        va="bottom",
        fontsize=7.4,
        linespacing=1.35,
        color=fstyle.CLR_SECONDARY_INK,
    )

    return fstyle.save_figure(fig, out_stem, dpi=fstyle.DPI, close=True)


def main() -> int:
    root = fstyle.repo_root()
    points = load_and_validate_routing(root)
    out_stem = root / "final_figures_phase4a" / "fig03"
    png_path, pdf_path = render_fig03(points, out_stem)
    ms_png = root / "reports" / "final_manuscript" / "paper_build" / "figures_phase4a" / "fig03_phase4a.png"
    ms_png.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(png_path, ms_png)
    print(
        f"Exported Figure 3:\n"
        f"  PNG: {png_path} ({png_path.stat().st_size:,} B)\n"
        f"  PDF: {pdf_path} ({pdf_path.stat().st_size:,} B)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
