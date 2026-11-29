"""Builds the manuscript (.docx) and a corrected .bib from paper_src.md and refs.py.

Layout follows the Springer Nature SN Computer Science example supplied by the user:
  - page 210 x 279 mm, journal header band, ORIGINAL RESEARCH label
  - title block and abstract in one column; body in two columns
  - sans-serif bold headings, serif body text, "Fig. n" / "Table n" captions
  - tables with horizontal rules only; numbered references "1." with hanging indent
Citations {@key} are numbered in order of first appearance, shown as [n]."""
import os
import re
import sys

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from refs import REFS  # noqa: E402
from refs_springer import SPRINGER  # noqa: E402  (editorial v7: Springer numbered style)

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "paper_src.md")
OUT_DOCX = os.path.join(HERE, "S1S2_routing_paper.docx")
OUT_BIB = os.path.join(HERE, "references.bib")

SERIF = "Times New Roman"
SANS = "Arial"  # stand-in for the Myriad Pro used by the example
TEXT_W = 8.27 - 0.75 * 2          # usable width, inches
COL_GAP = 0.3
COL_W = (TEXT_W - COL_GAP) / 2     # one column

raw = open(SRC, encoding="utf-8").read()
body, _, _ = raw.partition("\n## References")

# ---------- citation numbering (first appearance) ----------
order = []
missing = set()
for m in re.finditer(r"\{@([\w+]+)\}", body):
    for k in m.group(1).split("+"):
        if k not in REFS:
            missing.add(k)
        elif k not in order:
            order.append(k)


def _cite(m):
    nums = [order.index(k) + 1 if k in REFS else 0 for k in m.group(1).split("+")]
    return "\uE000[" + ", ".join(str(n) for n in sorted(nums)) + "]\uE001"


body = re.sub(r"\{@([\w+]+)\}", _cite, body)
# Springer style: "Fig." and "Figs." in running text
body = re.sub(r"\bFigures (\d)", r"Figs. \1", body)
body = re.sub(r"\bFigure (\d)", r"Fig. \1", body)

unused = [k for k in REFS if k not in order]
if missing:
    print("WARNING: cited keys missing from refs.py:", sorted(missing))
if unused:
    print("NOTE: refs.py entries not cited in text (excluded from list):", unused)

# ---------- document setup ----------
doc = Document()
sec = doc.sections[0]
sec.page_width, sec.page_height = Inches(8.27), Inches(10.98)   # 210 x 279 mm
sec.left_margin = sec.right_margin = Inches(0.75)
sec.top_margin, sec.bottom_margin = Inches(0.9), Inches(0.85)
sec.header_distance = sec.footer_distance = Inches(0.45)

normal = doc.styles["Normal"]
normal.font.name = SERIF
normal.element.rPr.rFonts.set(qn("w:eastAsia"), SERIF)
normal.font.size = Pt(10)
normal.paragraph_format.space_after = Pt(0)
normal.paragraph_format.space_before = Pt(0)
normal.paragraph_format.line_spacing = Pt(12.2)

for name, size, before, after in [("Heading 1", 11, 10, 4), ("Heading 2", 9.5, 7, 2)]:
    st = doc.styles[name]
    st.font.name = SANS
    st.element.rPr.rFonts.set(qn("w:eastAsia"), SANS)
    st.font.size = Pt(size)
    st.font.bold = True
    st.font.italic = False
    st.font.color.rgb = RGBColor(0, 0, 0)
    st.paragraph_format.space_before = Pt(before)
    st.paragraph_format.space_after = Pt(after)
    st.paragraph_format.keep_with_next = True


def add_field(par, instr, size=7.5):
    def fld(kind):
        r = par.add_run()
        r.font.size = Pt(size)
        el = OxmlElement("w:fldChar")
        el.set(qn("w:fldCharType"), kind)
        r._r.append(el)
    fld("begin")
    r = par.add_run()
    it = OxmlElement("w:instrText")
    it.set(qn("xml:space"), "preserve")
    it.text = f" {instr} "
    r._r.append(it)
    fld("separate")
    rr = par.add_run("1")
    rr.font.size = Pt(size)
    fld("end")


