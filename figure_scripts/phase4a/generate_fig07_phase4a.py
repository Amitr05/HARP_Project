"""
generate_fig07_bootstrap.py — Manuscript Figure 7: Bootstrap Uncertainty & Paired Differences
=============================================================================================

Generates:
  • final_figures/fig07.png  (300 DPI)
  • final_figures/fig07.pdf  (vector PDF, embedded TrueType fonts via pdf.fonttype=42)

Canonical Sources (enforced via validate_figure_data allowlist):
  • original_logs/route_v3_rows.jsonl
  • original_logs/route_v3.json
  • original_logs/route_v3_paired.json
  • generated_outputs/csv_v4_resolved/fig10_bootstrap.csv

Exact Resampling Methodology (reproduced verbatim from original scripts):
  • Panel A (Marginal Accuracy — original_scripts/route_v3.py L221-230;
    figure_scripts/analysis_v4_resolved.py L47-57, L457-470):
      - Input sequence: per-policy binary correctness [1 if correct else 0] in exact
        file row order of original_logs/route_v3_rows.jsonl (N = 243).
      - RNG & seed: `random.Random(0)` instantiated independently per policy.
      - Resamples: B = 2,000 draws; per draw, `idx = [rng.randrange(243) for _ in range(243)]`,
        integer sum `k = sum(vals[i] for i in idx)`, statistic `k / 243`.
      - 95% CI: sort stats ascending; endpoints `stats[int(0.025 * 2000)]` (index 50)
        and `stats[int(0.975 * 2000)]` (index 1950), rounded to 4 d.p.
  • Panel B (Paired Difference vs. R0 always-S2 — original_scripts/paired_diff.py L8-29;
    figure_scripts/analysis_v4_resolved.py L60-71, L474-480):
      - Input ordering: `ids = sorted(pol_by_id["R0 always-S2"].keys())` (N = 243).
      - RNG & seed: `random.Random(0)` (`rng.seed(0)` per comparison).
      - Exact item pairing: each draw samples one index tuple `idx = [rng.randrange(243) for _ in range(243)]`
        applied identically to both policy and baseline R0, giving paired sum
        `k_diff = sum(c_pol[ids[j]] - c_r0[ids[j]] for j in idx)` and `100.0 * k_diff / 243.0` pp.
      - Resamples: B = 5,000 draws; sort stats ascending; endpoints `stats[int(0.025 * 5000)]`
        (index 125) and `stats[int(0.975 * 5000)]` (index 4875), rounded to 2 d.p.
      - McNemar exact two-sided binomial p-value from discordant counts (b, c).

Discrete Lattice Visualization:
  • Both bootstrap quantities lie on discrete integer lattices (1/243 in Panel A;
    100/243 ≈ 0.4115 pp in Panel B). Each panel renders stacked ridgeline exact empirical
    PMF step outlines (`step(..., where="mid")`) with light translucent fills plus a
    horizontal 95% CI whisker & point estimate directly beneath each distribution — eliminating
    40-bin aliasing spikes, muddy histogram overlap, and legend collisions.
"""

from __future__ import annotations

import math
import random
import sys
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

import shutil

SCRIPT_DIR = Path(__file__).resolve().parent
ROOT_SCRIPTS_DIR = SCRIPT_DIR.parent
if str(ROOT_SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_SCRIPTS_DIR))

import fig_style_and_io as fstyle  # noqa: E402
import validate_figure_data as vdata  # noqa: E402


N_ITEMS = 243
B_MARGINAL = 2000
B_PAIRED = 5000
SEED = 0

MARGINAL_SPECS: list[tuple[str, str, str, str, int, float, float, float]] = [
    # (short, full_key, csv_policy_name, color, exp_k, exp_acc, exp_lo, exp_hi)
    ("R0",  "R0 always-S2",                         "always-S2",       fstyle.CLR_R0,  205, 0.8436, 0.7984, 0.8889),
    ("H3d", "H3d HARP-v3 + difficulty gate (nested)", "HARP full (H3d)", fstyle.CLR_H3D, 207, 0.8519, 0.8066, 0.8971),
    ("R5",  "R5 global conf threshold (nested)",    "R5 global",       fstyle.CLR_R5,  209, 0.8601, 0.8148, 0.9012),
]

