# Hội đồng review 5 vai

Bước bắt buộc trước khi giao mọi thiết kế ảnh/motion. Máy (`check`) chỉ đo được tầng **Đúng**; hội đồng chấm tầng **Rõ** và **Hay**.
Mỗi vai nhìn một lăng kính riêng để không bỏ sót góc nào. Đây là kỷ luật tự review, không phải ý kiến người thật — nói rõ điều đó khi trình bày.

## Quy trình

1. `py tools/design.py review <thư mục>` → chạy `check` + đo số liệu cho từng vai → `_check/review.md` (phiếu chấm có sẵn số liệu) và `_check/*-review.jpg`.
2. Sửa hết lỗi ❌ của `check` trước. Chấm thẩm mỹ trên một bản còn lỗi kỹ thuật là phí công.
3. Mở ảnh review (gốc · làm mờ · xám · cỡ feed · 8 khoảnh khắc) và ảnh xuất thật. Từng vai trả lời câu hỏi của mình, chấm /10, ghi 1–3 việc sửa **cụ thể và làm được** (sai: "đẹp hơn"; đúng: "cụm hoa story thưa ra, bông to nhỏ 17–33px, thêm viền sáng cho thân cành").
4. Tổng hợp: điểm trung bình, ưu tiên theo tác động. Trình bày cho người dùng, hỏi sửa những việc nào.
5. Sau khi sửa: chạy lại `review`, xem lại ảnh. Mỗi phát hiện mới mà máy đo được → thêm luật vào `design.py` (luật chỉ bắt được cái đã sửa rồi là luật vô dụng: thử luật trên bản cũ trước).

## Năm vai

| Vai | Soi gì | Máy đo sẵn | Dấu hiệu điểm thấp |
|---|---|---|---|
| **Art Director** | Ý tưởng riêng, điểm nhìn đầu tiên, khoảng trống, mật độ | – (chấm bằng mắt) | Công thức quen thuộc của thể loại; đổi tên vẫn dùng được; mảng hình đều đặn như clip-art |
| **Typographer** | Phân cấp, thang cỡ, căn quang học, nhịp dọc, ngắt dòng | `check`: contrast, khoảng cách mực, lệch mép quang học, số tông màu | Mép trái lệch vài px; phần tử phụ "gần khớp" (lệch 3–8px); tách từ ghép tiếng Việt |
| **Màu sắc & văn hoá** | Cảm xúc màu, một màu nhấn, biểu tượng văn hoá | Màu nền trung bình (L, S); cảnh báo màu đậm quá tối | Nền đục/ngả nâu; theme phụ mất tinh thần chủ đề; biểu tượng sáo rỗng hoặc sai |
| **Motion Designer** | Hook giây đầu, thứ tự kể chuyện, đoạn giữ, easing, vòng lặp | Thời điểm tiêu đề đọc được; đoạn đứng im dài nhất; biểu đồ nhịp chuyển động | Tiêu đề xuất hiện sau 1.5s; đứng im > 2s; chuyển động không có mục đích |
| **Social & hiệu quả** | Đọc ở cỡ feed, safe zone, dung lượng, cá nhân hoá | Cỡ tiêu đề ở bề rộng 300px; có `Scene({ params })` | Tiêu đề < 11px ở cỡ feed; muốn đổi tên/logo phải sửa code |

## Thang điểm

- **9–10**: đáng đưa vào portfolio; không còn việc sửa đáng kể.
- **7–8**: giao được; còn 1–3 việc nâng chất.
- **5–6**: đúng nghề nhưng an toàn/chung chung, hoặc có một lỗi nhìn thấy ngay.
- **≤ 4**: hỏng mục tiêu (không đọc được, sai thông điệp, sai văn hoá).

Giao khi: `check` 0 lỗi ❌, trung bình ≥ 7.5, không vai nào < 6.

## Bài học đã thành luật máy đo (từ thiệp Tết 2027)

| Phát hiện của hội đồng | Luật tự động |
|---|---|
| Tiêu đề hiện ở giây 2–3 | `review`: tiêu đề đọc được > 1.0s ⚠️, > 1.5s ❌ |
| 3.5s cuối chỉ có vài cánh hoa | `review`: đứng im > 2s ⚠️ |
| Nền đỏ ngả nâu (L 18–21%) | `review`: màu đậm có L < 25% ⚠️ |
| Không có tên người gửi | `review`: thiếu `params` ⚠️ |
| "thịnh" thụt 9px, dòng chạm 2px, 4 tông chữ | `check`: lệch mép quang học, khoảng cách mực chữ, số tông màu |
| Chữ trong ấn tràn ra ngoài (padding % tính theo khối cha) | `check`: contrast 1.0:1 ở vùng chữ → lộ ra ngay |
