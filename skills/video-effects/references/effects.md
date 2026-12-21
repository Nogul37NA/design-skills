# Cách dùng từng hiệu ứng

Thời lượng trong ngoặc là mặc định của `--dur`. Mốc cú đáp tính theo tỉ lệ để canh tiếng động; chắc nhất là đo bằng `fxkit.py moc`.

| Lệnh | Vào | Cú đáp | Khoá riêng và mẹo |
|---|---|---|---|
| `tear` (2,2s) | cảnh trước, cảnh sau | nứt 18%, rách 42% | `--angle`, `--no-crack`. Cảnh trước ít chi tiết thì vết rách rõ hơn |
| `slice` (1,6s) | cảnh trước, cảnh sau | vệt sáng 30%, tách ra sau đó 0,12s | `--angle` trùng hướng chuyển động trong cảnh |
| `ripple` (2s) | cảnh trước, cảnh sau | 25% | `--cx --cy` là tâm sóng, đặt vào vật chính |
| `colorpop` (2s mỗi cảnh) | 1 hoặc nhiều | `--at` (30%) | nhiều ảnh thì mỗi ảnh một lần bừng; ảnh màu mạnh mới đáng |
| `textfill` (3,5s) | 1 | lao vào từ 55%, đầy khung ở cuối | `--text "SA\nPA"`; chữ ngắn 3-8 ký tự, font đậm |
| `counter` (4s) | 1 | số dừng 55%, bắt đầu lao vào 66%, mạnh nhất khoảng 85% | `--from --to --suffix`; số viết liền, không dấu chấm nghìn |
| `curved` (5s) | 2 trở lên | vào khung 0,7s | `--title --sub --speed`; tối thiểu 4 ảnh để không thấy lặp |
| `cube` (6s) | 1-n | mỗi mặt `dur / số mặt` (dưới 4 ảnh vẫn xoay 4 mặt), xoay mạnh nhất khoảng 73% mỗi mặt | chủ thể nằm giữa ảnh vì mặt khối hình vuông |
| `cards` (5s) | 2-9 | lá thứ k (từ 0) lật ở `0,94 + k x (dur - 2,25) / số lá`; phóng lá cuối từ `dur - 0,95s`, mạnh nhất sau đó khoảng 0,25s | ảnh quan trọng nhất để **cuối**; `--mark --back` đổi lưng thẻ. Không muốn phóng lá cuối ("chọn mẫu nào?"): dựng dài thêm 0,95s rồi cắt đúng chỗ đó |
| `beatcut` (theo số ảnh) | 2 trở lên | mỗi lần cắt | `--every` số phách mỗi ảnh; `--style mix/zoom/spin/push/shake/flash` |
| `speedramp` (6s) | 1 clip | đầu mỗi nhịp | `--every --power --speed`; clip phải dài ít nhất `dur x speed`. Quay 60 hình/giây thì chậm mượt hơn; `--smooth` nội suy thêm nhưng có thể méo ở mép vật. `--mode boomerang` tua tới - lui; `--mode reverse` đảo ngược slow theo phách |
| `player` (8s) | ảnh bìa | - | `--title --artist --lyrics x.lrc` (hoặc .srt); thời gian lời tính theo bài nhạc, `--music-in` tự bù |
| `lyriclayout` (8s) | 1 | đĩa xoay liên tục | `--title --artist --lyrics --subject` (PNG tách nền đặt trên đĩa) `--strip` màu thanh xám; bố cục ảnh lệch phải + dải trắng mờ |
| `wave` (8s) | ảnh | theo tiếng | `--music` bắt buộc; `--accent --accent2` |
| `orbit` (3s) | nền + `--subject` | chữ bung 0,2-0,6s | câu ngắn viết hoa; chữ bị giãn quá 1,5 lần là mất dấu mũ, script có cảnh báo: tăng `--size-text` (đã dùng 0.2); `--cy` đặt ngang thân, không che mặt; `--turn` âm để đổi chiều |
| `popout` (2,5s) | nền + `--subject` | khung thu 22%, chủ thể bật sau 0,1s | `--box` trái,trên,phải,dưới; mép trên khung nên cắt ngang đầu hoặc vai |
| `band` (5s) | 1 trở lên | dải mở 6%, ngang lại 72%, đầy khung 84% | ảnh đáng xem nhất để **cuối** vì nở đầy khung; `--title`, `--accent` hoặc `--backdrop` ảnh nền; có `--music`/`--bpm` thì cắt nửa phách, không thì `--cut` giây. Nhạc nhanh trên 180 BPM: dùng `--cut 0.35` |
| `flip` (theo số trang) | 2 trở lên | giữa mỗi lần lật | `--hold --turn` giây; `--tilt` 0 thì cuộn thẳng; `--right` lật ngược; `--paper` màu mặt sau |
| `glass` (4s) | 1 | thẻ vào 0,25-0,85s, mỗi dòng cách 0,16s | `--title --lines "a\|b"` tối đa 4 dòng ngắn; `--icon` logo; `--card` trái,trên,phải,dưới; cảnh sau thẻ càng nhiều chi tiết kính càng rõ; chữ tự đổi trắng/ đậm theo nền |
| `write` (4s) | không hoặc 1 ảnh nền | viết xong 72% | `--text` dưới 20 ký tự, `\n` xuống dòng. Font mặc định Segoe Script thiếu ơ, ư và nhiều dấu: script tự vẽ, **xem --sheet trước**. Font chân phương vẫn chạy nhưng kém giống viết tay |
| `outline` (3,2s) | 1 | bừng sáng 55% (có `--subject`: 75%) | `--detail` 0-1; ảnh rõ khối, nền gọn mới đẹp. `--subject` PNG: viền sáng chạy quanh chủ thể, nền tối đi |
| `reflect` (4s) | 1 | - | `--horizon` đường mặt nước; `--focus` để đáy cảnh chạm mặt nước; `--title` |
| `invert` (2,5s) | 1 | `--at` (30%) | `--mode pulse/circle/wipe`; `--cx --cy` tâm vòng tròn; `--accent` màu viền sáng |
| `ring` (3s) | 1 | vòng bung liên tục | `--cx --cy --count` (1-4 vòng); `--rainbow` vòng cầu vồng xoay; `--accent` khi dùng một màu |
| `grid` (4s) | 1 trở lên | đầu mỗi nhịp chuyển ô | `--cols --rows` (2x2 hoặc 3x3); truyền 1 ảnh tự cắt thành body 9 ô; `--style flashy/stagger/zoom` (flashy tự giới hạn ≤ 3 chớp/giây) |
| `slide` (theo số cảnh) | 2 trở lên | giữa mỗi lần trượt | `--dir up/down/left/right`, `--mirror` trượt mặt gương, `--hold --move` |
| `blink` (2,4s) | cảnh trước, cảnh sau | `--at` (45%) | `--mode blink` mí mắt đóng mở; `--mode pupil` phóng vào `--cx --cy` (đồng tử) mở cảnh sau |
| `parallax` (4s) | 1 | mượt suốt đoạn | `--subject` PNG tách nền tạo lớp trước 2.5D; `--shift --zoom --bokeh` thêm đốm sáng |
| `pendulum` (3,5s) | 1 (`swing`) hoặc 2 (`clock`) | đỉnh lắc / lúc quét qua | `--mode swing` lắc quanh `--pivot top/bottom/center`, `--angle`; `--mode clock` quét kim đồng hồ chuyển cảnh |
| `scan` (4s) | 1 | vòng radar / tia quét qua tâm | `--mode radar/beam`, `--cx --cy`, `--label` nhãn khoanh vùng BĐS/ vật thể, `--accent` |
| `spotlight` (3,5s) | 1 | đèn hội tụ ~55% | `--beams` 1 hoặc 2 chùm đèn; `--cx --cy` điểm chiếu; `--dark` độ tối nền |
| `textwave` (3,5s) | 1 | chữ vào 0-0,5s | `--text` bắt buộc; `--style wave` sóng chữ, `hang` treo chữ đung đưa, `3d` chữ nổi 3D |
| `portal` (2,6s) | cảnh trước, cảnh sau | nứt `--at` (22%), mở rộng tới 92% | `--angle` góc vết nứt, `--accent` màu năng lượng VFX tu tiên |
| `colorthread` (3s) | 1 | quét từ `--at` (22%) đến 82% | `--mode select` chỉ màu giữ `--hue --span`; `--mode shift` mặt nạ đổi tông `--shift-deg` |
| `space3d` (5s) | 2-8 | camera lướt xuyên suốt | `--tilt` góc nghiêng ảnh, `--accent` viền sáng; đẹp nhất với 4-6 ảnh |
| `teamintro` (4s) | 2-5 | mỗi thành viên vào cách 0,18s | `--names "A\|B\|C"`, `--title`, `--slant` độ nghiêng dải chia |
| `bullet` (2,4s) | cảnh trước, cảnh sau | va chạm `--at` + 0,14s | `--angle` hướng bay, `--accent` màu tia lửa |
| `redeye` (2,6s) | 1 | bùng sáng `--at` (28%) | `--eyes x1,y1,x2,y2` toạ độ 2 mắt (0-1), `--accent` màu mắt neon |
| `faceblur` (3s) | 1 | suốt đoạn / quét so sánh | `--mode blur --cx --cy --r` che mặt; `--mode hd --compare` nâng nét HD có thanh so sánh |
| `charintro` (4s) | 1 | nhân vật bật màu 0,28s, chữ vào 0,32s | `--title "THE STAR\\nTÊN"`, `--ribbon` chữ dải chéo, `--accent` màu nền (`#F2B705` vàng / `#D62828` đỏ), `--side left/right`, `--subject` PNG tách nền |

## Công thức ghép sẵn

- **Ra mắt sản phẩm 12-15s**: `tear` (bao bì -> sản phẩm) -> cảnh quay thật -> `popout` sản phẩm -> cảnh kết có lời mời.
- **Nhiều mẫu 10-15s**: hook -> `beatcut --every 1` lướt nhanh -> `colorpop` từng mẫu -> `cards` "chọn mẫu nào?".
- **Vlog/ địa điểm**: `textfill` tên nơi -> `speedramp` đường đi -> `curved` ảnh kỷ niệm -> `reflect` cảnh cuối.
- **Nhìn lại năm**: `counter` 2020-2027 -> `beatcut` -> `curved` -> kết.
- **Giới thiệu sản phẩm 10-12s**: `outline` -> cảnh quay thật -> `glass` thông số -> `write` tên thương hiệu.
- **Catalogue, thực đơn**: `band` mở đầu -> `flip` từng trang -> `glass` giá.
- **Video nhạc**: `wave` hoặc `player` suốt bài, đổi nền ở điệp khúc.

## Làm tay trong CapCut thì nhanh hơn

Bám chuyển động, tách người khỏi video, chữ 3D trong kho, bộ lọc màu theo trend, làm nét khuôn mặt: để người dùng làm trong CapCut.
