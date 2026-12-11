# Phôi, size, vật phẩm khác và sản xuất

## Phôi áo và vải
- **Phôi** (áo trơn may sẵn) quyết định một nửa chất lượng: sờ, mặc thử, giặt thử trước khi chọn.
- **Chất liệu**
  - Cotton 100%: thoáng, in đẹp mọi phương pháp (trừ thăng hoa); có thể co sau giặt nếu chưa xử lý.
  - Cotton pha polyester (CVC, TC): ít nhăn, ít co, bền màu; DTG kém hơn.
  - Polyester/ thun lạnh/ vải mè thể thao: nhẹ, nhanh khô; hợp thăng hoa; in lụa cần mực phù hợp để không loang màu vải.
  - Pha spandex: co giãn; hình in có thể nứt khi kéo - dùng mực/ màng đàn hồi.
- **Định lượng** (gsm): ~140-160 mỏng nhẹ; ~180-220 đứng dáng, phổ biến cho áo thun tốt; 240+ dày nặng (áo phom rộng). Hoodie nỉ ~280-400. Vải mỏng dễ lộ, thêu dễ nhăn.
- **Phom**: thường (regular), ôm (slim), rộng (oversize/ boxy), unisex hay nam - nữ riêng. Vị trí và cỡ hình đổi theo phom.
- **Chi tiết**: bo cổ (dày, không giãn), đường may vai có dây viền, may hai kim ở lai, vải đã giặt/ xử lý co.
- **Màu vải**: xin bảng màu thật; kiểm phôi có đủ size và số lượng cho màu đã chọn; các lô nhuộm lệch màu nhau - đặt một lần cho một đợt.
- Hỏi về nguồn gốc vải, chứng nhận nếu khách cần (hữu cơ, tái chế, an toàn hoá chất).

## Bảng size
- Mỗi xưởng/ hãng phôi một **bảng size riêng**: "L" nơi này có thể bằng "M" nơi khác. Luôn dùng bảng của đúng phôi sẽ in.
- Số đo chính: **ngang áo** (đo phẳng, dưới nách, nửa vòng ngực), **dài áo** (từ đỉnh vai sát cổ xuống lai), ngang vai, dài tay.
- Bảng size gửi người mặc: kèm hình cách đo + gợi ý theo chiều cao - cân nặng (chỉ để tham khảo) + lời khuyên "đo một áo đang mặc vừa rồi so".
- Dung sai may thường ±1-2 cm.
- Size Việt Nam/ châu Á nhỏ hơn size Âu - Mỹ cùng tên; ghi rõ khi bán ra nước ngoài.

### Chia số lượng theo size
- Đồng phục: **thu size từng người** (biểu mẫu có bảng size, hoặc cho thử áo mẫu) - đừng đoán.
- Hàng bán/ sự kiện chưa biết người mặc: chia theo tỉ lệ, ví dụ khởi đầu cho áo unisex người lớn `S:1, M:3, L:3, XL:2, 2XL:1` rồi chỉnh theo nhóm khách (trẻ, nữ nhiều -> lệch về S, M; nam, phom ôm -> lệch về L, XL). Đây là điểm xuất phát, không phải số liệu thị trường.
- `merchkit.py run --qty … --ratio …` chia và làm tròn.
- Đặt dư **3-5%** cho đổi size và lỗi; hỏi xưởng số lượng tối thiểu mỗi size/ màu.
- Lần đầu bán: đặt ít, đo sức mua từng size, rồi đặt lại.

## Nhãn và bao gói
- **Nhãn cổ**: dệt (bền, sang), in trực tiếp trong cổ (không cộm), hoặc giữ nhãn phôi. Nội dung: thương hiệu, size.
- **Nhãn giặt/ thành phần** (thường ở sườn trong): thành phần sợi, hướng dẫn giặt - phơi - ủi, xuất xứ, tên đơn vị chịu trách nhiệm. Hàng hoá bán ra thị trường phải ghi nhãn theo quy định của nơi bán - thông tin chung, không phải tư vấn pháp lý; kiểm quy định hiện hành.
- **Hướng dẫn giặt cho áo in**: lộn trái, nước lạnh, không tẩy, không ủi trực tiếp lên hình, hạn chế sấy nóng.
- **Thẻ treo** (hangtag): câu chuyện, giá, mã; **bao gói**: túi (ưu tiên giấy/ tái chế), cách gấp cho thấy hình, tem size bên ngoài.
- Thiết kế nhãn, thẻ, hộp: `packaging-design`.

