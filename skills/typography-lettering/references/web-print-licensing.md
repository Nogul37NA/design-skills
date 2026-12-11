# Font trên web, in ấn và giấy phép

## Nạp font web
```css
@font-face{
  font-family:"Be Vietnam Pro";
  src:url("/fonts/BeVietnamPro-400-vietnamese.woff2") format("woff2");
  font-weight:400; font-style:normal; font-display:swap;
  unicode-range:U+0102-0103,U+0110-0111,U+0128-0129,U+0168-0169,U+01A0-01A1,U+01AF-01B0,U+0300-0301,U+0303-0304,U+0308-0309,U+0323,U+0329,U+1EA0-1EF9,U+20AB;
}
```
- **WOFF2** (nén tốt nhất); WOFF làm dự phòng cho trình duyệt cũ (hầu như không cần).
- **`font-display: swap`**: hiện chữ dự phòng ngay rồi đổi; tránh chữ trống. `optional` cho font phụ.
- **`unicode-range`**: chia theo nhóm ký tự (latin, latin-ext, vietnamese): trình duyệt chỉ tải nhóm cần. Google Fonts đã chia sẵn; khi tự host, giữ nguyên các khối `/* vietnamese */` (xem `event-invitation-design/assets/fonts/fonts.css` làm ví dụ).
- **Preload** font quan trọng: `<link rel="preload" as="font" type="font/woff2" crossorigin href="...">` (chỉ 1-2 font).
- **Tự host** thay vì CDN khi cần ổn định/ riêng tư; mang theo giấy phép.
- Font biến thiên (variable): một tệp nhiều weight; `font-weight: 100 900` trong `@font-face`; tiết kiệm khi dùng >= 3 weight.
- **Fallback điều chỉnh** để giảm nhảy bố cục: `size-adjust`, `ascent-override`, `descent-override` trên `@font-face` dự phòng.
- Giới hạn: <= 2 họ, <= 4 tệp, tổng < 150-200 KB WOFF2 cho trang thường.

## Subset font (giảm dung lượng)
Chỉ giữ ký tự cần (Latin + tiếng Việt). Dùng `fonttools` (người dùng tự cài `pip install fonttools brotli`):
```
pyftsubset BeVietnamPro-Regular.ttf --unicodes="U+0020-007E,U+00C0-00FF,U+0102-0103,U+0110-0111,U+0128-0129,U+0168-0169,U+01A0-01A1,U+01AF-01B0,U+0300-0301,U+0303-0304,U+0308-0309,U+0323,U+0329,U+1EA0-1EF9,U+20AB" --flavor=woff2 --layout-features='*' --output-file=BVP-vi.woff2
```
- Giữ `--layout-features='*'` hoặc ít nhất `kern,liga,locl,ccmp,mark,mkmk` để dấu đặt đúng và kerning còn.
- **Không subset** quá tay: bỏ ký tự "đ", "₫" hoặc dấu kết hợp (U+0300-036F) sẽ làm dấu hỏng.
- Giấy phép: OFL cho phép subset; font thương mại có thể cấm.

## Đặc tính OpenType hữu ích
| Tính năng | CSS | Dùng |
|---|---|---|
| Kerning | `font-kerning: normal` | Luôn bật |
| Ligature | `font-variant-ligatures: common-ligatures` | fi, ff trong đoạn; tắt trong mã, tiêu đề đặc biệt |
| Số tabular | `font-variant-numeric: tabular-nums` | Bảng giá, đồng hồ |
| Số lining/ oldstyle | `lining-nums` / `oldstyle-nums` | Lining cho UI/ bảng; oldstyle cho văn xuôi |
| Small caps | `font-variant-caps: small-caps` | Nhãn tinh tế (kiểm dấu) |
| Stylistic sets | `font-feature-settings: "ss01"` | Biến thể chữ của font |
| Localized forms | `lang="vi"` | Chọn glyph/ dấu đúng ngôn ngữ nếu font hỗ trợ |
- Bảng đặc tính khác nhau giữa các font: kiểm trên trang font hoặc `specimen`.

