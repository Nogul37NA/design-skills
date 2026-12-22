---
name: subject-text-video
description: Đặt chữ và ánh sáng đi cùng người, vật trong clip (subjectkit.py) - chữ lớn sau lưng, vòng chữ 3D xoay quanh, nét vẽ phát sáng rồi màu loang vào, thẻ kính mờ có logo và số liệu. Ra MP4 hoặc lớp trong suốt cho CapCut, giữ clip gốc. Luôn dùng khi cần chữ sau người, chữ xoay quanh, tách nền video, nét vẽ phát sáng, viền sáng, thẻ kính mờ.
---

# Chữ đi cùng người trong clip

`scripts/subjectkit.py` tách người khỏi nền ở từng khung hình rồi đặt lớp vào **giữa** người và cảnh. Người đi qua đi lại thì chữ vẫn bị che đúng chỗ.

Liên quan: `video-effects` (`glass`, `outline`, `write`: ảnh tĩnh, ra MP4), `kinetic-text-video` (chữ động không cần người), `subtitle-captioning`, `capcut-draft`.

## Chọn kiểu

| Cần | Kiểu | Clip hợp |
|---|---|---|
| Tên nơi chốn, chủ đề mở đầu | `behind` | Còn trống phía trên đầu, người chiếm dưới nửa bề ngang |
| Đồ uống, sản phẩm, trẻ trung | `orbit` | Ly, chai, người đứng gọn; hai bên còn hở. Câu 12-20 chữ cái vừa đẹp một vòng |
| Mở cảnh nhân vật, đổi cảnh theo nhạc | `lines` | Cận mặt, tóc, dải lụa: nét rõ trên nền đơn giản. Không cần tách người |
| Giới thiệu tên, kênh, số liệu | `glass` | Cảnh thiên nhiên, cảnh rộng; thẻ nằm giữa khung. Không cần tách người |
| Viền sáng quanh người (thêm, không có ở clip gốc) | `trace` | Người tách rõ khỏi nền; nền sáng thì thêm `--dim 0.4` |

```bash
python scripts/subjectkit.py mask   clip.mp4 --sheet tach.jpg --draft                       # LUÔN chạy trước: xem tách có sạch không
python scripts/subjectkit.py behind clip.mp4 --text "ĐÀ LẠT" --sheet xem.jpg --draft
python scripts/subjectkit.py behind clip.mp4 --text "MÙA|HÈ" --outline --color "#FFE14D" --out chu.mp4
python scripts/subjectkit.py orbit  clip.mp4 --text "Mùa hè vui vẻ nhé" --out vong.mp4
python scripts/subjectkit.py orbit  clip.mp4 --text "SALE 50%" --band "#E5306B" --out vong.mp4
python scripts/subjectkit.py lines  clip.mp4 --out net-ve.mp4
python scripts/subjectkit.py trace  clip.mp4 --accent "#7FD4FF" --dim 0.4 --from 2 --hold 3 --out vien.mp4
python scripts/subjectkit.py glass  clip.mp4 --text "Minh Anh, đầu bếp" --logo logo.png --stats "103 bài viết|47K theo dõi|21 đang theo dõi" --capcut thu-muc --name "Tên dự án"
python scripts/subjectkit.py glass  clip.mp4 --image bang-so-lieu.png --rim --out bang.mp4
```

`lines` làm từng clip một: mỗi cảnh chạy một lần rồi nối lại, cảnh nào cũng mở bằng nét vẽ như clip gốc.

Khoá chung: `--start`, `--dur` lấy khúc nào của clip; `--from`, `--hold` lớp hiện từ giây nào, bao lâu; `--cy` tâm lớp theo chiều cao (0-1), bỏ trống thì tự chọn theo người; `--size 1920x1080`; `--no-exit` không tan ở cuối. Từng kiểu và cách làm tay trong CapCut: `references/cach-lam.md`.

## Quy trình

1. **Xem tách nền trước** (`behind`, `orbit`, `trace`, `glass --behind`) bằng `mask --sheet --draft`. Tay, tóc, đồ cầm bị mất hoặc lúc có lúc không thì đổi `--model` (`u2net_human_seg` cho người, `isnet-general-use` cho đồ vật) hoặc chọn khúc clip khác. Mô hình chưa có trên máy sẽ được tải về vài trăm MB: hỏi người dùng trước.
2. Chỉ tách khúc cần dùng (`--from`, `--hold`). Máy không có card đồ hoạ mất khoảng nửa giây mỗi khung, 5 giây clip chừng 1-2 phút. Chạy lại lần sau nhanh vì đã nhớ mặt nạ.
3. Dựng `--sheet --draft`, đọc cảnh báo. Script báo chữ nào bị người che gần hết.
4. Dựng `--out`, hoặc `--capcut` rồi `capkit.py check`, `build --copy`.
5. Xem lại ở tốc độ thường, để ý mép tóc và tay lúc cử động nhanh.

Quay phông xanh thì dùng `--key "#00FF00"`: nhanh hơn nhiều và mép sạch hơn. Còn sót nền thì tăng `--key-range`.

## Trong CapCut sửa được gì

- Clip là **tệp gốc**, còn nguyên tiếng. Chỉnh màu, bộ lọc thoải mái với `behind`, `orbit`, `trace`. Riêng `glass` chứa sẵn nền mờ, `lines` chứa nét của cảnh: chỉnh màu clip thì chạy lại lệnh.
- Lớp chữ là `.mov` trong suốt đã khoét sẵn hình người, khớp từng khung. Không cắt, đổi tốc độ hay phóng riêng clip; muốn đổi thì sửa rồi chạy lại.
- Chữ không gõ lại được trong CapCut. Đổi chữ thì chạy lại, mất ít thời gian vì mặt nạ đã nhớ.

## Giới hạn

- Hai người chồng lên nhau được coi là một. Không chọn riêng từng người.
- Tóc bay, tay vung nhanh, áo trùng màu nền: mép có thể nhoè hoặc hở.
- `lines`: cảnh nhiều chi tiết vụn (cỏ, đám đông) ra rất nhiều nét, nhìn rối. Chọn cảnh nền gọn.
- Vòng chữ bám theo thân nhưng không nghiêng theo người.

## Soát trước khi gửi

- [ ] Đọc được chữ mà không cần đoán: tối đa 1-2 chữ cái bị che, hoặc có `--outline`.
- [ ] Mặt không bị vòng chữ hay thẻ đè lên.
- [ ] Mép tóc, ngón tay không nhấp nháy khi xem ở cỡ thật.
- [ ] Chữ đứng đủ lâu: khoảng 0,3 giây mỗi từ cộng thêm 1 giây.
- [ ] Mỗi cảnh chỉ một kiểu.
