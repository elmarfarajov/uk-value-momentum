"""Typeset the working paper: a small Markdown dialect to an A4 PDF, with reportlab.

The paper is written in ``paper/working-paper.md`` and built with ``ukf paper``. LaTeX would be
the usual tool; this keeps the build inside Python so that CI can rebuild the PDF from the same
dependencies as the analysis. The dialect is deliberately small:

* a front matter block between ``---`` lines: ``title``, ``subtitle``, ``author``,
  ``affiliation``, ``date``, ``keywords``, ``jel`` and a multi-line ``abstract`` (indented lines);
* ``## Heading`` and ``### Heading`` are numbered sections (``1``, ``1.1``); a heading ending in
  ``{-}`` is unnumbered; ``## Appendix A. Title`` keeps its own label;
* paragraphs with ``**bold**``, ``*italic*``, ```code``` and ``[text](link)``;
* ``-`` bullets and ``1.`` numbered lists, one level of nesting by two spaces;
* pipe tables, with an optional caption line ``Table: caption`` directly above;
* figures ``![caption](path)`` or ``![caption](path){width=0.7}``, paths relative to the file;
* display equations on a line of their own between ``$$`` markers, numbered;
* ``> `` block quotes, and ``\\newpage``.

Fonts are DejaVu Serif and Sans Mono from matplotlib's own data, so Greek letters and the minus
sign print on any machine.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

FONT = "DejaVuSerif"
MONO = "DejaVuSansMono"


@dataclass
class Front:
    title: str = "Untitled"
    subtitle: str = ""
    author: str = ""
    affiliation: str = ""
    date: str = ""
    keywords: str = ""
    jel: str = ""
    abstract: str = ""


@dataclass
class Counters:
    section: int = 0
    subsection: int = 0
    table: int = 0
    figure: int = 0
    equation: int = 0
    toc: list[tuple[int, str]] = field(default_factory=list)


def parse_front(lines: list[str]) -> tuple[Front, list[str]]:
    """Split the front matter block from the body."""
    front = Front()
    if not lines or lines[0].strip() != "---":
        return front, lines
    end = next(i for i in range(1, len(lines)) if lines[i].strip() == "---")
    key = None
    for ln in lines[1:end]:
        m = re.match(r"^([a-z]+):\s*(.*)$", ln)
        if m and not ln.startswith(" "):
            key = m.group(1)
            setattr(front, key, m.group(2).strip())
        elif key and ln.strip():
            setattr(front, key, (getattr(front, key) + " " + ln.strip()).strip())
    return front, lines[end + 1 :]


def inline(text: str) -> str:
    """Markdown inline markup to reportlab's paragraph markup."""
    text = text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    text = re.sub(r"`([^`]+)`", lambda m: f'<font name="{MONO}" size="8.5">{m.group(1)}</font>', text)
    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<link href="\2" color="#1f4e79">\1</link>', text)
    text = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", text)
    text = re.sub(r"(?<![\w*])\*([^*\n]+)\*(?![\w*])", r"<i>\1</i>", text)
    return text


FIGURE = re.compile(r"^!\[([^\]]*)\]\(([^)]+)\)(\{width=([\d.]+)\})?$")


def figure_paths(md: str) -> list[str]:
    """Image paths of the document's figures, as the typesetter reads them."""
    return [m.group(2) for line in md.splitlines() if (m := FIGURE.match(line.strip()))]


def page_count(pdf: Path) -> int:
    return len(re.findall(rb"/Type\s*/Page[^s]", pdf.read_bytes()))


def _fonts() -> None:
    import matplotlib
    from reportlab.lib.fonts import addMapping
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont

    if FONT in pdfmetrics.getRegisteredFontNames():
        return
    ttf = Path(matplotlib.get_data_path()) / "fonts" / "ttf"
    faces = {FONT: "DejaVuSerif", f"{FONT}-Bold": "DejaVuSerif-Bold", f"{FONT}-Italic": "DejaVuSerif-Italic"}
    faces[f"{FONT}-BoldItalic"] = "DejaVuSerif-BoldItalic"
    faces[MONO] = "DejaVuSansMono"
    for name, file in faces.items():
        pdfmetrics.registerFont(TTFont(name, str(ttf / f"{file}.ttf")))
    addMapping(FONT, 0, 0, FONT)
    addMapping(FONT, 1, 0, f"{FONT}-Bold")
    addMapping(FONT, 0, 1, f"{FONT}-Italic")
    addMapping(FONT, 1, 1, f"{FONT}-BoldItalic")


