"""
generate_fig04_per_family.py — Manuscript Figure 4: Per-Family Policy Accuracy
=============================================================================

Generates:
  • final_figures/fig04.png  (300 DPI)
  • final_figures/fig04.pdf  (vector PDF, embedded TrueType fonts via pdf.fonttype=42)

Canonical Sources (enforced via validate_figure_data allowlist):
  • original_logs/route_v3_rows.jsonl
  • original_logs/route_v3.json
  • original_logs/clean_split_manifest.json

Design & Validation Notes:
  • Restores H3d (HARP-v3 + difficulty gate) and ORC (unattainable oracle upper bound),
    which were omitted from legacy figures_v3/v3_fig_per_family.png.
  • Plots the 6 evaluated routing policies (R1, H1, H3, H3d, R5, R0) as grouped vertical
    bars using shared POLICY_SPECS colours, explicitly noting that R5 is evaluated without
    the contract-admissibility check (94/729 = 12.9% offline contract violations; see
    Fig. 9), and renders ORC strictly as a dotted upper-bound span + hollow diamond marker
    so it cannot be mistaken for an implementable method.
  • Retains the 0.80 dashed target benchmark line, justified in paper_src.md Sec. 6
    (L231, Accuracy target: 80% applied to held-out routed accuracy) and Sec. 7.4 (L295),
    plus FIGURE_PRODUCTION_SPECIFICATION.md Sec. 3 Fig. 4 (L252).
  • Reports point accuracy cleanly with explicit family sample sizes (n = 31–63) and
    no invented or partial per-family confidence intervals.
"""

from __future__ import annotations

import sys
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

import matplotlib.lines as mlines
import matplotlib.patches as mpatches
import matplotlib.pyplot as plt
import numpy as np

import shutil

SCRIPT_DIR = Path(__file__).resolve().parent
ROOT_SCRIPTS_DIR = SCRIPT_DIR.parent
if str(ROOT_SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_SCRIPTS_DIR))

import fig_style_and_io as fstyle  # noqa: E402
import validate_figure_data as vdata  # noqa: E402


EXPECTED_FAMILY_COUNTS: dict[str, int] = {
    "intent": 31,
    "sentiment": 32,
    "nli": 41,
    "multihop": 63,
    "factoid": 40,
    "math": 36,
}

FAMILY_DISPLAY_NAMES: dict[str, str] = {
    "intent": "Intent",
    "sentiment": "Sentiment",
    "nli": "NLI",
    "multihop": "Multihop",
    "factoid": "Factoid",
    "math": "Math",
}

EXPECTED_F4_SPEC: dict[str, dict[str, float]] = {
    "intent": {"R1": 0.6774, "H1": 0.8710, "H3": 0.9032, "H3d": 0.9032, "R5": 0.9032, "R0": 0.7742, "ORC": 1.0000},
    "sentiment": {"R1": 0.6875, "H1": 0.6875, "H3": 0.8125, "H3d": 0.8125, "R5": 0.8125, "R0": 0.8125, "ORC": 0.9688},
    "nli": {"R1": 0.4634, "H1": 0.8780, "H3": 0.8293, "H3d": 0.8293, "R5": 0.8780, "R0": 0.8780, "ORC": 0.9268},
    "multihop": {"R1": 0.5079, "H1": 0.8889, "H3": 0.8730, "H3d": 0.8889, "R5": 0.8889, "R0": 0.8889, "ORC": 0.9524},
    "factoid": {"R1": 0.0250, "H1": 0.8750, "H3": 0.8750, "H3d": 0.8750, "R5": 0.8750, "R0": 0.8750, "ORC": 0.8750},
    "math": {"R1": 0.4167, "H1": 0.7778, "H3": 0.7778, "H3d": 0.7778, "R5": 0.7778, "R0": 0.7778, "ORC": 0.9444},
}


@dataclass(frozen=True)
class FamilyPolicyMetric:
    family: str
    policy_short: str
    policy_full: str
    correct_count: int
    n: int
    recomputed_acc: float
    json_acc: float
    spec_acc: float


