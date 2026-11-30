"""
generate_fig05_by_source.py — Manuscript Figure 5: Held-Out Accuracy by Source Dataset
======================================================================================

Generates:
  • final_figures/fig05.png  (300 DPI)
  • final_figures/fig05.pdf  (vector PDF, embedded TrueType fonts via pdf.fonttype=42)

Canonical Sources (enforced via validate_figure_data allowlist):
  • generated_outputs/csv_v4_resolved/fig02_accuracy_by_source.csv
  • generated_outputs/csv_v4_resolved/heldout_item_table.csv
  • original_logs/route_v3_rows.jsonl
  • datasets/bench_v02_items_provenance.jsonl

Provenance & Bootstrap Method Notes:
  • Uses ONLY the ORIGINAL PRESERVED RUN (`N = 243` held-out items; 167 Category A
    native benchmark items across 6 datasets + 76 Category D MCQ-reformatted items
    across 2 datasets).
  • Compares strictly three systems: System-1 (`R1 always-S1`), System-2 (`R0 always-S2`),
    and Full HARP (`H3d HARP-v3 + difficulty gate (nested)`), using the shared
    fig_style_and_io palette (#64748B, #1E293B, #0F766E).
  • Exact Bootstrap CI Method (verified from figure_scripts/analysis_v4_resolved.py L93-100):
      - Statistic: sample mean of binary 0/1 item correctness within each source slice
      - Generator & Seed: `numpy.random.default_rng(0)` (`RNG_SEED = 0`)
      - Resamples: `n_boot = 5000` with replacement (`rng.integers(0, n, size=(5000, n))`)
      - Interval: equal-tailed percentile CI (`np.percentile(m, 2.5)`, `np.percentile(m, 97.5)`),
        rounded to 4 decimal places matching fig02_accuracy_by_source.csv.
  • Degenerate [1.000, 1.000] CIs (CLINC150 S2 12/12; BoolQ S2 25/25 & H3d 25/25):
      - Suppressed zero-height error-bar caps (rather than drawing misleading flat caps
        atop 1.000 bars) and disclosed explicitly in the figure footnote.
"""

from __future__ import annotations

import sys
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

import matplotlib.patches as mpatches
import matplotlib.pyplot as plt
import numpy as np

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import fig_style_and_io as fstyle  # noqa: E402
import validate_figure_data as vdata  # noqa: E402


EXPECTED_N_ITEMS = 243
EXPECTED_CAT_A = 167
EXPECTED_CAT_D = 76
EXPECTED_CSV_ROWS = 24
BOOT_SEED = 0
BOOT_RESAMPLES = 5000
TOL = 1e-4

SOURCE_META: list[tuple[str, str, str, int]] = [
    # (source_key, display_name, expected_category, expected_n)
    ("banking77", "Banking77", "A", 19),
    ("clinc150", "CLINC150", "A", 12),
    ("sst2", "SST-2", "A", 32),
    ("snli", "SNLI", "A", 41),
    ("boolq", "BoolQ", "A", 25),
    ("strategyqa", "StrategyQA", "A", 38),
    ("triviaqa", "TriviaQA", "D", 40),
    ("gsm8k", "GSM8K", "D", 36),
]

SYSTEM_SPECS: list[tuple[str, str, str, str]] = [
    # (csv_system_name, jsonl_policy_key, display_label, color)
    ("System-1 (R1)", "R1 always-S1", "System-1 (R1 always-S1)", fstyle.CLR_R1),
    ("System-2 (R0)", "R0 always-S2", "System-2 (R0 always-S2)", fstyle.CLR_R0),
    ("HARP (H3d)", "H3d HARP-v3 + difficulty gate (nested)", "Full HARP (H3d)", fstyle.CLR_H3D),
]

