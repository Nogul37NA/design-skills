---
name: split-screen-video
description: "Chia màn hình nhiều clip, ảnh cùng lúc: so sánh trước sau có thanh kéo, 2-6 ô trượt vào theo phách rồi phóng một ô kín khung, một ảnh nhân đôi chớp theo phách trên nền đen có tên phát sáng, khung nhỏ ở góc đổi chỗ với khung lớn. Ra MP4 hoặc lớp cho CapCut. Dùng khi cần: split screen, before after, trước sau, chia đôi màn hình, nhiều góc máy, reaction, picture in picture."
---

# Chia màn hình

Mỗi ô là một lớp trong suốt riêng. Mọi clip chạy cùng một mốc giờ nên hợp cả quay nhiều góc máy.

## Chọn kiểu

| Kiểu | Trông như | Hợp với | Số tệp |
|---|---|---|---|
| `compare` | thanh kéo quét từ phải sang, lắc qua lại, mở hết phần sau | sửa nhà, trang điểm, chỉnh màu, dọn dẹp | 2 |
| `panels` | các ô trượt vào từng phách, ô chính phóng kín khung | nhiều góc máy, nhiều màu sản phẩm, đội nhóm | 2-6 |
| `duo` | thẻ bo góc trên nền đen, một ảnh nhân đôi đứng sát nhau: hiện một phách, tắt đen một phách; tên nhỏ phát sáng luôn ở giữa | thời trang, ảnh chân dung, video theo nhạc | từ 2 |
| `pip` | khung nhỏ nảy vào góc, đổi chỗ với khung lớn | reaction, hướng dẫn quay màn hình, phỏng vấn | 2 |

Lưới chớp đèn 4 hoặc 9 ô từ **một** nguồn: `video-effects`, lệnh `grid`. Bài hướng dẫn có tầng cố định: `tutorial-video-layout`.

## Chạy

Cần `ffmpeg` và `pip install numpy pillow opencv-python`.

```bash
K=skills/split-screen-video/scripts/splitkit.py
python $K compare truoc.mp4 sau.mp4 --slant 6 --sheet xem.jpg --draft
python $K compare truoc.jpg sau.jpg --vertical --labels "NGÀY 1|NGÀY 30" --dur 6 --out ngay.mp4
python $K panels a.mp4 b.mp4 c.mp4 --music nhac.mp3 --beats 2 --slant 8 --hero 2 --labels "Đỏ|Xanh|Vàng" --out ba-mau.mp4
python $K panels 1.jpg 2.jpg 3.jpg 4.jpg 5.jpg --rows 2,1,2 --margin 0.03 --gap 0.02 --radius 0.03 --bg "#FFE9D6" --out bo-anh.mp4
python $K duo mo-dau.mp4 1.jpg 2.jpg 3.jpg 4.jpg --music nhac.mp3 --labels "NHÀ MÌNH" --size 1080x1080 --out cap.mp4
python $K pip man-hinh.mp4 mat.mp4 --shape circle --corner duoi-phai --swap 6,12 --sound 2 --capcut du-an
```

- `--starts "0,2.5"` lấy mỗi clip từ giây khác nhau, dùng để khớp nhiều góc máy.
- `--focus`, `--focus-x` (0-1, một số hoặc mỗi clip một số) chọn phần giữ lại khi ô cắt hình. Mặt bị cắt đầu: hạ `--focus`.
- Tiếng: `--sound 2` giữ tiếng clip 2, `--sound 0` tắt hết. Có cả `--music` thì nhạc tự nhỏ còn 0.25.
- `duo`: tệp đầu là clip thì mở màn kín thẻ 3 giây, đổi bằng `--lead`, `--lead 0` là bỏ. `--labels` là tên phát sáng, `--mirror` lật ảnh bên phải, `--each 0.6` số giây mỗi lần sáng hoặc tắt khi không nhạc. Hợp nhất khung vuông, ảnh dọc có mặt người ở giữa.
- `--slant` nghiêng vách, chỉ khi các ô xếp một hàng hoặc một cột.

## Quy trình

1. Chọn ô chính trước, các ô khác phục vụ nó. Trên điện thoại đừng quá 4 ô nếu có chữ hoặc mặt người.
2. `compare`: hai cảnh cùng góc máy, cùng cỡ khung, cùng ánh sáng. Lệch góc thì chỉnh trước khi chạy.
3. `--sheet --draft` xem mặt, sản phẩm có bị cắt không, rồi chỉnh `--focus`.
4. `--out` xem có tiếng; hoặc `--capcut`, rồi `capkit.py check` và `build --copy` theo `capcut-draft`.

## Trong CapCut sửa được gì

Nhãn là chữ CapCut, sửa thoải mái; riêng tên phát sáng của `duo` là hình, đổi tên thì chạy lại. Mỗi lượt ảnh của `duo` là một lớp riêng, dời giờ và tắt được. Tắt, dời, chỉnh màu, thu phóng từng ô được. Muốn thay clip trong ô hoặc đổi nhịp vào thì chạy lại.

## Giới hạn

- `duo` sáng tối liên tục theo phách: người nhạy cảm ánh sáng có thể khó chịu, nhạc nhanh thì dùng `--beats 2`.
- Hai cảnh trước sau không tự căn khớp nhau.
- Clip hết sớm thì đứng hình ở khung cuối, script có cảnh báo.
- Tối đa 6 ô; dựng nhiều clip nét cao tốn đĩa tạm.

## Soát trước khi gửi

- [ ] Khung đầu đã có hình, không đen.
- [ ] Không ô nào cắt mất mặt, tay, sản phẩm, chữ.
- [ ] Trước sau là cùng một vật, không chỉnh quá để đánh lừa; quảng cáo thẩm mỹ, sức khoẻ xem lại luật và chính sách nền tảng.
- [ ] Chỉ một nguồn tiếng chính, nhạc không át lời.
- [ ] Khung nhỏ và nhãn không nằm dưới nút, mô tả của TikTok.

Mẹo, cách làm tay và nguồn ý tưởng: [references/cach-lam.md](references/cach-lam.md).
