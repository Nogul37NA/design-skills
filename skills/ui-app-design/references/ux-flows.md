# UX: nhiệm vụ, cấu trúc, luồng, mẫu hình

## Từ người dùng đến nhiệm vụ
- **Người dùng**: 2-3 nhóm chính, mỗi nhóm một dòng: ai, thiết bị, hoàn cảnh (đi đường, một tay, ánh nắng, mạng yếu), mức quen công nghệ, điều lo.
- **Nhiệm vụ** (job): "Khi [hoàn cảnh], tôi muốn [việc], để [kết quả]". Xếp theo **tần suất × tầm quan trọng**; 3 việc đầu quyết định màn hình chính.
- **Chỉ số**: một chỉ số thành công cho mỗi nhiệm vụ (tỉ lệ hoàn thành, thời gian, số lỗi).
- Không có dữ liệu người dùng: nêu giả định rõ và đề xuất cách kiểm (phỏng vấn 5 người, thử nhanh).

## Cấu trúc thông tin (IA)
- **Nhóm theo cách người dùng nghĩ** (thử xếp thẻ với người thật nếu được), không theo sơ đồ tổ chức công ty.
- **Độ sâu**: việc chính <= 2-3 chạm từ màn hình chính.
- **Điều hướng**:
  | Mẫu | Dùng khi |
  |---|---|
  | Thanh tab dưới (3-5 mục) | Mục cấp cao dùng thường xuyên, mobile |
  | Thanh bên (sidebar) | Web app nhiều mục, desktop |
  | Menu ngăn kéo | Mục phụ nhiều; không giấu việc chính vào đó |
  | Thanh trên + quay lại | Màn con trong luồng |
  | Tìm kiếm nổi bật | Danh mục lớn, người dùng biết mình tìm gì |
- Nhãn mục: danh từ/ động từ ngắn quen thuộc ("Đơn hàng", "Tài khoản"), không sáng tạo ("Khám phá" mơ hồ).
- Luôn cho biết **đang ở đâu** (mục tab sáng, tiêu đề màn) và **quay lại được**.

## Luồng người dùng
Vẽ từ **điểm vào** đến **xong**, ghi mỗi bước: màn hình, hành động, dữ liệu cần, điều có thể sai. Hỏi:
1. Bước nào bỏ được? gộp được? điền sẵn được?
2. Có phải **đăng nhập/ tạo tài khoản** trước khi thấy giá trị? (Cho thử trước, hỏi sau.)
3. Lỗi ở bước nào gây mất công nhất? (Giữ dữ liệu, cho sửa tại chỗ.)
4. Quay lại/ huỷ/ thoát giữa chừng thì sao? (Lưu nháp.)
5. Lần sau quay lại có nhanh hơn không? (Nhớ lựa chọn, đặt lại đơn.)

## Wireframe và prototype
- Bắt đầu **thô** (hộp, chữ thật, không màu) để bàn **cấu trúc và luồng**; chỉ chăm chút hình thức sau khi luồng ổn.
- Dùng `uikit.py proto` để có luồng bấm được; `?all` xem mọi màn cạnh nhau, tìm chỗ thiếu trạng thái.
- Chọn **dữ liệu thật và khó**: tên dài ("Nguyễn Thị Thuỷ Tiên"), số tiền lớn ("12.500.000đ"), danh sách rỗng, 200 mục, văn bản dài.

## Trạng thái (bắt buộc cho mọi màn dữ liệu)
| Trạng thái | Làm gì |
|---|---|
| **Mặc định/ đầy** | Dữ liệu thật, đủ dài và đủ ngắn |
| **Trống** | Giải thích vì sao trống + **một hành động** kế tiếp ("Chưa có đơn. Xem sản phẩm") |
| **Đang tải** | Khung xương (skeleton) giống bố cục thật; không vòng quay trơ nếu > 1 s |
| **Lỗi** | Nói điều gì sai, vì sao (nếu biết), **cách sửa**, nút thử lại; giữ dữ liệu người dùng đã nhập |
| **Thành công** | Xác nhận rõ + bước tiếp theo; không bắt đóng hộp thoại thừa |
| **Ngoại tuyến/ mạng yếu** | Cho xem dữ liệu đã lưu, xếp hàng thao tác, báo trạng thái |
| **Một phần/ đang xử lý** | Hiện tiến độ ("Đang xác minh, thường mất 2 phút") |
| **Không có quyền** | Giải thích + cách xin quyền |
Mỗi thành phần tương tác cũng có trạng thái: mặc định, hover (web), nhấn, focus, vô hiệu, đang tải, lỗi.

## Mẫu hình thường gặp
**Form**
- **Nhãn luôn hiện** phía trên ô (không chỉ placeholder); gợi ý ngắn dưới ô.
- **Chỉ hỏi cái cần.** Mỗi trường thêm làm giảm tỉ lệ hoàn thành. Tách form dài thành bước có tiến độ.
- **Kiểu bàn phím đúng**: `tel`, `email`, `numeric`, `autocomplete` (tên, địa chỉ, one-time-code).
- **Lỗi tại chỗ, đúng lúc**: kiểm khi rời ô hoặc khi gửi, không báo lỗi khi vừa gõ; nói cách sửa ("Số điện thoại cần đủ 10 chữ số"); không xoá dữ liệu đã nhập.
- **Nút gửi mô tả việc** ("Nhận mã xác nhận"), vô hiệu chỉ khi thật sự không thể (nên cho bấm rồi báo thiếu gì).
- **Điền sẵn/ nhớ**: địa chỉ, phương thức thanh toán, lựa chọn trước.
- Một cột; nhóm trường liên quan; trường tuỳ chọn ghi rõ "(không bắt buộc)".

