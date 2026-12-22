# Từng kiểu và cách làm tay

## Khoá riêng

| Kiểu | Khoá | Gợi ý |
|---|---|---|
| `behind` | `--big` 0.2 cỡ chữ theo chiều cao khung; `--width`; `--shadow`; `--outline` | Chữ in hoa, font đậm, 2-8 chữ cái mỗi dòng. Người đứng giữa thì tách hai dòng cho chữ nhô ra hai bên |
| `orbit` | `--colors` màu đổi dần dọc câu; `--big` cao dải (bỏ trống: câu tự vừa một vòng); `--band` màu dải; `--radius`; `--turns` 0.33 vòng/giây, âm là quay ngược; `--tilt`; `--roll` | Chữ trơn chìm trên áo nhiều hoạ tiết: thêm `--band`. Cận mặt: `--cy` ngang cổ, `--radius 0.3`. Câu dài cần đọc kỹ: `--turns 0.2` |
| `lines` | `--draw` 1.4 giây từ nét tới cảnh thật; `--bloom` 0.3 vùng sáng toả nhẹ | Cảnh ngắn theo nhạc: `--draw` bằng 2 phách. Cảnh đã sáng sẵn: `--bloom 0.1` |
| `trace` | `--accent`; `--dim`; `--strength`; `--turns` | Nền sáng nuốt mất viền: `--dim 0.4`. Viền vẽ từ chân lên, gặp nhau ở đỉnh đầu |
| `glass` | `--logo`; `--stats "số nhãn\|số nhãn"`; `--image` PNG phủ mặt thẻ, `--ratio`; `--rim` viền trắng có vệt sáng chạy; `--tint`; `--width`; `--side`; `--behind` | Mặc định giữa khung. Cảnh có mặt người ở giữa: `--cy 0.8`, hoặc `--behind` để thẻ ra sau lưng (chữ tự dồn vào phần không bị che) |

Font: `--font` nhận mọi tệp TTF, OTF có đủ dấu tiếng Việt; kiểm bằng `typetool.py` của `typography-lettering`.

## Bên trong

1. Mỗi khung thu về 320 x 320, đưa qua mạng tách nền, lấy trung vị ba khung liền nhau cho đỡ nháy.
2. Mép mặt nạ được kéo bám theo mép thật trong ảnh cỡ đầy đủ (guided filter).
3. Lớp nằm sau người bị khoét đúng hình người, nên chỉ cần **một** lớp trong suốt đặt trên clip gốc, không phải chồng hai bản clip.
4. Vòng chữ là hình trụ thật: chữ ở hai bên hẹp lại, nửa sau hơi tối và đọc ngược như nhìn từ bên trong.
5. `lines` lấy nét từ chính từng khung của clip nên nét động theo cảnh. Vùng sáng loang màu trước, vùng tối sau.

Mặt nạ nhớ trong thư mục tạm của máy, `subjectkit`; xoá lúc nào cũng được.

## Làm tay trong CapCut

**Chữ sau lưng hoặc xoay quanh người**
1. Thêm chữ lên clip, chọn hoạt ảnh lặp kiểu xoay, chỉnh cỡ và góc.
2. Nhân đôi clip, kéo bản sao lên lớp trên cùng, chọn Cắt nền (tự động hoặc tuỳ chỉnh) để chỉ còn người.
3. Đặt chữ giữa hai lớp clip: chữ bị người che.
4. Muốn nửa trước của vòng chữ đi qua trước người: thêm mặt nạ tuyến tính cho bản sao phía trên, xoay theo góc của vòng chữ, để phần dưới bản sao biến mất.

**Thẻ kính mờ**
1. Nhãn dán hình vuông bo góc 20, độ mờ 15%.
2. Nhân bản, độ mờ 100%, tạo clip kết hợp, thêm mặt nạ chữ nhật bo góc, đảo ngược, làm mềm 15: còn lại viền sáng.
3. Thêm hiệu ứng làm mờ mức 30 nằm giữa hai lớp, mặt nạ cùng cỡ thẻ.
4. Đặt keyframe: khung 0 chiều cao bằng 0, khung 20 đủ chiều cao. Chữ hiện sau bằng hoạt ảnh quét.

**Nét vẽ phát sáng**: thêm hiệu ứng toả sáng nhẹ cho cả clip, rồi hiệu ứng vẽ nét ánh sáng ở đầu cảnh; keyframe độ lọc từ đầy về 0 sau chừng 1,3 giây để màu loang vào. Sao chép sang đầu mọi cảnh.

Tên mục trong CapCut đổi theo phiên bản; tìm theo ý nghĩa nếu không thấy đúng chữ.

Nguồn ý tưởng: kênh edit.v53 trên TikTok (chữ xoay quanh chủ thể, kính mờ, nét vẽ phát sáng). Cách dựng bằng mã là của bộ skill này.
