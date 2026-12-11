# Phương pháp chọn ảnh (culling)

## 1. Tư thế đúng: chọn ảnh giữ, không phải loại ảnh bỏ

- **Chọn vào** (đánh dấu tấm muốn giữ) nhanh và quyết đoán hơn **loại ra** (cân nhắc từng tấm có đáng xoá không).
- Xem ở **tốc độ nhanh**, mỗi tấm 1-2 giây ở lượt đầu; phản ứng đầu tiên thường đúng. Chần chừ = không phải ảnh xuất sắc.
- Chọn khi **mắt còn mới**: không chọn ngay sau buổi chụp 10 tiếng; nhưng cũng đừng để quá lâu tới mức quên bối cảnh.
- **Không chỉnh trong lúc chọn.** Hai việc dùng hai kiểu chú ý khác nhau; trộn vào là chậm gấp đôi.
- Không xoá hẳn ở bước này: ảnh không chọn chỉ **không được đánh dấu**. Xoá (nếu có) sau khi đã giao và hết hạn lưu.

## 2. Ba lượt

### Lượt 1 - loại lỗi kỹ thuật (nhanh nhất)
Bỏ qua những tấm: mất nét ở chủ thể, rung tay, nhắm mắt/ nửa nhắm, phơi sáng hỏng không cứu được, đèn không nổ, cắt mất tay chân vô lý, người chen vào khung, chụp thử.

`scan` giúp lượt này: cờ `mềm/ nhoè`, `tối`, `cháy`, và xếp sẵn nhóm. Nhưng **phải nhìn**: ảnh cờ "mềm" có thể là lia máy chủ ý; ảnh "tối" có thể là low-key.

### Lượt 2 - chọn trong từng loạt
Mỗi nhóm ảnh gần trùng (chụp liên tiếp cùng khung) giữ **1 tấm**, hiếm khi 2. So cạnh nhau, phóng 100% vào **mắt**:

| Thứ tự ưu tiên | Câu hỏi |
|---|---|
| 1. Khoảnh khắc, biểu cảm | Tấm nào có cảm xúc thật nhất? Mắt mở, ánh nhìn, nụ cười tự nhiên, tay và dáng |
| 2. Nét đúng chỗ | Mắt gần máy nhất có nét không? (Sản phẩm: logo, mép trước) |
| 3. Bố cục | Đường chân trời, khoảng thở, nền sạch, không có vật "mọc" từ đầu |
| 4. Ánh sáng, phơi sáng | Mặt có sáng không, có cháy da/ váy trắng không |
| 5. Kỹ thuật còn lại | Nhiễu, quang sai - sửa được, ít quan trọng |

Ảnh nhóm đông người: tấm **nhiều người mở mắt và nhìn máy nhất**; ghi chú nếu cần ghép mắt/ mặt từ tấm khác.

Một tấm hơi mềm nhưng **đúng khoảnh khắc** thắng tấm nét căng nhưng vô hồn - trừ ảnh sản phẩm và ảnh in khổ lớn.

### Lượt 3 - chọn theo câu chuyện
Nhìn toàn bộ ảnh đã qua lượt 2 như một **bộ**:

- **Đủ**: đủ nhân vật quan trọng (cưới: hai họ, ông bà, bạn thân), đủ diễn biến (chuẩn bị → lễ → tiệc), đủ loại cảnh (toàn - trung - cận - chi tiết).
- **Không lặp**: hai tấm nói cùng một điều thì giữ một.
- **Nhịp**: xen ảnh rộng và ảnh chi tiết, ảnh tĩnh và ảnh động.
- **Đúng số**: cắt về số ảnh đã hứa (dư 5-10% làm quà là đủ). Giao 800 tấm khi hứa 300 không phải là hào phóng - là bắt khách tự chọn.
- **Ảnh chủ lực** (hero): 5-15 tấm xuất sắc nhất → đánh 5 sao, retouch kỹ, dùng cho bìa album/ quảng bá.

## 3. Hệ thống đánh dấu (chọn một và giữ nguyên)

| Dấu | Nghĩa gợi ý |
|---|---|
| Cờ chọn / 1 sao | Qua lượt 1 |
| 3 sao | Qua lượt 2 - **giao cho khách** |
| 4 sao | Đẹp nổi bật - đưa vào album, bài đăng |
| 5 sao | Ảnh chủ lực - retouch kỹ, portfolio |
| Nhãn màu | Trạng thái: đỏ = cần retouch, vàng = cần ghép/ sửa đặc biệt, lục = xong, lam = khách đã chọn |
| Từ khoá | Tên người, địa điểm, phần của buổi (lễ, tiệc), sản phẩm/ mã hàng |

Cột `rating` trong CSV của `scan` dùng đúng thang này; `pick --min-rating 3` lấy bộ giao khách.

## 4. Theo loại buổi chụp

**Cưới, sự kiện**
- Chọn theo **dòng thời gian**; mỗi phần của sự kiện có ảnh mở (toàn cảnh), ảnh diễn biến, ảnh chi tiết.
- Danh sách **ảnh bắt buộc** (với ai, nghi thức nào) soát riêng - thiếu là lỗi nặng hơn ảnh xấu.
- Nhiều máy/ nhiều thợ: **đồng bộ đồng hồ** trước buổi; nếu lệch, dời giờ một máy trong phần mềm rồi mới sắp.

**Chân dung, gia đình**
- Người được chụp nhìn mình khác người chụp nhìn: nếu khách tự chọn, gửi bộ đã lọc (gấp 2-3 lần số giao), **không gửi toàn bộ**.
- Tránh giữ nhiều tấm chỉ khác nhau chút ít - người xem thấy lặp.

**Sản phẩm, ẩm thực, thương mại điện tử**
- Chọn theo **shot list** đã duyệt; mỗi mã hàng đủ các góc quy định.
- Tiêu chí: nét toàn sản phẩm, **đúng màu** (đối chiếu thẻ màu), sạch bụi/ vân tay, nhãn thẳng và đọc được, nhất quán góc và ánh sáng giữa các sản phẩm.

**Bất động sản, nội thất**
- Mỗi phòng: góc rộng nhất thấy rõ bố cục + 1-2 góc chi tiết. Đường thẳng đứng phải thẳng; chọn tấm có phơi sáng cửa sổ cứu được.

**Du lịch, tài liệu**
- Chọn theo **câu chuyện**: bối cảnh → nhân vật → hành động → chi tiết → kết.

## 5. Tăng tốc

- Xem trước bằng **JPEG nhúng** thay vì chờ dựng RAW (các phần mềm chọn ảnh chuyên dụng làm việc này).
- Chỉ dùng **phím tắt**: một tay chuyển ảnh, một tay chấm điểm.
- So sánh **2 tấm một** trong nhóm (tấm thắng ở lại), không nhìn cả 10 tấm.
- Đặt **thời hạn**: 1.000 ảnh nên xong lượt 1-2 trong 60-90 phút.
- Chụp có ý thức ngay từ đầu (bớt bấm liên thanh vô tội vạ) là cách tăng tốc chọn ảnh hiệu quả nhất.
- Công cụ chọn ảnh bằng AI (dò nhắm mắt, nét ở mắt, gom nhóm) tiết kiệm lượt 1-2; lượt 3 vẫn là của người.
