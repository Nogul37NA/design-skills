# Thành phần và mẫu

## Chọn thành phần để làm trước
- Xếp theo **tần suất dùng x độ không nhất quán hiện tại** (từ kiểm kê). Thường là:
  1. Nút  2. Ô nhập văn bản  3. Chọn (ô kiểm, nút chọn, công tắc)  4. Danh sách thả  5. Thẻ  6. Hộp thoại  7. Thông báo (nội tuyến, nổi)  8. Nhãn/ huy hiệu  9. Thẻ chuyển (tab)  10. Điều hướng  11. Bảng  12. Khung xương/ đang tải
- Quy tắc ba lần: một thứ xuất hiện ở ba nơi với cùng mục đích thì mới đưa vào thư viện. Dùng một lần -> để ở sản phẩm.
- Dùng nền có sẵn khi được: thư viện thành phần không kiểu (headless) lo hành vi và tiếp cận; hệ thống chỉ lo hình và token.

## Cấu tạo một thành phần
- **Bộ phận** (anatomy): ví dụ nút = khung + icon trước + nhãn + icon sau; đánh số trên hình.
- **Biến thể**: theo mức nhấn (chính, phụ, viền, chữ), theo ý nghĩa (nguy hiểm), theo cỡ (nhỏ 32, vừa 40, lớn 48). Giữ ít: mỗi biến thể thêm là thêm tổ hợp phải kiểm.
- **Trạng thái**: mặc định, rê chuột, tiêu điểm, nhấn, vô hiệu, đang tải; ô nhập thêm lỗi, chỉ đọc; chọn thêm đã chọn/ nửa chọn.
- **Hành vi nội dung**: nhãn dài thì xuống dòng hay cắt? bề rộng tối thiểu/ tối đa? icon đứng một mình cần tên truy cập.
- **Token dùng**: liệt kê token ngữ nghĩa của từng bộ phận ở từng trạng thái.
- **Khoảng cách**: đệm trong, khoảng cách giữa các bộ phận; khoảng cách ngoài do nơi chứa quyết định (thành phần không tự mang lề ngoài).

## API (thuộc tính) - thống nhất giữa thiết kế và mã
- Cùng tên ở hai phía: biến thể trong công cụ thiết kế `variant=primary, size=md` <-> thuộc tính mã `variant="primary" size="md"`.
- Tên thuộc tính nhất quán giữa các thành phần: luôn `size`, `variant`, `disabled`, `loading`; giá trị cùng bộ (`sm, md, lg`).
- Ưu tiên ghép (composition) hơn công tắc: `<Card><CardHeader/>…</Card>` linh hoạt hơn 15 thuộc tính bật/ tắt.
- Mặc định an toàn: không truyền gì vẫn ra thành phần dùng được, đúng tiếp cận.
- Không mở cửa hậu `style`/ `className` tuỳ ý cho màu và khoảng cách trong - nếu cần nhiều, thiếu biến thể.

## Tiếp cận dựng sẵn
- Phần tử đúng nghĩa (`button`, `a`, `input`, `label`); vai trò ARIA chỉ khi không có phần tử gốc.
- Bàn phím: Tab tới được, Enter/ Space kích hoạt, Esc đóng, mũi tên trong nhóm (tab, menu, nút chọn).
- Tiêu điểm thấy rõ (viền 2 px, tương phản 3:1), không bị che; hộp thoại giữ tiêu điểm bên trong và trả lại khi đóng.
- Tên truy cập cho nút icon; lỗi ô nhập gắn bằng `aria-describedby`; thay đổi động được thông báo.
- Vùng chạm 44x44; tương phản theo token đã kiểm.
- Thành phần đúng tiếp cận từ gốc thì mọi màn hình dùng nó đều được hưởng - đây là lợi ích lớn nhất của hệ thống.

## Tài liệu một thành phần (mẫu)
1. **Tên và một câu mô tả**.
2. **Khi dùng/ khi không dùng** (và dùng gì thay).
3. **Cấu tạo** có đánh số.
4. **Biến thể và cỡ** - mỗi cái dùng lúc nào.
5. **Trạng thái**.
6. **Nội dung**: cách viết nhãn (động từ, <= 3 từ), giới hạn ký tự - xem `ux-writing`.
7. **Hành vi**: co giãn, tràn chữ, điểm ngắt, chuyển động.
8. **Tiếp cận**: bàn phím, tên, lưu ý cho trình đọc màn hình.
9. **Nên/ không nên** - ví dụ hình cụ thể.
10. **Mã**: cách gọi, thuộc tính, ví dụ chạy được.
11. **Tình trạng**: thử nghiệm - ổn định - ngừng dùng; phiên bản; nhật ký thay đổi.
- Tài liệu sống cạnh mã (trang tài liệu sinh từ thành phần thật) thì không lệch.

### Ví dụ nên/ không nên cho nút
- Nên: một nút chính mỗi vùng nhìn; nhãn là hành động cụ thể ("Lưu thay đổi").
- Không nên: hai nút chính cạnh nhau; nhãn "OK"/ "Gửi" chung chung; dùng nút cho điều hướng (dùng liên kết); vô hiệu nút mà không nói vì sao.

## Mẫu (pattern)
Mẫu là cách ghép nhiều thành phần để giải một bài toán lặp lại:
- Biểu mẫu (nhãn, gợi ý, lỗi, nhóm, nút), xác thực, thông báo lỗi
- Trạng thái rỗng, đang tải, lỗi trang
- Tìm kiếm và lọc; bảng dữ liệu và phân trang
- Xác nhận hành động nguy hiểm; hoàn tác
- Đăng nhập/ đăng ký; hướng dẫn lần đầu
- Bố cục trang: đầu trang, thanh bên, lưới nội dung
- Mỗi mẫu ghi: bài toán, giải pháp, thành phần dùng, biến thể theo điểm ngắt, ví dụ thật.

## Thư viện trong công cụ thiết kế
- Thành phần dùng biến/ kiểu (token), bố cục tự co, thuộc tính biến thể trùng tên với mã.
- Một tệp thư viện phát hành có phiên bản; tệp sản phẩm dùng thành phần liên kết, không sao chép.
- Trang "cách dùng" ngay trong thư viện; thành phần ngừng dùng được đánh dấu rõ.
- Đo: tỉ lệ thành phần bị tách (detach) cao là tín hiệu thiếu biến thể hoặc thành phần quá cứng.

## Đồng bộ thiết kế - mã
- Cùng tên, cùng biến thể, cùng token. Khi lệch, **mã là thứ người dùng thấy** - cập nhật thiết kế theo mã hoặc sửa mã, đừng để hai bản.
- Mỗi thành phần có một người thiết kế và một lập trình viên cùng chịu trách nhiệm.
- Kiểm hồi quy hình ảnh (so ảnh chụp thành phần trước/ sau) khi đổi token.
- Bàn giao thành phần mới: skill `design-handoff`.
