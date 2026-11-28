"""Figure 3: Routed Accuracy versus S2 Share (Current Repository Run).

Reference: Research paper Section 7.4, Figure 3.

Data Provenance & Integrity:
- Reads exclusively from `Logs/route_v3.json` (no model retraining, no external
  API calls, and no hardcoded published paper values).
- Exports `figures/figure03_routing_data_current_run.csv`,
  `figures/figure03_routing_current_run.png` (300 DPI), and
  `figures/figure03_routing_current_run.pdf` (vector PDF).
- Explicitly labels outputs as a CURRENT REPOSITORY RUN and notes that no
  statistical superiority over always-S2 (R0) is claimed.
"""

import csv
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.axes_grid1.inset_locator import inset_axes, mark_inset


HERE = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.dirname(HERE)
SUMMARY_PATH = os.path.join(REPO_ROOT, "Logs", "route_v3.json")
CSV_PATH = os.path.join(HERE, "figure03_routing_data_current_run.csv")

# Mapping from exact JSON policy keys to abbreviations, roles, and restrained academic colors
POLICY_SPECS = [
    {
        "key": "R0 always-S2",
        "abbr": "R0",
        "label": "R0: always-S2",
        "deployable": True,
        "color": "#1E293B",
        "marker": "s",
        "size": 70,
    },
    {
        "key": "R1 always-S1",
        "abbr": "R1",
        "label": "R1: always-S1",
        "deployable": True,
        "color": "#64748B",
        "marker": "^",
        "size": 76,
    },
    {
        "key": "R5 global conf threshold (nested)",
        "abbr": "R5",
        "label": "R5: global conf threshold",
        "deployable": True,
        "color": "#2563EB",
        "marker": "o",
        "size": 74,
    },
    {
        "key": "H1 legacy HARP (d<=0.45 & conf>=0.65)",
        "abbr": "H1",
        "label": "H1: legacy HARP",
        "deployable": True,
        "color": "#D97706",
        "marker": "P",
        "size": 82,
    },
    {
        "key": "H3 HARP-v3 per-family conf (nested)",
        "abbr": "H3",
        "label": "H3: HARP-v3 (per-family)",
        "deployable": True,
        "color": "#059669",
        "marker": "v",
        "size": 78,
    },
    {
        "key": "H3d HARP-v3 + difficulty gate (nested)",
        "abbr": "H3d",
        "label": "H3d: HARP-v3 + difficulty",
        "deployable": True,
        "color": "#0F766E",
        "marker": "o",
        "size": 74,
    },
    {
        "key": "ORC oracle (not a policy)",
        "abbr": "ORC",
        "label": "ORC: oracle (unattainable upper bound)",
        "deployable": False,
        "color": "#6B7280",
        "marker": "D",
        "size": 74,
    },
]


def load_and_validate_policies(json_path=SUMMARY_PATH):
    """Extract all 7 policies from Logs/route_v3.json and validate asymmetric error bars."""
    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    records = []
    for spec in POLICY_SPECS:
        key = spec["key"]
        if key not in data:
            raise KeyError(f"Expected policy key {key!r} not found in {json_path}")
        entry = data[key]

        n = int(entry["n"])
        acc = float(entry["accuracy"])
        s2_share = float(entry["s2_share"])
        ci = entry["accuracy_ci95"]
        if len(ci) != 2:
            raise ValueError(f"Expected 2-element accuracy_ci95 for {key}, got {ci}")
        ci_lower = float(ci[0])
        ci_upper = float(ci[1])

        lower_error = acc - ci_lower
        upper_error = ci_upper - acc

        # Strict domain and ordering assertions
        if n != 243:
            raise ValueError(f"Expected n=243 for {key}, got {n}")
        if not (0.0 <= s2_share <= 1.0):
            raise ValueError(f"s2_share out of [0, 1] for {key}: {s2_share}")
        if not (0.0 <= ci_lower <= acc <= ci_upper <= 1.0):
            raise ValueError(f"Invalid accuracy/CI ordering for {key}: {ci_lower}, {acc}, {ci_upper}")
        if lower_error < 0.0 or upper_error < 0.0:
            raise ValueError(f"Negative error bar for {key}: ({lower_error}, {upper_error})")

        records.append({
            **spec,
            "n": n,
            "accuracy": acc,
            "s2_share": s2_share,
            "ci_lower": ci_lower,
            "ci_upper": ci_upper,
            "lower_error": lower_error,
            "upper_error": upper_error,
        })

    return records


