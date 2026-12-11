# Planner, sổ tay và văn phòng phẩm

## Planner (sổ kế hoạch)
| Kiểu trang | Bố cục | Hợp với |
|---|---|---|
| Năm (tổng quan) | 12 tháng thu nhỏ trên 1-2 trang | nhìn xa, đánh dấu mốc |
| Tháng | lưới 7 cột x 5-6 hàng trên 2 trang đối | kế hoạch, hạn |
| Tuần dọc | 7 cột theo giờ (7:00-21:00) | người có nhiều cuộc hẹn |
| Tuần ngang | 7 khối ngày + ghi chú trên 2 trang | việc cần làm, linh hoạt |
| Ngày | một trang/ ngày: giờ, 3 ưu tiên, ghi chú | người bận, nhật ký |
| Không ghi ngày (undated) | cùng bố cục, ô ngày để trống | bán quanh năm, không tồn kho theo năm |
- Cấu trúc một cuốn có ngày: trang thông tin cá nhân - lịch năm (năm nay + năm sau) - ngày lễ - 12 x (trang tháng + các trang tuần) - trang ghi chú - danh bạ/ trang tiện ích.
- Số trang: tuần ngang 2 trang/ tuần x 53 + 24 trang tháng + phụ ≈ 140-160 trang; ngày ≈ 380-400 trang (giấy mỏng 70-80 g/m²).
- Tuần bắt đầu thứ Hai là mặc định của planner công việc; thứ Bảy - Chủ nhật có thể gộp ô nhỏ hơn.
- Ghi ngày âm (mùng 1, rằm) và ngày lễ Việt Nam ở trang tháng/ tuần: lấy từ `calkit.py data --out` (JSON đủ từng ngày) để dàn tự động, không gõ tay.
- Phần tử lặp phải **nhạt**: nét kẻ xám 20-40% hoặc màu nhạt, 0,25-0,35 pt; chữ nhãn (thứ, giờ) 6-8 pt màu phụ. Chữ viết tay của người dùng mới là nội dung chính.
- Chừa chỗ: ô viết cao >= 6-7 mm cho một dòng chữ tay.

## Sổ tay - kiểu kẻ
| Kiểu | Thông số thường gặp | Dùng cho |
|---|---|---|
| Kẻ ngang | dòng cách 6-8 mm (7 mm phổ biến; 8 mm học sinh), lề trên 15-20 mm | ghi chép |
| Ô vuông (caro) | ô 5 mm (hoặc 4 mm) | kỹ thuật, bảng biểu |
| Chấm (dot grid) | chấm cách 5 mm, đường kính 0,4-0,6 mm, xám 30-50% | bullet journal, phác thảo |
| Trơn | - | vẽ |
| Ô ly tập viết | ô 2-2,5 mm, 4-5 ô ly một dòng (theo mẫu vở tiểu học Việt Nam) | học sinh tiểu học |
| Cornell | cột gợi ý trái ~1/3, vùng ghi 2/3, tóm tắt dưới | học tập |
- `calkit.py paper --type lined|grid|dot|weekly --size A5 --step 5 --margin 10 [--gutter 6]` sinh một trang SVG đúng mm.
- Lưới nên **đối xứng qua gáy**: trang trái và phải soi gương, lề gáy rộng hơn lề ngoài 3-6 mm (sổ gáy keo/ khâu); sổ lò xo cần lề gáy 12-15 mm cho lỗ.
- Căn lưới sao cho chấm/ ô hai mặt giấy trùng nhau khi soi (in hai mặt chồng khít).
- Trang có tiêu đề: dòng ngày tháng, số trang (giúp làm mục lục), 2-4 trang mục lục đầu sổ.

## Khổ sổ
- A5 (148x210) phổ biến nhất; B5 (176x250) rộng rãi cho học tập; A6 (105x148) bỏ túi; A4 cho sổ họp; khổ hẹp 90x140, 110x210 (du ký).
- Bo góc (bán kính 4-8 mm) bền hơn góc vuông.

## Giấy viết
- 70-80 g/m²: sổ dày, nhẹ, bút bi/ gel ổn; 90-100 g/m²: ít thấu mực bút máy, bút lông; 120+ g/m²: sổ vẽ, bullet journal.
- Giấy không tráng (ford, offset, giấy kem) để viết; màu **trắng ngà/ kem** dịu mắt hơn trắng xanh.
- Thử bút thật trên giấy thật: lem, thấu, loang.

## Bìa và đóng sổ
| Kiểu đóng | Đặc điểm |
|---|---|
| Khâu chỉ + bìa cứng/ mềm | mở phẳng, bền, sang; chi phí cao |
| Keo gáy | rẻ, gáy vuông in chữ được; khó mở phẳng |
| Lò xo | mở 360°, xé trang được; lề gáy lớn |
| Ghim giữa | sổ mỏng <= 64-80 trang |
| Khâu lộ gáy | mở phẳng, có tính thủ công |
- Bìa: giấy 250-350 g/m² cán màng; bìa cứng bọc giấy/ vải/ giả da; ép kim, dập chìm logo; dây thun, dây đánh dấu, túi sau, ống cài bút.
- Tính gáy theo số trang và giấy - như bìa sách (`book-cover-design` có `bookcover.py spec`).
- Sổ doanh nghiệp: vài trang đầu in giới thiệu, giá trị, lịch năm; đừng in logo chìm đậm trên mọi trang - khó viết.

## Giấy ghi chú, bảng kế hoạch, lịch tuần để bàn
- Giấy ghi chú: 80x80, 100x100, A6, A5; 50-100 tờ keo đầu; thiết kế tối giản, logo nhỏ ở chân, vùng viết lớn.
- Bảng kế hoạch tuần/ tháng để bàn (A4 ngang, A3): 52 tờ keo đầu, không ghi ngày.
- Danh sách việc cần làm, phiếu theo dõi thói quen: ô đánh dấu >= 4 mm.

## Bộ văn phòng phẩm đồng bộ
- Giấy tiêu đề, phong bì, danh thiếp, kẹp tài liệu: xem `brand-identity` và `business-documents`.
- Quà tặng cuối năm: lịch + sổ + bút + thiệp trong một hộp - thống nhất màu, chất liệu, cách đặt logo.

## Lỗi thường gặp
- Nét kẻ quá đậm, quá dày - tranh chấp với chữ viết.
- Dòng quá hẹp (dưới 6 mm) hoặc ô ngày quá nhỏ để viết.
- Lề gáy thiếu -> chữ chìm vào gáy; lỗ lò xo đục vào lưới.
- Trang trái/ phải không đối xứng, lưới hai mặt lệch nhau.
- Giấy tráng bóng cho trang viết.
- Planner ghi ngày in muộn -> tồn kho sau tháng 1.
- Gõ tay ngày tháng cho 365 trang.
