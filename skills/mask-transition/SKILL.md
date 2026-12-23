---
name: mask-transition
description: "Nối nhiều clip, ảnh bằng chuyển cảnh mặt nạ theo nhạc: vật chính cảnh sau bay vào đè lên cảnh trước, khe gương xoay sau lưng nhân vật, màn hình chia mảnh, viền trắng quét, bốn góc bật, xoay, vệt mực loang, đồng hồ quả lắc, chớp mắt, bóng người cháy, quét chấm sáng lên màu, rèm sọc. Ra MP4 hoặc dự án CapCut giữ clip gốc. Dùng khi cần chuyển cảnh, transition, hiệu ứng mặt nạ, lồng khung, nối clip."
---

# Chuyển cảnh bằng mặt nạ

`scripts/maskkit.py` nhận cả chuỗi clip, đặt chỗ cắt đúng phách và dựng chuyển cảnh cho từng chỗ nối. Clip cảnh sau vẫn chạy trong lúc mở, không bị đứng hình.

Liên quan: `beat-sync-editing` (cả video nhiều kiểu nhịp, tua ngược, rung), `video-effects` (`tear`, `slice`, `cube`, `ring`, `blink`: một đoạn lẻ ra MP4), `kinetic-text-video` (`matte`: hoa văn mở màn có chữ), `sound-design`.

## Chọn kiểu

| Kiểu | Trông như | Dài | Nhịp cảnh hợp |
|---|---|---|---|
| `jump` | vật chính của cảnh sau được cắt rời, bay từ ngoài vào, đáp đúng chỗ, rồi nền mới hiện ra | 0,27s | 0,4-0,6s, cắt dồn |
| `wipe` | vạch trắng mảnh xoay quanh góc dưới phải, quét nhanh | 0,27s | 0,4s trở lên |
| `mirror` | khe gương xoay một vòng sau lưng nhân vật, trong khe nháy các cảnh khác, nhân vật mới trồi lên | 2,4s | từ 2,6s |
| `panels` | chủ thể mới ra trước, nền bật từng mảnh, mỗi mảnh loé xám trắng một khung hình, đường nối đen | 0,45-0,65s | từ 1s |
| `corners` | bốn góc bật bốn cảnh sau lưng nhân vật đang đứng hình | 2 phách | từ 2s |
| `settle` | ảnh loá sáng, nghiêng, phóng to rồi về thăng bằng, cuối cảnh tối về đen | 0,27s | 0,6s, ảnh tĩnh |
| `watch` | đồng hồ quả quýt treo xích đung đưa suốt video, mỗi lần quét qua là đổi cảnh theo đường dây xích, chỗ mới mở loé trắng | 0,55s | 0,9-1s, ảnh chân dung |
| `ink` | vệt mực loang từ giữa và thấm nhiều mảng cọ cùng lúc, cảnh cũ còn mờ qua vệt, mép có nét cọ tối | 1,6s | từ 2s, nhạc chậm |
| `eye` | khe mắt mở ra ảnh đen trắng ánh tím, loé sang màu, nhân vật đứng hẳn ra ngoài mí mắt, nền khép thành một vạch, vệt sáng ống kính phủ qua | cả cảnh | 1,6-2,5s, ảnh nhân vật rõ, nền sáng |
| `ember` | bóng người màu cam trồi lên trên nền đen, lửa cháy từ trên xuống lộ mặt, loé sáng, nền trang truyện đen trắng nháy sau lưng | cả cảnh | 3-6s, một ảnh nhân vật là đủ |
| `scan` | ảnh đen trắng, bầu trời loé sáng trước, rồi dải chấm vuông phát sáng quét từ chân trời xuống, tới đâu lên màu tới đó | cả cảnh | 2,3-3s, ảnh phong cảnh có trời và đất |
| `blinds` | cảnh mới hiện từ các vạch ngang mảnh, dày dần như kéo rèm tới kín, giữa chừng hai cảnh xen sọc | 1,2s | 1,6-2s, hai ảnh cùng dáng khác áo, khác nền |

Mười hai kiểu trên dựng lại theo từng khung hình của clip gốc. `drop` (cả khung có viền bay vào) là kiểu thêm.

```bash
python scripts/maskkit.py list
python scripts/maskkit.py a.mp4 b.mp4@2.5 c.jpg --style jump --hold 0.5 --edge --sheet xem.jpg --draft          # @2.5: lấy từ giây 2,5
python scripts/maskkit.py a.mp4 b.mp4 c.mp4 --style wipe,mirror --music nhac.mp3 --beats 4 --out noi.mp4
python scripts/maskkit.py a.mp4 b.mp4 c.mp4 --style panels --cut thoi --hold 1.2 --out manh.mp4
python scripts/maskkit.py a.png b.png c.png --style eye --hold 2 --size 1920x1080 --out chop-mat.mp4
python scripts/maskkit.py nhan-vat.png --style ember --pages trang-truyen/ --size 1920x1080 --out lua.mp4
python scripts/maskkit.py bien.jpg dong-co.jpg --style scan --size 1920x1080 --out len-mau.mp4
python scripts/maskkit.py ao-1.png ao-2.png ao-1.png --style blinds --rail --hold 1.65 --size 1080x1440 --out rem.mp4
python scripts/maskkit.py a.mp4 b.mp4 c.mp4 --style mirror --music nhac.mp3 --capcut thu-muc --name "Tên dự án"
```

