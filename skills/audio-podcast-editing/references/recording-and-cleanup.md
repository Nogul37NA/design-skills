# Thu âm và làm sạch giọng nói

## 1. Thu: 80% chất lượng quyết định ở đây

| Việc | Cách làm | Vì sao |
|---|---|---|
| Phòng | Phòng nhỏ nhiều đồ mềm (rèm, thảm, sofa, tủ quần áo); tránh phòng trống, tường kính, gạch | Tiếng **vang phòng** gần như không gỡ được ở hậu kỳ |
| Tiếng ồn | Tắt quạt, điều hoà, tủ lạnh gần đó, thông báo điện thoại; đóng cửa sổ | Khử ồn mạnh làm méo giọng |
| Khoảng cách | Miệng cách micro **10-15 cm** (một gang tay), lệch trục một chút | Xa → nhiều tiếng phòng; gần quá → bụp hơi, ù trầm |
| Màng lọc | Màng chắn hơi (pop filter) hoặc mút | Chặn tiếng "p", "b", "ph" bụp |
| Mức thu | Lời nói bình thường đỉnh quanh **-12 dBFS**, lúc to nhất không quá -6 | Chừa chỗ cho tiếng cười, nói to; chạm 0 là vỡ, không cứu được |
| Định dạng | WAV 24 bit, 48 kHz (hoặc 44,1 kHz) | 24 bit cho phép thu nhỏ an toàn |
| Track | **Mỗi người một micro, một track** | Cắt tiếng ho, chỉnh mức, khử ồn riêng từng người |
| Tai nghe | Mọi người đeo tai nghe kín khi thu chung phòng/ từ xa | Tránh tiếng người này lọt vào micro người kia, tránh hú |
| Room tone | Thu **20-30 giây phòng im lặng** đầu buổi | Lấp chỗ cắt, làm mẫu khử ồn |
| Dự phòng | Thu song song bản thứ hai (máy ghi rời, điện thoại) | Buổi thu không lặp lại được |

**Thu từ xa**: mỗi người **thu tại máy mình** (bản thu cục bộ) rồi gửi tệp, không chỉ dựa bản thu qua cuộc gọi (bị nén, rớt gói). Đầu buổi cùng **vỗ tay một cái** để có mốc đồng bộ. Khách mời: dặn dùng tai nghe có micro thay loa ngoài, ngồi phòng có rèm, tắt thông báo.

**Micro**: dynamic (ví dụ loại dùng cho phát thanh) bắt ít tiếng phòng, hợp phòng chưa xử lý; condenser nhạy và chi tiết hơn nhưng bắt cả phòng. Phòng thường → dynamic an toàn hơn.

## 2. Chẩn đoán trước khi sửa (`analyze`)

| Số đo | Tốt | Có vấn đề | Làm gì |
|---|---|---|---|
| Đỉnh mẫu | dưới -3 dBFS | chạm 0 (vỡ) | Thu lại nếu được; khử vỡ (de-clip) chỉ đỡ một phần |
| Nền ồn | dưới -55 dB (sách nói: -60) | trên -45 dB | Khử ồn; tìm nguồn ồn cho lần sau |
| Âm lượng bản thu | -30 … -18 LUFS | dưới -35 (quá nhỏ) | Nâng mức sẽ kéo ồn lên; thu lại to hơn |
| Dải động (LRA) | 4-10 LU với lời nói | trên 12 | Cân mức từng đoạn, nén |
| Hai kênh | bằng nhau hoặc mono | một kênh im/ lệch > 3 dB | Lấy kênh tốt, xuất mono |
| Tần số lấy mẫu | 44,1/ 48 kHz | 16/ 22 kHz | Tiếng đục, không sửa được |

Nghe bằng **tai nghe kín** ở mức vừa phải; tìm: ù điện (50 Hz và bội số), xì nền, vang phòng, bụp hơi, xuýt "s/x", tiếng miệng (tách môi, nuốt), rè do vỡ, tiếng va micro/ bàn.

## 3. Chuỗi xử lý giọng (thứ tự quan trọng)

