# Prompt cho tool AI ảnh (khi cần visual chính)

Áp dụng cho Magnific (Mystic / upscaler), Midjourney, GPT image, Flux, Imagen... Tên tính năng/tham số thay đổi theo phiên bản; xem tài liệu tool khi cần tham số chính xác.

## Khi nào dùng AI
Dùng cho: nền, texture, đối tượng/cảnh minh họa, key visual ý tưởng, mockup bối cảnh. Không dùng cho: chữ cần chính xác (tiếng Việt, giá, SĐT), logo, mã QR, sản phẩm thật cần đúng chi tiết (dùng ảnh thật + cắt nền, AI chỉ tạo bối cảnh). Luôn dựng chữ/logo bằng HTML sau.

## Công thức prompt
`[chủ thể + hành động] + [bối cảnh] + [phong cách/chất liệu] + [ánh sáng] + [góc máy/ống kính] + [bảng màu] + [bố cục/khoảng trống] + [chất lượng] + [loại trừ]`

Phần "bố cục" quan trọng nhất cho thiết kế: nói rõ chừa chỗ cho chữ.
- "subject on the right third, large clean negative space on the left for headline"
- "centered subject, empty dark gradient area at the bottom 35%"
- "flat lay, top-down, uniform background, plenty of margin around"

Ví dụ (poster khuyến mãi cà phê, 4:5):
```
A glass of iced coffee with condensation, dramatic splash of milk, on a warm terracotta
background, soft studio side lighting, shallow depth of field, 85mm lens, palette of
terracotta, cream and deep brown, subject in the lower right, large clean negative space
in the upper left for headline text, high-end commercial food photography, no text, no logo
--ar 4:5
```

## Tỉ lệ & kích thước
- Sinh đúng tỉ lệ đích (4:5, 1:1, 9:16, 16:9, 1.91:1) để khỏi crop; Midjourney `--ar 4:5`; GPT image chọn size gần nhất (1024x1536 dọc, 1536x1024 ngang, 1024x1024), Flux/khác theo tool.
- Cần độ phân giải cao (poster in, A3): sinh -> upscale (Magnific Upscaler / Topaz / Real-ESRGAN). Magnific: Creativity thấp (0-2) + HDR thấp để giữ nguyên chi tiết, tăng dần nếu cần thêm chi tiết; tránh Creativity cao với khuôn mặt/chữ trên bao bì; Resemblance cao khi phải giữ giống ảnh gốc. Poster A3 @300dpi cần ~3508x4961; ảnh 1024x1536 -> upscale 4x.
- Kiểm tra đặc tính file: PNG/JPG, sRGB.

## Phong cách nhất quán trong series
- Cố định một "style block" chèn vào mọi prompt: ví dụ `soft grain, matte film look, muted pastel palette (#F2E3D5, #D96846, #2B2A33), flat even lighting`.
- Midjourney: `--sref <URL ảnh tham chiếu>` + `--seed`; `--cref` (hoặc omni-reference ở bản mới) cho nhân vật nhất quán; style-reference/moodboard. GPT image: tải ảnh tham chiếu và nói "same style, palette and lighting as reference". Magnific Mystic: dùng Style reference / Structure reference.
- Đổi chủ thể, giữ nguyên câu mô tả style, ánh sáng, góc máy.

## Prompt phủ định / loại trừ
Midjourney: `--no text, watermark, logo, extra fingers`. Tool khác: thêm câu "no text, no letters, no watermark, no logo, no distorted hands". Vẫn kiểm tra thủ công.

## Chỉnh sửa
- Mở rộng canvas (outpaint) để lấy thêm khoảng trống cho chữ; chỉnh vùng (inpaint) để sửa tay/mặt/đồ vật; xóa chữ AI sinh nhầm bằng inpaint.
- Cắt nền: tool remove background -> PNG trong suốt -> đặt vào HTML.

## Prompt cho thumbnail YouTube
- Khuôn mặt biểu cảm rõ (nếu có), chủ thể cực lớn, nền đơn giản tương phản, 2-3 màu bão hòa; chừa 1/3 để chữ; kiểm tra ở kích thước 168x94.

## Pháp lý & đạo đức
- Kiểm tra điều khoản thương mại của tool (gói trả phí thường mới cho dùng thương mại).
- Không tạo người thật/nhân vật công chúng/thương hiệu có bản quyền; không dùng ảnh người thật làm "khách hàng/nhân chứng" giả. Một số nền tảng yêu cầu gắn nhãn nội dung AI (Meta, TikTok, YouTube có công cụ khai báo); nhắc người dùng khai báo khi ảnh trông chân thực.
- Lưu prompt + seed + tool/phiên bản cùng file nguồn để tái lập.

## Quy trình bàn giao ảnh AI vào layout
1. Sinh 4-8 biến thể, chọn 1-2 theo tiêu chí: chừa chỗ chữ, màu hợp bảng màu, không lỗi chi tiết.
2. Upscale/chỉnh nếu cần, lưu `assets/` dạng JPG 90 (nền) hoặc PNG (cắt nền).
3. Đưa vào HTML bằng `object-fit:cover`; áp overlay/duotone nếu cần đồng bộ màu series.
4. Render và kiểm tra checklist ở SKILL.md.