EXPECTED_SOURCE_COUNTS: dict[str, dict[str, tuple[int, int, float]]] = {
    # source: {csv_system: (k_correct, n_total, expected_acc)}
    "banking77":  {"System-1 (R1)": (16, 19, 0.8421), "System-2 (R0)": (12, 19, 0.6316), "HARP (H3d)": (17, 19, 0.8947)},
    "clinc150":   {"System-1 (R1)": (5, 12, 0.4167),  "System-2 (R0)": (12, 12, 1.0000), "HARP (H3d)": (11, 12, 0.9167)},
    "sst2":       {"System-1 (R1)": (22, 32, 0.6875), "System-2 (R0)": (26, 32, 0.8125), "HARP (H3d)": (26, 32, 0.8125)},
    "snli":       {"System-1 (R1)": (19, 41, 0.4634), "System-2 (R0)": (36, 41, 0.8780), "HARP (H3d)": (34, 41, 0.8293)},
    "boolq":      {"System-1 (R1)": (13, 25, 0.5200), "System-2 (R0)": (25, 25, 1.0000), "HARP (H3d)": (25, 25, 1.0000)},
    "strategyqa": {"System-1 (R1)": (19, 38, 0.5000), "System-2 (R0)": (31, 38, 0.8158), "HARP (H3d)": (31, 38, 0.8158)},
    "triviaqa":   {"System-1 (R1)": (1, 40, 0.0250),  "System-2 (R0)": (35, 40, 0.8750), "HARP (H3d)": (35, 40, 0.8750)},
    "gsm8k":      {"System-1 (R1)": (15, 36, 0.4167), "System-2 (R0)": (28, 36, 0.7778), "HARP (H3d)": (28, 36, 0.7778)},
}


@dataclass(frozen=True)
class SourceSystemMetric:
    source: str
    system: str
    category: str
    k_correct: int
    n: int
    recomp_acc: float
    csv_acc: float
    csv_ci_lo: float
    csv_ci_hi: float
    boot_ci_lo: float
    boot_ci_hi: float


def boot_mean_percentile(vals: list[int], n_boot: int = BOOT_RESAMPLES, seed: int = BOOT_SEED) -> tuple[float, float, float]:
    """Reproduce exact analysis_v4_resolved.boot_mean percentile bootstrap CI."""
    rng = np.random.default_rng(seed)
    v = np.asarray(vals, dtype=float)
    idx = rng.integers(0, len(v), size=(n_boot, len(v)))
    m = v[idx].mean(axis=1)
    return float(v.mean()), float(np.percentile(m, 2.5)), float(np.percentile(m, 97.5))


