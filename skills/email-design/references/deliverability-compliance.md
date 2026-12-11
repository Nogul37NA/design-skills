# Vào hộp thư và tuân thủ

(Thông tin chung để thiết kế đúng hướng, không phải tư vấn pháp lý - doanh nghiệp đối chiếu văn bản hiện hành và quy định của nhà cung cấp hộp thư.)

## Xác thực tên miền gửi
- **SPF**: khai báo máy chủ được gửi thay tên miền.
- **DKIM**: chữ ký số cho thư, khoá do dịch vụ gửi cấp, đặt bản ghi DNS.
- **DMARC**: chính sách khi SPF/ DKIM không khớp (`p=none` để theo dõi -> `quarantine`/ `reject`), nhận báo cáo.
- Từ 02/2024 Gmail và Yahoo yêu cầu người gửi số lượng lớn (khoảng 5.000 thư/ ngày tới Gmail) có SPF + DKIM + DMARC, tên miền "From" khớp, **hủy đăng ký một chạm** (header `List-Unsubscribe` + `List-Unsubscribe-Post`) và tỉ lệ báo spam thấp (dưới 0,3%, nên dưới 0,1%) - kiểm yêu cầu cập nhật của từng nhà cung cấp.
- Gửi từ tên miền riêng của doanh nghiệp (không dùng địa chỉ Gmail/ Yahoo miễn phí làm From cho email hàng loạt); tên miền phụ cho email tiếp thị (ví dụ `news.thuonghieu.vn`) tách uy tín với email giao dịch.

## Danh sách người nhận
- Chỉ gửi cho người **đã đồng ý** nhận loại email đó; ghi lại thời điểm, nguồn, nội dung đồng ý.
- Xác nhận hai bước (double opt-in) giảm địa chỉ sai và bẫy spam.
- Không mua/ thuê danh sách, không thu thập email từ web.
- Gỡ ngay địa chỉ trả về lỗi vĩnh viễn (hard bounce), người hủy đăng ký, người báo spam; định kỳ làm sạch người không tương tác lâu (gửi email "bạn còn muốn nhận?" trước).
- Hâm nóng tên miền/ IP mới: tăng lượng gửi dần, bắt đầu với người tương tác nhiều.

## Nội dung ảnh hưởng tới hộp thư
- Tỉ lệ chữ/ ảnh hợp lý (không email chỉ một ảnh lớn), HTML sạch, có bản chữ thuần.
- Tiêu đề trung thực, không thủ thuật đánh lừa; link tới tên miền uy tín, không rút gọn link bằng dịch vụ rút gọn công cộng.
- Tần suất ổn định, nội dung người nhận mong đợi -> ít báo spam (yếu tố quan trọng nhất).

## Hủy đăng ký và tuỳ chọn
- Link hủy đăng ký dễ thấy ở chân email (không chữ xám nhạt cỡ 9 px), hoạt động **không cần đăng nhập**, xử lý nhanh (Gmail/ Yahoo yêu cầu trong 2 ngày với hủy một chạm).
- Trang tuỳ chọn: chọn loại email, giảm tần suất, tạm dừng - giữ người nhận thay vì mất hẳn.
- Nói lý do người nhận nhận email ("Bạn nhận email này vì đã đăng ký tại…").

## Quy định tại Việt Nam (tham khảo, kiểm văn bản hiện hành)
- **Thư điện tử quảng cáo** và chống thư rác: Nghị định 91/2020/NĐ-CP về chống tin nhắn rác, thư điện tử rác, cuộc gọi rác - nhìn chung yêu cầu sự đồng ý của người nhận trước khi gửi quảng cáo, có cách từ chối nhận, gắn nhãn/ thông tin người gửi rõ ràng; xem chi tiết (giới hạn số lần, khung giờ, nội dung bắt buộc) trong văn bản.
- **Dữ liệu cá nhân**: Nghị định 13/2023/NĐ-CP về bảo vệ dữ liệu cá nhân và Luật Bảo vệ dữ liệu cá nhân (có hiệu lực từ 01/01/2026) - đồng ý xử lý dữ liệu cho mục đích tiếp thị, quyền rút lại đồng ý, bảo mật danh sách.
- **Nội dung quảng cáo**: Luật Quảng cáo và quy định chuyên ngành (thực phẩm, thuốc, mỹ phẩm, tài chính… có yêu cầu riêng); thông tin khuyến mại (mức giảm, thời hạn, điều kiện) đúng sự thật, theo quy định về khuyến mại thương mại.
- Gửi cho người nhận ở nước khác: áp dụng luật nơi đó (ví dụ GDPR/ ePrivacy ở EU, CAN-SPAM ở Mỹ yêu cầu địa chỉ bưu chính thật và hủy đăng ký trong thời hạn quy định, CASL ở Canada).

## Email giao dịch
- Mục đích chính là thông tin giao dịch người dùng đã yêu cầu (xác nhận đơn, hoá đơn, mật khẩu) - thường không cần đồng ý tiếp thị, nhưng nếu chèn quảng cáo nhiều có thể bị xem là email tiếp thị.
- Gửi tức thì, nội dung giao dịch trước, rõ người gửi; không gửi mật khẩu dạng chữ; link đặt lại mật khẩu hết hạn ngắn, cảnh báo nếu không phải bạn yêu cầu.
- Không đặt thông tin nhạy cảm (số thẻ đầy đủ, giấy tờ tùy thân) trong email.

## Bảo mật và lòng tin
- Email từ thương hiệu nên dạy khách nhận diện thư thật: luôn cùng tên miền, không bao giờ hỏi mật khẩu/ OTP qua email.
- BIMI (logo thương hiệu cạnh thư trong một số hộp thư) cần DMARC ở mức thực thi và thường cần chứng chỉ logo - tuỳ chọn cho thương hiệu lớn.
- Không thiết kế email giả giao diện ngân hàng/ dịch vụ khác; mẫu thử dùng tên miền `example.com`.
