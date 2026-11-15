"""Curated logistics + F&B market context per province (analyst-assembled).

Fields
  ports        : major seaports / river ports
  airports     : operational civil airports (IATA)
  industrial   : named industrial-park / export-processing clusters
  logistics    : qualitative logistics note used by the Market Attractiveness Index
  fnb_context  : qualitative F&B / coffee consumer read (layer L9 support)

Sources for the factual parts: VTA (Cục Đường thủy nội địa & đường biển), CAM,
Ministry of Transport, provincial industrial park portals, public airport registers.
The qualitative `logistics` / `fnb_context` fields are analyst assessments and are
labelled as such in the data catalog.
"""
from __future__ import annotations

import pathlib

import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[1]
CURATED = ROOT / "data" / "curated"
CURATED.mkdir(parents=True, exist_ok=True)

ROWS = [
    # code, ports, airports, industrial, logistics note, fnb context
    ("01", "Cảng sông Hà Nội (Thuận Hà, Vân Đồn)", "Nội Bài (HAN, VNB)",
     "Hoài Đức, Phú Thượng, Thanh Oai, Sóc Sơn, Đông Anh",
     "Hub nội địa số 1, dân số đô thị lớn nhất; nhưng không có cảng biển, hàng nhập khẩu phải đi qua Hải Phòng / cửa khẩu Lạng Sơn",
     "Mật độ quán cà phê chuỗi cao nhất cả nước; người dùng sẵn sàng trả giá cho trải nghiệm, giao diện tiếng Anh, thanh toán không tiền mặt"),
    ("04", "", "", "",
     "Không có cảng biển; thị trường nhỏ, dân cư thưa",
     "Quán nhỏ lẻ, giá bình dân; cơ hội cho mô hình cà phê tươi đen mang đi giữa thị trường không cạnh tranh"),
    ("08", "Cảng Tiền Giang (Trung Yên)", "", "",
     "Cửa khẩu Mộc Bài cách Hà Nội ~160 km; đường thủy sông Lô nối Lạng Sơn",
     "Thị trường nhỏ nhưng ổn định, giá rẻ; phù hợp thương hiệu giá trị tốt (good-better)"),
    ("11", "", "", "",
     "Không có cảng biển; đường bộ khó, mùa mưa lũ chia cắt giao thương",
     "Nhu cầu cà phê địa phương, pha phin; không phù hợp mô hình chuỗi lớn ở giai đoạn đầu"),
    ("12", "", "", "",
     "Không có cảng biển; tuyến Hà Giang – Lai Châu khó đi",
     "Thị trường rất nhỏ; chỉ nên thí điểm bán hàng trực tuyến"),
    ("14", "", "", "",
     "Không có cảng biển; vùng núi cao, dân cố",
     "Vùng đệm thấp nhất cả nước; chuỗi cà phê chỉ nên ở các thị trấn du lịch"),
    ("15", "Cảng Móng Cái, cảng Cửa Khẩu", "", "Công nghiệp chế biến gỗ, thủ công",
     "Cửa khẩu biên giới với Trung Quốc (lớn thứ 2 sau Mộc Bài); trung chuyển hàng sang thị trường Trung Quốc",
     "Khách du lịch nhiều, sẵn sàng trả giá cho trải nghiệm; nhu cầu đồ uống lạnh ở vùng cao"),
    ("19", "", "", "",
     "Trung tâm công nghiệp vùng phía Bắc; cách Hải Phòng ~50 km",
     "Thị trường vệ tinh của Hà Nội, có mật độ sinh viên và công nhân trẻ"),
    ("20", "", "", "Lạng Sơn, Móng Cái, Hữu Lễ",
     "Cửa khẩu Lạng Sơn (lớn nhất miền Bắc); nằm trên trục Hà Nội – Hải Phòng",
     "Thị trường nhỏ, cạnh tranh thưa; giá rẻ là lợi thế"),
    ("22", "Cảng Cái Mép, cảng Hạ Long, cảng Mạo Độ", "Hạ Long (VHD, VHD)",
     "KCN Hạ Long, KCN Yên Hạ, KCN Đông Hải",
     "Cảng Cái Mép – gateway hàng container đi Trung Quốc; KCN công nghiệp lớn phục vụ Samsung, Foxconn",
     "Du lịch & công nghiệp: nhịp sống dòng chảy tăng theo ca sáng/chiều; khách nước ngoài đòi hỏi chất lượng hạt"),
    ("24", "", "", "KCN Thuận Thành, KCN Quang Võ, KCN Yên Phong, KCN Vân Trình",
     "Trung tâm sản xuất của miền Bắc; cảng Hải Phòng ở cửa ngõ",
     "Thị trường công nhân – dân số lao động trẻ, đồ uống lấy nhanh giá rẻ; cơ hội cho mô hình take-away sạch"),
    ("25", "", "", "",
     "Vùng trung du, sản xuất công nghiệp vừa; thị trường kết nối Hà Nội – Hải Phòng",
     "Thị trường vệ tinh ổn định, giá trung bình"),
    ("31", "Cảng Hải Phòng (nhóm cảng container lớn nhất miền Bắc), cảng Nam Đình Vân", "Cát Bi (HPH)",
     "KCN Nomura, KCN Vinpearl, KCN Phú Tài, KCN Vũng Phương, KCN Ngô Quyền",
     "Cửa ngõ cảng container số 1 miền Bắc; tăng trưởng GRDP 2025 cao nhất cả nước nhờ FDI",
     "Thị trường lao động trẻ, tăng trưởng nhanh; cà phê sáng phục vụ nhà máy và văn phòng là phân khúc chưa khai thác tốt"),
    ("33", "", "", "KCN Phúc Thọ, KCN Vũng Thương, KCN Thuận Thành (phân bố)",
     "Cửa ngõ phía Nam của thủ đô; dân số công nghiệp đông",
     "Thị trường công nghiệp, cà phê 'bình dân giá tốt' theo ca"),
    ("37", "Cảng Ninh Bình", "", "",
     "Ẩn số trong địa giới mới nhưng là cửa ngõ dựa vào thị trường Hà Nam – Nam Định",
     "Thị trường đô thị cấp tỉnh, giá nhạy cảm; cơ hội cho chuỗi khu vực giá trung bình"),
    ("38", "Cảng Sầm Sơ, cảng Bến Đầu", "", "",
     "Bờ biển dài, du lịch nghỉ dưỡng; dân số đông nhưng thu nhập thấp hơn thành thị",
     "Khách du lịch Bãi biển và khách nội địa; sản phẩm giá rẻ, mùa vụ theo hè"),
    ("40", "Cảng Cửa Việt", "Vinh (VII)",
     "KCN Nam Cấm, KCN Nghi Sơn, KCN Hoàng Mai",
     "Cảng Cửa Việt, đường bộ trục Bắc – Nam; trung tâm sản xuất lớn",
     "Thị trường công nghiệp rộng; cà phê 'sân làm việc' (cà phê công nghiệp) chưa được phục vụ bởi chuỗi quốc tế"),
    ("42", "Cảng Lạch Huyền (Vũng Anh)", "Đồng Khởi (VDO)",
     "KCN Hòn Ngang, KCN Nghi Sơn",
     "Cảng chuyển tải hàng từ các tỉnh phía Nam; đường bộ trục Bắc – Nam",
     "Thị trường nhỏ; phục vụ khách đường và khách doanh nghiệp"),
    ("44", "Cảng Lạch Huyền, cảng Bến Thanh", "", "",
     "Cửa ngõ hải vùng Trung; cảng Lạch Huyền phục vụ cả Bắc Trung Bộ",
     "Nền tảng khách du lịch (Phong Nha – Hà Nội, Huế) tạo nhu cầu đồ uống dọc tuyến"),
    ("46", "Cảng Thuận An", "Phú Bài (HUI)",
     "KCN Phú Bài",
     "Hàng hóa du lịch và nông sản; cách Đà Nẵng ~120 km",
     "Kinh đô du lịch – cà phê văn hóa; khách quốc tế đòi hỏi không gian và thương hiệu rõ ràng"),
    ("48", "Cảng Đà Nẵng, cảng Tiên Sa, cảng Hòa Khánh", "Đà Nẵng (DAD)",
     "KCN Đà Nẵng, KCN Liên Chiểu, KCN Hòa Khánh",
     "Cửa ngõ hàng hóa du lịch của miền Trung; sân bay quốc tế thứ 3, đường bay thẳng nhiều nước",
     "Hạt cà phê chất lượng cao, sẵn sàng trả giá; mùa du lịch (tháng 2-8) chiếm phần lớn doanh thu"),
    ("51", "Cảng Dung Quất, cảng Quảng Ngãi, cảng Sa Huỳnh", "",
     "KCN Dung Quất, KCN Quảng Ngãi, KCN Đức Phổ",
     "Cảng Dung Quất là cửa ngõ hàng container của Trung – Nam; lịch sử có 'rủi ro sập thương hiệu' cần thận trọng",
     "Vùng đệm, giá rẻ; khách du lịch đường bộ dọc Quảng Ngãi"),
    ("52", "Cảng Quy Nhơn, cảng Nam Thanh", "Phú Cát (VCA, CXR)",
     "KCN Nhơn Trạch (rộng), KCN Trung tâm Gia Lai",
     "Cảng Quy Nhơn – cửa ngõ logistics khu vực Tây Nguyên; KCN Nhơn Trạch quy mô lớn",
     "Sân bay + cảng + KCN: cơ hội 'cà phê công nghiệp' cho ca sáng"),
    ("56", "Cảng Cam Ranh, cảng Nha Trang, cảng Hòn Rớt", "Cam Ranh (CXR)",
     "KCN Nhà máy lọc dầu Dung Quất 2, KCN Bắc Sào",
     "Cảng Cam Ranh (Trung tâm ngành hàng khí LNG) và sân bay quốc tế; du lịch biển mạnh",
     "Khách du lịch quốc tế đông; cà phê view biển giá cao được chấp nhận"),
    ("66", "", "Buôn Ma Thuột (BMV)",
     "KCN Hoàng Lê",
     "Cửa ngõ Tây Nguyên; không có cảng biển",
     "Nông sản – cà phê chè; thị trường địa phương, mùa vụ nông nghiệp"),
    ("68", "Cảng Tân Thiết (Bình Thuận)", "Đà Lạt (DLI)",
     "KCN Long Bình (Phan Thiết), KCN Bình Sơn",
     "Cửa ngõ du lịch biển và nông sản của Lâm Đồng; không có cảng container lớn",
     "Du lịch nghỉ dưỡng (Đà Lạt, Phan Thiết) tạo nhu cầu phụ thuộc mùa"),
    ("75", "Cảng Đồng Nai, cảng Mỹ Xuân, cảng Long Bình", "Biên Hòa (DGO)",
     "KCN Nhơn Trạch, KCN Bình Sơn, KCN Trả Bom, KCN Tân Phước, KCN Long Bình",
     "Trung tâm FDI và công nghiệp số 1 của Việt Nam (Samsung, Foxconn); cảng Mỹ Xuân nối vào TP.HCM",
     "Mật độ cao người Hàn, Nhật, Trung; yêu cầu chất lượng hạt cao, không ngọt, pha thủ công"),
    ("79", "Cảng Sài Gòn (container lớn nhất cả nước), cảng Cát Lái, cảng Thị Vải, cảng Mỹ Xuân", "Tân Sơn Nhất (SGN, VTP)",
     "KCN Bình Chánh, KCN Long Hậu, KCN An Phú, KCN Thăng Long, KCN Tân Tạo, KCN Trung tâm TP.HCM",
     "Cửa ngõ kinh tế lớn nhất: cảng Sài Gòn, sân bay Tân Sơn Nhất, đầm chung cấp FDI; tăng trưởng GRDP gần 8%",
     "Thị trường cà phê đông và khắc quốc tế; cạnh tranh cao nhưng sức mua lớn – phù hợp cà phê đặc sản giá premium"),
    ("80", "Cảng Tây Ninh (Mộc Bài), cửa khẩu Mộc Bài", "",
     "KCN Mộc Bài, KCN Tây Ninh, KCN Trảng Bàng",
     "Cửa khẩu Mộc Bài – điểm giao thương với Campuchia lớn nhất; cửa ngõ phía Tây cho hàng từ HCM và Đồng Nai",
     "Thị trường công nghiệp giá rẻ, dân đông; cơ hội cho mô hình take-away giá bình dân"),
    ("82", "Cảng Mỹ Tho, cảng Vàm Cỏ Đông", "", "",
     "Cửa khẩu Mỹ Tho; đầu mối vận chuyển sông Cửu Long; nền nông nghiệp mạnh",
     "Thị trường nông thôn đông; giá rẻ, thanh toán tiền mặt vẫn phổ biến"),
    ("86", "Cảng Vĩnh Long, cảng Trà Vinh, cảng Bến Tre", "", "",
     "Trung tâm sông Cửu Long; logistics nội địa dọc sông",
     "Thị trường nông thôn, cà phê 'vợt' giá bẻ; khách quen chuỗi địa phương"),
    ("91", "Cảng An Giang, cảng Hà Tiên, cửa khẩu Mộc Bài, cửa khẩu Hà Tiên", "",
     "KCN Cần Thơ – An Giang, KCN Long Xuyên",
     "Biên giới Campuchia, cửa khẩu Mộc Bài và Hà Tiên; vùng kinh tế cửa khẩu",
     "Giá rẻ, cà phê đá là định hình; cửa khẩu du khách và dân giao thương biên giới"),
    ("92", "Cảng Cần Thơ, cảng Rạch Giá, cảng Hạ Tiếu, cảng Trà Đưc", "Cần Thơ (VCA, CAH)",
     "KCN Cần Thơ – An Giang, KCN Trà Vinh (mở rộng), KCN Long Xuyên",
     "Trung tâm logistics sông Cửu Long, đầu mối vận chuyển khu vực đồng bằng sông Cửu Long",
     "Thị trường vệ tinh với An Giang; cà phê sữa đá là lựa chọn mặc định của khu vực"),
    ("96", "Cảng Cà Mau, cửa khẩu Cà Mau", "Cà Mau (CMX)",
     "KCN Cà Mau, KCN Đầu Nguồn",
     "Cực Nam, cảng nhỏ; đường bộ dài, logistics chậm",
     "Thị trường nhỏ, giá rẻ; nghỉ chơi cuối tuần và du lịch biển"),
]


def main() -> None:
    cols = ["code", "ports", "airports", "industrial_zones", "logistics_note", "fnb_context"]
    df = pd.DataFrame(ROWS, columns=cols)
    out = CURATED / "logistics_and_fnb_context.csv"
    df.to_csv(out, index=False, encoding="utf-8-sig")
    print(f"wrote {out} ({len(df)} rows)")
    print(df[["code", "ports", "airports"]].head(3).to_string())


if __name__ == "__main__":
    main()
