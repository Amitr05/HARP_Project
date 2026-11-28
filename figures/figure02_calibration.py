"""Figure 2: System-1 Reliability and Calibration Diagram (Current Repository Run).

Reference: Research paper Section 7.3 (page 13), Fig. 2.

Data Provenance & Integrity Note:
- Logs/route_v3_rows.jsonl persists item-level predictions (`s1_correct`), but
  route_v3.py (`evaluate()`) omits `s1_conf` from the per-row JSONL output.
- On initial generation (when `figures/figure02_calibration_data.csv` does not
  exist yet), this script executes `s1_v3.run_selection()` + `route_v3.build_eval()`
  in memory (with disk writes blocked), validates the 243 predictions against
  `Logs/route_v3.json` and `Logs/route_v3_rows.jsonl`, and caches them to
  `figures/figure02_calibration_data.csv` (`item_id, family, s1_conf, s1_correct`).
- On all subsequent runs, this script reads `figures/figure02_calibration_data.csv`
  directly without re-fitting System-1 models.
- Because the current environment/repository selects `LR-tfidf-C3` for sentiment
  (rather than the published paper's `NB-count`), outputs are explicitly named
  `figure02_calibration_current_run.*` and must not be labeled as a reproduction
  of the published Table 4 / Fig. 2 values.
"""

import builtins
import csv
import io
import json
import os
import sys
import unittest.mock as mock

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D


HERE = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.dirname(HERE)
ROWS_PATH = os.path.join(REPO_ROOT, "Logs", "route_v3_rows.jsonl")
SUMMARY_PATH = os.path.join(REPO_ROOT, "Logs", "route_v3.json")
CSV_PATH = os.path.join(HERE, "figure02_calibration_data.csv")

PALETTE = {
    "bg": "#FFFFFF",
    "ink": "#1F2937",
    "muted": "#4B5563",
    "grid": "#E5E7EB",
    "band": "#F9FAFB",
    "diag": "#374151",
    "point": "#2563EB",
    "point_edge": "#1E3A8A",
    "box_bg": "#F8FAFC",
    "box_edge": "#CBD5E1",
}


def load_logged_artifacts():
    """Load R1 item correctness from route_v3_rows.jsonl and _calibration from route_v3.json."""
    with open(ROWS_PATH, "r", encoding="utf-8") as f:
        r1_rows = [
            json.loads(line)
            for line in f
            if json.loads(line).get("policy") == "R1 always-S1"
        ]
    with open(SUMMARY_PATH, "r", encoding="utf-8") as f:
        route_summary = json.load(f)
    return r1_rows, route_summary


def extract_item_level_s1_eval():
    """Obtain 243 item-level (s1_conf, s1_correct) observations in memory without disk writes."""
    if REPO_ROOT not in sys.path:
        sys.path.insert(0, REPO_ROOT)

    orig_open = builtins.open

    def read_only_open(file, mode="r", *args, **kwargs):
        if any(m in mode for m in ("w", "a", "+")):
            return io.StringIO()
        return orig_open(file, mode, *args, **kwargs)

    with mock.patch("builtins.open", side_effect=read_only_open):
        import s1_v3 as S
        import route_v3 as R

        frozen, sel = S.run_selection()
        eval_rows = R.build_eval(frozen)

    return eval_rows, sel


def save_calibration_csv(eval_rows, csv_path=CSV_PATH):
    """Persist validated 243 item-level S1 calibration observations to CSV."""
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["item_id", "family", "s1_conf", "s1_correct"])
        for r in eval_rows:
            writer.writerow([
                r["id"],
                r["family"],
                repr(float(r["s1_conf"])),
                bool(r["s1_correct"]),
            ])


