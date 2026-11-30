"""
generate_fig01_architecture.py — Manuscript Figure 1: HARP Routing Architecture
================================================================================

Generates the conceptual three-stage lexicographic routing schematic and
five-branch formalism for HARP (Sections 4.1–4.3, Equation 7):
  • final_figures/fig01.png  (300 DPI)
  • final_figures/fig01.pdf  (vector PDF, embedded TrueType fonts via pdf.fonttype=42)

Conceptual diagram only: loads, fits, simulates, and plots ZERO experimental data.
Includes a mandatory 16-row exhaustive Boolean truth-table validation verifying
mutual exclusivity, exhaustiveness, reachability of all five branches, Eq. 7
coefficients, legacy threshold qualification (τd=0.45, τc=0.65), and per-family
HARP-v3 qualification (τc,f).
"""

from __future__ import annotations

import itertools
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, PathPatch
from matplotlib.path import Path as MplPath

import shutil

SCRIPT_DIR = Path(__file__).resolve().parent
ROOT_SCRIPTS_DIR = SCRIPT_DIR.parent
if str(ROOT_SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_SCRIPTS_DIR))

import fig_style_and_io as fstyle  # noqa: E402


# ---------------------------------------------------------------------------
#  Canonical Conceptual Constants & Validated Five-Branch Specification
# ---------------------------------------------------------------------------

TAU_D_BASELINE = 0.45
TAU_C_LEGACY = 0.65

EQ7_COEFFICIENTS = {
    "hops": 0.18,
    "ambig_high": 0.20,
    "know_ext": 0.15,
    "tokens_gt_200": 0.10,
}


@dataclass(frozen=True)
class BranchSpec:
    branch_id: int
    outcome_label: str
    piecewise_outcome: str
    piecewise_condition: str
    predicate: Callable[[int, int, bool, bool], bool]


BRANCH_SPECS: tuple[BranchSpec, ...] = (
    BranchSpec(
        branch_id=1,
        outcome_label="HYBRID",
        piecewise_outcome="HYBRID",
        piecewise_condition=r"if $A(z,\kappa)=0 \wedge D(\kappa)=1 \wedge \hat{p}_1(z) \geq \tau_c$",
        predicate=lambda a, d, diff_ok, conf_ok: (a == 0) and (d == 1) and conf_ok,
    ),
    BranchSpec(
        branch_id=2,
        outcome_label="S2 — HYBRID confidence escalation (Section 4.3)",
        piecewise_outcome="S2 (HYBRID escalation)",
        piecewise_condition=r"if $A(z,\kappa)=0 \wedge D(\kappa)=1 \wedge \hat{p}_1(z) < \tau_c$",
        predicate=lambda a, d, diff_ok, conf_ok: (a == 0) and (d == 1) and (not conf_ok),
    ),
    BranchSpec(
        branch_id=3,
        outcome_label="S2 — direct monolithic route",
        piecewise_outcome="S2 (direct monolithic)",
        piecewise_condition=r"if $A(z,\kappa)=0 \wedge D(\kappa)=0$",
        predicate=lambda a, d, diff_ok, conf_ok: (a == 0) and (d == 0),
    ),
    BranchSpec(
        branch_id=4,
        outcome_label="S1",
        piecewise_outcome="S1",
        piecewise_condition=r"if $A(z,\kappa)=1 \wedge \hat{d}(z) \leq \tau_d \wedge \hat{p}_1(z) \geq \tau_c$",
        predicate=lambda a, d, diff_ok, conf_ok: (a == 1) and diff_ok and conf_ok,
    ),
    BranchSpec(
        branch_id=5,
        outcome_label="S2 — difficulty/confidence deferral",
        piecewise_outcome="S2 otherwise",
        piecewise_condition=(
            "if $A=1$ and ($\\hat{d}(z) > \\tau_d$\n"
            "or $\\hat{d}(z) \\leq \\tau_d \\wedge \\hat{p}_1(z) < \\tau_c$)"
        ),
        predicate=lambda a, d, diff_ok, conf_ok: (a == 1) and ((not diff_ok) or (not conf_ok)),
    ),
)

