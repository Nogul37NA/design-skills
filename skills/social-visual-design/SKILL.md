---
name: social-visual-design
description: "Ảnh mạng xã hội, banner, poster, key visual, thumbnail bằng HTML/CSS hoặc SVG, xuất PNG/ JPG đúng cỡ: post Facebook/ Instagram, story, ảnh bìa fanpage, thumbnail YouTube, Zalo OA, Shopee; bảng cỡ và vùng an toàn. Luôn dùng khi làm ảnh đăng mạng xã hội, poster, banner (không phải quảng cáo trả phí nhiều cỡ - xem display-ads)."
---

# Social Visual Design

Thiết kế ảnh tĩnh cho mạng xã hội / banner / poster bằng HTML/CSS (hoặc SVG), xuất PNG/JPG đúng pixel. Skill nền: `design-foundations` (màu, type scale, spacing, grid) — đọc nó trước nếu chưa có brand/design tokens. Skill anh em: `web-landing-design` (trang web), `motion-design` (animation), `video-storyboard` (video). Việc chuyển động/video không làm ở đây.

## Khi nào đọc file nào
- Cần kích thước, safe zone, dung lượng tối đa của một nền tảng -> đọc `references/sizes.md`.
- Dựng layout poster/banner, chọn font tiếng Việt, overlay/duotone, series nhiều biến thể -> đọc `references/layouts.md`.
- Cần visual chính từ AI (Magnific, Midjourney, GPT image, ...) hoặc xử lý ảnh AI trước khi đưa vào layout -> đọc `references/ai-image-prompts.md`.
- Cần xuất file -> dùng `scripts/render.py`; bắt đầu từ `assets/poster-template.html`.

## Quy trình (làm theo thứ tự)
1. **Brief ngắn** (hỏi nếu thiếu, tối đa 1 lượt): mục tiêu (bán hàng / nhận diện / sự kiện), nền tảng + định dạng, nội dung chữ chính xác (headline, info, CTA), logo + màu + font brand, ảnh có sẵn hay cần tạo, có cần series không.
2. **Chọn kích thước** từ `references/sizes.md`. Một file HTML = một kích thước. Nhiều nền tảng -> nhiều file HTML từ cùng một template, không scale một file cho mọi nơi.
3. **Chốt hệ thống thiết kế**: 1 font display + 1 font body (tối đa 2 family), 1 màu chủ đạo + 1 màu nhấn + neutral, spacing theo bội số 8. Khai báo bằng CSS variables ở `:root`.
4. **Chuẩn bị visual**: ảnh có sẵn (kiểm tra độ phân giải >= kích thước hiển thị, ưu tiên 2x) hoặc tạo bằng AI (xem `references/ai-image-prompts.md`). Không để AI sinh chữ cần chính xác (tiếng Việt, giá, SĐT); chữ luôn dựng bằng HTML.
5. **Dựng layout** từ `assets/poster-template.html`: canvas cố định `width/height` bằng px, `overflow:hidden`, mọi thứ định vị trong canvas. Không dùng `vw/vh`, không responsive, không scrollbar.
6. **Kiểm tra safe zone** (bật `.debug` overlay trong template) rồi xem thử bằng screenshot.
7. **Xuất** bằng `scripts/render.py`, mở file kết quả xem lại ở 100% và thu nhỏ (kích thước thumbnail/feed thật).
8. **Chạy checklist** cuối file này trước khi giao.

## Engine chung (thư mục `tools/` của bộ skill)

Bộ skill có thư mục `tools/` ở gốc (cạnh `skills/`; cài dạng plugin thì ở `${CLAUDE_PLUGIN_ROOT}/tools`). Nếu tìm thấy thì dùng engine thay vì tự viết script xuất riêng:
- Trang HTML nạp `tools/scene-runtime.js` và gọi `Scene({ duration, fps, poster, formats, themes, safe, setup, render })`.
  Một file nguồn cho nhiều định dạng (`?format=story|post`) và theme (`?theme=`); xem thử bằng `?debug` (safe zone + đồng hồ), `?t=3.2` (dừng ở giây 3.2).
- `py tools/design.py check <thư mục>` — chấm lỗi đo được (contrast trên điểm ảnh thật, chữ ra ngoài safe zone/khung, font dự phòng cho ký tự có dấu, cỡ chữ tối thiểu, số font/bo góc/bóng, thang cỡ chữ) và xuất ảnh review: gốc · làm mờ · xám · cỡ feed · 8 khoảnh khắc video. **Chạy trước khi giao; phải 0 lỗi ❌**, rồi tự xem ảnh review.
- `py tools/design.py review <thư mục>` — `check` + số liệu cho hội đồng 5 vai; bắt buộc trước khi giao, quy trình ở `design-foundations/references/review-panel.md`.
- `py tools/design.py export <thư mục> [--still] [--gif] [--audio nhac.mp3] [--set from=… --tag ten]` — xuất JPG/PNG/MP4 cho mọi định dạng × theme vào `export/`.
- Mẫu tham khảo đầy đủ: `examples/tet-2027/index.html` (gốc bộ skill).

