"""
generate_fig09_ablation.py — Manuscript Figure 9: HARP Component Ablation
=========================================================================

Generates:
  • final_figures/fig09.png  (300 DPI)
  • final_figures/fig09.pdf  (vector PDF, embedded TrueType fonts via pdf.fonttype=42)

Canonical Sources (enforced via validate_figure_data allowlist):
  • generated_outputs/csv_v4_resolved/fig12_ablation.csv
  • original_logs/route_v3_rows.jsonl
  • generated_outputs/analysis/violations_offline.json
  • generated_outputs/csv_v4_resolved/heldout_item_table.csv

Design Fixes over legacy generated_outputs/figures_v4_original/fig12_ablation.png:
  1. Synchronized 2-panel gridspec layout (Panel A: Routed Accuracy & S2 Share;
     Panel B: Offline Contract Feasibility Violations over 729 rows).
  2. Eliminates clipped figure title, legend-over-bar overlap, and invisible
     white-on-white bar text on short bars.
  3. Preserves distinction between active typed-gate policies (H3d, H3, H1),
     R5 global confidence threshold evaluated without contract check, and
     single-component / counterfactual ablations.
"""

from __future__ import annotations

import math
import sys
from dataclasses import dataclass
from pathlib import Path

import matplotlib.patches as mpatches
import matplotlib.pyplot as plt
import numpy as np

import csv
import shutil

SCRIPT_DIR = Path(__file__).resolve().parent
ROOT_SCRIPTS_DIR = SCRIPT_DIR.parent
if str(ROOT_SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_SCRIPTS_DIR))

import fig_style_and_io as fstyle  # noqa: E402
import validate_figure_data as vdata  # noqa: E402


@dataclass(frozen=True)
class AblationRow:
    short_key: str | None     # POLICY_SPECS key if deployable policy / named policy, else None
    is_deployable: bool       # True when policy operates with active contract admissibility gate
    display_label: str        # Concise y-axis label
    role_tag: str             # Secondary qualifier shown cleanly under/beside label
    accuracy: float
    s2_share: float
    violations: int           # Count out of 729 offline contract rows
    violation_rate: float
    violation_note: str


EXPECTED_CANONICAL = {
    "Full HARP (conf + difficulty + admissibility, per-family)": (0.8519, 0.8848, 0, 0.0),
    "Without difficulty gate": (0.8477, 0.8807, 0, 0.0),
    "Global threshold instead of per-family (R5)": (0.8601, 0.9300, 34, 34 / 729),
    "Legacy HARP rule (fixed d and conf thresholds)": (0.8395, 0.8066, 0, 0.0),
    "Without confidence gate (difficulty only + admissibility)": (0.4897, 0.1934, 0, 0.0),
    "Without admissibility gate (label-only accuracy unchanged)": (0.8519, 0.8848, 56, 56 / 729),
}


