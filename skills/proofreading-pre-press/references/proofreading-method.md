# Phương pháp đọc bông: các lượt đọc, lỗi cần tìm, cách ghi sửa

## 1. Chuẩn bị

- **Đúng tệp**: tên tệp có số vòng và ngày (`TenSach_bong2_20261208.pdf`); kiểm số trang khớp với thông báo của người dàn trang.
- **Tài liệu đối chiếu**: bản thảo đã duyệt cuối, bảng quy ước biên tập (viết hoa, số, i/ y, tên riêng), danh sách sửa vòng trước.
- **Điều kiện đọc**: in ra giấy cho ấn phẩm in (lỗi lộ trên giấy nhiều hơn trên màn hình); trên màn hình thì phóng 120-150%, một trang một lần. Đọc từng phiên 45-60 phút, nghỉ. Không đọc bông khi mệt hoặc gấp - hiệu quả giảm rất nhanh.
- Chạy `proofkit.py check` và `compare` trước, đánh dấu sẵn các nghi vấn vào bản đọc.

## 2. Các lượt đọc

| Lượt | Đọc gì | Cách đọc |
|---|---|---|
| 1. **Đối chiếu** | Bản dàn có đủ và đúng như bản thảo? | `compare` + dò đầu/ cuối mỗi đoạn, mỗi trang; chú ý chỗ ngắt trang, quanh hình, cuối chương |
| 2. **Chữ** | Chính tả, dấu thanh, dấu câu, khoảng trắng | Chậm, che dòng dưới bằng thước; đọc thành tiếng (hoặc nghe máy đọc) đoạn quan trọng |
| 3. **Số và tên riêng** | Từng con số, ngày, giá, phần trăm, số điện thoại, email, URL, tên người, chức danh, tên tổ chức | Đối chiếu nguồn từng cái; cộng lại các tổng; gọi thử số điện thoại, mở thử link nếu được |
| 4. **Cấu trúc** | Đề mục các cấp, mục lục, số trang, đầu/ chân trang, tham chiếu chéo | Chỉ lật xem các thành phần này, bỏ qua thân bài |
| 5. **Hình, bảng, chú thích** | Đúng hình, đúng chỗ, đúng số, chú thích khớp, nguồn | Đi từng hình/ bảng theo danh sách |
| 6. **Trang đặc biệt** | Bìa 1 - gáy - bìa 4 - tai, trang tên sách, bản quyền, đề tặng, mục lục, phụ lục | Đọc **từng chữ, từng ký tự**, kể cả chữ rất to |
| 7. **Lật nhanh** | Nhìn tổng thể từng trang đôi: cân đối, trang hụt, khoảng trống lạ, lệch lưới | Thu nhỏ xem 2-4 trang một lúc |

Sách mỏng hoặc gấp: gộp lượt 4-5; **không bao giờ** bỏ lượt 3 và 6.

### Mẹo phá thói quen đọc

- Đọc **ngược từng câu** từ cuối trang lên để tách khỏi mạch nghĩa (tốt cho lỗi đánh máy).
- Đổi hình thức: in giấy, đổi độ phóng, đọc trên thiết bị khác.
- Đọc theo **cặp**: một người đọc to bản thảo (cả dấu câu, số), một người dò bản dàn - cho bảng số, danh sách tên, nội dung pháp lý.
- Với số: đọc từng chữ số ("một - hai - phẩy - năm"), không đọc thành lượng.
- Tìm kiếm trong PDF từng tên riêng: mọi biến thể chính tả lộ ra.

## 3. Danh mục lỗi cần tìm

### Chữ

- Chính tả, dấu hỏi/ ngã, dấu thanh đặt sai chỗ; chữ thiếu, thừa, lặp ("và và"), đảo.
- **Dấu tiếng Việt vỡ** do phông thiếu chữ: ô vuông, dấu hỏi, dấu lệch khỏi chữ, chữ nhảy sang phông khác (thường ở ệ, ữ, ặ, ỹ, Ư, Đ và chữ hoa có dấu, chữ đậm/ nghiêng).
- Dấu câu: nháy mở - đóng đủ cặp và đúng kiểu; ngoặc đủ cặp; ba chấm; gạch nối và gạch ngang đúng loại.
- Khoảng trắng: thừa trước dấu câu, hai dấu cách, thiếu sau dấu câu.
- Viết hoa, in nghiêng, in đậm theo bảng quy ước; chữ in nghiêng "tràn" quá phạm vi.
- Chỉ số trên/ dưới (m², CO₂, chú thích ¹) còn đúng sau khi dàn.