def right_tab(par):
    par.paragraph_format.tab_stops.add_tab_stop(Inches(TEXT_W), WD_TAB_ALIGNMENT.RIGHT)


# first-page header (journal band line) and running header
sec.different_first_page_header_footer = True
fh = sec.first_page_header.paragraphs[0]
right_tab(fh)
r = fh.add_run("SN Computer Science")
r.font.name, r.font.size = SANS, Pt(8)
r = fh.add_run("\tDraft manuscript, not yet submitted")
r.font.name, r.font.size = SANS, Pt(8)

rh = sec.header.paragraphs[0]
right_tab(rh)
r = rh.add_run("SN Computer Science\t")
r.font.name, r.font.size = SANS, Pt(8)
r = rh.add_run("Page ")
r.font.name, r.font.size = SANS, Pt(8)
add_field(rh, "PAGE")
r = rh.add_run(" of ")
r.font.name, r.font.size = SANS, Pt(8)
add_field(rh, "NUMPAGES")


def shade_par(par, fill="D9D9D9"):
    pPr = par._p.get_or_add_pPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    pPr.append(shd)


def par_border(par, side="top", sz=6):
    pPr = par._p.get_or_add_pPr()
    pbdr = pPr.find(qn("w:pBdr"))
    if pbdr is None:
        pbdr = OxmlElement("w:pBdr")
        pPr.append(pbdr)
    el = OxmlElement(f"w:{side}")
    el.set(qn("w:val"), "single")
    el.set(qn("w:sz"), str(sz))
    el.set(qn("w:space"), "1")
    el.set(qn("w:color"), "000000")
    pbdr.append(el)


def set_cols(section, n, gap_in):
    sectPr = section._sectPr
    cols = sectPr.find(qn("w:cols"))
    if cols is None:
        cols = OxmlElement("w:cols")
        pgMar = sectPr.find(qn("w:pgMar"))
        pgMar.addnext(cols)
    cols.set(qn("w:num"), str(n))
    cols.set(qn("w:space"), str(int(gap_in * 1440)))


TOKEN = re.compile(r"(\uE000[^\uE001]*\uE001|\*\*|\*)")
XREF = re.compile(r"(Figs?\. \d+(?:–\d+)?|Table \d+)")
_bid = [100]


def bm_start(par, name):
    """Named bookmark start; returns the id for bm_end."""
    _bid[0] += 1
    el = OxmlElement("w:bookmarkStart")
    el.set(qn("w:id"), str(_bid[0]))
    el.set(qn("w:name"), name)
    par._p.append(el)
    return _bid[0]


def bm_end(par, bid):
    el = OxmlElement("w:bookmarkEnd")
    el.set(qn("w:id"), str(bid))
    par._p.append(el)


def _rpr(bold, italic, size, sup, font):
    rPr = OxmlElement("w:rPr")
    if font:
        rf = OxmlElement("w:rFonts")
        rf.set(qn("w:ascii"), font)
        rf.set(qn("w:hAnsi"), font)
        rPr.append(rf)
    if bold:
        rPr.append(OxmlElement("w:b"))
    if italic:
        rPr.append(OxmlElement("w:i"))
    if size:
        sz = OxmlElement("w:sz")
        sz.set(qn("w:val"), str(int(size * 2)))
        rPr.append(sz)
    if sup:
        va = OxmlElement("w:vertAlign")
        va.set(qn("w:val"), "superscript")
        rPr.append(va)
    return rPr


def _run_el(text, bold, italic, size, sup, font):
    r = OxmlElement("w:r")
    r.append(_rpr(bold, italic, size, sup, font))
    t = OxmlElement("w:t")
    t.set(qn("xml:space"), "preserve")
    t.text = text
    r.append(t)
    return r


