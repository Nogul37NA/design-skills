---
name: video-storyboard
description: "Tiền kỳ video trước khi quay hoặc tạo bằng AI: brief, 2-3 concept, kịch bản (hook, AIDA/ PAS, lời đọc, chữ trên hình), shot list, storyboard từng cảnh, prompt ảnh/ video AI (Kling, Veo, Sora, Runway, Midjourney, Magnific), nhạc, phụ đề. Luôn dùng khi lên storyboard, shot list, kịch bản quay, prompt video AI cho quảng cáo, giới thiệu công ty, TVC."
---

# Video Storyboard - tiền kỳ video ngắn

Skill anh em: `design-foundations` (nền: màu, type, grid, brand), `web-landing-design`, `motion-design` (làm animation/After Effects/code motion), `social-visual-design` (ảnh/carousel tĩnh). Skill này dừng ở tiền kỳ: ý tưởng -> kịch bản -> shot list -> storyboard -> prompt. Cần dựng/animate thật thì chuyển sang `motion-design`; cần brand token thì đọc `design-foundations`.

## Khi nào đọc file nào

| Việc | Đọc |
|---|---|
| Viết hook, kịch bản, VO, on-screen text, chọn AIDA/PAS/biến thể | `references/script-formulas.md` |
| Lập shot list, chọn shot size, góc máy, camera movement, ánh sáng, nhịp dựng, nhạc, phụ đề | `references/shot-language.md` |
| Viết prompt cho Midjourney/Runway/Kling/Veo/Sora/Magnific, giữ nhất quán, negative prompt | `references/ai-video-prompts.md` |
| Xuất storyboard dạng lưới xem/in | `assets/storyboard-template.html` |

Chỉ đọc file cần cho bước đang làm; không nạp cả ba một lượt.

## Quy trình (làm tuần tự, chốt từng bước với người dùng)

### Bước 1 - Brief (hỏi tối đa 6 câu, thiếu thì tự giả định và ghi rõ giả định)
1. Sản phẩm/thông điệp chính (một câu). Một video = một thông điệp.
2. Đối tượng xem + bối cảnh xem (feed lướt không tiếng? web hero? hội thảo?).
3. Mục tiêu: nhận biết / click / mua / hiểu sản phẩm. Một CTA duy nhất.
4. Nền tảng + tỉ lệ + thời lượng (xem bảng spec bên dưới).
5. Tone/brand: tính từ (3 từ), màu, font, nhân vật, thứ cấm.
6. Nguồn lực: quay thật, stock, hay 100% AI/motion; ngân sách; deadline; có VO/nhạc/mặt người không.

Ghi brief thành khối "Brief 1 trang" (bảng 2 cột) rồi mới sang bước 2.

### Bước 2 - Concept (đưa 2-3 hướng khác nhau thật sự)
Mỗi hướng gồm: tên, big idea một câu, vì sao hợp đối tượng, hook 3 giây đầu, tone/visual, ưu-nhược (chi phí, rủi ro), mood reference bằng chữ. Các hướng phải khác về cấu trúc (vd: demo trực tiếp / câu chuyện nhân vật / ẩn dụ hình ảnh / before-after / POV), không chỉ khác màu. Nêu 1 hướng khuyến nghị kèm lý do. Chờ người dùng chọn rồi mới viết kịch bản.

### Bước 3 - Kịch bản
Đọc `references/script-formulas.md`. Quy tắc cứng:
- **Hook trong 3 giây đầu** (với feed: khung hình đầu đã phải có chuyển động/xung đột/con số). Viết 3 biến thể hook, chọn 1.
- Chọn khung: AIDA (nhận biết -> quan tâm -> muốn -> hành động) cho quảng cáo/brand; PAS (Problem-Agitate-Solution) cho sản phẩm giải quyết nỗi đau; khác (Before-After-Bridge, Demo-led, Story) xem file tham chiếu.
- Viết hai cột song song: hình (visual) và tiếng (VO / SFX / nhạc), kèm **on-screen text** riêng.
- Tốc độ VO tiếng Việt: khoảng 2.5-3 từ/giây (nói rõ, đọc quảng cáo) - 15s ~ 37-45 từ. Đếm từ để khớp thời lượng.
- On-screen text: tối đa 6-8 từ/dòng, 1 ý/khung, đọc được trong 1-2 giây.
- Thiết kế cho xem **không bật tiếng**: ý chính phải đọc được qua hình + text/phụ đề.
- Kết bằng CTA + logo/URL giữ >= 1.5-2 giây.

