# In theo danh sách (dữ liệu biến đổi) và sản xuất

## Nguyên lý
- Một **mẫu** (phần cố định) + một **danh sách** (phần thay đổi) → mỗi dòng danh sách thành một tờ. Mọi lỗi của danh sách sẽ được in ra trung thành, hàng trăm lần.
- Vì vậy thứ tự công việc là: **làm sạch danh sách → khoá danh sách → dựng → soát → in**. Sửa danh sách sau khi đã dựng thì dựng lại toàn bộ, không sửa tay từng tờ.

## Chuẩn bị danh sách
- Một bảng tính, **mỗi dòng một tờ**, dòng đầu là tên cột không dấu, không khoảng trắng: `name`, `course`, `serial`, `code`, `seat`…
- Mỗi ô một thông tin; không gộp "Nguyễn Văn A - Lớp 3" vào một ô.
- Lưu **CSV UTF-8** (Excel: "CSV UTF-8 (Comma delimited)"; Google Sheets: tải xuống CSV). Mở lại bằng trình soạn văn bản để chắc dấu tiếng Việt còn nguyên.
- Cẩn thận Excel tự đổi: số 0 đầu (mã `0012` → `12`), ngày tháng, số dài thành dạng mũ. Đặt cột mã/ số là dạng **văn bản** trước khi nhập.
- Chỉ giữ cột cần in. Danh sách có họ tên, email, số điện thoại là **dữ liệu cá nhân**: lưu ở nơi có kiểm soát, không gửi cả tệp cho xưởng in nếu chỉ cần PDF.
- Một nguồn duy nhất: đặt tên tệp có ngày/ phiên bản, ghi ai đã duyệt.

## Họ tên tiếng Việt
- Lỗi phổ biến: viết hoa toàn bộ, viết thường toàn bộ, thừa khoảng trắng, mất dấu, gõ dấu kiểu tổ hợp (hiện đúng nhưng so sánh và phông xử lý sai), nhập tên + chức danh chung một ô.
- `certkit.py names danh-sach.csv --col name --out danh-sach-chuan.csv`:
  - chuẩn Unicode NFC, gộp khoảng trắng, viết hoa chữ đầu mỗi từ;
  - in từng thay đổi để soát, cảnh báo tên có chữ số, tên chỉ một từ.
