"""Convert docs/report.md into a formatted Word document (docs/VietMarket_Insight_Report.docx).

Handles headings, paragraphs, lists, tables, images, fenced code blocks, block quotes
and inline **bold** / *italic* / `code` formatting. No pandoc dependency.
"""
from __future__ import annotations

import pathlib
import re

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

ROOT = pathlib.Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
MD = DOCS / "report.md"
OUT = DOCS / "VietMarket_Insight_Report.docx"

ACCENT = RGBColor(0x0F, 0x4C, 0x81)
CODE_BG = "F3F4F6"


def shade(cell, hexcolor: str) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hexcolor)
    tc_pr.append(shd)


def set_cell_bg(cell, hexcolor: str) -> None:
    shade(cell, hexcolor)


def add_inline(paragraph, text: str, base_size: float = 10.5) -> None:
    """Render inline markdown (**bold**, *italic*, `code`, [links](url)) as runs."""
    # strip markdown link syntax -> "label" (anchor links) or "label (url)"
    text = re.sub(r"\[([^\]]+)\]\((#[^)]*)\)", r"\1", text)
    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r"\1 (\2)", text)
    pattern = re.compile(r"(\*\*.+?\*\*|`.+?`|\*[^*]+?\*)")
    pos = 0
    for m in pattern.finditer(text):
        if m.start() > pos:
            paragraph.add_run(text[pos:m.start()])
        token = m.group(0)
        if token.startswith("**"):
            r = paragraph.add_run(token[2:-2]); r.bold = True
        elif token.startswith("`"):
            r = paragraph.add_run(token[1:-1])
            r.font.name = "Consolas"
            r.font.size = Pt(base_size - 0.5)
            r.font.color.rgb = RGBColor(0xB0, 0x2A, 0x37)
        else:
            r = paragraph.add_run(token[1:-1]); r.italic = True
        pos = m.end()
    if pos < len(text):
        paragraph.add_run(text[pos:])
    for r in paragraph.runs:
        if r.font.size is None:
            r.font.size = Pt(base_size)


def add_code_block(doc, lines: list[str]) -> None:
    for line in lines:
        p = doc.add_paragraph()
        pf = p.paragraph_format
        pf.left_indent = Inches(0.2)
        pf.space_after = Pt(0)
        pf.space_before = Pt(0)
        r = p.add_run(line if line else " ")
        r.font.name = "Consolas"
        r.font.size = Pt(8.5)
        pPr = p._p.get_or_add_pPr()
        shd = OxmlElement("w:shd")
        shd.set(qn("w:val"), "clear")
        shd.set(qn("w:fill"), CODE_BG)
        pPr.append(shd)
    doc.add_paragraph().paragraph_format.space_after = Pt(4)


def split_row(line: str) -> list[str]:
    return [c.strip() for c in line.strip().strip("|").split("|")]


def add_table(doc, rows: list[list[str]]) -> None:
    if not rows:
        return
    ncols = max(len(r) for r in rows)
    table = doc.add_table(rows=len(rows), cols=ncols)
    table.style = "Table Grid"
    table.autofit = True
    for i, row in enumerate(rows):
        for j in range(ncols):
            cell = table.cell(i, j)
            cell.text = ""
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(2)
            p.paragraph_format.space_before = Pt(2)
            txt = row[j] if j < len(row) else ""
            add_inline(p, txt, base_size=9)
            if i == 0:
                for r in p.runs:
                    r.bold = True
                    r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
                set_cell_bg(cell, "1B7FA8")
            elif i % 2 == 0:
                set_cell_bg(cell, "F6F8FB")
    doc.add_paragraph().paragraph_format.space_after = Pt(6)


def main() -> None:
    text = MD.read_text(encoding="utf-8")
    lines = text.split("\n")

    doc = Document()
    # page + base style
    for section in doc.sections:
        section.left_margin = Inches(0.8)
        section.right_margin = Inches(0.8)
        section.top_margin = Inches(0.8)
        section.bottom_margin = Inches(0.8)
    style = doc.styles["Normal"]
    style.font.name = "Calibri"
    style.font.size = Pt(10.5)

    i = 0
    n = len(lines)
    while i < n:
        line = lines[i]
        stripped = line.strip()

        # fenced code
        if stripped.startswith("```"):
            i += 1
            code: list[str] = []
            while i < n and not lines[i].strip().startswith("```"):
                code.append(lines[i])
                i += 1
            i += 1
            add_code_block(doc, code)
            continue

        # table
        if stripped.startswith("|") and i + 1 < n and set(lines[i + 1].strip()) <= set("|-: "):
            rows = [split_row(line)]
            i += 2
            while i < n and lines[i].strip().startswith("|"):
                rows.append(split_row(lines[i]))
                i += 1
            add_table(doc, rows)
            continue

        # image
        m = re.match(r"^!\[(.*?)\]\((.*?)\)$", stripped)
        if m:
            alt, rel = m.group(1), m.group(2)
            img = (DOCS / rel).resolve()
            if img.exists():
                p = doc.add_paragraph()
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p.add_run().add_picture(str(img), width=Inches(6.4))
                cap = doc.add_paragraph()
                cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
                r = cap.add_run(alt)
                r.italic = True
                r.font.size = Pt(8.5)
                r.font.color.rgb = RGBColor(0x66, 0x70, 0x85)
            else:
                doc.add_paragraph(f"[missing image: {rel}]")
            i += 1
            continue

        # heading
        m = re.match(r"^(#{1,6})\s+(.*)$", stripped)
        if m:
            level = len(m.group(1))
            content = m.group(2)
            if level == 1:
                p = doc.add_heading("", level=0)
                r = p.add_run(content)
                r.font.size = Pt(22)
                r.font.color.rgb = ACCENT
            else:
                h = doc.add_heading("", level=min(level - 1, 4))
                r = h.add_run(content)
                r.font.color.rgb = ACCENT
                if level == 2:
                    r.font.size = Pt(15)
            i += 1
            continue

        # horizontal rule
        if re.match(r"^-{3,}$", stripped):
            p = doc.add_paragraph()
            pPr = p._p.get_or_add_pPr()
            pbdr = OxmlElement("w:pBdr")
            bottom = OxmlElement("w:bottom")
            bottom.set(qn("w:val"), "single")
            bottom.set(qn("w:sz"), "6")
            bottom.set(qn("w:color"), "D0D5DD")
            pbdr.append(bottom)
            pPr.append(pbdr)
            i += 1
            continue

        # block quote
        if stripped.startswith(">"):
            body = stripped.lstrip(">").strip()
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Inches(0.3)
            r = p.add_run(body)
            r.italic = True
            r.font.size = Pt(10)
            r.font.color.rgb = RGBColor(0x34, 0x40, 0x54)
            i += 1
            continue

        # bullet list
        m = re.match(r"^[-*]\s+(.*)$", stripped)
        if m:
            p = doc.add_paragraph(style="List Bullet")
            p.paragraph_format.space_after = Pt(2)
            add_inline(p, m.group(1))
            i += 1
            continue

        # numbered list
        m = re.match(r"^\d+\.\s+(.*)$", stripped)
        if m:
            p = doc.add_paragraph(style="List Number")
            p.paragraph_format.space_after = Pt(2)
            add_inline(p, m.group(1))
            i += 1
            continue

        # blank
        if not stripped:
            i += 1
            continue

        # paragraph
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(6)
        add_inline(p, stripped)

        # soft line continuation
        i += 1

    doc.save(OUT)
    print(f"wrote {OUT} ({OUT.stat().st_size/1024:,.0f} KB)")


if __name__ == "__main__":
    main()