THRESHOLD_NOTE_LEGACY = (
    r"Baseline/legacy defaults: $\tau_d = 0.45$, $\tau_c = 0.65$ (Secs. 4.1–4.2)."
)
THRESHOLD_NOTE_HARP_V3 = (
    r"HARP-v3 uses per-family grouped 5-fold CV thresholds $\tau_{c,f}$."
)
EQ7_LINE_1 = (
    r"$\hat{d}(z) = \min\{1,\; 0.18\cdot\mathrm{hops} + 0.20\cdot I[\mathrm{ambig} = \mathrm{high}]$"
)
EQ7_LINE_2 = (
    r"$+\; 0.15\cdot I[\mathrm{know} = \mathrm{ext}] + 0.10\cdot I[\lfloor\mathrm{chars}/4\rfloor > 200]\}$"
)


def compute_eq7_difficulty(
    hops: int | float,
    ambig_high: bool,
    know_ext: bool,
    tokens_gt_200: bool,
) -> float:
    """Evaluate Equation 7 conceptual difficulty score."""
    raw = (
        EQ7_COEFFICIENTS["hops"] * float(hops)
        + EQ7_COEFFICIENTS["ambig_high"] * float(bool(ambig_high))
        + EQ7_COEFFICIENTS["know_ext"] * float(bool(know_ext))
        + EQ7_COEFFICIENTS["tokens_gt_200"] * float(bool(tokens_gt_200))
    )
    return min(1.0, raw)


def simulate_flowchart(a: int, d: int, diff_ok: bool, conf_ok: bool) -> int:
    """Traverse the exact sequential decision flowchart depicted in Figure 1."""
    # Stage 1 — Admissibility: A(z, kappa) = 1?
    if a == 1:
        # Stage 2 — Difficulty: d_hat(z) <= tau_d?
        if diff_ok:
            # Stage 3 — Confidence: p_hat_1(z) >= tau_c?
            if conf_ok:
                return 4  # S1
            return 5  # S2 — difficulty/confidence deferral (confidence gate failed)
        return 5  # S2 — difficulty/confidence deferral (difficulty gate failed)

    # A(z, kappa) = 0 -> Contract Decomposability Sub-check: D(kappa) = 1?
    if d == 1:
        # Section 4.3 HYBRID Confidence Gate: p_hat_1(z) >= tau_c?
        if conf_ok:
            return 1  # HYBRID
        return 2  # S2 — HYBRID confidence escalation (Section 4.3)
    return 3  # S2 — direct monolithic route


