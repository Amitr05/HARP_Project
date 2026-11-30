"""Render paper_src.md to PDF with reportlab (free, open source).

Same citation rules as build_docx.py: numbers in order of first citation, references from refs.py,
"Figure n" -> "Fig. n". The PDF is a plain single-column rendering for review. It is not a
journal typesetting proof. Output: S1S2_routing_paper.pdf in this folder.
Run: python3 build_pdf.py
"""
import argparse
import os
import re
import sys

from reportlab.lib import colors
from reportlab.lib.enums import TA_JUSTIFY
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (Image, KeepTogether, Paragraph, SimpleDocTemplate, Spacer, Table,
                                TableStyle)

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from refs import REFS  # noqa: E402
from refs_springer import SPRINGER  # noqa: E402  (editorial v7)

FD = "/usr/share/fonts/truetype/dejavu/"
if not os.path.isdir(FD):
    import matplotlib as _mpl
    FD = os.path.join(_mpl.get_data_path(), "fonts", "ttf") + os.sep
pdfmetrics.registerFont(TTFont("Serif", FD + "DejaVuSerif.ttf"))
pdfmetrics.registerFont(TTFont("Serif-Bold", FD + "DejaVuSerif-Bold.ttf"))
# No italic DejaVu face is installed here: italic maps to the regular face (italic markup is kept in the source).
pdfmetrics.registerFont(TTFont("Serif-Italic", FD + "DejaVuSerif.ttf"))
pdfmetrics.registerFont(TTFont("Serif-BoldItalic", FD + "DejaVuSerif-Bold.ttf"))
pdfmetrics.registerFont(TTFont("Sans-Bold", FD + "DejaVuSans-Bold.ttf"))
pdfmetrics.registerFont(TTFont("Sans", FD + "DejaVuSans.ttf"))
from reportlab.pdfbase.pdfmetrics import registerFontFamily  # noqa: E402
registerFontFamily("Serif", normal="Serif", bold="Serif-Bold", italic="Serif-Italic",
                   boldItalic="Serif-BoldItalic")

REVIEW_DIR = os.path.join(os.path.dirname(HERE), "review_candidate")
DEFAULT_SRC = os.path.join(HERE, "paper_src.md")
DEFAULT_OUT = os.path.join(REVIEW_DIR, "S1S2_routing_paper_review.pdf")

_parser = argparse.ArgumentParser(description="Render HARP review manuscript PDF.")
_parser.add_argument("--src", default=DEFAULT_SRC, help="Path to source markdown file.")
_parser.add_argument("--out-pdf", default=DEFAULT_OUT, help="Output PDF file path.")
_args, _ = _parser.parse_known_args()
SRC = os.path.abspath(_args.src)
OUT = os.path.abspath(_args.out_pdf)

# Per-figure PDF target widths in points (1 in = 72 pt); capped at natural 300-DPI width to prevent upscaling.
from reportlab.lib.units import inch  # noqa: E402
FIGURE_WIDTH_PDF_IN = {
    "figures/fig01_harp_flow.png": 6.30,
    "figures/v3_fig_reliability.png": 4.50,
    "figures/v3_fig_frontier.png": 6.30,
    "figures/v3_fig_per_family.png": 6.30,
    "figures/v4/fig02_accuracy_by_source.png": 6.30,
    "figures/v4/fig03_cost_accuracy_pareto.png": 6.30,
    "figures/v4_resolved/fig10_bootstrap_uncertainty.png": 6.30,
    "figures/v4/fig11_failure_analysis.png": 6.30,
    "figures/v4/fig12_ablation.png": 6.30,
    # Phase 4A revised figure assets (Figs. 1, 3, 4, 6, 7, 9)
    "figures_phase4a/fig01_phase4a.png": 6.30,
    "figures_phase4a/fig03_phase4a.png": 6.30,
    "figures_phase4a/fig04_phase4a.png": 6.30,
    "figures_phase4a/fig06_phase4a.png": 6.30,
    "figures_phase4a/fig07_phase4a.png": 6.30,
    "figures_phase4a/fig09_phase4a.png": 6.30,
}