### Ngắt dòng

- Gạch nối cuối dòng: tiếng Việt **không ngắt giữa từ**; từ nước ngoài ngắt đúng âm tiết; không ngắt tên riêng, URL, email (hoặc ngắt sau dấu `/`, không thêm gạch nối).
- Không tách: số và đơn vị (25 | kg), ngày tháng (ngày 8 | tháng 12), danh xưng và tên (ông | Trần Văn A), chữ viết tắt và số (Điều | 5), tên riêng hai tiếng, phần trăm, ký hiệu tiền.
- Dòng không bắt đầu bằng dấu câu, không kết thúc bằng ngoặc/ nháy mở.
- Tiêu đề nhiều dòng: ngắt theo **cụm nghĩa**, dòng dưới không chỉ có một chữ.

### Đoạn và trang

| Tên | Là gì | Sửa |
|---|---|---|
| **Dòng goá** (widow) | Dòng cuối của đoạn nằm lẻ ở **đầu** trang/ cột | Rút hoặc giãn đoạn trước một dòng (chỉnh giãn chữ nhẹ), cắt/ thêm vài chữ nếu được phép |
| **Dòng mồ côi** (orphan) | Dòng đầu của đoạn nằm lẻ ở **cuối** trang/ cột | Đẩy sang trang sau, hoặc kéo thêm dòng lên |
| **Dòng cụt** (runt) | Dòng cuối đoạn chỉ có một chữ ngắn | Chỉnh giãn chữ của đoạn |
| **Đề mục cuối trang** | Đề mục không có ít nhất 2 dòng nội dung đi kèm | Đẩy đề mục sang trang sau |
| **Trang hụt** | Trang cuối chương chỉ có vài dòng | Rút/ giãn các trang trước |
| **Sông trắng** | Khoảng trắng giữa các chữ thẳng hàng dọc qua nhiều dòng (canh đều hai bên) | Chỉnh ngắt dòng, giãn chữ |
| **Thang** | Nhiều dòng liên tiếp kết thúc bằng gạch nối, hoặc cùng một chữ ở đầu/ cuối nhiều dòng | Ngắt lại |

(Cách gọi goá/ mồ côi có nơi dùng ngược nhau - khi ghi sửa hãy tả rõ: "dòng lẻ đầu trang 45".)

### Đánh số và điều hướng

- **Số trang** liên tục; trang lẻ bên phải; trang mở chương/ trang trắng có hoặc không có số theo thiết kế, nhưng vẫn được **đếm**.
- **Mục lục**: tiêu đề khớp từng chữ với đề mục trong thân; số trang đúng. Kiểm lại **sau mỗi vòng sửa**.
- **Đầu trang/ chân trang**: đúng tên chương, tên sách; đổi đúng ở trang đầu chương.
- **Đề mục**: đánh số liên tục (1.1, 1.2…), cùng cấp cùng kiểu chữ, cách viết hoa nhất quán.
- **Hình, bảng**: số liên tục, không trùng, không nhảy; mọi hình được nhắc trong bài và ngược lại; "xem Hình 3" trỏ đúng hình.
- **Chú thích**: số trong bài khớp số ở chân trang/ cuối chương; chú thích nằm cùng trang với số gọi.
- **Tham chiếu chéo** ("xem trang 45", "như đã nói ở Chương 2"): đúng sau khi dàn. Chỉ mục (index), danh mục hình/ bảng: dò mẫu vài mục.

### Hình và bảng

