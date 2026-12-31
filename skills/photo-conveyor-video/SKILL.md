---
name: photo-conveyor-video
description: "Băng ảnh và clip trôi: băng cong kín khung, dải phim dọc kèm cột lời nhạc và đĩa than, hành lang ảnh 3D phát sáng, màn hình phối cảnh có dải phim chạy, tường ảnh cong soi bóng nước, vòng người quanh mặt đồng hồ theo phách, tường nghiêng. Ra MP4 hoặc lớp CapCut. Dùng khi cần: băng chuyền ảnh, ảnh phản chiếu mặt nước, photo wall 3D, film strip, ảnh xếp vòng tròn, mở đầu bằng ảnh."
---

# Băng ảnh trôi

Nhiều ảnh, clip nối thành băng chạy mãi không dừng. Tệp gốc giữ nguyên, mỗi phần là một lớp riêng cho CapCut.

## Chọn kiểu

| Kiểu | Trông như | Hợp với | Số ảnh đẹp |
|---|---|---|---|
| `belt` | ảnh kín khung trôi ngang, hai mảng đen elip úp trên dưới có chữ | mở đầu, khai trương, giới thiệu album | 5-10 |
| `rise` | nền đen, dải phim mảnh trôi lên bên phải, lời hát đổi màu bên trái, đĩa than | video nhạc, kỷ niệm | 5-10 |
| `hall` | hành lang 3D: ảnh ám màu phát sáng trồi lên hai bên, logo giữa, cảnh nền mở tròn, loé trắng | intro giải đấu, đội nhóm, sự kiện | 6-8 |
| `cinema` | màn hình lớn phối cảnh, dải phim uốn theo bên dưới, lời bài hát, nền sóng hạt | tóm tắt phim, nhạc phim, trailer | 8-20 |
| `water` | tường ảnh cong lõm trôi ngang, chân tường là mặt nước gợn soi ngược cả bức tường, khói xanh, bụi sáng | album kỷ niệm, bộ nhân vật, tác phẩm, trailer | 6-12 |
| `clock` | người tách nền quanh mặt đồng hồ, số trắng to, lời gõ ở giữa, rồi ảnh lớn đổi theo phách | 12 tháng, thành viên nhóm | 12, ít nhất 4 |
| `bands` | hai dải phim ngược chiều kẹp trên dưới clip chính | nhạc phim | 8-20 |
| `wall` | tường nhiều cột nghiêng trôi | nền tiêu đề, nhìn lại năm | 12-24 |

Ảnh bay vào một người, xoay ký ức, lưới 9 ô: `photo-memory-video`. Cắt cảnh theo nhạc: `beat-sync-editing`.

## Chạy

Cần `ffmpeg` và `pip install numpy pillow opencv-python`.

```bash
K=skills/photo-conveyor-video/scripts/beltkit.py
python $K belt anh/*.jpg --enter --sparkle --text "KỶ NIỆM · 2026|HÔM NAY" --sub "MỞ CỬA|dòng nhỏ ở mép dưới" --size 1920x1080 --out bang.mp4
python $K rise anh/*.jpg --enter --lyrics loi.srt --disc --music nhac.mp3 --size 1920x1080 --out loi.mp4
python $K hall anh/*.jpg --bg san.jpg --logo logo.png --music nhac.mp3 --size 1920x1080 --out hanh-lang.mp4
python $K cinema canh/*.mp4 --bg chinh.mp4 --lyrics loi.srt --size 1920x1080 --capcut du-an
python $K water anh/*.jpg --enter --night 0.8 --music nhac.mp3 --size 1920x1080 --out soi-nuoc.mp4
python $K clock nguoi/*.png --bg pho.jpg --text "Yêu em nhiều" --after anh1.jpg anh2.jpg --music nhac.mp3 --out dong-ho.mp4
python $K wall anh/*.jpg --cols 3 --tilt 38,-16 --text "Nhìn lại|2026" --out tuong.mp4
```

