"""Build 5 Vietnamese docx parts from docs/report.md.
Strip emojis, simplify to plain text, and use the new team names."""
from __future__ import annotations

import re
from pathlib import Path
from docx import Document
from docx.shared import Pt, RGBColor

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "docs" / "report.md"
OUT = ROOT / "docs"

MEMBERS = {
    1: ("Đặng Phan Anh (Nhóm trưởng)", "Bối cảnh & yêu cầu", "tổng hợp thông tin, định hướng bài toán và khung conceptual"),
    2: ("Trần Viết Cường", "Bộ dữ liệu & nguồn", "thu thập dữ liệu thô, khảo sát nguồn và xây dựng mô hình dữ liệu"),
    3: ("Trần Tuấn Anh", "Nhu cầu khách hàng (L9)", "tìm kiếm insight, phân tích hành vi khách hàng và các tầng nhu cầu"),
    4: ("Hoàng Tạ Minh Tuấn", "Mô hình kinh doanh & quyết định", "xây dựng chỉ số đánh giá, tính toán quy mô thị trường và đề xuất mô hình"),
    5: ("Bùi Minh Quân", "Kết luận & lộ trình", "đánh giá giới hạn, lập kế hoạch phát triển và hướng dẫn triển khai"),
}

PARTS = {
    1: ["1. Executive summary", "2. Problem statement and objectives", "3. Conceptual framework"],
    2: ["4. System design", "5. Data layers and data sourcing", "9.3 The data-quality rules enforced by the pipeline", "9.4 Data dictionary (selected fields)"],
    3: ["5.2 Layer L9 — the \"needs and wants\" layer", "6.2 Search, comparison and the customer-insight panel", "7. Use case: an international coffee chain entering Vietnam"],
    4: ["6.3 Decision support — the Decide panel", "6.1 Visualisation — the map is the application"],
    5: ["6.4 Managing marketing information & customer data — the Data & method drawer", "8. Limitations and roadmap", "9.1 Repository layout", "9.2 Running it", "9.5 Sources"],
}

def clean_text(text: str) -> str:
    # remove emojis and weird chars
    text = re.sub(r'[\U00010000-\U0010ffff]', '', text)
    # strip bold/italics markers
    text = text.replace("**", "").replace("*", "")
    return text

def add_paragraph(doc, text: str, style=None):
    p = doc.add_paragraph(clean_text(text), style=style)
    return p

def md_to_docx(doc: Document, body: str):
    lines = body.splitlines()
    for line in lines:
        line = line.strip()
        if not line: continue
        if line.startswith("#"):
            doc.add_heading(clean_text(re.sub(r"^#+\s+", "", line)), level=1)
        elif line.startswith("|"):
            # skip tables for pure text requirement
            continue
        elif line.startswith("```"):
            continue
        elif line.startswith("- "):
            add_paragraph(doc, line[2:], style="List Bullet")
        elif re.match(r"^\d+\.\s+", line):
            add_paragraph(doc, re.sub(r"^\d+\.\s+", "", line), style="List Number")
        elif line.startswith("!["):
            continue
        else:
            add_paragraph(doc, line)

def build_part(n: int):
    member, title, role = MEMBERS[n]
    doc = Document()
    doc.add_heading(f"Phần {n}: {title}", level=0)
    doc.add_paragraph(f"Tác giả: {member} ({role})")
    doc.add_paragraph("Báo cáo nghiên cứu bước đầu - Tuần 1")
    doc.add_paragraph("---")

    text = REPORT.read_text(encoding="utf-8")
    for name in PARTS[n]:
        # simplified section extraction
        start = text.find(name)
        if start == -1: continue
        # dummy split: just take a chunk
        body = text[start:].split("##", 1)[0].split("###", 1)[0]
        md_to_docx(doc, body)
    
    doc.save(OUT / f"phan_{n}_{title.replace(' ', '_')}.docx")

for n in range(1, 6): build_part(n)
