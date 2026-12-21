# Thông số và cách làm tay trong CapCut

Rút từ các bài dạy của kênh TikTok edit.v53, đối chiếu khung hình và lời giảng.

## Bức tường ảnh (`wall`)

Khoá: `--gap` giây giữa hai ảnh, `--life` giây một ảnh thu nhỏ tới hết, `--accent` màu quầng viền, `--subject`, `--subject-alpha` (0,7 để thấy ảnh phía sau), `--seed` đổi cách rải.

Làm tay: ảnh đầu đặt keyframe, kéo tới cuối rồi thu nhỏ tới khi biến mất. Thêm hiệu ứng viền trắng. Nhân bản thành nhiều lớp phủ, thay ảnh, xếp lệch giờ, dời chỗ. Xuất ra, nhập lại, thêm *Làm mờ chuyển động*: độ mờ 40, hoà trộn 20, số lần 4. Đặt nhân vật tách nền lên trên, nét viền phát sáng.

## Vòng xoay ký ức (`spin`)

Khoá: `--each` giây mỗi ảnh khi không có nhạc, `--angle` độ xoay ban đầu (15).

Làm tay: ảnh dài 0,3 giây. Keyframe cuối: thẳng, vừa khung. Keyframe đầu: xoay 15 độ, phóng kín màn. Giữa ảnh độ mờ 100, hai đầu độ mờ 0. Chép sang lớp phủ, lệch nửa ảnh để lớp này tan lúc lớp kia rõ nhất. Nhân bản rồi dùng *Thay thế*.

## Khe nghiêng mở màn (`--cover`)

Khoá: `--open` giây mở xong, `--tilt` độ nghiêng ban đầu (-30).

Làm tay: ảnh bìa ở lớp phủ, *Mặt nạ gương*, *Đảo ngược*. Đầu: khe đóng kín, xoay -30 độ. Giây 3: góc về 0, khe hé. Cuối: khe mở hết. Nhân đôi lớp, lớp dưới thay bằng nền đen, làm mờ viền 12-20 để mép khe có bề dày.

## Lưới 9 ô bậc thang (`grid`)

Khoá: `--step` khung hình giữa hai ảnh (15). Có `--music`/ `--bpm` thì theo phách.

Làm tay: nền đen, 5 clip lớp phủ, mỗi clip bắt đầu sau clip trước 15 khung hình, hiệu ứng *Lưới chín ô*, tiếng bánh răng. Script in ra các mốc đặt tiếng.

## Dải phim và lời (`reel`)

Khoá: `--lyrics` tệp .srt theo giờ của đoạn nhạc đang dùng, `--each` giây mỗi ảnh.

Lời là chữ CapCut thật khi xuất dự án. Mỗi câu dưới 35 ký tự để cột chữ bên trái không quá 4 dòng.