- Khung mặc định dọc 1080x1920. `belt`, `rise`, `hall`, `cinema`, `water` đẹp nhất ở khung ngang `--size 1920x1080`.
- `--enter`: ảnh đi từ ngoài khung vào rồi ra hết, như clip dựng tay. Bỏ ra thì băng lặp kín.
- `--lyrics` nhận `.srt`, `.lrc` (đúng giờ) hoặc `.txt` (chia đều, chỉ để xem thử).
- `hall`: ảnh đầu ở sát máy bên trái, đi vào trong rồi sang phải. `--tint none` giữ màu gốc, `--no-flash` bỏ loé trắng. Khung cuối trắng hẳn để nối thẳng vào cảnh chính.
- `water`: ảnh rực trên nền tối đẹp nhất. Ảnh ban ngày, ảnh sáng thì thêm `--night 0.5` tới `1` để ám đêm tím xanh; bỏ ra thì giữ nguyên màu. Mép trên bị che võng xuống khoảng 6% nên chừa chỗ trên đầu người, hoặc giảm `--focus`. `--wave` đổi màu khói, `--each 1.6` trôi chậm lại (clip gốc 1 giây một ảnh).
- `rise`: `--holes` viền đục lỗ, `--old` phủ phim cũ, `--accent` màu chữ đang hát.
- `--each` giây mỗi ô: số lớn thì trôi chậm. Người xem cần khoảng 1 giây để nhận ra một ảnh.
- Bỏ `--dur` thì video dài đúng một vòng, cuối nối khít vào đầu (trừ `clock`, `hall`, `--enter`). Clip trong băng tự lặp nên có thể giật ở chỗ nối; cần lặp kín tuyệt đối thì chỉ dùng ảnh.
- `--reverse` đổi chiều, `--thick` bề dày dải, `--ratio 0.8` ép các ô cùng tỉ lệ, `--focus` chọn phần ảnh giữ lại.
- `clock` cần PNG đã tách nền mới giống bản gốc; ảnh thường bị cắt tròn. `--turn 4` cho cả vòng quay thêm 4 nấc, `--hand` thêm kim.

## Quy trình

1. Xem hết ảnh, bỏ ảnh mờ và ảnh trùng. Xếp xen kẽ sáng tối, cận và toàn để băng không đều đều.
2. `--sheet --draft` xem mặt người có bị cắt, tiêu đề có dễ đọc.
3. Có nhạc thì đọc BPM script in ra; sai thì ghi `--bpm`.
4. Dựng `--out` và xem chạy thật: tốc độ trôi chỉ đánh giá được khi chuyển động.
5. Cần sửa tiếp thì `--capcut`, rồi `capkit.py check` và `build --copy` theo `capcut-draft`.

## Trong CapCut sửa được gì

Tiêu đề của `belt`, `rise`, `cinema`, `water`, `bands`, `wall` là chữ thật, sửa nội dung và font thoải mái. Lời nhạc, chữ gõ của `clock`, chữ giữa `hall` là lớp hình: muốn đổi thì chạy lại lệnh. Nền, băng ảnh, mép cong, đốm sáng, phim cũ là các lớp riêng: tắt, đổi độ đậm, thay nền, đổi nhạc được. Đổi ảnh trong băng, tốc độ, độ nghiêng thì chạy lại lệnh.

## Giới hạn

- Nhiều clip trong băng tốn thời gian dựng và chỗ trống ổ đĩa; quá 10 clip nên cắt ngắn trước.
- `wall` ít ảnh hơn 4 lần số cột sẽ thấy ảnh lặp gần nhau.
- `belt` uốn mép bằng lớp che, ảnh không cong thật. Cần cong thật: `video-effects` (`curved`).

- `water`: tường và mặt nước là một lớp, khói bụi là lớp riêng. Nước chỉ soi bức tường, không soi chữ hay ảnh nền `--bg`.

## Soát trước khi gửi

- [ ] Không mặt ai bị cắt; ảnh dọc, ngang đều ổn.
- [ ] Đủ chậm để nhận ra từng ảnh; không đổi quá 3 lần mỗi giây.
- [ ] Tiêu đề đọc được trên nền đang chạy.
- [ ] Xem chỗ nối vòng: phát lặp hai lần liền.
- [ ] Được phép đăng ảnh có mặt người khác.

Mẹo, cách làm tay và nguồn ý tưởng: [references/cach-lam.md](references/cach-lam.md).
