"""Render paper_src.md to PDF with reportlab (free, open source).

Same citation rules as build_docx.py: numbers in order of first citation, references from refs.py,
"Figure n" -> "Fig. n". The PDF is a plain single-column rendering for review. It is not a
journal typesetting proof. Output: S1S2_routing_paper.pdf in this folder.
Run: python3 build_pdf.py
"""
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

SRC = os.path.join(HERE, "paper_src.md")
OUT = os.path.join(HERE, "S1S2_routing_paper.pdf")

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
eq = ParagraphStyle("eq", parent=base, alignment=1, fontSize=9.5, spaceBefore=3, spaceAfter=6)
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
            path = os.path.join(HERE, m.group(2))
            if os.path.exists(path):
                from PIL import Image as PI
                w, h = PI.open(path).size
                width = min(W * 0.92, 150 * mm)
                img = Image(path, width=width, height=width * h / w)
                FIG_COUNT[0] += 1
                label = f"<b>Fig. {FIG_COUNT[0]}</b> "
                story.append(KeepTogether([img, Paragraph(label + inline(m.group(1).rstrip(".")), cap)]))
            else:
                story.append(Paragraph("[missing figure: " + m.group(2) + "]", cap))
    elif s.startswith("### "):
        flush_para(para); para = []
        story.append(Paragraph(inline(s[4:]), h2))
    elif s.startswith("## ") or s.startswith("# "):
        flush_para(para); para = []
        story.append(Paragraph(inline(s.lstrip("# ")), h1))
    elif s.startswith("> "):
        flush_para(para); para = []
        story.append(Paragraph(inline(s[2:]), eq))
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


doc = SimpleDocTemplate(OUT, pagesize=A4, leftMargin=20 * mm, rightMargin=20 * mm,
                        topMargin=18 * mm, bottomMargin=18 * mm,
                        title="Typed Fast and Slow: Admissibility-Aware Routing between a System-1 Decision Model and System-2 Language Models",
                        author="Amit Ravi Mishra, Abhishek Deshmukh")
doc.build(story, onFirstPage=footer, onLaterPages=footer)
print("wrote", OUT, "| cited refs:", len(order))
