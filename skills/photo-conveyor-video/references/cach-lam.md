# Băng ảnh: mẹo và cách làm tay

## Chỉnh cho đẹp

| Thấy | Chỉnh |
|---|---|
| trôi nhanh, chóng mặt | tăng `--each` lên 1,5-2 |
| `belt` che mất mặt người | giảm `--curve` xuống 0.12 hoặc chỉnh `--focus` |
| lời nhạc dài bị thu nhỏ | tách câu trong tệp `.srt` |
| `hall` ảnh khó nhận ra | `--tint none`, hoặc bớt còn 6 ảnh |
| `wall` rối, khó đọc chữ | thêm `--text` (tự tối phần sau chữ), giảm `--cols` |
| `rise` che chủ thể của clip nền | `--cx 0.28` đưa dải sang trái, hoặc `--thick 0.35` |
| ảnh dọc ngang lẫn lộn, băng nhấp nhô | `--ratio 0.8` |
| `water` ảnh nhạt, nước loá trắng | `--night 0.7`, hoặc chọn ảnh tối, màu đậm |
| `clock` nhanh quá | `--beats 2` hoặc `4` |

## Làm tay trong CapCut

**Băng ngang (`belt`)**
1. Đặt keyframe vị trí: đầu clip ảnh nằm ngoài mép phải, cuối clip nằm ngoài mép trái.
2. Đánh dấu lúc ảnh vừa vào hết khung. Sao chép ảnh nhiều lần thành lớp phủ, mỗi bản lùi tới dấu của bản trước, rồi dùng **Thay thế** để đổi ảnh.
3. Thêm nền đen có mặt nạ elip nằm ngang, đặt một bản ở mép trên, một bản ở mép dưới.

**Dải dọc (`rise`)**: như trên nhưng đi từ dưới lên, thêm hiệu ứng phim cũ và lời bài hát.

**Hai dải phim (`bands`)**: thu nhỏ clip khoảng 25%, thêm khung phim, làm băng ngang, gộp thành clip ghép rồi nhân đôi cho dải dưới.

**Hành lang ảnh (`hall`)**
1. Cắt ảnh 1:1, thu 40%, xếp ba ảnh ngang ở X -960, 0, 960; mặt nạ chữ nhật có nét viền, hoạt ảnh **trượt lên**, các lớp bắt đầu so le bậc thang.
2. Thêm hiệu ứng trình phát 3D, góc xoay khoảng 100 và 65; gộp thành clip ghép. Nhân đôi, thay ảnh, góc xoay 0 và 45 cho bên kia.
3. Logo thu nhỏ đi từ dưới lên giữa. Cảnh nền dưới cùng, mặt nạ tròn mở từ nhỏ ra kín khung trong khoảng 40 khung hình.
4. Gộp tất cả, phóng từ 100% lên 110%, thêm phát sáng, tối góc và nhoè chuyển động.

**Màn hình phối cảnh (`cinema`)**: làm dải phim ngang rồi gộp; đặt dưới clip chính, gộp cả hai và thêm hiệu ứng trình phát 3D xoay 5. Lấy thêm hai bản dải phim, mặt nạ tuyến tính 90 và -90 độ, ghép vào hai đầu cho dải chạy tiếp ra ngoài màn hình. Nền sóng hạt đặt dưới cùng.

**Tường ảnh soi bóng nước (`water`)**
1. Đưa ảnh vào, để dài 3 giây, thu còn 50%. Keyframe vị trí: đầu clip ở ngoài góc phải phía trên, cuối clip ở ngoài góc trái, vẫn nửa trên khung.
2. Đặt con trỏ đúng lúc ảnh vừa vào hết khung. Sao chép ảnh lên lớp trên, đầu bản sao nằm ngay chỗ đó; lặp lại cho đủ số ảnh rồi dùng **Thay thế** đổi từng ảnh.
3. Hiệu ứng **Phản chiếu trong nước** phủ cả đoạn, rồi hiệu ứng **Góc rộng** ở lớp trên nữa để tường cong lõm.
4. Tư liệu màn hình đen ở trên cùng, mặt nạ tròn kéo thành bầu dục dẹt, đẩy lên mép trên cho mép tường võng xuống.
5. Thêm nhạc, thêm clip bụi sáng nền đen hoà kiểu Màn chắn.

Số đo từ clip gốc (W, H là bề ngang, cao khung 16:9): ảnh rộng 0,48W ở giữa khung, trôi đều 0,49W mỗi giây; chân tường 0,498H, mép nước 0,53H, khe đen ở giữa; mép trên tường 0,07H ở giữa, 0,02-0,03H ở hai rìa; cạnh dọc của ảnh sát rìa choãi ra khoảng 5% ở trên và dưới. Nước chỉ xô theo chiều dọc: vạch ngăn giữa các ảnh vẫn thẳng, sát chân tường gợn mảnh, càng gần người xem gợn càng to.

**Đồng hồ (`clock`)**: tách nền 12 ảnh, xếp thành vòng, rút ngắn phần đầu từng lớp theo bậc thang cho khớp phách, thêm số.

Tên nút có thể đổi theo phiên bản CapCut.

## Nguồn ý tưởng

Kênh TikTok @edit.v53, làm lại bằng code, không dùng tư liệu của kênh:

- 7628282190845136146: `belt`, băng kín khung, elip đen trên dưới có chữ, bụi sáng.
- 7620448432494349586: `rise`, dải phim dọc, lời hát đổi màu, đĩa than.
- 7584319894955642120: `cinema`, màn hình phối cảnh và dải phim nhiều clip.
- 7647503146612215048: `hall`, hành lang ảnh phát sáng.
- 7569188778695494919: `water`, tường ảnh cong soi bóng nước, khói xanh, bụi sáng.
- 7579516009581661448: `clock`, 12 người quanh mặt đồng hồ, lời gõ, ảnh lớn theo phách.
- `bands`, `wall`: biến thể thêm, không có clip gốc để so.
