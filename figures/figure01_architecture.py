"""Figure 1: HARP Routing Architecture.

Generates a conceptual, publication-quality decision-flow diagram representing
the three-stage lexicographic HARP router described in Section 4.2 (page 8) of:
"Typed Fast and Slow: Admissibility-Aware Routing between a System-1 Decision
Model and System-2 Language Models".

No experimental data is plotted or simulated. Outputs:
- figures/figure01_architecture.png (300 DPI)
- figures/figure01_architecture.pdf (vector PDF)
"""

import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, PathPatch
from matplotlib.path import Path


# Restrained academic color palette (ColorBrewer / publication-safe muted tones)
PALETTE = {
    "bg": "#FFFFFF",
    "ink": "#1F2937",
    "muted_ink": "#4B5563",
    "start_fill": "#F3F4F6",
    "start_edge": "#6B7280",
    "gate_fill": "#EFF6FF",
    "gate_edge": "#2563EB",
    "gate_badge": "#1D4ED8",
    "subgate_fill": "#F8FAFC",
    "subgate_edge": "#475569",
    "s1_fill": "#ECFDF5",
    "s1_edge": "#059669",
    "s1_badge": "#047857",
    "s2_fill": "#F1F5F9",
    "s2_edge": "#334155",
    "s2_badge": "#1E293B",
    "hybrid_fill": "#FFFBEB",
    "hybrid_edge": "#D97706",
    "hybrid_badge": "#B45309",
    "defer_fill": "#FEF2F2",
    "defer_edge": "#DC2626",
    "defer_badge": "#B91C1C",
    "arrow": "#374151",
    "yes": "#047857",
    "no": "#B91C1C",
    "note_fill": "#FAFAFA",
    "note_edge": "#D1D5DB",
}


def draw_node(ax, x, y, w, h, title, body_lines, fill, edge,
              badge_color=None, title_size=10.0, body_size=8.7,
              rounding=0.14, lw=1.6):
    """Draw a rounded rectangular node with centered header and body text."""
    box = FancyBboxPatch(
        (x, y), w, h,
        boxstyle=f"round,pad=0.0,rounding_size={rounding}",
        facecolor=fill, edgecolor=edge, linewidth=lw, zorder=2
    )
    ax.add_patch(box)

    cx = x + w / 2.0
    # Position title near top of box and body lines comfortably below it
    n_body = len(body_lines)
    if n_body == 0:
        ax.text(cx, y + h / 2.0, title, ha="center", va="center",
                fontsize=title_size, fontweight="bold",
                color=badge_color or PALETTE["ink"], zorder=3)
        return

    header_y = y + h - 0.24
    ax.text(cx, header_y, title, ha="center", va="center",
            fontsize=title_size, fontweight="bold",
            color=badge_color or PALETTE["ink"], zorder=3)

    # Subtle separator line under header for clarity
    sep_y = y + h - 0.42
    ax.plot([x + 0.14, x + w - 0.14], [sep_y, sep_y],
            color=edge, alpha=0.35, linewidth=0.9, zorder=3)

    # Evenly space body lines in the remaining vertical region
    body_top = sep_y - 0.08
    body_bot = y + 0.10
    if n_body == 1:
        ys = [(body_top + body_bot) / 2.0]
    else:
        step = (body_top - body_bot) / (n_body + 0.35)
        mid = (body_top + body_bot) / 2.0
        ys = [mid + ( (n_body - 1) / 2.0 - idx ) * step for idx in range(n_body)]

    for line_y, line in zip(ys, body_lines):
        ax.text(cx, line_y, line, ha="center", va="center",
                fontsize=body_size, color=PALETTE["ink"], zorder=3)


def draw_arrow(ax, start, end, label=None, label_pos=None,
               label_color=PALETTE["ink"], ha="center", va="center",
               lw=1.6, rad=0.0):
    """Draw a directed arrow between two (x, y) coordinates with optional label."""
    arrow = FancyArrowPatch(
        start, end,
        arrowstyle="-|>,head_length=6.5,head_width=4.0",
        connectionstyle=f"arc3,rad={rad}",
        color=PALETTE["arrow"], linewidth=lw, zorder=4
    )
    ax.add_patch(arrow)

    if label and label_pos is not None:
        ax.text(
            label_pos[0], label_pos[1], label,
            ha=ha, va=va, fontsize=8.5, fontweight="bold",
            color=label_color,
            bbox=dict(boxstyle="round,pad=0.14", facecolor=PALETTE["bg"],
                      edgecolor="none", alpha=0.92),
            zorder=5
        )