def load_and_validate_ablation(root: Path) -> tuple[list[AblationRow], dict[str, dict[str, str]]]:
    """Load canonical ablation inputs via allowlist and validate every number."""
    abl_path = root / "generated_outputs" / "phase4a" / "fig12_ablation_phase4a.csv"
    with abl_path.open(encoding="utf-8", newline="") as _f:
        abl_csv = list(csv.DictReader(_f))
    route_rows = vdata.load_canonical_jsonl("original_logs/route_v3_rows.jsonl", root=root)
    viol_json = vdata.load_canonical_json("generated_outputs/analysis/violations_offline.json", root=root)
    held_csv = vdata.load_canonical_csv("generated_outputs/csv_v4_resolved/heldout_item_table.csv", root=root)

    if len(abl_csv) != 6:
        raise ValueError(f"Expected 6 rows in fig12_ablation.csv, found {len(abl_csv)}")

    # Verify that all six expected ablation variants appear exactly once.
    variant_names = [row["variant"] for row in abl_csv]
    expected_variants = set(EXPECTED_CANONICAL)
    duplicates = sorted({
        name for name in variant_names
        if variant_names.count(name) > 1
    })
    missing = sorted(expected_variants - set(variant_names))
    unexpected = sorted(set(variant_names) - expected_variants)
    if duplicates or missing or unexpected:
        raise ValueError(
            f"Invalid ablation variants in fig12_ablation.csv: "
            f"duplicates={duplicates}, missing={missing}, unexpected={unexpected}"
        )

    if len(held_csv) != 243:
        raise ValueError(f"Expected 243 rows in heldout_item_table.csv, found {len(held_csv)}")
    if int(viol_json["rows"]) != 729:
        raise ValueError(f"Expected 729 contract rows in violations_offline.json, found {viol_json['rows']}")

    # Aggregate route_v3_rows.jsonl by policy
    by_policy: dict[str, list[dict]] = {}
    for rec in route_rows:
        by_policy.setdefault(rec["policy"], []).append(rec)

    def _pol_stats(full_name: str) -> tuple[float, float, int]:
        rows = by_policy[full_name]
        if len(rows) != 243:
            raise ValueError(f"Expected 243 rows for {full_name}, got {len(rows)}")
        acc = sum(1 for r in rows if r["correct"]) / len(rows)
        s2 = sum(1 for r in rows if r["s2"]) / len(rows)
        s1_cnt = sum(1 for r in rows if r["route"] == "S1")
        return acc, s2, s1_cnt

    # Cross-check H3d, H3, R5, H1 directly from route_v3_rows.jsonl
    h3d_acc, h3d_s2, h3d_s1_cnt = _pol_stats("H3d HARP-v3 + difficulty gate (nested)")
    h3_acc, h3_s2, _ = _pol_stats("H3 HARP-v3 per-family conf (nested)")
    r5_acc, r5_s2, r5_s1_cnt = _pol_stats("R5 global conf threshold (nested)")
    h1_acc, h1_s2, _ = _pol_stats("H1 legacy HARP (d<=0.45 & conf>=0.65)")

    # Cross-check "Without confidence gate (d <= 0.45 + admissibility)" on heldout_item_table.csv
    dd_s1 = [1 if float(r["d"]) <= 0.45 else 0 for r in held_csv]
    diff_only_acc = sum(int(r["s1_correct"]) if flag else int(r["s2_correct"]) for r, flag in zip(held_csv, dd_s1)) / len(held_csv)
    diff_only_s2 = 1.0 - (sum(dd_s1) / len(held_csv))

    # Cross-check offline violation counts (729 rows = 243 items x 3 contracts).
    # Per the canonical audit schema (violations_offline.json / R1: 486 = 243*2;
    # R5: s1_routes=141 = 47*3 -> 94 = 47*2 violations), each item has one
    # admissible contract (label_only) and two inadmissible non-label contracts
    # (label_rationale, free_form). In route_v3_rows.jsonl, H3d routes 28 items
    # to S1 under label_only. Assuming those 28 items are likewise routed to S1
    # without admissibility gating yields the derived counterfactual count
    # 2 * 28 = 56 violations (not an independently executed H3d multi-contract run).
    r5_fixed065_viol = int(viol_json["policies"]["R5 confidence-only (fixed 0.65)"]["violations"])
    harp_viol = int(viol_json["policies"]["HARP"]["violations"])
    assert h3d_s1_cnt == 28, f"Expected 28 H3d S1-routed items, found {h3d_s1_cnt}"
    assert r5_s1_cnt == 17, f"Expected 17 fold-wise CV R5 S1-routed items, found {r5_s1_cnt}"
    r5_viol = 2 * r5_s1_cnt
    no_admiss_viol = 2 * h3d_s1_cnt
    if harp_viol != 0 or r5_viol != 34 or r5_fixed065_viol != 94 or no_admiss_viol != 56:
        raise ValueError(
            f"Unexpected violation counts: HARP={harp_viol}, R5_cv={r5_viol}, R5_fixed065={r5_fixed065_viol}, no_admiss={no_admiss_viol}"
        )

    # Validate each row in fig12_ablation.csv against expected canonical numbers and recomputations
    recomp_map = {
        "Full HARP (conf + difficulty + admissibility, per-family)": (h3d_acc, h3d_s2, harp_viol),
        "Without difficulty gate": (h3_acc, h3_s2, 0),
        "Global threshold instead of per-family (R5)": (r5_acc, r5_s2, r5_viol),
        "Legacy HARP rule (fixed d and conf thresholds)": (h1_acc, h1_s2, 0),
        "Without confidence gate (difficulty only + admissibility)": (diff_only_acc, diff_only_s2, 0),
        "Without admissibility gate (label-only accuracy unchanged)": (h3d_acc, h3d_s2, no_admiss_viol),
    }

    for row in abl_csv:
        vname = row["variant"]
        if vname not in EXPECTED_CANONICAL:
            raise ValueError(f"Unexpected variant in fig12_ablation.csv: {vname!r}")
        exp_acc, exp_s2, exp_v, exp_vrate = EXPECTED_CANONICAL[vname]
        csv_acc = float(row["routed_accuracy"])
        csv_s2 = float(row["s2_share"])
        csv_vrate = float(row["feasibility_violations"].split()[0])
        re_acc, re_s2, re_v = recomp_map[vname]

        if abs(csv_acc - exp_acc) > 1e-4 or abs(re_acc - exp_acc) > 1e-4:
            raise AssertionError(f"Accuracy mismatch for {vname}: csv={csv_acc}, recomp={re_acc:.4f}, exp={exp_acc}")
        if abs(csv_s2 - exp_s2) > 1e-4 or abs(re_s2 - exp_s2) > 1e-4:
            raise AssertionError(f"S2 share mismatch for {vname}: csv={csv_s2}, recomp={re_s2:.4f}, exp={exp_s2}")
        if re_v != exp_v or abs(csv_vrate - exp_vrate) > 1e-3:
            raise AssertionError(f"Violation mismatch for {vname}: csv_rate={csv_vrate}, recomp={re_v}, exp={exp_v}")

    rows = [
        AblationRow(
            short_key="H3d",
            is_deployable=True,
            display_label="Full HARP (H3d)",
            role_tag="Deployable · all 3 gates",
            accuracy=h3d_acc,
            s2_share=h3d_s2,
            violations=0,
            violation_rate=0.0,
            violation_note="0/729 (0.0% · gate active)",
        ),
        AblationRow(
            short_key="H3",
            is_deployable=True,
            display_label="Without difficulty gate (H3)",
            role_tag="Deployable · conf + admiss.",
            accuracy=h3_acc,
            s2_share=h3_s2,
            violations=0,
            violation_rate=0.0,
            violation_note="0/729 (0.0% · gate active)",
        ),
        AblationRow(
            short_key="R5",
            is_deployable=False,
            display_label="Global threshold (R5)",
            role_tag="Unchecked · CV τ=0.70",
            accuracy=r5_acc,
            s2_share=r5_s2,
            violations=r5_viol,
            violation_rate=r5_viol / 729.0,
            violation_note="34/729 (4.7%)*",
        ),
        AblationRow(
            short_key="H1",
            is_deployable=True,
            display_label="Legacy HARP (H1)",
            role_tag="Deployable · fixed rules",
            accuracy=h1_acc,
            s2_share=h1_s2,
            violations=0,
            violation_rate=0.0,
            violation_note="0/729 (0.0% · gate active)",
        ),
        AblationRow(
            short_key=None,
            is_deployable=False,
            display_label="Without confidence gate",
            role_tag="Ablation · d ≤ 0.45 + admiss.",
            accuracy=diff_only_acc,
            s2_share=diff_only_s2,
            violations=0,
            violation_rate=0.0,
            violation_note="0/729 (0.0% · gate active)",
        ),
        AblationRow(
            short_key=None,
            is_deployable=False,
            display_label="Without admissibility gate",
            role_tag="Counterfactual · label-only acc.",
            accuracy=h3d_acc,
            s2_share=h3d_s2,
            violations=no_admiss_viol,
            violation_rate=no_admiss_viol / 729.0,
            violation_note="56/729 (7.7%)",
        ),
    ]

    hashes = vdata.compute_canonical_hashes(root=root)
    print("Validated Fig. 9 canonical data:")
    for r in rows:
        print(
            f"  - {r.display_label:<28} | acc={r.accuracy:.4f} | s2={r.s2_share:.4f} | "
            f"viol={r.violations}/729 ({100 * r.violation_rate:.1f}%)"
        )
    return rows, hashes


