# Thông số nền tảng và chuẩn bị tệp

> **Các con số dưới đây là tham khảo tại thời điểm viết và có thể đã đổi.** Nền tảng sửa hướng dẫn thường xuyên. Trước khi nộp, mở trang hướng dẫn chính thức dành cho người tạo sticker/ emoji của nền tảng đó và đối chiếu. `stickerkit.py specs` in cùng bảng này.

## Bảng tóm tắt (sticker/ emoji tĩnh)

| Nền tảng | Khung | Định dạng | Dung lượng | Số lượng mỗi gói | Ghi chú |
|---|---|---|---|---|---|
| **Telegram** sticker | một cạnh đúng 512 px, cạnh kia <= 512 | PNG/ WebP nền trong suốt | <= 512 KB | tới ~120 | nên có viền trắng và bóng nhẹ; mỗi sticker gắn 1 emoji |
| **Telegram** emoji tuỳ biến | 100 x 100 px | PNG/ WebP | - | tới ~200 | hiện rất nhỏ trong dòng chữ |
| **WhatsApp** | 512 x 512 px | WebP | <= 100 KB | 3-30 | lề ~16 px; ảnh khay 96 x 96 PNG <= 50 KB; đóng gói qua ứng dụng tạo sticker |
| **LINE** | tối đa 370 x 320 px, cạnh chẵn | PNG | <= 1 MB | 8/ 16/ 24/ 32/ 40 | lề ~10 px; ảnh chính 240 x 240; ảnh tab 96 x 74; có duyệt |
| **iMessage** | 300 (nhỏ)/ 408 (vừa)/ 618 (lớn) px vuông | PNG/ APNG/ GIF | <= 500 KB | - | phát hành qua gói sticker trên kho ứng dụng |
| **Discord** sticker | 320 x 320 px | PNG/ APNG | <= 512 KB | theo cấp máy chủ | |
| **Discord** emoji | 128 x 128 px | PNG/ WebP/ GIF | <= 256 KB | theo cấp máy chủ | hiện ~32 px trong dòng chat |
| **Slack** emoji | vuông, 128 x 128 px | PNG/ GIF/ JPG | <= 128 KB | - | hiện ~22-32 px |
| **Twitch** emote | 112, 56, 28 px vuông | PNG | <= 1 MB | theo cấp kênh | hiện 28 px trong chat; có duyệt |

- **Zalo, Messenger, KakaoTalk…**: không có cổng tự đăng công khai giống các nền tảng trên, hoặc chỉ nhận qua chương trình đối tác/ nhà sáng tạo riêng. Liên hệ nền tảng và làm theo bộ thông số họ gửi; đừng suy từ nền tảng khác.
- Khi làm cho nhiều nền tảng: vẽ ở **vector hoặc raster >= 1024 px**, khung vuông, rồi xuất từng cỡ.

## Tệp gốc
- **Vector (SVG/ AI/ Figma)** là tốt nhất: xuất mọi cỡ không nhoè, dùng lại được cho sticker in.
- Raster (Procreate, Photoshop, Krita): canvas vuông >= 1024-2048 px, nền trong suốt, mỗi sticker một tệp/ một lớp nhóm; in sticker thì 300 dpi ở cỡ in thật.
- Tách lớp: nét, màu, viền trắng, chữ - để đổi chữ và làm bản động sau này.
- Đặt tên không dấu, có số thứ tự: `01-chao.png`, `02-cam-on.png`. Thứ tự tệp thường là thứ tự hiển thị - đặt các sticker dùng nhiều nhất lên đầu.

## Nền trong suốt và viền
- Xuất **PNG 32-bit có kênh alpha** (hoặc WebP có alpha). JPG không có nền trong suốt.
- **Rìa lem** (viền trắng/ xám mỏng quanh hình trên nền tối) do tách nền ẩu hoặc xuất với màu nền (matte). Kiểm trên nền tối.
- Viền trắng ngoài: dày đều, bao trọn hình; ở khung 512 px thường 8-16 px (ước lượng). Tạo viền cho một tệp: `illustration-design` (`illu.py`).
- **Lề**: viền không được chạm mép khung - nền tảng có thể cắt hoặc bo. Chừa vài px tới ~16 px tuỳ nền tảng. `stickerkit.py export` tự cắt nền thừa rồi thêm lề; `check` báo khi hình chạm mép.
- Emoji thì ngược lại: lấp sát khung.

