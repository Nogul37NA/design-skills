---
name: pixel-art-design
description: "Pixel art: sprite, nhân vật, vật phẩm, icon, tile và tileset, nền, UI game, chữ pixel tiếng Việt, hoạt ảnh sprite; lưới 8-64 px, palette hạn chế, shading, dithering; dựng từ file .pxl ra PNG/ sprite sheet/ GIF. Luôn dùng khi vẽ pixel art, sprite, game retro."
---

# Pixel Art Design

Pixel art là nghệ thuật của **ràng buộc**: ít pixel, ít màu, mỗi pixel đều có chủ ý. Skill nền: `design-foundations` (tư duy thiết kế, review). Chuyển động UI/video: `motion-design`. Hoạ tiết truyền thống Việt, minh hoạ nghệ thuật rộng hơn: khi có skill nghệ thuật; ở đây chỉ phần pixel.

## Khi nào đọc file nào
- Kỹ thuật vẽ: lưới, palette, hue shift, viền, dithering, cụm pixel, lỗi hay gặp: `references/fundamentals.md`
- Hoạt ảnh, tileset, UI/chữ pixel, hợp với game engine, web/CSS, in/merch, đề tài Việt: `references/production.md`
- Dựng và kiểm: `scripts/pixelart.py` (render, check, palette); ví dụ: `assets/slime.pxl`, `assets/lantern.pxl`

## Quy trình (theo thứ tự)
1. **Brief gọn** (một lượt, thiếu mới hỏi): vật/nhân vật là gì và cảm xúc; dùng ở đâu (game, avatar, icon web, sticker, in); **kích thước thật** (px) và **độ nhìn** (nhìn thẳng/3-4/ngang); số màu hoặc phong cách tham chiếu (Game Boy, NES, PICO-8, 16-bit); có hoạt ảnh không và bao nhiêu frame; nền trong suốt hay có cảnh.
2. **Chọn lưới nhỏ nhất đủ ý**: 8x8 (icon rất nhỏ), 16x16 (vật phẩm/nhân vật nhỏ), 32x32 (nhân vật chi tiết), 48-64 (nhân vật lớn/chân dung). Lưới càng nhỏ càng cần **đọc được hình bóng (silhouette)**.
3. **Chọn palette trước khi vẽ** (`fundamentals.md`): 4-16 màu; dùng palette mở có sẵn (`pixelart.py palette --list`) hoặc tự đặt có hue shift. Ghi vào đầu file `.pxl`.
4. **Silhouette -> mảng màu -> bóng sáng tối -> chi tiết -> viền**. Kiểm silhouette ở màu đen đặc trước khi tô.
5. **Viết file `.pxl`** (mỗi ký tự = 1 pixel, mọi frame cùng kích thước). Chạy:
   ```
   py scripts/pixelart.py check  nhan-vat.pxl
   py scripts/pixelart.py render nhan-vat.pxl --scale 16 --out ./ra --fps 6 --bg "#566c86"
   ```
   Xem PNG phóng đại và **thu nhỏ về kích thước thật** (1x, 2x). Sửa pixel, chạy lại; lặp nhiều vòng.
6. **Hoạt ảnh** (nếu có): vẽ frame khoá, kiểm chuyển động bằng GIF, đồng bộ kích thước và điểm tựa (chân) giữa các frame.
7. **Xuất**: sprite sheet 1x + JSON (dùng cho game), PNG phóng đại nguyên (xem/đăng), GIF (chia sẻ). Không bao giờ phóng bằng nội suy.
8. **Chạy checklist** cuối file.

## Nguyên tắc cốt lõi
- **Silhouette trước.** Nếu tô đen đặc mà không nhận ra là gì thì chi tiết bên trong vô nghĩa.
- **Mỗi pixel có lý do.** Không có pixel trang trí lẻ loi; mỗi pixel thuộc một cụm (cluster) rõ ràng. `check` báo pixel lẻ để xem có phải nhiễu không (mắt/đốm sáng cố ý thì chấp nhận).
- **Palette nhỏ, có kế hoạch.** Mỗi vật 3-5 màu (tối, giữa, sáng + viền + nhấn); tái sử dụng màu giữa các vật để cả bộ thống nhất.
- **Hue shift thay vì chỉ đổi độ sáng**: bóng ngả lạnh/tím, sáng ngả ấm/vàng; không dùng đen thuần `#000` và trắng thuần cho tất cả.
- **Một nguồn sáng**, nhất quán trong cả bộ (thường từ trên-trái).
- **Đường nét sạch**: tránh "jaggies" (răng cưa không đều) và "doubles" (đường dày 2 pixel ở chỗ chéo); đường thẳng/ đường cong theo bước đều (1-1-1, 2-2-2, 3-2-1...).
- **Không nội suy, không xoay tuỳ ý, không đổi kích thước lẻ**: chỉ phóng nguyên (2x, 3x, 4x...). Xoay vài độ làm vỡ pixel: vẽ lại bằng tay.
- **Dithering tiết chế**: dùng cho chuyển sắc ở vùng lớn; vật nhỏ thường không cần.
- **Một độ phân giải pixel cho cả cảnh**: không trộn pixel to với pixel nhỏ trong cùng một ảnh (mixels), trừ khi cố ý.
- **Kiểm trên nền thật** (sáng/tối/cảnh): viền và màu phải đọc được.
- **Bản quyền**: không chép nhân vật/ sprite thương hiệu có sẵn (Mario, Pokémon...); palette mở (PICO-8, Sweetie 16, Game Boy) dùng được; ghi nguồn palette nếu giấy phép yêu cầu.
- **Hợp với đích**: avatar cần nhận ra ở 64 px; icon web cần rõ ở 16-32 px; sticker in cần độ phân giải khi phóng (xem `production.md`).

## Công cụ
`scripts/pixelart.py` (chỉ thư viện chuẩn; GIF cần ffmpeg):
- `render`: PNG từng frame phóng nguyên, sprite sheet 1x, sheet phóng, `_sheet.json` (toạ độ frame, fps), GIF nền trong suốt; `--outline "#hex"` thêm viền 1 px; `--bg` tô nền để xem.
- `check`: số màu, pixel lẻ, frame lệch hình bao, màu khai nhưng không dùng; cảnh báo > 16 màu.
- `palette`: `--list` các palette mở; `palette sweetie-16 --pxl` in khối palette dán vào `.pxl`.
Chuyển ảnh có sẵn sang pixel art tự động (downscale + lượng tử hoá) chưa có trong script: khi cần, giảm xuống kích thước nhỏ bằng nearest-neighbor rồi **vẽ tay lại** để sửa; nói rõ giới hạn này với người dùng.

## Checklist trước khi giao
- [ ] Kích thước lưới đúng brief; silhouette đọc được ở 1x.
- [ ] Palette <= số màu đã chọn (`check`); không màu thừa; không đen/trắng thuần vô ý.
- [ ] Nguồn sáng nhất quán; hue shift có chủ ý.
- [ ] Không pixel lẻ vô nghĩa, không jaggies/doubles rõ ràng.
- [ ] Hoạt ảnh: cùng kích thước, điểm tựa ổn định, vòng lặp mượt; thử ở tốc độ thật.
- [ ] Xuất đúng: nearest, phóng nguyên; sheet 1x + JSON; không mờ biên.
- [ ] Đã xem trên nền sáng/tối và ở cỡ nhỏ nhất sẽ dùng.
- [ ] Không chép tài sản có bản quyền; ghi nguồn palette nếu cần.
- [ ] Tên file rõ: `vat_pheptinh_frame.png`, kèm file `.pxl` nguồn để người dùng sửa.
