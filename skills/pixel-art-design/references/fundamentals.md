# Kỹ thuật pixel art

## Chọn lưới
| Lưới | Hợp với | Ghi chú |
|---|---|---|
| 8x8 | Icon rất nhỏ, ký tự, tile nền | Chỉ ý chính; mắt có thể 1 pixel |
| 16x16 | Vật phẩm, quái nhỏ, nhân vật NES, favicon, emoji | Phổ biến nhất; silhouette quyết định |
| 24x24 / 32x32 | Nhân vật có biểu cảm, vũ khí, icon chi tiết | Có chỗ cho 3 mức sáng + chi tiết |
| 48x48 / 64x64 | Chân dung, boss, nhân vật lớn | Cần kế hoạch palette và cụm chi tiết |
| 128+ | Nền cảnh, minh hoạ lớn | Làm theo lớp, tile; dễ lạc khối |
- Dùng **lưới chẵn** cho vật đối xứng (tâm ở giữa 2 pixel) hoặc **lưới lẻ** (tâm là 1 pixel). Chọn trước.
- Chừa 1 pixel đệm quanh sprite nếu sẽ có viền hoặc hiệu ứng.
- Nhân vật người: đầu chiếm 1/3 đến 1/2 chiều cao (chibi) ở 16-32 px; tỉ lệ thật chỉ hợp lưới lớn.

## Palette
- **Số màu**: bắt đầu bằng 4 (Game Boy), 8-16 (hầu hết dự án); 32 (cảnh phức tạp). Ít màu hơn thường đẹp hơn.
- **Palette mở có sẵn** (script `pixelart.py palette --list`):
  - PICO-8 (16 màu, bão hoà rực), Sweetie 16 (16 màu, CC0, ấm đẹp, dễ dùng), Game Boy 4 màu (xanh lá).
  - Có thể tải thêm (Lospec) nhưng kiểm giấy phép.
- **Xây ramp màu** (dãy tối -> sáng cho một vật): 3-4 bước; mỗi bước **đổi hue và độ bão hoà**, không chỉ độ sáng.
  | Vật | Tối (bóng) | Giữa | Sáng |
  |---|---|---|---|
  | Da | nâu đỏ tím | cam da | vàng kem |
  | Cỏ/lá | xanh lam đậm | xanh lá | xanh vàng |
  | Đỏ | tím đỏ | đỏ | cam |
  | Đá | xanh xám tím | xám | kem xám |
- **Màu chia sẻ**: dùng chung một ramp cho nhiều vật (bóng tím chung) để cả bộ ăn nhau.
- **Viền**: không dùng đen thuần; chọn màu rất tối của palette (`#1a1c2c`), hoặc viền màu theo vật (selective outline).
- **Tương phản**: nền sáng -> sprite đậm hơn; nền tối -> sprite sáng hơn; kiểm bằng ảnh xám.
- **Kiểm tra bằng ảnh xám**: chuyển xám, hình vẫn đọc rõ thì giá trị (value) tốt.

## Silhouette và hình khối
1. Tô **một màu** để kiểm hình bóng; mắt người nhận ra trong 1 giây.
2. Thêm **điểm nhận diện** ở rìa (sừng, tai, đuôi, vũ khí) thay vì chi tiết bên trong.
3. Bất đối xứng nhẹ cho sống động (nghiêng đầu, lệch tay), trừ khi cố ý nghiêm trang.
4. Hình khối gốc: tròn, vuông, tam giác; tròn = thân thiện, vuông = vững, tam giác = nguy hiểm.

## Viền (outline)
| Kiểu | Mô tả | Hợp khi |
|---|---|---|
| Viền ngoài đặc | 1 pixel màu tối quanh vật | Sprite game, cần tách khỏi nền; `--outline` trong script |
| Viền chọn lọc (selective) | Viền tối ở phía bóng, nhạt/không viền ở phía sáng | Nhìn mềm, tinh tế, nền tối vừa |
| Viền màu theo vùng (colored) | Viền cùng hue nhưng tối hơn vùng bên trong | Phong cách hiện đại, nhẹ |
| Không viền (lineless) | Chỉ khối màu | Cảnh/nền, icon tối giản |
- Tránh "viền đôi" ở chỗ chéo (hai pixel dày chồng).
- Viền ngoài + shading bên trong: kiểm tra pixel viền không ăn vào hình ở chỗ nhỏ.