def validate_fig01_architecture() -> list[tuple[int, int, bool, bool, int, str]]:
    """Run exhaustive 16-state Boolean truth-table & formalism integrity assertions."""
    rows: list[tuple[int, int, bool, bool, int, str]] = []
    reach_counts = {b.branch_id: 0 for b in BRANCH_SPECS}

    for a, d, diff_ok, conf_ok in itertools.product((0, 1), (0, 1), (False, True), (False, True)):
        matches = [b for b in BRANCH_SPECS if b.predicate(a, d, diff_ok, conf_ok)]
        if len(matches) != 1:
            raise AssertionError(
                f"Predicate partition failure on (A={a}, D={d}, diff_ok={diff_ok}, conf_ok={conf_ok}): "
                f"matched {[m.branch_id for m in matches]}"
            )
        matched = matches[0]
        flow_id = simulate_flowchart(a, d, diff_ok, conf_ok)
        if flow_id != matched.branch_id:
            raise AssertionError(
                f"Flowchart vs predicate mismatch on (A={a}, D={d}, diff_ok={diff_ok}, conf_ok={conf_ok}): "
                f"flow={flow_id} vs pred={matched.branch_id}"
            )
        reach_counts[matched.branch_id] += 1
        rows.append((a, d, diff_ok, conf_ok, matched.branch_id, matched.outcome_label))

    if len(rows) != 16:
        raise AssertionError(f"Expected 16 truth-table rows, got {len(rows)}")
    for b in BRANCH_SPECS:
        if reach_counts[b.branch_id] < 1:
            raise AssertionError(f"Unreachable branch {b.branch_id}: {b.outcome_label}")

    # Explicitly assert HYBRID confidence fallback routes to Branch 2 (S2 escalation), never S1 or deferral
    for diff_ok in (False, True):
        if simulate_flowchart(0, 1, diff_ok, False) != 2:
            raise AssertionError("HYBRID confidence escalation (A=0, D=1, p̂₁<τc) failed to reach Branch 2")
        if simulate_flowchart(0, 1, diff_ok, True) != 1:
            raise AssertionError("HYBRID composition (A=0, D=1, p̂₁>=τc) failed to reach Branch 1")

    # Verify Eq. 7 coefficients & clamping exactly
    if EQ7_COEFFICIENTS != {"hops": 0.18, "ambig_high": 0.20, "know_ext": 0.15, "tokens_gt_200": 0.10}:
        raise AssertionError(f"Eq. 7 coefficients altered: {EQ7_COEFFICIENTS}")
    if abs(compute_eq7_difficulty(1, False, False, False) - 0.18) > 1e-12:
        raise AssertionError("Eq. 7 single-hop check failed")
    if abs(compute_eq7_difficulty(1, True, True, True) - 0.63) > 1e-12:
        raise AssertionError("Eq. 7 additive sum check failed")
    if abs(compute_eq7_difficulty(4, True, True, True) - 1.0) > 1e-12:
        raise AssertionError("Eq. 7 min{1, ...} clamp failed")
    for coeff_str in ("0.18", "0.20", "0.15", "0.10"):
        if coeff_str not in (EQ7_LINE_1 + " " + EQ7_LINE_2):
            raise AssertionError(f"Missing exact Eq. 7 coefficient {coeff_str} in diagram text")

    # Verify threshold qualifications & unambiguous HYBRID piecewise wording
    if abs(TAU_D_BASELINE - 0.45) > 1e-12 or abs(TAU_C_LEGACY - 0.65) > 1e-12:
        raise AssertionError("Baseline thresholds do not match τd=0.45, τc=0.65")
    if "Baseline/legacy" not in THRESHOLD_NOTE_LEGACY or "0.45" not in THRESHOLD_NOTE_LEGACY or "0.65" not in THRESHOLD_NOTE_LEGACY:
        raise AssertionError("Legacy threshold qualification missing from THRESHOLD_NOTE_LEGACY")
    if r"\tau_{c,f}" not in THRESHOLD_NOTE_HARP_V3 or "per-family" not in THRESHOLD_NOTE_HARP_V3:
        raise AssertionError("HARP-v3 per-family τc,f qualification missing")
    piecewise_blob = " ".join(f"{b.piecewise_outcome} {b.piecewise_condition}" for b in BRANCH_SPECS)
    if "otherwise S2, or HYBRID when" in piecewise_blob:
        raise AssertionError("Disallowed ambiguous Equation 8 shorthand detected")

    print("Validated Fig. 1 — 16-Row Truth Table & Conceptual Logic:")
    print(f"  All 16 combinations matched uniquely across {len(BRANCH_SPECS)} reachable branches: {reach_counts}")
    print("  Eq. 7 coefficients verified exact: 0.18, 0.20, 0.15, 0.10; τd=0.45, τc=0.65 (baseline/legacy), τc,f (HARP-v3)")
    print("  A | D | diff<=τd | p̂1>=τc | Branch | Outcome")
    for a, d, diff_ok, conf_ok, bid, lbl in rows:
        print(f"  {a} | {d} | {str(diff_ok):<8} | {str(conf_ok):<7} | B{bid}     | {lbl}")
    return rows


# ---------------------------------------------------------------------------
#  Drawing Primitives
# ---------------------------------------------------------------------------

