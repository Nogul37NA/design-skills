# Typography

## 1. Chọn font (Google Fonts, hỗ trợ tiếng Việt)
Luôn kiểm tra font có subset `vietnamese` trước khi chọn. Thử chuỗi: "Nguyễn Thị Thuỷ Tiên, Ắ Ằ Ẳ Ẵ Ặ Ế Ệ Ổ Ộ Ợ Ữ Ự ơ ư đ Đ" - dấu phải không vỡ, không chồng lên nhau.

| Vai trò | Font | Ghi chú |
|---|---|---|
| Sans trung tính, UI/app | Inter | Rất đọc được, nhiều weight, hợp dashboard/SaaS |
| Sans thiết kế cho tiếng Việt | Be Vietnam Pro | Dấu cân đối, thân thiện, hợp thương hiệu VN |
| Sans hình học, tiêu đề mạnh | Montserrat | Hợp tiêu đề/heading đậm; tránh dùng cho đoạn dài |
| Sans hiện đại, tròn nhẹ | Nunito Sans, Mulish | Mềm, hợp giáo dục, sức khoẻ |
| Sans cá tính | Plus Jakarta Sans, Manrope | Hợp startup, fintech |
| Serif editorial | Playfair Display | Tiêu đề sang, tương phản cao; không dùng cỡ nhỏ |
| Serif đọc dài | Source Serif 4, Lora, Noto Serif | Thân bài dài, báo, blog |
| Display/Nhấn | Bricolage Grotesque, Be Vietnam Pro 800-900 | Dùng tiết kiệm, chỉ tiêu đề |
| Mono | JetBrains Mono, IBM Plex Mono | Số liệu, code |

Lưu ý: font hỗ trợ vietnamese có thể khác nhau theo weight/phiên bản; luôn xác nhận trên trang Google Fonts của font đó hoặc render thử chuỗi thử trên.

## 2. Cặp font gợi ý
1. Be Vietnam Pro (tiêu đề 700-800) + Be Vietnam Pro (thân 400) - một họ, an toàn, thương hiệu VN.
2. Playfair Display (tiêu đề 600-700) + Inter (thân 400-500) - editorial, sang, tương phản rõ.
3. Montserrat (tiêu đề 700-800) + Inter hoặc Be Vietnam Pro (thân) - sáng, hiện đại, năng động.
4. Manrope/Plus Jakarta Sans (tiêu đề) + Inter (thân) - tech/SaaS.
5. Lora/Source Serif 4 (thân dài) + Inter (nhãn, UI) - blog/tạp chí.
6. Inter đơn họ, đổi weight 400/500/700 + cỡ - tối giản nhất.

Quy tắc ghép: khác nhau rõ về cấu trúc (serif + sans) hoặc cùng họ. Đừng ghép hai sans na ná nhau (Montserrat + Poppins). Tối đa 2 họ; mono là ngoại lệ chỉ cho số/code.

## 3. Thang cỡ chữ (type scale)
Chọn một tỉ lệ và bám theo. Cơ sở 16px (web), dùng `rem`/`clamp()`.

| Tỉ lệ | Dùng khi |
|---|---|
| 1.2 (minor third) | UI dày, dashboard, mobile |
| 1.25 (major third) | Web đa dụng - mặc định |
| 1.333 (perfect fourth) | Landing, editorial, tiêu đề nổi |
| 1.5+ | Poster, social, hero rất lớn |

Thang 1.25, cơ sở 16px: 12.8 / 16 / 20 / 25 / 31 / 39 / 49 / 61.
Làm tròn thành: `--fs-xs 12`, `--fs-sm 14`, `--fs-base 16`, `--fs-md 18-20`, `--fs-lg 24`, `--fs-xl 32`, `--fs-2xl 40`, `--fs-3xl 56`, `--fs-4xl 72`.

Fluid heading:
```css
h1 { font-size: clamp(2.25rem, 1.5rem + 3.5vw, 4.5rem); }
h2 { font-size: clamp(1.75rem, 1.3rem + 2vw, 3rem); }
```
Thân bài: web 16-18px (không dưới 16px trên mobile); caption/nhãn tối thiểu 12px, ưu tiên 13-14px. Slide/video: thân ≥ 28px ở 1080p; social 1080x1350 thân ≥ 32px.

## 4. Line-height, tracking, weight
| Loại | line-height | letter-spacing |
|---|---|---|
| Display ≥ 56px | 1.1-1.2 | -0.02em (không âm hơn) |
| Heading 28-48px | 1.15-1.25 | -0.01 đến -0.02em |
| Heading nhỏ 20-24px | 1.25-1.35 | 0 |
| Thân bài 16-18px | 1.5-1.65 | 0 |
| Chữ nhỏ/caption | 1.4-1.5 | 0 đến 0.01em |
| ALL CAPS nhãn nhỏ | 1.2-1.4 | +0.06 đến +0.12em |