### Bước 4 - Shot list
Đọc `references/shot-language.md`. Xuất bảng Markdown, mỗi shot một dòng:

| # | Cảnh/Mô tả | Thời lượng | Shot size | Góc máy | Camera movement | Ánh sáng | Âm thanh (VO/SFX/nhạc) | On-screen text | Ghi chú |
|---|---|---|---|---|---|---|---|---|---|

Kiểm tra: tổng thời lượng = thời lượng mục tiêu; trung bình mỗi shot theo bảng nhịp trong `shot-language.md`; không hai shot liền kề cùng size + cùng góc (tránh jump cut ngoài ý muốn); có shot "đệm" (cutaway, close-up chi tiết) để dựng linh hoạt; hệ số gạch chéo 180 độ và hướng nhìn nhất quán.

### Bước 5 - Storyboard
- Mỗi shot = một khung: mô tả hình (chủ thể, vị trí trong khung, hướng chuyển động, mũi tên camera), thời lượng, VO, on-screen text, ghi chú.
- Nếu người dùng muốn xem/in: sao chép `assets/storyboard-template.html`, điền dữ liệu các khung (sửa mảng `SHOTS` ở đầu thẻ `<script>`, đổi `ratio` giữa `16:9` / `9:16` / `1:1` / `4:5`), lưu cạnh dự án (đề xuất `storyboard-<tên>.html`). Không cần build; mở bằng trình duyệt, in A4 ngang.
- Ô hình có thể để trống (phác tay) hoặc dán ảnh AI (trường `img`). Không bịa ảnh; nếu chưa có ảnh, hiện placeholder kèm mô tả.

### Bước 6 - Prompt cho tool AI (khi dùng AI tạo ảnh/video)
Đọc `references/ai-video-prompts.md`. Quy trình khuyến nghị: tạo **ảnh keyframe** từng shot (Midjourney/Magnific/ảnh AI) với "character & style sheet" cố định -> đưa keyframe vào image-to-video (Runway/Kling/Veo/Sora) -> dựng. Mỗi shot xuất: prompt chính, negative prompt, thông số (aspect ratio, duration, camera), ghi chú nhất quán. Prompt viết tiếng Anh (tool hiểu tốt nhất), giữ text hiển thị tiếng Việt cho khâu hậu kỳ, đừng nhờ AI vẽ chữ Việt có dấu.

### Bước 7 - Hậu kỳ: nhịp dựng, nhạc, phụ đề
Chi tiết trong `shot-language.md` (mục Nhịp dựng, Nhạc & âm thanh, Phụ đề tiếng Việt). Tóm tắt: cắt theo beat nhạc; sắp xếp năng lượng (hook mạnh -> hạ nhẹ -> cao trào -> CTA); phụ đề tiếng Việt có dấu đầy đủ, font hỗ trợ Unicode tiếng Việt, nằm trong safe zone của nền tảng.

### Bước 8 - Checklist trước khi giao
Chạy checklist cuối file này và báo lại mục nào chưa đạt.

## Bảng spec nhanh (kiểm tra lại giới hạn hiện hành của nền tảng khi giao)

