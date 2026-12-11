# Bảng cue, hiệu ứng tiếng, nền không gian và trộn

## 1. Lập bảng cue (spotting)

Xem video **ba lượt**:

1. Có tiếng gốc: ghi chỗ lời bị ồn, bị cắt, thiếu.
2. **Tắt tiếng**: ghi mọi thứ *nhìn thấy mà lẽ ra phải nghe thấy* - cửa đóng, ly đặt xuống, chữ bay vào, bước chân, xe chạy qua.
3. Nghĩ về cảm xúc: chỗ nào nhạc vào/ ra/ đổi; chỗ nào cần lặng; khoảnh khắc nào cần nhấn.

Mỗi dòng bảng cue: **mốc thời gian (tới khung hình) · lớp · mô tả · ghi chú** (mức, độ dài, nguồn). Đây cũng là định dạng tệp cho `soundkit.py cue`.

| Mốc | Lớp | Mô tả | Ghi chú |
|---|---|---|---|
| 00:00.0 | music | Nhạc vào, phần mở nhẹ | mờ vào 0,3 s |
| 00:02.4 | sfx | Whoosh - tiêu đề trượt vào | kết thúc đúng khung chữ dừng |
| 00:06.0 | sfx | Pop - biểu tượng 1 | nhỏ |
| 00:18.0 | sfx | Riser 2 s | dẫn vào lộ sản phẩm |
| 00:20.0 | sfx | Impact + nhạc vào đoạn mạnh | đúng khung cắt |
| 00:27.5 | sfx | Ding - kêu gọi | |

Ưu tiên khi thiếu thời gian: **lời rõ → nhạc đúng → 3-5 cú nhấn chính → nền → chi tiết**.

## 2. Hiệu ứng tiếng

### Loại

| Loại | Là gì | Dùng |
|---|---|---|
| **Tiếng thật** (hard effects) | Cửa, xe, điện thoại, máy móc - thứ có trên hình | Đồng bộ đúng khung |
| **Foley** | Tiếng người tạo ra: bước chân, vải, cầm nắm | Phim, quảng cáo cận cảnh; làm hình "sống" |
| **Thiết kế** (designed) | Whoosh, riser, impact, glitch, sub drop | Motion graphic, chuyển cảnh, nhấn |
| **Nền** (ambience) | Không khí nơi chốn: phố, quán, văn phòng, thiên nhiên | Dưới mọi cảnh; đổi theo địa điểm |
| **Giao diện** (UI) | Click, pop, ding, gõ phím | Quay màn hình, demo sản phẩm số |

### Từ vựng hiệu ứng "thiết kế"

| Âm | Cảm giác | Đặt |
|---|---|---|
| **Whoosh/ swish** | Vật lướt qua, chuyển động nhanh | Đỉnh âm ở giữa chuyển động; **kết thúc khi vật dừng**. Dài bằng chuyển động (6-20 khung) |
| **Riser/ uplifter** | Căng dần, sắp có gì đó | 1-4 s **trước** khoảnh khắc; cắt đứt đúng khung lộ diện |
| **Impact/ hit/ boom** | Trọng lượng, chấm câu | **Đúng khung** cắt/ chạm; thường ngay sau riser |
| **Sub drop** | Rơi, lắng xuống | Sau impact, vào đoạn chậm |
| **Pop/ blip/ tick** | Thứ nhỏ xuất hiện | Đúng khung hiện; cao độ tăng dần cho chuỗi mục |
| **Glitch/ stutter** | Công nghệ, lỗi, đứt gãy | Tiết chế |
| **Swell/ pad** | Chuyển đoạn mềm, cảm xúc | Dưới chuyển cảnh mờ chồng |
| **Reverse** (âm đảo ngược) | Hút vào | Kết thúc đúng khung bắt đầu của âm chính |

### Nguyên tắc đặt