- Đúng hình (không còn hình tạm, hình có chữ "mẫu", watermark), đúng chiều, không méo, đủ nét, không bị cắt mất phần quan trọng.
- Chú thích đúng người - đúng thứ tự trái sang phải; tên trong chú thích khớp tên trong bài.
- Bảng: tiêu đề cột lặp lại khi sang trang; số canh phải/ theo dấu thập phân; đơn vị; tổng cộng đúng; không rơi hàng cuối.
- Biểu đồ: nhãn, chú giải, số liệu khớp bảng và bài (`data-infographic`).

### Bìa và trang đầu/ cuối

Đọc từng ký tự: tên sách, tên phụ, tên tác giả/ dịch giả (đủ dấu), tên nhà xuất bản, logo; **gáy** (đúng chiều, khớp bìa); bìa 4 (lời giới thiệu, trích dẫn và tên người nói, giá, **mã vạch quét được và khớp ISBN**); trang bản quyền (số ISBN, số đăng ký/ quyết định xuất bản, khổ, số lượng in, tên nhà in, năm); lời cảm ơn, đề tặng; thông tin liên hệ.

Lỗi trên bìa là lỗi **đắt nhất** và **hay lọt nhất** vì ai cũng nghĩ người khác đã đọc.

## 4. Ghi sửa

**Trên PDF**: dùng công cụ ghi chú (gạch bỏ, chèn, thay chữ, ghi chú dán); **mỗi lỗi một ghi chú**, đặt đúng chỗ; nội dung ghi rõ "sai → đúng". Không viết chung chung "sửa câu này".

**Trên giấy**: ký hiệu ghi **trong dòng** tại chỗ sửa + lặp lại ở **lề** cùng dòng, kèm nội dung sửa; nhiều lỗi một dòng thì ghi ở lề theo thứ tự trái sang phải, cách nhau bằng gạch chéo. Dùng bộ ký hiệu của nhà xuất bản/ nhà in đang làm cùng; các ký hiệu thường gặp:

| Ý | Ký hiệu thường dùng | Ghi ở lề |
|---|---|---|
| Bỏ | Gạch ngang chữ/ khoanh và móc xoắn | ký hiệu bỏ |
| Chèn | Dấu mũ ^ hoặc ⁁ tại chỗ chèn | chữ cần chèn |
| Thay | Gạch chữ sai | chữ đúng |
| Đổi chỗ hai chữ | Đường lượn chữ S ôm hai phần | "đổi chỗ" |
| Dính lại (bỏ khoảng trắng) | Cung nối ⌣⌢ | cung nối |
| Tách ra (thêm khoảng trắng) | Vạch đứng hoặc # | # |
| Xuống dòng mới | Ký hiệu ¶ hoặc móc vuông | "xuống dòng" |
| Nối đoạn | Đường lượn nối hai đoạn | "nối" |
| Viết hoa | Ba gạch dưới chữ | "hoa" |
| Viết thường | Gạch chéo qua chữ hoa | "thường" |
| In nghiêng/ đậm | Một gạch dưới/ gạch lượn sóng | "nghiêng"/ "đậm" |
| Giữ nguyên (bỏ ý sửa) | Chấm chấm dưới chữ | "giữ" |

Ký hiệu khác nhau giữa các nơi - **thống nhất trước** với người dàn trang, hoặc viết chữ rõ ràng.

**Danh sách sửa** (bảng): số thứ tự, trang, dòng/ vị trí, hiện tại, sửa thành, mức, người nêu, trạng thái. `check --csv` + `sheet` cho khung; bổ sung lỗi tìm bằng mắt vào cùng danh sách.

**Phân biệt nguồn lỗi** khi cần tính chi phí: lỗi dàn trang (bên dàn sửa), lỗi sót từ bản thảo, **thay đổi của tác giả** (không phải lỗi - cần duyệt và có thể tính phí).

## 5. Câu hỏi thay vì tự sửa

Người đọc bông **hỏi** biên tập viên khi: nghi sai sự thật/ số liệu nhưng không có nguồn; câu có vẻ sai nghĩa; hai chỗ mâu thuẫn; quy ước không rõ; sửa sẽ làm xô trang. Ghi: trang, vấn đề, phương án đề xuất. Không tự viết lại.