## Shading
- **Nguồn sáng** trên-trái: mặt sáng hướng trên-trái, bóng dưới-phải; thêm **sáng phản chiếu** (rim light) 1 pixel ở rìa bóng nếu cần.
- Mỗi vật tối đa 3 mức (tối, giữa, sáng) + 1 điểm nhấn (specular) ở lưới nhỏ.
- Bóng theo **khối** (vòng cung theo hình), không theo đường chéo thẳng.
- Bóng đổ xuống đất (drop shadow): một elip tối, nửa trong suốt hoặc màu bóng chung, dưới chân.
- **Không** dùng nhiều màu gần nhau chỉ khác chút ít (banding): gộp thành một.

## Cụm pixel, đường nét, anti-aliasing
- **Cụm (cluster)**: nhóm pixel cùng màu liền nhau; mắt thấy mảng, không thấy chấm. Tránh rải 1-2 pixel khắp nơi.
- **Đường thẳng/cong sạch**: bước đều. Đường thẳng góc 26.57° (2:1) và 45° là "pixel perfect"; tránh bậc thang lộn xộn.
- **Jaggies**: bước khác nhau ở một đoạn (1-1-2-1): sửa bằng cách làm đều.
- **Anti-aliasing thủ công**: thêm 1 pixel màu trung gian ở bậc thang để mịn; chỉ khi cần, dùng ít; nền thay đổi thì AA sai.
- **Banding**: các dải màu song song cùng độ rộng: phá bằng đổi độ rộng hoặc dithering.
- **Pillow shading** (bóng từ tâm ra rìa, không có nguồn sáng): lỗi hay gặp, tránh.

## Dithering
- **Ordered (Bayer 2x2, checker)**: mẫu bàn cờ giữa hai màu để tạo màu trung gian; đều, "retro".
- **Dither dải**: chuyển từ sáng sang tối bằng 3-4 mẫu mật độ khác nhau (25%, 50%, 75%).
- **Nên dùng**: bầu trời, đá, nền lớn, bóng mềm. **Không nên**: nhân vật nhỏ, da, mặt, chi tiết dưới 16 px.
- Dithering phải **nhất quán** (cùng mẫu cho cùng loại bề mặt) và đồng pha với lưới.
- Khi phóng 4x trở lên, dithering làm hình rối: chọn hoặc dùng mẫu thưa hơn.

## Chi tiết khuôn mặt (16-32 px)
- Mắt: 1 pixel đen (hoặc 2 pixel), có thể 1 pixel trắng "lấp lánh" cho dễ thương.
- Miệng: 1-2 pixel; biểu cảm bằng độ nghiêng.
- Má hồng, tàn nhang: 1-2 pixel màu ấm.
- Đừng thêm mũi nếu không cần; bóng đổ dưới mũi/cằm đủ.

## Lỗi hay gặp
1. Silhouette mờ, chi tiết nhiều mà hình bóng không rõ.
2. Quá nhiều màu, không có ramp; trộn nhiều tông không ăn nhau.
3. Viền đen thuần trên nền tối, mất hình.
4. Pillow shading, banding, jaggies, viền đôi.
5. Dither dày trên nhân vật nhỏ.
6. Xoay/ phóng bằng nội suy: pixel bị mờ, kích thước pixel không đều.
7. Mixels (trộn pixel to nhỏ trong một ảnh).
8. Frame hoạt ảnh lệch điểm tựa: nhân vật "trượt".
9. Bóng đổ khác hướng giữa các vật.
10. Không thử ở kích thước thật.

## Tham khảo nhanh: bảng ramp (hex) dùng trong Sweetie 16
Tối nhất `#1a1c2c` -> `#333c57` -> `#566c86` -> `#94b0c2` -> `#f4f4f4` (xanh xám).
Ấm: `#5d275d` -> `#b13e53` -> `#ef7d57` -> `#ffcd75`. Xanh lá: `#257179` -> `#38b764` -> `#a7f070`. Xanh dương: `#29366f` -> `#3b5dc9` -> `#41a6f6` -> `#73eff7`.
Đây là palette mở của GrafxKid (CC0); nguồn: Lospec.