- Script **không biết tên đúng**. Soát tay:
  - hỏi/ ngã, dấu đặt sai (Thuỷ/ Thủy - giữ đúng cách người đó viết), tên thiếu dấu;
  - tên dân tộc thiểu số, tên có gạch nối, tên nước ngoài (Mc…, van der…, O'…) - giữ nguyên cách viết của chủ nhân;
  - thứ tự họ - tên của người nước ngoài; có in tên đệm không.
- Cách chắc nhất: **cho người nhận tự xác nhận tên** (biểu mẫu đăng ký có câu "tên in trên chứng nhận"), hoặc người phụ trách lớp/ phòng ban ký duyệt danh sách.
- Danh xưng (Ông/ Bà/ Anh/ Chị) là một cột riêng do người nhận cung cấp; không suy từ tên.
- Hai người trùng tên là bình thường; `check` chỉ nhắc để loại trừ nhập trùng. Phân biệt bằng số hiệu.

## Cấp số hiệu và mã
- Số hiệu chứng nhận, số vé: **liên tiếp**, có tiền tố nói loại và năm.
  `py scripts/certkit.py serial --prefix GCN-2026- --data danh-sach.csv --col serial --out danh-sach-co-so.csv`
- Mã phiếu quà tặng: **ngẫu nhiên**.
  `py scripts/certkit.py serial --random 8 --prefix QT- --data khach.csv --col code --out khach-co-ma.csv`
- Cấp số **một lần**, sau khi danh sách đã khoá. Số đã cấp không đổi, không dùng lại; tờ hỏng thì huỷ số và ghi chú trong sổ. Lệnh `serial` từ chối ghi đè cột đã có số trừ khi `--force`.
- Tiếp tục đợt sau: `--start` bằng số kế tiếp của đợt trước.
- Tệp có cột mã chính là **sổ đối chiếu** - sao lưu, giới hạn người xem.

## Dựng và soát
```
py scripts/certkit.py check mau.json --data danh-sach.csv
py scripts/certkit.py build mau.json --data danh-sach.csv --out out --limit 5      # thử 5 dòng đầu
py scripts/certkit.py build mau.json --data danh-sach.csv --out out                # cả đợt
```
- Dựng thử vài dòng trước, gồm **tên dài nhất và ngắn nhất** (sắp tạm danh sách theo độ dài tên để chúng lên đầu).
- Đọc báo cáo `build`: trang nào chữ phải co, co bao nhiêu; trang nào tràn. Mở đúng các trang đó trong `all.pdf`.
- Soát mẫu (phần cố định) **một lần thật kỹ**: tên đơn vị, tên khoá/ sự kiện, ngày, chức danh, chính tả - lỗi ở đây lặp trên mọi tờ. Nhờ người thứ hai đọc.
- Soát dữ liệu theo **mẫu ngẫu nhiên**: lấy 10-20 tờ bất kỳ đối chiếu với danh sách gốc; với đợt nhỏ thì đối chiếu hết.
- Đếm: số trang PDF = số dòng danh sách.
- In thử một tờ **cỡ thật trên giấy thật**: lề, vị trí so với phôi in sẵn, màu, chỗ ký.

## Tệp in
- `all.pdf`: mỗi trang một tờ, khổ đã gồm tràn lề (`bleed`, mặc định 3 mm). Không có dấu cắt - xưởng thêm khi bình trang, hoặc nói rõ khổ thành phẩm + tràn lề khi gửi.
- In văn phòng tự cắt (không xén): đặt `bleed` = 0 và giữ nền trắng/ sáng, khung cách mép >= 8-10 mm vì máy in văn phòng không in sát mép và lệch 1-2 mm.
- In lên **phôi in sẵn**: mẫu chỉ còn phần chữ thay đổi; đo vị trí trên phôi thật, in thử lên giấy thường rồi soi chồng lên phôi trước khi chạy.
- Voucher, vé nhỏ: xưởng bình nhiều tờ lên một khổ in; **thứ tự trang phải giữ** để số liên tiếp nằm đúng chồng sau khi cắt - nói rõ với xưởng cách xếp (cắt chồng theo cột hay theo hàng).
- Màu, phông nhúng, hệ màu in: `print-production`. Phông trong PDF do trình duyệt nhúng; nếu xưởng yêu cầu CMYK thì chuyển ở khâu chế bản của họ và duyệt bản thử.

## Hoàn thiện
- **Cắt xén** theo khổ thành phẩm; bo góc (thẻ, vé) nếu cần.
- **Răng cưa** cho cuống vé/ cuống phiếu: gia công riêng, báo vị trí bằng số đo từ mép.
- **Đánh số nhảy** bằng máy (nếu không in số trong tệp): báo vị trí, cỡ, số bắt đầu.
- **Ký, đóng dấu**: sau khi cắt; xếp lịch người ký; mực khô rồi mới xếp chồng.
- Ép kim, dập nổi, cán màng: quyết định từ đầu vì ảnh hưởng loại giấy và việc ký.
- **Đối chiếu sau in**: đếm đủ số tờ, không thiếu/ trùng số; tờ hỏng huỷ có ghi nhận (đặc biệt voucher và vé).
- Sắp theo thứ tự phát (theo lớp, phòng ban, bảng chữ cái theo **tên**, không theo họ) để trao nhanh.

## Phát bản điện tử
- `build --split` tạo `rieng/<số hiệu>.pdf` - một tệp mỗi người, tên tệp là số hiệu (không chứa họ tên).
- Gửi qua công cụ trộn thư của tổ chức: mỗi người nhận đúng một tệp của mình; thử gửi cho chính mình trước; **việc gửi do người phụ trách thực hiện và chịu trách nhiệm** về danh sách nhận.
- Đặt `bleed` = 0 cho bản điện tử để không có viền thừa.
- Không đăng công khai thư mục chứa mọi chứng nhận; đường dẫn tra cứu chỉ hiện thông tin cần xác nhận.
- Bản điện tử dễ sửa: giá trị xác thực nằm ở **trang tra cứu số hiệu** hoặc chữ ký số, không ở hình ảnh.

## Lưu sổ
- Sổ cấp (bảng tính) giữ lâu dài: số hiệu/ mã, họ tên, nội dung, ngày cấp, người ký, trạng thái (đã phát, cấp lại, thu hồi; với voucher: ngày dùng, hoá đơn).
- Lưu cùng: mẫu (spec JSON), danh sách đã khoá, PDF đã in - để cấp lại đúng bản.
- Cấp lại: in lại đúng số hiệu cũ, ghi chú "cấp lại ngày …" trong sổ (và trên giấy nếu quy chế yêu cầu).

## Lỗi thường gặp
| Lỗi | Nguyên nhân | Phòng |
|---|---|---|
| Lệch dòng: tên người này, số người kia | sắp xếp một cột mà không sắp cả bảng | khoá bảng, không sắp từng cột; đối chiếu mẫu ngẫu nhiên |
| Mất dấu, chữ lạ (Nguyá»…n) | CSV không phải UTF-8 | lưu "CSV UTF-8"; `check` báo khi không đọc được |
| Mất số 0 đầu của mã | Excel coi là số | định dạng cột văn bản |
| Tên bị cắt hoặc tràn khung | thiết kế theo tên ngắn | thử tên dài nhất; đọc báo cáo co chữ |
| Trùng số, nhảy số | cấp số nhiều lần, sửa danh sách sau khi cấp | cấp một lần sau khi khoá |
| In xong mới thấy sai chức danh/ ngày | không ai đọc phần cố định | người thứ hai soát mẫu; in thử một tờ |
| Chồng vé sau cắt lộn thứ tự | bình trang không tính cách cắt | thống nhất cách xếp với xưởng |
| Không ký/ đóng dấu được | giấy bóng, cán màng | chọn giấy không tráng ở vùng ký; thử trước |