def load_and_validate_by_source(root: Path) -> dict[tuple[str, str], SourceSystemMetric]:
    """Load canonical CSV/item table/JSONL/provenance and validate all 24 cells."""
    csv_rows = vdata.load_canonical_csv("generated_outputs/csv_v4_resolved/fig02_accuracy_by_source.csv", root)
    held_rows = vdata.load_canonical_csv("generated_outputs/csv_v4_resolved/heldout_item_table.csv", root)
    route_rows = vdata.load_canonical_jsonl("original_logs/route_v3_rows.jsonl", root)
    prov_rows = vdata.load_canonical_jsonl("datasets/bench_v02_items_provenance.jsonl", root)

    # 1. Validate held-out & provenance totals (N = 243, Cat A = 167, Cat D = 76)
    if len(held_rows) != EXPECTED_N_ITEMS:
        raise AssertionError(f"Expected {EXPECTED_N_ITEMS} held-out rows, got {len(held_rows)}")

    prov_by_id = {r["id"]: r for r in prov_rows}
    if len(prov_by_id) != 1135:
        raise AssertionError(f"Expected 1,135 total provenance items, got {len(prov_by_id)}")

    held_by_id = {r["id"]: r for r in held_rows}
    if len(held_by_id) != EXPECTED_N_ITEMS:
        raise AssertionError("Duplicate IDs found in heldout_item_table.csv")

    cat_counts = Counter()
    src_counts = Counter()
    for row in held_rows:
        item_id = row["id"]
        p = prov_by_id.get(item_id)
        if p is None:
            raise AssertionError(f"Held-out ID {item_id} missing from provenance file")
        if row["src"] != p["src"] or row["category"] != p["provenance_category"]:
            raise AssertionError(f"Provenance mismatch on {item_id}: CSV=({row['src']},{row['category']}) vs prov=({p['src']},{p['provenance_category']})")
        cat_counts[row["category"]] += 1
        src_counts[row["src"]] += 1

    if cat_counts["A"] != EXPECTED_CAT_A or cat_counts["D"] != EXPECTED_CAT_D or sum(cat_counts.values()) != EXPECTED_N_ITEMS:
        raise AssertionError(f"Unexpected category counts: {dict(cat_counts)}")

    expected_src_list = [s for s, _, _, _ in SOURCE_META]
    if sorted(src_counts.keys()) != sorted(expected_src_list) or len(src_counts) != 8:
        raise AssertionError(f"Unexpected source dataset keys: {sorted(src_counts.keys())}")
    for src, _, exp_cat, exp_n in SOURCE_META:
        if src_counts[src] != exp_n:
            raise AssertionError(f"{src}: expected n={exp_n}, got {src_counts[src]}")
        cats = {r["category"] for r in held_rows if r["src"] == src}
        if cats != {exp_cat}:
            raise AssertionError(f"{src}: expected category {{{exp_cat}}}, got {cats}")

    # 2. Validate CSV structure (24 rows = 8 datasets x 3 systems)
    if len(csv_rows) != EXPECTED_CSV_ROWS:
        raise AssertionError(f"Expected {EXPECTED_CSV_ROWS} CSV rows, got {len(csv_rows)}")
    csv_map: dict[tuple[str, str], dict[str, str]] = {}
    for row in csv_rows:
        key = (row["source"], row["system"])
        if key in csv_map:
            raise AssertionError(f"Duplicate (source, system) row in CSV: {key}")
        csv_map[key] = row

    expected_pairs = {(src, sys_name) for src, _, _, _ in SOURCE_META for sys_name, _, _, _ in SYSTEM_SPECS}
    if set(csv_map.keys()) != expected_pairs:
        raise AssertionError(f"CSV key mismatch: {set(csv_map.keys()) ^ expected_pairs}")

    # 3. Index route_v3_rows.jsonl for S1, S2, H3d
    pol_by_id: dict[str, dict[str, dict]] = {}
    for row in route_rows:
        pol_by_id.setdefault(row["policy"], {})[row["id"]] = row

    for _, full_key, _, _ in SYSTEM_SPECS:
        if len(pol_by_id.get(full_key, {})) != EXPECTED_N_ITEMS:
            raise AssertionError(f"Policy {full_key} missing or incomplete in route_v3_rows.jsonl")

    # Also cross-check heldout_item_table.csv s1_correct / s2_correct vs R1 / R0 JSONL
    for row in held_rows:
        item_id = row["id"]
        if int(row["s1_correct"]) != int(bool(pol_by_id["R1 always-S1"][item_id]["correct"])):
            raise AssertionError(f"S1 mismatch between CSV and JSONL for {item_id}")
        if int(row["s2_correct"]) != int(bool(pol_by_id["R0 always-S2"][item_id]["correct"])):
            raise AssertionError(f"S2 mismatch between CSV and JSONL for {item_id}")

    # 4. Validate accuracy, integer fractions k/n, and exact bootstrap CIs across all 24 cells
    metrics: dict[tuple[str, str], SourceSystemMetric] = {}
    max_ci_diff = 0.0
    print("Validated Fig. 5 — Held-Out Accuracy & Bootstrap CIs by Source (24 cells):")
    print(f"  {'Dataset (n,Cat)':<18} {'System':<14} {'k/n':<7} {'Acc':>7} {'Spec':>7} {'CSV [CI_lo, CI_hi]':>21} {'Recomp Boot':>19}")

    for src, disp, cat, exp_n in SOURCE_META:
        sub_ids = [r["id"] for r in held_rows if r["src"] == src]
        if len(sub_ids) != exp_n:
            raise AssertionError(f"{src}: sub_ids={len(sub_ids)} != {exp_n}")

        for csv_sys, jsonl_pol, _, _ in SYSTEM_SPECS:
            vals = [1 if pol_by_id[jsonl_pol][i]["correct"] else 0 for i in sub_ids]
            k_corr = sum(vals)
            exp_k, exp_n_tbl, exp_acc = EXPECTED_SOURCE_COUNTS[src][csv_sys]
            if (k_corr, exp_n) != (exp_k, exp_n_tbl):
                raise AssertionError(f"({src}, {csv_sys}): count {k_corr}/{exp_n} != {exp_k}/{exp_n_tbl}")

            re_mean, boot_lo, boot_hi = boot_mean_percentile(vals, n_boot=BOOT_RESAMPLES, seed=BOOT_SEED)
            if abs(re_mean - exp_acc) > TOL:
                raise AssertionError(f"({src}, {csv_sys}): acc {re_mean:.6f} != expected {exp_acc:.4f}")

            c_row = csv_map[(src, csv_sys)]
            csv_n = int(c_row["n"])
            csv_acc = float(c_row["accuracy"])
            csv_lo = float(c_row["ci_lo"])
            csv_hi = float(c_row["ci_hi"])

            if csv_n != exp_n or abs(csv_acc - re_mean) > TOL:
                raise AssertionError(f"({src}, {csv_sys}): CSV ({csv_n}, {csv_acc}) != ({exp_n}, {re_mean:.4f})")

            d_lo = abs(round(boot_lo, 4) - round(csv_lo, 4))
            d_hi = abs(round(boot_hi, 4) - round(csv_hi, 4))
            max_ci_diff = max(max_ci_diff, d_lo, d_hi)
            if d_lo > 2e-4 or d_hi > 2e-4:
                raise AssertionError(
                    f"({src}, {csv_sys}): bootstrap CI [{boot_lo:.4f}, {boot_hi:.4f}] != CSV [{csv_lo:.4f}, {csv_hi:.4f}]"
                )
            if not (0.0 <= csv_lo <= re_mean <= csv_hi <= 1.0):
                raise AssertionError(f"({src}, {csv_sys}): CI ordering invalid")

            metrics[(src, csv_sys)] = SourceSystemMetric(
                source=src,
                system=csv_sys,
                category=cat,
                k_correct=k_corr,
                n=exp_n,
                recomp_acc=re_mean,
                csv_acc=csv_acc,
                csv_ci_lo=csv_lo,
                csv_ci_hi=csv_hi,
                boot_ci_lo=boot_lo,
                boot_ci_hi=boot_hi,
            )
            print(
                f"  {f'{disp} ({exp_n},{cat})':<18} {csv_sys:<14} {f'{k_corr}/{exp_n}':<7} "
                f"{re_mean:7.4f} {exp_acc:7.4f} "
                f"[{csv_lo:.4f}, {csv_hi:.4f}] "
                f"[{boot_lo:.4f}, {boot_hi:.4f}]"
            )

    print(
        f"  Totals: Cat A={EXPECTED_CAT_A}, Cat D={EXPECTED_CAT_D}, Overall={EXPECTED_N_ITEMS} | "
        f"Max 4-d.p. bootstrap CI delta vs CSV = {max_ci_diff:.4f}"
    )
    return metrics