| Bước | Công cụ | Thiết lập khởi đầu | Dấu hiệu quá tay |
|---|---|---|---|
| 1. Sửa lỗi | Khử ù 50 Hz (notch), khử click, khử vỡ | Chỉ khi có lỗi | - |
| 2. Cắt tần thấp | High-pass | 70-100 Hz (giọng nam 70-80, giọng nữ 90-100) | Giọng mỏng, mất độ ấm |
| 3. Khử ồn | Giảm nhiễu theo phổ, lấy mẫu từ room tone | Giảm **6-12 dB**, không cố về im lặng tuyệt đối | Tiếng "nước chảy", giọng rỗng, đuôi chữ bị nuốt |
| 4. EQ sửa | Cắt hẹp vùng xấu | Đục/ hộp: giảm 2-4 dB quanh 200-400 Hz; mũi: 800-1.200 Hz; chói: 2.500-4.000 Hz | Giọng lạ, không còn giống người đó |
| 5. Khử xuýt | De-esser | Vùng 5-8 kHz, chỉ ăn khi có "s/x/ch" | Nói ngọng, mất chữ "s" |
| 6. Nén | Compressor | Tỉ lệ 2:1-4:1, attack 5-15 ms, release 80-200 ms, giảm **3-6 dB** ở chỗ to | Hơi thở to bằng lời; nghe "bơm", mệt tai |
| 7. EQ tô | Thêm nhẹ | +1-3 dB vùng 3-5 kHz (rõ chữ), +1-2 dB trên 10 kHz (thoáng) | Chói, xì |
| 8. Giới hạn đỉnh | Limiter | Trần -1 dBTP (sách nói -3) | Méo ở chỗ to |
| 9. Chuẩn âm lượng | Loudness normalize | Theo đích LUFS | - |

- Lệnh `clean` làm các bước 2, 3, 5, 6, 8 với thiết lập chung; EQ theo giọng (4, 7) phải làm bằng tai trong phần mềm.
- **Mỗi bước chỉ làm khi nghe thấy vấn đề.** Bản thu sạch có thể chỉ cần 2 → 6 → 8 → 9.
- So sánh **bật/ tắt** từng bước ở **cùng âm lượng** (to hơn luôn nghe "hay hơn" - bẫy).
- Xử lý **từng track riêng** trước khi trộn; nén tổng nhẹ ở cuối nếu cần.

### Các lỗi và mức cứu được

| Lỗi | Cứu được? | Cách |
|---|---|---|
| Xì nền đều, quạt, điều hoà | Tốt | Khử ồn theo phổ |
| Ù điện 50 Hz | Tốt | Notch 50/ 100/ 150 Hz |
| Bụp hơi (p, b) | Khá | High-pass riêng đoạn đó 120-150 Hz, hạ mức đoạn bụp |
| Xuýt | Tốt | De-esser |
| Tiếng miệng, click | Khá | De-click, hoặc cắt tay |
| Mức to nhỏ thất thường | Tốt | Cân tay từng đoạn (clip gain) rồi nén |
| **Vang phòng** | Kém | Công cụ khử vang đỡ một phần, dễ méo; che bằng nhạc nền rất nhẹ |
| **Vỡ tiếng** | Kém | De-clip đỡ đoạn ngắn; đoạn dài thì thu lại |
| Ồn thay đổi (xe, người nói xen, chó sủa) | Kém | Cắt bỏ đoạn; công cụ tách giọng bằng AI đỡ hơn nhưng có tạp |
| Bản thu qua cuộc gọi bị nén, rớt | Kém | Không phục hồi được phần đã mất |

Công cụ "tăng cường giọng nói" bằng AI có thể cải thiện mạnh bản thu xấu nhưng **đổi chất giọng** và đôi khi **bịa âm tiết**: nghe đối chiếu với bản gốc, đừng dùng mù cho nội dung cần chính xác (phỏng vấn, pháp lý, trích dẫn).

## 4. Cân mức nhiều người

1. Mỗi track: cân tay để mức nói thường của mọi người **nghe to bằng nhau** (đo LUFS ngắn hạn từng người, lệch không quá 1-2 LU).
2. Hạ/ tắt track của người **không nói** (tránh cộng dồn tiếng phòng và tiếng lọt); giữ tiếng cười, tiếng "ừ" phản hồi tự nhiên nếu hợp phong cách.
3. Hai người nói chồng: quyết định giữ ai, hạ người kia.
4. Stereo: lời nói **ở giữa**. Tách trái/ phải từng người chỉ nhẹ (10-20%) nếu muốn; tách hẳn gây khó chịu khi nghe một bên tai.

## 5. Âm lượng: LUFS, đỉnh thật, dải động

- **LUFS tích hợp**: độ to trung bình cả tệp theo cảm nhận tai. Đây là số để chuẩn hoá.
- **Đỉnh thật (dBTP)**: đỉnh sau khi tái tạo tín hiệu; có thể cao hơn đỉnh mẫu. Giữ <= -1 dBTP để MP3/ AAC không méo.
- **LRA**: dải động. Lời nói cho người nghe đi đường/ lái xe nên hẹp (4-8 LU).
- Mono và stereo: tệp **mono** phát ra hai loa nghe to hơn khoảng 3 dB so với số đo, nên đích mono -19 LUFS tương đương -16 LUFS stereo.
- Chuẩn hoá bằng **khuếch đại tuyến tính** khi đỉnh cho phép (giữ nguyên động học); nếu đỉnh chặn lại thì nén/ giới hạn trước. Lệnh `export` báo khi chưa tới đích.