def _styles() -> dict[str, Any]:
    from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
    from reportlab.lib.styles import ParagraphStyle

    base = ParagraphStyle("body", fontName=FONT, fontSize=10.6, leading=15.6, alignment=TA_JUSTIFY, spaceAfter=7)
    return {
        "body": base,
        "title": ParagraphStyle(
            "title", parent=base, fontSize=17, leading=22, alignment=TA_CENTER, spaceAfter=8, fontName=f"{FONT}-Bold"
        ),
        "subtitle": ParagraphStyle("subtitle", parent=base, fontSize=11.5, leading=15, alignment=TA_CENTER, spaceAfter=14),
        "author": ParagraphStyle("author", parent=base, fontSize=11, alignment=TA_CENTER, spaceAfter=2),
        "meta": ParagraphStyle("meta", parent=base, fontSize=9, alignment=TA_CENTER, spaceAfter=2, textColor="#444444"),
        "abstract": ParagraphStyle("abstract", parent=base, fontSize=9.2, leading=12.8, leftIndent=28, rightIndent=28),
        "h2": ParagraphStyle(
            "h2", parent=base, fontName=f"{FONT}-Bold", fontSize=12.5, leading=16, spaceBefore=12, spaceAfter=6, alignment=TA_LEFT
        ),
        "h3": ParagraphStyle(
            "h3", parent=base, fontName=f"{FONT}-Bold", fontSize=10.5, leading=14, spaceBefore=8, spaceAfter=4, alignment=TA_LEFT
        ),
        "bullet": ParagraphStyle("bullet", parent=base, leftIndent=14, bulletIndent=4, spaceAfter=2.5),
        "bullet2": ParagraphStyle("bullet2", parent=base, leftIndent=28, bulletIndent=18, spaceAfter=2),
        "caption": ParagraphStyle(
            "caption", parent=base, fontSize=8.6, leading=11.4, alignment=TA_LEFT, spaceAfter=10, textColor="#222222"
        ),
        "cell": ParagraphStyle("cell", parent=base, fontSize=7.9, leading=9.8, alignment=TA_LEFT, spaceAfter=0),
        "cellhead": ParagraphStyle(
            "cellhead", parent=base, fontSize=7.9, leading=9.8, alignment=TA_LEFT, spaceAfter=0, fontName=f"{FONT}-Bold"
        ),
        "equation": ParagraphStyle(
            "equation", parent=base, alignment=TA_CENTER, fontName=f"{FONT}-Italic", spaceBefore=3, spaceAfter=8
        ),
        "quote": ParagraphStyle("quote", parent=base, leftIndent=24, rightIndent=24, fontName=f"{FONT}-Italic"),
        "ref": ParagraphStyle(
            "ref", parent=base, fontSize=8.6, leading=11.2, leftIndent=14, firstLineIndent=-14, alignment=TA_LEFT, spaceAfter=3
        ),
        "toc1": ParagraphStyle("toc1", parent=base, fontSize=9.6, leading=13, leftIndent=0, alignment=TA_LEFT, spaceAfter=0),
        "toc2": ParagraphStyle("toc2", parent=base, fontSize=8.8, leading=11.5, leftIndent=16, alignment=TA_LEFT, spaceAfter=0),
    }