def _draw_node(
    ax: plt.Axes,
    x: float,
    y: float,
    w: float,
    h: float,
    title: str,
    body_lines: list[str],
    fill: str,
    edge: str,
    *,
    header_color: str = fstyle.CLR_PRIMARY_INK,
    title_size: float = 9.5,
    body_size: float = 8.5,
    linestyle: str = "-",
    lw: float = 1.5,
    rounding: float = 0.09,
) -> None:
    """Draw a rounded schematic node with bold header, thin divider, and body lines."""
    box = FancyBboxPatch(
        (x, y),
        w,
        h,
        boxstyle=f"round,pad=0.0,rounding_size={rounding}",
        facecolor=fill,
        edgecolor=edge,
        linestyle=linestyle,
        linewidth=lw,
        zorder=2,
    )
    ax.add_patch(box)

    cx = x + w / 2.0
    title_lines = title.split("\n")
    if len(title_lines) == 1:
        header_y = y + h - 0.185
        sep_y = y + h - 0.34
    else:
        header_y = y + h - 0.23
        sep_y = y + h - 0.43

    ax.text(
        cx,
        header_y,
        title,
        ha="center",
        va="center",
        fontsize=title_size,
        fontweight="bold",
        color=header_color,
        linespacing=1.18,
        zorder=3,
    )
    ax.plot(
        [x + 0.11, x + w - 0.11],
        [sep_y, sep_y],
        color=edge,
        alpha=0.35,
        linewidth=0.85,
        zorder=3,
    )

    body_top = sep_y - 0.05
    body_bot = y + 0.06
    n_body = len(body_lines)
    if n_body == 1:
        ys = [(body_top + body_bot) / 2.0]
    else:
        step = (body_top - body_bot) / (n_body + 0.30)
        mid = (body_top + body_bot) / 2.0
        ys = [mid + ((n_body - 1) / 2.0 - idx) * step for idx in range(n_body)]

    for ly, line in zip(ys, body_lines):
        ax.text(
            cx,
            ly,
            line,
            ha="center",
            va="center",
            fontsize=body_size,
            color=fstyle.CLR_PRIMARY_INK,
            zorder=3,
        )


def _draw_straight_arrow(
    ax: plt.Axes,
    start: tuple[float, float],
    end: tuple[float, float],
    *,
    label: str | None = None,
    label_pos: tuple[float, float] | None = None,
    label_color: str = fstyle.CLR_PRIMARY_INK,
    ha: str = "center",
    va: str = "center",
    lw: float = 1.5,
) -> None:
    """Draw a straight vector arrow with optional haloed edge label."""
    arrow = FancyArrowPatch(
        start,
        end,
        arrowstyle="-|>,head_length=5.8,head_width=3.6",
        color="#374151",
        linewidth=lw,
        zorder=4,
    )
    ax.add_patch(arrow)
    if label and label_pos is not None:
        ax.text(
            label_pos[0],
            label_pos[1],
            label,
            ha=ha,
            va=va,
            fontsize=8.5,
            fontweight="bold",
            color=label_color,
            linespacing=1.12,
            bbox=dict(
                boxstyle="round,pad=0.11",
                facecolor=fstyle.CLR_BACKGROUND,
                edgecolor="none",
                alpha=0.92,
            ),
            zorder=6,
        )


def _draw_ortho_arrow(
    ax: plt.Axes,
    waypoints: list[tuple[float, float]],
    *,
    label: str | None = None,
    label_pos: tuple[float, float] | None = None,
    label_color: str = fstyle.CLR_PRIMARY_INK,
    ha: str = "center",
    va: str = "center",
    lw: float = 1.5,
) -> None:
    """Draw an orthogonal multi-segment polyline ending in an arrowhead."""
    if len(waypoints) < 2:
        raise ValueError("Need at least two waypoints for orthogonal arrow")
    if len(waypoints) > 2:
        xs = [p[0] for p in waypoints[:-1]]
        ys = [p[1] for p in waypoints[:-1]]
        ax.plot(xs, ys, color="#374151", linewidth=lw, solid_capstyle="round", solid_joinstyle="round", zorder=4)
    # Final segment carries arrowhead cleanly
    arrow = FancyArrowPatch(
        waypoints[-2],
        waypoints[-1],
        arrowstyle="-|>,head_length=5.8,head_width=3.6",
        color="#374151",
        linewidth=lw,
        zorder=4,
    )
    ax.add_patch(arrow)
    if label and label_pos is not None:
        ax.text(
            label_pos[0],
            label_pos[1],
            label,
            ha=ha,
            va=va,
            fontsize=8.5,
            fontweight="bold",
            color=label_color,
            linespacing=1.12,
            bbox=dict(
                boxstyle="round,pad=0.11",
                facecolor=fstyle.CLR_BACKGROUND,
                edgecolor="none",
                alpha=0.92,
            ),
            zorder=6,
        )


# ---------------------------------------------------------------------------
#  Main Render Function (11.0 x 6.2 in, strictly >= 8.5 pt typography)
# ---------------------------------------------------------------------------