## In ấn
- **Nhúng font vào PDF** hoặc **chuyển outline**. Chrome xuất PDF với font biến thiên dạng Type 3 (vẫn in được nhưng hạn chế chỉnh sửa): dùng font tĩnh (static) cho file in nếu nhà in yêu cầu.
- **Cỡ chữ in**: thân 8.5-11 pt; chữ nhỏ >= 6-7 pt (có dấu >= 7 pt); chữ đảo >= 8 pt, weight >= 500; xem `print-production/references/specs.md`.
- **Chữ hoa giãn** nhỏ cần weight vừa (500+).
- **Ép kim/ dập nổi**: chữ lớn, nét >= 0.25-0.5 mm, tránh serif mảnh nhỏ.
- **Màu chữ**: chữ nhỏ dùng 1-2 bản màu (K100 hoặc màu pha), tránh 4 màu (lệch bản mờ chữ).
- Kiểm bản in thử ở 100%: dấu chồng không bít.

## Màn hình và ứng dụng
- Cỡ chữ tối thiểu: web thân >= 16 px; mobile >= 16 px (tránh iOS zoom); nhãn >= 12 px.
- **Độ tương phản** >= 4.5:1 (chữ thường), >= 3:1 (chữ lớn >= 24 px hoặc 18.66 px đậm).
- Cho phép **phóng chữ** (đơn vị `rem`/ `em`, không khoá px cứng); thử 200%.
- **Ứng dụng di động**: dùng font hệ thống (San Francisco/ Roboto) làm dự phòng; nếu nhúng font, kiểm giấy phép app.
- **Dark mode**: chữ không trắng thuần (#fff) với nền đen thuần; giảm độ đậm nhẹ.

## Giấy phép font
| Loại | Thường cho phép | Lưu ý |
|---|---|---|
| **SIL OFL** (Google Fonts, nhiều font mở) | Dùng thương mại, web, in, ứng dụng, logo; sửa đổi; nhúng | Không bán riêng font; sản phẩm sửa không đặt lại cùng tên; ghi bản quyền nếu phân phối font |
| **Apache 2.0** (Roboto, Noto một phần) | Dùng thương mại | Giữ thông báo bản quyền |
| **Font thương mại (desktop)** | Dùng trên thiết bị đã mua; in ấn | **Web/ app/ logo/ nhúng PDF** thường cần giấy phép khác |
| **Font thương mại (web)** | Nhúng trên website theo lượt xem | Hạn mức lượt xem/ tên miền |
| **Font nhúng app** | Giấy phép app (số ứng dụng, số thiết bị) | |
| **Font cá nhân miễn phí** | Chỉ phi thương mại | **Không** dùng cho khách hàng/ bán hàng |
- **Đọc giấy phép**: `typetool.py vncheck` in dòng bản quyền/ giấy phép; đọc tệp `OFL.txt` đi kèm. Không đoán.
- **Logo**: một số font thương mại cấm dùng làm logo (cần giấy phép logotype). OFL cho phép.
- **Font hệ thống** (Segoe UI, Arial, SF): dùng được để hiển thị trên hệ thống đó; **không** phân phối lại tệp font.
- **Ghi nguồn**: lưu tên font, nhà thiết kế, giấy phép trong tài liệu bàn giao.
- Khi nghi ngờ: dùng font OFL (Be Vietnam Pro, Inter, Noto, Playfair Display, Lora, Montserrat...) và xác nhận trên trang gốc.
- Skill không phải tư vấn pháp lý; với dự án thương mại lớn, người dùng nên xác nhận giấy phép trực tiếp với nhà phát hành font.

## Quy trình bàn giao chữ
1. Danh sách font dùng (họ, weight, nguồn, giấy phép).
2. Tệp font (nếu giấy phép cho phép) hoặc liên kết tải; WOFF2 cho web.
3. CSS (`@font-face`, biến, thang cỡ chữ, fallback).
4. Bảng cỡ chữ (tiêu đề, thân, nhãn) cho thiết kế in/ web.
5. Logotype: SVG outline; ghi font gốc.
6. Ghi chú: chuỗi thử dấu (186 ký tự), kiểm tra `vncheck`, ảnh specimen.

## Công cụ ngoài script này
- **fonttools** (Python): subset, chuyển đổi, outline (`pip install fonttools brotli`).
- **Inkscape**: Object to Path, chỉnh kerning/ đường dẫn.
- **Glyphs/ FontForge/ Fontra**: chỉnh sửa font nâng cao; chỉ khi cần tạo font mới.
- **Wakamai Fondue** (trang web): xem tính năng OpenType của file font.
- **Google Fonts**: tra "Vietnamese" ở bộ lọc ngôn ngữ để lọc font đủ dấu.