PAIRED_SPECS: list[tuple[str, str, str, str, float, float, float, int, int, float]] = [
    # (short, full_key, csv_policy_name, color, exp_diff_pp, exp_lo_pp, exp_hi_pp, exp_b, exp_c, exp_p)
    ("H3",  "H3 HARP-v3 per-family conf (nested)",   "H3 - always-S2",              fstyle.CLR_H3,  0.41, -2.47, 3.29, 7, 6, 1.000),
    ("H3d", "H3d HARP-v3 + difficulty gate (nested)", "HARP full (H3d) - always-S2", fstyle.CLR_H3D, 0.82, -2.06, 3.70, 7, 5, 0.774),
    ("R5",  "R5 global conf threshold (nested)",     "R5 - always-S2",              fstyle.CLR_R5,  1.65, -0.41, 3.70, 5, 1, 0.219),
]


@dataclass(frozen=True)
class MarginalResult:
    short: str
    csv_name: str
    color: str
    k_correct: int
    n: int
    obs_acc: float
    ci_lo: float
    ci_hi: float
    k_counts: Counter[int]


@dataclass(frozen=True)
class PairedResult:
    short: str
    csv_name: str
    color: str
    diff_pp: float
    ci_lo_pp: float
    ci_hi_pp: float
    b_better: int
    c_worse: int
    mcnemar_p: float
    kdiff_counts: Counter[int]


def _exact_mcnemar_p(b: int, c: int) -> float:
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    tail = sum(math.comb(n, i) for i in range(k + 1)) * (0.5 ** n)
    return min(1.0, 2.0 * tail)


def _marginal_bootstrap_exact(vals: list[int], n_boot: int = B_MARGINAL, seed: int = SEED) -> tuple[list[float], Counter[int]]:
    """Exact reproduction of original_scripts/route_v3.py bootstrap()."""
    rng = random.Random(seed)
    n = len(vals)
    stats: list[float] = []
    k_counts: Counter[int] = Counter()
    for _ in range(n_boot):
        idx = [rng.randrange(n) for _ in range(n)]
        k = sum(vals[i] for i in idx)
        k_counts[k] += 1
        stats.append(k / n)
    stats.sort()
    return stats, k_counts


def _paired_bootstrap_exact(
    pol_vals: list[int],
    r0_vals: list[int],
    n_boot: int = B_PAIRED,
    seed: int = SEED,
) -> tuple[list[float], Counter[int]]:
    """Exact reproduction of original_scripts/paired_diff.py with identical sampled indices."""
    rng = random.Random(seed)
    n = len(pol_vals)
    diffs = [p - b for p, b in zip(pol_vals, r0_vals)]
    stats: list[float] = []
    kdiff_counts: Counter[int] = Counter()
    for _ in range(n_boot):
        idx = [rng.randrange(n) for _ in range(n)]
        # Verify identical item indices yield identical paired sum
        k_pair = sum(pol_vals[i] - r0_vals[i] for i in idx)
        k_diff = sum(diffs[i] for i in idx)
        if k_pair != k_diff:
            raise AssertionError("Paired index invariant violated")
        kdiff_counts[k_pair] += 1
        stats.append(100.0 * k_pair / n)
    stats.sort()
    return stats, kdiff_counts