def render_fig01(out_stem: Path) -> tuple[Path, Path]:
    """Render Figure 1 on a 11.0 x 6.2 in canvas and export 300-DPI PNG + TrueType PDF."""
    fstyle.configure_rcparams()

    fig, ax = plt.subplots(figsize=fstyle.CANVAS_FIG1, facecolor=fstyle.CLR_BACKGROUND)
    fig.subplots_adjust(left=0.012, right=0.988, top=0.915, bottom=0.018)
    ax.set_facecolor(fstyle.CLR_BACKGROUND)
    ax.set_xlim(0.0, 11.0)
    ax.set_ylim(0.0, 5.75)
    ax.axis("off")

    fig.suptitle(
        "HARP Routing Architecture",
        x=0.50,
        y=0.962,
        fontsize=fstyle.FONTSIZE_TITLE,
        fontweight="bold",
        color=fstyle.CLR_PRIMARY_INK,
    )

    yes_clr = "#047857"
    no_clr = "#B91C1C"

    # -----------------------------------------------------------------------
    # Row 1 (y = 4.65 .. 5.60): Input -> Stage 1 -> Stage 2 -> Stage 3 -> S1
    # -----------------------------------------------------------------------
    r1_y, r1_h = 4.65, 0.95

    _draw_node(
        ax, 0.12, r1_y, 1.40, r1_h,
        title="INPUT",
        body_lines=["Instance $z = (x, \\kappa)$", "(prompt, contract)"],
        fill="#F3F4F6", edge="#6B7280",
        header_color=fstyle.CLR_PRIMARY_INK,
    )
    _draw_node(
        ax, 1.84, r1_y, 1.98, r1_h,
        title="STAGE 1: ADMISSIBILITY",
        body_lines=["Can S1 express $\\kappa$?", "$A(z, \\kappa) = 1$?  (cost $= 0$)"],
        fill=fstyle.CLR_GATE_BG, edge=fstyle.CLR_GATE_BORDER,
        header_color="#1D4ED8",
    )
    _draw_node(
        ax, 4.38, r1_y, 1.96, r1_h,
        title="STAGE 2: DIFFICULTY",
        body_lines=["Compute $\\hat{d}(z)$ (Eq. 7)", "$\\hat{d}(z) \\leq \\tau_d$  ($0.45$)?"],
        fill=fstyle.CLR_GATE_BG, edge=fstyle.CLR_GATE_BORDER,
        header_color="#1D4ED8",
    )
    _draw_node(
        ax, 6.90, r1_y, 1.96, r1_h,
        title="STAGE 3: CONFIDENCE",
        body_lines=["Run S1 for conf. $\\hat{p}_1(z)$", "$\\hat{p}_1(z) \\geq \\tau_c$?"],
        fill=fstyle.CLR_GATE_BG, edge=fstyle.CLR_GATE_BORDER,
        header_color="#1D4ED8",
    )
    _draw_node(
        ax, 9.40, r1_y, 1.48, r1_h,
        title=BRANCH_SPECS[3].outcome_label,  # "S1"
        body_lines=["Typed decision", "(Choice / Score / Null)"],
        fill=fstyle.CLR_S1_BOX_BG, edge=fstyle.CLR_S1_BOX_BORDER,
        header_color="#047857",
    )

    row1_mid_y = r1_y + r1_h / 2.0
    _draw_straight_arrow(ax, (1.52, row1_mid_y), (1.84, row1_mid_y))
    _draw_straight_arrow(
        ax, (3.82, row1_mid_y), (4.38, row1_mid_y),
        label="YES", label_pos=(4.10, row1_mid_y + 0.16), label_color=yes_clr,
    )
    _draw_straight_arrow(
        ax, (6.34, row1_mid_y), (6.90, row1_mid_y),
        label="YES", label_pos=(6.62, row1_mid_y + 0.16), label_color=yes_clr,
    )
    _draw_straight_arrow(
        ax, (8.86, row1_mid_y), (9.40, row1_mid_y),
        label="YES", label_pos=(9.13, row1_mid_y + 0.16), label_color=yes_clr,
    )

    # -----------------------------------------------------------------------
    # Row 2 (y = 3.08 .. 4.03): Contract Check (D=1?) & Branch 5 Deferral Node
    # -----------------------------------------------------------------------
    r2_y, r2_h = 3.08, 0.95

    _draw_node(
        ax, 1.84, r2_y, 1.98, r2_h,
        title="CONTRACT STRUCTURE",
        body_lines=["Is $\\kappa$ decomposable?", "$D(\\kappa) = 1$?"],
        fill="#F8FAFC", edge="#475569",
        header_color=fstyle.CLR_PRIMARY_INK,
    )
    _draw_straight_arrow(
        ax, (2.83, r1_y), (2.83, r2_y + r2_h),
        label="NO  ($A = 0$)", label_pos=(2.95, (r1_y + r2_y + r2_h) / 2.0),
        label_color=no_clr, ha="left",
    )

    # Branch 5: S2 — difficulty/confidence deferral (receives Stage 2 NO & Stage 3 NO cleanly)
    defer_x, defer_w = 4.38, 4.48
    _draw_node(
        ax, defer_x, r2_y, defer_w, r2_h,
        title=BRANCH_SPECS[4].outcome_label,  # "S2 — difficulty/confidence deferral"
        body_lines=[],
        fill=fstyle.CLR_S2_DEFER_BG, edge=fstyle.CLR_S2_DEFER_BORDER,
        header_color="#B91C1C",
    )
    # Explicit dual-case explanation aligned underneath each incoming deferral path
    ax.plot(
        [defer_x + 2.24, defer_x + 2.24],
        [r2_y + 0.08, r2_y + 0.56],
        color=fstyle.CLR_S2_DEFER_BORDER, alpha=0.30, linewidth=0.9, linestyle=":", zorder=3,
    )
    ax.text(
        defer_x + 1.12, r2_y + 0.42,
        "$A = 1 \\wedge \\hat{d}(z) > \\tau_d$",
        ha="center", va="center", fontsize=8.5, fontweight="bold", color=fstyle.CLR_PRIMARY_INK, zorder=3,
    )
    ax.text(
        defer_x + 1.12, r2_y + 0.19,
        "Direct S2 (no S1 call)",
        ha="center", va="center", fontsize=8.5, color=fstyle.CLR_SECONDARY_INK, zorder=3,
    )
    ax.text(
        defer_x + 3.36, r2_y + 0.42,
        "$A = 1 \\wedge \\hat{d}(z) \\leq \\tau_d \\wedge \\hat{p}_1 < \\tau_c$",
        ha="center", va="center", fontsize=8.5, fontweight="bold", color=fstyle.CLR_PRIMARY_INK, zorder=3,
    )
    ax.text(
        defer_x + 3.36, r2_y + 0.19,
        "S1 attempted (S1+S2; v3 S1=$0)",
        ha="center", va="center", fontsize=8.5, color=fstyle.CLR_SECONDARY_INK, zorder=3,
    )

    _draw_straight_arrow(
        ax, (5.36, r1_y), (5.36, r2_y + r2_h),
        label="NO  ($\\hat{d} > \\tau_d$)", label_pos=(5.48, (r1_y + r2_y + r2_h) / 2.0),
        label_color=no_clr, ha="left",
    )
    _draw_straight_arrow(
        ax, (7.88, r1_y), (7.88, r2_y + r2_h),
        label="NO  ($\\hat{p}_1 < \\tau_c$)", label_pos=(8.00, (r1_y + r2_y + r2_h) / 2.0),
        label_color=no_clr, ha="left",
    )

    # -----------------------------------------------------------------------
    # Row 3 (y = 1.56 .. 2.52): Monolithic Direct S2 & Sec. 4.3 HYBRID Gate
    # -----------------------------------------------------------------------
    r3_y, r3_h = 1.56, 0.96

    _draw_node(
        ax, 0.12, r3_y, 2.04, r3_h,
        title="S2 — direct\nmonolithic route",
        body_lines=["Direct LLM response", "($A=0, D=0$; zero S1; FVR$=0$)"],
        fill=fstyle.CLR_S2_DIRECT_BG, edge=fstyle.CLR_S2_DIRECT_BORDER,
        header_color="#1E293B",
    )
    _draw_ortho_arrow(
        ax,
        [(1.84, r2_y + r2_h / 2.0), (1.14, r2_y + r2_h / 2.0), (1.14, r3_y + r3_h)],
        label="NO  ($D = 0$)",
        label_pos=(1.14, (r2_y + r2_h / 2.0 + r3_y + r3_h) / 2.0 + 0.04),
        label_color=no_clr,
    )

    _draw_node(
        ax, 2.40, r3_y, 2.54, r3_h,
        title="SEC. 4.3 HYBRID GATE",
        body_lines=["Run S1 on typed component:", "$\\hat{p}_1(z) \\geq \\tau_c$?"],
        fill=fstyle.CLR_GATE_BG, edge=fstyle.CLR_GATE_BORDER,
        header_color="#1D4ED8",
    )
    # Straight vertical connection from CONTRACT STRUCTURE (x=3.22 in [1.84,3.82]) to HYBRID GATE (x=3.22 in [2.40,4.94])
    _draw_straight_arrow(
        ax, (3.22, r2_y), (3.22, r3_y + r3_h),
        label="YES  ($D = 1$)", label_pos=(3.34, (r2_y + r3_y + r3_h) / 2.0),
        label_color=yes_clr, ha="left",
    )

    # -----------------------------------------------------------------------
    # Row 4 Left (y = 0.08 .. 1.00): Branch 1 HYBRID & Branch 2 S2 Escalation
    # -----------------------------------------------------------------------
    r4_y, r4_h = 0.08, 0.92

    _draw_node(
        ax, 0.12, r4_y, 2.38, r4_h,
        title=BRANCH_SPECS[0].outcome_label,  # "HYBRID"
        body_lines=["S1 decides typed label;", "S2 writes explanation ($\\hat{p}_1 \\geq \\tau_c$)"],
        fill=fstyle.CLR_HYBRID_BG, edge=fstyle.CLR_HYBRID_BORDER,
        header_color="#B45309",
    )
    _draw_node(
        ax, 2.70, r4_y, 2.66, r4_h,
        title="S2 — HYBRID confidence\nescalation (Section 4.3)",
        body_lines=["S1 $\\hat{p}_1 < \\tau_c$: escalates to S2"],
        fill=fstyle.CLR_S2_DEFER_BG, edge=fstyle.CLR_S2_DEFER_BORDER,
        header_color="#B91C1C",
        linestyle="--",
        lw=1.7,
    )

    # Branch 1 (YES): orthogonal 3-segment route into center of HYBRID box
    _draw_ortho_arrow(
        ax,
        [(2.98, r3_y), (2.98, 1.30), (1.31, 1.30), (1.31, r4_y + r4_h)],
        label="YES  ($\\hat{p}_1 \\geq \\tau_c$)",
        label_pos=(2.02, 1.30),
        label_color=yes_clr,
    )
    # Branch 2 (NO): straight vertical drop into S2 HYBRID escalation
    _draw_straight_arrow(
        ax, (4.18, r3_y), (4.18, r4_y + r4_h),
        label="NO  ($\\hat{p}_1 < \\tau_c$)",
        label_pos=(4.18, 1.30),
        label_color=no_clr,
    )

    # -----------------------------------------------------------------------
    # Bottom-Right Panel (x = 5.52 .. 10.88, y = 0.08 .. 2.86): Formalism, Eq. 7 & Thresholds
    # -----------------------------------------------------------------------
    pan_x, pan_y, pan_w, pan_h = 5.52, 0.08, 5.36, 2.78
    panel = FancyBboxPatch(
        (pan_x, pan_y),
        pan_w,
        pan_h,
        boxstyle="round,pad=0.0,rounding_size=0.10",
        facecolor=fstyle.CLR_FORMALISM_BG,
        edgecolor="#9CA3AF",
        linewidth=1.15,
        linestyle="--",
        zorder=2,
    )
    ax.add_patch(panel)

    ax.text(
        pan_x + 0.13, pan_y + pan_h - 0.16,
        "Five-Branch Piecewise Routing Rule (Sections 4.2–4.3):",
        ha="left", va="center", fontsize=9.5, fontweight="bold",
        color=fstyle.CLR_PRIMARY_INK, zorder=3,
    )

    # Vector left curly brace spanning all 5 piecewise branches
    brace_y0 = pan_y + 1.24
    brace_y1 = pan_y + pan_h - 0.34
    brace_ym = (brace_y0 + brace_y1) / 2.0
    bx = pan_x + 0.96
    bw = 0.07

    ax.text(
        pan_x + 0.13, brace_ym,
        "$\\mathrm{route}(z, \\kappa) =$",
        ha="left", va="center", fontsize=8.6, fontweight="bold",
        color=fstyle.CLR_PRIMARY_INK, zorder=3,
    )
    brace_verts = [
        (bx + bw, brace_y1),
        (bx + 0.02, brace_y1), (bx + 0.02, brace_ym + 0.08), (bx - 0.02, brace_ym),
        (bx + 0.02, brace_ym - 0.08), (bx + 0.02, brace_y0), (bx + bw, brace_y0),
    ]
    brace_codes = [
        MplPath.MOVETO,
        MplPath.CURVE4, MplPath.CURVE4, MplPath.CURVE4,
        MplPath.CURVE4, MplPath.CURVE4, MplPath.CURVE4,
    ]
    ax.add_patch(PathPatch(
        MplPath(brace_verts, brace_codes),
        facecolor="none", edgecolor=fstyle.CLR_PRIMARY_INK, linewidth=1.2, zorder=3,
    ))

    # Measure bold outcome labels via canvas renderer so conditions align without ever colliding
    tag_x = bx + 0.13
    case_ys = [brace_y1 - 0.07 - idx * 0.215 for idx in range(len(BRANCH_SPECS))]
    tag_texts = []
    for cy, branch in zip(case_ys, BRANCH_SPECS):
        t_obj = ax.text(
            tag_x, cy,
            f"{branch.branch_id}. {branch.piecewise_outcome}",
            ha="left", va="center", fontsize=8.5, fontweight="bold",
            color=fstyle.CLR_PRIMARY_INK, zorder=3,
        )
        tag_texts.append((t_obj, cy, branch))

    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    inv = ax.transData.inverted()
    max_right_x = max(
        inv.transform((t_obj.get_window_extent(renderer).x1, 0.0))[0]
        for t_obj, _, _ in tag_texts
    )
    cond_x = max_right_x + 0.10

    for _, cy, branch in tag_texts:
        va_align = "top" if "\n" in branch.piecewise_condition else "center"
        y_pos = cy + 0.065 if "\n" in branch.piecewise_condition else cy
        ax.text(
            cond_x, y_pos,
            branch.piecewise_condition,
            ha="left", va=va_align, fontsize=8.5, linespacing=1.18,
            color=fstyle.CLR_PRIMARY_INK, zorder=3,
        )

    # Subtle dotted horizontal divider inside panel
    div_y = pan_y + 1.13
    ax.plot(
        [pan_x + 0.12, pan_x + pan_w - 0.12],
        [div_y, div_y],
        color="#CBD5E1", linewidth=0.95, linestyle=":", zorder=3,
    )

    ax.text(
        pan_x + 0.13, div_y - 0.16,
        f"Difficulty (Eq. 7):  {EQ7_LINE_1}",
        ha="left", va="center", fontsize=8.5, color=fstyle.CLR_PRIMARY_INK, zorder=3,
    )
    ax.text(
        pan_x + 1.55, div_y - 0.39,
        EQ7_LINE_2,
        ha="left", va="center", fontsize=8.5, color=fstyle.CLR_PRIMARY_INK, zorder=3,
    )
    ax.text(
        pan_x + 0.13, div_y - 0.69,
        THRESHOLD_NOTE_LEGACY,
        ha="left", va="center", fontsize=8.5, color=fstyle.CLR_PRIMARY_INK, zorder=3,
    )
    ax.text(
        pan_x + 0.13, div_y - 0.94,
        THRESHOLD_NOTE_HARP_V3,
        ha="left", va="center", fontsize=8.5, fontweight="bold", color="#0F766E", zorder=3,
    )

    return fstyle.save_figure(fig, out_stem, dpi=fstyle.DPI, close=True)


def main() -> int:
    validate_fig01_architecture()
    root = fstyle.repo_root()
    out_stem = root / "final_figures_phase4a" / "fig01"
    png_path, pdf_path = render_fig01(out_stem)
    ms_png = root / "reports" / "final_manuscript" / "paper_build" / "figures_phase4a" / "fig01_phase4a.png"
    ms_png.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(png_path, ms_png)
    print(
        f"Exported Figure 1:\n"
        f"  PNG: {png_path} ({png_path.stat().st_size:,} B)\n"
        f"  PDF: {pdf_path} ({pdf_path.stat().st_size:,} B)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
