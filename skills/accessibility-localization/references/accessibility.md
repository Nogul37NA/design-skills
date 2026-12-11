# Tiếp cận (accessibility) cho người làm thiết kế

Chuẩn tham chiếu: **WCAG 2.2** (W3C), ba mức A/ AA/ AAA - mục tiêu phổ biến là **AA**. Các con số dưới đây tóm tắt để thiết kế; đối chiếu văn bản WCAG gốc khi đánh giá chính thức.

## Màu và tương phản
| Thành phần | AA | AAA |
|---|---|---|
| Chữ thường | 4,5:1 | 7:1 |
| Chữ lớn (>= 24 px thường, >= 18,7 px đậm) | 3:1 | 4,5:1 |
| Thành phần giao diện (viền ô nhập, nút không có nền, biểu tượng có nghĩa), đồ hoạ thông tin (đường biểu đồ) | 3:1 | - |
| Chữ trang trí, logo, thành phần vô hiệu hoá | không bắt buộc | - |
- Đo chữ trên ảnh/ chuyển màu ở vùng **kém tương phản nhất**; thêm lớp phủ hoặc nền khối.
- Placeholder trong ô nhập cũng là chữ - thường trượt; đừng dùng placeholder thay nhãn.
- Chế độ tối: kiểm lại toàn bộ, tránh trắng tinh trên đen tuyệt đối cho đoạn dài (chói), dùng xám rất đậm cho nền.
- WCAG 3 đang phát triển mô hình tương phản mới (APCA) - có thể tham khảo, nhưng đánh giá tuân thủ hiện vẫn theo WCAG 2.x.

## Không chỉ dùng màu
- Khoảng 8% nam và 0,5% nữ có thiếu hụt sắc giác (phổ biến nhất đỏ - lục).
- Lỗi form: viền đỏ **và** biểu tượng + chữ báo lỗi. Trạng thái: chữ/ biểu tượng kèm màu. Link trong đoạn văn: gạch chân (hoặc tương phản 3:1 với chữ xung quanh + chỉ báo khi rê/ tiêu điểm).
- Biểu đồ: nhãn trực tiếp, khác độ sáng, nét đứt/ ký hiệu điểm, hoa văn; không dùng cặp đỏ - xanh lá là cách phân biệt duy nhất (`py scripts/a11y.py cvd`).
- In đen trắng/ photo: kiểm bản đơn sắc.

## Chữ và bố cục
- Cỡ chữ đoạn văn màn hình >= 16 px; trên di động không để chữ chính < 14 px; dùng đơn vị co giãn (rem).
- Giãn dòng >= 1,5 lần cho đoạn văn; tiếng Việt cần thêm chỗ cho dấu chồng (xem `typography-lettering`).
- Độ dài dòng 45-80 ký tự; canh trái (canh đều tạo "sông trắng", khó cho người chứng khó đọc).
- Người dùng tự tăng giãn dòng 1,5, giãn đoạn 2, giãn chữ 0,12 em, giãn từ 0,16 em -> không được mất nội dung (WCAG 1.4.12).
- Phóng 200% không mất chức năng; tái chảy ở bề rộng 320 px CSS không cuộn ngang (trừ bảng, bản đồ).
- Không đặt chữ trong ảnh (không phóng được, không đọc được, không dịch được).
- Chữ IN HOA đoạn dài khó đọc; dùng cho nhãn ngắn và giãn chữ nhẹ.

## Tương tác
- Mọi chức năng dùng được bằng **bàn phím**; thứ tự Tab theo thứ tự đọc; không bẫy tiêu điểm (trừ hộp thoại có Esc đóng).
- **Chỉ báo tiêu điểm** nhìn rõ (viền 2 px tương phản >= 3:1), không bị che bởi thanh dính (WCAG 2.2: 2.4.11).
- **Vùng chạm** tối thiểu 24 × 24 px CSS (2.5.8, AA) - khuyến nghị 44-48 px cho di động; khoảng cách giữa mục chạm.
- Thao tác kéo thả có cách thay thế bằng chạm/ bấm (2.5.7); cử chỉ nhiều ngón có cách đơn giản.
- Không yêu cầu nhớ/ chép lại (xác thực không chỉ dựa vào giải đố nhận thức, 3.3.8); cho dán mật khẩu, dùng trình quản lý mật khẩu.
- Trợ giúp ở vị trí nhất quán (3.2.6); không bắt nhập lại thông tin đã nhập trong cùng quy trình (3.3.7).
- Thời gian giới hạn: cảnh báo trước và cho gia hạn.

## Cấu trúc và ngữ nghĩa
- Một tiêu đề H1, các cấp không nhảy; mốc trang (header, nav, main, footer).
- Thứ tự đọc (DOM/ thẻ PDF) khớp thứ tự thị giác.
- `lang="vi"` cho trang; đoạn ngôn ngữ khác đánh dấu `lang="en"` để trình đọc màn hình đổi giọng.
- Tiêu đề trang (`<title>`) riêng cho từng trang/ bước.
- Bảng dữ liệu có hàng/ cột tiêu đề; không dùng bảng để dàn trang.