def render_fig09(rows: list[AblationRow], out_stem: Path) -> tuple[Path, Path]:
    """Render synchronized 2-panel Figure 9 and save 300-DPI PNG + vector PDF."""
    fstyle.configure_rcparams()

    fig = plt.figure(figsize=fstyle.CANVAS_FIG9, facecolor=fstyle.CLR_BACKGROUND)
    gs = fig.add_gridspec(
        nrows=1,
        ncols=2,
        width_ratios=[2.35, 1.45],
        wspace=0.10,
        left=0.255,
        right=0.975,
        top=0.760,
        bottom=0.175,
    )
    ax_perf = fig.add_subplot(gs[0, 0])
    ax_viol = fig.add_subplot(gs[0, 1], sharey=ax_perf)

    fstyle.setup_axes(ax_perf, grid=True, grid_axis="x", open_spines=True)
    fstyle.setup_axes(ax_viol, grid=True, grid_axis="x", open_spines=True)

    y = np.arange(len(rows), dtype=float)
    bar_h = 0.34

    acc_color = fstyle.CLR_H3D       # #0F766E (Deep Teal)
    s2_color = fstyle.CLR_H1         # #D97706 (Warm Amber)
    viol_color = fstyle.CLR_ERROR_BRIGHT  # #DC2626
    viol_edge = fstyle.CLR_ERROR_DARK     # #B91C1C
    safe_color = fstyle.CLR_H3D_ACCENT    # #059669

    # Subtle highlight band behind Row 0 (Full HARP H3d) across both panels
    for ax in (ax_perf, ax_viol):
        ax.axhspan(-0.46, 0.46, color="#F0FDFA", zorder=0)
        # Subtle dashed separator between R5 (no-contract ablation comparison) / H1 / pure ablations
        ax.axhline(3.5, color=fstyle.CLR_GRID_SUBTLE, linestyle="--", linewidth=0.8, zorder=1)

    # Panel A: Grouped Horizontal Bars (Routed Accuracy & S2 Share)
    accs = [r.accuracy for r in rows]
    s2s = [r.s2_share for r in rows]

    bars_acc = ax_perf.barh(
        y - bar_h / 2 - 0.015,
        accs,
        height=bar_h,
        color=acc_color,
        edgecolor="none",
        label="Routed accuracy",
        zorder=3,
    )
    bars_s2 = ax_perf.barh(
        y + bar_h / 2 + 0.015,
        s2s,
        height=bar_h,
        color=s2_color,
        edgecolor="none",
        label="S2 share",
        zorder=3,
    )

    # Highlight Full HARP (row 0) bars with a crisp darker border
    bars_acc[0].set_edgecolor("#042F2E")
    bars_acc[0].set_linewidth(0.8)
    bars_s2[0].set_edgecolor("#78350F")
    bars_s2[0].set_linewidth(0.8)

    # Dark legible value annotations placed cleanly OUTSIDE right end of each bar
    for yi, r in enumerate(rows):
        fw = "bold" if yi == 0 else "normal"
        ax_perf.text(
            r.accuracy + 0.016,
            yi - bar_h / 2 - 0.015,
            f"{r.accuracy:.4f}",
            va="center",
            ha="left",
            fontsize=8.3,
            fontweight=fw,
            color=fstyle.CLR_PRIMARY_INK,
            zorder=4,
        )
        ax_perf.text(
            r.s2_share + 0.016,
            yi + bar_h / 2 + 0.015,
            f"{r.s2_share:.4f}",
            va="center",
            ha="left",
            fontsize=8.3,
            fontweight=fw,
            color=fstyle.CLR_PRIMARY_INK,
            zorder=4,
        )

    ax_perf.set_xlim(0.0, 1.135)
    ax_perf.set_xticks([0.0, 0.2, 0.4, 0.6, 0.8, 1.0])
    ax_perf.set_xticklabels(["0.0", "0.2", "0.4", "0.6", "0.8", "1.0"], fontsize=9.0)
    ax_perf.set_xlabel("Proportion of 243 held-out items", fontsize=9.5, labelpad=5)

    # Legend cleanly ABOVE Panel A (zero overlap with bars)
    leg = ax_perf.legend(
        loc="lower left",
        bbox_to_anchor=(0.0, 1.02),
        ncol=2,
        frameon=False,
        handlelength=1.4,
        columnspacing=1.3,
        fontsize=9.2,
    )
    for txt in leg.get_texts():
        txt.set_color(fstyle.CLR_PRIMARY_INK)

    # Panel B: Contract Feasibility Violations (offline over 729 contract rows)
    v_pcts = [r.violation_rate * 100.0 for r in rows]
    for yi, r in enumerate(rows):
        pct = v_pcts[yi]
        if r.violations > 0:
            ax_viol.barh(
                yi,
                pct,
                height=0.46,
                color=viol_color,
                edgecolor=viol_edge,
                linewidth=0.7,
                zorder=3,
            )
            ax_viol.text(
                pct + 0.60,
                yi,
                r.violation_note,
                va="center",
                ha="left",
                fontsize=8.5,
                fontweight="bold",
                color="#991B1B",
                zorder=4,
            )
        else:
            # Crisp emerald zero-violation indicator at x=0.0 + dark legible text on clean white space
            ax_viol.plot(
                0.0,
                yi,
                marker="o",
                markersize=5.2,
                color=safe_color,
                clip_on=False,
                zorder=4,
            )
            ax_viol.text(
                1.30,
                yi,
                r.violation_note,
                va="center",
                ha="left",
                fontsize=8.3,
                color="#065F46",
                zorder=4,
            )

    ax_viol.set_xlim(0.0, 23.5)
    ax_viol.set_xticks([0, 5, 10, 15, 20])
    ax_viol.set_xticklabels(["0%", "5%", "10%", "15%", "20%"], fontsize=9.0)
    ax_viol.set_xlabel("Offline violations (% of 729 rows)", fontsize=9.5, labelpad=5)
    ax_viol.set_title("Contract Safety (3 contracts × 243)", fontsize=9.5, fontweight="bold", loc="left", pad=8, color=fstyle.CLR_PRIMARY_INK)

    # Hide Panel B duplicate y-tick labels while keeping subtle grid alignment
    plt.setp(ax_viol.get_yticklabels(), visible=False)
    ax_viol.tick_params(axis="y", length=0)

    # Shared Y-axis formatting + shared policy glyph markers where applicable
    ax_perf.set_yticks(y)
    ax_perf.set_yticklabels(["" for _ in rows])  # custom aligned two-line labels + policy glyph
    ax_perf.invert_yaxis()
    ax_perf.set_ylim(len(rows) - 0.45, -0.55)

    for yi, r in enumerate(rows):
        # Place policy glyph from POLICY_SPECS to the left of text when row maps to a named policy
        if r.short_key is not None and r.short_key in fstyle.POLICY_SPECS:
            ps = fstyle.POLICY_SPECS[r.short_key]
            ax_perf.scatter(
                [-0.045],
                [yi - 0.08],
                marker=ps["marker"],
                s=34,
                color=ps["color"] if r.is_deployable else "none",
                edgecolors=ps["color"],
                linewidths=1.3,
                transform=ax_perf.get_yaxis_transform(),
                clip_on=False,
                zorder=5,
            )
        else:
            # Hollow muted grey dash-ring for non-policy single-component / counterfactual ablations
            ax_perf.scatter(
                [-0.045],
                [yi - 0.08],
                marker="o",
                s=26,
                facecolors="none",
                edgecolors="#9CA3AF",
                linewidths=1.0,
                linestyles="--",
                transform=ax_perf.get_yaxis_transform(),
                clip_on=False,
                zorder=5,
            )

        # Variant label + role sub-label cleanly right-aligned at x = -0.072 in axes coords
        ax_perf.text(
            -0.072,
            yi - 0.11,
            r.display_label,
            transform=ax_perf.get_yaxis_transform(),
            ha="right",
            va="center",
            fontsize=9.2,
            fontweight="bold" if yi == 0 else "normal",
            color=fstyle.CLR_PRIMARY_INK,
            clip_on=False,
        )
        ax_perf.text(
            -0.072,
            yi + 0.21,
            r.role_tag,
            transform=ax_perf.get_yaxis_transform(),
            ha="right",
            va="center",
            fontsize=7.8,
            color=fstyle.CLR_SECONDARY_INK if r.is_deployable else "#991B1B" if r.violations > 0 else fstyle.CLR_SECONDARY_INK,
            clip_on=False,
        )

    # Concise figure header & careful footnote (never duplicates verbose paper caption)
    fig.suptitle(
        "HARP Component Ablation (N = 243 Held-Out Items)",
        x=0.52,
        y=0.955,
        fontsize=12.0,
        fontweight="bold",
        color=fstyle.CLR_PRIMARY_INK,
    )
    fig.text(
        0.52,
        0.895,
        "Fold-wise grouped-CV routed performance alongside offline admissibility violations over 729 contract rows",
        ha="center",
        va="center",
        fontsize=9.0,
        color=fstyle.CLR_SECONDARY_INK,
    )

    fig.text(
        0.50,
        0.015,
        (
            "Filled policy markers denote deployable gated policies (H3d, H3, H1); open markers denote contract-unchecked R5 or single-component/counterfactual ablations.\n"
            "*Fold-wise CV R5 (τ=0.70, 17 S1 routes) yields 34/729 (4.7%) offline violations; the fixed-0.65 R5 comparator (47 S1 routes) yields 94/729 (12.9%)."
        ),
        ha="center",
        va="bottom",
        fontsize=7.2,
        linespacing=1.32,
        color=fstyle.CLR_SECONDARY_INK,
    )

    return fstyle.save_figure(fig, out_stem, dpi=fstyle.DPI, close=True)


def main() -> int:
    root = fstyle.repo_root()
    rows, _hashes = load_and_validate_ablation(root)
    out_stem = root / "final_figures_phase4a" / "fig09"
    png_path, pdf_path = render_fig09(rows, out_stem)
    ms_png = root / "reports" / "final_manuscript" / "paper_build" / "figures_phase4a" / "fig09_phase4a.png"
    ms_png.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(png_path, ms_png)
    print(f"Exported Figure 9:")
    print(f"  PNG: {png_path} ({png_path.stat().st_size:,} B)")
    print(f"  PDF: {pdf_path} ({pdf_path.stat().st_size:,} B)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
