# Cấu tạo bìa

## Trải bìa
Bìa mềm in thành **một tờ**: nhìn từ ngoài, trái sang phải là **bìa 4 (sau) - gáy - bìa 1 (trước)**. Có tai thì: tai sau - bìa 4 - gáy - bìa 1 - tai trước. Bìa 2, bìa 3 là mặt trong.

- Bề rộng trải bìa = 2 x rộng sách + gáy (+ 2 x tai). Cao = cao sách.
- Thêm **tràn lề 3 mm** bốn phía (một số nhà in cần 5 mm).
- **Vùng an toàn**: chữ, logo cách mép cắt >= 5 mm; cách đường gấp gáy >= 8 mm ở bìa 1 và bìa 4 (keo gáy và rãnh mở ăn vào 5-7 mm).
- `bookcover.py spec` tính và xuất khuôn.

## Khổ sách thường gặp (mm)
| Khổ | Dùng cho |
|---|---|
| 105 x 148 (A6), 110 x 178 | sách bỏ túi |
| 130 x 190, 130 x 200, 130 x 205 | văn học, tản văn |
| 140 x 205, 145 x 205 | phổ biến nhất cho sách chữ |
| 148 x 210 (A5) | tài liệu, giáo trình |
| 155 x 230, 160 x 240 | phi hư cấu, kinh doanh, sách dày |
| 190 x 270, 205 x 285, 210 x 297 (A4) | sách ảnh, giáo khoa, tạp chí |
| vuông 200 x 200, 250 x 250 | thiếu nhi, nghệ thuật, nấu ăn |
- Khổ chọn theo khổ giấy in để ít hao; hỏi nhà in khổ kinh tế của họ.

## Gáy
- **Ước lượng**: gáy ≈ (số trang / 2) x độ dày một tờ; độ dày tờ (mm) ≈ định lượng (g/m²) x độ xốp (cm³/g) / 1000.
  - Ví dụ: 240 trang, giấy 80 g/m², độ xốp 1,25 -> 120 tờ x 0,1 mm = 12 mm (cộng bìa và keo ~0,3-0,5 mm).
- Độ xốp tham khảo: couché 0,8-0,9; offset/ ford 1,2-1,3; giấy xốp nhẹ 1,5-1,8. Cùng định lượng, mỗi loại giấy dày khác nhau -> **lấy số gáy từ nhà in** (họ đo từ giấy thật hoặc làm sách mẫu trắng).
- Số trang thay đổi sau khi dàn xong -> tính lại gáy trước khi chốt bìa.
- **Chữ gáy**:
  - Gáy < 3 mm (đóng ghim, sách rất mỏng): không chữ.
  - 3-6 mm: chữ rất nhỏ, dễ lệch - cân nhắc bỏ, hoặc chỉ tên sách.
  - >= 6 mm: tác giả - tên sách - logo nhà xuất bản.
  - Chữ chiếm tối đa ~60-70% bề rộng gáy; cách mỗi mép gấp >= 1,5 mm. Máy gấp lệch 1 mm là bình thường.
  - **Hướng**: đọc từ trên xuống (đặt sách nằm ngửa thì chữ gáy đọc xuôi) - quy ước phổ biến ở Việt Nam và các nước nói tiếng Anh. Gáy rất dày (> 30 mm) có thể xếp chữ ngang.
  - Thứ tự thường gặp từ trên xuống: tác giả - tên sách - logo; hoặc tên sách - tác giả - logo. Logo ở chân gáy, cách mép dưới 8-12 mm, thống nhất trong tủ sách.
- Màu/ hình ở gáy nên **kéo lấn** sang bìa 1 và bìa 4 hoặc dùng nền liền, để lệch gấp không lộ một vạch khác màu. Tránh đường viền/ khung sát mép gáy.
- Gáy là thứ người ta thấy trên kệ: tên sách phải đọc được từ 1-2 m.

## Bìa 1
- Chứa: tên sách, tác giả, (tên phụ), (người dịch), logo/ tên nhà xuất bản, (tủ sách), (dòng giải thưởng/ "tái bản lần…").
- Một điểm nhìn chính. Mắt đi: hình hoặc tên sách -> phần còn lại.
- Thử ở 3 cỡ: cỡ thật, 160 px (danh sách sàn sách), 60-80 px (giỏ hàng, gợi ý).
- Chừa góc cho tem/ nhãn giá, nhãn "bán chạy" nếu nhà sách hay dán.

