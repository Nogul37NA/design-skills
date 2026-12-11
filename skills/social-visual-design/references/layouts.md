# Layout, typography, xử lý ảnh, series

## 1. Phân cấp poster
Thứ tự đọc: **Headline -> Visual -> Info -> CTA/Logo**.
- Headline: 1 câu, 3-8 từ, 1-3 dòng. Cỡ lớn nhất (canvas 1080: 96-160px).
- Visual: 40-60% diện tích; một chủ thể rõ, có điểm nhìn vào headline (hướng mắt/hướng người nhìn chỉ về chữ).
- Info: 2-4 dòng (thời gian, địa điểm, giá, điều kiện); dùng icon nhỏ hoặc label in hoa cỡ nhỏ + giá trị cỡ vừa.
- CTA: nút/dải có tương phản cao nhất sau headline; động từ rõ ("Đặt chỗ ngay", "Quét mã để nhận ưu đãi"). Logo nhỏ, ở góc/lề cố định.
- Whitespace: >= 8% mỗi lề; đừng lấp kín.

### Lưới gợi ý (canvas 1080x1350)
- Lề 72px; lưới 12 cột, gutter 24px; baseline 8px.
- Mẫu A "Chữ trên - ảnh dưới": headline y 96..520, ảnh y 520..1350 tràn, CTA đè lên ảnh gần đáy với scrim.
- Mẫu B "Ảnh tràn + scrim": ảnh full-bleed, gradient dưới 0->80% đen, chữ ở 1/3 dưới.
- Mẫu C "Split": nửa trái màu đặc + chữ, nửa phải ảnh cắt chéo/bo.
- Mẫu D "Typographic": chữ khổng lồ làm visual, màu nền đặc, một hình/sticker nhấn.
- Banner ngang (1200x630, 1640x624): chữ trái 55%, visual phải 45%; không đặt chữ vào 20% giữa dưới nếu có avatar/nút đè.

## 2. Typography tiếng Việt
- Font có subset `vietnamese` đầy đủ. Hiển thị (display): Be Vietnam Pro (đậm 800-900), Bricolage Grotesque, Montserrat, Barlow Condensed (cho chữ hẹp), Playfair Display / Lora (serif, cảm giác cao cấp), Anton/Oswald (poster mạnh; kiểm tra dấu). Body: Be Vietnam Pro, Inter, Noto Sans. Tránh font display lạ không có dấu (sẽ rơi về font khác trong cùng từ -> xấu).
- Kiểm tra mọi font bằng chuỗi test: `Ắ Ầ Ẳ Ẵ Ặ Ế Ề Ể Ễ Ệ Ố Ồ Ổ Ỗ Ộ Ớ Ờ Ở Ỡ Ợ Ứ Ừ Ử Ữ Ự Đ ư ơ`.
- Dấu bị cắt: in hoa + `line-height` < 1.1 làm dấu mũ+dấu thanh (Ế, Ộ) chạm dòng trên. Dùng `line-height:1.15-1.25` cho headline in hoa; 1.3-1.5 body. Container chữ không `overflow:hidden`; với text clip/gradient (`background-clip:text`) thêm `padding-block:.15em`.
- `text-transform:uppercase` tiếng Việt vẫn đúng, nhưng chữ dài dễ khó đọc: in hoa chỉ cho tiêu đề ngắn/label.
- Chữ biểu cảm: kết hợp 1 từ khóa phóng to/đổi màu/đổi font (serif nghiêng) trong headline; xoay nhẹ (<= 3 độ) hoặc outline `-webkit-text-stroke` cho từ nhấn; tránh quá 2 hiệu ứng trên cùng headline.
- Ngắt dòng: dùng `text-wrap:balance` cho headline; tự ngắt theo cụm nghĩa (không để "của", "và" cuối dòng). Dùng `&nbsp;` giữa số và đơn vị ("50&nbsp;%", "30/04").
- Số: `font-variant-numeric: tabular-nums` cho bảng giá; ngày dạng 30.04 hoặc 30/04; tiền: 299.000đ hoặc 299K — chọn một kiểu cho cả series.
- Font stack fallback: `"Be Vietnam Pro", "Noto Sans", system-ui, sans-serif`.
- Nhúng font: tải file woff2 vào `fonts/` cạnh HTML và `@font-face` (render ổn định, offline); Google Fonts `<link>` chỉ khi máy render có mạng. Script render chờ `document.fonts.ready`.

