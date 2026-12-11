# Vòng bông, kiểm sửa, duyệt in

## 1. Các vòng bông

| Vòng | Mục đích | Ai đọc | Kết quả |
|---|---|---|---|
| **Bông 1** | Soát toàn bộ: đối chiếu bản thảo, chữ, dàn trang, cấu trúc | Người đọc bông (+ tác giả đọc song song) | Danh sách sửa đầy đủ |
| **Bông 2** | **Kiểm sửa** của bông 1 + đọc lại các trang bị xô + lượt cấu trúc (mục lục, số trang) | Người đọc bông/ biên tập viên | Danh sách sửa ngắn |
| **Bông duyệt in** | Xác nhận sạch; kiểm trang đặc biệt, bìa; kiểm kỹ thuật in | Biên tập viên, người chịu trách nhiệm | Phiếu duyệt in đã ký |
| **Bản in thử/ ozalid/ in mẫu** (nếu có) | Kiểm thứ tự tay sách, bình trang, màu, cắt xén, gáy | Thiết kế + biên tập | Xác nhận với nhà in |

- Số vòng thoả thuận từ đầu (thường 2-3). Mỗi vòng thêm = thêm thời gian; mỗi thay đổi nội dung muộn = thêm vòng.
- Tài liệu ngắn (brochure, menu, tờ rơi): 1-2 vòng, nhưng **vẫn có người thứ hai đọc** và có chữ ký duyệt.
- Phát hành điện tử (PDF, ebook, web): thêm kiểm link, mục lục bấm được, metadata (tên, tác giả), chữ thay thế cho ảnh, thứ tự đọc (`accessibility-localization`).

## 2. Đóng băng nội dung

- Sau khi bản thảo được duyệt để dàn trang: **không sửa văn**. Thay đổi của tác giả ở vòng bông chỉ nhận khi là lỗi sự thật/ pháp lý, hoặc được người phụ trách duyệt.
- Thay đổi được nhận thì ghi vào danh sách sửa như mọi mục khác, kèm người duyệt.
- Lý do: một câu thêm vào có thể đẩy một dòng sang trang sau → đổi ngắt trang cả chương → mục lục, tham chiếu, chỉ mục sai theo.
- Khi buộc phải thêm/ bớt chữ: bù trong **cùng đoạn hoặc cùng trang** (bớt chỗ khác số chữ tương đương) để không xô trang.

## 3. Quản lý danh sách sửa

- **Một danh sách, một người gom.** Nhiều người đọc → gom về một tệp, loại trùng, giải quyết mâu thuẫn rồi mới gửi dàn trang.
- Mỗi mục có trạng thái: *mới → đã sửa → đã kiểm* (hoặc *không sửa - lý do*).
- Người dàn trang sửa **theo danh sách**, đánh dấu từng mục, trả PDF mới kèm danh sách đã đánh dấu và ghi chú trang nào bị xô.
- Không sửa qua tin nhắn rời rạc; không gửi "thêm một lỗi nữa" ngoài danh sách.
- Đặt tên phiên bản rõ; tệp cũ chuyển vào thư mục lưu, không xoá.

## 4. Kiểm sửa (bông 2 trở đi)

Với **từng mục** trong danh sách:

1. Đã sửa chưa? Sửa **đúng như yêu cầu** chưa (không sinh lỗi đánh máy mới trong chữ vừa gõ)?
2. Đọc lại cả **dòng và đoạn** chứa chỗ sửa.
3. Dòng có bị ngắt lại không? Cuối đoạn có sinh dòng cụt, cuối/ đầu trang có sinh dòng goá/ mồ côi?
4. Trang có bị xô không? Nếu có: đọc lại các trang tiếp theo tới hết chỗ xô (thường tới cuối chương).

Sau đó, **toàn tệp**:

- Chạy `proofkit.py check` lại; so số lỗi với vòng trước (lỗi mới xuất hiện ở đâu?).
- So **số trang tổng** với vòng trước; khác thì kiểm toàn bộ mục lục, tham chiếu trang, chỉ mục.
- So nhanh hai PDF bằng công cụ so sánh tệp (Acrobat Compare, hoặc `compare` giữa bông cũ và bông mới): thay đổi **ngoài** danh sách sửa là dấu hiệu cảnh báo (ai đó sửa thêm, hoặc phần mềm tự chảy lại chữ).
- Lật nhanh mọi trang một lượt: hình có nhảy chỗ, hộp chữ có tràn (dấu + đỏ trong InDesign, chữ bị cắt)?