def emit(par, text, bold, italic, size, sup, font, anchor=None):
    """Plain run, or an internal hyperlink (w:hyperlink with w:anchor) when anchor is given."""
    if anchor:
        hl = OxmlElement("w:hyperlink")
        hl.set(qn("w:anchor"), anchor)
        hl.set(qn("w:history"), "1")
        hl.append(_run_el(text, bold, italic, size, sup, font))
        par._p.append(hl)
    else:
        par._p.append(_run_el(text, bold, italic, size, sup, font))


def add_inline(par, text, size=None, italic=False, bold=False, font=None):
    """Bold (**), italic (*), superscript citations linked to ref<n>, and
    'Fig. n' / 'Table n' mentions linked to their captions (fig<n>, tab<n>)."""
    b, it = bold, italic
    for tok in TOKEN.split(text):
        if not tok:
            continue
        if tok == "**":
            b = not b
            continue
        if tok == "*":
            it = not it
            continue
        if tok.startswith("\uE000"):
            inner = tok[2:-2]              # numbers between the brackets
            emit(par, "[", b, it, size, True, font)
            for j, n in enumerate(inner.split(", ")):
                if j:
                    emit(par, ", ", b, it, size, True, font)
                emit(par, n, b, it, size, True, font, anchor=f"ref{n}")
            emit(par, "]", b, it, size, True, font)
            continue
        for piece in XREF.split(tok):
            if not piece:
                continue
            m = re.match(r"(Figs?)\. (\d+)", piece)
            if m:
                emit(par, piece, b, it, size, False, font, anchor=f"fig{m.group(2)}")
            elif piece.startswith("Table "):
                emit(par, piece, b, it, size, False, font, anchor=f"tab{piece.split()[1]}")
            else:
                emit(par, piece, b, it, size, False, font)
    return par


def cell_border(cell, side, sz):
    tcPr = cell._tc.get_or_add_tcPr()
    borders = tcPr.find(qn("w:tcBorders"))
    if borders is None:
        borders = OxmlElement("w:tcBorders")
        tcPr.append(borders)
    el = OxmlElement(f"w:{side}")
    el.set(qn("w:val"), "single")
    el.set(qn("w:sz"), str(sz))
    el.set(qn("w:space"), "0")
    el.set(qn("w:color"), "000000")
    borders.append(el)


SEP = re.compile(r"^:?-{2,}:?$")
state = {"no_indent": True}


def body_par(text, align=WD_ALIGN_PARAGRAPH.JUSTIFY, size=None):
    p = doc.add_paragraph()
    p.alignment = align
    if not state["no_indent"]:
        p.paragraph_format.first_line_indent = Inches(0.17)
    state["no_indent"] = False
    add_inline(p, text, size=size)
    return p


# ---------- band, title, authors ----------
lines = body.split("\n")
title_text = next((l[2:].strip() for l in lines if l.startswith("# ")), "")
authors, affils, keywords = "", [], ""
for l in lines:
    s = l.strip()
    if s.startswith("**Authors:**"):
        authors = s.replace("**Authors:**", "").strip()
    elif s.startswith("**Affiliation:**"):
        affils.append(s.replace("**Affiliation:**", "").strip())
    elif s.startswith("**Corresponding author:**"):
        affils.append("Corresponding author: " + s.replace("**Corresponding author:**", "").strip())
    elif s.startswith("**Keywords:**"):
        keywords = s.replace("**Keywords:**", "").strip()

band = doc.add_paragraph()
shade_par(band)
band.paragraph_format.space_after = Pt(14)
r = band.add_run("  ORIGINAL RESEARCH")
r.font.name, r.font.size, r.bold = SANS, Pt(8.5), True

