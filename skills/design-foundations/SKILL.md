---
name: design-foundations
description: "Nguyên tắc thiết kế nền cho mọi sản phẩm hình ảnh: quy trình (brief, hướng thẩm mỹ, 2-3 phương án), typography, màu, bố cục, lưới, khoảng trắng, design token, checklist tự chấm, tránh kiểu thiết kế AI na ná nhau. Luôn dùng khi góp ý/ chấm một thiết kế (kể cả ảnh, poster người dùng đưa sẵn), hỏi nguyên tắc màu - chữ - bố cục, hoặc làm nền cho các skill thiết kế khác."
---

# Design Foundations

Skill nền cho mọi sản phẩm thị giác. Các skill anh em (web-landing-design, motion-design, social-visual-design, video-storyboard) kế thừa các nguyên tắc ở đây; khi làm việc đó, áp dụng skill này trước rồi mới sang skill chuyên biệt.

Mục tiêu: sản phẩm có chủ ý, nhất quán, dễ đọc, có cá tính riêng - không phải "mẫu mặc định".

## Khi nào đọc file nào

Đọc SKILL.md này trước. Chỉ mở file `references/` khi cần đúng phần đó:

| Cần làm | Đọc |
|---|---|
| Chọn font, cặp font, thang cỡ chữ, line-height, tiếng Việt | `references/typography.md` |
| Dựng palette, tỉ lệ 60-30-10, contrast, dark mode | `references/color.md` |
| Lưới 8pt, grid 12 cột, spacing, phân cấp, design tokens | `references/layout-tokens.md` |
| Tự chấm, critique, kiểm tra trước khi giao, lỗi "AI-looking" | `references/critique-checklist.md` |
| Review nhiều góc nhìn (hội đồng 5 vai) trước khi giao ảnh/motion | `references/review-panel.md` |
| Cần file token để dán vào dự án | `assets/tokens.css` |

## Engine chung (thư mục `tools/` của bộ skill)

Bộ skill có thư mục `tools/` ở gốc (cạnh `skills/`; cài dạng plugin thì ở `${CLAUDE_PLUGIN_ROOT}/tools`). Nếu tìm thấy thì dùng engine thay vì tự viết script xuất riêng:
- Trang HTML nạp `tools/scene-runtime.js` và gọi `Scene({ duration, fps, poster, formats, themes, safe, setup, render })`.
  Một file nguồn cho nhiều định dạng (`?format=story|post`) và theme (`?theme=`); xem thử bằng `?debug` (safe zone + đồng hồ), `?t=3.2` (dừng ở giây 3.2).
- `py tools/design.py check <thư mục>` — chấm lỗi đo được (contrast trên điểm ảnh thật, chữ ra ngoài safe zone/khung, font dự phòng cho ký tự có dấu, cỡ chữ tối thiểu, số font/bo góc/bóng, thang cỡ chữ) và xuất ảnh review: gốc · làm mờ · xám · cỡ feed · 8 khoảnh khắc video. **Chạy trước khi giao; phải 0 lỗi ❌**, rồi tự xem ảnh review.
- `py tools/design.py review <thư mục>` — `check` + số liệu cho **hội đồng 5 vai** (hook giây đầu, đoạn đứng im, màu nền, cỡ feed, cá nhân hoá) → `_check/review.md`. **Bắt buộc trước khi giao**: điền phiếu theo `references/review-panel.md`, trình bày điểm + việc sửa ưu tiên.
- `py tools/design.py export <thư mục> [--still] [--gif] [--audio nhac.mp3] [--set from=… --tag ten]` — xuất JPG/PNG/MP4 cho mọi định dạng × theme vào `export/`; `--set` truyền tham số cá nhân hoá khai trong `Scene({ params })`.
- Mẫu tham khảo đầy đủ: `examples/tet-2027/index.html` (gốc bộ skill).
- Lệnh `py …` trong mọi skill là cách gọi trên Windows; trên macOS/ Linux dùng `python3 …`. Script cần trình duyệt tự thử Edge → Chrome → Chromium; nếu không mở được, cài `python3 -m playwright install chromium` hoặc đặt `DESIGN_BROWSER`.

## Quy trình bắt buộc

Không nhảy thẳng vào làm. Đi theo 4 bước; bước nhỏ thì rút gọn nhưng không bỏ.

