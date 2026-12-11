# Biên tập nội dung, trộn nhạc và phát hành

## 1. Cấu trúc một tập

| Phần | Độ dài gợi ý | Ghi chú |
|---|---|---|
| **Mở lạnh** (cold open) | 15-45 giây | Một câu hay nhất/ câu hỏi của tập, đặt **trước** nhạc hiệu |
| Nhạc hiệu + giới thiệu | 10-25 giây | Tên chương trình, ai nói, tập này về gì. Ngắn |
| Thân | Phần lớn | Chia 2-4 chặng; đầu mỗi chặng một câu dẫn |
| Quảng cáo/ kêu gọi giữa tập | 30-60 giây | Tách bằng nhạc ngắt; đặt sau một đoạn hay |
| Kết | 30-60 giây | Tóm một ý mang về, kêu gọi **một** hành động, lời chào |
| Nhạc kết | 5-15 giây | Mờ dần |

- Người nghe quyết định ở lại trong **1-2 phút đầu**: bỏ chào hỏi dài, chuyện hậu trường, xin lỗi về chất lượng thu.
- Độ dài: theo nội dung, không theo thói quen. Cắt được 20% mà không ai thấy thiếu thì cắt.

## 2. Biên tập nội dung - ba lượt

**Lượt 1 - cấu trúc**: nghe hết (tốc độ 1,25-1,5x), ghi mốc thời gian: đoạn hay, đoạn lan man, nói lại, sai sự thật, chỗ cần xin phép khách. Bỏ cả khối. Sắp lại thứ tự nếu cần (kiểm tra câu sau không nhắc tới thứ đã cắt).

**Lượt 2 - câu chữ**: trong từng đoạn, cắt câu bỏ lửng, nói vấp rồi nói lại, lặp ý, dẫn dắt dài.

**Lượt 3 - tiếng**: ờ ừm gây vướng, hơi thở quá to, tiếng miệng, tiếng va chạm, khoảng lặng quá dài.

Có bản gỡ băng thì đọc và đánh dấu trên chữ nhanh hơn nghe nhiều lần (xem `subtitle-captioning`, lệnh `paper` của `video-editing` cũng dùng được cho tệp có hình).

### Cắt thế nào để không lộ

- Cắt ở **khoảng lặng giữa hai từ**, ngay trước phụ âm đầu từ; không cắt giữa nguyên âm.
- Mỗi chỗ nối có **fade chéo 5-20 ms**. Nền phòng hai bên chỗ nối khác nhau → trải một lớp room tone bên dưới.
- **Giữ nhịp thở**: người nói cần lấy hơi trước câu dài. Xoá hết hơi thở nghe như máy; hạ hơi thở 6-10 dB thay vì xoá.
- **Giữ ngữ điệu**: câu kết thúc xuống giọng không ghép được với câu đang lên giọng.
- Khoảng dừng: giữa hai câu 0,3-0,6 giây; đổi ý 0,7-1,2 giây; **sau câu hỏi hay/ câu nặng ký để dài hơn**. `tighten --max-pause 0.7` cho bản đầu, rồi nới tay những chỗ cần.
- Ờ ừm: bỏ khi đứng một mình giữa khoảng lặng; **giữ** khi dính liền vào từ (cắt sẽ gãy) hoặc khi thể hiện đang suy nghĩ thật.
- Nói chồng: nếu mỗi người một track thì hạ track của người chen; nếu chung track thì đành giữ.

### Đạo đức biên tập

- Cắt cho gọn, **không đổi nghĩa**. Không ghép hai nửa câu thành một ý người nói không nói.
- Nội dung báo chí/ phỏng vấn/ tư vấn chuyên môn: giữ bản gốc, ghi lại các quyết định cắt đáng kể; đoạn nhạy cảm gửi khách nghe lại nếu đã hứa.
- Khách xin bỏ một đoạn → bỏ, và xoá khỏi mọi bản xuất.
- Giọng tổng hợp/ nhân bản giọng: chỉ với sự đồng ý rõ ràng của người có giọng, và nói rõ với người nghe khi phù hợp.

## 3. Nhạc và âm thanh

| Yếu tố | Dùng | Mức so với lời |
|---|---|---|
| Nhạc hiệu (mở/ kết) | Nhận diện chương trình; cùng một bản mọi tập | Khi không có lời: ngang hoặc thấp hơn lời 3-6 dB |
| Nhạc nền dưới lời | Đoạn giới thiệu, kể chuyện; **không** suốt cả tập | Thấp hơn lời **18-25 dB** |
| Nhạc ngắt (sting) | Chuyển chặng, trước/ sau quảng cáo | 2-5 giây |
| Tiếng động | Minh hoạ trong kể chuyện | Vừa đủ nhận ra |