def load_calibration_csv(csv_path=CSV_PATH):
    """Load the 243 item-level S1 calibration observations from CSV."""
    rows = []
    with open(csv_path, "r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        expected_cols = ["item_id", "family", "s1_conf", "s1_correct"]
        if reader.fieldnames != expected_cols:
            raise ValueError(f"Expected CSV columns {expected_cols}, got {reader.fieldnames}")
        for row in reader:
            raw_corr = row["s1_correct"].strip().lower()
            if raw_corr in ("true", "1"):
                corr = True
            elif raw_corr in ("false", "0"):
                corr = False
            else:
                raise ValueError(f"Invalid binary s1_correct value: {row['s1_correct']!r}")
            rows.append({
                "id": row["item_id"],
                "family": row["family"],
                "s1_conf": float(row["s1_conf"]),
                "s1_correct": corr,
            })
    return rows


def compute_calibration_bins(eval_rows, n_bins=10):
    """Compute 10 equal-width calibration bins, ECE, and Brier score from item-level rows."""
    # Validation 1: Exact held-out count
    if len(eval_rows) != 243:
        raise ValueError(f"Expected 243 held-out records, got {len(eval_rows)}")

    confs = np.array([r["s1_conf"] for r in eval_rows], dtype=float)
    corrects = np.array([r["s1_correct"] for r in eval_rows])

    # Validation 2: Confidence values in [0, 1] and finite
    if not np.all(np.isfinite(confs)) or np.any(confs < 0.0) or np.any(confs > 1.0):
        raise ValueError("Confidence values must be finite and within [0, 1].")

    # Validation 3: Correctness must be strictly binary
    if not np.all(np.isin(corrects.astype(int), [0, 1])) or corrects.dtype != bool:
        raise ValueError("Correctness values must be binary booleans.")
    y = corrects.astype(float)

    bins = []
    ece = 0.0
    n_total = len(eval_rows)

    for b in range(n_bins):
        lo = b / n_bins
        hi = (b + 1) / n_bins
        if b < n_bins - 1:
            mask = (confs >= lo) & (confs < hi)
        else:
            mask = (confs >= lo) & (confs <= hi)

        count = int(mask.sum())
        if count > 0:
            mean_conf = float(confs[mask].mean())
            emp_acc = float(y[mask].mean())
            gap = abs(emp_acc - mean_conf)
            ece += (count / n_total) * gap
        else:
            mean_conf = None
            emp_acc = None
            gap = None

        bins.append({
            "bin_idx": b,
            "lo": lo,
            "hi": hi,
            "count": count,
            "mean_conf": mean_conf,
            "emp_acc": emp_acc,
            "abs_gap": gap,
        })

    brier = float(np.mean((confs - y) ** 2))
    s1_acc = float(y.mean())
    return bins, ece, brier, s1_acc


def validate_against_logs(eval_rows, r1_logged_rows, route_summary, bins, ece, brier):
    """Cross-check item-level correctness, bin counts, ECE, and Brier against Logs/."""
    assert len(r1_logged_rows) == 243, f"Expected 243 logged R1 rows, got {len(r1_logged_rows)}"
    logged_map = {r["id"]: bool(r["s1_correct"]) for r in r1_logged_rows}
    eval_map = {r["id"]: bool(r["s1_correct"]) for r in eval_rows}

    if set(logged_map.keys()) != set(eval_map.keys()):
        raise AssertionError("Item ID mismatch between in-memory evaluation and Logs/route_v3_rows.jsonl")

    mismatches = [k for k in logged_map if logged_map[k] != eval_map[k]]
    if mismatches:
        raise AssertionError(f"s1_correct mismatch on {len(mismatches)} items: {mismatches[:5]}")

    # Validate against Logs/route_v3.json _calibration
    cal_logged = route_summary["_calibration"]
    non_empty = [b for b in bins if b["count"] > 0]
    computed_triples = [
        [round(b["mean_conf"], 3), round(b["emp_acc"], 3), b["count"]]
        for b in non_empty
    ]

    ece_diff = abs(round(ece, 4) - cal_logged["ece_10bin"])
    brier_diff = abs(round(brier, 4) - cal_logged["brier"])
    bins_match = (computed_triples == cal_logged["bins_conf_acc_n"])

    return {
        "n_items": len(eval_rows),
        "n_correct": int(sum(eval_map.values())),
        "logged_id_correct_exact_match": True,
        "computed_ece": ece,
        "logged_ece": cal_logged["ece_10bin"],
        "ece_diff": ece_diff,
        "computed_brier": brier,
        "logged_brier": cal_logged["brier"],
        "brier_diff": brier_diff,
        "bins_exact_match": bins_match,
    }


def plot_reliability(bins, ece, brier, s1_acc, n_items, out_dir):
    """Create and save the 300-DPI PNG and vector PDF reliability diagram."""
    plt.rcParams.update({
        "font.family": "sans-serif",
        "font.sans-serif": ["DejaVu Sans", "Arial", "Helvetica"],
        "mathtext.fontset": "dejavusans",
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
    })

    fig, ax = plt.subplots(figsize=(7.6, 6.8), dpi=300)
    fig.patch.set_facecolor(PALETTE["bg"])
    ax.set_facecolor(PALETTE["bg"])

    # Subtle alternating vertical bands showing the 10 equal-width bins [0, 0.1)...[0.9, 1.0]
    for b in range(10):
        if b % 2 == 1:
            ax.axvspan(b / 10.0, (b + 1) / 10.0, color=PALETTE["band"], zorder=0)

    # Diagonal y = x perfect-calibration reference line
    ax.plot(
        [0.0, 1.0], [0.0, 1.0],
        linestyle="--", linewidth=1.5, color=PALETTE["diag"],
        label="Perfect calibration ($y = x$)", zorder=2
    )

    non_empty = [b for b in bins if b["count"] > 0]
    xs = np.array([b["mean_conf"] for b in non_empty])
    ys = np.array([b["emp_acc"] for b in non_empty])
    ns = np.array([b["count"] for b in non_empty])

    # Marker area scaled strictly by observation count n_b (scatter markers only)
    def marker_area(n):
        return 25.0 + 6.5 * n

    ax.scatter(
        xs, ys,
        s=marker_area(ns),
        color=PALETTE["point"], edgecolor=PALETTE["point_edge"],
        linewidth=1.25, alpha=0.88, zorder=4
    )

    # Carefully placed bin count annotations to prevent overlap with line, markers, or borders
    label_offsets = {
        0: (0.042, 0.005, "left", "center"),     # n=35 at (0.020, 0.000)
        1: (-0.015, 0.036, "center", "bottom"),  # n=5  at (0.144, 0.200)
        3: (-0.036, 0.036, "right", "bottom"),   # n=45 at (0.357, 0.356)
        4: (0.000, -0.040, "center", "top"),     # n=24 at (0.435, 0.292)
        5: (-0.048, 0.050, "right", "bottom"),   # n=77 at (0.553, 0.545)
        6: (0.008, -0.042, "center", "top"),     # n=23 at (0.650, 0.565)
        7: (-0.020, 0.038, "right", "bottom"),   # n=16 at (0.737, 0.812)
        8: (0.020, -0.032, "left", "top"),       # n=5  at (0.831, 0.800)
        9: (0.000, -0.045, "center", "top"),     # n=13 at (0.976, 0.923), cleanly below point & y=x
    }
    for b in non_empty:
        idx = b["bin_idx"]
        dx, dy, ha, va = label_offsets.get(idx, (0.0, 0.04, "center", "bottom"))
        ax.text(
            b["mean_conf"] + dx, b["emp_acc"] + dy,
            f"n={b['count']}",
            ha=ha, va=va, fontsize=8.3, color=PALETTE["ink"],
            bbox=dict(boxstyle="round,pad=0.12", facecolor=PALETTE["bg"],
                      edgecolor="none", alpha=0.78),
            zorder=5
        )

    # Axes, ticks, grid, spines
    ax.set_xlim(-0.04, 1.04)
    ax.set_ylim(-0.04, 1.04)
    ax.set_aspect("equal", adjustable="box")
    ticks = np.linspace(0.0, 1.0, 11)
    ax.set_xticks(ticks)
    ax.set_yticks(ticks)
    ax.tick_params(axis="both", labelsize=9.2, colors=PALETTE["ink"])
    ax.grid(True, linestyle=":", linewidth=0.8, color=PALETTE["grid"], zorder=1)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color(PALETTE["muted"])
    ax.spines["bottom"].set_color(PALETTE["muted"])

    ax.set_xlabel("Mean Predicted Confidence (10 equal-width bins)", fontsize=10.5,
                  fontweight="bold", color=PALETTE["ink"], labelpad=8)
    ax.set_ylabel("Empirical Accuracy", fontsize=10.5,
                  fontweight="bold", color=PALETTE["ink"], labelpad=8)

    # Title and provenance subtitle (explicitly distinguishes current run from paper Fig. 2)
    ax.set_title(
        "System-1 Confidence Reliability Diagram (Current Repository Run)\n",
        fontsize=12.0, fontweight="bold", color=PALETTE["ink"], pad=16
    )
    fig.text(
        0.5, 0.905,
        f"Frozen dev-trained S1 on {n_items} held-out items (standalone accuracy = {s1_acc:.4f}; "
        f"current run selected LR-tfidf-C3 for sentiment)",
        ha="center", va="center", fontsize=8.9, style="italic", color=PALETTE["muted"]
    )

    # Metrics summary box (dynamically computed from item-level data)
    empty_bins = [f"[{b['lo']:.1f}, {b['hi']:.1f})" for b in bins if b["count"] == 0]
    empty_str = ", ".join(empty_bins) if empty_bins else "None"
    metrics_text = (
        f"Current Execution Summary (N = {n_items})\n"
        f"10-bin ECE  = {ece:.4f}\n"
        f"Brier score = {brier:.4f}\n"
        f"Empty bin: {empty_str}"
    )
    ax.text(
        0.035, 0.965, metrics_text,
        transform=ax.transAxes, ha="left", va="top",
        fontsize=8.8, color=PALETTE["ink"], linespacing=1.42,
        bbox=dict(boxstyle="round,pad=0.45", facecolor=PALETTE["box_bg"],
                  edgecolor=PALETTE["box_edge"], linewidth=1.0),
        zorder=6
    )

    # Legend combining calibration reference line and marker size scale
    legend_handles = [
        Line2D([0], [0], linestyle="--", color=PALETTE["diag"], linewidth=1.5,
               label="Perfect calibration ($y = x$)"),
        ax.scatter([], [], s=marker_area(5), color=PALETTE["point"],
                   edgecolor=PALETTE["point_edge"], alpha=0.88, label="Bin count  n = 5"),
        ax.scatter([], [], s=marker_area(25), color=PALETTE["point"],
                   edgecolor=PALETTE["point_edge"], alpha=0.88, label="Bin count  n = 25"),
        ax.scatter([], [], s=marker_area(75), color=PALETTE["point"],
                   edgecolor=PALETTE["point_edge"], alpha=0.88, label="Bin count  n = 75"),
    ]
    ax.legend(
        handles=legend_handles, loc="lower right", frameon=True,
        facecolor=PALETTE["bg"], edgecolor=PALETTE["box_edge"],
        fontsize=8.4, labelspacing=1.25, borderpad=0.85, handletextpad=1.0, framealpha=0.95
    )

    # Footer clarifying scope
    fig.text(
        0.5, 0.015,
        "Note: Generated from current repository execution (route_v3.py / s1_v3.py); "
        "not a reproduction of the published paper's Table 4 / Fig. 2.",
        ha="center", va="bottom", fontsize=8.0, color=PALETTE["muted"]
    )

    os.makedirs(out_dir, exist_ok=True)
    png_path = os.path.join(out_dir, "figure02_calibration_current_run.png")
    pdf_path = os.path.join(out_dir, "figure02_calibration_current_run.pdf")
    fig.savefig(png_path, dpi=300, bbox_inches="tight", pad_inches=0.18)
    fig.savefig(pdf_path, bbox_inches="tight", pad_inches=0.18)
    plt.close(fig)
    return png_path, pdf_path


def main():
    print("Loading Logs/route_v3_rows.jsonl and Logs/route_v3.json...")
    r1_logged, route_summary = load_logged_artifacts()
    has_s1_conf = any("s1_conf" in r for r in r1_logged)
    print(f"s1_conf present in Logs/route_v3_rows.jsonl: {has_s1_conf}")

    if os.path.exists(CSV_PATH):
        print(f"Reading cached item-level S1 data from {CSV_PATH}...")
        eval_rows = load_calibration_csv(CSV_PATH)
    else:
        print("CSV cache not found; extracting 243 item-level S1 predictions in memory (read-only)...")
        eval_rows, _ = extract_item_level_s1_eval()
        bins_tmp, ece_tmp, brier_tmp, _ = compute_calibration_bins(eval_rows, n_bins=10)
        validate_against_logs(eval_rows, r1_logged, route_summary, bins_tmp, ece_tmp, brier_tmp)
        save_calibration_csv(eval_rows, CSV_PATH)
        print(f"Saved item-level CSV: {CSV_PATH}")

    bins, ece, brier, s1_acc = compute_calibration_bins(eval_rows, n_bins=10)
    report = validate_against_logs(eval_rows, r1_logged, route_summary, bins, ece, brier)

    print("\n=== 10-Bin Calibration Table (Current Run, N=243) ===")
    print(f"{'Bin':>12} | {'n':>4} | {'Mean Conf':>10} | {'Emp Acc':>10} | {'|Gap|':>10}")
    print("-" * 58)
    for b in bins:
        rng_str = f"[{b['lo']:.1f}, {b['hi']:.1f}" + ("]" if b["bin_idx"] == 9 else ")")
        if b["count"] > 0:
            print(f"{rng_str:>12} | {b['count']:>4d} | {b['mean_conf']:>10.4f} | {b['emp_acc']:>10.4f} | {b['abs_gap']:>10.4f}")
        else:
            print(f"{rng_str:>12} | {b['count']:>4d} | {'--':>10} | {'--':>10} | {'--':>10}")

    print("\n=== Validation Against Logs/route_v3.json & Logs/route_v3_rows.jsonl ===")
    print(f"Held-out items verified : {report['n_items']} (S1 correct: {report['n_correct']}, acc: {s1_acc:.4f})")
    print(f"Item ID & s1_correct exact match vs R1 rows: {report['logged_id_correct_exact_match']}")
    print(f"Computed ECE (10 bins)  : {report['computed_ece']:.6f} (rounded: {report['computed_ece']:.4f})")
    print(f"Logged ECE (route_v3)   : {report['logged_ece']:.4f} (abs diff: {report['ece_diff']:.6f})")
    print(f"Computed Brier score    : {report['computed_brier']:.6f} (rounded: {report['computed_brier']:.4f})")
    print(f"Logged Brier (route_v3) : {report['logged_brier']:.4f} (abs diff: {report['brier_diff']:.6f})")
    print(f"Bin triples exact match : {report['bins_exact_match']}")

    png_path, pdf_path = plot_reliability(bins, ece, brier, s1_acc, len(eval_rows), HERE)
    print(f"\nSaved PNG: {png_path}")
    print(f"Saved PDF: {pdf_path}")


if __name__ == "__main__":
    main()