def build_figure(out_dir):
    plt.rcParams.update({
        "font.family": "sans-serif",
        "font.sans-serif": ["DejaVu Sans", "Arial", "Helvetica"],
        "mathtext.fontset": "dejavusans",
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
    })

    fig, ax = plt.subplots(figsize=(15.5, 7.9), dpi=300)
    fig.patch.set_facecolor(PALETTE["bg"])
    ax.set_facecolor(PALETTE["bg"])
    ax.set_xlim(0.0, 16.8)
    ax.set_ylim(0.0, 8.0)
    ax.axis("off")

    # ------------------------------------------------------------------
    # Title and Subtitle
    # ------------------------------------------------------------------
    ax.text(
        8.4, 7.62,
        "HARP Routing Architecture: Sequential Admissibility, Difficulty, and Confidence Gates",
        ha="center", va="center", fontsize=13.2, fontweight="bold",
        color=PALETTE["ink"]
    )
    ax.text(
        8.4, 7.22,
        "Fig. 1 Decision flow of HARP (Section 4.2). Stages are evaluated in order; the first failing stage determines the route.",
        ha="center", va="center", fontsize=9.8, style="italic",
        color=PALETTE["muted_ink"]
    )

    # ------------------------------------------------------------------
    # Geometry constants (strict grid ensures zero overlaps & ample padding)
    # ------------------------------------------------------------------
    top_y = 5.10
    top_h = 1.50
    mid_y = 2.65
    mid_h = 1.50
    bot_y = 0.16
    bot_h = 1.88
    hybrid_y = 0.42
    hybrid_h = 1.35

    # ------------------------------------------------------------------
    # START NODE: Input instance z = (x, kappa)
    # ------------------------------------------------------------------
    draw_node(
        ax, x=0.30, y=top_y + 0.10, w=2.05, h=top_h - 0.20,
        title="START",
        body_lines=["Input prompt $x$", "Output contract $\\kappa$", "Instance $z = (x, \\kappa)$"],
        fill=PALETTE["start_fill"], edge=PALETTE["start_edge"],
        badge_color=PALETTE["ink"], title_size=10.0, body_size=8.6
    )

    # ------------------------------------------------------------------
    # STAGE 1: ADMISSIBILITY GATE (exact, zero-cost check)
    # ------------------------------------------------------------------
    draw_node(
        ax, x=3.00, y=top_y, w=2.90, h=top_h,
        title="STAGE 1: ADMISSIBILITY",
        body_lines=[
            "Can System-1 produce",
            "required output under $\\kappa$?",
            "$A(z, \\kappa) = 1$?  (cost $= 0$)"
        ],
        fill=PALETTE["gate_fill"], edge=PALETTE["gate_edge"],
        badge_color=PALETTE["gate_badge"]
    )

    # Arrow: START -> STAGE 1
    draw_arrow(ax, (2.35, top_y + top_h / 2.0), (3.00, top_y + top_h / 2.0))

    # Branch 1 PASS (YES): Admissibility holds -> proceed to Stage 2
    draw_arrow(
        ax,
        (5.90, top_y + top_h / 2.0), (7.05, top_y + top_h / 2.0),
        label="YES",
        label_pos=(6.475, top_y + top_h / 2.0 + 0.20),
        label_color=PALETTE["yes"]
    )

    # ------------------------------------------------------------------
    # STAGE 2: DIFFICULTY GATE (d-hat(z) <= tau_d = 0.45)
    # ------------------------------------------------------------------
    draw_node(
        ax, x=7.05, y=top_y, w=2.90, h=top_h,
        title="STAGE 2: DIFFICULTY",
        body_lines=[
            "Compute content difficulty",
            "score $\\hat{d}(z)$ (Eq. 7)",
            "$\\hat{d}(z) \\leq \\tau_d$  ($\\tau_d = 0.45$)?"
        ],
        fill=PALETTE["gate_fill"], edge=PALETTE["gate_edge"],
        badge_color=PALETTE["gate_badge"]
    )

    # Branch 2 PASS (YES): Difficulty <= 0.45 -> proceed to Stage 3
    draw_arrow(
        ax,
        (9.95, top_y + top_h / 2.0), (10.90, top_y + top_h / 2.0),
        label="YES",
        label_pos=(10.425, top_y + top_h / 2.0 + 0.20),
        label_color=PALETTE["yes"]
    )

    # ------------------------------------------------------------------
    # STAGE 3: CONFIDENCE GATE (run S1; check p-hat_1(z) >= tau_c = 0.65)
    # ------------------------------------------------------------------
    draw_node(
        ax, x=10.90, y=top_y, w=2.95, h=top_h,
        title="STAGE 3: CONFIDENCE",
        body_lines=[
            "Run S1: obtain prediction",
            "& calibrated confidence $\\hat{p}_1(z)$",
            "$\\hat{p}_1(z) \\geq \\tau_c$  ($\\tau_c = 0.65$)?"
        ],
        fill=PALETTE["gate_fill"], edge=PALETTE["gate_edge"],
        badge_color=PALETTE["gate_badge"]
    )

    # Branch 3 PASS (YES): Confidence >= 0.65 -> accept System-1 structured output
    draw_arrow(
        ax,
        (13.85, top_y + top_h / 2.0), (14.55, top_y + top_h / 2.0),
        label="YES",
        label_pos=(14.20, top_y + top_h / 2.0 + 0.20),
        label_color=PALETTE["yes"]
    )

    # ------------------------------------------------------------------
    # OUTPUT 1: SYSTEM-1 (Structured Decision)
    # ------------------------------------------------------------------
    draw_node(
        ax, x=14.55, y=top_y + 0.05, w=1.95, h=top_h - 0.10,
        title="SYSTEM-1",
        body_lines=[
            "Structured",
            "decision",
            "(Choice / Score / Null)"
        ],
        fill=PALETTE["s1_fill"], edge=PALETTE["s1_edge"],
        badge_color=PALETTE["s1_badge"], title_size=9.8, body_size=8.3
    )

    # ------------------------------------------------------------------
    # STAGE 1 FAIL BRANCH (NO): Check contract decomposability
    # ------------------------------------------------------------------
    # Branch 1 FAIL (NO): Admissibility fails (A(z, kappa) = 0) -> inspect contract structure
    draw_arrow(
        ax,
        (4.45, top_y), (4.45, mid_y + mid_h),
        label="NO  ($A = 0$)",
        label_pos=(4.60, (top_y + mid_y + mid_h) / 2.0),
        label_color=PALETTE["no"], ha="left"
    )

    draw_node(
        ax, x=3.00, y=mid_y, w=2.90, h=mid_h,
        title="CONTRACT STRUCTURE",
        body_lines=[
            "Is output contract $\\kappa$",
            "decomposable into typed label",
            "+ text explanation?"
        ],
        fill=PALETTE["subgate_fill"], edge=PALETTE["subgate_edge"],
        badge_color=PALETTE["ink"]
    )

    # Branch 1a (YES - Decomposable): Route to gated HYBRID composition
    # (Section 4.3: S1 decides label; if p-hat_1 < tau_c it escalates to S2)
    draw_arrow(
        ax,
        (4.45, mid_y), (4.45, hybrid_y + hybrid_h),
        label="YES  (Decomposable)",
        label_pos=(4.60, (mid_y + hybrid_y + hybrid_h) / 2.0),
        label_color=PALETTE["yes"], ha="left"
    )

    # ------------------------------------------------------------------
    # OUTPUT 3: HYBRID (kept strictly separate from confidence deferral)
    # ------------------------------------------------------------------
    draw_node(
        ax, x=2.35, y=hybrid_y, w=4.20, h=hybrid_h,
        title="HYBRID",
        body_lines=[
            "S1 decides label; S2 writes explanation",
            "(without changing the S1 label);",
            "if $\\hat{p}_1 < \\tau_c$, escalates to S2 (Sec. 4.3)"
        ],
        fill=PALETTE["hybrid_fill"], edge=PALETTE["hybrid_edge"],
        badge_color=PALETTE["hybrid_badge"], title_size=10.0, body_size=8.3
    )

    # Branch 1b (NO - Monolithic): Admissibility failed on non-decomposable contract -> direct S2
    draw_arrow(
        ax,
        (5.90, mid_y + mid_h / 2.0), (7.05, mid_y + mid_h / 2.0),
        label="NO",
        label_pos=(6.475, mid_y + mid_h / 2.0 + 0.19),
        label_color=PALETTE["no"]
    )
    ax.text(
        6.475, mid_y + mid_h / 2.0 - 0.21, "(Monolithic)",
        ha="center", va="center", fontsize=8.0, color=PALETTE["muted_ink"],
        bbox=dict(boxstyle="round,pad=0.08", facecolor=PALETTE["bg"],
                  edgecolor="none", alpha=0.92),
        zorder=5
    )

    # ------------------------------------------------------------------
    # STAGE 2 FAIL BRANCH (NO): Difficulty exceeds 0.45 -> direct System-2
    # ------------------------------------------------------------------
    # Branch 2 FAIL (NO): d-hat(z) > 0.45 -> route directly to System-2 (no S1 call)
    draw_arrow(
        ax,
        (8.50, top_y), (8.50, mid_y + mid_h),
        label="NO  ($\\hat{d} > 0.45$)",
        label_pos=(8.65, (top_y + mid_y + mid_h) / 2.0),
        label_color=PALETTE["no"], ha="left"
    )

    # ------------------------------------------------------------------
    # OUTPUT 2: SYSTEM-2 (Direct Generative LLM Response)
    # ------------------------------------------------------------------
    draw_node(
        ax, x=7.05, y=mid_y, w=2.90, h=mid_h,
        title="SYSTEM-2",
        body_lines=[
            "Generative LLM response",
            "(Direct route; zero S1 call;",
            "FVR $= 0$ by admissibility)"
        ],
        fill=PALETTE["s2_fill"], edge=PALETTE["s2_edge"],
        badge_color=PALETTE["s2_badge"]
    )

    # ------------------------------------------------------------------
    # STAGE 3 FAIL BRANCH (NO): Confidence < 0.65 -> System-2 after deferral
    # ------------------------------------------------------------------
    # Branch 3 FAIL (NO): S1 ran, but p-hat_1 < 0.65 -> escalate to System-2 after deferral
    draw_arrow(
        ax,
        (12.375, top_y), (12.375, mid_y + mid_h),
        label="NO  ($\\hat{p}_1 < 0.65$)",
        label_pos=(12.525, (top_y + mid_y + mid_h) / 2.0),
        label_color=PALETTE["no"], ha="left"
    )

    # ------------------------------------------------------------------
    # OUTPUT 4: SYSTEM-2 AFTER DEFERRAL (Cascade Escalation)
    # ------------------------------------------------------------------
    draw_node(
        ax, x=10.675, y=mid_y, w=3.40, h=mid_h,
        title="SYSTEM-2 AFTER DEFERRAL",
        body_lines=[
            "Generative LLM response",
            "(S1 attempted, confidence insufficient;",
            "cascade cost charged to S1 + S2)"
        ],
        fill=PALETTE["defer_fill"], edge=PALETTE["defer_edge"],
        badge_color=PALETTE["defer_badge"], title_size=9.7, body_size=8.4
    )

    # ------------------------------------------------------------------
    # Reference Formalism Box (Bottom Right): 5-Branch Piecewise Rule
    # ------------------------------------------------------------------
    note_box = FancyBboxPatch(
        (6.95, bot_y), 9.55, bot_h,
        boxstyle="round,pad=0.0,rounding_size=0.12",
        facecolor=PALETTE["note_fill"], edgecolor=PALETTE["note_edge"],
        linewidth=1.1, linestyle="--", zorder=2
    )
    ax.add_patch(note_box)

    # Left sub-panel: Formal 5-branch piecewise definition of route(z, kappa)
    ax.text(
        7.12, bot_y + bot_h - 0.20,
        "Piecewise Routing Rule (Section 4.2, 4.3):",
        ha="left", va="center", fontsize=8.8, fontweight="bold",
        color=PALETTE["ink"], zorder=3
    )
    ax.text(
        7.12, bot_y + bot_h - 0.44,
        "Let $D(\\kappa) = 1$ indicate that output contract $\\kappa$ is decomposable.",
        ha="left", va="center", fontsize=7.9, color=PALETTE["muted_ink"], zorder=3
    )

    # Vertical span for the 5-branch curly brace
    brace_y0 = bot_y + 0.14
    brace_y1 = bot_y + 1.24
    brace_ym = (brace_y0 + brace_y1) / 2.0
    bx = 8.10
    bw = 0.10

    ax.text(
        7.12, brace_ym,
        "$\\mathrm{route}(z, \\kappa) =$",
        ha="left", va="center", fontsize=8.2, fontweight="bold",
        color=PALETTE["ink"], zorder=3
    )

    # Smooth vector left curly brace spanning all five piecewise cases
    brace_verts = [
        (bx + bw, brace_y1),
        (bx + 0.02, brace_y1), (bx + 0.03, brace_ym + 0.08), (bx - 0.03, brace_ym),
        (bx + 0.03, brace_ym - 0.08), (bx + 0.02, brace_y0), (bx + bw, brace_y0),
    ]
    brace_codes = [
        Path.MOVETO,
        Path.CURVE4, Path.CURVE4, Path.CURVE4,
        Path.CURVE4, Path.CURVE4, Path.CURVE4,
    ]
    ax.add_patch(PathPatch(
        Path(brace_verts, brace_codes),
        facecolor="none", edgecolor=PALETTE["ink"], linewidth=1.25, zorder=3
    ))

    cases = [
        ("HYBRID,", "if $A(z, \\kappa) = 0$ and $D(\\kappa) = 1$ and $\\hat{p}_1(z) \\geq \\tau_c$"),
        ("S2,", "if $A(z, \\kappa) = 0$ and $D(\\kappa) = 1$ and $\\hat{p}_1(z) < \\tau_c$"),
        ("S2,", "if $A(z, \\kappa) = 0$ and $D(\\kappa) = 0$"),
        ("S1,", "if $A(z, \\kappa) = 1$ and $\\hat{d}(z) \\leq \\tau_d$ and $\\hat{p}_1(z) \\geq \\tau_c$"),
        ("S2,", "otherwise."),
    ]
    case_ys = [bot_y + 1.13, bot_y + 0.91, bot_y + 0.69, bot_y + 0.47, bot_y + 0.25]
    for cy, (outcome, cond) in zip(case_ys, cases):
        ax.text(
            8.28, cy, outcome,
            ha="left", va="center", fontsize=7.9, fontweight="bold",
            color=PALETTE["ink"], zorder=3
        )
        ax.text(
            9.14, cy, cond,
            ha="left", va="center", fontsize=7.5, color=PALETTE["ink"], zorder=3
        )

    # Subtle vertical divider separating piecewise rule from Eq. 7 & Sec. 4.3 note
    div_x = 12.88
    ax.plot(
        [div_x, div_x], [bot_y + 0.14, bot_y + bot_h - 0.14],
        color=PALETTE["note_edge"], linewidth=1.0, linestyle=":", zorder=3
    )

    # Right sub-panel: Thresholds, Eq. (7) difficulty formula, and Sec. 4.3 escalation distinction
    rx = 13.02
    ax.text(
        rx, bot_y + bot_h - 0.20,
        "Thresholds & Escalation Types:",
        ha="left", va="center", fontsize=8.4, fontweight="bold",
        color=PALETTE["ink"], zorder=3
    )
    ax.text(
        rx, bot_y + bot_h - 0.44,
        "$\\tau_d = 0.45,\\; \\tau_c = 0.65$  (Sec. 4.1–4.3)",
        ha="left", va="center", fontsize=7.7, color=PALETTE["ink"], zorder=3
    )
    ax.text(
        rx, bot_y + 1.12,
        "$\\hat{d}(z) = \\min\\{1,\\; 0.18\\cdot\\mathrm{hops} + 0.20\\cdot\\mathbb{1}[\\mathrm{ambig}=\\mathrm{high}]$",
        ha="left", va="center", fontsize=6.9, color=PALETTE["muted_ink"], zorder=3
    )
    ax.text(
        rx + 0.26, bot_y + 0.92,
        "$+\\, 0.15\\cdot\\mathbb{1}[\\mathrm{know}=\\mathrm{ext}] + 0.10\\cdot\\mathbb{1}[\\mathrm{tokens}>200]\\}$",
        ha="left", va="center", fontsize=6.9, color=PALETTE["muted_ink"], zorder=3
    )
    ax.text(
        rx, bot_y + 0.61,
        "Sec. 4.3 Hybrid S2 Escalation:",
        ha="left", va="center", fontsize=7.5, fontweight="bold",
        color=PALETTE["hybrid_badge"], zorder=3
    )
    ax.text(
        rx, bot_y + 0.41,
        "S1 runs first ($A=0, D=1$); if $\\hat{p}_1 < \\tau_c$,",
        ha="left", va="center", fontsize=7.2, color=PALETTE["ink"], zorder=3
    )
    ax.text(
        rx, bot_y + 0.21,
        "escalates to S2 (distinct from direct S2).",
        ha="left", va="center", fontsize=7.2, color=PALETTE["ink"], zorder=3
    )

    os.makedirs(out_dir, exist_ok=True)
    png_path = os.path.join(out_dir, "figure01_architecture.png")
    pdf_path = os.path.join(out_dir, "figure01_architecture.pdf")

    fig.savefig(png_path, dpi=300, bbox_inches="tight", pad_inches=0.18)
    fig.savefig(pdf_path, bbox_inches="tight", pad_inches=0.18)
    plt.close(fig)
    return png_path, pdf_path


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    png_out, pdf_out = build_figure(here)
    print(f"Saved PNG: {png_out}")
    print(f"Saved PDF: {pdf_out}")
