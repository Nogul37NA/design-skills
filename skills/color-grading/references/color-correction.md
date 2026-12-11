# Sửa màu: scope, phơi sáng, cân trắng, da, khớp cảnh

## 1. Đọc scope

| Scope | Cho biết | Đọc thế nào |
|---|---|---|
| **Waveform** (độ sáng) | Phân bố sáng tối theo **vị trí ngang** của hình | Trục dọc là độ sáng. Vệt dồn sát đáy = bệt đen; dẹt ở đỉnh = cháy. Video SDR: đen ở 0% (mã 16), trắng ở 100% (mã 235) |
| **RGB parade** | Ba waveform R, G, B cạnh nhau | Vùng trung tính (trắng, xám, đen) phải **ngang nhau** ở ba kênh. Kênh đỏ cao hơn ở vùng sáng = sáng ám ấm |
| **Vectorscope** | Sắc và bão hoà (không có độ sáng) | Xa tâm = bão hoà hơn; hướng = sắc. Vùng trung tính về **tâm**. Da người nằm quanh **đường màu da** (giữa đỏ và vàng) |
| **Histogram** | Số điểm ảnh theo độ sáng | Dồn trái = tối, dồn phải = sáng, cột dựng ở hai mép = mất chi tiết |

Lệnh `scopes` xuất waveform và vectorscope của một khung. Thói quen: **nhìn scope trước, nhìn hình sau**, vì mắt thích nghi với ám màu chỉ sau vài chục giây.

## 2. Phơi sáng và tương phản

Ba núm cơ bản (tên khác nhau tuỳ phần mềm):

| Núm | Tác động chính | Dùng để |
|---|---|---|
| **Lift** (shadows/ blacks) | Vùng tối | Đặt điểm đen |
| **Gain** (highlights/ whites) | Vùng sáng | Đặt điểm trắng |
| **Gamma** (midtones) | Vùng trung | Sáng/ tối tổng thể mà không đổi hai đầu |

1. **Điểm đen**: hạ lift tới khi phần tối nhất **vừa chạm** đáy waveform. Đen bị nâng → hình bạc; đen bệt → mất chi tiết tóc, áo tối.
2. **Điểm trắng**: nâng gain tới khi phần sáng nhất gần đỉnh (90-100%). Da, trời, áo trắng **không dẹt** ở đỉnh.
3. **Vùng trung**: chỉnh gamma tới khi chủ thể sáng đúng. Mốc: mặt người thường ở khoảng **50-70%** trên waveform (da sáng cao hơn, da tối thấp hơn, khoảng 35-55%) - mốc tham khảo, ánh sáng cảnh quyết định.
4. **Đường cong chữ S** nhẹ để thêm tương phản mà giữ hai đầu; tương phản tuyến tính mạnh dễ cháy/ bệt.

**Cháy sáng không cứu được**: điểm ảnh đã chạm trần thì không còn chi tiết; chỉ có thể hạ cho bớt chói. Bài học cho lần quay sau: phơi theo vùng sáng, bật zebra.

`analyze` báo: sáng trung bình, mức 1% và 99%, % cháy/ bệt, và "tương phản thấp - có thể là log".

## 3. Cân trắng

- **Nhiệt độ màu** (trục lam - vàng): đèn sợi đốt ~3200 K (ấm), trời nắng ~5600 K, bóng râm/ trời âm u 6500-7500 K (lạnh).
- **Tint** (trục lục - đỏ tím): đèn huỳnh quang và nhiều đèn LED rẻ ám **lục**.
- Cách làm: tìm vùng **đáng lẽ trung tính** (áo trắng, tường xám, giấy, lòng trắng mắt) → dùng ống hút cân trắng hoặc chỉnh tới khi vùng đó về tâm vectorscope/ ba kênh ngang nhau trên parade.
- **Ánh sáng hỗn hợp** (cửa sổ lam + đèn vàng): không thể đúng cả hai. Cân theo **mặt người**, chấp nhận nền lệch, hoặc chỉnh riêng vùng.
- **Đúng kỹ thuật chưa chắc đúng cảm xúc**: hoàng hôn, nến, quán cà phê nên **giữ ấm**. Cân về trung tính rồi **cố ý** đẩy lại, đừng để ám màu ngẫu nhiên.

`analyze` đo lệch đỏ-lam và lục ở các điểm ảnh gần trung tính; cảnh không có vùng trung tính thì báo không đủ dữ liệu - khi đó dùng thẻ xám lúc quay.

## 4. Bão hoà