def load_and_validate_per_family(
    root: Path,
) -> tuple[dict[tuple[str, str], FamilyPolicyMetric], dict[str, int]]:
    """Load canonical per-family data via allowlist and validate all 42 combinations."""
    route_rows = vdata.load_canonical_jsonl("original_logs/route_v3_rows.jsonl", root=root)
    route_json = vdata.load_canonical_json("original_logs/route_v3.json", root=root)
    manifest = vdata.load_canonical_json("original_logs/clean_split_manifest.json", root=root)

    if len(route_rows) != 1701:
        raise ValueError(f"Expected 1,701 rows in route_v3_rows.jsonl, found {len(route_rows)}")

    # Verify manifest family counts
    manifest_counts = manifest.get("held_family_counts", {})
    if manifest_counts != EXPECTED_FAMILY_COUNTS:
        raise ValueError(
            f"clean_split_manifest held_family_counts mismatch: {manifest_counts} != {EXPECTED_FAMILY_COUNTS}"
        )
    if sum(manifest_counts.values()) != 243 or int(manifest.get("held_out_items", -1)) != 243:
        raise ValueError("Held-out family count total must equal 243")

    # Verify exact 7 policies across route_v3.json and route_v3_rows.jsonl
    expected_full_policies = set(fstyle.POLICY_NAME_MAP.keys())
    json_policies = {k for k in route_json if not k.startswith("_")}
    if json_policies != expected_full_policies:
        raise ValueError(
            f"Policy set mismatch in route_v3.json: missing={expected_full_policies - json_policies}, "
            f"extra={json_policies - expected_full_policies}"
        )

    # Index item records cleanly and detect any duplicates or missing combinations
    seen_pairs: Counter[tuple[str, str]] = Counter()
    cell_records: dict[tuple[str, str], list[dict]] = {}
    observed_families: set[str] = set()
    observed_policies: set[str] = set()

    for rec in route_rows:
        pol_full = rec["policy"]
        fam = rec["family"]
        item_id = rec["id"]
        observed_policies.add(pol_full)
        observed_families.add(fam)
        seen_pairs[(pol_full, item_id)] += 1
        if pol_full not in fstyle.POLICY_NAME_MAP:
            raise ValueError(f"Unexpected policy in route_v3_rows.jsonl: {pol_full!r}")
        short = fstyle.POLICY_NAME_MAP[pol_full]
        cell_records.setdefault((fam, short), []).append(rec)

    if observed_policies != expected_full_policies:
        raise ValueError(f"Policy set mismatch in JSONL: {observed_policies ^ expected_full_policies}")
    if observed_families != set(fstyle.FAMILY_ORDER):
        raise ValueError(f"Family set mismatch in JSONL: {observed_families ^ set(fstyle.FAMILY_ORDER)}")

    dup_items = [(p, iid, c) for (p, iid), c in seen_pairs.items() if c != 1]
    if dup_items or len(seen_pairs) != 7 * 243:
        raise ValueError(f"Duplicate or missing (policy, item_id) rows: dups={dup_items[:5]}, total={len(seen_pairs)}")

    if len(cell_records) != 42:
        raise ValueError(f"Expected 42 (family, policy) cells, found {len(cell_records)}")

    short_to_full = {short: full for full, short in fstyle.POLICY_NAME_MAP.items()}
    metrics: dict[tuple[str, str], FamilyPolicyMetric] = {}

    for fam in fstyle.FAMILY_ORDER:
        exp_n = EXPECTED_FAMILY_COUNTS[fam]
        for short in fstyle.POLICY_ORDER:
            full = short_to_full[short]
            recs = cell_records.get((fam, short), [])
            if len(recs) != exp_n:
                raise ValueError(f"Sample size mismatch for ({fam}, {short}): got {len(recs)}, expected {exp_n}")

            k = sum(1 for r in recs if r["correct"])
            re_acc = k / exp_n
            json_acc = float(route_json[full]["per_family_accuracy"][fam])
            spec_acc = EXPECTED_F4_SPEC[fam][short]

            if abs(re_acc - spec_acc) > 1e-4:
                raise AssertionError(
                    f"Spec accuracy mismatch for ({fam}, {short}): recomp={re_acc:.6f}, spec={spec_acc:.4f}"
                )
            if abs(round(re_acc, 3) - json_acc) > 5e-4:
                raise AssertionError(
                    f"JSON 3-d.p. accuracy mismatch for ({fam}, {short}): recomp={re_acc:.6f}, json={json_acc:.3f}"
                )

            metrics[(fam, short)] = FamilyPolicyMetric(
                family=fam,
                policy_short=short,
                policy_full=full,
                correct_count=k,
                n=exp_n,
                recomputed_acc=re_acc,
                json_acc=json_acc,
                spec_acc=spec_acc,
            )

    print("Validated Fig. 4 — all 42 (family x policy) accuracies:")
    print(f"  {'Family (n)':<16} {'Pol':<4} {'k/n':<8} {'Recomp':>8} {'JSON':>7} {'Spec':>8} {'Diff(Spec)':>11}")
    for fam in fstyle.FAMILY_ORDER:
        for short in fstyle.POLICY_ORDER:
            m = metrics[(fam, short)]
            diff = m.recomputed_acc - m.spec_acc
            print(
                f"  {fam + f' ({m.n})':<16} {short:<4} {f'{m.correct_count}/{m.n}':<8} "
                f"{m.recomputed_acc:8.4f} {m.json_acc:7.3f} {m.spec_acc:8.4f} {diff:+11.6f}"
            )
    return metrics, dict(EXPECTED_FAMILY_COUNTS)


