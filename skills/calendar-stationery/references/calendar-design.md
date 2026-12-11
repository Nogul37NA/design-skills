# Thiết kế lịch

## Loại lịch
| Loại | Mô tả | Khổ thường gặp (mm) | Xem từ |
|---|---|---|---|
| Treo tường 13 tờ | bìa + 12 tháng, lò xo hoặc nẹp trên | 300x420 (A3), 350x500, 380x530, 400x600 | 2-3 m |
| Treo tường 7 tờ | bìa + 6 tờ, mỗi tờ 2 tháng (hoặc in 2 mặt) | 400x600, 430x630, 520x750 | 2-4 m |
| Treo tường 1 tờ/ 5 tờ | cả năm một tờ hoặc theo quý | 400x600, 520x750 | 2-4 m |
| Để bàn chữ A | 13 tờ + đế carton gập tam giác, lò xo trên | 210x148, 240x160, 160x200 (đứng) | 0,5-0,7 m |
| Để bàn hộp/ đế gỗ | thẻ rời 12-13 tờ cắm đế | 100x150, 148x105 | 0,5 m |
| Bloc | xé từng ngày, 365 tờ, số ngày rất lớn | 145x205 đến 300x400 | 3-5 m |
| Poster cả năm | 12 tháng một tờ | A2, A1, 500x700 | 1-3 m |
| Túi/ thẻ | cả năm trên thẻ nhỏ | 85x55, 90x54 | cầm tay |
| Lịch sổ/ planner | xem `stationery-planner.md` | A5, B5 | cầm tay |
- Khổ in thực tế theo khổ giấy và máy của xưởng - hỏi khổ kinh tế trước khi chốt.
- Tỉ lệ hình : lưới của lịch treo tường thường 1:1 đến 2:1 (hình lớn hơn khi lịch thiên về trang trí; lưới lớn hơn khi dùng để ghi chú).

## Lưới tháng
- 7 cột; **5 hoặc 6 hàng** tuỳ tháng - thiết kế cho trường hợp 6 hàng (ví dụ tháng 31 ngày bắt đầu Chủ nhật trong lưới bắt đầu thứ Hai). Không gộp hai ngày vào một ô (kiểu "24/31") nếu có thể tránh.
- **Tuần bắt đầu**: thứ Hai (theo tuần làm việc, chuẩn ISO; phổ biến ở lịch công sở Việt Nam) hoặc Chủ nhật (lịch truyền thống, lịch kiểu Mỹ). Chọn một kiểu cho cả bộ và ghi rõ trong brief.
- Tên thứ: `T2 T3 T4 T5 T6 T7 CN` hoặc đủ chữ; có thể kèm tiếng Anh nhỏ nếu khách quốc tế.
- Ngày của tháng trước/ sau: để trống hoặc in rất nhạt; đừng để lẫn với ngày trong tháng.
- Số tuần (tuần 1-53) hữu ích cho lịch công sở.
- Ô ngày để ghi chú: cao >= 18-20 mm; nền sáng, giấy không tráng bóng.

## Số ngày
- Là thông tin số một: lớn, rõ, số lining (cao bằng nhau), ưu tiên tabular để thẳng cột.
- Cỡ tham khảo theo khoảng cách đọc: chiều cao chữ số ≈ khoảng cách / 200-250. Treo tường xem 3 m -> số cao 12-15 mm; để bàn 0,6 m -> 3-4 mm tối thiểu, thường 5-7 mm.
- Phông: không chân hoặc có chân rõ nét; tránh phông nét mảnh, phông trang trí cho số ngày. Phân biệt rõ 1-7, 3-8, 6-9.
- Chủ nhật và ngày lễ: màu nhấn (đỏ truyền thống) **và** nên thêm dấu hiệu thứ hai cho ngày lễ (nhãn, chấm, nền nhạt) - người mù màu đỏ-lục vẫn nhận ra. Thứ Bảy có thể màu thứ ba hoặc như ngày thường.
- Tương phản số ngày - nền >= 4,5:1; màu nhấn >= 3:1.

## Âm lịch Việt Nam
- Tháng âm bắt đầu vào ngày **sóc** (không trăng) tính theo **giờ Việt Nam (UTC+7)**; vì khác múi giờ, lịch âm Việt Nam đôi khi lệch lịch Trung Quốc một ngày hoặc cả tháng (ví dụ Tết 1985).
- Năm âm có 12 tháng, 29 hoặc 30 ngày; khoảng 3 năm thêm một **tháng nhuận** (năm 13 tháng). Tháng nhuận mang tên tháng trước nó: "tháng Sáu nhuận".
- Tên tháng: Giêng (1), Hai… Mười, Một (11), Chạp (12). Năm theo **can chi**: 2025 Ất Tỵ, 2026 Bính Ngọ, 2027 Đinh Mùi, 2028 Mậu Thân.
- Cách trình bày trên lịch:
  - Ngày âm nhỏ ở góc/ cạnh số dương, cỡ 35-45% số dương, màu phụ.
  - Ngày **mùng 1** ghi kèm tháng (`1/2`), tháng nhuận thêm ký hiệu (`1/6n`); **rằm (15)** thường nhấn màu.
  - Lịch tối giản: chỉ in mùng 1 và rằm.
  - Dòng phụ đầu tháng: "Âm lịch: 25/12 - 23/1 năm Đinh Mùi".
