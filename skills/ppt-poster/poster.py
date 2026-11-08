"""Editable A1 research poster: one PowerPoint slide of native text boxes, lines, pictures and tables.

The look follows real academic templates rather than dashboard cards: Gemini (anishathalye/gemini and its
university forks), the Heriot-Watt portrait fork and Loughborough's A1 PowerPoint templates. A light header
band with the title and logo, a column grid, sections marked only by a coloured heading and a thin rule, no
boxes, booktabs tables, one accent colour.

A content script (tasks/<task>/poster/make_poster.py) fills a Poster and calls save(), which lays out the page,
writes the PPTX, renders PDF and PNG with LibreOffice and checks the render: column overflow, text past its
box, pictures under 150 dpi, page count. Text wraps at spaces, as Korean does in PowerPoint, and line spacing is
fixed (size x 1.3) so PowerPoint and LibreOffice place lines alike. The PDF is rendered with LibreOffice's
Asian/Latin autospacing switched off, since PowerPoint has none ("주입 :" would otherwise gain a space).

Run this file to rebuild the blank template assets/poster-template.pptx; it exits 1 if the template fails a check.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from functools import cache
from pathlib import Path

import pymupdf
from lxml import etree
from PIL import Image, ImageFont
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.dml import MSO_LINE_DASH_STYLE
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, MSO_AUTO_SIZE, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Mm, Pt

from pptgen.build import CELL_PAD, _border, column_widths, font_path, node_render
from pptgen.preview import libreoffice_binary

HERE = Path(__file__).resolve().parent
PT = 25.4 / 72  # mm per point
# Editage guide: title 50-100 pt, authors 40-60 pt, figure/table text 25-30 pt. Table and caption sit lower so
# a third-width A1 column holds about 24 Hangul per line.
SIZE = dict(title=80, subtitle=32, authors=34, affil=22, h2=32, h3=24, lead=25, body=22, table=20, caption=17)
MARGIN, GUTTER, SECTION_GAP, ITEM_GAP = 20, 12, 13, 5  # mm
STRETCH = 2.5  # columns end on one line: section gaps grow up to this many times SECTION_GAP to absorb free space


def spread(heights, room, gap=SECTION_GAP):
    """Gaps between stacked blocks so they fill `room` when they can; returns (gap, free space left)."""
    gaps = len(heights) - 1
    free = room - sum(heights) - gap * gaps
    if free <= 0 or not gaps:
        return gap, free
    grow = min(free / gaps, gap * (STRETCH - 1))
    return gap + grow, free - grow * gaps
LINE, SLACK = 1.3, .99  # SLACK: measured widths are divided by it; see Poster.lines
NO_STYLE = "{2D5ABB26-0587-4C30-8999-92F81FD0307C}"  # PowerPoint table style "No Style, No Grid"
ALIGN = {"l": PP_ALIGN.LEFT, "c": PP_ALIGN.CENTER, "r": PP_ALIGN.RIGHT}
# KGU Blue, the university's main colour (#003876, 나무위키 경기대학교/상징; the official UI page was not found).
COLORS = dict(accent="003876", text="1A1A1A", muted="5F6368", rule="1A1A1A", head="F1F2F4", slot="9AA0A6")

# Runs inside LibreOffice: open the PPTX, switch off Asian/Latin autospacing in every paragraph, export PDF.
MACRO = '''import json, os, uno
from com.sun.star.beans import PropertyValue

def _prop(name, value):
    p = PropertyValue(); p.Name, p.Value = name, value; return p

def convert(*_):
    job = json.load(open(os.environ["POSTER_JOB"]))
    ctx = uno.getComponentContext()
    desktop = ctx.ServiceManager.createInstanceWithContext("com.sun.star.frame.Desktop", ctx)
    doc = desktop.loadComponentFromURL(uno.systemPathToFileUrl(job["input"]), "_blank", 0, (_prop("Hidden", True),))
    for i in range(doc.DrawPages.Count):
        page = doc.DrawPages.getByIndex(i)
        for j in range(page.Count):
            shape = page.getByIndex(j)
            if shape.getShapeType() == "com.sun.star.drawing.TableShape":  # supportsService says no for tables
                m = shape.Model
                texts = [m.getCellByPosition(c, r) for r in range(m.Rows.Count) for c in range(m.Columns.Count)]
            else:
                texts = [shape] if hasattr(shape, "getText") else []
            for t in texts:
                e = t.getText().createEnumeration()
                while e.hasMoreElements():
                    e.nextElement().ParaIsCharacterDistance = False
    doc.storeToURL(uno.systemPathToFileUrl(job["output"]), (_prop("FilterName", "impress_pdf_Export"),))
    doc.close(True)
    desktop.terminate()
'''


def render_pdf(pptx, pdf):
    binary = libreoffice_binary()
    parent = None
    if str(binary).startswith("/snap/"):  # snap LibreOffice only sees this folder
        parent = Path.home() / "snap/libreoffice/common"
        parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="poster-pdf-", dir=parent) as d:
        d = Path(d)
        scripts = d / "profile/user/Scripts/python"
        scripts.mkdir(parents=True)
        (scripts / "poster_pdf.py").write_text(MACRO, encoding="utf-8")
        shutil.copy2(pptx, d / "in.pptx")
        (d / "job.json").write_text(json.dumps({"input": str(d / "in.pptx"), "output": str(d / "out.pdf")}))
        result = subprocess.run([str(binary), f"-env:UserInstallation={(d / 'profile').as_uri()}", "--headless", "--norestore",
                                 "vnd.sun.star.script:poster_pdf.py$convert?language=Python&location=user"],
                                env={**os.environ, "POSTER_JOB": str(d / "job.json")}, capture_output=True, text=True, timeout=240)
        if not (d / "out.pdf").is_file():
            raise RuntimeError(f"LibreOffice PDF export failed: {result.stdout} {result.stderr}")
        shutil.copy2(d / "out.pdf", pdf)


@cache
def content_box(path, pad=.015):
    """Pixel box of what is drawn (not white or transparent), padded a little: anatomy and chart PNGs carry wide margins."""
    im = Image.open(path).convert("RGBA")
    flat = Image.alpha_composite(Image.new("RGBA", im.size, "white"), im).convert("L")
    x0, y0, x1, y1 = flat.point(lambda v: 255 if v < 245 else 0).getbbox() or (0, 0, *im.size)
    p = round(max(im.size) * pad)
    return max(0, x0 - p), max(0, y0 - p), min(im.width, x1 + p), min(im.height, y1 + p)


def runs(markup, size, color, bold=False, strong=None):
    """One paragraph as (text, bold, size, colour, superscript) runs. **x** is bold (coloured `strong` if given), ^x^ superscript."""
    out = []
    for i, piece in enumerate(re.split(r"\*\*(.+?)\*\*", markup)):
        for j, part in enumerate(re.split(r"\^(.+?)\^", piece)):
            if part:
                out.append((part, bold or i % 2 == 1, size, strong if i % 2 and strong else color, j % 2 == 1))
    return out


class Poster:
    def __init__(self, accent=None, width=594, height=841, font="Noto Sans KR", heading_font="NanumMyeongjoExtraBold", size=None):
        """Fonts are the names Google Slides uses, so a poster opened there keeps them. heading_font sets section
        titles only (None: bold body font)."""
        self.size = {**SIZE, **(size or {})}  # point sizes by role; a smaller page passes its own
        self.c = {**COLORS, **({"accent": accent} if accent else {})}
        self.font, self.heading_font = font, heading_font
        self.profile = {"latin": {"resolved": font}, "korean": {"resolved": font}}
        self.W, self.H = width, height
        self.prs = Presentation()
        self.prs.slide_width, self.prs.slide_height = Mm(width), Mm(height)
        self.slide = self.prs.slides.add_slide(self.prs.slide_layouts[6])
        self.head, self.cols, self.units = None, [], 0
        self.dry, self.boxes, self.pictures, self.prefix = True, [], [], ""
        self.widows = set()  # paragraphs whose last line is one word
        self.tmp = Path(tempfile.mkdtemp(prefix="poster-"))
        paths = {b: font_path(self.profile, bold=b) for b in (False, True)}
        self._font = cache(lambda bold, size: ImageFont.truetype(paths[bold], round(size * 100)))
        self.width = cache(self._width)

    # ---- content ----
    def masthead(self, title, subtitle="", authors="", affil="", logo=None, logo_note=None):
        """title: lines joined by \\n. authors/affil take ^1^ superscripts. logo: svg or png, placed right.
        logo_note: a line centred under the logo, its **bold** part set larger ("학술동아리 **EoN**")."""
        self.head = dict(title=title, subtitle=subtitle, authors=authors, affil=affil, logo=logo, logo_note=logo_note)
        if logo and Path(logo).suffix == ".svg":
            png = self.tmp / "logo.png"
            node_render({"mode": "svg", "input": str(logo), "output": str(png), "width": 1200, "font": self.font})
            self.head["logo"] = png

    def columns(self, *spans):
        """Columns on an equal grid: columns(1, 2) is a third and two thirds; a Split inside the 2 lands on the grid."""
        self.units = sum(spans)
        self.cols = [Column(s, f"column {i + 1}") for i, s in enumerate(spans)]
        return self.cols

    # ---- measuring and drawing primitives ----
    def color(self, c):
        return self.c.get(c, c)

    def measure(self, fn, *args, **kwargs):
        dry, self.dry = self.dry, True
        try:
            return fn(*args, **kwargs)
        finally:
            self.dry = dry

    def _width(self, token, size, bold):
        return self._font(bold, size).getlength(token) / 100 * PT / SLACK

    def words(self, para):
        """[(width, gap before)] per word in mm; a word may span runs (bold label + text)."""
        out, space, cur = [], 0.0, None
        for text, bold, size, _, sup in para:
            size = size * .65 if sup else size
            for piece in re.split(r"(\s+)", text):
                if not piece:
                    continue
                if piece.isspace():
                    if cur is not None:
                        out.append(cur)
                        cur = None
                    space += self.width(piece, size, bold)
                elif cur is None:
                    cur, space = [self.width(piece, size, bold), space if out else 0.0], 0.0
                else:
                    cur[0] += self.width(piece, size, bold)
        if cur is not None:
            out.append(cur)
        return out

    def lines(self, para, width):
        """Greedy wrap at spaces, checked against LibreOffice with autospacing off (render_pdf)."""
        n, x, last = 1, 0.0, 0  # last: words on the current line
        for w, gap in self.words(para):
            if x and x + gap + w > width:
                n, x, last = n + 1, 0.0, 0
            last += 1
            if not x:
                gap = 0.0
                if w > width:  # a word wider than the box breaks mid-word
                    n += int(w // width)
                    w %= width
            x += gap + w
        if n > 1 and last == 1:
            self.widows.add("".join(r[0] for r in para))
        return n

    def text(self, x, y, w, paras, *, line=LINE, align="l", bullet=None, after=0, anchor=None, h=None, shape=None, name="글", font=None):
        """Paragraphs (run lists) in one text box; returns the height in mm and draws unless measuring.
        font overrides the body font in the file; widths are still measured with the body font."""
        indent = paras[0][0][2] * PT * 1.05 if bullet else 0
        pitch = [max(r[2] for r in p) * line * PT for p in paras]
        need = sum(self.lines(p, w - indent) * q for p, q in zip(paras, pitch)) + after * PT * (len(paras) - 1)
        need += .2 * paras[-1][0][2] * PT  # descenders of the last line
        if self.dry:
            return need
        box = shape or self.slide.shapes.add_textbox(Mm(x), Mm(y), Mm(w), Mm(h or need))
        box.name = f"{self.prefix}{name}"
        frame = box.text_frame
        frame.word_wrap, frame.auto_size = True, MSO_AUTO_SIZE.NONE
        frame.margin_left = frame.margin_right = frame.margin_bottom = 0
        # Fixed line spacing puts CJK ascenders about 0.07 em above the box; inset the first line by that.
        frame.margin_top = 0 if anchor else Pt(.07 * paras[0][0][2])
        frame.vertical_anchor = anchor or MSO_ANCHOR.TOP
        for i, para in enumerate(paras):
            p = frame.paragraphs[0] if i == 0 else frame.add_paragraph()
            p.alignment = ALIGN[align]
            p.line_spacing = Pt(max(r[2] for r in para) * line)
            p.space_after = Pt(after if i < len(paras) - 1 else 0)
            if bullet:
                ppr = p._p.get_or_add_pPr()
                ppr.set("marL", str(Mm(indent)))
                ppr.set("indent", str(-Mm(indent)))
                etree.SubElement(etree.SubElement(ppr, qn("a:buClr")), qn("a:srgbClr"), val=self.color(bullet))
                etree.SubElement(ppr, qn("a:buChar"), char="▪")
            for r in para:
                self.run(p, *r, font=font)
        if not shape:
            self.boxes.append(((x, y, w, h or need), " ".join(r[0] for p in paras for r in p)))
        return need

    def run(self, p, text, bold, size, color, sup=False, font=None):
        r = p.add_run()
        r.text = text
        r.font.size, r.font.bold = Pt(size), bold
        r.font.color.rgb = RGBColor.from_string(self.color(color))
        r.font.name = font or self.font
        props = r._r.get_or_add_rPr()
        etree.SubElement(props, qn("a:ea"), typeface=font or self.font)  # Hangul is drawn with the ea font: a Latin-only one falls back to Gulim
        if sup:
            props.set("baseline", "30000")

    def rect(self, x, y, w, h, fill=None, line=None, width=.35, dash=False, name="선"):
        if self.dry:
            return None
        s = self.slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Mm(x), Mm(y), Mm(w), Mm(h))
        s.name = f"{self.prefix}{name}"
        s._element.remove(s._element.find(qn("p:style")))  # no theme fill, outline or shadow
        if fill:
            s.fill.solid()
            s.fill.fore_color.rgb = RGBColor.from_string(self.color(fill))
        else:
            s.fill.background()
        if line:
            s.line.color.rgb = RGBColor.from_string(self.color(line))
            s.line.width = Mm(width)
            if dash:
                s.line.dash_style = MSO_LINE_DASH_STYLE.DASH
        else:
            s.line.fill.background()
        return s

    def aspect(self, path, box=None):
        if path is None:
            return None
        if box:
            return (box[2] - box[0]) / (box[3] - box[1])
        w, h = Image.open(path).size
        return w / h

    def cover(self, path, box, aspect):
        """Crop fractions (l, t, r, b) that fill `aspect` from the pixel box (whole image if None)."""
        if path is None:
            return None
        W, H = Image.open(path).size
        x0, y0, x1, y1 = box or (0, 0, W, H)
        if (x1 - x0) / (y1 - y0) > aspect:
            d = ((x1 - x0) - (y1 - y0) * aspect) / 2
            x0, x1 = x0 + d, x1 - d
        else:
            d = ((y1 - y0) - (x1 - x0) / aspect) / 2
            y0, y1 = y0 + d, y1 - d
        return x0 / W, y0 / H, 1 - x1 / W, 1 - y1 / H

    def image(self, path, x, y, w, h, crop=None, label="그림", name="그림"):
        """A picture, or a dashed placeholder box when path is None (the template's figure slots)."""
        if self.dry:
            return
        if path is None:
            s = self.rect(x, y, w, h, line="slot", width=.5, dash=True, name=f"{name} (그림 자리)")
            self.text(0, 0, w, [runs(label, self.size["caption"], "muted")], align="c", anchor=MSO_ANCHOR.MIDDLE, shape=s, line=1.2)
            return
        pic = self.slide.shapes.add_picture(str(path), Mm(x), Mm(y), Mm(w), Mm(h))
        pic.name = f"{self.prefix}{name}"
        if crop:
            pic.crop_left, pic.crop_top, pic.crop_right, pic.crop_bottom = crop
        shown = Image.open(path).width * (1 - crop[0] - crop[2] if crop else 1)
        self.pictures.append((f"{self.prefix}{name}", shown / (w / 25.4)))

    def table(self, x, y, w, rows, mark=(), top=True):
        """Booktabs table: heavy rules above and below, a light one under the header, no fills. `mark` rows (1-based) in accent."""
        size, pad_v, pad_h = self.size["table"], 1.5, CELL_PAD * 25.4
        widths = [cw * 25.4 for cw in column_widths(rows, w / 25.4, size, self.profile, {"table": {"first_column_bold": False}})]
        bold = lambda r: r == 0 or r in mark
        heights = [max(self.measure(self.text, 0, 0, cw - 2 * pad_h, [runs(cell, size, "text", bold(r))])
                       for cell, cw in zip(row, widths)) + 2 * pad_v for r, row in enumerate(rows)]
        if self.dry:
            return sum(heights)
        frame = self.slide.shapes.add_table(len(rows), len(rows[0]), Mm(x), Mm(y), Mm(w), Mm(sum(heights)))
        frame.name = f"{self.prefix}표"
        table = frame.table
        table._tbl.tblPr.find(qn("a:tableStyleId")).text = NO_STYLE
        table.first_row = table.horz_banding = False
        for column, cw in zip(table.columns, widths):
            column.width = Mm(cw)
        last = len(rows) - 1
        for r, (row, rh) in enumerate(zip(rows, heights)):
            table.rows[r].height = Mm(rh)
            for c, value in enumerate(row):
                cell = table.cell(r, c)
                cell.margin_left = Mm(pad_h if c else 0)  # outer text lines up with the column edges
                cell.margin_right = Mm(pad_h if c < len(row) - 1 else 0)
                cell.margin_top = cell.margin_bottom = Mm(pad_v)
                cell.vertical_anchor = MSO_ANCHOR.MIDDLE
                cell.fill.background()
                p = cell.text_frame.paragraphs[0]
                p.line_spacing = Pt(size * LINE)
                self.run(p, value, bold(r), size, "accent" if r in mark else "text")
                props = cell._tc.get_or_add_tcPr()
                for side in ("lnL", "lnR"):
                    _border(props, side)
                if r == 0 and top:
                    _border(props, "lnT", self.color("rule"), 1.5)
                else:
                    _border(props, "lnT")
                if r in (0, last):
                    _border(props, "lnB", self.color("rule"), 1.5 if r == last else .6)
                else:
                    _border(props, "lnB")
        return sum(heights)

    # ---- page ----
    def _masthead(self):
        m = self.head
        logo_h = 87 if m.get("logo") else 0  # 62 mm read small on the first poster; its authors enlarged it to 87
        logo_w = logo_h * self.aspect(m["logo"]) if logo_h else 0
        tw = self.W - 2 * MARGIN - (logo_w + 15 if logo_h else 0)
        self.prefix = "머리 / "
        note = None
        if logo_h and m.get("logo_note"):
            parts = re.split(r"\*\*(.+?)\*\*", m["logo_note"])
            note = [[(t, i % 2 == 1, self.size["h2" if i % 2 else "affil"], "text", False) for i, t in enumerate(parts) if t]]
        side = logo_h + (6 + self.measure(self.text, 0, 0, logo_w, note, align="c") if note else 0)

        def block(y):
            top = y
            title = [runs(t, self.size["title"], "text", True) for t in m["title"].split("\n")]
            y += self.text(MARGIN, y, tw, title, line=1.12, name="제목")
            if m["subtitle"]:
                y += 1 + self.text(MARGIN, y + 1, tw, [runs(m["subtitle"], self.size["subtitle"], "muted")], line=1.2, name="부제")
            if m["authors"]:
                y += 6 + self.text(MARGIN, y + 6, tw, [runs(m["authors"], self.size["authors"], "text", True)], line=1.2, name="저자")
            if m["affil"]:
                y += 1 + self.text(MARGIN, y + 1, tw, [runs(m["affil"], self.size["affil"], "muted")], name="소속")
            return y - top

        need = self.measure(block, 0)
        inner = max(need, side)
        self.rect(0, 0, self.W, 16 + inner + 14, fill="head", name="띠")
        block(16 + (inner - need) / 2)
        if logo_h:
            lx, ly = self.W - MARGIN - logo_w, 16 + (inner - side) / 2
            self.image(m["logo"], lx, ly, logo_w, logo_h, name="로고")
            if note:
                self.text(lx, ly + logo_h + 6, logo_w, note, align="c", name="로고 글")
        return 16 + inner + 14

    def _page(self):
        """Draw (or, while measuring, lay out) the page; returns each column's free space in mm."""
        top = self._masthead() + 15
        unit = (self.W - 2 * MARGIN - GUTTER * (self.units - 1)) / self.units
        x, free = MARGIN, {}
        for col in self.cols:
            w = col.span * unit + (col.span - 1) * GUTTER
            heights = [self.measure(item.draw, self, x, 0, w) for item in col.items]
            gap, free[col.name] = spread(heights, self.H - MARGIN - top)
            y = top
            for item, h in zip(col.items, heights):
                item.draw(self, x, y, w)
                y += h + gap
            x += w + GUTTER
        return free

    def save(self, path):
        """Write PPTX, PDF and PNG side by side; print the free space per column and return the problems found."""
        path = Path(path)
        free = self.measure(self._page)
        self.dry = False
        self._page()
        self.dry = True
        problems = [f"{name}: overflows by {-v:.0f} mm" for name, v in free.items() if v < -.5]
        problems += [f"{name}: {dpi:.0f} dpi (< 150)" for name, dpi in self.pictures if dpi < 150]
        path.parent.mkdir(parents=True, exist_ok=True)
        self.prs.save(path)
        pdf = path.with_suffix(".pdf")
        render_pdf(path, pdf)
        with pymupdf.open(pdf) as doc:
            if len(doc) != 1:
                problems.append(f"PDF has {len(doc)} pages")
            page, k = doc[0], 72 / 25.4
            page.get_pixmap(dpi=96).save(path.with_suffix(".png"))
            unverified = 0
            for (x, y, w, h), text in self.boxes:
                words = re.findall(r"[가-힣]{2,}|[A-Za-z0-9]{3,}", text)
                if not words:
                    continue
                # The box's own occurrences are the topmost hits; anything lower belongs to the box below.
                hits = sorted(page.search_for(words[-1], clip=pymupdf.Rect(x * k, y * k, (x + w) * k, (y + h + 12) * k)), key=lambda r: r.y0)
                own = text.count(words[-1])
                if len(hits) < own:
                    unverified += 1
                elif hits[own - 1].y1 > (y + h + .8) * k:
                    problems.append(f"text runs past its box ({hits[own - 1].y1 / k - y - h:.1f} mm): …{words[-1]}")
        for name, v in free.items():
            print(f"{name}: {v:.0f} mm free")
        for text in sorted(self.widows):
            print(f"note: last line is one word, rephrase if it looks loose: {text[:60]}")
        if unverified:
            print(f"render check: {unverified} of {len(self.boxes)} text boxes not found in the PDF text (unchecked)")
        print(path)
        for problem in problems:
            print(f"FAIL {problem}")
        return problems


class Column:
    def __init__(self, span, name):
        self.span, self.name, self.items = span, name, []

    def section(self, title, items):
        self.items.append(Section(title, items))

    def add(self, item):
        self.items.append(item)


class Section:
    """A coloured heading over a thin rule, then the items. No box: white space separates sections."""

    def __init__(self, title, items):
        self.title, self.items = title, list(items)
        if self.items and isinstance(self.items[0], Table):
            self.items[0].top = False  # the section rule is its top rule; two lines would stack

    def draw(self, P, x, y, w):
        P.prefix = f"{self.title} / "
        # ponytail: the serif title is measured with the body font; fine while titles stay on one line
        h = P.text(x, y, w, [runs(self.title, P.size["h2"], "accent", not P.heading_font)], line=1.15, name="제목", font=P.heading_font)
        P.rect(x, y + h + 1.5, w, .35, fill="rule", name="선")
        cy = y + h + 1.5 + .35 + 5
        for item in self.items:
            cy += item.draw(P, x, cy, w) + ITEM_GAP
        return cy - ITEM_GAP - y


# ---- items: draw(P, x, y, w) returns the height in mm and draws only when P is not measuring ----

class Text:
    def __init__(self, markup, size="body", color="text", bold=False):
        self.markup, self.size, self.color, self.bold = markup, size, color, bold

    def draw(self, P, x, y, w):
        return P.text(x, y, w, [runs(m, P.size[self.size], self.color, self.bold) for m in self.markup.split("\n")])


class Bullets:
    def __init__(self, items, size="body"):
        self.items, self.size = items, size

    def draw(self, P, x, y, w):
        s = P.size[self.size]
        return P.text(x, y, w, [runs(i, s, "text") for i in self.items], bullet="accent", after=s * .3, name="목록")


class Heading:
    """A sub-heading inside a section, with an optional plain note after it."""

    def __init__(self, title, note=None):
        self.title, self.note = title, note

    def draw(self, P, x, y, w):
        para = runs(self.title, P.size["h3"], "text", True) + (runs("   " + self.note, P.size["h3"] * .85, "muted") if self.note else [])
        return P.text(x, y, w, [para], line=1.2, name="소제목")


class Figure:
    """One picture, centred, at most max_w wide and max_h tall, with a centred caption. path None = slot.
    box: (x0, y0, x1, y1) pixels to show, kept as a PowerPoint crop so it can be undone."""

    def __init__(self, path=None, caption=None, max_w=None, max_h=None, box=None, aspect=4 / 3, label="그림", align="c"):
        self.path, self.caption, self.max_w, self.max_h, self.box, self.ratio, self.label = path, caption, max_w, max_h, box, aspect, label
        self.align = align

    def draw(self, P, x, y, w):
        box = self.box or (content_box(self.path) if self.path else None)
        ar = P.aspect(self.path, box) or self.ratio
        iw = min(w, self.max_w or w, (self.max_h or 1e9) * ar)
        ih = iw / ar
        crop = P.cover(self.path, box, ar) if box else None
        P.image(self.path, x + (w - iw) / 2 * (self.align == "c"), y, iw, ih, crop=crop, label=self.label)
        if not self.caption:
            return ih
        return ih + 2 + P.text(x, y + ih + 2, w, [runs(self.caption, P.size["caption"], "muted")], align=self.align, name="그림 설명")


class Photos:
    """A row of photos cropped to one aspect. items: (path, caption) or (path, caption, (x0, y0, x1, y1) px box).
    A caption's first line is the label; lines after \n (a credit) are set in grey."""

    def __init__(self, items, aspect=2.0, gap=4):
        self.items, self.ratio, self.gap = items, aspect, gap

    def draw(self, P, x, y, w):
        n = len(self.items)
        cw = (w - self.gap * (n - 1)) / n
        ih, h = cw / self.ratio, 0
        for i, (path, caption, *box) in enumerate(self.items):
            cx = x + i * (cw + self.gap)
            P.image(path, cx, y, cw, ih, crop=P.cover(path, box[0] if box else None, self.ratio), label="사진", name="사진")
            lines = caption.split("\n")
            paras = [runs(lines[0], P.size["caption"], "text")] + [runs(t, P.size["caption"], "muted") for t in lines[1:]]
            h = max(h, ih + 2 + P.text(cx, y + ih + 2, cw, paras, name="사진 설명"))
        return h


class Steps:
    """Numbered process pictures in one row. items: (path, caption) or (path, caption, [notes]); path None = slot.
    widths: relative column widths (equal by default)."""

    def __init__(self, items, start=1, widths=None, aspect=4 / 3, gap=GUTTER, align=True):
        """align: captions share one line under the tallest picture, pictures standing on it; False puts each
        caption right under its own picture, for rows of very different shapes."""
        self.items, self.start, self.widths, self.ratio, self.gap, self.align = items, start, widths or [1] * len(items), aspect, gap, align

    def draw(self, P, x, y, w):
        size, h, cx = P.size["caption"], 0, x
        avail = w - self.gap * (len(self.items) - 1)
        cws = [avail * share / sum(self.widths) for share in self.widths]
        boxes = [content_box(path) if path else None for path, *_ in self.items]
        ihs = [cw / (P.aspect(path, box) or self.ratio) for (path, *_), box, cw in zip(self.items, boxes, cws)]
        for i, ((path, caption, *more), box, cw, ih) in enumerate(zip(self.items, boxes, cws, ihs)):
            no, base = self.start + i, max(ihs) if self.align else ih
            P.image(path, cx, y + base - ih, cw, ih, crop=P.cover(path, box, cw / ih) if box else None, label="단계 그림", name=f"단계 {no}")
            para = runs(f"**{no}**  ", size * 1.15, "accent", True) + runs(caption, size, "text")
            col_h = base + 2.5 + P.text(cx, y + base + 2.5, cw, [para], name=f"단계 {no} 설명")
            if more and more[0]:
                col_h += 3 + Bullets(more[0], "caption").draw(P, cx, y + col_h + 3, cw)
            h = max(h, col_h)
            cx += cw + self.gap
        return h


class Table:
    """rows[0] is the header; mark holds 1-based body rows to set in the accent colour."""

    def __init__(self, rows, mark=(), caption=None):
        self.rows, self.mark, self.caption, self.top = rows, set(mark), caption, True

    def draw(self, P, x, y, w):
        h = P.table(x, y, w, self.rows, self.mark, self.top)
        if self.caption:
            h += 2 + P.text(x, y + h + 2, w, [runs(self.caption, P.size["caption"], "muted")], name="표 설명")
        return h


class Split:
    """Side-by-side stacks of sections. spans: grid units per stack (equal by default); with the page gutter as
    gap the stacks land on the page grid."""

    def __init__(self, *stacks, gap=GUTTER, spans=None):
        self.stacks, self.gap, self.spans = stacks, gap, spans or [1] * len(stacks)

    def draw(self, P, x, y, w):
        n = sum(self.spans)
        unit = (w - self.gap * (n - 1)) / n
        cws = [s * unit + (s - 1) * self.gap for s in self.spans]
        heights = [[P.measure(item.draw, P, 0, 0, cw) for item in stack] for stack, cw in zip(self.stacks, cws)]
        h = max(sum(hs) + SECTION_GAP * (len(hs) - 1) for hs in heights)
        for stack, hs, cw in zip(self.stacks, heights, cws):
            gap, cy = spread(hs, h)[0], y  # the shorter stack spreads so both end together
            for item, ih in zip(stack, hs):
                item.draw(P, x, cy, cw)
                cy += ih + gap
            x += cw + self.gap
        return h


def skeleton():
    """The blank template: each item once, with placeholder text and dashed figure slots."""
    P = Poster()
    P.masthead(title="포스터 제목 첫 줄\n둘째 줄", subtitle="부제 한 줄", authors="발표자1^1^ · 발표자2^2^",
               affil="^1^소속 학과, 학교   ^2^소속 학과, 학교", logo=HERE / "assets/logo.svg", logo_note="학술동아리 **EoN**")
    left, right = P.columns(1, 2)
    left.section("연구 배경", [Photos([(None, "사진 설명"), (None, "사진 설명"), (None, "사진 설명")]),
                              Bullets(["어디에 쓰이는가", "지금 방법의 약점", "이번 연구가 하는 일"])])
    left.section("가설", [Text("검증할 가설 한 문장", "lead", bold=True), Figure(None, "그림 설명", label="가설을 보여 주는 그림"),
                        Bullets(["**조건 A** 예상되는 거동", "**조건 B** 예상되는 거동"])])
    left.section("근거", [Table([["지표", "변화", "조건"], ["지표 1", "A → B", "조건"], ["지표 2", "A → B", "조건"]], caption="출처")])
    right.section("실험 방법", [Heading("1단계", "걸리는 시간"),
                             Steps([(None, "단계 설명"), (None, "단계 설명"), (None, "단계 설명"), (None, "단계 설명")], gap=6),
                             Heading("2단계", "걸리는 시간"),
                             Steps([(None, "단계 설명"), (None, "단계 설명", ["왜 이렇게 하는가"])], start=5, aspect=3 / 2)])
    right.add(Split([Section("변인", [Table([["구분", "변인", "값"], ["독립", "바꾸는 것", "수준"], ["종속", "재는 것", "방법"], ["통제", "고정하는 것", "값"]])]),
                     Section("판정 기준", [Bullets(["첫 관문", "둘째 관문", "마지막 관문"])])],
                    [Section("예측", [Table([["시료", "지표 1", "지표 2"], ["기준", "기준", "기준"], ["핵심 조건", "값", "값"], ["다른 조건", "값", "값"]], mark=[2])]),
                     Section("결론", [Bullets(["요점 1", "요점 2", "한계와 후속 과제"])])]))
    problems = P.save(HERE / "assets/poster-template.pptx")
    (HERE / "assets/poster-template.pdf").unlink()  # the PNG is the preview; a blank PDF is never printed
    return problems


if __name__ == "__main__":
    sys.exit(1 if skeleton() else 0)
