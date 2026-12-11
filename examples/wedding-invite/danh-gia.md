# Thiệp mời cưới — tóm tắt thiết kế và tự chấm

## Thiết kế
- Hướng: lãng mạn, tinh tế, hiện đại (tránh: rườm rà). Ý tưởng đặc trưng: **khung vòm cửa (arch) viền vàng kim kép**, cụm hoa hồng nét mảnh "leo" trên vai vòm.
- Font (2 họ): **Great Vibes** cho tên (đã render thử: Khôi, Thảo, Hữu, Ắ Ệ Ổ Ợ Ữ đều đúng), **Playfair Display** cho mọi thông tin.
- Màu: nền kem #F8F3EC (60%), xanh xô thơm #8E9E80 / chữ rêu sẫm #38412F (30%), hồng phấn #EBCBC1 + vàng kim #B08D4F (10%).
- Hoa lá: SVG sinh bằng code (lá liễu, bạch đàn, hoa hồng xoắn, nụ, cành hạt vàng), không dùng ảnh từ mạng.
- Mặt sau: thông tin hai họ, dòng chấm để viết tên khách, giờ tiệc lớn + lịch tháng có trái tim đánh dấu ngày cưới.

## Kiểm tra
- Kích thước: PNG in 1571x2173 px, 300 dpi (133x184 mm = 5x7 inch + tràn lề 3 mm); PDF 2 trang 133x184 mm, chữ vector, font nhúng; ảnh điện thoại 1080x1920.
- Vùng an toàn (đo tự động từng dòng chữ): chữ gần mép nhất cách mép cắt **11,3 mm** (yêu cầu ≥ 5 mm). Bản điện thoại: lề nhỏ nhất 79 px.
- Tương phản: chữ chính 9,7:1; chữ phụ 5,2:1; chữ vàng nhỏ 5,1:1; số 20 trắng trên tim 5,0:1.
- Dấu tiếng Việt: soi ảnh 300 dpi ở 100%, không có dấu bị cắt hay chồng dòng.

## Điểm (theo critique-checklist)
```
Tổng: 89/100  (A 19 | B 17 | C 18 | D 18 | E 17)
Mạnh: phân cấp rõ (tên → ngày → địa điểm); palette gọn 3 màu + vàng kim; dấu tiếng Việt chuẩn ở cả chữ viết tay.
Còn mở: nhãn nhỏ 7 pt (chữ hoa giãn) nên in thử để xem độ rõ; mặt sau nhiều khối căn giữa (đã có khối giờ + lịch lệch hai cột để phá nhịp).
Giả định: thông tin là mẫu; ngày âm lịch 12/11 Bính Ngọ cần tự kiểm lại khi đổi ngày.
```
- E (kỹ thuật) trừ điểm vì: mục responsive/focus không áp dụng cho bản in; màu hoa lá lặp lại trong JS (biến `C`) thay vì đọc từ CSS.
- In ấn: trình duyệt xuất RGB; nếu in offset cần CMYK, nhờ nhà in chuyển đổi và in thử màu vàng kim (hoặc dùng ép kim cho phần viền vòm).

## Cách sửa thông tin
1. Mở `thiep-cuoi.html`, sửa khối `const WEDDING = {...}` ở đầu file (tên, ngày, giờ, địa điểm, hai họ, hồi âm). Thứ trong tuần và lịch tự tính; **ngày âm lịch gõ tay**.
2. Chạy `python render.py` để xuất lại PNG + PDF. Thêm `--debug` để xem khung mép cắt (đỏ) và vùng an toàn (xanh).
3. Mở `thiep-cuoi.html` trực tiếp trong trình duyệt để xem cả 3 bản cạnh nhau.
