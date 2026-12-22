# Chia màn hình: mẹo và cách làm tay

## Chỉnh cho đẹp

| Thấy | Chỉnh |
|---|---|
| ô dọc làm mặt người mất đầu | `--focus 0.3` hoặc nhỏ hơn |
| ba ô ngang trông đều, chán | `--slant 6` tới `10`, hoặc `--rows 1,2` |
| ô vào quá dồn | `--beats 2`, hoặc `--each 0.8` khi không nhạc |
| thanh kéo quét quá nhanh | tăng `--dur`; 6-9 giây là vừa |
| núm che chi tiết cần so | `--handle 0.8` |
| khung nhỏ che nội dung | đổi `--corner`, giảm `--scale` |

Nền giữa các ô: đen cho cảm giác phim, trắng hoặc màu nhạt cho sản phẩm. Viền và bo góc chỉ nên dùng một kiểu trong cả video.

## Làm tay trong CapCut

**Trước sau**: clip trước ở dưới, clip sau làm lớp phủ khớp giờ. Lớp phủ thêm mặt nạ **Chia đôi**, xoay 90 độ, keyframe vị trí từ ngoài khung vào giữa rồi quét hết. Thêm thanh trắng mảnh, keyframe cùng mốc.

**Nhiều ô**: mỗi clip một lớp phủ, mặt nạ chữ nhật, xếp vị trí. Hoạt ảnh vào **Trượt**, dời đầu mỗi lớp tới một phách. Ô chính: keyframe mặt nạ và thu phóng cho tới khi kín khung.

**Cặp ảnh**: nền đen, ảnh dài đúng một nhịp đặt bên trái, nhân bản làm lớp phủ đặt bên phải. Hai ảnh giống hệt, không lật, chạm nhau. Sau mỗi cặp để trống một nhịp đen. Lặp khoảng 8 nhóm ảnh. Clip mở màn thêm hoạt ảnh vào **Mờ dần**. Thêm hiệu ứng zoom một nhịp cho từng nhóm, lớp hạt nhiễu hoà trộn **Làm sáng**, lớp đen có mặt nạ chữ nhật đảo ngược, bo góc, làm mờ mép khoảng 8, thành khung thẻ. Chữ nhỏ có chân kiểu phát sáng đặt giữa, kéo dài cả video.

**Khung nhỏ**: lớp phủ, mặt nạ tròn, viền; đổi chỗ bằng keyframe thu phóng và vị trí.

Tên nút có thể đổi theo phiên bản CapCut.

## Nguồn ý tưởng

Kênh TikTok @edit.v53, làm lại bằng code, không dùng tư liệu của kênh:

- 7671157589484326151: một ảnh nhân đôi trên nền đen, chớp theo nhịp, tên phát sáng ở giữa (`duo`), dựng lại theo khung hình clip gốc.

`compare`, `panels`, `pip` là phần bổ sung, không lấy từ clip nào.