## 3. Ảnh nền, overlay, duotone
- Scrim gradient (chữ trên ảnh): `linear-gradient(to top, rgba(0,0,0,.75) 0%, rgba(0,0,0,0) 60%)`; nền sáng thì dùng trắng + chữ tối.
- Overlay màu thương hiệu: `background:var(--brand); mix-blend-mode:multiply; opacity:.6` trên ảnh.
- Duotone (CSS): ảnh xám + 2 lớp màu
  ```css
  .duo{position:relative;background:var(--shadow)}
  .duo img{filter:grayscale(1) contrast(1.1);mix-blend-mode:screen;width:100%;height:100%;object-fit:cover}
  .duo::after{content:"";position:absolute;inset:0;background:var(--highlight);mix-blend-mode:multiply}
  ```
  Hoặc SVG `feColorMatrix`/`feComponentTransfer` (table values) cho kiểm soát chính xác.
- Blur nền cho ảnh nhỏ: nhân bản ảnh làm nền `filter:blur(40px) brightness(.6) scale(1.2)`, ảnh sắc nét ở trên.
- Grain chống banding: lớp SVG `feTurbulence` opacity .06-.1 phủ toàn canvas.
- Cắt nền chủ thể: PNG trong suốt (từ tool cắt nền) + bóng đổ `filter:drop-shadow(0 30px 40px rgba(0,0,0,.35))`; thêm hình khối/vòng tròn màu phía sau chủ thể tạo chiều sâu.
- Độ phân giải ảnh nguồn >= kích thước hiển thị trên canvas (x2 nếu `--scale 2`).

## 4. Series chiến dịch nhất quán
Mục tiêu: 5-30 ảnh trông như một bộ.
1. Xác định phần **cố định** (locked): lưới, lề, vị trí & cỡ logo, font, bảng màu, kiểu scrim/overlay, kiểu nút CTA, kiểu số thứ tự, khung/viền.
2. Xác định phần **biến thiên**: visual, headline, màu nhấn (chọn từ 3-5 màu phụ định sẵn), số/nhãn.
3. Template nhận dữ liệu qua CSS variables và nội dung tách riêng. Cách đơn giản: một JSON + script Python thay thế `{{placeholder}}` trong template rồi gọi render:
   ```python
   import json, subprocess, pathlib
   tpl = pathlib.Path("assets/poster-template.html").read_text(encoding="utf-8")
   for i, item in enumerate(json.load(open("series.json", encoding="utf-8")), 1):
       html = tpl
       for k, v in item.items():
           html = html.replace("{{%s}}" % k, v)
       p = pathlib.Path(f"out/slide_{i:02d}.html"); p.parent.mkdir(exist_ok=True)
       p.write_text(html, encoding="utf-8")
       subprocess.run(["python", "scripts/render.py", str(p), f"out/slide_{i:02d}.png",
                       "--width", "1080", "--height", "1350"], check=True)
   ```
   (ảnh/tệp trong HTML dùng đường dẫn tương đối tính từ file HTML được sinh ra.)
4. Biến thể kích thước: cùng nội dung, mỗi tỉ lệ một layout riêng (4:5, 1:1, 9:16, 1.91:1) — chỉnh lại vị trí, đừng chỉ scale.
5. Carousel: slide 1 = hook (headline mạnh), giữa = 1 ý/slide, cuối = CTA; thanh tiến trình/số trang cố định; liên kết thị giác giữa các slide (đường/hình kéo liền qua mép) nếu cần "panorama".
6. Kiểm tra: ghép tất cả vào một contact sheet (HTML lưới thu nhỏ) và nhìn tổng thể: nhịp màu, cân bằng chữ/ảnh, không lặp ảnh.

## 5. Đồ họa bổ trợ
- SVG inline cho icon, hình khối, đường cong, mã QR (tạo QR bằng thư viện/tool rồi nhúng SVG; kiểm tra quét được ở kích thước in/thu nhỏ, tối thiểu 20mm hoặc 240px, có quiet zone).
- Sticker/badge ("-30%", "MỚI"): hình tròn/sao, xoay nhẹ, màu nhấn; không quá 1 badge/ảnh.
- Bóng, bo góc: thống nhất 1 bán kính (vd 24px) cho cả series.