- **Đúng khung.** Ở 30 fps một khung là 33 ms; tai nhận ra lệch từ ~2 khung. Tiếng **sớm** hơn hình tệ hơn tiếng muộn (ngoài đời tiếng tới sau hình).
- **Một chuyển động - một âm chính** (+ tối đa một lớp phụ). Nhiều âm chồng cùng lúc thành "cục".
- **Xếp lớp** cho âm quan trọng: thân trầm (impact) + phần sắc (click/ đầu âm) + đuôi (vang/ whoosh ngược). Mỗi lớp một dải tần.
- **Thay đổi**: cùng một whoosh dùng 5 lần thì đổi cao độ ±2-3 nửa cung, đổi độ dài, hoặc dùng mẫu khác - tai bắt lặp rất nhanh.
- **Cỡ âm khớp cỡ hình**: chữ nhỏ → âm nhỏ, cao; logo chiếm cả màn hình → âm lớn, có trầm.
- **Chất âm khớp chất hình**: thương hiệu cao cấp → âm mềm, ít; công nghệ → sạch, số; trẻ em → tròn, vui.
- Mỗi clip có **mờ đầu/ cuối** ≥ 5-10 ms; đuôi âm không bị cắt cụt.

### Motion graphic và chữ

- Chỉ gắn tiếng cho **chuyển động chính** (tiêu đề vào, số liệu lộ, logo); bỏ qua chuyển động trang trí.
- Chuỗi mục xuất hiện lần lượt: cùng một âm, cao độ tăng dần → cảm giác tiến triển.
- Số đếm chạy: tiếng tick nhanh, dừng bằng một ding/ impact nhỏ.
- Logo cuối video: đây là chữ ký âm thanh (sonic logo) nếu thương hiệu có - dùng đúng bản chuẩn.

### Giao diện (UI) và game - mức cơ bản

- Ngắn (30-300 ms), không chói (tránh dồn năng lượng 2-4 kHz), nghe được hàng trăm lần không mệt.
- Một "họ" âm chung chất liệu: thành công = đi lên; lỗi = đi xuống/ trầm, không gắt; xác nhận = trung tính.
- Luôn có lựa chọn tắt; không dùng âm làm tín hiệu **duy nhất** (`accessibility-localization`).

## 3. Nền không gian và room tone

- **Room tone**: 20-30 giây "im lặng" thu tại chỗ quay, cùng micro. Lấp dưới mọi chỗ cắt lời để nền không nhảy. Không có thì lấy đoạn lặng dài nhất trong bản thu, lặp chồng mờ; hoặc `sfx roomtone` làm nền trung tính tạm.
- **Ambience** nói nơi chốn trong 1 giây: quán cà phê, phố, biển. Đổi nền = người xem hiểu đã đổi địa điểm, trước cả khi nhìn.
- Nối hai nền bằng mờ chồng 0,5-2 s (hoặc cắt thẳng khi cắt cảnh mạnh).
- Mức: vừa đủ để **thiếu thì thấy trống**, có thì không để ý.

## 4. Khoảng lặng

- Rút nhạc 0,3-1 s trước câu chốt/ khoảnh khắc lộ diện rồi vào lại = nhấn mạnh hơn mọi hiệu ứng.
- "Lặng" trong video vẫn là nền phòng, không phải 0 tuyệt đối.
- Sau một đoạn dày âm thanh, cho tai nghỉ.

## 5. Trộn

### Thứ tự

1. **Lời** trước: đặt mức ổn định (lời dẫn quanh -16 đến -12 LUFS ngắn hạn tuỳ đích), đã làm sạch.
2. **Nhạc** vào dưới lời: hạ tới khi nghe rõ từng chữ mà nhạc vẫn còn "ở đó".
3. **Hiệu ứng**: từng cái, vừa đủ nghe; cú nhấn chính to hơn.
4. **Nền**: đẩy lên tới khi nghe ra rồi lùi lại 3-6 dB.
5. Nghe toàn bộ; chỉnh **bằng cách hạ thứ khác xuống**, không nâng thứ đang chìm.

### Hạ nhạc dưới lời (ducking)