tp = doc.add_paragraph()
tp.paragraph_format.space_after = Pt(8)
tp.paragraph_format.line_spacing = Pt(20)
r = tp.add_run(title_text)
r.font.name, r.font.size, r.bold = SANS, Pt(17), True

ap = doc.add_paragraph()
ap.paragraph_format.space_after = Pt(10)
r = ap.add_run(authors)
r.font.name, r.font.size, r.bold = SANS, Pt(10.5), True

# ---------- abstract (one column) ----------
in_abstract = False
i = 0
two_col_started = False


def start_two_columns():
    """Affiliation block at the foot of the first page, then a continuous two-column section."""
    global two_col_started
    if two_col_started:
        return
    two_col_started = True
    for n, a in enumerate(affils):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(8 if n == 0 else 0)
        if n == 0:
            par_border(p, "top", 6)
        p.paragraph_format.line_spacing = Pt(9.5)
        add_inline(p, a, size=7.5)
    new = doc.add_section(WD_SECTION.CONTINUOUS)
    set_cols(new, 2, COL_GAP)
    state["no_indent"] = True


while i < len(lines):
    line = lines[i].rstrip()
    s = line.strip()
    if not s:
        i += 1
        continue

    # front matter already consumed
    if s.startswith("# ") or s.startswith("**Authors:**") or s.startswith("**Affiliation:**") \
            or s.startswith("**Corresponding author:**"):
        i += 1
        continue

    if s.startswith("**Keywords:**"):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(6)
        p.paragraph_format.space_after = Pt(6)
        add_inline(p, "**Keywords** " + keywords.replace("; ", " · "), size=9)
        i += 1
        continue

    if s == "## Abstract":
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(8)
        p.paragraph_format.space_after = Pt(3)
        r = p.add_run("Abstract")
        r.font.name, r.font.size, r.bold = SANS, Pt(10), True
        in_abstract = True
        i += 1
        continue

    if in_abstract and not s.startswith("**Keywords") and not s.startswith("#"):
        # structured abstract (editorial v7): one paragraph per labelled section
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.line_spacing = Pt(11.5)
        p.paragraph_format.space_after = Pt(3)
        add_inline(p, s, size=9)
        i += 1
        continue
    in_abstract = False

    if s.startswith("## "):
        if not two_col_started:
            start_two_columns()
        h = doc.add_heading(level=1)
        add_inline(h, s[3:], font=SANS)
        state["no_indent"] = True
        i += 1
        continue

    if s.startswith("### "):
        if not two_col_started:
            start_two_columns()
        h = doc.add_heading(level=2)
        add_inline(h, s[4:], font=SANS)
        state["no_indent"] = True
        i += 1
        continue

    if not two_col_started:
        start_two_columns()

    # Figure: image followed by "Fig. n" caption below it
    m = re.match(r"^!\[(.*?)\]\((.*?)\)$", s)
    if m:
        alt, path = m.group(1), m.group(2)
        fig_no = globals().get("fig_no", 0) + 1
        globals()["fig_no"] = fig_no
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(6)
        p.paragraph_format.keep_with_next = True
        p.add_run().add_picture(os.path.join(HERE, path), width=Inches(COL_W - 0.1))
        cap = doc.add_paragraph()
        cap.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        cap.paragraph_format.space_after = Pt(6)
        cap.paragraph_format.line_spacing = Pt(10)
        bid = bm_start(cap, f"fig{fig_no}")
        lab = cap.add_run(f"Fig. {fig_no} ")
        lab.bold = True
        lab.font.size = Pt(8)
        add_inline(cap, alt.rstrip("."), size=8)   # SN CS: no punctuation at the end of a caption
        bm_end(cap, bid)
        state["no_indent"] = True
        i += 1
        continue

    # Table: caption above, ruled table below
    if s.startswith("|"):
        rows = []
        while i < len(lines) and lines[i].strip().startswith("|"):
            cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
            if not all(SEP.match(c.replace(" ", "")) for c in cells):
                rows.append(cells)
            i += 1
        ncols = max(len(r) for r in rows)
        t = doc.add_table(rows=len(rows), cols=ncols)
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        for ri, row in enumerate(rows):
            for ci in range(ncols):
                cell = t.cell(ri, ci)
                cell.text = ""
                par = cell.paragraphs[0]
                par.paragraph_format.line_spacing = Pt(9)
                par.paragraph_format.space_after = Pt(1)
                txt = row[ci] if ci < len(row) else ""
                add_inline(par, txt, size=7.5, bold=(ri == 0))
                if ri == 0:
                    cell_border(cell, "top", 8)
                    cell_border(cell, "bottom", 4)
                if ri == len(rows) - 1:
                    cell_border(cell, "bottom", 8)
        after = doc.add_paragraph()
        after.paragraph_format.space_after = Pt(4)
        state["no_indent"] = True
        continue

    # Caption lines written as "**Table n. text**" go above the table
    m = re.match(r"^\*\*Table (\d+)\.\s*(.*?)\*\*$", s)
    if m:
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(6)
        p.paragraph_format.space_after = Pt(3)
        p.paragraph_format.keep_with_next = True
        p.paragraph_format.line_spacing = Pt(10)
        bid = bm_start(p, f"tab{m.group(1)}")
        r = p.add_run(f"Table {m.group(1)} ")
        r.bold = True
        r.font.size = Pt(8.5)
        add_inline(p, m.group(2), size=8.5)
        bm_end(p, bid)
        i += 1
        state["no_indent"] = True
        continue

    # Equations: centred, numbered
    if s.startswith("> "):
        eq_no = globals().get("eq_no", 0) + 1
        globals()["eq_no"] = eq_no
        text = s[2:].replace("{eq}", "").strip()
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(4)
        p.paragraph_format.space_after = Pt(4)
        add_inline(p, text, size=9.5)
        r = p.add_run(f"\t({eq_no})")
        r.font.size = Pt(9.5)
        i += 1
        state["no_indent"] = True
        continue

    # Numbered list items
    if re.match(r"^\d+\. ", s):
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Inches(0.2)
        p.paragraph_format.first_line_indent = Inches(-0.2)
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        add_inline(p, s)
        i += 1
        state["no_indent"] = True
        continue

    # Declarations/other ** labelled lines are normal paragraphs with no indent
    body_par(s)
    i += 1

