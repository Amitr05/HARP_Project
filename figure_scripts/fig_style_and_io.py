"""
fig_style_and_io.py — Shared Style Module for HARP Research Paper Figures 1–9
==============================================================================

Provides:
  • POLICY_SPECS  — per-policy color, marker, label, marker-size dict
  • INK / GRID / PALETTE colour constants (Section 1.3 of the production spec)
  • configure_rcparams() — sets DejaVu Sans, pdf.fonttype=42, mathtext, etc.
  • save_figure(fig, path_stem, dpi=300) — exports both .png and .pdf
  • setup_axes(ax) — open top/right spines, dotted grid, spine colours
  • ensure_output_dir(path) — makedirs wrapper

Canonical source: reports/FIGURE_PRODUCTION_SPECIFICATION.md §1.3, §8 Phase 1
Repository: Amitr05/HARP_Project  Branch: final-figure-production
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Optional

import matplotlib as mpl
import matplotlib.pyplot as plt


# ---------------------------------------------------------------------------
#  Canvas and Font Size Constants (Section 1.3)
# ---------------------------------------------------------------------------

# Recommended canvas sizes (width × height in inches)
CANVAS_FIG1 = (11.0, 6.2)      # Architecture schematic
CANVAS_FIG2 = (6.2, 5.6)       # Reliability / calibration
CANVAS_FIG3 = (7.6, 5.6)       # Routing scatter + inset
CANVAS_FIG4 = (7.8, 4.4)       # Per-family policy accuracy
CANVAS_FIG5 = (7.8, 4.2)       # Accuracy by source dataset
CANVAS_FIG6 = (7.4, 5.2)       # Cost–accuracy Pareto
CANVAS_FIG7 = (8.2, 3.8)       # Bootstrap uncertainty
CANVAS_FIG8 = (7.4, 4.6)       # Failure counts
CANVAS_FIG9 = (8.4, 4.4)       # Ablation

# Font sizes (points)
FONTSIZE_TITLE = 12
FONTSIZE_SUBTITLE = 9.5
FONTSIZE_AXIS_LABEL = 10.5
FONTSIZE_TICK = 9.5
FONTSIZE_ANNOTATION = 8.5
FONTSIZE_INSET_LABEL = 8.5
FONTSIZE_LEGEND = 9.0

DPI = 300

# ---------------------------------------------------------------------------
#  Colour Palette — Section 1.3 Unified Restrained Academic Palette
# ---------------------------------------------------------------------------

# Ink / background
CLR_BACKGROUND = "#FFFFFF"
CLR_PRIMARY_INK = "#1F2937"
CLR_SECONDARY_INK = "#4B5563"
CLR_GRID_SUBTLE = "#CBD5E1"
CLR_GRID_FAINT = "#E5E7EB"

# Policy series colours
CLR_R1 = "#64748B"          # System-1 (R1): Cool Steel / Blue-Grey
CLR_R0 = "#1E293B"          # System-2 (R0): Deep Slate
CLR_H3D = "#0F766E"         # HARP Full (H3d): Deep Emerald/Teal
CLR_H3D_ACCENT = "#059669"  # accent
CLR_H3 = "#10B981"          # HARP per-family (H3): Medium Emerald
CLR_H1 = "#D97706"          # Legacy HARP (H1) / Hybrid: Warm Amber
CLR_R5 = "#2563EB"          # Global Threshold (R5): Cobalt Blue
CLR_ORC_FILL = "#E5E7EB"    # Oracle fill (hollow light grey)
CLR_ORC_EDGE = "#6B7280"    # Oracle edge
CLR_ORC_EDGE_ALT = "#4B5563"

# Error / violation accents
CLR_ERROR_DARK = "#B91C1C"
CLR_ERROR_BRIGHT = "#DC2626"

# S1 focal colour (Fig. 2 reliability diagram)
CLR_S1_FOCAL = "#2563EB"
CLR_S1_FOCAL_EDGE = "#1E3A8A"

# Architecture schematic palette (Fig. 1)
CLR_GATE_BG = "#EFF6FF"
CLR_GATE_BORDER = "#2563EB"
CLR_S1_BOX_BG = "#ECFDF5"
CLR_S1_BOX_BORDER = "#059669"
CLR_S2_DIRECT_BG = "#F1F5F9"
CLR_S2_DIRECT_BORDER = "#334155"
CLR_S2_DEFER_BG = "#FEF2F2"
CLR_S2_DEFER_BORDER = "#DC2626"
CLR_HYBRID_BG = "#FFFBEB"
CLR_HYBRID_BORDER = "#D97706"
CLR_FORMALISM_BG = "#FAFAFA"

# Calibration diagram palette
CLR_BIN_ODD_BAND = "#F9FAFB"
CLR_CALIB_MARKER_FILL = "#2563EB"
CLR_CALIB_MARKER_EDGE = "#1E3A8A"


# ---------------------------------------------------------------------------
#  Policy Specification Table
# ---------------------------------------------------------------------------

POLICY_SPECS = {
    "R0": {
        "label": "R0 always-S2",
        "short": "R0",
        "color": CLR_R0,
        "marker": "s",             # square
        "markersize": 8,
        "linestyle": "-",
    },
    "R1": {
        "label": "R1 always-S1",
        "short": "R1",
        "color": CLR_R1,
        "marker": "^",             # up-triangle
        "markersize": 8,
        "linestyle": "-",
    },
    "R5": {
        "label": "R5 global threshold",
        "short": "R5",
        "color": CLR_R5,
        "marker": "o",             # circle
        "markersize": 8,
        "linestyle": "-",
    },
    "H1": {
        "label": "H1 legacy HARP",
        "short": "H1",
        "color": CLR_H1,
        "marker": "P",             # plus (filled)
        "markersize": 9,
        "linestyle": "-",
    },
    "H3": {
        "label": "H3 HARP-v3 per-family",
        "short": "H3",
        "color": CLR_H3,
        "marker": "v",             # down-triangle
        "markersize": 8,
        "linestyle": "-",
    },
    "H3d": {
        "label": "H3d HARP-v3 + difficulty",
        "short": "H3d",
        "color": CLR_H3D,
        "marker": "o",             # filled circle
        "markersize": 9,
        "linestyle": "-",
    },
    "ORC": {
        "label": "ORC oracle (upper bound)",
        "short": "ORC",
        "color": CLR_ORC_EDGE,
        "marker": "D",             # diamond
        "markersize": 8,
        "markerfacecolor": CLR_ORC_FILL,
        "markeredgecolor": CLR_ORC_EDGE,
        "markeredgewidth": 1.5,
        "linestyle": ":",          # dotted for CI lines
    },
}

# Ordered list matching logical display order (Figs. 3, 4, 6)
POLICY_ORDER = ["R1", "H1", "H3", "H3d", "R5", "R0", "ORC"]
POLICY_ORDER_DEPLOYABLE = ["R1", "H1", "H3", "H3d", "R5", "R0"]

# Map from route_v3.json / route_v3_rows.jsonl / fig03_cost_accuracy.csv full policy names to short keys
POLICY_NAME_MAP = {
    "R0 always-S2": "R0",
    "R1 always-S1": "R1",
    "R5 global conf threshold (nested)": "R5",
    "H1 legacy HARP (d<=0.45 & conf>=0.65)": "H1",
    "H3 HARP-v3 per-family conf (nested)": "H3",
    "H3d HARP-v3 + difficulty gate (nested)": "H3d",
    "ORC oracle (not a policy)": "ORC",
}

# Family display order and held-out counts
FAMILY_ORDER = ["intent", "sentiment", "nli", "multihop", "factoid", "math"]
FAMILY_N = {
    "intent": 31,
    "sentiment": 32,
    "nli": 41,
    "multihop": 63,
    "factoid": 40,
    "math": 36,
}

# Source dataset order (Fig. 5) — Category A then Category D
SOURCE_ORDER_CAT_A = ["banking77", "clinc150", "sst2", "snli", "boolq", "strategyqa"]
SOURCE_ORDER_CAT_D = ["triviaqa", "gsm8k"]
SOURCE_ORDER = SOURCE_ORDER_CAT_A + SOURCE_ORDER_CAT_D


# ---------------------------------------------------------------------------
#  rcParams Configuration
# ---------------------------------------------------------------------------

def configure_rcparams() -> None:
    """Set publication-quality matplotlib rcParams.

    Call once at the top of each figure script.
    """
    mpl.rcParams.update({
        # Font
        "font.family": "sans-serif",
        "font.sans-serif": ["DejaVu Sans"],
        "font.size": FONTSIZE_TICK,
        # PDF / PS embedding (editable TrueType glyphs)
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
        # Math
        "mathtext.fontset": "dejavusans",
        # Figure
        "figure.dpi": DPI,
        "figure.facecolor": CLR_BACKGROUND,
        "savefig.dpi": DPI,
        "savefig.facecolor": CLR_BACKGROUND,
        "savefig.edgecolor": "none",
        "savefig.bbox": "tight",
        "savefig.pad_inches": 0.12,
        # Axes
        "axes.facecolor": CLR_BACKGROUND,
        "axes.edgecolor": CLR_GRID_SUBTLE,
        "axes.labelcolor": CLR_PRIMARY_INK,
        "axes.labelsize": FONTSIZE_AXIS_LABEL,
        "axes.titlesize": FONTSIZE_TITLE,
        "axes.titleweight": "bold",
        # Ticks
        "xtick.color": CLR_PRIMARY_INK,
        "ytick.color": CLR_PRIMARY_INK,
        "xtick.labelsize": FONTSIZE_TICK,
        "ytick.labelsize": FONTSIZE_TICK,
        # Grid
        "axes.grid": False,  # each script enables as needed
        # Legend
        "legend.fontsize": FONTSIZE_LEGEND,
        "legend.framealpha": 0.95,
        "legend.edgecolor": CLR_GRID_SUBTLE,
    })


# ---------------------------------------------------------------------------
#  Axis Styling Helper
# ---------------------------------------------------------------------------

def setup_axes(
    ax: plt.Axes,
    *,
    grid: bool = True,
    grid_axis: str = "both",
    open_spines: bool = True,
) -> None:
    """Apply publication styling to an Axes object.

    Parameters
    ----------
    ax : matplotlib Axes
    grid : enable dotted gridlines (default True)
    grid_axis : 'both', 'x', or 'y'
    open_spines : remove top and right spines (default True)
    """
    if open_spines:
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
    ax.spines["bottom"].set_color(CLR_GRID_SUBTLE)
    ax.spines["left"].set_color(CLR_GRID_SUBTLE)
    if grid:
        ax.grid(
            True,
            axis=grid_axis,
            linestyle=":",
            linewidth=0.6,
            color=CLR_GRID_FAINT,
            alpha=0.9,
            zorder=0,
        )
    ax.tick_params(direction="out", length=3, width=0.7, colors=CLR_PRIMARY_INK)


# ---------------------------------------------------------------------------
#  Output Helpers
# ---------------------------------------------------------------------------

def ensure_output_dir(path: str | Path) -> Path:
    """Create parent directories for *path* if they do not exist.

    Returns the resolved Path.
    """
    p = Path(path).resolve()
    p.parent.mkdir(parents=True, exist_ok=True)
    return p


def save_figure(
    fig: plt.Figure,
    path_stem: str | Path,
    *,
    dpi: int = DPI,
    close: bool = True,
) -> tuple[Path, Path]:
    """Export *fig* as both 300-DPI PNG and TrueType vector PDF.

    Parameters
    ----------
    fig : matplotlib Figure
    path_stem : file path **without** extension (e.g. ``figures/fig02``)
    dpi : raster resolution (default 300)
    close : whether to close the figure after saving (default True)

    Returns
    -------
    (png_path, pdf_path) : resolved Path objects
    """
    stem = Path(path_stem).resolve()
    stem.parent.mkdir(parents=True, exist_ok=True)

    png_path = stem.with_suffix(".png")
    pdf_path = stem.with_suffix(".pdf")

    fig.savefig(
        str(png_path),
        dpi=dpi,
        bbox_inches="tight",
        pad_inches=0.12,
        facecolor=CLR_BACKGROUND,
        edgecolor="none",
    )
    fig.savefig(
        str(pdf_path),
        bbox_inches="tight",
        pad_inches=0.12,
        facecolor=CLR_BACKGROUND,
        edgecolor="none",
    )

    if close:
        plt.close(fig)

    return png_path, pdf_path


# ---------------------------------------------------------------------------
#  Convenience: resolve repo root
# ---------------------------------------------------------------------------

def repo_root() -> Path:
    """Return the HARP_Project repository root directory.

    Resolution strategy (in order):
      1. Walk up from this file's directory looking for ``original_logs/``.
      2. Fall back to ``HARP_Project`` under the first parent that contains it.
    """
    here = Path(__file__).resolve().parent
    # This file lives in figure_scripts/ directly under repo root
    candidate = here.parent
    if (candidate / "original_logs").is_dir():
        return candidate
    raise FileNotFoundError(
        f"Cannot resolve HARP_Project repo root from {here}. "
        "Expected 'original_logs/' one level above figure_scripts/."
    )