def load_and_validate_bootstrap(
    root: Path,
) -> tuple[list[MarginalResult], list[PairedResult]]:
    """Load canonical sources via allowlist, validate all tuples, and run exact resamples."""
    route_rows = vdata.load_canonical_jsonl("original_logs/route_v3_rows.jsonl", root)
    route_v3 = vdata.load_canonical_json("original_logs/route_v3.json", root)
    route_paired = vdata.load_canonical_json("original_logs/route_v3_paired.json", root)
    csv_rows = vdata.load_canonical_csv("generated_outputs/csv_v4_resolved/fig10_bootstrap.csv", root)

    # Confirm original preserved run
    if route_v3.get("_s1_selection", {}).get("sentiment") != "NB-count":
        raise AssertionError("Expected canonical original run sentiment model NB-count")

    if len(route_rows) != 7 * N_ITEMS:
        raise AssertionError(f"Expected 1,701 rows in route_v3_rows.jsonl, got {len(route_rows)}")
    if len(csv_rows) != 6:
        raise AssertionError(f"Expected 6 rows in fig10_bootstrap.csv, got {len(csv_rows)}")

    csv_by_key = {(r["quantity"], r["policy"]): r for r in csv_rows}
    if len(csv_by_key) != 6:
        raise AssertionError("Duplicate keys in fig10_bootstrap.csv")

    # Preserve exact JSONL file order per policy AND build ID maps
    pol_ordered: dict[str, list[dict]] = {}
    pol_by_id: dict[str, dict[str, dict]] = {}
    for row in route_rows:
        pol_ordered.setdefault(row["policy"], []).append(row)
        pol_by_id.setdefault(row["policy"], {})[row["id"]] = row

    # ---- Panel A: Marginal Bootstrap (B = 2,000, file order, random.Random(0)) ----
    marginal_results: list[MarginalResult] = []
    print(f"Validated Fig. 7 Panel A — Marginal Accuracy Bootstrap (B = {B_MARGINAL:,}, seed = {SEED}):")
    for short, full_key, csv_name, color, exp_k, exp_acc, exp_lo, exp_hi in MARGINAL_SPECS:
        rows_p = pol_ordered[full_key]
        if len(rows_p) != N_ITEMS:
            raise AssertionError(f"{short}: expected {N_ITEMS} rows, got {len(rows_p)}")

        vals = [1 if r["correct"] else 0 for r in rows_p]
        k_corr = sum(vals)
        if k_corr != exp_k:
            raise AssertionError(f"{short}: expected {exp_k}/{N_ITEMS} correct, got {k_corr}/{N_ITEMS}")

        obs_acc = round(k_corr / N_ITEMS, 4)
        stats, k_counts = _marginal_bootstrap_exact(vals, n_boot=B_MARGINAL, seed=SEED)
        if len(stats) != B_MARGINAL or sum(k_counts.values()) != B_MARGINAL:
            raise AssertionError(f"{short}: resample count != {B_MARGINAL}")

        ci_lo = round(stats[int(0.025 * B_MARGINAL)], 4)
        ci_hi = round(stats[int(0.975 * B_MARGINAL)], 4)

        if (obs_acc, ci_lo, ci_hi) != (exp_acc, exp_lo, exp_hi):
            raise AssertionError(
                f"{short}: recomputed {(obs_acc, ci_lo, ci_hi)} != expected {(exp_acc, exp_lo, exp_hi)}"
            )

        # Anti-stale checks
        if short == "R0" and ci_lo == 0.7942:
            raise AssertionError("Stale R0 lower CI 0.7942 detected!")
        if short == "H3d" and ci_hi == 0.8930:
            raise AssertionError("Stale H3d upper CI 0.8930 detected!")

        # Cross-check route_v3.json and resolved CSV
        rj = route_v3[full_key]
        if (round(float(rj["accuracy"]), 4), round(float(rj["accuracy_ci95"][0]), 4), round(float(rj["accuracy_ci95"][1]), 4)) != (obs_acc, ci_lo, ci_hi):
            raise AssertionError(f"{short}: mismatch vs route_v3.json")

        cr = csv_by_key[("bootstrap accuracy", csv_name)]
        if (round(float(cr["estimate"]), 4), round(float(cr["ci_lo"]), 4), round(float(cr["ci_hi"]), 4)) != (obs_acc, ci_lo, ci_hi):
            raise AssertionError(f"{short}: mismatch vs fig10_bootstrap.csv")

        marginal_results.append(MarginalResult(short, csv_name, color, k_corr, N_ITEMS, obs_acc, ci_lo, ci_hi, k_counts))
        print(f"  {short:<4} ({k_corr}/{N_ITEMS}): acc={obs_acc:.4f}, 95% CI=[{ci_lo:.4f}, {ci_hi:.4f}] | JSON & CSV match")

    # ---- Panel B: Paired Bootstrap vs. R0 (B = 5,000, sorted-ID order, random.Random(0)) ----
    r0_key = "R0 always-S2"
    sorted_ids = sorted(pol_by_id[r0_key].keys())
    if len(sorted_ids) != N_ITEMS:
        raise AssertionError(f"Expected {N_ITEMS} sorted R0 IDs, got {len(sorted_ids)}")
    r0_vals = [1 if pol_by_id[r0_key][i]["correct"] else 0 for i in sorted_ids]

    paired_results: list[PairedResult] = []
    print(f"\nValidated Fig. 7 Panel B — Paired Differences vs R0 (B = {B_PAIRED:,}, seed = {SEED}):")
    for short, full_key, csv_name, color, exp_diff, exp_lo, exp_hi, exp_b, exp_c, exp_p in PAIRED_SPECS:
        if sorted(pol_by_id[full_key].keys()) != sorted_ids:
            raise AssertionError(f"{short}: ID set mismatch vs R0")
        pol_vals = [1 if pol_by_id[full_key][i]["correct"] else 0 for i in sorted_ids]

        b_better = sum(1 for p, b in zip(pol_vals, r0_vals) if p == 1 and b == 0)
        c_worse = sum(1 for p, b in zip(pol_vals, r0_vals) if p == 0 and b == 1)
        mean_pp = round(100.0 * (sum(pol_vals) - sum(r0_vals)) / N_ITEMS, 2)
        p_val = round(_exact_mcnemar_p(b_better, c_worse), 3)

        stats, kdiff_counts = _paired_bootstrap_exact(pol_vals, r0_vals, n_boot=B_PAIRED, seed=SEED)
        if len(stats) != B_PAIRED or sum(kdiff_counts.values()) != B_PAIRED:
            raise AssertionError(f"{short} - R0: resample count != {B_PAIRED}")

        ci_lo = round(stats[int(0.025 * B_PAIRED)], 2)
        ci_hi = round(stats[int(0.975 * B_PAIRED)], 2)

        if (mean_pp, ci_lo, ci_hi, b_better, c_worse, p_val) != (exp_diff, exp_lo, exp_hi, exp_b, exp_c, round(exp_p, 3)):
            raise AssertionError(
                f"{short} - R0: recomputed {(mean_pp, ci_lo, ci_hi, b_better, c_worse, p_val)} "
                f"!= expected {(exp_diff, exp_lo, exp_hi, exp_b, exp_c, round(exp_p, 3))}"
            )

        # Anti-stale check: resolved R5 lower CI MUST be -0.41, NOT 0.0
        if short == "R5" and ci_lo != -0.41:
            raise AssertionError(f"Expected resolved R5 - R0 lower CI == -0.41, got {ci_lo}")

        if not (ci_lo <= 0.0 <= ci_hi):
            raise AssertionError(f"{short} - R0 paired CI [{ci_lo}, {ci_hi}] unexpectedly excludes 0")

        # Cross-check route_v3_paired.json and resolved CSV
        pj = route_paired[full_key]
        if list(pj) != [mean_pp, ci_lo, ci_hi, b_better, c_worse]:
            raise AssertionError(f"{short} - R0 mismatch vs route_v3_paired.json: {pj}")

        cr = csv_by_key[("paired difference (points)", csv_name)]
        if (round(float(cr["estimate"]), 2), round(float(cr["ci_lo"]), 2), round(float(cr["ci_hi"]), 2)) != (mean_pp, ci_lo, ci_hi):
            raise AssertionError(f"{short} - R0 mismatch vs fig10_bootstrap.csv")

        paired_results.append(
            PairedResult(short, csv_name, color, mean_pp, ci_lo, ci_hi, b_better, c_worse, p_val, kdiff_counts)
        )
        print(
            f"  {short} - R0: {mean_pp:+.2f} pp, 95% CI=[{ci_lo:+.2f}, {ci_hi:+.2f}], "
            f"disc=({b_better}/{c_worse}), McNemar p={p_val:.3f} | JSON & CSV match"
        )

    return marginal_results, paired_results


