# Nguyên tắc thiết kế bản đồ

## Loại bản đồ theo câu hỏi
| Câu hỏi | Loại | Ghi chú |
|---|---|---|
| Đến chỗ này thế nào? | bản đồ vị trí/ chỉ đường | điểm đích + mốc nhận biết + tuyến đi; khung hẹp |
| Trong khu này có gì, ở đâu? | sơ đồ khu (sự kiện, campus, resort, hội chợ) | điểm đánh số + danh sách, lối vào, tiện ích |
| Đi tuyến nào, dừng ở đâu? | sơ đồ tuyến (schematic) | đơn giản hoá góc 45°/ 90°, khoảng cách ga đều, ghi "không theo tỉ lệ" |
| Vùng nào nhiều/ ít? | bản đồ số liệu (choropleth, ký hiệu tỉ lệ) | xem `thematic-maps.md` |
| Không khí, câu chuyện nơi chốn | bản đồ minh hoạ | vẽ tay/ isometric, mốc phóng to, vẫn giữ quan hệ vị trí |
| Ở đây là đâu so với toàn cảnh? | bản đồ định vị (locator) + bản đồ phụ (inset) | khung nhỏ chỉ vị trí trong vùng lớn |

## Khái quát hoá
- **Chọn**: chỉ lớp và đối tượng giúp trả lời câu hỏi.
- **Đơn giản hoá**: bớt điểm đỉnh đường cong, làm thẳng đường nhỏ, gộp toà nhà thành khối.
- **Phóng đại**: đường quan trọng vẽ to hơn tỉ lệ thật; mốc nhận biết (chùa, cây xăng, cầu) phóng to biểu tượng.
- **Dời**: đẩy đối tượng gần nhau để không chồng (sơ đồ), giữ quan hệ trước - sau, trái - phải.

## Thứ bậc và màu
- Thứ tự lớp: nền -> khu vực (công viên, khu dân cư) -> nước -> đường (viền rồi lõi) -> ranh giới -> điểm -> nhãn -> chú giải/ khung.
- Nền ấm nhạt (#F4F1EA) hoặc xám rất nhạt; nước xanh lam nhạt; cây xanh lục nhạt; đường trắng có viền xám ấm hoặc vàng nhạt cho đường chính.
- Màu nhấn đậm (đỏ, cam) chỉ cho thông tin chính: điểm đích, tuyến đi, khu sự kiện.
- Độ bão hoà thấp cho vùng lớn, cao cho điểm nhỏ; tránh nền có hoa văn rối.
- Bản đồ tối (đêm, màn hình lớn): nền xanh than, đường xám, điểm sáng - kiểm tương phản nhãn.

## Ký hiệu
- **Điểm**: hình đơn giản (tròn, vuông, ghim) + màu theo nhóm (<= 6-8 nhóm), cỡ 12-20 px màn hình; viền trắng để tách khỏi nền.
- **Đánh số**: khi > 5-7 điểm gần nhau hoặc nhãn dài - số trong vòng tròn, danh sách trong chú giải, theo thứ tự đi/ quan trọng.
- **Biểu tượng**: dùng biểu tượng quen thuộc (WC, chữ P bãi xe, chữ thập y tế, i thông tin) - bộ biểu tượng thống nhất nét/ khối; xem `signage-environmental` cho bộ biểu tượng công cộng.
- **Đường**: viền (casing) + lõi tạo cảm giác đường; nét đứt cho lối đi bộ/ dự kiến; tuyến đi nét đậm màu nhấn, có mũi tên hướng nếu một chiều.
- **Vùng**: tô nhạt + viền mảnh; vùng chọn nổi bật bằng màu nhấn nhạt + viền đậm.

## Chữ và nhãn
- Phông sans-serif rõ, đủ dấu tiếng Việt (Be Vietnam Pro, Inter, Noto Sans…); một họ phông, phân cấp bằng cỡ/ đậm/ màu/ nghiêng.
- Quy ước: **nước** - chữ nghiêng, màu xanh đậm, theo dòng sông/ giữa hồ; **vùng** - chữ hoa giãn hoặc đậm vừa ở giữa vùng; **đường** - chạy dọc đường, đọc được không lộn ngược; **điểm** - ưu tiên bên phải trên, rồi phải, trái, trên, dưới.
- Cỡ: điểm chính 13-16 px, phụ 11-12 px (màn hình); in: >= 7 pt thường, >= 6 pt nhãn phụ.
- Viền sáng (halo) mảnh quanh chữ trên nền rối; không dùng bóng đổ dày.
- Không chồng nhãn, không đè ký hiệu; bỏ nhãn kém quan trọng thay vì thu nhỏ quá mức.
- Song ngữ: tên Việt trên, tên Anh nhỏ hơn dưới, hoặc chỉ song ngữ cho điểm chính; địa danh giữ tiếng Việt có dấu (không dịch "Hồ Gươm" thành tên khác trừ khi có tên quốc tế phổ biến, có thể ghi kèm).

## Chú giải, thước, hướng
- Chú giải chỉ gồm ký hiệu đang dùng, đặt góc ít dữ liệu; nhóm theo loại; ký hiệu trong chú giải giống hệt trên bản đồ.
- Thước tỉ lệ số tròn (100 m, 200 m, 1 km), chia đôi; với sơ đồ không theo tỉ lệ: ghi rõ và không đặt thước. Thời gian đi bộ ("5 phút") hữu ích hơn mét cho người đi bộ.
- Mũi tên bắc khi bản đồ không hướng bắc lên trên hoặc dùng để định hướng tại chỗ; bản đồ tại chỗ có thể xoay theo hướng người nhìn (ghi rõ "Bạn đang ở đây").
- Nguồn, năm, bản quyền, tác giả ở chân, chữ nhỏ nhưng đọc được.

## Bố cục trang
- Tiêu đề trên (bản đồ số liệu: câu kết luận), phụ đề nêu đơn vị/ thời gian.
- Khung bản đồ chiếm phần lớn; bản đồ phụ định vị nhỏ ở góc nếu người đọc không quen khu vực.
- Bản đồ trên thiệp/ tờ rơi: đơn giản tối đa, địa chỉ chữ + mã QR mở bản đồ số bên cạnh.

## Bản đồ minh hoạ
- Vẽ lại từ dữ liệu thật (truy nét) rồi cách điệu: giữ đúng thứ tự đường, hướng, khoảng cách tương đối.
- Mốc vẽ isometric/ biểu tượng lớn, đường làm mềm; ghi "Bản đồ minh hoạ - không theo tỉ lệ".
- Dùng `illustration-design` cho phong cách, `3d-design iso` cho khối isometric.

## Bản đồ trên web và điện thoại
- Ảnh tĩnh: xuất PNG 2 lần, chữ đủ lớn khi xem trên điện thoại (bản đồ 1.200 px thu về 390 px -> nhãn phải >= 30 px gốc) - hoặc làm phiên bản dọc riêng cho điện thoại.
- Bản đồ tương tác (thư viện bản đồ web, kiểu bản đồ nền tuỳ chỉnh): cùng nguyên tắc màu, thứ bậc; luôn có liên kết "Mở trong ứng dụng bản đồ" và địa chỉ chữ.
- SVG cho web: có `<title>`, `<desc>`; thêm danh sách địa điểm dạng chữ bên cạnh cho trình đọc màn hình.
