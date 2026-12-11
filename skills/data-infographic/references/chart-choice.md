# Chọn biểu đồ theo câu hỏi

## Câu hỏi -> biểu đồ
| Câu hỏi | Biểu đồ nên dùng | Tránh |
|---|---|---|
| **So sánh** các nhóm (cái nào lớn nhất?) | thanh ngang `hbar` (sắp xếp), cột `column` nếu <= 6 nhóm ngắn | donut nhiều phần, 3D |
| **Xếp hạng** | thanh ngang sắp xếp, tô sáng mục cần nói | bảng số dày |
| **Xu hướng theo thời gian** | đường `line` (nhiều điểm), cột (ít điểm, <= 8 kỳ) | đường cho dữ liệu không liên tục (nhóm) |
| **Thành phần của tổng** | donut/ tròn (<= 5 phần), thanh chồng 100% `stacked`, ô 100 `waffle` | donut 8 phần, tròn 3D |
| **Thành phần qua nhiều nhóm** | thanh chồng 100% theo hàng | nhiều donut cạnh nhau |
| **Thay đổi trước/ sau** | `dumbbell`, độ dốc (slope) | hai cột đặt xa nhau |
| **Một tỉ lệ dễ cảm nhận** ("34 trên 100 người") | `waffle` (ô 100), số lớn | biểu đồ tròn một phần |
| **Một con số quan trọng** | số lớn (`stats`) + ngữ cảnh (so với gì) | biểu đồ cho một số |
| **Phân bố** | histogram, hộp (box), dải điểm | trung bình đứng một mình |
| **Tương quan** | phân tán (scatter) | đường nối các điểm không có thứ tự |
| **Địa lý** | bản đồ màu (choropleth) theo tỉ lệ, không theo số tuyệt đối; bản đồ chấm | bản đồ khi vùng to lấn át dữ liệu |
| **Quy trình/ thời gian** | `timeline`, `steps` | biểu đồ số |
| **Luồng/ chuyển đổi** | sankey, phễu (funnel) | |
Script làm sẵn: hbar, column, line, donut, waffle, stacked, dumbbell, stats, timeline, steps. Các loại khác: dùng thư viện chuyên (Vega-Lite, D3, Datawrapper, Flourish, matplotlib) theo cùng nguyên tắc dưới đây.

## Quy tắc từng loại
**Thanh ngang (hbar)**
- Sắp xếp giảm dần (trừ khi nhóm có thứ tự tự nhiên: độ tuổi, mức độ).
- Bắt đầu từ 0; nhãn bên trái (chữ dài vẫn vừa), số ở đầu thanh; bỏ trục số.
- Tô sáng 1 thanh (hoặc nhóm) theo thông điệp; còn lại xám. Gom "Khác" xuống cuối.
- <= 12 hàng; nhiều hơn: top 10 + "Khác".

**Cột (column)**
- Thời gian ngắn (<= 8-12 kỳ) hoặc ít nhóm với nhãn ngắn.
- Từ 0; số trên đầu cột; nhãn dưới ngắn (viết tắt có chú thích).
- Cột rộng hơn khe giữa; không cột 3D/ bóng.

**Đường (line)**
- Nhiều điểm thời gian; khoảng cách trục x đúng tỉ lệ thời gian (không trộn năm/ quý).
- Có thể không từ 0 nếu biến động nhỏ có ý nghĩa, **nhưng ghi rõ giá trị trục**; không phóng đại biến động.
- <= 4 chuỗi; tô sáng chuỗi chính, các chuỗi khác xám; nhãn tên ở cuối đường thay chú giải.
- Đánh dấu điểm sự kiện (ra mắt, dịch bệnh) bằng chú thích ngắn.

**Donut/ tròn**
- Chỉ phần của tổng (cộng 100%); <= 5 phần; phần lớn nhất bắt đầu từ 12 giờ, theo chiều kim đồng hồ.
- Nhãn trực tiếp/ chú giải sát, có %; số giữa donut là tổng hoặc thông điệp chính.
- So sánh nhiều nhóm -> thanh chồng 100%, không nhiều donut.