## Biểu mẫu
- Nhãn luôn hiện (không chỉ placeholder), gắn với ô; ghi rõ bắt buộc/ tuỳ chọn bằng chữ.
- Định dạng mong đợi ghi trước (ví dụ "10 chữ số, bắt đầu bằng 0"); chấp nhận nhiều cách nhập (khoảng trắng, dấu chấm) rồi tự chuẩn hoá.
- Lỗi: nêu ô nào, sai gì, sửa thế nào; tóm tắt lỗi đầu form và đưa tiêu điểm tới; không xoá dữ liệu đã nhập.
- Đúng kiểu bàn phím (`inputmode`, `autocomplete`) cho số điện thoại, email, mã OTP.

## Chuyển động, âm thanh, video
- `prefers-reduced-motion`: thay trượt/ phóng bằng mờ dần hoặc tắt; parallax và chuyển cảnh lớn là nguyên nhân chóng mặt.
- Không nhấp nháy quá 3 lần/ giây; tránh vùng nhấp nháy đỏ bão hoà lớn.
- Nội dung tự chạy > 5 giây (carousel, video nền) có nút dừng/ tạm dừng.
- Video: phụ đề đóng (bao gồm âm thanh quan trọng: [chuông cửa]), mô tả âm thanh hoặc bản mô tả khi hình có thông tin không nói thành lời; âm thanh tự phát tắt mặc định.
- Phụ đề: 1-2 dòng, <= 42 ký tự/ dòng, tương phản tốt (nền mờ), đủ thời gian đọc (xem `video-storyboard`).

## Ảnh và đồ hoạ
- Alt mô tả **chức năng/ ý nghĩa** trong ngữ cảnh; ảnh trang trí `alt=""`; ảnh là link: alt nói đích đến.
- Biểu đồ/ infographic: alt tóm tắt kết luận + bảng số liệu hoặc mô tả dài bên cạnh.
- Biểu tượng chỉ hình (không chữ): có nhãn truy cập (aria-label) và chú thích khi rê; biểu tượng lạ nên kèm chữ.

## PDF và tài liệu
- Xuất PDF có thẻ (tagged), đặt ngôn ngữ, tiêu đề tài liệu, thứ tự đọc, alt ảnh, bảng có tiêu đề, dấu trang cho tài liệu dài.
- Không quét ảnh văn bản thành PDF; nếu bắt buộc thì chạy nhận dạng chữ (OCR) và kiểm lại.
- Kiểm bằng công cụ kiểm tra tiếp cận PDF (ví dụ PAC) và trình đọc màn hình. Bản HTML thường tiếp cận tốt hơn PDF.
- Văn bản Word/ slide: dùng kiểu tiêu đề có sẵn, alt ảnh, bảng đơn giản, chạy trình kiểm tiếp cận tích hợp.

## In ấn và không gian
- Ấn phẩm đại chúng/ người lớn tuổi: chữ >= 12 pt cho thông tin quan trọng, giấy mờ (không bóng loá), tương phản cao.
- Bao bì: hướng dẫn dùng và cảnh báo đọc được; không in chữ nhỏ trên nền hoa văn.
- Biển và định hướng: xem `signage-environmental` (cỡ chữ theo khoảng cách, chữ nổi và Braille ở biển tên phòng, độ cao lắp, tương phản, chống loá).

## Kiểm thử
| Cách | Bắt được |
|---|---|
| Script tự động (`a11y.py`, `ui-app-design audit`, axe/ Lighthouse) | tương phản, thiếu alt/ nhãn, cấu trúc cơ bản |
| Bàn phím | thứ tự Tab, bẫy tiêu điểm, chỉ báo tiêu điểm, chức năng chỉ dùng chuột |
| Phóng 200%/ 400%, giãn chữ | tràn, chồng, mất nội dung |
| Trình đọc màn hình (NVDA, VoiceOver, TalkBack) | nhãn, thứ tự đọc, thông báo động, ngôn ngữ |
| Mô phỏng mù màu, đơn sắc | thông tin chỉ bằng màu |
| Người dùng thật (người khiếm thị, lớn tuổi…) | mọi thứ còn lại - quan trọng nhất |
- Ghi kết quả theo tiêu chí, mức độ (chặn/ nghiêm trọng/ nhỏ), vị trí, cách sửa.

## Pháp lý và cam kết (thông tin chung, không phải tư vấn pháp lý)
- Việt Nam có Luật Người khuyết tật (2010) và các văn bản hướng dẫn về tiếp cận công trình, giao thông, công nghệ thông tin; một số dịch vụ công trực tuyến có yêu cầu tiếp cận riêng - đối chiếu văn bản hiện hành.
- Thị trường khác: ví dụ EU có Đạo luật Tiếp cận Châu Âu (EAA, áp dụng từ 06/2025 cho nhiều sản phẩm, dịch vụ số), Mỹ có ADA/ Section 508 - kiểm khi sản phẩm phục vụ thị trường đó.
- Tuyên bố tiếp cận (accessibility statement): nêu chuẩn mục tiêu, mức đạt **đã đánh giá**, phần chưa đạt và kênh phản hồi; không tuyên bố "đạt chuẩn" nếu chưa đánh giá đủ.
