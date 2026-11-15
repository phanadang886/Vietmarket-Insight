"""Bilingual how-to-use guide (English + Tiếng Việt).

The app is a single screen, so the documentation lives in a modal dialog that
opens from the top bar (\":material/book:\") instead of a separate page. The same
text is mirrored in ``docs/USER_GUIDE.md`` for the written submission.
"""
from __future__ import annotations

import streamlit as st

GUIDE_EN = """
### What this is

One screen, one map. The whole system is a zoom-able digital map of Vietnam:
**country → province → ward / commune**. Everything else — numbers, charts,
search, the decision tools — is attached to whichever place is selected.

You never have to leave this screen, and there is no menu to learn.

### The four zones of the screen

| Zone | Where | What it is for |
|---|---|---|
| **Top bar** | very top | Breadcrumb (click a level to go back up), the **search box**, the map-width slider, and this guide |
| **Map** | left | The digital map. Click a province to open its wards, click a ward to inspect it. The pills above the map switch the colour layer |
| **Panel** | right | *Understand* (who the customers are, what they want) or *Decide* (attractiveness index, market sizing, the one-page Market Brief) |
| **Below the fold** | scroll down | Full ranking of all 34 provinces, all 40 customer insights, the old-63-province mapping, and the data & method section |

### Five steps

1. **Start at the country.** The map opens on all 34 provinces of Vietnam,
   coloured by the indicator you pick in the pills ("Population", "GRDP per
   capita", "PCI", …). Hover any province to read its value.
2. **Click a province.** The map drills into that province and shows all of its
   wards / communes. The right-hand panel switches to the province profile.
3. **Click a ward.** The ward is highlighted in dark navy with a gold border and
   the panel shows what we know about it. The breadcrumb at the top
   (`🇻🇳 Vietnam › 🏙️ Đà Nẵng › 📍 Phường Hải Vân`) walks you back up.
4. **Switch the panel.** Use *Understand* to see the customer profile and the
   sourced insights that describe what people want; use *Decide* to score the
   place (Market Attractiveness Index), size the market (TAM–SAM–SOM) and export
   a one-page Market Brief.
5. **Scroll down.** The section under the map holds the full ranking of the 34
   provinces, the comparison table, the PCI profile, every ward in the current
   selection, all 40 customer insights, the 63 → 34 legacy mapping, and the data
   catalogue with sources and caveats.

### Tips

- **You do not need Vietnamese accents.** `da nang`, `ho chi minh` and
  `Đà Nẵng` all find the same place.
- **Extend the map to the full screen** with the *Map width* slider in the top
  bar (next to the title). At 100 % the panel on the right hides and the map
  spans the whole width; drag it back to bring the panel in again.
- **Old province names still work.** Search `hai duong` and the box answers
  *"Hải Dương · now in Hải Phòng"* — Vietnam merged 63 provinces into 34 in 2025.
- **Search for a ward directly** (e.g. `phuong hai van`) if you already know the
  name; the app opens its province and selects the ward for you.
- **Share what you see.** The `ℹ️` button prints a deep link to the current
  province, ward, indicator and panel.
- **Every number is traceable.** The *Data & method* section at the bottom lists
  the source, the year and whether a figure is official, derived or estimated.
  Income is officially published for only 14 of the 34 provinces; the other 20
  are clearly flagged as estimates.
"""

