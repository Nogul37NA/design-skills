# Sản xuất pixel art: hoạt ảnh, tile, UI, xuất file

## Hoạt ảnh sprite
| Hoạt ảnh | Frame | fps | Ghi chú |
|---|---|---|---|
| Idle (đứng thở) | 2-4 | 2-4 | Thân lên xuống 1 pixel; đủ để "sống" |
| Walk | 4-6 | 8-10 | 2 tư thế chạm đất + 2 tư thế qua; đầu nhún nhẹ |
| Run | 6-8 | 10-12 | Nghiêng người, bước dài |
| Jump | 3-4 | 6-10 | Nén, bật, đỉnh, rơi, đáp |
| Attack | 3-6 | 12 | Chuẩn bị chậm, va chạm nhanh, thu về |
| Hit/Hurt | 1-2 | n/a | Nháy trắng/ đỏ, lùi 1-2 pixel |
| Death | 4-8 | 8 | Tan biến hoặc đổ xuống |
| Hiệu ứng (nổ, chớp) | 3-6 | 12-15 | Mở rộng nhanh, tan chậm |
- **Giữ điểm tựa** (chân, tâm): cố định vị trí chân giữa các frame; sprite không trượt.
- **Giữ hình bao** gần giống: `check` hiển thị lệch bao giữa các frame; lệch nhiều thì chủ đích.
- **Squash & stretch** nhẹ ở 16-32 px bằng 1 pixel co giãn (xem `assets/slime.pxl`).
- **Chuyển động thứ cấp** (tóc, đuôi, vải): trễ 1 frame so với thân.
- **Sub-pixel animation**: thay đổi màu pixel lân cận để tạo cảm giác chuyển động nhỏ hơn 1 pixel (lung linh ngọn lửa, thở).
- **Timing**: giữ frame lâu hơn ở tư thế quan trọng; frame chuyển nhanh.
- **Vòng lặp mượt**: frame cuối dẫn về frame đầu; dùng `GIF` xem ở tốc độ thật.
- Xem `assets/lantern.pxl`: 3 frame ngọn nến chỉ đổi 8-10 pixel.

## Sprite sheet và dữ liệu
- Xếp frame theo hàng (`--cols N` cho nhiều cột); ô đều nhau, không khoảng cách; nền trong suốt.
- `_sheet.json` ghi `frame_w, frame_h, fps`, từng frame `{name,x,y,w,h}`; engine đọc dễ (Godot, Unity, Phaser, custom).
- Đặt tên frame: `<hoatanh>_<so>` (`walk_0`, `walk_1`). Một hoạt ảnh một `.pxl` hoặc nhiều frame trong cùng một file rồi chia sheet.
- Thêm padding/extrude 1 pixel nếu engine dùng filter tuyến tính (tránh viền lạ); đặt filter về **Nearest**.

## Tile và tileset
- Kích thước tile: 8, 16, 32 px (chọn một cho cả game; tỉ lệ nhân vật = 1-2 tile).
- **Tile liền mạch (seamless)**: viền trái = viền phải, trên = dưới; thử bằng cách xếp 3x3 để thấy đường nối.
- **Autotile**: 16 tile (4-bit) hoặc 47 tile (8-bit) cho đường/đất nối nhau; vẽ góc trong, góc ngoài, cạnh, đầu cụt.
- **Biến thể**: 3-4 biến thể của tile nền (cỏ có hoa, đá nứt) để phá lặp lại.
- Mặt phẳng trên (top) sáng hơn mặt đứng (side); nền cảnh nhạt hơn tiền cảnh để không tranh.
- Chiều sâu: 3 lớp (xa, giữa, gần); xa ít bão hoà, thiên xanh; gần đậm, bão hoà hơn.

## UI và chữ pixel
- **Nút/ khung**: viền 1-2 pixel, bóng sáng trên-trái, bóng tối dưới-phải; trạng thái hover/ nhấn đổi 1-2 màu.
- **Icon HUD** (tim, sao, xu): 8x8 hoặc 16x16, rõ ở nền cảnh bất kỳ; viền tối.
- **Font pixel**: phải kiểm **tiếng Việt** (Ắ Ệ Ữ Ợ Ẳ ắ ệ ữ ợ ẳ). Nhiều font pixel (Press Start 2P, Silkscreen) **không có dấu tiếng Việt** đầy đủ; kiểm từng font bằng chuỗi này, hoặc tự vẽ bộ chữ có dấu (dấu thanh 2-3 pixel trên lưới 8x12).
- Dấu tiếng Việt trên lưới nhỏ: cần chiều cao thêm 3-4 pixel phía trên chữ; line-height tối thiểu 1.5 lần cỡ chữ ở 8 px.
- Cỡ chữ pixel là bội số nguyên của ô lưới gốc (8, 16, 24...); không cỡ lẻ.
- Không dùng chữ pixel cho đoạn dài; chỉ tiêu đề, nhãn, số.

