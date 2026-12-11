# Prompt cho tool AI ảnh/video

Tính năng và giới hạn các tool đổi liên tục: dùng nguyên tắc chung dưới đây, thông số cụ thể (độ dài tối đa, cú pháp tham số, giá) kiểm tra lại trên trang tool.

## 1. Công thức prompt
Thứ tự gợi ý (cụm trước có trọng số mạnh hơn ở nhiều tool):

`[Shot size + camera angle] of [SUBJECT: mô tả cụ thể], [ACTION: một hành động rõ], in [SETTING], [CAMERA MOVEMENT], [LENS/DoF], [LIGHTING], [STYLE/medium/film stock], [MOOD/color palette], [aspect ratio / duration]`

Mẫu đầy đủ:
```
Medium close-up, eye level. A young Vietnamese woman in a cream linen shirt
pours coffee into a ceramic cup on a wooden table by a window.
Slow push-in. 50mm lens, shallow depth of field, soft bokeh.
Soft morning window light from the left, warm 3500K, gentle rim light.
Cinematic commercial, subtle film grain, muted warm palette, calm and cozy mood.
9:16 vertical, 5 seconds.
```

Quy tắc:
- Một shot = một chủ thể chính + một hành động + một chuyển động camera. Prompt nhồi nhiều hành động thường hỏng.
- Dùng từ cụ thể, nhìn thấy được (chất liệu, màu, vị trí, hướng sáng); tránh từ trừu tượng ("đẹp", "đỉnh").
- Mô tả chuyển động bằng động từ + tốc độ ("slowly", "steady"), tách chuyển động chủ thể và chuyển động camera.
- Viết prompt bằng tiếng Anh; text Việt thêm ở hậu kỳ.
- Câu ngắn hoặc cụm từ phân tách bằng dấu phẩy; tool kiểu Veo/Sora/Kling hợp văn xuôi mô tả như đạo diễn, Midjourney hợp cụm từ khóa + tham số.

## 2. Theo từng tool (nguyên tắc, kiểm tra lại cú pháp hiện hành)
- **Midjourney**: tạo keyframe/character sheet. Tham số hay dùng: `--ar 9:16`, `--style raw`, `--stylize`, `--chaos`, `--seed`, `--no` (loại trừ), `--cref`/`--sref` (tham chiếu nhân vật/style) hoặc cơ chế Omni/Style Reference của phiên bản mới. Khoá `--seed` + ảnh tham chiếu để giữ nhất quán.
- **Magnific**: upscale/refine ảnh keyframe, thêm chi tiết/độ nét; đừng để creativity cao làm đổi gương mặt/sản phẩm; upscale sau khi chốt ảnh.
- **Runway / Kling / Luma / Pika**: image-to-video ổn định hơn text-to-video. Đưa keyframe làm khung đầu (và khung cuối nếu tool hỗ trợ), prompt chỉ mô tả chuyển động + camera. Motion brush/camera control (nếu có) cho hướng di chuyển.
- **Veo / Sora**: hiểu văn xuôi dài, có thể sinh kèm âm thanh/lời thoại (tuỳ phiên bản); mô tả cảnh như kịch bản quay: chủ thể, hành động, camera, ánh sáng, âm thanh, thời lượng. Ghi lời thoại trong ngoặc nếu tool hỗ trợ.
- **Chữ/logo/sản phẩm thật**: không phụ thuộc AI; chèn ở hậu kỳ.

## 3. Giữ nhất quán nhân vật/style giữa các shot
1. **Character sheet** (trước hết): một ảnh/bộ ảnh nhân vật (mặt trước, 3/4, nghiêng, toàn thân) nền trung tính, cùng trang phục. Dùng làm ảnh tham chiếu cho mọi shot.
2. **Khối mô tả cố định (character block)**: viết một đoạn mô tả nhân vật y hệt (tuổi, tóc, trang phục, phụ kiện, màu) và dán nguyên văn vào mọi prompt.
3. **Style block cố định**: một đoạn cho ánh sáng + màu + chất liệu + film look, dán nguyên văn vào mọi prompt. Nếu có `--sref`/style reference thì dùng chung một ảnh.
4. **Seed + cùng model/phiên bản** trong cả dự án; không đổi model giữa chừng.
5. **Keyframe-first**: sinh ảnh tĩnh từng shot từ cùng tham chiếu, duyệt, rồi mới chạy image-to-video.
6. **Bảng màu & trang phục** ghi trong storyboard; số lượng nhân vật trong cảnh tối thiểu.
7. Ghép nhân vật xuyên shot bằng cắt nhanh/ cận cảnh chi tiết (tay, vật dụng) để che sai lệch nhỏ; sửa mặt/da ở hậu kỳ nếu cần (face swap chỉ dùng với người đã đồng ý/chính chủ).
8. Chạy nhiều lần (3-4 biến thể/shot), chọn bản tốt; chấp nhận không hoàn hảo.

## 4. Negative prompt
Dùng khi tool có ô negative hoặc `--no`. Bộ mặc định rút gọn:
```
text, watermark, logo, subtitles, extra fingers, deformed hands, distorted face,
extra limbs, blurry, low resolution, jpeg artifacts, oversaturated, flicker,
morphing, duplicate subject, cropped, bad anatomy
```
Thêm theo ngữ cảnh: `harsh shadows` (cảnh mềm), `cartoon` (cần photoreal), `photorealistic` (cần illustration), `camera shake` (cần ổn định), `fast motion` (cần chậm). Với tool không có negative: diễn đạt tích cực ("clean background, steady camera, no text") ở cuối prompt. Đừng liệt kê quá dài; cái loại trừ nên liên quan đến lỗi thực tế đã gặp.

## 5. Giới hạn thực tế của AI video (lên kế hoạch tránh)
- Thời lượng mỗi clip ngắn (thường vài đến vài chục giây tuỳ tool): chia shot 3-8s.
- Dễ lỗi: bàn tay/ngón, chữ trong cảnh, vật thể xuyên nhau, nhiều nhân vật tương tác, chuyển động nhanh phức tạp, vật phẩm có logo, kích thước/tỉ lệ sản phẩm.
- Lip-sync/đối thoại: dùng tool chuyên dụng hoặc quay thật nếu quan trọng.
- Luôn làm shot an toàn dự phòng (cutaway chi tiết, B-roll) để che clip hỏng.

## 6. Mẫu "prompt pack" cho mỗi shot (định dạng giao)
```
SHOT 03 | 9:16 | 5s
Tool: Midjourney (keyframe) -> Kling (image-to-video)
Keyframe prompt: <character block> + <action/setting> + <style block> --ar 9:16 --seed 1234
Video prompt: <chuyển động chủ thể>, <camera movement + tốc độ>, <thời lượng>
Negative: <rút gọn mục 4>
Nhất quán: tham chiếu character_sheet_v1.png, style_ref_v1.png
Hậu kỳ: chèn logo + text "..." ở 0:03-0:05
```

## 7. Khung ảnh sang video: điểm cần nhớ
- Khung hình tỉ lệ khớp tỉ lệ xuất (đừng crop từ 16:9 sang 9:16 nếu chủ thể nằm lệch).
- Chừa không gian cho chữ (negative space) ngay từ prompt: "empty space in upper third for text".
- Chuẩn bị lát cắt: sinh dư 1-2 giây đầu/cuối mỗi clip để dựng.
- Tôn trọng bản quyền/đạo đức: không mô phỏng người thật nổi tiếng, không bắt chước tác giả còn sống chỉ đích danh, ghi rõ nội dung do AI tạo nếu nền tảng/luật yêu cầu.