## Vật phẩm khác
Nguyên tắc chung: hỏi xưởng **vùng in tối đa và phương pháp** của đúng sản phẩm đó; xin khuôn (template).

| Vật phẩm | Phương pháp thường dùng | Lưu ý thiết kế |
|---|---|---|
| **Túi tote** (canvas) | in lụa, DTF | vùng in thường ~25-30 cm, cách mép và đường may 3-5 cm; vải thô ăn mực - nét >= 0,5 mm; kiểm màu vải mộc (ngả vàng) |
| **Nón lưỡi trai** | thêu, miếng thêu, in chuyển nhiệt | mặt trước ~10-12 x 5-6 cm; đường may giữa; thêu bên hông/ sau nhỏ |
| **Cốc sứ** | thăng hoa (cốc phủ), in decal nung | vùng quấn khoảng 20 x 8-9 cm cho cốc ~330 ml (theo khuôn xưởng); chừa quai; kiểm bền máy rửa bát |
| **Bình nước, cốc giữ nhiệt** | khắc laser, in UV, in lụa một màu | bề mặt cong: hình hẹp ngang; khắc laser chỉ một tông |
| **Sổ, bút** | in UV, ép nhiệt, dập chìm, khắc | diện tích rất nhỏ - logo tinh giản một màu |
| **Huy hiệu cài, pin kim loại** | dập/ đúc phủ men, in rồi phủ nhựa | cỡ 2-4 cm; mỗi màu ngăn bằng gờ kim loại >= ~0,3 mm; ít màu |
| **Móc khoá** | mica in UV, kim loại, cao su dẻo | hình có viền cắt; lỗ móc không vào chi tiết |
| **Sticker** | in decal, cắt bế | xem `sticker-emoji-pack` |
| **Dây đeo thẻ** | thăng hoa, in lụa | dải 1,5-2,5 cm: logo lặp, chữ ngang |
| **Khăn, tất, khẩu trang** | dệt, thăng hoa | theo khuôn và giới hạn dệt của xưởng |
| **Ô, áo mưa** | in lụa, chuyển nhiệt | in trên múi; vải chống nước cần mực riêng |
- Vật phẩm nhỏ: dùng bản logo **đơn giản nhất**, một màu.
- Chọn vật phẩm người nhận **thật sự dùng**; một món tốt hơn ba món vứt đi.

## Bộ merch
- Xuất phát từ **một ý tưởng/ câu chuyện**, không phải dán logo lên 10 món.
- Hệ thống: 1-2 hình chính, 1 hình phụ/ hoạ tiết, bảng 3-4 màu, 1-2 phông; áp theo mức độ - hình lớn trên áo/ túi, hình nhỏ trên nón/ cốc/ sticker.
- Cấu trúc tầm giá: món nhỏ dễ mua (sticker, pin), món chính (áo, túi), món đặc biệt số lượng giới hạn.
- Bắt đầu 3-5 món; thêm theo phản hồi.
- Ảnh sản phẩm thật trên người, trong bối cảnh - yếu tố bán hàng lớn nhất (`photo-art-direction`).
- Bán theo đợt đặt trước (pre-order) giảm rủi ro tồn kho: nói rõ thời gian giao.
- In theo yêu cầu (print-on-demand): không tồn kho, nhưng giá vốn cao, phương pháp giới hạn (DTG/ DTF), ít kiểm soát chất lượng - đặt mẫu về kiểm trước khi mở bán.

## Đặt hàng xưởng
- Gửi: phiếu kỹ thuật, tệp sản xuất, mockup, bảng số lượng theo size - màu, hạn giao, địa chỉ giao.
- Hỏi và ghi lại **bằng văn bản**: giá theo bậc số lượng (gồm/ chưa gồm phôi, khuôn, số hoá thêu, thuế, vận chuyển), số lượng tối thiểu, thời gian làm mẫu và sản xuất, dung sai, tỉ lệ lỗi chấp nhận, chính sách làm lại, điều kiện thanh toán.
- Yếu tố đẩy giá: số màu in lụa, số vị trí in, mảng thêu lớn, phôi đặc biệt, số lượng ít, gấp.
- Mùa cao điểm (cuối năm, hè, trước sự kiện lớn): xưởng kín lịch - đặt sớm, tính dư thời gian.
- Không có báo giá thật thì không đưa con số giá cho khách.