def render_fig04(
    metrics: dict[tuple[str, str], FamilyPolicyMetric],
    family_counts: dict[str, int],
    out_stem: Path,
) -> tuple[Path, Path]:
    """Render publication-quality Figure 4 and export 300-DPI PNG + vector PDF."""
    fstyle.configure_rcparams()

    fig, ax = plt.subplots(figsize=fstyle.CANVAS_FIG4, facecolor=fstyle.CLR_BACKGROUND)
    fig.subplots_adjust(left=0.085, right=0.985, top=0.740, bottom=0.205)
    fstyle.setup_axes(ax, grid=True, grid_axis="y", open_spines=True)

    n_fam = len(fstyle.FAMILY_ORDER)
    x_centers = np.arange(n_fam, dtype=float)
    # 6 evaluated routing policies (note: R5 is contract-unchecked; see Fig. 9)
    evaluated_policies = fstyle.POLICY_ORDER_DEPLOYABLE  # ["R1", "H1", "H3", "H3d", "R5", "R0"]
    n_eval = len(evaluated_policies)
    bar_w = 0.122
    offsets = (np.arange(n_eval) - (n_eval - 1) / 2.0) * bar_w

    # Highlight MCQ-reformatted families (Factoid & Math) on the right side
    ax.axvspan(3.5, n_fam - 0.35, color="#F8FAFC", zorder=0)
    ax.axvline(3.5, color=fstyle.CLR_GRID_SUBTLE, linestyle="--", linewidth=0.9, zorder=1)

    # Subtle 0.80 accuracy target benchmark line (justified in paper_src.md Sec. 6 L231 & Sec. 7.4 L295; Spec §3 Fig. 4 L252)
    ax.axhline(0.80, color="#94A3B8", linestyle="--", linewidth=0.95, zorder=2)
    ax.text(
        n_fam - 0.38,
        0.808,
        "0.80 target",
        ha="right",
        va="bottom",
        fontsize=7.8,
        color="#64748B",
        bbox=dict(boxstyle="round,pad=0.12", facecolor="#F8FAFC", edgecolor="none", alpha=0.85),
        zorder=2,
    )

    # Grouped vertical bars for the 6 evaluated routing policies
    legend_handles = []
    for idx, short in enumerate(evaluated_policies):
        ps = fstyle.POLICY_SPECS[short]
        vals = [metrics[(fam, short)].recomputed_acc for fam in fstyle.FAMILY_ORDER]
        is_h3d = (short == "H3d")
        ax.bar(
            x_centers + offsets[idx],
            vals,
            width=bar_w * 0.92,
            color=ps["color"],
            edgecolor="#042F2E" if is_h3d else "none",
            linewidth=0.85 if is_h3d else 0.0,
            zorder=3,
        )
        legend_handles.append(
            mpatches.Patch(
                facecolor=ps["color"],
                edgecolor="#042F2E" if is_h3d else "none",
                linewidth=0.85 if is_h3d else 0.0,
                label=ps["label"],
            )
        )

    # Distinct ORC reference: dotted cluster-width span + hollow diamond + exact ceiling label
    orc_spec = fstyle.POLICY_SPECS["ORC"]
    span_half = (n_eval / 2.0) * bar_w + 0.015
    for fi, fam in enumerate(fstyle.FAMILY_ORDER):
        xc = x_centers[fi]
        y_orc = metrics[(fam, "ORC")].recomputed_acc
        ax.hlines(
            y_orc,
            xc - span_half,
            xc + span_half,
            colors=orc_spec["markeredgecolor"],
            linestyles=":",
            linewidth=1.4,
            zorder=5,
        )
        ax.plot(
            xc,
            y_orc,
            marker=orc_spec["marker"],
            markersize=7.2,
            markerfacecolor=orc_spec["markerfacecolor"],
            markeredgecolor=orc_spec["markeredgecolor"],
            markeredgewidth=1.35,
            linestyle="none",
            zorder=6,
        )
        ax.text(
            xc,
            y_orc + 0.026,
            f"{y_orc:.3f}",
            ha="center",
            va="bottom",
            fontsize=7.8,
            color="#374151",
            bbox=dict(boxstyle="round,pad=0.08", facecolor=fstyle.CLR_BACKGROUND, edgecolor="none", alpha=0.80),
            zorder=7,
        )

    # Label Factoid S1 collapse (0.025 = 1/40) with a horizontal callout in the clear corridor above R1
    x_fac_r1 = x_centers[4] + offsets[0]
    y_fac_r1 = metrics[("factoid", "R1")].recomputed_acc
    ax.annotate(
        "0.025\n(1/40)",
        xy=(x_fac_r1, y_fac_r1 + 0.008),
        xytext=(3.561, 0.235),
        ha="center",
        va="bottom",
        fontsize=6.9,
        linespacing=1.12,
        color="#334155",
        bbox=dict(
            boxstyle="round,pad=0.14",
            facecolor="#FFFFFF",
            edgecolor="#CBD5E1",
            linewidth=0.75,
            alpha=0.96,
        ),
        arrowprops=dict(
            arrowstyle="-|>,head_width=0.18,head_length=0.28",
            color="#475569",
            linewidth=0.85,
            shrinkA=1,
            shrinkB=2,
        ),
        zorder=8,
    )

    orc_proxy = mlines.Line2D(
        [],
        [],
        color=orc_spec["markeredgecolor"],
        linestyle=":",
        linewidth=1.4,
        marker=orc_spec["marker"],
        markersize=7.2,
        markerfacecolor=orc_spec["markerfacecolor"],
        markeredgecolor=orc_spec["markeredgecolor"],
        markeredgewidth=1.35,
        label=orc_spec["label"],
    )
    legend_handles.append(orc_proxy)

    # Group provenance tags neatly near top of plot box without touching divider or 1.000 label
    ax.text(
        1.55,
        1.10,
        "Category A: Native Benchmarks (n = 167)",
        ha="center",
        va="center",
        fontsize=8.0,
        fontweight="bold",
        color=fstyle.CLR_SECONDARY_INK,
    )
    ax.text(
        4.58,
        1.10,
        "Category D: MCQ (n = 76)",
        ha="center",
        va="center",
        fontsize=8.0,
        fontweight="bold",
        color=fstyle.CLR_SECONDARY_INK,
    )

    # Axes ticks, limits, and labels
    ax.set_xlim(-0.55, n_fam - 0.35)
    ax.set_ylim(0.0, 1.14)
    ax.set_yticks([0.0, 0.2, 0.4, 0.6, 0.8, 1.0])
    ax.set_yticklabels(["0.0", "0.2", "0.4", "0.6", "0.8", "1.0"], fontsize=9.0)
    ax.set_ylabel("Accuracy (point estimate)", fontsize=9.8, labelpad=6)

    ax.set_xticks(x_centers)
    ax.set_xticklabels(
        [f"{FAMILY_DISPLAY_NAMES[f]}\n(n={family_counts[f]})" for f in fstyle.FAMILY_ORDER],
        fontsize=9.0,
    )

    # Compact two-row legend strictly above axes (zero bar overlap)
    leg = ax.legend(
        handles=legend_handles,
        loc="lower center",
        bbox_to_anchor=(0.50, 1.015),
        ncol=4,
        frameon=False,
        columnspacing=1.15,
        handletextpad=0.5,
        handlelength=1.6,
        fontsize=8.3,
    )
    for txt in leg.get_texts():
        txt.set_color(fstyle.CLR_PRIMARY_INK)

    # Concise figure header & explicit unequal-n uncertainty note
    fig.suptitle(
        "Per-Family Policy Accuracy (N = 243 Held-Out Items)",
        x=0.525,
        y=0.96,
        fontsize=12.0,
        fontweight="bold",
        color=fstyle.CLR_PRIMARY_INK,
    )
    fig.text(
        0.525,
        0.895,
        "Six evaluated routing policies (bars) compared against an unattainable per-item oracle upper bound (ORC diamonds).",
        ha="center",
        va="center",
        fontsize=8.8,
        color=fstyle.CLR_SECONDARY_INK,
    )
    fig.text(
        0.50,
        0.018,
        (
            "Note: Unequal family sizes (n = 31–63; 1 item = 1.6–3.2 pp); per-family 95% CIs omitted (unavailable across all 7 policies).\n"
            "R5 is contract-unchecked (fold-wise CV τ=0.70: 34/729 = 4.7% violations vs. fixed-0.65: 94/729 = 12.9%, Fig. 9); ORC is non-deployable."
        ),
        ha="center",
        va="bottom",
        fontsize=7.2,
        linespacing=1.35,
        color=fstyle.CLR_SECONDARY_INK,
    )

    return fstyle.save_figure(fig, out_stem, dpi=fstyle.DPI, close=True)


def main() -> int:
    root = fstyle.repo_root()
    metrics, family_counts = load_and_validate_per_family(root)
    out_stem = root / "final_figures_phase4a" / "fig04"
    png_path, pdf_path = render_fig04(metrics, family_counts, out_stem)
    ms_png = root / "reports" / "final_manuscript" / "paper_build" / "figures_phase4a" / "fig04_phase4a.png"
    ms_png.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(png_path, ms_png)
    print(f"Exported Figure 4:")
    print(f"  PNG: {png_path} ({png_path.stat().st_size:,} B)")
    print(f"  PDF: {pdf_path} ({pdf_path.stat().st_size:,} B)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