def save_csv(records, csv_path=CSV_PATH):
    """Write extracted policy coordinates and error bars to CSV."""
    fieldnames = [
        "policy_abbr",
        "policy_key",
        "is_deployable",
        "n",
        "s2_share",
        "accuracy",
        "ci_lower",
        "ci_upper",
        "lower_error",
        "upper_error",
    ]
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for r in records:
            writer.writerow({
                "policy_abbr": r["abbr"],
                "policy_key": r["key"],
                "is_deployable": r["deployable"],
                "n": r["n"],
                "s2_share": f"{r['s2_share']:.4f}",
                "accuracy": f"{r['accuracy']:.4f}",
                "ci_lower": f"{r['ci_lower']:.4f}",
                "ci_upper": f"{r['ci_upper']:.4f}",
                "lower_error": f"{r['lower_error']:.4f}",
                "upper_error": f"{r['upper_error']:.4f}",
            })


def plot_routing_scatter(records, out_dir):
    """Plot routed accuracy vs. S2 share with asymmetric 95% CIs and zoomed cluster inset."""
    plt.rcParams.update({
        "font.family": "sans-serif",
        "font.sans-serif": ["DejaVu Sans", "Arial", "Helvetica"],
        "mathtext.fontset": "dejavusans",
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
    })

    fig, ax = plt.subplots(figsize=(9.4, 6.8), dpi=300)
    fig.patch.set_facecolor("#FFFFFF")
    ax.set_facecolor("#FFFFFF")

    # Horizontal dashed 80% accuracy target line
    ax.axhline(
        0.80, linestyle="--", linewidth=1.35, color="#B91C1C", alpha=0.82, zorder=1
    )
    ax.text(
        0.02, 0.807, "80% accuracy target",
        ha="left", va="bottom", fontsize=8.8, fontweight="bold", color="#991B1B",
        bbox=dict(boxstyle="round,pad=0.14", facecolor="#FFFFFF", edgecolor="none", alpha=0.85),
        zorder=5
    )

    # Plot all 7 policies at exact unjittered coordinates on main [0, 1] panel
    for r in records:
        is_orc = not r["deployable"]
        err_alpha = 0.55 if is_orc else 0.78
        err_ls = ":" if is_orc else "-"
        marker_fc = "#E5E7EB" if is_orc else r["color"]
        marker_ec = r["color"]

        eb = ax.errorbar(
            r["s2_share"], r["accuracy"],
            yerr=[[r["lower_error"]], [r["upper_error"]]],
            fmt=r["marker"],
            markersize=8.2 if not is_orc else 8.0,
            color=marker_fc,
            markeredgecolor=marker_ec,
            markeredgewidth=1.4 if is_orc else 1.0,
            ecolor=r["color"],
            elinewidth=1.45,
            capsize=3.5,
            capthick=1.2,
            alpha=0.92 if not is_orc else 0.85,
            label=r["label"],
            zorder=4 if not is_orc else 3,
        )
        for bar_line in eb[2]:
            bar_line.set_alpha(err_alpha)
            bar_line.set_linestyle(err_ls)

    # Label R1 and ORC directly on the main panel
    by_abbr = {r["abbr"]: r for r in records}
    r1 = by_abbr["R1"]
    ax.annotate(
        f"R1 ({r1['s2_share']:.3f}, {r1['accuracy']:.3f})",
        xy=(r1["s2_share"], r1["accuracy"]),
        xytext=(0.045, r1["accuracy"] + 0.012),
        ha="left", va="center", fontsize=8.8, fontweight="bold", color=r1["color"],
        arrowprops=dict(arrowstyle="-", color=r1["color"], lw=0.9, alpha=0.7),
        zorder=6
    )

    orc = by_abbr["ORC"]
    ax.annotate(
        f"ORC ({orc['s2_share']:.3f}, {orc['accuracy']:.3f})\nUnattainable upper bound\n(not a deployable policy)",
        xy=(orc["s2_share"], orc["accuracy"]),
        xytext=(0.5556, 0.862),
        ha="center", va="center", fontsize=8.1, fontweight="bold", color="#4B5563",
        arrowprops=dict(arrowstyle="-", color="#6B7280", lw=0.9, alpha=0.8),
        bbox=dict(boxstyle="round,pad=0.22", facecolor="#F9FAFB", edgecolor="#D1D5DB", lw=0.8),
        zorder=6
    )

    # Axes styling (fractions between 0 and 1)
    ax.set_xlim(-0.05, 1.05)
    ax.set_ylim(0.32, 1.02)
    ax.set_xticks([0.0, 0.2, 0.4, 0.6, 0.8, 1.0])
    ax.set_yticks([0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0])
    ax.tick_params(axis="both", labelsize=9.3, colors="#1F2937")
    ax.grid(True, linestyle=":", linewidth=0.8, color="#E5E7EB", zorder=0)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color("#4B5563")
    ax.spines["bottom"].set_color("#4B5563")

    ax.set_xlabel("S2 Share (Fraction Escalated to System-2)", fontsize=10.6,
                  fontweight="bold", color="#1F2937", labelpad=8)
    ax.set_ylabel("Routed Accuracy (243 Held-Out Items)", fontsize=10.6,
                  fontweight="bold", color="#1F2937", labelpad=8)

    # Legend in upper-left open area
    ax.legend(
        loc="upper left", frameon=True, facecolor="#FFFFFF", edgecolor="#CBD5E1",
        fontsize=8.0, labelspacing=0.42, borderpad=0.55, framealpha=0.95
    )

    # ------------------------------------------------------------------
    # Zoomed Inset for Adaptive & Baseline Cluster [0.755, 1.022] x [0.775, 0.918]
    # Placed in the large empty bottom-right quadrant below the 0.80 target line
    # ------------------------------------------------------------------
    axins = ax.inset_axes([0.34, 0.075, 0.62, 0.485])
    axins.set_facecolor("#FCFCFD")
    axins.axhline(0.80, linestyle="--", linewidth=1.15, color="#B91C1C", alpha=0.78, zorder=1)
    axins.text(
        0.957, 0.7955, "0.80 target",
        ha="center", va="top", fontsize=7.6, fontweight="bold", color="#991B1B",
        bbox=dict(boxstyle="round,pad=0.08", facecolor="#FCFCFD", edgecolor="none", alpha=0.85),
        zorder=5
    )

    cluster_abbrs = ["H1", "H3", "H3d", "R5", "R0"]
    for abbr in cluster_abbrs:
        r = by_abbr[abbr]
        eb = axins.errorbar(
            r["s2_share"], r["accuracy"],
            yerr=[[r["lower_error"]], [r["upper_error"]]],
            fmt=r["marker"],
            markersize=8.0,
            color=r["color"],
            markeredgecolor="#FFFFFF",
            markeredgewidth=0.7,
            ecolor=r["color"],
            elinewidth=1.45,
            capsize=3.5,
            capthick=1.2,
            alpha=0.92,
            zorder=4,
        )
        for bar_line in eb[2]:
            bar_line.set_alpha(0.75)

    # Clean two-line callouts for every cluster policy (zero bar or text overlaps)
    inset_labels = {
        "H1":  (0.8148, 0.8395, 0.803, 0.838, "right"),
        "H3":  (0.8683, 0.8477, 0.857, 0.819, "right"),
        "H3d": (0.8724, 0.8519, 0.857, 0.886, "right"),
        "R5":  (0.9136, 0.8519, 0.927, 0.882, "left"),
        "R0":  (1.0000, 0.8436, 0.986, 0.822, "right"),
    }
    for abbr, (px, py, tx, ty, ha) in inset_labels.items():
        r = by_abbr[abbr]
        axins.annotate(
            f"{abbr}\n({r['s2_share']:.3f}, {r['accuracy']:.3f})",
            xy=(px, py), xytext=(tx, ty),
            ha=ha, va="center", fontsize=7.6, fontweight="bold", color=r["color"],
            arrowprops=dict(arrowstyle="-", color=r["color"], lw=0.9, alpha=0.8),
            bbox=dict(boxstyle="round,pad=0.14", facecolor="#FFFFFF", edgecolor="none", alpha=0.9),
            zorder=6
        )

    axins.set_xlim(0.732, 1.022)
    axins.set_ylim(0.775, 0.918)
    axins.set_xticks([0.75, 0.80, 0.85, 0.90, 0.95, 1.00])
    axins.set_yticks([0.78, 0.82, 0.86, 0.90])
    axins.tick_params(axis="both", labelsize=7.7, colors="#374151")
    axins.grid(True, linestyle=":", linewidth=0.7, color="#E5E7EB", zorder=0)
    axins.set_title("Zoom: Adaptive & Always-S2 Cluster (95% CIs)",
                    fontsize=8.6, fontweight="bold", color="#1F2937", pad=5)
    for sp in axins.spines.values():
        sp.set_color("#94A3B8")
        sp.set_linewidth(1.0)

    # Connect zoomed inset cleanly to main-plot region
    mark_inset(ax, axins, loc1=1, loc2=2, fc="none", ec="#94A3B8", lw=0.95, ls="--")

    # Title, subtitle, and integrity footer
    fig.suptitle(
        "Routed Accuracy versus S2 Share (CURRENT REPOSITORY RUN)",
        fontsize=12.4, fontweight="bold", color="#1F2937", y=0.975
    )
    ax.set_title(
        "243 held-out items (label-only traffic, nested 5-fold CV, 95% bootstrap CIs; "
        "current run selected LR-tfidf-C3 for sentiment)",
        fontsize=8.9, style="italic", color="#4B5563", pad=10
    )
    fig.text(
        0.5, 0.014,
        "CURRENT REPOSITORY RUN from Logs/route_v3.json (not a reproduction of published Table 5 / Fig. 3). "
        "Adaptive policies show no statistically significant difference vs. R0.",
        ha="center", va="bottom", fontsize=8.0, color="#4B5563"
    )

    os.makedirs(out_dir, exist_ok=True)
    png_path = os.path.join(out_dir, "figure03_routing_current_run.png")
    pdf_path = os.path.join(out_dir, "figure03_routing_current_run.pdf")
    fig.savefig(png_path, dpi=300, bbox_inches="tight", pad_inches=0.18)
    fig.savefig(pdf_path, bbox_inches="tight", pad_inches=0.18)
    plt.close(fig)
    return png_path, pdf_path


def main():
    records = load_and_validate_policies(SUMMARY_PATH)
    save_csv(records, CSV_PATH)

    print("=== Validation Report: Logs/route_v3.json -> Figure 3 (Current Run, N=243) ===")
    print(f"{'Abbr':<5} | {'Deployable':<10} | {'S2 Share':>8} | {'Accuracy':>8} | {'95% CI':>17} | {'Err (- / +)':>17}")
    print("-" * 80)
    for r in records:
        ci_str = f"[{r['ci_lower']:.4f}, {r['ci_upper']:.4f}]"
        err_str = f"-{r['lower_error']:.4f} / +{r['upper_error']:.4f}"
        print(f"{r['abbr']:<5} | {str(r['deployable']):<10} | {r['s2_share']:>8.4f} | {r['accuracy']:>8.4f} | {ci_str:>17} | {err_str:>17}")

    png_path, pdf_path = plot_routing_scatter(records, HERE)
    print(f"\nSaved CSV: {CSV_PATH}")
    print(f"Saved PNG: {png_path}")
    print(f"Saved PDF: {pdf_path}")


if __name__ == "__main__":
    main()