### Bước 1 - Brief (hỏi hoặc tự suy ra, ghi lại thành 6 dòng)
1. Mục đích: người xem phải làm/nhớ/cảm thấy gì sau khi xem?
2. Đối tượng: ai, ngữ cảnh xem (điện thoại/máy tính, vội/kỹ, ngôn ngữ).
3. Nội dung thật: tiêu đề, copy, ảnh, số liệu có sẵn. Dùng nội dung thật; không lorem ipsum nếu tránh được.
4. Thương hiệu: logo, màu, font, giọng điệu có sẵn; đối thủ/tham chiếu yêu thích hoặc ghét.
5. Ràng buộc: kích thước/định dạng, nền tảng, deadline, công nghệ.
6. Thước đo thành công: một hành động chính (CTA) hoặc một thông điệp chính.

Thiếu thông tin: nếu không hỏi được, nêu giả định rõ ràng và tiếp tục. Chỉ hỏi những câu thay đổi hướng đi (tối đa 3-5 câu).

### Bước 2 - Hướng nghệ thuật (moodboard bằng chữ)
Viết trước khi thiết kế, ngắn gọn:
- 3 tính từ định hướng (ví dụ: "ấm, tinh gọn, đáng tin") và 1 tính từ cấm (ví dụ: "ồn ào").
- Tham chiếu: 2-3 phong cách/ngành thực tế (editorial tạp chí, Swiss/International, brutalist mềm, bao bì thủ công, fintech tối giản...). Nói rõ lấy gì từ mỗi cái.
- Typography: font tiêu đề + font nội dung + vai trò.
- Màu: 1 màu chủ đạo, 1 màu nhấn, nền, chữ - kèm giá trị hex.
- Hình ảnh/hình khối: ảnh chụp, minh hoạ, icon nét, hình học, texture; mật độ.
- Cảm giác bố cục: thoáng/dày, đối xứng/lệch, lưới chặt/tự do.
- Một "ý tưởng lớn" (signature move): một chi tiết đáng nhớ duy nhất (ví dụ: chữ khổng lồ cắt cạnh, một màu nhấn duy nhất xuất hiện đúng 1 lần mỗi màn hình).

### Bước 3 - 2-3 phương án
Đưa 2-3 hướng khác nhau thật sự (khác về bố cục + font + màu, không chỉ đổi màu). Mỗi phương án: tên, 2 dòng mô tả, wireframe chữ hoặc bản dựng nhanh, ưu/nhược. Nêu phương án khuyến nghị và lý do bám theo brief. Nếu người dùng yêu cầu một bản duy nhất, vẫn nội bộ cân nhắc 2-3 hướng rồi chọn một và nói lý do chọn.

### Bước 4 - Tinh chỉnh
Sau khi chọn: khoá tokens (`assets/tokens.css`), dựng đầy đủ, rồi chạy `references/critique-checklist.md`. Sửa tới khi qua hết mục "bắt buộc". Giao kèm: tóm tắt quyết định thiết kế (font, màu, lưới) trong ≤ 8 dòng và các điểm còn mở.

## Nguyên tắc cốt lõi (tóm tắt, chi tiết ở references)

### Phân cấp thị giác
- Mỗi màn hình có đúng 1 điểm nhìn đầu tiên, 1 điểm thứ hai, phần còn lại lùi xuống. Tạo phân cấp bằng: kích thước, độ đậm, tương phản, khoảng trắng, vị trí - dùng tối đa 2-3 đòn bẩy cùng lúc, đừng dùng cả 5.
- Test nheo mắt: làm mờ/thu nhỏ - vẫn thấy ra tiêu đề và CTA không?
- Một CTA chính mỗi khu vực. CTA phụ phải rõ ràng yếu hơn (outline/text link).

### Typography (xem `references/typography.md`)
- Tối đa 2 họ font (thường 1 họ nhiều weight là đủ). Chọn font có subset `vietnamese` đầy đủ dấu.
- Thang cỡ chữ theo tỉ lệ (1.2-1.333), nội dung thân bài 16-18px web, line-height thân 1.5-1.65, tiêu đề lớn 1.1-1.2.
- Độ dài dòng 45-75 ký tự (tiếng Việt ưu tiên 50-70).
- Tiếng Việt: dấu chồng cao nên line-height tiêu đề display/headline 1.1-1.2 (không dưới 1.1 khi nhiều dòng có dấu), letter-spacing không âm hơn -0.02em; kiểm tra chữ in hoa có dấu (Ắ, Ệ, Ổ) không bị cắt.

