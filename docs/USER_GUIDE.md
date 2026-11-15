# How to use VietMarket Insight — Hướng dẫn sử dụng

> **EN** — A five-minute guide to the prototype. The same text is available inside
> the app: click **📖 Guide** in the top bar.
>
> **VI** — Hướng dẫn dùng thử trong 5 phút. Nội dung này cũng có trong ứng dụng:
> bấm **📖 Guide** ở thanh trên cùng.

---

## English

### 1. What this is

One screen, one map. The system is a digital map of Vietnam that drills down
**country → province → ward/commune** (34 provinces, 3,321 wards since the
01/07/2025 reform). Everything else — indicators, charts, search, decision tools
— is attached to whichever place is selected. There is no menu to learn and no
page to navigate to.

### 2. The four zones of the screen

| Zone | Where | What it is for |
|---|---|---|
| **Top bar** | very top | Breadcrumb (click a level to go back up), the **search box**, the **Map width** slider, **📖 Guide** and the **ℹ️** framework popover |
| **Map** | left | The digital map. Click a province to open its wards; click a ward to inspect it. The pills above the map switch the colour layer; the bar below is the legend |
| **Panel** | right | *Understand* — profile, key numbers and what customers want; *Decide* — Market Attractiveness Index, TAM–SAM–SOM, one-page Market Brief |
| **Below the fold** | scroll down | Ranking of all 34 provinces, comparison table, PCI profile, wards in the current selection, all 40 customer insights, the 63 → 34 legacy mapping, and *Data & method* |

### 3. Five steps

1. **Start at the country.** The map opens on all 34 provinces, coloured by the
   indicator chosen in the pills (Population, GRDP, GRDP per capita, Growth,
   Income, E-commerce, PCI, Logistics, Firm density, MAI · F&B). Hover a province
   to read its value.
2. **Click a province.** The map drills into that province and draws all of its
   wards/communes; the right-hand panel switches to the province profile.
3. **Click a ward.** The ward is highlighted in dark navy with a gold border and
   the panel describes it. The breadcrumb at the top
   (`🇻🇳 Vietnam › 🏙️ Đà Nẵng › 📍 Phường Hải Vân`) walks you back up.
4. **Switch the panel.** *Understand* shows the customer profile and the sourced
   insights for the place; *Decide* scores it, sizes the market and exports a
   one-page Market Brief (Markdown / CSV).
5. **Scroll down.** The section under the map holds the full ranking, the
   comparison table, the PCI profile, every ward in the current selection, all
   40 insights, the legacy geography table and the data catalogue.

### 4. Tips

- **Accents are optional** — `da nang`, `ho chi minh` and `Đà Nẵng` all work.
- **Old province names still work** — `hai duong` answers
  *"Hải Dương · now in Hải Phòng"*, because 63 provinces became 34 in 2025.
- **Search a ward directly** (e.g. `phuong hai van`) and the app opens its
  province and selects the ward for you.
- **Resize the map** with the *Map width* slider in the top bar: 45 % gives a
  narrow map with a wide panel, 100 % hides the panel and lets the map span the
  full screen. The choice persists while you use the app.
- **Share what you see** — the `ℹ️` button prints a deep link
  (`?province=48&ward=20194&metric=mai_fnb&panel=decide`) to the current view.
- **Every number is traceable** — *Data & method* lists the source, the year and
  whether a figure is official, derived or estimated.

### 5. What the numbers are, and are not

- Population, GRDP, growth, PCI, logistics and firm density are official or
  official-derived statistics for 2024–2025.
- **Income is officially published for only 14 of the 34 provinces.** The other
  20 values are modelled from those 14 and flagged `income_is_estimate`.
- Province populations sum to 113.6 m, GSO's published total is 102.4 m — the
  difference is the usual residence/registration gap and is documented as a
  caveat, not silently corrected.
- **No ward-level population exists** in public statistics, so the ward map is
  coloured by natural area and the panel shows only boundary attributes.
- This is an academic prototype: validate any figure against the original source
  before committing capital.

---

## Tiếng Việt

### 1. Đây là gì?

Một màn hình, một bản đồ. Hệ thống là bản đồ số Việt Nam đi sâu theo ba cấp
**quốc gia → tỉnh/thành → phường/xã** (34 tỉnh, 3.321 phường/xã từ 01/07/2025).
Mọi thứ khác — chỉ số, biểu đồ, tìm kiếm, công cụ ra quyết định — đều gắn với
địa điểm đang được chọn. Không có menu cần học và không có trang phải chuyển.

### 2. Bốn vùng của màn hình