## Xuất file
| Đích | Định dạng | Cách |
|---|---|---|
| Game engine | PNG sheet 1x + JSON | `_sheet.png`, `_sheet.json`; filter Nearest |
| Đăng mạng xã hội/ xem | PNG phóng nguyên 8x-16x | `_sheet@16x.png`; kích thước vuông 1080 nếu cần: phóng đến nguyên gần nhất rồi thêm nền |
| Hoạt ảnh | GIF nền trong suốt hoặc có nền | `@Nx.gif`; ghi chú GIF 256 màu không thành vấn đề với pixel art |
| Web | PNG + CSS | `image-rendering: pixelated; width: calc(16px * 4)` |
| In (sticker, áo, poster) | Phóng nguyên đến >= 300 dpi ở kích thước in | Ví dụ 16 px -> 100 mm: mỗi pixel 6.25 mm; xuất PNG 1600 px hoặc dùng SVG vuông (mỗi pixel = 1 rect) |
| Favicon/ icon app | 16, 32, 48, 180 px | Vẽ riêng ở từng kích thước nhỏ (không thu từ lớn) |
- **Luôn phóng bằng nearest-neighbor**, số nguyên; kích thước cuối là bội của gốc.
- Không nén JPG (làm bẩn pixel); dùng PNG/GIF/WebP lossless.
- Giao kèm file `.pxl` nguồn: sửa pixel bằng chữ rất nhanh.

## Web và CSS
```css
.pixel { image-rendering: pixelated; image-rendering: crisp-edges; }
.sprite { width: 64px; height: 64px; background: url(slime_sheet.png) 0 0 / 128px 64px; image-rendering: pixelated;
          animation: walk .6s steps(2) infinite; }
@keyframes walk { to { background-position: -128px 0; } }
```
- Canvas: `ctx.imageSmoothingEnabled = false` trước khi `drawImage`.
- Đặt kích thước canvas là bội của sprite; xử lý devicePixelRatio bằng số nguyên.
- Giảm chuyển động: tôn trọng `prefers-reduced-motion` (tạm dừng hoạt ảnh).

## Đề tài Việt Nam (gợi ý)
- **Tết**: đèn lồng, bánh chưng, hoa mai/đào, phong bao lì xì, pháo, con giáp (xem `assets/lantern.pxl`).
- **Ẩm thực**: bát phở, bánh mì, cà phê phin, nón lá, ly trà đá, trái cây; 16x16 mỗi món, cùng palette ấm.
- **Phong cảnh**: ruộng bậc thang, thuyền, cầu, phố cổ, mái ngói, tre, hoa sen.
- **Hoạ tiết**: trống đồng (vòng đồng tâm, tia sáng), sóng nước, Đông Hồ (khối màu phẳng, viền đen): hợp pixel vì phẳng.
- Màu: đỏ son, vàng nghệ, xanh lá, chàm; dùng palette đã giới hạn, đừng bão hoà hết.
- Tôn trọng chất liệu văn hoá/ tôn giáo; không biếm hoạ biểu tượng linh thiêng.

## Sản phẩm dẫn xuất
- **Bộ icon/ emoji pixel**: 12-24 icon cùng lưới, cùng ramp, cùng viền.
- **Avatar pixel**: 32x32 hoặc 64x64, nền màu phẳng, chọn palette 8 màu; kiểm nhận ra ở 64 px.
- **Sticker pack**: 8-12 sticker cùng nhân vật, nền trong suốt, viền trắng 1 px ngoài (hợp chat).
- **Poster/ banner**: cảnh pixel làm nền, chữ rõ; phóng nguyên đến khổ in.
- **Game jam kit**: nhân vật, 3 quái, tileset 16x16, HUD, 1 nhạc nền (ngoài skill này).