- **Ducking**: nhạc vào đầy → hạ xuống khi lời bắt đầu (0,5-1 giây) → lên lại khi hết lời. Lệnh `mix` làm tự động bằng sidechain; trong phần mềm, vẽ tay đường âm lượng cho kết quả tinh hơn.
- Chọn nhạc nền **không lời**, ít biến động, không đụng dải tần giọng nói (tránh giai điệu nổi ở 1-4 kHz).
- Lời vào **sau một câu nhạc trọn**, không cắt ngang phách.
- **Giấy phép**: nhạc "miễn phí bản quyền" vẫn có điều khoản (ghi công, phi thương mại, không dùng cho quảng cáo). Lưu giấy phép cùng dự án. Nhạc thương mại nổi tiếng: không dùng nếu chưa xin phép, kể cả vài giây.

## 4. Xuất và định dạng

| Dùng cho | Định dạng | Ghi chú |
|---|---|---|
| Phát hành podcast | **MP3**, 44,1 kHz, CBR | Tương thích rộng nhất. Lời nói mono 64-96 kb/s; stereo có nhạc 128 kb/s; nhiều nhạc 160-192 kb/s |
| Nền tảng nhận AAC/ M4A | AAC 96-128 kb/s | Nhỏ hơn MP3 cùng chất lượng; kiểm nơi nhận |
| Lưu trữ, master | **WAV 24 bit** hoặc FLAC | Không nén mất dữ liệu |
| Ghép vào video | WAV 48 kHz hoặc AAC 256 kb/s | 48 kHz là chuẩn video |
| Sách nói | Theo đặc tả nhà phát hành | Thường MP3 192 kb/s CBR 44,1 kHz, mỗi chương một tệp, có khoảng lặng đầu/ cuối quy định |

- **Mono hay stereo**: chỉ có lời → mono (tệp nhỏ bằng nửa, nghe một bên tai vẫn đủ). Có nhạc/ thiết kế âm thanh → stereo.
- Không mã hoá MP3 **hai lần** (mỗi lần mất thêm): mọi chỉnh sửa làm trên WAV, xuất MP3 một lần ở cuối.
- **Thẻ ID3**: title (tên tập), artist và album (tên chương trình), track (số tập), date, genre "Podcast", ảnh bìa. Lệnh `export` gắn sẵn.
- **Ảnh bìa chương trình**: vuông, JPG/ PNG, thường 1400-3000 px mỗi cạnh, sRGB, chữ đọc được ở cỡ thu nhỏ ~55 px (xem `social-visual-design`). Kiểm kích thước và dung lượng theo hướng dẫn hiện hành của thư mục podcast.
- **Tên tệp**: `ten-chuong-trinh_s01e05_tieu-de-ngan.mp3`, không dấu, không dấu cách.

## 5. Phát hành

- Podcast phát qua **RSS**: tệp âm thanh đặt ở dịch vụ lưu trữ (host), các ứng dụng nghe đọc RSS. Đổi tệp sau khi phát hành: người đã tải về vẫn giữ bản cũ.
- **Ghi chú tập (show notes)**: 1-2 câu tóm tắt có từ khoá → danh sách ý chính có **mốc thời gian** → liên kết đã nhắc → thông tin khách mời → cách liên hệ → ghi công nhạc.
- **Chương mục**: mốc thời gian trong ghi chú (và thẻ chương nếu host hỗ trợ). Mốc tính trên **bản đã dựng xong**, không phải bản thu.
- **Bản gỡ băng**: giúp người khiếm thính, người đọc lướt và tìm kiếm. Gỡ băng tự động phải **đọc lại** (tên riêng, số, thuật ngữ).
- **Tiêu đề tập**: nói rõ người nghe được gì; số tập để ở trường riêng, không cần ở đầu tiêu đề.
- **Đoạn trích quảng bá**: 30-60 giây hay nhất, làm thành video có sóng âm + phụ đề cho mạng xã hội (xem `subtitle-captioning`, `video-editing`).

## 6. Kiểm trước khi phát hành

- [ ] `check` không lỗi: định dạng, âm lượng trong ±1 LU so với đích, đỉnh thật <= -1 dBTP
- [ ] **Nghe hết** bằng tai nghe: không còn chỗ cắt lộ, từ bị cụt, nhạc đè lời, tiếng lạ
- [ ] Nghe 2 phút đầu trên **loa điện thoại** và tai nghe thường (không phải tai nghe phòng thu)
- [ ] Đầu tệp có 0,3-0,5 giây lặng, cuối không thừa lặng dài
- [ ] Mức đều giữa các người nói và giữa tập này với tập trước
- [ ] Tên khách, chức danh, số liệu, tên thương hiệu đúng; đoạn khách xin bỏ đã bỏ
- [ ] Thẻ ID3, ảnh bìa, tên tệp, số tập đúng
- [ ] Ghi chú tập có mốc thời gian khớp bản cuối; liên kết bấm được
- [ ] Giấy phép nhạc và sự đồng ý của khách đã lưu
- [ ] Master WAV và phiên dự án đã sao lưu
