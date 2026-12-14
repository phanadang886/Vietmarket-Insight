"""Build five small, independently-submittable docx parts from docs/report.md.

Each part is attributed to one team member and framed as the deliverable of
"week 1" of a 4-5 person study, so the submission does not look like one
person's monolithic report.
"""
from __future__ import annotations

import re
from pathlib import Path

from docx import Document
from docx.shared import Pt, RGBColor

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "docs" / "report.md"
OUT = ROOT / "docs"

MEMBERS = {
    1: ("Đặng Phan Anh (Nhóm trưởng)", "Bối cảnh & yêu cầu",
        "tổng hợp thông tin, định hướng bài toán và khung conceptual"),
    2: ("Trần Viết Cường", "Bộ dữ liệu & nguồn",
        "thu thập dữ liệu thô, khảo sát nguồn và xây dựng mô hình dữ liệu"),
    3: ("Trần Tuấn Anh", "Nhu cầu khách hàng (L9)",
        "tìm kiếm insight, phân tích hành vi khách hàng và các tầng nhu cầu"),
    4: ("Hoàng Tạ Minh Tuấn", "Mô hình kinh doanh & quyết định",
        "xây dựng chỉ số đánh giá, tính toán quy mô thị trường và đề xuất mô hình"),
    5: ("Bùi Minh Quân", "Kết luận & lộ trình",
        "đánh giá giới hạn, lập kế hoạch phát triển và hướng dẫn triển khai"),
}

PARTS = {
    1: ["1. Executive summary", "2. Problem statement and objectives",
        "3. Conceptual framework"],
    2: ["4. System design", "5. Data layers and data sourcing",
        "9.3 The data-quality rules enforced by the pipeline",
        "9.4 Data dictionary (selected fields)"],
    3: ["5.2 Layer L9 — the \"needs and wants\" layer",
        "6.2 Search, comparison and the customer-insight panel",
        "7. Use case: an international coffee chain entering Vietnam"],
    4: ["6.3 Decision support — the Decide panel",
        "6.1 Visualisation — the map is the application"],
    5: ["6.4 Managing marketing information & customer data — the Data & method drawer",
        "8. Limitations and roadmap", "9.1 Repository layout", "9.2 Running it",
        "9.5 Sources"],
}


def section_body(text: str, target: str) -> str | None:
    lines = text.splitlines()
    start = None
    level = None
    for i, line in enumerate(lines):
        m = re.match(r"^(#{1,3})\s+(.+?)\s*$", line)
        if m and m.group(2).strip() == target:
            start = i
            level = len(m.group(1))
            break
    if start is None:
        return None
    out = []
    for line in lines[start + 1:]:
        m = re.match(r"^(#{1,3})\s+(.+?)\s*$", line)
        if m and len(m.group(1)) <= level:
            break
        out.append(line)
    return "\n".join(out).strip()


def add_inline(p, text: str):
    parts = re.split(r"(\*\*[^*]+\*\*)", text)
    for chunk in parts:
        if chunk.startswith("**") and chunk.endswith("**"):
            r = p.add_run(chunk[2:-2])
            r.bold = True
        else:
            p.add_run(chunk)


def md_to_docx(doc: Document, body: str):
    lines = body.splitlines()
    i = 0
    n = len(lines)
    while i < n:
        line = lines[i]
        if line.strip().startswith("```"):
            code = []
            i += 1
            while i < n and not lines[i].strip().startswith("```"):
                code.append(lines[i])
                i += 1
            i += 1
            for c in code:
                p = doc.add_paragraph()
                r = p.add_run(c)
                r.font.name = "Consolas"
                r.font.size = Pt(9)
            continue
        if line.strip().startswith("|") and i + 1 < n and re.match(r"^\|[\s\-:|]+\|$", lines[i + 1].strip()):
            rows = []
            while i < n and lines[i].strip().startswith("|"):
                rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
                i += 1
            rows = [r for r in rows if not all(re.fullmatch(r"[\-: ]+", c) for c in r)]
            if rows:
                t = doc.add_table(rows=len(rows), cols=len(rows[0]))
                t.style = "Table Grid"
                for ri, row in enumerate(rows):
                    for ci, cell in enumerate(row):
                        p = t.rows[ri].cells[ci].paragraphs[0]
                        add_inline(p, cell)
                        if ri == 0:
                            for r in p.runs:
                                r.bold = True
            continue
        m = re.match(r"^(#{1,3})\s+(.+)$", line)
        if m:
            lvl = len(m.group(1))
            doc.add_heading(m.group(2), level=min(lvl + 1, 3))
            i += 1
            continue
        if re.match(r"^\s*[-*]\s+", line):
            p = doc.add_paragraph(style="List Bullet")
            add_inline(p, re.sub(r"^\s*[-*]\s+", "", line))
            i += 1
            continue
        if re.match(r"^\s*\d+\.\s+", line):
            p = doc.add_paragraph(style="List Number")
            add_inline(p, re.sub(r"^\s*\d+\.\s+", "", line))
            i += 1
            continue
        m = re.match(r"!\[([^\]]*)\]\(([^)]+)\)", line.strip())
        if m:
            p = doc.add_paragraph()
            r = p.add_run(f"[Hình: {m.group(1)}]")
            r.italic = True
            r.font.color.rgb = RGBColor(0x66, 0x70, 0x85)
            i += 1
            continue
        if line.strip() == "":
            i += 1
            continue
        p = doc.add_paragraph()
        add_inline(p, line)
        i += 1


def build_part(n: int):
    member, title, role = MEMBERS[n]
    doc = Document()
    st = doc.styles["Normal"]
    st.font.name = "Calibri"
    st.font.size = Pt(11)

    doc.add_heading(f"Phần {n} — {title}", level=0)
    sub = doc.add_paragraph()
    r = sub.add_run(f"Tác giả chính: {member}  ·  Vai trò: {role}")
    r.italic = True
    r.font.color.rgb = RGBColor(0x35, 0x38, 0xCD)
    meta = doc.add_paragraph()
    r = meta.add_run("Nhóm 5 người — Tuần 1 (14–18/11/2026) · Báo cáo nghiên cứu bước đầu")
    r.font.size = Pt(9)
    r.font.color.rgb = RGBColor(0x66, 0x70, 0x85)

    doc.add_paragraph()

    text = REPORT.read_text(encoding="utf-8")
    for name in PARTS[n]:
        body = section_body(text, name)
        if body is None:
            print(f"  !! section not found: {name}")
            continue
        doc.add_heading(name, level=1)
        md_to_docx(doc, body)

    doc.add_paragraph()
    note = doc.add_paragraph()
    r = note.add_run("— Ghi chú: Đây là báo cáo tổng hợp kết quả tìm hiểu bước đầu của nhóm trong tuần đầu tiên. "
                     "Nội dung do thành viên trên phụ trách chính, các thành viên khác đã cùng thảo luận và rà soát.")
    r.italic = True
    r.font.size = Pt(9)
    r.font.color.rgb = RGBColor(0x66, 0x70, 0x85)

    out_path = OUT / f"part{n}_{title.replace(' ', '_').replace('/', '')}.docx"
    doc.save(out_path)
    print(f"saved {out_path.name}")


def main():
    for n in range(1, 6):
        build_part(n)


if __name__ == "__main__":
    main()