Khoá: `--hold` giây mỗi cảnh khi không có nhạc; `--len` giây chuyển cảnh; `--border`, `--width` màu và độ dày viền (`--width 0` là không viền); `--cut doc|xien|thoi|goc|ngang|xen` và `--parts` cho `panels`; `--turn` cho `mirror`; `--swing` độ lệch mỗi bên cho `watch` (bỏ trống tự tính theo khung); `--angle` cho `settle`; `--flash 0` tắt chớp (`eye`: bớt loé lúc đổi màu); `--dark 0` tắt đoạn tối của `settle`; `--tint` màu bóng và lửa, `--tone` độ nhuộm nhân vật, `--pages` ảnh nền nháy, `--page-time` cho `ember`; `--horizon` chân trời cho `scan`; `--slats` số sọc cho `blinds`; `--rail` hai hàng gạch đứt ở hai mép, tự đổi đen trắng; `--edge` viền sáng ám đỏ lam quanh cả video như clip gốc; `--bpm`, `--offset` khi dò nhịp sai; `--size 1920x1080`.

## Quy trình

1. Xếp clip theo thứ tự kể. Mỗi clip cần dài hơn một cảnh cộng thời gian chuyển; script báo nếu thiếu.
2. Chọn **1-2 kiểu cho cả video**. Kiểu mạnh nhất để dành cho chỗ nhạc bùng.
3. Chạy `--sheet --draft --at` với các mốc quanh chỗ cắt. Script in giờ từng chỗ nối.
4. `jump`, `mirror`, `panels`, `corners`, `eye`, `ember` tự tách chủ thể (cần `rembg` và skill `subject-text-video`). Chọn khung đầu thấy trọn vật, bằng `@giây`. Ảnh tách xấu thì để tệp `ten-tach.png` cùng cỡ cạnh ảnh gốc, script dùng luôn.
5. Dựng `--out`, hoặc `--capcut` rồi `capkit.py check`, `build --copy`. Đặt tiếng theo bảng: đỉnh tiếng trùng chỗ cắt.

Làm tay trong CapCut và cách thêm kiểu: `references/lam-tay.md`.

## Trong CapCut sửa được gì

- Mỗi cảnh là **tệp gốc**: chỉnh màu, âm lượng được. Clip ngắn hơn cần dùng thì được dựng sẵn.
- Lớp chuyển cảnh là `.mov` trong suốt, chứa sẵn hình của cảnh mới. Đổi clip, hoặc chỉnh màu một cảnh, thì chạy lại lệnh để hai bên khớp. Chỉnh màu chung cho cả video thì không sao.
- Tiếng gốc của clip đang tắt; bật lại bằng âm lượng của cảnh.

## Giới hạn

- `corners` cần 4 clip khác nhau trở lên; ít hơn thì có cảnh lặp lại trong các góc.
- Vật bị cắt cụt ở mép khung hoặc cận mặt quá thì tách kém. Không thấy vật rõ, `jump` tự đổi sang `wipe` và báo.
- `ember` hợp ảnh ngực trở lên, đầu gần chạm mép trên. Bỏ trống `--pages` thì nền là trang truyện máy vẽ, chữ giả; có trang truyện riêng (đúng quyền sử dụng) thì đẹp hơn. Nền đổi 10 lần mỗi giây, có thể khó chịu cho người nhạy cảm với ánh sáng nháy: tăng `--page-time 0.35` khi chiếu nơi đông người.
- `blinds` đẹp nhất khi hai ảnh chụp cùng góc, cùng dáng, người trùng vị trí, một nền sáng một nền tối; lệch dáng thì mặt bị cắt sọc trông rối. Có kiểu này thì ảnh tĩnh không tự phóng nhẹ nữa.
- `scan` tự đoán đường chân trời; đoán sai (dải sáng bắt đầu lệch) thì ghi `--horizon 0.4` (0 trên cùng, 1 dưới cùng). Ảnh không có trời thì để `--horizon 0`: quét từ trên xuống cả ảnh. Script không đo được xa gần, nên người đứng giữa cảnh sáng dần từ đầu xuống chân chứ không sáng cả người một lúc.
- `eye`, `ember`, `scan` che kín cả cảnh nên dùng cho cả video, đừng xen với kiểu khác. Trong CapCut, cảnh nằm dưới lớp này: muốn chỉnh màu thì chỉnh ảnh gốc rồi chạy lại. Nền tối đen thì khe mắt gần như không thấy.
- Clip gốc còn có dải cảnh nháy sau một chiếc máy ảnh xoay to dần: chưa có trong script.
- Claude không nghe được nhạc: nhờ người dùng nghe lại bản cuối.

## Soát trước khi gửi

- [ ] Chỗ cắt trùng phách, chuyển cảnh kết thúc đúng phách chứ không bắt đầu ở đó (trừ `settle`, `eye`, `ember`, `scan`).
- [ ] Vật bay vào trọn vẹn, trùng khít khi nền mới hiện ra.
- [ ] Viền cùng một màu trong cả video.
- [ ] `panels`, `corners` với nhạc nhanh: giảm `--flash` để không chớp quá 3 lần mỗi giây.
