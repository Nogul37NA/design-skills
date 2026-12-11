# Bản đồ số liệu

## Trước tiên: có cần bản đồ không?
- Bản đồ hợp khi **vị trí/ quan hệ không gian** là thông tin (cụm ở miền Trung, ven biển, dọc tuyến đường).
- Nếu chỉ cần so sánh giá trị giữa các vùng, **biểu đồ thanh xếp hạng** thường rõ hơn (`data-infographic`) - có thể đặt cạnh bản đồ.
- Vùng diện tích rất khác nhau (thành phố nhỏ dân đông, tỉnh rộng dân thưa): bản đồ tô màu đánh lừa mắt -> cân nhắc ký hiệu tỉ lệ, bản đồ ô lưới đều (tile/ hex map) hoặc biểu đồ.

## Choropleth (tô màu theo vùng)
- **Chỉ dùng cho giá trị đã chuẩn hoá**: tỉ lệ %, mật độ (người/ km²), bình quân đầu người, chỉ số. Số đếm thô (dân số, số ca) -> ký hiệu tròn tỉ lệ.
- Ghi rõ: đơn vị, năm, nguồn, phương pháp phân lớp.
- Vùng không có dữ liệu: hoa văn gạch chéo/ xám nhạt + mục "Không có dữ liệu" trong chú giải - đừng để trắng giống nhóm thấp nhất.

## Phân lớp
| Phương pháp | Cách chia | Hợp khi | Lưu ý |
|---|---|---|---|
| Quantile | số vùng mỗi lớp bằng nhau | xếp hạng, phân bố lệch | giá trị gần nhau có thể khác lớp; khoảng lớp không đều |
| Khoảng đều (equal) | độ rộng lớp bằng nhau | dữ liệu phân bố đều, người đọc phổ thông | lệch thì phần lớn vùng dồn một lớp |
| Ngắt tự nhiên (Jenks) | theo cụm dữ liệu | dữ liệu có cụm rõ | ngưỡng lẻ, khó so sánh giữa các năm |
| Ngưỡng chọn tay | ngưỡng có ý nghĩa (chuẩn quốc gia, mục tiêu, trung bình) | truyền thông, chính sách | ghi lý do chọn |
| Liên tục (không phân lớp) | dải màu trơn | khám phá | khó đọc giá trị chính xác |
- 3-7 lớp; làm tròn ngưỡng (60, 75, 85 thay vì 61,37); cùng ngưỡng cho nhiều bản đồ cần so sánh (nhiều năm).
- `py scripts/mapkit.py classify …` để so sánh các phương pháp trên dữ liệu thật trước khi chọn.

## Bảng màu
- **Tuần tự** (ít -> nhiều): một sắc, sáng -> tối; lớp cao nhất đậm nhất.
- **Phân kỳ** (hai phía của điểm giữa có nghĩa: 0, trung bình, mục tiêu): hai sắc đối lập, giữa trung tính nhạt.
- **Định tính** (nhóm không thứ tự: loại đất, đảng phái): sắc khác nhau, độ sáng gần nhau, <= 8 nhóm.
- Tránh cầu vồng (thứ tự sáng tối lộn xộn, mù màu đọc sai), đỏ - xanh lá cho hai phía.
- Màu nền/ vùng ngoài phạm vi: xám trung tính để không lẫn với lớp thấp.
- Kiểm mù màu và in đen trắng: bảng tuần tự một sắc thường an toàn nhất.

## Ký hiệu tỉ lệ
- Hình tròn đặt ở tâm vùng, **diện tích** (không phải bán kính) tỉ lệ với giá trị: r = r_max × sqrt(v / v_max).
- Viền trắng, hơi trong suốt khi chồng; vòng to vẽ trước, nhỏ đè lên.
- Chú giải 3 vòng tròn mẫu với giá trị tròn.

## Bản đồ điểm và mật độ
- Mỗi chấm = một sự kiện hoặc N đơn vị (ghi rõ "1 chấm = 100 hộ"); tránh chấm đè dày đặc - dùng lưới lục giác (hexbin) hoặc bản đồ nhiệt.
- Bản đồ nhiệt (heatmap) đẹp nhưng dễ hiểu sai cường độ - ghi rõ phương pháp, bán kính làm mịn.

## Tiêu đề và chú thích
- Tiêu đề là **kết luận** ("Miền núi phía Bắc có tỉ lệ thấp nhất"), phụ đề là mô tả số liệu ("Tỉ lệ hộ dùng nước sạch theo tỉnh, 2025, %").
- Chú thích trực tiếp 1-3 vùng đáng chú ý (giá trị cao nhất/ thấp nhất/ trường hợp đặc biệt).
- Số theo kiểu Việt: 1.250; 3,5 %.
- Dữ liệu minh hoạ: ghi rõ trên bản đồ, không trộn với số liệu thật.

## Lỗi thường gặp
- Tô màu số đếm thô; quá nhiều lớp; ngưỡng lẻ; bảng màu cầu vồng.
- Thiếu đơn vị/ năm/ nguồn; vùng thiếu dữ liệu trông như "thấp nhất".
- Dùng ranh giới cũ (trước sắp xếp hành chính) với số liệu mới hoặc ngược lại - không khớp vùng.
- Bỏ quần đảo/ đảo xa vì "không có số liệu" khi vẽ bản đồ Việt Nam - vẫn phải thể hiện lãnh thổ (xem `map-data.md`).