## Xuất và dung lượng
```
py scripts/stickerkit.py export <thư mục nguồn> --platform whatsapp --out out/whatsapp
py scripts/stickerkit.py check out/whatsapp --platform whatsapp
```
- `export` giữ tỉ lệ hình, co vừa khung trừ lề, căn giữa. Telegram/ WhatsApp/ Discord/ iMessage ra khung vuông đúng cỡ; LINE ra khung ôm hình (cạnh chẵn, không vượt 370 x 320).
- **Không phóng to** ảnh nhỏ lên cỡ lớn - nhoè. `export` cảnh báo khi nguồn nhỏ hơn cỡ xuất.
- Khi vượt dung lượng:
  - WebP: `export` tự hạ chất lượng; xem lại viền và chuyển sắc sau khi nén.
  - PNG: giảm số màu (PNG-8/ lượng tử hoá màu bằng công cụ nén PNG), bỏ chuyển sắc và nhiễu hạt, đơn giản hoá bóng.
  - Mảng màu phẳng nén tốt hơn nhiều so với tô loang.
- Ảnh phụ theo nền tảng (ảnh khay/ ảnh chính/ ảnh tab/ ảnh bìa): chọn sticker **dễ nhận ra nhất** của bộ, cắt sát mặt, xuất riêng đúng cỡ.

## Xem thử
```
py scripts/stickerkit.py preview out/telegram --out out/preview
```
- Ba nền: sáng, tối, màu. Hình chìm ở nền nào thì sửa viền/ màu.
- Bốn cỡ: 150 px (khi gửi), 64 px (bảng chọn), 32 và 20 px (emoji). Sticker không cần đọc được ở 20 px; emoji thì phải.
- Sau đó **gửi thử thật**: tải bộ lên ở chế độ riêng tư/ thử nghiệm, gửi trong một cuộc trò chuyện trên điện thoại, ở cả giao diện sáng và tối.
- Câu hỏi khi xem: nhận ra cảm xúc trong một giây không? Cả bộ đều cỡ không? Có sticker nào trông như của bộ khác không?

## Sticker động - ghi chú chung
- Mỗi nền tảng một định dạng: ảnh động (APNG, WebP động, GIF), video ngắn nền trong suốt (WebM), hoặc vector động (Lottie/ TGS). Giới hạn thường gặp: thời lượng vài giây, lặp liền, khung vuông cố định, dung lượng rất nhỏ (vài chục tới vài trăm KB).
- Vector động nhẹ nhất nhưng chỉ nhận hình vector và một phần hiệu ứng; không ảnh raster, không hiệu ứng nặng.
- Luôn lấy **thời lượng, số khung/ giây, dung lượng, kích thước** từ hướng dẫn chính thức hiện hành; kiểm bằng công cụ kiểm tra của nền tảng nếu có.
- Dựng chuyển động: `motion-design`.

## Lỗi thường gặp

| Lỗi | Dấu hiệu | Sửa |
|---|---|---|
| Sai kích thước | nền tảng từ chối tệp | xuất lại đúng khung; `check` |
| Vượt dung lượng | từ chối hoặc tải chậm | giảm màu, bỏ chuyển sắc, WebP |
| Không có alpha | sticker có ô nền trắng | xuất PNG/ WebP có kênh trong suốt |
| Rìa lem | viền xám/ trắng bẩn trên nền tối | tách nền lại, xuất không matte |
| Chạm mép | viền bị cắt một bên | thêm lề |
| Hình bé giữa khung | sticker trông teo so với bộ khác | cắt nền thừa, phóng đầy khung (`export`) |
| Lệch cỡ trong bộ | nhân vật lúc to lúc nhỏ | chuẩn hoá theo cỡ đầu nhân vật, không theo khung |
| Chữ không đọc được | chữ thành vệt ở bảng chọn | ít chữ hơn, to hơn, có viền |
| Mất dấu tiếng Việt | dấu dính vào chữ hoặc biến mất | vẽ dấu to hơn, kiểm ở cỡ nhỏ |
| Phóng to từ ảnh nhỏ | nhoè, răng cưa | xuất lại từ gốc lớn/ vector |