## Bìa 4
Từ trên xuống thường là:
1. **Câu móc/ trích nhận xét** (1-2 dòng, cỡ lớn hơn).
2. **Lời giới thiệu** (blurb) 100-180 tiếng, 2-3 đoạn ngắn: tình huống - điều đáng tò mò - lời hứa với người đọc. Không kể hết.
3. (Tiểu sử tác giả 30-60 tiếng + ảnh nhỏ - nếu không có tai.)
4. **Chân bìa**: thể loại, tên/ logo nhà xuất bản và đơn vị liên kết, **mã vạch ISBN**, **giá**.
- Chữ thân 9-10,5 pt, giãn dòng 1,4-1,55, độ dài dòng 45-65 ký tự; canh trái thường dễ đọc hơn canh đều trên cột hẹp.
- **Mã vạch**: EAN-13 từ ISBN; góc dưới phải (hoặc dưới trái), cách mép cắt >= 8-10 mm; cỡ chuẩn khoảng 37 x 26 mm (thu nhỏ không dưới 80%); **vạch đen trên nền trắng**, có vùng trống hai bên; không đặt trên nền đậm, không đổi màu, không xoay tuỳ tiện. Quét thử bản in.
- Trích nhận xét phải có thật và được phép dùng; ghi tên người/ nguồn.
- Thông tin bắt buộc trên xuất bản phẩm do nhà xuất bản cung cấp theo quy định hiện hành (thông tin chung, không phải tư vấn pháp lý).

## Tai bìa
- Rộng 70-100 mm (thường 1/2 - 2/3 bề rộng bìa); ngắn hơn bìa ít nhất 10 mm.
- **Tai trước**: giới thiệu sách dài hơn hoặc trích đoạn; đôi khi giá.
- **Tai sau**: ảnh và tiểu sử tác giả, sách cùng tác giả/ cùng tủ.
- Chữ cách đường gấp tai >= 8 mm, cách mép ngoài >= 6 mm. Nền bìa kéo liền qua đường gấp.
- Tai làm bìa cứng cáp và sang hơn, tốn thêm giấy.

## Bìa cứng
- **Bọc carton** (case wrap): tờ in bọc ba miếng carton (2 mặt + gáy), mép gấp vào trong 15-18 mm.
  - Mỗi mặt carton lớn hơn ruột ~3 mm ở ba cạnh ngoài; giữa gáy và mặt có **rãnh bản lề** 7-10 mm - không đặt chữ/ chi tiết quan trọng trong rãnh.
  - Gáy = ruột + 2 x độ dày carton (2-3 mm mỗi miếng); gáy tròn cần thêm - theo khuôn nhà in.
  - Thông số mỗi xưởng khác nhau: **luôn xin khuôn**.
- **Áo bìa** (dust jacket): tờ rời bọc ngoài, có tai 80-100 mm; cao bằng bìa cứng; tính gáy theo sách đã đóng.
- Tờ gác (endpaper), chỉ đầu sách, dây đánh dấu: chọn màu theo bìa.
- Bìa vải/ giả da: thiết kế cho ép kim/ ép chìm, ít màu.

## Sách đóng ghim, lò xo, tạp chí
- Đóng ghim (dưới ~64-80 trang tuỳ giấy): không gáy; trải bìa = 2 x rộng; số trang chia hết cho 4.
- Tạp chí: măng-sét (tên tạp chí) cố định ở 1/4 trên; số, ngày; các dòng rao bài; mã vạch ở góc bìa 1 hoặc bìa 4.
- Báo cáo, luận văn: theo mẫu của tổ chức/ trường (tên cơ quan, tên đề tài, tác giả, năm) - ưu tiên rõ ràng.

## Bố cục dựng sẵn trong `bookcover.py`
| style | Mô tả | Hợp với |
|---|---|---|
| `type` | tác giả - tên sách lớn - vạch nhấn, canh trái | tản văn, phi hư cấu, kinh doanh |
| `band` | dải màu ngang chứa tên sách, gáy cùng màu | văn học, tủ sách, bộ sách |
| `frame` | khung mảnh, canh giữa | kinh điển, thơ, sách tặng |
| `split` | nửa trên hình/ màu, nửa dưới chữ | sách có ảnh, du ký, ẩm thực |
- Dùng để chốt nhanh thứ bậc chữ và khổ; bìa hoàn chỉnh có hình riêng nên dựng tiếp trên khuôn `spec`.