## Duyệt mẫu
- **Mẫu thật trên đúng phôi, đúng phương pháp** trước khi chạy loạt; nếu không kịp, tối thiểu là ảnh/ video mẫu từ xưởng dưới ánh sáng tự nhiên, có thước đo.
- Kiểm: màu so với mã đã chọn; vị trí và cỡ bằng thước; độ sắc nét, chữ nhỏ; cảm giác tay; mặt trong (thêu); độ thẳng.
- **Giặt thử** mẫu 3-5 lần theo hướng dẫn: bong, nứt, phai, co.
- Mặc thử size nhỏ nhất và lớn nhất.
- Ký duyệt mẫu bằng văn bản, kèm ảnh; mẫu duyệt là chuẩn để đối chiếu hàng loạt.

## Kiểm hàng khi nhận
- Đếm theo size - màu so với đơn.
- Kiểm ngẫu nhiên (hoặc toàn bộ với đơn nhỏ): vị trí lệch, hình nghiêng, lem mực, thiếu màu, bong mép, chỉ thừa, vết bẩn, lỗi vải, sai size nhãn.
- So với mẫu duyệt; chụp ảnh lỗi, báo xưởng trong thời hạn đã thoả thuận.
- Tách hàng lỗi; không phát/ bán áo lỗi kèm lời xin lỗi.

## Bản quyền và quyền hình ảnh
- Chỉ in hình bạn **tự làm hoặc có giấy phép thương mại**: nhân vật phim/ truyện/ game, logo đội bóng, thương hiệu khác, tác phẩm của hoạ sĩ khác, ảnh người nổi tiếng **không** được in bán khi chưa được cấp phép - kể cả "vẽ lại theo phong cách".
- Phông chữ, hình minh hoạ kho, hình mua: đọc giấy phép có cho **in lên sản phẩm bán** không (nhiều giấy phép thường không gồm).
- Ảnh/ tên người thật: cần sự đồng ý.
- Thiết kế thuê ngoài: thoả thuận rõ quyền sử dụng; thiết kế của mình: cân nhắc đăng ký bảo hộ nếu là tài sản chính.
- Thông tin chung, không phải tư vấn pháp lý.

## Bền vững
- Làm **ít hơn, tốt hơn**: áo được mặc nhiều năm là lựa chọn bền vững nhất; áo sự kiện ghi năm - ngày thường chỉ mặc một lần.
- Đặt theo nhu cầu thật (thu size, đặt trước) thay vì dư nhiều.
- Phôi bền, vải có chứng nhận khi ngân sách cho phép; mực gốc nước; bao gói tối giản.
- Không tuyên bố "xanh", "thân thiện môi trường" khi không có chứng cứ.

## Lỗi thường gặp
- Thiết kế xong mới hỏi xưởng làm được không; chọn phương pháp sau cùng.
- Hình giữa ngực quá to, quá thấp; logo đồng phục to như bảng hiệu.
- Một cỡ hình cho cả áo S lẫn 3XL mà không thử.
- Chữ, nét quá mảnh so với phương pháp; thêu chữ 3 mm; dấu tiếng Việt dính.
- Khối DTF đặc kín ngực - nóng, cứng, bong mép.
- In lụa 7-8 màu cho 30 chiếc áo.
- Mực gần trùng màu vải; quên lót trắng trên vải tối; dùng một bản màu cho mọi màu vải.
- Tệp ảnh nhỏ phóng to; nền trắng chưa xoá; chữ chưa chuyển thành nét.
- Mockup đẹp nhưng sai tỉ lệ, sai màu vải.
- Không ghi số đo vị trí - xưởng tự đặt theo thói quen.
- Bỏ qua mẫu thật vì gấp.
- Đoán size thay vì thu size; không đặt dư; dùng bảng size của phôi khác.
- Sai chính tả, sai tên - số áo vì không cho người đặt xác nhận.
- In hình nhân vật, logo nổi tiếng không có giấy phép.
- Quên nhãn giặt; không dặn cách giặt áo in.