**Đăng nhập/ đăng ký**
- Ưu tiên **số điện thoại + OTP** (quen với người Việt) hoặc đăng nhập mạng xã hội/ Apple/ Google; mật khẩu chỉ khi cần.
- Cho **thấy giá trị trước khi bắt đăng ký**; không "tường đăng nhập" ngay màn đầu.
- OTP: 6 ô hoặc một ô `one-time-code`, tự điền SMS, đếm ngược gửi lại (30-60 s), sửa số điện thoại dễ.
- Quên/ đổi: luồng ngắn, không bắt nhớ câu hỏi bảo mật.

**Onboarding**
- Ngắn: tối đa 3 màn giới thiệu, hoặc bỏ hẳn và dạy khi dùng (gợi ý theo ngữ cảnh).
- Cho **bỏ qua**; đừng chặn người quay lại.
- Xin quyền **ngay trước khi cần**, giải thích lợi ích trước hộp thoại hệ thống.

**Danh sách và tìm kiếm**
- Mỗi dòng: tiêu đề rõ, 1 dòng phụ, trạng thái/ số liệu bên phải; vùng bấm cả dòng (>= 56-64 px cao).
- Tìm kiếm: gợi ý khi gõ, lịch sử, **kết quả trống** có gợi ý ("Thử bỏ bộ lọc"); bộ lọc hiện số kết quả, có "xoá tất cả".
- Danh sách dài: phân trang vô hạn có dấu hiệu tải, hoặc nút "Xem thêm"; sắp xếp mặc định theo điều người dùng cần.
- Thao tác trên dòng: vuốt/ menu 3 chấm là **lối tắt**, mọi thao tác phải có đường rõ.

**Chi tiết sản phẩm/ mục**
- Ảnh/ thông tin chính trên cùng, **hành động chính cố định** (nút "Thêm vào giỏ") ở tầm ngón cái, giá rõ, lựa chọn (biến thể) ngay trong màn.

**Giỏ hàng và thanh toán**
- Hiện **tổng tiền cuối cùng** sớm (gồm phí giao, thuế), không bất ngờ ở bước cuối.
- Ít bước nhất: địa chỉ -> giao hàng -> thanh toán -> xác nhận; cho thanh toán không tạo tài khoản.
- Phương thức thanh toán quen ở Việt Nam: COD, chuyển khoản/ VietQR, ví điện tử, thẻ; hiện mỗi cái bằng tên + biểu tượng rõ (không dùng logo khi chưa được phép).
- Xác nhận: mã đơn, thời gian giao dự kiến, cách theo dõi; **chống bấm hai lần** (vô hiệu nút khi đang xử lý).

**Thông báo và phản hồi**
- **Toast/ snackbar** cho xác nhận nhẹ (tự tắt 4-6 s, có Hoàn tác); **banner** cho thông tin liên quan trang; **hộp thoại** chỉ cho quyết định chặn luồng.
- Xác nhận phá huỷ: nêu rõ hậu quả, nút nguy hiểm màu cảnh báo, nút an toàn là mặc định; ưu tiên **Hoàn tác** hơn "Bạn có chắc?".
- Push notification: có ích và đúng lúc; cho chọn loại thông báo; không spam.

**Dashboard và công cụ nội bộ**
- Trả lời "đang ổn hay không?" trong 5 giây: **số chính + xu hướng + cảnh báo**; chi tiết bên dưới.
- Mật độ cao hơn, ưu tiên bảng/ lọc/ phím tắt; bảng: cột số căn phải, hàng cao >= 40 px, sắp xếp, lọc, chọn nhiều, trạng thái tải/ trống/ lỗi.
- Biểu đồ: xem `dataviz`; một biểu đồ một thông điệp.

## Văn bản giao diện (UX writing)
- **Nút = động từ + đối tượng**: "Đặt hàng", "Lưu thay đổi", "Gửi lại mã"; tránh "OK", "Submit", "Xác nhận" trơn.
- **Lỗi**: điều sai + cách sửa, giọng nhã nhặn ("Mã chưa đúng. Kiểm tra tin nhắn và thử lại."), không "Lỗi 400", không đổ lỗi.
- **Trống**: một câu lý do + một hành động.
- **Xưng hô**: nhất quán ("bạn"); giọng theo thương hiệu nhưng rõ trước, duyên sau.
- **Ngắn**: bỏ từ thừa; một ý một câu; số liệu cụ thể ("Giao trong 2 giờ").
- **Từ cố định** (bảng thuật ngữ): "Giỏ hàng/ Đơn hàng/ Tài khoản" dùng một kiểu; không trộn tiếng Anh tuỳ tiện ("Checkout" vs "Thanh toán").
- **Tiền, ngày, số**: "1.250.000đ", "20/12/2026", "0900 000 000".
- **Độ dài**: tiếng Việt thường dài hơn tiếng Anh 10-30%; chừa chỗ cho nút/ nhãn.
- Hướng dẫn trong ô: ví dụ thật ("0900 000 000"), nhưng không thay nhãn.

## Kiểm thử nhanh
- **5 người, 3 nhiệm vụ**, quan sát không dẫn dắt; ghi chỗ dừng, nhầm, hỏi lại.
- **Thử "5 giây"**: cho xem màn 5 giây rồi hỏi điều nhớ.
- **Thử hành lang** với prototype `proto` trên điện thoại thật.
- Ghi vấn đề theo mức độ: chặn việc, gây chậm, khó chịu; sửa chặn việc trước.
- Skill này không thay nghiên cứu người dùng; đánh dấu rõ điều là giả định.