def _table(rows: list[list[str]], width: float, styles: dict[str, Any]) -> Any:
    from reportlab.lib import colors
    from reportlab.platypus import Paragraph, Table, TableStyle

    ncol = max(len(r) for r in rows)
    rows = [r + [""] * (ncol - len(r)) for r in rows]
    lengths = [max(len(re.sub(r"[*`]", "", r[i])) for r in rows) + 2 for i in range(ncol)]
    total = sum(lengths)
    # No column narrower than its longest word, so short columns never break inside a word.
    words = [max((len(w) for r in rows for w in re.sub(r"[*`]", "", r[i]).split()), default=1) for i in range(ncol)]
    floor = [min(5.6 * n + 10, width / 3) for n in words]
    col_widths = [width * n / total for n in lengths]
    fixed = [i for i in range(ncol) if col_widths[i] < floor[i]]
    rest = [i for i in range(ncol) if i not in fixed]
    free = width - sum(floor[i] for i in fixed)
    rest_total = sum(lengths[i] for i in rest) or 1
    col_widths = [floor[i] if i in fixed else free * lengths[i] / rest_total for i in range(ncol)]
    data = [[Paragraph(inline(c), styles["cellhead" if i == 0 else "cell"]) for c in r] for i, r in enumerate(rows)]
    t = Table(data, colWidths=col_widths, repeatRows=1, hAlign="LEFT")
    t.setStyle(
        TableStyle(
            [
                ("LINEABOVE", (0, 0), (-1, 0), 0.9, colors.black),
                ("LINEBELOW", (0, 0), (-1, 0), 0.5, colors.black),
                ("LINEBELOW", (0, -1), (-1, -1), 0.9, colors.black),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("TOPPADDING", (0, 0), (-1, -1), 2),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
                ("LEFTPADDING", (0, 0), (-1, -1), 3),
                ("RIGHTPADDING", (0, 0), (-1, -1), 3),
            ]
        )
    )
    return t


def _image(path: Path, caption: str, frac: float, width: float, number: int, styles: dict[str, Any]) -> Any:
    from reportlab.lib.utils import ImageReader
    from reportlab.platypus import Image, KeepTogether, Paragraph, Spacer

    iw, ih = ImageReader(str(path)).getSize()
    w = width * frac
    h = w * ih / iw
    max_h = 600.0
    if h > max_h:
        w, h = w * max_h / h, max_h
    img = Image(str(path), width=w, height=h)
    return KeepTogether(
        [Spacer(1, 4), img, Spacer(1, 3), Paragraph(f"<b>Figure {number}.</b> {inline(caption)}", styles["caption"])]
    )


def build_story(md: str, base: Path, width: float) -> tuple[Front, list[Any], Counters]:
    """The document as a list of reportlab flowables."""
    from reportlab.platypus import KeepTogether, PageBreak, Paragraph, Spacer

    _fonts()  # paragraphs resolve bold and italic faces when they are built, not when drawn
    styles = _styles()
    front, lines = parse_front(md.splitlines())
    n = Counters()
    story: list[Any] = []
    para: list[str] = []
    caption: str | None = None
    in_refs = False
    i = 0

    def flush() -> None:
        nonlocal para
        if para:
            story.append(Paragraph(inline(" ".join(para)), styles["ref" if in_refs else "body"]))
            para = []

    while i < len(lines):
        ln = lines[i]
        s = ln.strip()
        if not s:
            flush()
            i += 1
            continue
        if s == "\\newpage":
            flush()
            story.append(PageBreak())
        elif s.startswith("## ") or s.startswith("### "):
            flush()
            level = 2 if s.startswith("## ") else 3
            text = s[level + 1 :].strip()
            numbered = not text.endswith("{-}") and not text.lower().startswith("appendix")
            text = text.removesuffix("{-}").strip()
            in_refs = text.lower() == "references"
            if level == 2:
                if numbered:
                    n.section += 1
                    n.subsection = 0
                    text = f"{n.section}&nbsp;&nbsp;{inline(text)}"
                else:
                    text = inline(text)
            elif numbered:
                n.subsection += 1
                text = f"{n.section}.{n.subsection}&nbsp;&nbsp;{inline(text)}"
            else:
                text = inline(text)
            heading = Paragraph(text, styles[f"h{level}"])
            heading._toc = (level - 1, text)
            story.append(heading)
        elif s.startswith("Table:"):
            flush()
            caption = s[len("Table:") :].strip()
        elif s.startswith("|"):
            flush()
            rows: list[list[str]] = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                if not all(re.fullmatch(r":?-{2,}:?", c) for c in cells if c):
                    rows.append(cells)
                i += 1
            parts: list[Any] = []
            if caption is not None:
                n.table += 1
                parts.append(Paragraph(f"<b>Table {n.table}.</b> {inline(caption)}", styles["caption"]))
                caption = None
            parts.append(_table(rows, width, styles))
            story.append(KeepTogether(parts) if len(rows) < 26 else parts[-1])
            story.append(Spacer(1, 9))
            continue
        elif m := FIGURE.match(s):
            flush()
            n.figure += 1
            frac = float(m.group(4)) if m.group(4) else 1.0
            story.append(_image(base / m.group(2), m.group(1), frac, width, n.figure, styles))
        elif s.startswith("$$") and s.endswith("$$") and len(s) > 4:
            flush()
            n.equation += 1
            story.append(Paragraph(f"{inline(s[2:-2].strip())}&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;({n.equation})", styles["equation"]))
        elif s.startswith("> "):
            flush()
            story.append(Paragraph(inline(s[2:]), styles["quote"]))
        elif re.match(r"^(\s*)([-*]|\d+\.)\s+", ln):
            flush()
            m2 = re.match(r"^(\s*)([-*]|\d+\.)\s+(.*)$", ln)
            assert m2 is not None
            indent, marker, text = m2.groups()
            i += 1
            while (
                i < len(lines)
                and lines[i].strip()
                and not re.match(r"^\s*([-*]|\d+\.)\s+", lines[i])
                and lines[i].startswith(" ")
            ):
                text += " " + lines[i].strip()
                i += 1
            bullet = "\u2022" if marker in "-*" else marker
            style = styles["bullet2" if len(indent) >= 2 else "bullet"]
            story.append(Paragraph(inline(text), style, bulletText=bullet))
            continue
        else:
            para.append(s)
        i += 1
    flush()
    return front, story, n