**Ô 100 (waffle/ icon array)**
- Mỗi ô = 1% (hoặc 1 người trong 100); làm tròn về số nguyên ô; ghi rõ "mỗi ô = …".
- Tốt cho rủi ro/ tỉ lệ cần "cảm" ("1 trong 5 người").

**Thanh chồng 100% (stacked)**
- <= 4-5 phần; phần quan trọng nhất đặt sát gốc (dễ so sánh); màu có thứ tự nếu dữ liệu có thứ tự (rất không đồng ý -> rất đồng ý: dải màu phân kỳ).
- Ghi % trong đoạn khi đủ rộng; đoạn nhỏ ghi ngoài hoặc bỏ.

**Trước/ sau (dumbbell)**
- Hai chấm nối bằng thanh; màu "trước" xám, "sau" nhấn; sắp theo độ thay đổi; số ở hai đầu.

**Số lớn (stats)**
- 2-4 số; mỗi số kèm câu giải thích và **so với gì** ("tăng 12% so với 2025"); số ngắn (68%, 3,4, 1,2 tr).

## Lỗi gây hiểu sai
1. **Cắt trục cột/ thanh** (không từ 0) -> khác biệt nhỏ trông khổng lồ.
2. **Diện tích/ thể tích** biểu thị số (hình người to gấp đôi = gấp 4 diện tích).
3. **3D, phối cảnh** làm méo tỉ lệ.
4. **Donut/ tròn nhiều phần**, phần không cộng 100%.
5. **Hai trục y** (dual axis) gợi tương quan giả.
6. **Trộn kỳ** (tháng với quý) hoặc khoảng thời gian không đều trên trục x.
7. **Số tuyệt đối trên bản đồ** (vùng đông dân luôn "nhiều nhất") -> dùng tỉ lệ trên dân số.
8. **Chọn khoảng thời gian có lợi** (cherry-picking); ẩn mẫu nhỏ.
9. **Trung bình che phân bố**; % không có mẫu số (n).
10. **Tương quan nói thành nhân quả**.
11. **Màu cầu vồng** cho dữ liệu liên tục; đỏ-xanh lá là cặp phân biệt duy nhất.
12. **Làm tròn khiến tổng 99%/ 101%** mà không ghi chú.

## Màu trong biểu đồ
- **Xám + một màu nhấn** là mặc định; màu nhấn = điều cần nhìn.
- **Phân loại** (nhóm không thứ tự): <= 6 màu khác sắc độ, có nhãn; theme `ink`/ `night` có sẵn 6 màu đã kiểm >= 3:1 với nền.
- **Tuần tự** (ít -> nhiều): một sắc, đậm dần (nhạt = ít).
- **Phân kỳ** (âm/ dương, không đồng ý/ đồng ý): hai sắc đối nhau, giữa trung tính.
- **Ý nghĩa văn hoá**: đỏ ở Việt Nam có thể là may mắn hoặc cảnh báo; tài chính: tăng/ giảm có thể dùng xanh/ đỏ nhưng phải kèm dấu (+/−, mũi tên).
- **Mù màu**: tránh đỏ-xanh lá đứng riêng; dùng độ sáng khác nhau + nhãn chữ; thử bằng chế độ giả lập mù màu.
- **Nền tối**: màu sáng hơn, ít bão hoà hơn; kiểm lại tương phản.

## Chữ và số trong biểu đồ
- Cùng họ chữ với thiết kế (sans dễ đọc cho nhãn: Be Vietnam Pro); số **tabular** khi xếp cột.
- Cỡ trên ảnh 1080 px: nhãn 20-22 px, số 22-24 px đậm, tiêu đề 34-40 px, nguồn 18-20 px.
- **Định dạng Việt**: 1.250.000; 3,5; 42%; "1,2 tỷ đồng", "850 nghìn"; đơn vị ở phụ đề nếu lặp lại ("triệu đồng") để nhãn gọn.
- Làm tròn theo độ chính xác của dữ liệu (khảo sát 1.200 người: % số nguyên là đủ).
- Không xoay chữ trục x quá 45°; dùng thanh ngang khi nhãn dài.
