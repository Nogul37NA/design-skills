# Tách lớp và làm chuyển động kỹ

Dùng khi bản tự động chưa đủ sạch. Rút từ bài "chuyển động cho ảnh tĩnh" của kênh TikTok edit.v53.

## Tách lớp trong Photoshop (hoặc Photopea, Krita)

1. Chọn chủ thể tự động, rồi dùng Lasso giữ Shift thêm chỗ thiếu. Nhân bản ra lớp riêng.
2. Thêm lớp nền màu xanh tạm phía dưới để thấy viền trắng còn sót, tẩy sạch.
3. Khoanh từng lọn tóc, tay áo, váy bằng Pen, nhân bản ra lớp riêng, **xoá phần đó khỏi lớp gốc**.
4. **Đắp phần bị lộ**: hút màu cạnh đó rồi tô da đầu, áo, nền phía sau. Không cần đẹp, chỉ cần phủ quá mép 3-5% bề ngang. Chỗ khó dùng tô tự động theo nội dung.
5. Xếp lại thứ tự lớp (tay trên tóc, tóc trên áo), đặt tên lớp rõ ràng.
6. Xuất mỗi lớp thành PNG **cùng cỡ khung**, không cắt sát, để dùng `parts[].src`.

## Trong After Effects

- *Puppet Pin*: ghim gốc, giữa, ngọn. Đặt keyframe hai ghim dưới, sang trái rồi sang phải sau 1 giây.
- Lặp: thêm biểu thức `loopOut()` (kiểu pingpong nếu đầu và cuối khác nhau) cho vị trí của ghim.
- Làm mềm: chọn hết keyframe, *Easy Ease*; keyframe của ghim ngọn dời trễ vài khung hình so với ghim giữa.
- Chỗ không muốn động: ghim thêm điểm vào chỗ đó.

Các khoá trong spec ứng với việc trên: `root` là ghim gốc, `tip` là ghim ngọn, `delay` là độ trễ, `soft` là số ghim cố định gần gốc.

## Thứ tự trong spec

Phần viết sau nằm trên. Viết từ xa tới gần: áo choàng, tóc sau, váy, tay áo, tóc trước.