def render_fig07(
    marginal: list[MarginalResult],
    paired: list[PairedResult],
    out_stem: Path,
) -> tuple[Path, Path]:
    """Render Figure 7 stacked discrete-lattice PMF ridgelines + 95% CI whiskers."""
    fstyle.configure_rcparams()

    fig, (ax_a, ax_b) = plt.subplots(
        1, 2,
        figsize=fstyle.CANVAS_FIG7,
        facecolor=fstyle.CLR_BACKGROUND,
    )
    fig.subplots_adjust(left=0.042, right=0.985, top=0.775, bottom=0.205, wspace=0.14)

    # Vertical track spacing: baseline at 0.32, 1.50, 2.68; PMF peak capped at 0.48;
    # horizontal 95% CI whisker right below baseline at y_base - 0.14; header strictly above peak at y_base + 0.56.
    y_bases = [0.32, 1.50, 2.68]

    # =======================================================================
    #  Panel A — Marginal Accuracy Distributions (B = 2,000, lattice 1/243)
    # =======================================================================
    fstyle.setup_axes(ax_a, grid=True, grid_axis="x", open_spines=True)
    ax_a.spines["left"].set_visible(False)

    max_pmf_a = max(max(m.k_counts.values()) / B_MARGINAL for m in marginal)
    scale_a = 0.48 / max_pmf_a

    panel_a_titles = {
        "R0": "always-S2 (R0)",
        "H3d": "Full HARP (H3d)",
        "R5": "R5 global* (unchecked)",
    }

    for y0, m in zip(y_bases, marginal):
        ks_present = sorted(m.k_counts.keys())
        k_grid = np.arange(ks_present[0] - 1, ks_present[-1] + 2)
        xs = k_grid / float(N_ITEMS)
        pmf = np.array([m.k_counts.get(int(k), 0) / float(B_MARGINAL) for k in k_grid], dtype=float)
        ys = y0 + scale_a * pmf

        # Baseline + exact discrete empirical lattice step outline
        ax_a.plot([xs[0], xs[-1]], [y0, y0], color="#CBD5E1", linewidth=0.75, zorder=1)
        ax_a.fill_between(xs, y0, ys, step="mid", color=m.color, alpha=0.17, zorder=2)
        ax_a.step(xs, ys, where="mid", color=m.color, linewidth=1.35, zorder=3)

        # Separate horizontal 95% CI whisker + observed accuracy marker beneath baseline
        y_ci = y0 - 0.14
        ax_a.plot([m.ci_lo, m.ci_hi], [y_ci, y_ci], color=m.color, linewidth=2.0, solid_capstyle="butt", zorder=4)
        ax_a.plot([m.ci_lo, m.ci_lo], [y_ci - 0.045, y_ci + 0.045], color=m.color, linewidth=1.35, zorder=4)
        ax_a.plot([m.ci_hi, m.ci_hi], [y_ci - 0.045, y_ci + 0.045], color=m.color, linewidth=1.35, zorder=4)
        ax_a.plot(
            m.obs_acc,
            y_ci,
            marker="o" if m.short != "R0" else "s",
            markersize=5.2,
            color=m.color,
            markeredgecolor="#FFFFFF",
            markeredgewidth=0.65,
            zorder=5,
        )

        # Clean left & right track labels strictly above peak envelope (y0 + 0.56 > y0 + 0.48)
        ax_a.text(
            0.772,
            y0 + 0.56,
            f"{panel_a_titles[m.short]}  ({m.k_correct}/{m.n})",
            ha="left",
            va="bottom",
            fontsize=7.8,
            fontweight="bold",
            color=m.color,
            zorder=6,
        )
        ax_a.text(
            0.916,
            y0 + 0.56,
            f"{m.obs_acc:.4f} [{m.ci_lo:.4f}, {m.ci_hi:.4f}]",
            ha="right",
            va="bottom",
            fontsize=7.6,
            color=fstyle.CLR_PRIMARY_INK,
            zorder=6,
        )

    ax_a.set_xlim(0.768, 0.920)
    ax_a.set_ylim(0.02, 3.82)
    ax_a.set_yticks([])
    ax_a.set_xticks([0.78, 0.80, 0.82, 0.84, 0.86, 0.88, 0.90])
    ax_a.set_xticklabels(["0.78", "0.80", "0.82", "0.84", "0.86", "0.88", "0.90"], fontsize=8.4)
    ax_a.set_xlabel("Routed accuracy (discrete 1/243 lattice)", fontsize=9.2, labelpad=6)
    ax_a.set_title(
        "A. Marginal Accuracy (B = 2,000 resamples)",
        fontsize=9.6,
        fontweight="bold",
        color=fstyle.CLR_PRIMARY_INK,
        pad=8,
    )

    # =======================================================================
    #  Panel B — Paired Differences vs R0 (B = 5,000, lattice 100/243 pp)
    # =======================================================================
    fstyle.setup_axes(ax_b, grid=True, grid_axis="x", open_spines=True)
    ax_b.spines["left"].set_visible(False)

    # Prominent dashed vertical zero-difference reference with dedicated top headroom label
    ax_b.axvline(0.0, color="#374151", linestyle="--", linewidth=1.25, zorder=2)
    ax_b.text(
        0.0,
        3.64,
        "0.0 pp (no difference)",
        ha="center",
        va="center",
        fontsize=7.4,
        fontweight="bold",
        color="#374151",
        bbox=dict(boxstyle="round,pad=0.14", facecolor="#F8FAFC", edgecolor="#CBD5E1", linewidth=0.75, alpha=0.96),
        zorder=7,
    )

    max_pmf_b = max(max(p.kdiff_counts.values()) / B_PAIRED for p in paired)
    scale_b = 0.48 / max_pmf_b

    panel_b_titles = {
        "H3":  "H3 − R0",
        "H3d": "H3d − R0",
        "R5":  "R5* − R0 (unchecked)",
    }

    for y0, p in zip(y_bases, paired):
        ks_present = sorted(p.kdiff_counts.keys())
        k_grid = np.arange(ks_present[0] - 1, ks_present[-1] + 2)
        xs = 100.0 * k_grid / float(N_ITEMS)
        pmf = np.array([p.kdiff_counts.get(int(k), 0) / float(B_PAIRED) for k in k_grid], dtype=float)
        ys = y0 + scale_b * pmf

        ax_b.plot([xs[0], xs[-1]], [y0, y0], color="#CBD5E1", linewidth=0.75, zorder=1)
        ax_b.fill_between(xs, y0, ys, step="mid", color=p.color, alpha=0.17, zorder=2)
        ax_b.step(xs, ys, where="mid", color=p.color, linewidth=1.35, zorder=3)

        # Horizontal 95% paired CI whisker + point difference beneath baseline (all cross 0)
        y_ci = y0 - 0.14
        ax_b.plot([p.ci_lo_pp, p.ci_hi_pp], [y_ci, y_ci], color=p.color, linewidth=2.0, solid_capstyle="butt", zorder=4)
        ax_b.plot([p.ci_lo_pp, p.ci_lo_pp], [y_ci - 0.045, y_ci + 0.045], color=p.color, linewidth=1.35, zorder=4)
        ax_b.plot([p.ci_hi_pp, p.ci_hi_pp], [y_ci - 0.045, y_ci + 0.045], color=p.color, linewidth=1.35, zorder=4)
        ax_b.plot(
            p.diff_pp,
            y_ci,
            marker="v" if p.short == "H3" else "o",
            markersize=5.2,
            color=p.color,
            markeredgecolor="#FFFFFF",
            markeredgewidth=0.65,
            zorder=5,
        )

        # Clean header & summary strictly above ridge peak envelope and clear of x=0 dashed line
        ax_b.text(
            -5.28,
            y0 + 0.56,
            panel_b_titles[p.short],
            ha="left",
            va="bottom",
            fontsize=7.7,
            fontweight="bold",
            color=p.color,
            zorder=6,
        )
        ax_b.text(
            5.32,
            y0 + 0.56,
            f"{p.diff_pp:+.2f} [{p.ci_lo_pp:+.2f}, {p.ci_hi_pp:+.2f}] (p={p.mcnemar_p:.3f})",
            ha="right",
            va="bottom",
            fontsize=7.4,
            color=fstyle.CLR_PRIMARY_INK,
            bbox=dict(boxstyle="round,pad=0.06", facecolor=fstyle.CLR_BACKGROUND, edgecolor="none", alpha=0.88),
            zorder=6,
        )

    ax_b.set_xlim(-5.5, 5.5)
    ax_b.set_ylim(0.02, 3.82)
    ax_b.set_yticks([])
    ax_b.set_xticks([-4, -2, 0, 2, 4])
    ax_b.set_xticklabels(["-4", "-2", "0", "+2", "+4"], fontsize=8.4)
    ax_b.set_xlabel("Paired difference vs. R0 (percentage points, 0.41 pp lattice)", fontsize=9.2, labelpad=6)
    ax_b.set_title(
        "B. Paired Differences vs. always-S2 (B = 5,000 resamples)",
        fontsize=9.6,
        fontweight="bold",
        color=fstyle.CLR_PRIMARY_INK,
        pad=8,
    )

    # Concise publication header & note
    fig.suptitle(
        "Bootstrap Uncertainty and Paired Accuracy Differences",
        x=0.515,
        y=0.958,
        fontsize=fstyle.FONTSIZE_TITLE,
        fontweight="bold",
        color=fstyle.CLR_PRIMARY_INK,
    )
    fig.text(
        0.515,
        0.886,
        "2,000 marginal and 5,000 paired resamples on 243 held-out items",
        ha="center",
        va="center",
        fontsize=9.0,
        color=fstyle.CLR_SECONDARY_INK,
    )
    fig.text(
        0.515,
        0.014,
        (
            "All three adaptive-policy paired 95% confidence intervals versus R0 include zero (exact McNemar p ≥ 0.219; horizontal bars show 95% CIs).\n"
            "*R5 is contract-unchecked (fold-wise CV: 34/729 = 4.7% offline violations vs. fixed-0.65: 94/729 = 12.9%, Fig. 9). Point estimates do not show superiority."
        ),
        ha="center",
        va="bottom",
        fontsize=7.1,
        linespacing=1.35,
        color=fstyle.CLR_SECONDARY_INK,
    )

    return fstyle.save_figure(fig, out_stem, dpi=fstyle.DPI, close=True)


def main() -> int:
    root = fstyle.repo_root()
    marginal, paired = load_and_validate_bootstrap(root)
    out_stem = root / "final_figures_phase4a" / "fig07"
    png_path, pdf_path = render_fig07(marginal, paired, out_stem)
    ms_png = root / "reports" / "final_manuscript" / "paper_build" / "figures_phase4a" / "fig07_phase4a.png"
    ms_png.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(png_path, ms_png)
    print(
        f"Exported Figure 7:\n"
        f"  PNG: {png_path} ({png_path.stat().st_size:,} B)\n"
        f"  PDF: {pdf_path} ({pdf_path.stat().st_size:,} B)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