| Vùng | Vị trí | Dùng để làm gì |
|---|---|---|
| **Thanh trên** | trên cùng | Đường dẫn phân cấp (bấm để quay lại cấp trên), **ô tìm kiếm**, thanh **Map width**, nút **📖 Guide** và nút **ℹ️** |
| **Bản đồ** | bên trái | Bấm vào tỉnh để xem các phường/xã, bấm vào phường/xã để xem chi tiết. Hàng nút phía trên đổi chỉ số tô màu; thanh dưới bản đồ là chú giải |
| **Bảng thông tin** | bên phải | *Understand* — hồ sơ, số liệu chính và khách hàng muốn gì; *Decide* — chỉ số hấp dẫn thị trường, TAM–SAM–SOM, Market Brief một trang |
| **Phần phía dưới** | cuộn xuống | Xếp hạng 34 tỉnh, bảng so sánh, hồ sơ PCI, danh sách phường/xã trong vùng chọn, 40 insight khách hàng, bảng quy đổi 63 → 34 tỉnh và phần *Data & method* |

### 3. Năm bước sử dụng

1. **Bắt đầu ở cấp quốc gia.** Bản đồ mở ra với 34 tỉnh/thành, tô màu theo chỉ số
   chọn ở hàng nút (Dân số, GRDP, GRDP/người, Tăng trưởng, Thu nhập, E-commerce,
   PCI, Logistics, Mật độ doanh nghiệp, MAI · F&B). Rê chuột để xem số liệu.
2. **Bấm vào một tỉnh.** Bản đồ chuyển sang các phường/xã của tỉnh đó và bảng bên
   phải đổi sang hồ sơ tỉnh.
3. **Bấm vào một phường/xã.** Phường/xã được tô xanh đậm viền vàng và bảng bên
   phải hiện thông tin chi tiết. Đường dẫn trên cùng giúp quay lại cấp trên.
4. **Đổi bảng bên phải.** *Understand* cho biết chân dung khách hàng và các
   insight có nguồn; *Decide* cho điểm hấp dẫn, ước lượng quy mô và xuất Market
   Brief một trang (Markdown / CSV).
5. **Cuộn xuống dưới bản đồ** để xem bảng xếp hạng đầy đủ, bảng so sánh, hồ sơ
   PCI, danh sách phường/xã, toàn bộ 40 insight, bảng quy đổi địa giới cũ và danh
   mục dữ liệu.

### 4. Mẹo dùng nhanh

- **Không cần gõ dấu** — `da nang`, `ho chi minh` hay `Đà Nẵng` đều cho cùng kết
  quả.
- **Tên tỉnh cũ vẫn tìm được** — gõ `hai duong`, kết quả là
  *"Hải Dương · now in Hải Phòng"*, vì năm 2025 cả nước sáp nhập 63 tỉnh còn 34.
- **Tìm thẳng phường/xã** (ví dụ `phuong hai van`): ứng dụng tự mở tỉnh và chọn
  phường/xã đó.
- **Chỉnh độ rộng bản đồ** bằng thanh *Map width* ở thanh trên cùng: 45 % cho bản
  đồ hẹp – bảng rộng, 100 % ẩn bảng và cho bản đồ chiếm hết chiều rộng. Lựa chọn
  được giữ trong suốt phiên làm việc.
- **Chia sẻ điều đang xem** — nút `ℹ️` in ra liên kết sâu
  (`?province=48&ward=20194&metric=mai_fnb&panel=decide`) tới đúng khung hình.
- **Mọi con số đều truy nguyên được** — phần *Data & method* ghi rõ nguồn, năm và
  số liệu là chính thức, suy ra hay ước tính.

### 5. Những con số ấy là gì và không phải là gì

- Dân số, GRDP, tăng trưởng, PCI, logistics và mật độ doanh nghiệp là số liệu
  chính thức hoặc tính từ số liệu chính thức, giai đoạn 2024–2025.
- **Thu nhập chỉ có số chính thức cho 14/34 tỉnh.** 20 tỉnh còn lại được mô hình
  hoá từ 14 tỉnh kia và gắn cờ `income_is_estimate`.
- Tổng dân số 34 tỉnh là 113,6 triệu, còn GSO công bố 102,4 triệu — chênh lệch do
  khác biệt giữa "thường trú" và "đăng ký", được ghi chú rõ chứ không tự ý sửa.
- **Không có dữ liệu dân số cấp phường/xã** trong thống kê công khai, nên bản đồ
  phường/xã tô theo diện tích tự nhiên và bảng chỉ hiện thuộc tính ranh giới.
- Đây là đồ án học thuật: hãy kiểm chứng mọi con số với nguồn gốc trước khi dùng
  để ra quyết định đầu tư.