# ---------- references ----------
h = doc.add_heading(level=1)
h.add_run("References")
for n, key in enumerate(order, start=1):
    text, url = SPRINGER[key], None
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Inches(0.25)
    p.paragraph_format.first_line_indent = Inches(-0.25)
    p.paragraph_format.tab_stops.add_tab_stop(Inches(0.25))
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.line_spacing = Pt(10)
    bid = bm_start(p, f"ref{n}")
    r = p.add_run(f"{n}.\t")
    r.font.size = Pt(8.5)
    r2 = p.add_run(text + (f" {url}" if url else ""))
    r2.font.size = Pt(8.5)
    bm_end(p, bid)

doc.save(OUT_DOCX)

# ---------- corrected bibliography ----------
with open(OUT_BIB, "w", encoding="utf-8") as f:
    f.write("% Corrected bibliography for the S1/S2 routing paper. Replaces the earlier s1s2_references.bib,\n")
    f.write("% which had wrong authors and titles for several entries. Keys match the paper's citation keys.\n\n")
    for key in order:
        text, url = SPRINGER[key], None
        f.write(f"@misc{{{key},\n  note = {{{text}}},\n")
        if url:
            f.write(f"  url = {{{url}}},\n")
        f.write("}\n\n")

print(f"cited references: {len(order)}; figures: {globals().get('fig_no', 0)}; "
      f"equations: {globals().get('eq_no', 0)}; placeholders [X]: {body.count('[X]')}")
print("wrote", OUT_DOCX, "and", OUT_BIB)