| Nền tảng/dạng | Tỉ lệ | Thời lượng thường dùng | Ghi chú |
|---|---|---|---|
| TikTok / Reels / Shorts | 9:16 (1080x1920) | 7-30s (hook <= 3s) | chừa safe zone trên ~14%, dưới ~20-25% cho UI, phải 120-150px |
| Facebook/IG feed | 4:5 hoặc 1:1 | 6-15s | xem không tiếng là chính, text/phụ đề bắt buộc |
| YouTube / web hero / ads ngang | 16:9 (1920x1080) | 15-60s (hero loop 6-12s) | bumper 6s, pre-roll 15s |
| Video sản phẩm / explainer | 16:9 | 45-120s | cấu trúc PAS + demo, có chương |

Safe zone là ước lượng; luôn để chữ quan trọng cách mép >= 5% và tránh vùng nút UI.

## Định dạng đầu ra mặc định
Trả theo thứ tự: Brief -> Concept -> Kịch bản (bảng 2 cột) -> Shot list (bảng) -> Storyboard (danh sách khung hoặc file HTML) -> Prompt pack. Chỉ xuất các phần người dùng cần; dừng chờ duyệt sau Bước 2 và sau Bước 3. Dùng tiếng Việt cho nội dung, giữ nguyên thuật ngữ Anh (hook, VO, shot, CTA, B-roll, keyframe, negative prompt...).

## Nguyên tắc
- Một video = một thông điệp = một CTA. Cắt mọi cảnh không phục vụ thông điệp.
- Ưu tiên khả thi: mỗi shot phải quay/sinh được với nguồn lực đã nêu. AI video hiện tốt với shot ngắn 3-8 giây, chuyển động đơn giản; tránh cảnh dài nhiều nhân vật tương tác, tay-ngón phức tạp, chữ trong cảnh, logo chính xác (làm ở hậu kỳ).
- Sản phẩm/logo/bao bì thật: ghép ở hậu kỳ từ file gốc, không để AI vẽ lại.
- Không dùng người nổi tiếng, thương hiệu khác, nhạc có bản quyền ngoài ý muốn; ghi rõ nguồn nhạc/ảnh và giấy phép.
- Con số hiệu năng, ưu đãi, tuyên bố y tế/tài chính: lấy từ brief người dùng, đừng tự bịa.
- Công cụ AI đổi nhanh: tên tính năng/giới hạn trong `ai-video-prompts.md` là nguyên tắc chung; nếu cần thông số cụ thể (độ dài tối đa, giá), nói rõ cần kiểm tra lại trên trang tool.

## Checklist trước khi giao
- [ ] Brief có 1 thông điệp, 1 mục tiêu, 1 CTA, nền tảng + tỉ lệ + thời lượng.
- [ ] Hook trong 3 giây đầu; có >= 2 biến thể hook để A/B.
- [ ] Hiểu được khi tắt tiếng (hình + text/phụ đề).
- [ ] Số từ VO khớp thời lượng (2.5-3 từ/giây, 15s = 37-45 từ); không câu nào dài hơn shot của nó.
- [ ] Tổng thời lượng shot list = thời lượng mục tiêu; mỗi shot có size, góc, movement, ánh sáng, âm thanh.
- [ ] CTA + logo/URL xuất hiện >= 1.5-2s ở cuối, nằm ngoài vùng UI.
- [ ] Chữ nằm trong safe zone; tương phản chữ/nền đủ; font có dấu tiếng Việt đúng.
- [ ] Phụ đề tiếng Việt: <= 2 dòng, ~35-42 ký tự/dòng, ngắt theo nghĩa, đúng chính tả/dấu.
- [ ] Prompt AI: nhất quán nhân vật/style (character sheet, seed/reference), negative prompt, đúng aspect ratio.
- [ ] Logo/sản phẩm/chữ ghép hậu kỳ từ file gốc, không do AI vẽ.
- [ ] Nhạc/ảnh/font có giấy phép; ghi nguồn.
- [ ] Số liệu/ưu đãi/tuyên bố đã được người dùng xác nhận.
- [ ] Storyboard HTML mở được, in được (A4 ngang), khung đúng tỉ lệ.