## Nguyên tắc cốt lõi
- **Một thông điệp, một điểm nhìn đầu tiên.** Người xem lướt dưới 2 giây: headline đọc được ở kích thước ~300px rộng (thu nhỏ thử để kiểm tra).
- **Phân cấp** (poster): headline -> visual -> info -> CTA/logo. Tối đa 3 cấp cỡ chữ chính; tỉ lệ cấp liền kề >= 1.5x.
- **Chữ tối thiểu** trên canvas 1080 rộng: headline >= 72px, body >= 32px, chú thích/ pháp lý >= 24px. Canvas 1920x1080 (thumbnail 1280x720): headline >= 96px.
- **Contrast** chữ/nền >= 4.5:1 (chữ lớn >= 3:1). Chữ trên ảnh: bắt buộc có overlay gradient hoặc scrim, không đặt thẳng lên vùng ảnh nhiễu.
- **Safe zone** theo nền tảng (UI đè lên ảnh: tên, nút, caption). Chữ + logo + CTA nằm trong safe zone; chỉ background được phép tràn.
- **Tiếng Việt**: `line-height` 1.1-1.2 cho headline (không dưới 1.1 khi nhiều dòng có dấu), >= 1.4 cho body; `padding` trên/dưới cho dòng có dấu; không `overflow:hidden` sát chữ; `letter-spacing` không âm hơn -0.02em; kiểm tra font có đủ subset `vietnamese` (xem `references/layouts.md`).
- **Font**: nhúng cục bộ (`@font-face` + file trong thư mục) hoặc Google Fonts link; render phải đợi `document.fonts.ready` (script đã làm). Nếu offline mà font không tải được -> chữ rơi về font hệ thống, phải phát hiện và sửa.
- **Ảnh**: dùng `object-fit:cover` + `object-position` chọn tiêu điểm; không kéo méo; ảnh nền nặng nên nén trước (JPG ~ 85) để render nhanh.
- **Số liệu/giá/SĐT/ngày** copy nguyên văn từ brief, không tự sửa; đọc lại sau khi render.
- **Màu in**: poster in -> xuất 300dpi, thêm bleed 3mm, ghi chú CMYK (trình duyệt chỉ ra RGB; nhờ nhà in/Photoshop chuyển nếu cần màu chuẩn).

## Series chiến dịch
Tạo 1 template, đổi dữ liệu bằng biến (CSS variables + `data-*`/JSON), mỗi biến thể là một file HTML hoặc một query param. Giữ cố định: lưới, vị trí logo, font, bảng màu, kiểu overlay, kiểu nút CTA. Chỉ đổi: ảnh/visual, headline, màu nhấn (nếu có hệ màu phụ), số thứ tự. Chi tiết ở `references/layouts.md` mục "Series".

## Xuất ảnh (tóm tắt)
```
python scripts/render.py input.html out.png --width 1080 --height 1350
python scripts/render.py input.html out.jpg --width 1200 --height 630 --quality 90
python scripts/render.py input.html out.png --width 2480 --height 3508 --scale 1   # A4 300dpi: canvas CSS thật 2480x3508
```
- `--scale 2` xuất gấp đôi pixel (canvas 1080 -> file 2160) — chỉ dùng khi nền tảng nhận ảnh lớn hơn; mặc định 1 để ra đúng pixel yêu cầu.
- Script in kích thước file đầu ra thật; kiểm tra khớp yêu cầu và dung lượng (YouTube thumbnail < 2MB, v.v. xem sizes.md).
- Cài đặt (làm bởi người dùng, skill không tự cài): `pip install playwright` rồi `playwright install chromium`. Nếu không có Playwright: Chrome headless
  `chrome --headless --screenshot=out.png --window-size=1080,1350 --hide-scrollbars file:///.../in.html` (có thể lệch vài px thanh viền; ưu tiên script).

## Checklist trước khi giao
- [ ] Kích thước pixel đúng bảng nền tảng; định dạng (PNG cho chữ sắc nét/logo, JPG cho ảnh nhiều chi tiết) và dung lượng trong giới hạn.
- [ ] Chữ, logo, CTA nằm trong safe zone; không bị UI nền tảng che (kiểm tra overlay debug).
- [ ] Headline đọc được khi thu nhỏ còn ~300px rộng; chỉ có 1 điểm nhìn đầu tiên.
- [ ] Dấu tiếng Việt không bị cắt/chồng dòng (xem kỹ chữ có dấu mũ + dấu thanh như "Ế", "Ợ", "Ữ"); đúng chính tả, đúng số liệu/giá/SĐT/ngày so với brief.
- [ ] Contrast chữ đạt chuẩn; chữ trên ảnh có overlay.
- [ ] Font hiển thị đúng (không rơi về font hệ thống); không còn placeholder, không có chữ lorem.
- [ ] Ảnh không vỡ/méo/mờ; ảnh AI đã kiểm tra tay/chữ/logo giả; quyền sử dụng ảnh/font hợp lệ.
- [ ] Logo đúng phiên bản (nền sáng/tối), đủ khoảng trống quanh logo.
- [ ] Series: các biến thể cùng lưới, cùng vị trí logo/CTA; đặt cạnh nhau thấy là một bộ.
- [ ] Tên file rõ ràng: `chiendich_nenTang_kichThuoc_v01.png`; giao kèm file HTML nguồn nếu người dùng cần sửa.