def render_fig05(metrics: dict[tuple[str, str], SourceSystemMetric], out_stem: Path) -> tuple[Path, Path]:
    """Render publication-quality Figure 5 and export 300-DPI PNG + vector PDF."""
    fstyle.configure_rcparams()

    fig, ax = plt.subplots(figsize=fstyle.CANVAS_FIG5, facecolor=fstyle.CLR_BACKGROUND)
    fig.subplots_adjust(left=0.088, right=0.985, top=0.755, bottom=0.220)
    fstyle.setup_axes(ax, grid=True, grid_axis="y", open_spines=True)

    # Extra spacing between Category A (6 native datasets) and Category D (2 MCQ datasets)
    x_centers = np.array([0.0, 1.0, 2.0, 3.0, 4.0, 5.0, 6.55, 7.60], dtype=float)
    divider_x = 5.65
    x_min, x_max = -0.52, 8.45

    bar_w = 0.235
    offsets = np.array([-bar_w, 0.0, bar_w], dtype=float)

    # Subtle background tint & vertical dashed divider isolating Category D (MCQ-reformatted)
    ax.axvspan(divider_x, x_max, color="#F8FAFC", zorder=0)
    ax.axvline(divider_x, color=fstyle.CLR_GRID_SUBTLE, linestyle="--", linewidth=1.0, zorder=1)

    legend_handles: list[mpatches.Patch] = []
    for sys_idx, (csv_sys, _, disp_label, col) in enumerate(SYSTEM_SPECS):
        is_h3d = csv_sys == "HARP (H3d)"
        xs = x_centers + offsets[sys_idx]

        heights = np.array([metrics[(src, csv_sys)].recomp_acc for src, _, _, _ in SOURCE_META], dtype=float)
        ax.bar(
            xs,
            heights,
            width=bar_w * 0.91,
            color=col,
            edgecolor="#042F2E" if is_h3d else "none",
            linewidth=0.95 if is_h3d else 0.0,
            alpha=1.0 if is_h3d else 0.90,
            zorder=3 if not is_h3d else 4,
        )

        # Draw error bars per bar, skipping degenerate [1.000, 1.000] intervals to avoid zero-height cap artifacts
        for i, (src, _, _, _) in enumerate(SOURCE_META):
            m = metrics[(src, csv_sys)]
            ci_span = m.csv_ci_hi - m.csv_ci_lo
            if ci_span <= 1e-6 and abs(m.recomp_acc - 1.0) <= 1e-6:
                continue
            err_lo = max(0.0, m.recomp_acc - m.csv_ci_lo)
            err_hi = max(0.0, m.csv_ci_hi - m.recomp_acc)
            ax.errorbar(
                xs[i],
                m.recomp_acc,
                yerr=[[err_lo], [err_hi]],
                fmt="none",
                ecolor="#042F2E" if is_h3d else "#334155",
                elinewidth=1.15 if is_h3d else 0.95,
                capsize=2.4,
                capthick=0.95 if is_h3d else 0.85,
                alpha=0.92 if is_h3d else 0.80,
                zorder=5,
            )

        legend_handles.append(
            mpatches.Patch(
                facecolor=col,
                edgecolor="#042F2E" if is_h3d else "none",
                linewidth=0.95 if is_h3d else 0.0,
                alpha=1.0 if is_h3d else 0.90,
                label=disp_label,
            )
        )

    # Top provenance category span labels neatly in the headroom above y = 1.00
    ax.text(
        2.50,
        1.050,
        "Category A: Native Benchmarks (n=167)",
        ha="center",
        va="center",
        fontsize=8.0,
        fontweight="bold",
        color=fstyle.CLR_PRIMARY_INK,
        zorder=6,
    )
    ax.text(
        7.06,
        1.050,
        "Category D: MCQ-Reformatted (n=76)",
        ha="center",
        va="center",
        fontsize=7.8,
        fontweight="bold",
        color=fstyle.CLR_PRIMARY_INK,
        zorder=6,
    )

    # Axes limits, ticks, labels
    ax.set_xlim(x_min, x_max)
    ax.set_ylim(0.0, 1.09)
    ax.set_yticks([0.0, 0.2, 0.4, 0.6, 0.8, 1.0])
    ax.set_yticklabels(["0.0", "0.2", "0.4", "0.6", "0.8", "1.0"], fontsize=9.0)
    ax.set_ylabel("Accuracy (95% bootstrap CI)", fontsize=9.8, labelpad=6)

    ax.set_xticks(x_centers)
    ax.set_xticklabels(
        [f"{disp}\n(n={n})" for _, disp, _, n in SOURCE_META],
        fontsize=8.6,
    )

    # Horizontal legend cleanly above the plot box
    leg = ax.legend(
        handles=legend_handles,
        loc="lower center",
        bbox_to_anchor=(0.50, 1.015),
        ncol=3,
        frameon=False,
        columnspacing=1.5,
        handletextpad=0.5,
        handlelength=1.6,
        fontsize=8.6,
    )
    for txt in leg.get_texts():
        txt.set_color(fstyle.CLR_PRIMARY_INK)

    # Concise figure title, subtitle, and descriptive provenance/CI footer
    fig.suptitle(
        "Held-Out Accuracy by Source Dataset (N = 243)",
        x=0.535,
        y=0.955,
        fontsize=fstyle.FONTSIZE_TITLE,
        fontweight="bold",
        color=fstyle.CLR_PRIMARY_INK,
    )
    fig.text(
        0.535,
        0.888,
        "System-1 (R1), System-2 (R0), and Full HARP (H3d) with descriptive 95% bootstrap CIs (5,000 resamples)",
        ha="center",
        va="center",
        fontsize=8.7,
        color=fstyle.CLR_SECONDARY_INK,
    )
    fig.text(
        0.50,
        0.016,
        (
            "Note: Descriptive 95% percentile bootstrap CIs (seed 0); omitted for 1.000 [1.0, 1.0] perfect scores (CLINC150 S2 12/12; BoolQ S2 & H3d 25/25).\n"
            "Intervals for n = 12–19 are wide. Category A vs. D reflects confounded task and MCQ-formatting differences; CIs are not significance tests."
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
    metrics = load_and_validate_by_source(root)
    out_stem = root / "final_figures" / "fig05"
    png_path, pdf_path = render_fig05(metrics, out_stem)
    print(
        f"Exported Figure 5:\n"
        f"  PNG: {png_path} ({png_path.stat().st_size:,} B)\n"
        f"  PDF: {pdf_path} ({pdf_path.stat().st_size:,} B)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