- Hạ 10-15 dB khi có lời; **vào** nhanh (0,2-0,3 s, bắt đầu ngay trước chữ đầu), **nhả** chậm (0,5-1 s) để không "bơm".
- Các câu cách nhau dưới ~1 s: giữ nhạc ở mức thấp, đừng nâng lên hạ xuống liên tục.
- Chọn nhạc **ít giai điệu ở dải trung** (hoặc bản không lời/ bản underscore) dưới lời: đỡ phải hạ nhiều.
- `soundkit.py cue` làm việc này theo mốc cue lời.

### Nhường chỗ bằng EQ

| Lớp | Xử lý |
|---|---|
| Lời | Cắt dưới 80-100 Hz; độ rõ nằm ở 2-5 kHz |
| Nhạc dưới lời | Khoét nhẹ 2-4 dB quanh 1-4 kHz (rộng) để nhường giọng; hiệu quả hơn chỉ hạ âm lượng |
| Hiệu ứng trầm | Cắt dưới 30-40 Hz (rung vô ích); thêm thành phần 100-200 Hz và 1-3 kHz để còn nghe trên loa điện thoại |
| Nền | Cắt trầm dưới 100-150 Hz, bớt cao nếu xì |

### Không gian

- **Lời ở giữa.** Nhạc stereo rộng. Hiệu ứng pan theo vị trí trên hình (nhẹ, ±30-50%) - nhưng phải ổn khi gộp **mono** (loa điện thoại, loa sự kiện): nghe thử mono, âm nào biến mất là do lệch pha.
- Vang: cùng một không gian cho các âm trong cùng cảnh; lời dẫn thì khô.

### Động và đỉnh

- Nén nhẹ nhạc/ hiệu ứng nếu chênh lệch lớn; bộ giới hạn (limiter) ở cuối, trần -1 dBTP.
- Video mạng xã hội: biên độ động hẹp (người xem ở nơi ồn, loa nhỏ). Phim, rạp: động rộng hơn nhiều.
- Đo LUFS **cả bài** sau khi trộn; chuẩn hoá khi xuất.

## 6. Nghe kiểm

- **Loa điện thoại** (bắt buộc với nội dung mạng xã hội): lời rõ không? Cú nhấn trầm còn không?
- Tai nghe: lụp bụp, chỗ nối, ồn nền, lệch kênh.
- Loa thường ở mức nhỏ: thứ gì chìm trước tiên là thứ đang quá nhỏ.
- Nghe **không nhìn hình** một lượt, và nhìn hình **tắt tiếng** một lượt.
- Nghỉ tai 10 phút trước lượt cuối; tai mỏi làm mọi thứ có vẻ thiếu cao và thiếu to.

## 7. Xuất và bàn giao

- Bản trộn: WAV 48 kHz, 24 bit, stereo (video dùng 48 kHz, không phải 44,1).
- **Stem** tách: lời / nhạc / hiệu ứng (+ nền) - cùng độ dài, cùng điểm bắt đầu với video; cộng lại ra đúng bản trộn. Cần cho: bản ngôn ngữ khác, cắt lại, đổi nhạc vì bản quyền.
- **M&E** (nhạc + hiệu ứng, không lời) khi có kế hoạch lồng tiếng.
- Đặt tên: `TenDuAn_v03_mix_-14LUFS.wav`, `TenDuAn_v03_stem-loi.wav`…
- Kèm: bảng cue cuối, **danh sách nhạc và hiệu ứng có nguồn + giấy phép**.

## 8. Checklist

- [ ] Lời nghe rõ từng chữ trên loa điện thoại
- [ ] Không chỗ nào lặng tuyệt đối dưới lời; không lụp bụp ở chỗ cắt
- [ ] Hiệu ứng đúng khung; không có âm lặp y hệt liền nhau
- [ ] Nhạc vào/ ra có chủ ý; kết bằng kết thật hoặc mờ dần gọn
- [ ] Nghe mono không mất âm nào
- [ ] Đo LUFS và đỉnh thật đúng đích nơi phát
- [ ] Stem cộng lại khớp bản trộn; cùng độ dài với video
- [ ] Giấy phép nhạc/ hiệu ứng đã lưu; ghi nguồn nếu giấy phép yêu cầu