## 5. Kiểm kỹ thuật trước khi gửi nhà in

Phần chi tiết ở `print-production`; người duyệt in tối thiểu xác nhận:

- [ ] Khổ thành phẩm, số trang (ruột sách chia hết cho 4 hoặc theo tay sách của nhà in), thứ tự trang
- [ ] Tràn lề 3 mm (hoặc theo nhà in), dấu cắt; chữ và số trang trong vùng an toàn
- [ ] Phông đã nhúng; không còn phông thay thế; chữ đen là đen đơn (K100) cho thân bài
- [ ] Ảnh đủ độ phân giải ở cỡ in; đúng không gian màu theo yêu cầu nhà in; không còn ảnh RGB lẫn nếu nhà in yêu cầu CMYK
- [ ] Màu pha (spot), lớp gia công (ép kim, UV, bế) tách đúng
- [ ] Gáy đúng độ dày theo số trang và giấy **cuối cùng** (`book-cover-design`); mã vạch đủ cỡ, đủ tương phản, quét thử được
- [ ] Tệp xuất đúng chuẩn nhà in yêu cầu (ví dụ PDF/X), tên tệp rõ ràng; ruột và bìa là hai tệp
- [ ] Bản PDF gửi nhà in **chính là** bản đã ký duyệt (cùng tệp, không xuất lại sau khi ký - nếu xuất lại thì so lại)

## 6. Phiếu duyệt in

Phiếu ghi: tên ấn phẩm, tên tệp và ngày giờ/ mã phiên bản, số trang, vòng bông, danh sách người ký và **kết luận**:

| Kết luận | Nghĩa |
|---|---|
| **Duyệt in** | In đúng tệp này, không sửa gì |
| **Duyệt in sau khi sửa** | Sửa các mục đã liệt kê (đếm được, không xô dòng/ trang), không cần gửi lại; người dàn trang chịu trách nhiệm sửa đúng |
| **Cần bông mới** | Còn sửa nhiều hoặc sửa có thể xô trang - phải ra bông và ký lại |

- Người ký **đã đọc**, không ký thay, không ký khi chưa xem bìa.
- Ai ký cái gì: biên tập viên - nội dung; tác giả/ khách hàng - nội dung và thông tin của họ (tên, số liệu, giá, liên hệ); thiết kế - hình thức và kỹ thuật; với sách, người chịu trách nhiệm xuất bản theo quy định.
- Khách hàng ký duyệt nghĩa là chia sẻ trách nhiệm về lỗi còn sót - nói rõ điều này khi gửi bông: "Vui lòng đọc kỹ; sau khi anh/ chị duyệt, lỗi phát hiện sau in sẽ không được in lại miễn phí."
- Lưu phiếu, PDF đã duyệt, danh sách sửa các vòng cùng hồ sơ dự án.

`proofkit.py sheet` dựng khung phiếu này từ CSV lỗi.

## 7. Thư gửi bông cho tác giả/ khách hàng (mẫu)

> Kính gửi anh/ chị …,
>
> Em gửi **bông 1** của *…* (tệp `…_bong1_20261208.pdf`, … trang).
>
> Nhờ anh/ chị đọc và ghi sửa **trực tiếp trên PDF** (công cụ ghi chú), tập trung vào: tên riêng, chức danh, số liệu, ngày tháng, thông tin liên hệ, chú thích ảnh.
>
> Ở vòng này nội dung đã đóng băng: xin chỉ sửa **lỗi**; thay đổi về câu chữ sẽ làm xô trang và kéo dài tiến độ.
>
> Hạn nhận sửa: … Sau ngày này bên em gom sửa và ra bông 2 để anh/ chị kiểm và ký duyệt in vào …
>
> Trân trọng,

## 8. Sau khi in

- Nhận sách mẫu: kiểm ngay bìa, gáy, thứ tự tay sách, trang bị lộn/ thiếu, màu, cắt xén - trước khi nhập kho toàn bộ.
- Lỗi phát hiện sau in: ghi vào **tệp đính chính/ tái bản** (trang, sai, đúng); lỗi nghiêm trọng thì bàn với nhà xuất bản về tờ đính chính, dán sửa, hoặc in lại tay sách.
- Rút kinh nghiệm: lỗi lọt ở lượt nào, vì sao (thiếu thời gian, thiếu người thứ hai, sửa muộn) → cập nhật checklist của nhóm.