### Màu (xem `references/color.md`)
- 60-30-10: 60% nền/trung tính, 30% màu phụ/bề mặt, 10% màu nhấn.
- Chữ thân bài tương phản ≥ 4.5:1 (WCAG AA), chữ lớn (≥ 24px hoặc ≥ 18.66px đậm) và thành phần UI ≥ 3:1. Không dùng màu làm tín hiệu duy nhất.
- Trung tính có hơi ngả sắc của thương hiệu thay vì xám thuần; tránh #000 trên #fff thô nếu muốn mềm hơn (ví dụ #111827 trên #FAFAF8).
- Dark mode: không đảo ngược mù quáng; nền #0F1115-#16181D, giảm độ bão hoà màu nhấn, dùng độ sáng bề mặt thay bóng đổ để thể hiện chiều sâu.

### Layout (xem `references/layout-tokens.md`)
- Lưới 8pt: mọi khoảng cách, kích thước nút/ô là bội của 8 (cho phép 4 cho chi tiết nhỏ). Chữ dùng baseline 4.
- Grid 12 cột desktop (container 1120-1280px, gutter 24-32), 8 cột tablet, 4 cột mobile (margin 16-24).
- Khoảng trắng là công cụ: khoảng cách giữa nhóm lớn hơn gần gấp đôi khoảng cách trong nhóm (luật gần gũi). Section dọc 80-160px desktop, 48-80px mobile.
- Căn lề: chọn một trục (thường trái) và bám. Căn giữa chỉ cho khối ngắn (hero, tiêu đề section, quote).

### Design tokens (xem `assets/tokens.css`)
- Đặt mọi giá trị lặp lại vào CSS variables: màu (primitive → semantic), cỡ chữ, spacing, radius, shadow, motion. Component chỉ dùng semantic token (`--color-text`, `--color-surface`), không dùng hex trực tiếp.
- Khi giao cho skill khác (web/motion/social/video), truyền kèm bộ token đã chốt để cả bộ nhất quán.

## Lỗi "trông như AI làm" cần tránh
Danh sách đầy đủ ở `references/critique-checklist.md`. Các lỗi chí mạng:
- Gradient tím-xanh/tím-hồng làm mặc định; nền gradient mesh sến.
- Emoji thay icon hoặc rải trong tiêu đề, bullet.
- Căn giữa mọi thứ, mọi section cùng một công thức (tiêu đề giữa + 3 thẻ bằng nhau).
- Thẻ bo góc lớn + bóng đổ dày + viền sáng ở khắp nơi (card-itis).
- Font mặc định hệ thống không chủ ý, hoặc 3-4 font khác nhau.
- Copy sáo rỗng ("Giải pháp toàn diện", "Nâng tầm trải nghiệm") - dùng thông tin cụ thể, con số thật.
- Số liệu/logo/testimonial bịa; ảnh stock chung chung. Nếu chưa có, đánh dấu placeholder rõ ràng và nói với người dùng.
- Icon lộn xộn nhiều style; lưới đều tăm tắp 3x2 không có nhấn mạnh.

Nguyên tắc thay thế: ra quyết định cụ thể, hạn chế (ít màu, ít font, ít hiệu ứng), và có một ý tưởng đặc trưng.

## Quy tắc làm việc

1. Luôn ghi quyết định thiết kế bằng chữ trước khi viết code/ra ảnh (bước 2), nhưng đừng viết dài; ưu tiên bản dựng thật.
2. Làm thật, không mô tả suông: tạo file HTML/CSS/SVG/ảnh/storyboard cụ thể theo yêu cầu, dùng tokens.
3. Dùng Google Fonts qua `<link>` hoặc `@import` (display=swap; API css2 tự chia theo unicode-range nên không cần tham số `subset`); luôn khai báo fallback stack.
4. Responsive là mặc định: kiểm tra 360, 768, 1280px (hoặc các khung hình của nền tảng đích).
5. Accessible là mặc định: tương phản, cỡ chữ tối thiểu, focus state nhìn thấy, `prefers-reduced-motion`, alt text.
6. Khi sửa thiết kế có sẵn: tôn trọng hệ thống hiện có trước (font, màu, spacing), chỉ đề xuất đổi khi có lý do rõ.
7. Trước khi giao: chạy `references/critique-checklist.md`, ghi điểm tự chấm và các mục chưa đạt.
8. Chỉ tạo file trong phạm vi được giao; không cài đặt, không đưa dịch vụ bên ngoài vào nếu chưa được yêu cầu.

## Định dạng giao
- Tóm tắt thiết kế (≤ 8 dòng): hướng nghệ thuật, font, palette (hex), lưới.
- Sản phẩm (file/đường dẫn).
- Điểm tự chấm theo checklist (/100) + 1-3 việc nên làm tiếp.
