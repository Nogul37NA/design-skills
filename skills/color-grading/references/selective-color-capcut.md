# Chỉ màu (Selective Color) & Chỉnh màu nhanh trên CapCut

Bổ sung quy trình chỉnh màu thực chiến cho video ngắn (TikTok/ Reels) trong CapCut: **chỉ màu** (giữ 1 tông màu nổi trên nền đen trắng) và **chỉnh màu cân bằng nhanh** cho ảnh/ clip chân dung.

## 1. Kỹ thuật Chỉ màu (Selective Color)
Mục tiêu: hạ toàn bộ nền về đen trắng, chỉ giữ lại 1 màu chủ đạo (áo đỏ, váy vàng, hoa, sản phẩm) để hút mắt ngay 3 giây đầu.

### Cách làm tay trong CapCut (*HSL*)
1. Chọn clip → **Điều chỉnh (Adjust)** → **HSL**.
2. Kéo **Độ bão hoà (Saturation)** về `-100` cho **tất cả các kênh màu** ngoại trừ kênh màu muốn giữ (ví dụ: giữ Đỏ thì để nguyên Đỏ, kéo Cam/ Vàng/ Lục/ Lam/ Tím/ Hồng về `-100`).
3. Tại kênh màu giữ lại: tăng **Độ bão hoà** `+15` đến `+35`, chỉnh nhẹ **Độ sáng (Luminance)** `-5` đến `+10` cho màu sâu và không bị rực giả.
4. **Bảo vệ màu da (rất hay lỗi):** nếu giữ màu Đỏ mà da mặt cũng bị đỏ theo, dùng **Mặt nạ (Mask)** khoanh vùng trang phục/ sản phẩm trên lớp phủ (Overlay) thay vì áp toàn khung, hoặc chuyển sang DaVinci dùng Qualifier tách đúng dải Hue hẹp.
5. **Tạo chuyển cảnh quét chỉ màu:** nhân đôi clip gốc đưa lên lớp phủ, áp chỉ màu cho lớp trên, đặt **Mặt nạ tách (Split Mask)** kéo *Làm mờ viền (Feather)* `10-20%`, đặt 2 keyframe quét ngang khung hình. *(Chạy tự động bằng lệnh: `video-effects/scripts/fxkit.py colorthread --mode select --hue 0 --span 18`.)*

## 2. Công thức Chỉnh màu nhanh cho video chân dung ngoài trời
Thứ tự chỉnh trong mục **Điều chỉnh (Adjust)** của CapCut để hình trong, da tự nhiên, không ám vàng/ bệt tối:
1. **Phơi sáng / Độ sáng:** chỉnh vừa đủ để khuôn mặt nằm khoảng 55-65% độ sáng, không cháy vùng trời.
2. **Tương phản (Contrast):** `+8` đến `+15` để tách chủ thể khỏi phông nền.
3. **Vùng sáng (Highlights) & Vùng tối (Shadows):** kéo Highlights `-10` đến `-25` cứu chi tiết bầu trời/ áo trắng; nâng Shadows `+10` đến `+20` mở chi tiết tóc/ áo tối.
4. **Nhiệt độ (Temp) & Sắc thái (Tint):** ảnh bị ám vàng nắng thì kéo Temp về âm nhẹ (`-5` đến `-12`); da bị ám xanh lá dưới tán cây thì kéo Tint sang dương nhẹ (`+4` đến `+8`).
5. **HSL cho da (kênh Cam):** giảm bão hoà Cam `-5` đến `-10`, tăng độ sáng Cam `+8` đến `+15` giúp da sáng mịn tự nhiên.
6. **Độ sắc nét (Sharpen):** `+15` đến `+30` (không kéo quá `+50` gây viền gai trắng quanh tóc).