raw = open(SRC, encoding="utf-8").read()
body, _, refs_part = raw.partition("\n## References")

order, missing = [], set()
for m in re.finditer(r"\{@([\w+]+)\}", body):
    for k in m.group(1).split("+"):
        if k not in REFS:
            missing.add(k)
        elif k not in order:
            order.append(k)


def cite(m):
    nums = [order.index(k) + 1 if k in REFS else 0 for k in m.group(1).split("+")]
    return "[" + ", ".join(str(n) for n in sorted(nums)) + "]"


body = re.sub(r"\{@([\w+]+)\}", cite, body)
body = re.sub(r"\{eq\}", "", body)
body = re.sub(r"\bFigures (\d)", r"Figs. \1", body)
body = re.sub(r"\bFigure (\d)", r"Fig. \1", body)
if missing:
    print("WARNING: cited keys missing from refs.py:", sorted(missing))

base = ParagraphStyle("b", fontName="Serif", fontSize=9.2, leading=12.4, alignment=TA_JUSTIFY,
                      spaceAfter=5)
h1 = ParagraphStyle("h1", parent=base, fontName="Sans-Bold", fontSize=11, leading=14,
                    spaceBefore=10, spaceAfter=4, alignment=0)
h2 = ParagraphStyle("h2", parent=h1, fontSize=9.6, leading=12.5, spaceBefore=7, spaceAfter=2)
cap = ParagraphStyle("cap", parent=base, fontSize=8, leading=10, spaceAfter=6)
cell = ParagraphStyle("cell", parent=base, fontSize=7.2, leading=8.6, alignment=0, spaceAfter=0)
eq = ParagraphStyle("eq", parent=base, alignment=1, fontSize=9.2, leading=12.0, spaceBefore=3, spaceAfter=6)
eq_multi = ParagraphStyle("eq_multi", parent=base, alignment=0, fontSize=9.0, leading=12.0, spaceBefore=3, spaceAfter=6)
eq_num = ParagraphStyle("eq_num", parent=base, alignment=2, fontSize=9.2, leading=12.0, spaceBefore=0, spaceAfter=0)
ref = ParagraphStyle("ref", parent=base, fontSize=7.6, leading=9.4, spaceAfter=2, alignment=0)


def inline(t):
    t = t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    t = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<i>\1</i>", t)
    t = re.sub(r"`([^`]+)`", r"<font name='Sans'>\1</font>", t)
    return t


story = []
W = A4[0] - 40 * mm


def flush_para(lines):
    txt = " ".join(l.strip() for l in lines if l.strip())
    if txt:
        story.append(Paragraph(inline(txt), base))


def table_block(rows):
    data = []
    for r in rows:
        cells = [c.strip() for c in r.strip().strip("|").split("|")]
        data.append([Paragraph(inline(c), cell) for c in cells])
    if not data:
        return
    n = max(len(r) for r in data)
    data = [r + [Paragraph("", cell)] * (n - len(r)) for r in data]
    t = Table(data, colWidths=[W / n] * n, repeatRows=1)
    t.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.3, colors.grey),
                           ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#eeeeee")),
                           ("VALIGN", (0, 0), (-1, -1), "TOP"),
                           ("LEFTPADDING", (0, 0), (-1, -1), 2.5),
                           ("RIGHTPADDING", (0, 0), (-1, -1), 2.5)]))
    story.append(t)
    story.append(Spacer(1, 6))