Tiếng Việt: dấu cao nên display/headline đặt line-height 1.1-1.2, không dưới 1.1 khi nhiều dòng có dấu chồng như "Ể", "Ặ"; letter-spacing không âm hơn -0.02em. Chữ in hoa nhiều dòng cần thêm khoảng cách. Không dùng letter-spacing âm cho chữ nhỏ.
Weight: chỉ dùng 3-4 weight (400 thân, 500/600 nhấn, 700-800 heading). Tương phản weight rõ (400 vs 700) hiệu quả hơn 400 vs 500. Tránh weight 300 cho thân bài trên nền tối/ảnh.

## 5. Độ dài dòng và căn lề
- Thân bài: 45-75 ký tự mỗi dòng (`max-width: 60-70ch`); tiếng Việt từ ngắn nên thoải mái ở 55-70ch.
- Heading: `max-width` 14-20em, dùng `text-wrap: balance` để cân dòng; thân bài dùng `text-wrap: pretty`.
- Căn trái cho đoạn dài. Căn giữa chỉ ≤ 3 dòng. Không justify trên web nếu không có hyphenation tốt.
- Khoảng cách đoạn: `margin-bottom` ≈ 0.75-1em (hoặc 1 line-height). Không để dòng mồ côi 1 chữ cuối.
- Heading gần nội dung nó dẫn dắt hơn nội dung trước đó (margin trên > margin dưới).

## 6. Tải font đúng cách
```html
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@400;500;600;700;800&family=Inter:wght@400;500;600&display=swap" rel="stylesheet">
```
Lưu ý: API css2 tự chia theo unicode-range (subset vietnamese tải khi trang có ký tự tiếng Việt), không cần tham số `subset`.
```css
--font-sans: "Inter", "Be Vietnam Pro", system-ui, -apple-system, "Segoe UI", Roboto, sans-serif;
--font-display: "Be Vietnam Pro", "Inter", system-ui, sans-serif;
--font-serif: "Playfair Display", Georgia, "Times New Roman", serif;
--font-mono: "JetBrains Mono", ui-monospace, "SF Mono", Menlo, monospace;
```
Chỉ tải weight thật sự dùng. Dùng `font-display: swap`. Bật số tabular cho bảng giá/số liệu: `font-variant-numeric: tabular-nums;`. Bật `font-feature-settings: "ss01"` chỉ khi đã kiểm tra tác dụng.

## 7. Lỗi thường gặp
- Dùng 3+ font hoặc 6+ weight.
- Heading cùng cỡ với thân, chỉ khác độ đậm nhẹ → phân cấp yếu.
- Chữ xám nhạt (#999 trên trắng = 2.8:1) → rớt AA.
- Heading Playfair cỡ nhỏ (< 20px) hoặc đoạn dài toàn Montserrat đậm.
- Dòng quá dài toàn chiều rộng 1200px.
- Quên fallback tiếng Việt: font bị thiếu subset khiến dấu rơi sang font hệ thống khác nhìn lệch.
- Căn giữa cả đoạn văn dài.

## 8. Bố cục chữ tinh chỉnh (bài học từ thiệp Tết 2027 — `tools/design.py check` đã tự bắt các lỗi này)
- **Căn quang học**: chữ lớn, nhất là chữ nghiêng ("t", "v", "y") và chữ tròn ("O", "C"), có khoảng trống bên trái nên trông như thụt vào so với dòng chữ nhỏ dù cùng `left`. Đo bằng `measureText(ch).actualBoundingBoxLeft` rồi bù `margin-left` âm (thường -.03 đến -.07em).
- **Khoảng cách dòng tiêu đề tiếng Việt**: dấu chồng (ợ, ể, ậ) và dấu nặng dưới chân chữ cần chỗ. Tiêu đề lớn dùng line-height ≥ 1.12 (không phải 1.0 như tiếng Anh); điều kiện: line-height > đuôi chữ dòng trên + nét cao/dấu dòng dưới + ~0.06em.
- **Khoảng cách theo mực chữ, không theo hộp**: `text-box: trim-both cap alphabetic` cắt phần thừa trên chữ hoa và dưới baseline → `margin` bằng đúng khoảng cách mắt thấy. Nhóm liên quan sát nhau, giữa các nhóm cách ≥ 2× (luật gần nhau).
- **Tối đa 3 màu chữ**: chữ chính, chữ phụ, một màu nhấn. Dòng mở đầu (eyebrow) dùng màu chữ phụ, để màu nhấn chỉ còn ở chỗ quan trọng nhất.
- **Thẳng hàng hoặc lệch hẳn**: phần tử phụ (con dấu, logo, icon) phải khớp chính xác một đường của khối chữ (đỉnh vạch kẻ, baseline dòng cuối). Lệch 3–8px trông như lỗi.
- **Không ngắt đôi từ ghép tiếng Việt** ở cuối dòng: "bình an", "sum vầy", "năm mới" — nối bằng `&nbsp;`; dùng `text-wrap: pretty` (đoạn văn) / `balance` (tiêu đề) để tránh một chữ mồ côi.
- Google Fonts chia font theo bộ ký tự; khi xuất ảnh/video bằng trình duyệt tự động, bộ tiếng Việt có thể chưa kịp tải → "Đ", "ư" rơi sang font hệ thống. `scene-runtime.js` nạp trước đúng các ký tự trên trang; tự làm thì gọi `document.fonts.load(font, text)` trước khi chụp.
