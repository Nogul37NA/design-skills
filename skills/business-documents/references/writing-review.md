# Viết, số liệu và soát tài liệu

## Văn phong
- Câu ngắn, chủ động, một ý một câu; đoạn 2-4 câu; ý song song thành gạch đầu dòng.
- Kết luận/ đề nghị ở câu đầu; lý do theo sau.
- Xưng hô nhất quán: "chúng tôi" - "Quý công ty/ Quý khách" (trang trọng), "anh/ chị" (thân), không trộn.
- Cụ thể thay cho mơ hồ: "giao trong 10 ngày làm việc kể từ khi duyệt mẫu" thay vì "giao sớm nhất có thể".
- Tránh: sáo ngữ ("giải pháp toàn diện hàng đầu"), bị động chồng chất, viết tắt chưa giải thích, từ nội bộ.
- Thuật ngữ nhất quán: đã gọi "hộp quà" thì không đổi thành "set", "giftbox" giữa chừng; tên các bên viết một cách ("Bên A"/ tên riêng).
- Công văn: lịch sự, khách quan, không cảm thán; kết bằng "Trân trọng." và chức danh người ký.

## Số, tiền, ngày
- Tiền Việt: 1.250.000 đồng/ ₫/ VND - chọn một kiểu; không số lẻ. Ngoại tệ: 2 số lẻ, ghi mã (USD) và tỉ giá/ ngày quy đổi nếu có.
- Luôn nói rõ **đã gồm hay chưa gồm thuế GTGT**; thuế tách dòng theo từng mức. Mức thuế, chính sách giảm thuế thay đổi theo thời kỳ - kiểm quy định hiện hành, không mặc định.
- Làm tròn: theo từng dòng rồi cộng; tổng trong bảng là số chuẩn - mọi chỗ khác trong tài liệu (tóm tắt, thư kèm) chép từ đó.
- Chiết khấu: ghi % và số tiền; chiết khấu theo dòng hay toàn đơn phải rõ.
- Ngày: 07/12/2026 (Việt: ngày/tháng/năm); văn bản trang trọng: "ngày 07 tháng 12 năm 2026"; tiếng Anh viết tháng bằng chữ (7 December 2026) để tránh nhầm 07/12 với 12/07.
- Thời hạn: nêu ngày cụ thể hoặc mốc tính ("7 ngày kể từ ngày nhận hàng"), "ngày làm việc" hay "ngày lịch".
- Đơn vị đo theo SI, cách số một dấu cách: 100 g, 2,5 m; khoảng: 10-15 ngày.

## Số tiền bằng chữ
- Viết hoa chữ đầu, kết thúc bằng "đồng": "Bảy mươi tư triệu không trăm hai mươi ba nghìn hai trăm đồng".
- Quy tắc đọc: "mười lăm", "hai mươi mốt", "hai mươi tư", "một trăm lẻ năm" (hoặc "linh" - theo thói quen vùng, nhất quán), nhóm khuyết đọc "không trăm".
- "nghìn"/ "ngàn", "lẻ"/ "linh", "tư"/ "bốn": đều dùng được - theo mẫu của đơn vị; script dùng "nghìn", "lẻ", "tư".
- Số và chữ lệch nhau là lỗi nghiêm trọng: luôn sinh chữ từ số (`dockit.py words`), không gõ tay.

## Song ngữ Việt - Anh
- Hai cách: (1) hai bản riêng cùng số hiệu, (2) song song từng mục (Việt trên/ trái, Anh dưới/ phải, chữ Anh nhạt hoặc nghiêng hơn).
- Ghi rõ bản nào có giá trị khi có khác biệt (thường do hai bên thoả thuận - cần ý kiến pháp lý).
- Định dạng số và ngày theo từng ngôn ngữ; tên riêng tiếng Việt giữ dấu.
- Tiếng Anh thường dài hơn/ ngắn hơn tuỳ câu - kiểm ngắt trang lại. Xem `accessibility-localization`.

## Quy trình soát
1. **Tự kiểm bằng máy**: `dockit.py check` - trường thiếu, chỗ chưa điền, số học, ngày.
2. **Đối chiếu nguồn**: tên pháp lý, MST, địa chỉ (theo giấy đăng ký/ hợp đồng), số tài khoản (theo thông báo của ngân hàng/ kế toán), giá (theo bảng tính đã duyệt).
3. **Đọc ngược số**: người thứ hai đọc to từng số từ nguồn, người kia dò trên tài liệu.
4. **Đọc như người nhận**: họ có biết phải làm gì tiếp không? có câu nào hiểu hai nghĩa?
5. **Kiểm PDF**: đủ trang, ngắt trang, phông, số trang, tên tệp; mở trên điện thoại.
6. **Duyệt**: người có thẩm quyền ký/ duyệt; lưu bản đã gửi (không sửa đè) và tăng phiên bản khi sửa.
- Lỗi hay gặp: chép từ tài liệu cũ còn tên khách cũ; tổng không khớp sau khi sửa một dòng; hiệu lực đã qua; ngày lệch giữa đầu trang và nội dung; số tài khoản thiếu số; ghi chú nội bộ còn sót.

## Lưu ý pháp lý (thông tin chung, không phải tư vấn pháp lý - kiểm văn bản hiện hành)
- **Hoá đơn**: bán hàng hoá, dịch vụ phải lập hoá đơn điện tử theo quy định về hoá đơn, chứng từ; báo giá, đề nghị thanh toán, phiếu thu tự in không thay hoá đơn.
- **Thuế GTGT**: mức thuế theo loại hàng hoá/ dịch vụ và chính sách từng thời kỳ; hỏi kế toán.
- **Hợp đồng**: hình thức, nội dung, thẩm quyền ký, điều khoản phạt và bồi thường có quy định riêng (Bộ luật Dân sự, Luật Thương mại và luật chuyên ngành); cần người có chuyên môn.
- **Chữ ký và con dấu**: người ký phải đúng thẩm quyền (đại diện theo pháp luật hoặc được uỷ quyền bằng văn bản); việc dùng dấu theo điều lệ/ quy chế doanh nghiệp; chữ ký điện tử/ chữ ký số theo pháp luật về giao dịch điện tử - ảnh chụp chữ ký dán vào PDF không phải chữ ký số.
- **Dữ liệu cá nhân**: tài liệu có họ tên, số điện thoại, số giấy tờ, số tài khoản cá nhân - chỉ đưa thông tin cần thiết, gửi đúng người, theo quy định về bảo vệ dữ liệu cá nhân.
- **Lưu trữ**: chứng từ kế toán, hợp đồng có thời hạn lưu trữ theo quy định; giữ bản đã ký và bản nguồn.
- **Bảo mật**: đánh dấu "Bảo mật"/ "Nội bộ" khi cần; kiểm thuộc tính tệp và ghi chú ẩn trước khi gửi PDF/ Word.