EQ_COUNT = [0]
FIG_COUNT = [0]
para, table_rows = [], []
lines = body.split("\n")
i = 0
while i < len(lines):
    line = lines[i]
    s = line.strip()
    if table_rows and not s.startswith("|"):
        table_block(table_rows)
        table_rows = []
    if s.startswith("|"):
        flush_para(para)
        para = []
        if not re.match(r"^\|[\s:|-]+\|$", s):
            table_rows.append(s)
    elif s.startswith("!["):
        flush_para(para)
        para = []
        m = re.match(r"!\[(.*?)\]\((.*?)\)", s)
        if m:
            rel = m.group(2)
            path = os.path.join(HERE, rel)
            if os.path.exists(path):
                from PIL import Image as PI
                with PI.open(path) as _pi:
                    w_px, h_px = _pi.size
                    dpi_x = float((_pi.info.get("dpi") or (300.0, 300.0))[0] or 300.0)
                nat_w_in = w_px / dpi_x
                target_w_in = min(FIGURE_WIDTH_PDF_IN[rel], nat_w_in, W / inch)
                width = target_w_in * inch
                height = width * h_px / w_px
                img = Image(path, width=width, height=height)
                FIG_COUNT[0] += 1
                label = f"<b>Fig. {FIG_COUNT[0]}</b> "
                print(f"PDF Fig. {FIG_COUNT[0]}: {rel} width={target_w_in:.3f}in height={height/inch:.3f}in (nat={nat_w_in:.3f}in, scale={target_w_in/nat_w_in:.3f}x)")
                story.append(KeepTogether([img, Paragraph(label + inline(m.group(1).rstrip(".")), cap)]))
            else:
                story.append(Paragraph("[missing figure: " + rel + "]", cap))
    elif s.startswith("### "):
        flush_para(para); para = []
        story.append(Paragraph(inline(s[4:]), h2))
    elif s.startswith("## ") or s.startswith("# "):
        flush_para(para); para = []
        story.append(Paragraph(inline(s.lstrip("# ")), h1))
    elif s.startswith("> "):
        flush_para(para); para = []
        EQ_COUNT[0] += 1
        eq_txt = s[2:].strip()
        if "; " in eq_txt and "route(z, κ) =" in eq_txt:
            lhs, _, rhs = eq_txt.partition("=")
            branches = [b.strip() for b in rhs.strip().split("; ")]
            formatted = [inline(f"{lhs.strip()} =")] + [
                "&nbsp;&nbsp;&nbsp;&nbsp;" + inline(f"{b}{';' if idx < len(branches) - 1 else ''}")
                for idx, b in enumerate(branches)
            ]
            eq_par = Paragraph("<br/>".join(formatted), eq_multi)
        else:
            eq_par = Paragraph(inline(eq_txt), eq)
        eq_tbl = Table(
            [[eq_par, Paragraph(f"({EQ_COUNT[0]})", eq_num)]],
            colWidths=[W - 12 * mm, 12 * mm],
        )
        eq_tbl.setStyle(TableStyle([
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("LEFTPADDING", (0, 0), (-1, -1), 0),
            ("RIGHTPADDING", (0, 0), (-1, -1), 0),
            ("TOPPADDING", (0, 0), (-1, -1), 2),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ]))
        story.append(KeepTogether([eq_tbl]))
    elif s == "":
        flush_para(para); para = []
    elif s.startswith("- ") or re.match(r"^\d+\. ", s):
        flush_para(para); para = []
        story.append(Paragraph(inline(s), base))
    else:
        para.append(line)
    i += 1
flush_para(para)
if table_rows:
    table_block(table_rows)

story.append(Paragraph("References", h1))
for n, k in enumerate(order, 1):
    entry = SPRINGER[k]
    story.append(Paragraph(f"[{n}] " + inline(entry), ref))

note = ("Rendered from paper_src.md with reportlab for review. Figures and tables follow the "
        "markdown source. This is not the Springer Nature typeset proof.")


def footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("Serif", 7)
    canvas.drawString(20 * mm, 10 * mm, note[:120])
    canvas.drawRightString(A4[0] - 20 * mm, 10 * mm, str(doc.page))
    canvas.restoreState()


os.makedirs(os.path.dirname(OUT), exist_ok=True)
doc = SimpleDocTemplate(OUT, pagesize=A4, leftMargin=20 * mm, rightMargin=20 * mm,
                        topMargin=18 * mm, bottomMargin=18 * mm,
                        title="Typed Fast and Slow: Admissibility-Aware Routing between a System-1 Decision Model and System-2 Language Models",
                        author="Amit Ravi Mishra, Abhishek Deshmukh")
doc.build(story, onFirstPage=footer, onLaterPages=footer)
print("wrote", OUT, "| cited refs:", len(order), "| figures:", FIG_COUNT[0], "| equations:", EQ_COUNT[0])