- Lịch bloc truyền thống còn có can chi ngày/ tháng, tiết khí, giờ hoàng đạo - cần nguồn dữ liệu chuyên; `calkit.py` không tính các mục này.
- `calkit.py lunar/ data` tính ngày âm; đối chiếu nguồn thứ hai trước khi in số lượng lớn.

## Ngày lễ và sự kiện
- **Nghỉ lễ có hưởng lương** (theo Bộ luật Lao động hiện hành - kiểm văn bản mới nhất): Tết Dương lịch 1/1; Tết Âm lịch 5 ngày; Giỗ Tổ Hùng Vương 10/3 âm; 30/4; 1/5; Quốc khánh 2 ngày (2/9 và một ngày liền kề). Lịch nghỉ cụ thể, nghỉ bù khi trùng cuối tuần, hoán đổi ngày làm: theo thông báo hằng năm.
- **Kỷ niệm, lễ tết phổ biến**: Ông Công Ông Táo 23 tháng Chạp, Giao thừa, Rằm tháng Giêng, 14/2, 8/3, Phật đản 15/4 âm, Đoan Ngọ 5/5 âm, 1/6, Vu Lan 15/7 âm, Trung thu 15/8 âm, 20/10, 20/11, Giáng sinh 24-25/12.
- Lịch ngành/ doanh nghiệp: thêm ngày truyền thống của ngành, ngày thành lập, hội chợ, hạn thuế… - **khách hàng cung cấp và ký duyệt** danh sách.
- Nhãn ngày lễ ngắn (<= 20-28 ký tự), cỡ nhỏ nhưng >= 6 pt với lịch để bàn, >= 7-8 pt với lịch treo tường.
- Đừng nhồi: lịch treo tường chỉ nên có ngày nghỉ và vài ngày chính; phần còn lại để người dùng tự ghi.

## Bộ 12 hình
- Một **chủ đề** xuyên suốt (12 loại trà, 12 phố cổ, 12 con giáp, 12 sản phẩm) và một **hệ thống** cố định: cùng phong cách, bảng màu, cách cắt cúp, vị trí chữ.
- Hình hợp mùa: xuân (tháng 1-3) hoa, Tết; hè biển, sen; thu trăng, lá; đông ấm áp. Tháng có Tết thường là hình mạnh nhất.
- Tờ bìa: năm thật lớn, tên/ logo, chủ đề; thường kèm lời chúc năm mới.
- Hình không được lấn át lưới ngày: tách bằng khoảng trắng hoặc dải nền.
- Ảnh >= 300 ppi ở cỡ in (lịch khổ lớn xem xa chấp nhận 200); quyền sử dụng cho in và tặng/ bán.
- Tránh hình nhạy cảm theo văn hoá khi làm quà tặng (màu tang, hình ảnh tôn giáo dùng tuỳ tiện).

## Lịch doanh nghiệp (quà tặng)
- Là quảng cáo ở lại trên bàn khách hàng 365 ngày: **hữu ích trước, thương hiệu sau**. Logo vừa phải ở chân/ đế; không biến mỗi tờ thành tờ rơi.
- Thông tin cố định ở đế hoặc chân trang: tên công ty, điện thoại, web, mã QR (đủ lớn, đã quét thử).
- Lịch để bàn: đế là chỗ in thương hiệu lớn nhất và luôn nhìn thấy; mặt sau mỗi tờ có thể in hình/ thông điệp cho người đối diện.
- Màu thương hiệu làm màu `panel`/ nhấn; giữ đỏ (hoặc màu khác biệt rõ) cho ngày lễ nếu màu thương hiệu không phải đỏ.
- Bộ quà Tết đồng bộ: lịch + thiệp + bao lì xì + túi (xem `event-invitation-design`, `packaging-design`).

## Lịch bán lẻ/ nghệ thuật
- Hình là lý do mua: lưới ngày gọn, tinh; giấy và gia công tốt.
- Có mã vạch, giá, thông tin nhà phát hành ở bìa sau/ bao ngoài. Lịch (đặc biệt lịch bloc) là xuất bản phẩm có quy định cấp phép riêng - đơn vị phát hành chịu trách nhiệm (thông tin chung, không phải tư vấn pháp lý).