GUIDE_VI = """
### Đây là gì?

Một màn hình, một bản đồ. Toàn bộ hệ thống là **bản đồ số Việt Nam** có thể
phóng to, thu nhỏ: **quốc gia → tỉnh / thành → phường / xã**. Mọi thứ khác —
con số, biểu đồ, tìm kiếm, công cụ ra quyết định — đều gắn với địa điểm đang
được chọn. Bạn không cần chuyển trang và không cần học menu.

### Bốn vùng của màn hình

| Vùng | Vị trí | Dùng để làm gì |
|---|---|---|
| **Thanh trên** | trên cùng | Đường dẫn phân cấp (bấm để quay lại cấp trên), **ô tìm kiếm**, thanh chỉnh độ rộng bản đồ, và nút hướng dẫn này |
| **Bản đồ** | bên trái | Bản đồ số. Bấm vào tỉnh để xem các phường/xã, bấm vào phường/xã để xem chi tiết. Các nút phía trên bản đồ đổi chỉ số tô màu |
| **Bảng thông tin** | bên phải | *Understand* (khách hàng là ai, họ muốn gì) hoặc *Decide* (chỉ số hấp dẫn, quy mô thị trường, bản tóm tắt Market Brief) |
| **Phần phía dưới** | cuộn xuống | Xếp hạng đầy đủ 34 tỉnh, 40 insight khách hàng, bảng quy đổi 63 → 34 tỉnh, và phần dữ liệu & phương pháp |

### Năm bước sử dụng

1. **Bắt đầu ở cấp quốc gia.** Bản đồ mở ra với 34 tỉnh/thành, tô màu theo chỉ
   số bạn chọn ở hàng nút ("Dân số", "GRDP/người", "PCI"…). Rê chuột để xem số
   liệu từng tỉnh.
2. **Bấm vào một tỉnh.** Bản đồ chuyển sang các phường/xã của tỉnh đó, bảng bên
   phải đổi sang hồ sơ tỉnh.
3. **Bấm vào một phường/xã.** Phường/xã được tô xanh đậm viền vàng, bảng bên
   phải hiện thông tin. Đường dẫn trên cùng
   (`🇻🇳 Vietnam › 🏙️ Đà Nẵng › 📍 Phường Hải Vân`) giúp quay lại cấp trên.
4. **Đổi bảng bên phải.** *Understand* cho biết chân dung khách hàng và các
   insight có nguồn; *Decide* cho điểm hấp dẫn thị trường (MAI), ước lượng quy mô
   (TAM–SAM–SOM) và xuất Market Brief một trang.
5. **Cuộn xuống dưới bản đồ** để xem bảng xếp hạng 34 tỉnh, bảng so sánh, hồ sơ
   PCI, danh sách phường/xã trong vùng đang chọn, toàn bộ 40 insight, bảng quy
   đổi địa giới cũ và danh mục dữ liệu kèm nguồn.

### Mẹo dùng nhanh

- **Không cần gõ dấu.** `da nang`, `ho chi minh` hay `Đà Nẵng` đều cho cùng kết
  quả.
- **Tên tỉnh cũ vẫn tìm được.** Gõ `hai duong`, ô tìm kiếm trả lời
  *"Hải Dương · now in Hải Phòng"* — năm 2025 Việt Nam sáp nhập 63 tỉnh còn 34.
- **Tìm thẳng phường/xã** (ví dụ `phuong hai van`) nếu đã biết tên; ứng dụng tự
  mở tỉnh tương ứng và chọn phường/xã đó.
- **Muốn bản đồ to hơn** thì kéo thanh *Map width* ở thanh trên cùng lên 100 % để
  bản đồ chiếm hết chiều rộng; bảng bên phải sẽ ẩn và hiện lại khi bạn kéo xuống.
- **Chia sẻ điều đang xem.** Nút `ℹ️` in ra liên kết sâu (deep link) tới đúng
  tỉnh, phường/xã, chỉ số và bảng đang mở.
- **Mọi con số đều truy nguyên được.** Phần *Data & method* ở cuối ghi rõ nguồn,
  năm và số liệu là chính thức, suy ra hay ước tính. Thu nhập chỉ có số chính
  thức cho 14/34 tỉnh; 20 tỉnh còn lại được đánh dấu rõ là ước tính.
"""


@st.dialog("📖 How to use  ·  Hướng dẫn sử dụng", width="large")
def _guide_dialog() -> None:
    en, vi = st.tabs(["🇬🇧 English", "🇻🇳 Tiếng Việt"])
    with en:
        st.markdown(GUIDE_EN)
    with vi:
        st.markdown(GUIDE_VI)


def button() -> None:
    """Top-bar entry point for the guide."""
    if st.button(
        "📖 Guide",
        key="vm_guide_btn",
        type="tertiary",
        help="How to use this screen · Hướng dẫn sử dụng",
    ):
        _guide_dialog()