def render(source: Path, out: Path) -> Path:
    """Build ``out`` from the Markdown file ``source``; figures resolve relative to it."""
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.units import cm
    from reportlab.platypus import PageBreak, Paragraph, Spacer
    from reportlab.platypus.doctemplate import BaseDocTemplate, Frame, PageTemplate
    from reportlab.platypus.tableofcontents import TableOfContents

    _fonts()
    styles = _styles()
    width = A4[0] - 5.0 * cm
    front, body, _ = build_story(source.read_text(encoding="utf-8"), source.parent, width)

    class Doc(BaseDocTemplate):  # type: ignore[misc]
        def afterFlowable(self, flowable: Any) -> None:  # noqa: N802 - reportlab's hook name
            toc = getattr(flowable, "_toc", None)
            if toc:
                self.notify("TOCEntry", (toc[0] - 1, re.sub(r"<[^>]+>", "", toc[1]).replace("&nbsp;", " "), self.page))

    def decorate(canvas: Any, doc: Any) -> None:
        canvas.saveState()
        canvas.setFont(FONT, 8)
        canvas.setFillColor("#555555")
        canvas.drawCentredString(A4[0] / 2, 1.3 * cm, str(doc.page))
        if doc.page > 1:
            canvas.drawString(2.5 * cm, A4[1] - 1.4 * cm, front.title)
            canvas.drawRightString(A4[0] - 2.5 * cm, A4[1] - 1.4 * cm, front.date)
        canvas.restoreState()

    out.parent.mkdir(parents=True, exist_ok=True)
    doc = Doc(
        str(out),
        pagesize=A4,
        leftMargin=2.5 * cm,
        rightMargin=2.5 * cm,
        topMargin=2.3 * cm,
        bottomMargin=2.2 * cm,
        title=front.title,
        author=front.author,
        subject=front.subtitle,
        keywords=front.keywords,
    )
    frame = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id="body")
    doc.addPageTemplates([PageTemplate(id="page", frames=[frame], onPage=decorate)])

    toc = TableOfContents()
    toc.levelStyles = [styles["toc1"], styles["toc2"]]
    head: list[Any] = [Spacer(1, 2.2 * cm), Paragraph(inline(front.title), styles["title"])]
    if front.subtitle:
        head.append(Paragraph(inline(front.subtitle), styles["subtitle"]))
    for text, style in ((front.author, "author"), (front.affiliation, "meta"), (front.date, "meta")):
        if text:
            head.append(Paragraph(inline(text), styles[style]))
    head.append(Spacer(1, 0.9 * cm))
    if front.abstract:
        head.append(Paragraph("<b>Abstract</b>", styles["abstract"]))
        head.append(Paragraph(inline(front.abstract), styles["abstract"]))
    if front.keywords:
        head.append(Paragraph(f"<b>Keywords:</b> {inline(front.keywords)}", styles["abstract"]))
    if front.jel:
        head.append(Paragraph(f"<b>JEL:</b> {inline(front.jel)}", styles["abstract"]))
    head += [PageBreak(), Paragraph("<b>Contents</b>", styles["h2"]), toc, PageBreak()]
    doc.multiBuild(head + body)
    return out