- Tăng bão hoà **sau** khi đã cân phơi sáng và cân trắng (tăng trên hình ám màu là khuếch đại lỗi).
- **Vibrance** (tăng màu nhạt nhiều hơn màu đã đậm, bảo vệ da) an toàn hơn saturation thẳng.
- Màu đỏ, cam, tím bão hoà cao **dễ bệt** và bị nén xấu trên mạng xã hội. Trên vectorscope, đừng để vệt màu vượt các ô đích 75%.
- Sản phẩm: **màu sản phẩm phải đúng** với hàng thật (đối chiếu bằng thẻ màu chụp cùng); đây là chuyện hoàn hàng, không phải thẩm mỹ.

## 5. Da người

- Trên vectorscope, da của **mọi sắc tộc** nằm gần cùng một hướng (đường màu da, giữa đỏ và vàng) vì màu do máu dưới da quyết định; khác nhau ở **độ sáng và bão hoà**.
- Lệch về **vàng/ lục** → trông ốm, bệnh. Lệch về **đỏ/ tím** → trông đỏ bừng, cháy nắng.
- Thứ tự sửa: cân trắng toàn cảnh → nếu da vẫn lệch, chọn riêng vùng da (qualifier/ HSL) và xoay sắc **vài độ**, hạ bão hoà nhẹ. Đừng làm mịn/ đổi màu da tới mức mất kết cấu và mất nét riêng của người.
- Giữ **nhất quán da giữa các cảnh** của cùng một người quan trọng hơn đạt một con số.
- Khi áp look (teal-orange, vintage): kiểm lại da - look hay đẩy da thành cam rực hoặc xám.

`analyze` dò vùng giống da và báo góc lệch so với đường màu da; lệch quá ~12° thì cảnh báo.

## 6. Khớp các cảnh

1. Chọn **cảnh mốc** của phân đoạn (cảnh toàn hoặc cảnh đẹp nhất có người).
2. `analyze` cả nhóm: bảng lệch về sáng, điểm trắng, điểm đen, bão hoà, ấm/ lạnh so với trung vị.
3. Khớp theo thứ tự: **độ sáng** (waveform hai cảnh cạnh nhau) → **cân trắng** (parade) → **bão hoà** → **da**.
4. So bằng **chia đôi màn hình** hoặc bật/ tắt qua lại, đặc biệt ở **điểm cắt**: xem liền hai cảnh, không xem từng cảnh rời.
5. `match nguon --ref mau` cho LUT khởi đầu khi hai cảnh **cùng nội dung** (cùng bối cảnh, khác máy/ khác lúc). Hai cảnh khác nội dung (một cảnh nhiều trời, một cảnh nhiều cây) thì thống kê toàn khung gây hiểu nhầm - khớp bằng vùng chung (da, tường, áo).
6. **Hai máy quay khác hãng**: quay cùng một thẻ màu ở đầu buổi, khớp theo thẻ, lưu thành preset cho cả buổi.

## 7. Chỉnh vùng (secondary)

- **Mặt nạ + bám chuyển động**: làm sáng mặt, tối nền, kéo trời.
- **Chọn theo màu (HSL/ qualifier)**: đổi riêng trời, cỏ, sản phẩm, da.
- **Vignette** rất nhẹ để dẫn mắt; lộ rõ là quá tay.
- Mỗi chỉnh vùng trả lời câu hỏi: **mắt người xem cần đi đâu?** Không có câu trả lời thì đừng thêm.

## 8. Lỗi hay gặp

| Triệu chứng | Nguyên nhân thường gặp | Sửa |
|---|---|---|
| Hình bạc, xám | Tư liệu log chưa chuyển; đen bị nâng | Áp chuyển đổi log → Rec.709; hạ lift |
| Da cam rực | Bão hoà + look teal-orange quá tay | Giảm cường độ look; hạ bão hoà vùng da |
| Hai cảnh liền nhau lệch màu | Cân trắng tự động lúc quay; hai máy | Khớp theo cảnh mốc; lần sau khoá cân trắng |
| Vệt màu (banding) ở trời, nền trơn | Kéo mạnh trên tư liệu 8 bit | Chỉnh nhẹ tay; thêm chút hạt; quay 10 bit |
| Nhiễu hạt lộ ở vùng tối | Nâng sáng tư liệu thiếu sáng | Khử nhiễu trước khi chỉnh; chấp nhận tối hơn |
| Đẹp trên máy, xấu trên điện thoại | Màn hình chưa cân chỉnh; phòng quá sáng/ tối | Kiểm trên nhiều thiết bị; xem mục màn hình ở `looks-and-pipeline.md` |
| Xuất ra nhạt/ đậm hơn lúc chỉnh | Lệch gamma/ nhãn màu giữa phần mềm và trình phát | Gắn nhãn BT.709; kiểm trên trình phát đích |
