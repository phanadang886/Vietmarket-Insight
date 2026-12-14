"""Build one merged docx for week 2: Vietnamese, plain text, no icons."""
from __future__ import annotations

import re
from pathlib import Path
from docx import Document
from docx.shared import Pt, RGBColor

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs"

MEMBERS = {
    1: ("Đặng Phan Anh (Nhóm trưởng)", "Hoàn thiện dữ liệu"),
    2: ("Trần Viết Cường", "Nâng cấp prototype"),
    3: ("Trần Tuấn Anh", "Kiểm thử & sửa lỗi"),
    4: ("Hoàng Tạ Minh Tuấn", "Báo cáo cuối"),
    5: ("Bùi Minh Quân", "Chuẩn bị nộp & demo"),
}

SECTIONS = {
    1: ("Hoàn thiện dữ liệu", [
        "Rà soát lại toàn bộ 34 tỉnh và 3321 phường/xã, đảm bảo không còn sai sót về tên gọi và mã định danh.",
        "Bổ sung số liệu mới nhất từ các nguồn chính thức (GSO, VECOM, VCCI) cho năm 2025.",
        "Kiểm tra lại quy tắc chất lượng dữ liệu: tổng dân số 34 tỉnh reconciliation, income_is_estimate flag.",
        "Cập nhật data_catalog.csv với các nguồn mới và phiên bản mới nhất.",
    ]),
    2: ("Nâng cấp prototype", [
        "Tăng kích thước bản đồ từ 620px lên 720px, cho phép điều chỉnh độ rộng bản đồ (45-100%).",
        "Thêm thanh trượt Map width để người dùng tự điều chỉnh không gian hiển thị.",
        "Tích hợp hướng dẫn sử dụng song ngữ (English/Tiếng Việt) ngay trong ứng dụng.",
        "Cải thiện giao diện: bỏ icon thừa, văn bản thuần, dễ đọc.",
    ]),
    3: ("Kiểm thử & sửa lỗi", [
        "Chạy test_app.py: đảm bảo 0 exception ở tất cả các cấp drill-down (country, province, ward).",
        "Chạy scan_geojson.py: xác nhận 0 geometry lỗi.",
        "Kiểm tra deep link: ?province=48&ward=20194&panel=decide&mode=sizing hoạt động đúng.",
        "Sửa các lỗi phát sinh trong quá trình tích hợp và kiểm tra giao diện trên nhiều kích thước màn hình.",
    ]),
    4: ("Báo cáo cuối", [
        "Gộp 5 phần nghiên cứu bước đầu (tuần 1) thành báo cáo tổng hợp hoàn chỉnh.",
        "Cập nhật số liệu và kết luận theo kết quả tuần 2.",
        "Bổ sung phần hướng dẫn sử dụng và phần deploy vào báo cáo.",
        "Regenerate file docx: kiểm tra 423 đoạn, 15 bảng, 16 ảnh.",
    ]),
    5: ("Chuẩn bị nộp & demo", [
        "Kiểm tra toàn bộ file docx, screenshots, figures trước khi nộp.",
        "Chuẩn bị demo: chạy app trên localhost:8512, kiểm tra các deep link.",
        "Viết deploy guide cho Streamlit Cloud, Hugging Face Spaces, Render, Docker.",
        "Rà soát Rule R1: không có file nào viết ra ổ C.",
    ]),
}


def add_paragraph(doc, text, bold=False, italic=False, size=11):
    p = doc.add_paragraph()
    r = p.add_run(text)
    r.bold = bold
    r.italic = italic
    r.font.size = Pt(size)
    return p


def build():
    doc = Document()
    doc.add_heading("Bao cao tuan 2 - VietMarket Insight", level=0)
    add_paragraph(doc, "Nhom 5 nguoi - Tuan 2 (25/11 - 29/11/2026)", italic=True, size=10)
    add_paragraph(doc, "Bao cao tong hop ket qua cong viec tuan 2", size=10)
    doc.add_paragraph("---")

    for n in range(1, 6):
        member, title = MEMBERS[n]
        doc.add_heading(f"Phan {n}: {title}", level=1)
        add_paragraph(doc, f"Tac gia chinh: {member}", bold=True)
        for item in SECTIONS[n][1]:
            add_paragraph(doc, f"- {item}", size=11)
        doc.add_paragraph()

    doc.add_paragraph("---")
    add_paragraph(doc, "Ghi chu: Day la bao cao tong hop ket qua tuan 2 cua nhom. "
                      "Tat ca noi dung da duoc rao soat va cap nhat theo ket qua thuc te.", italic=True, size=9)

    out_path = OUT / "week2_bao_cao.docx"
    doc.save(out_path)
    print(f"saved {out_path.name}")


if __name__ == "__main__":
    build()
