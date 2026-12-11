---
name: audio-podcast-editing
description: "Hậu kỳ âm thanh lời nói: podcast, phỏng vấn, voice-over, sách nói, bài giảng. Chuẩn bị thu, cắt ừm à và khoảng lặng, khử ồn, EQ, nén, cân mức nhiều người, nhạc hiệu, LUFS (-16/ -14), xuất MP3/ WAV, ID3. Luôn dùng khi làm podcast, lọc tiếng ồn, làm sạch giọng, thu âm giọng đọc. Nhạc và hiệu ứng cho video thì dùng sound-design."
---

# Biên tập âm thanh lời nói và podcast

Người nghe tha cho hình xấu nhưng **bỏ đi vì tiếng khó nghe**. Mục tiêu của hậu kỳ lời nói: **nghe rõ từng chữ, mức đều, không mệt tai** - và người nghe không nhận ra đã có biên tập. Thứ tự quan trọng: **thu tốt → biên tập nội dung → làm sạch → trộn → chuẩn âm lượng → kiểm**. Hậu kỳ cứu được ít hơn người ta tưởng: phòng vang và vỡ tiếng gần như không sửa được.

Liên quan: `video-editing` (tiếng cho video, LUFS khi xuất video), `subtitle-captioning` (bản gỡ băng, phụ đề), `video-storyboard` (kịch bản, lời đọc), `ux-writing` (giọng văn), `accessibility-localization` (bản gỡ băng cho người khiếm thính).

## Quy trình

1. **Hỏi**: loại nội dung (một người, đối thoại, phỏng vấn từ xa, lời đọc, sách nói), phát ở đâu, độ dài đích, thu bằng gì và **mỗi người một track hay chung**, có nhạc hiệu/ nhạc nền và giấy phép không, mức biên tập mong muốn (tự nhiên hay gọn kỹ), có cần gỡ băng/ ghi chú tập không.
2. **Nhận tệp**: sao lưu bản gốc, không sửa đè. `analyze` từng tệp để biết nền ồn, vỡ tiếng, mức thu, lệch kênh trước khi hứa điều gì.
3. **Biên tập nội dung trước, xử lý sau**: nghe hết, đánh dấu, cắt theo cấu trúc (xem `references/editing-and-publishing.md`). Xử lý tiếng trên đoạn sẽ bị cắt là phí công.
4. **Làm sạch**: `clean` (hoặc chuỗi tay trong phần mềm) - mức nhẹ nhất đủ dùng. Xem `references/recording-and-cleanup.md`.
5. **Nhịp**: `tighten` rút khoảng lặng quá dài; ờ ừm và lặp cắt tay ở chỗ gây vướng, không cắt hết.
6. **Trộn**: cân mức các giọng, thêm nhạc hiệu/ nhạc nền (`mix`).
7. **Chuẩn hoá và xuất**: `export --preset …` (đo, chuẩn hoá hai lượt, mã hoá, gắn thẻ).
8. **Kiểm**: `check`, rồi **nghe hết bằng tai nghe** và nghe thử đoạn đầu trên loa điện thoại, trong xe nếu được.

## Mức đích (thường dùng - đối chiếu yêu cầu hiện hành nơi phát hành)

| Preset | Dùng cho | LUFS tích hợp | Đỉnh thật | Kênh | Tệp |
|---|---|---|---|---|---|
| `podcast` | Podcast có nhạc/ nhiều người | -16 | <= -1 dBTP | stereo | MP3 128 kb/s, 44,1 kHz |
| `podcast-mono` | Chỉ lời nói | -19 (tương đương -16 stereo) | <= -1 | mono | MP3 96 kb/s |
| `music` | Nhạc trên nền tảng trực tuyến | -14 | <= -1 | stereo | MP3 320 kb/s |
| `audiobook` | Sách nói | khoảng -20 (RMS -23…-18) | <= -3 | mono | MP3 192 kb/s; nền ồn <= -60 dB |
| `video` | Tiếng ghép vào video trực tuyến | -14 | <= -1 | stereo | AAC 256 kb/s, 48 kHz |

## Nguyên tắc cốt lõi

- **Sửa ở nguồn rẻ hơn sửa ở hậu kỳ**: gần micro (một gang tay), phòng nhiều đồ mềm, tắt quạt/ điều hoà, mức thu để lời nói đỉnh quanh **-12 dBFS**, mỗi người **một track riêng**.
- **Biên tập để người nói nghe giỏi hơn, không để nghe giống máy**: giữ hơi thở tự nhiên (hạ nhỏ, không xoá), giữ khoảng dừng có nghĩa, bỏ ờ ừm **chỉ khi vướng**.
- **Không đổi nghĩa lời người nói** khi cắt ghép. Với phỏng vấn/ báo chí: cắt cho gọn thì được, ghép để thành câu người ta không nói thì không.
- **Xử lý ít nhất có thể**: mỗi bước thêm một chút méo. Khử ồn quá tay tệ hơn có chút ồn.
- **Cân mức giữa các giọng** trước khi nén tổng; người nghe không nên phải chỉnh âm lượng giữa hai người.
- **Nhạc phục vụ lời**: dưới lời nói nhạc thấp hơn lời khoảng 18-25 dB, không có giai điệu/ lời hát tranh chú ý.
- **Chuẩn hoá theo LUFS, không theo đỉnh**: hai tệp cùng đỉnh có thể to nhỏ khác hẳn.
- **Giữ bản master WAV/ FLAC** và phiên dự án; MP3 chỉ là bản phát hành.

## Script

```bash
py scripts/audiokit.py analyze thu.wav                         # số đo + cảnh báo; mã thoát 1 nếu vỡ tiếng/ im lặng
py scripts/audiokit.py clean thu.wav --out sach.wav --level standard   # light | standard | heavy; --no-denoise
py scripts/audiokit.py tighten sach.wav --out gon.wav --max-pause 0.7  # rút khoảng lặng dài, không cắt sạch
py scripts/audiokit.py mix gon.wav --music nhac.mp3 --intro 4 --outro 6 --music-level -22 --out tap.wav
py scripts/audiokit.py export tap.wav --preset podcast --out tap-01.mp3 --title "Tập 1: …" --artist "Tên chương trình" --album "Tên chương trình" --track 1 --date 2026 --cover bia.jpg
py scripts/audiokit.py check tap-01.mp3 --preset podcast
```

- `clean` = cắt tần dưới 80 Hz → khử ồn theo nền ồn đo được (6/ 12/ 20 dB) → khử xuýt → nén 3:1 → giới hạn đỉnh. In số đo trước và sau. **Chưa** chuẩn hoá âm lượng.
- `tighten` giữ lại `--max-pause` giây ở mỗi khoảng lặng dài hơn mức đó (chia đều hai đầu), có fade 10 ms ở mỗi chỗ nối.
- `mix`: lời vào sau `--intro` giây; nhạc lặp cho đủ dài, to hơn ở đoạn mở/ kết và **tự hạ khi có lời** (sidechain), mờ dần ở cuối.
- `export` đo rồi chuẩn hoá tuyến tính theo preset, mã hoá, gắn thẻ ID3v2.3 và ảnh bìa (MP3). Xuất `.wav`/ `.flac` để lưu trữ cũng được.
- Đuôi tệp ra quyết định định dạng: `.wav` (PCM 24 bit), `.flac`, `.mp3`, `.m4a`.

## Giới hạn - nói rõ

- Script **không nghe được nội dung**: không biết chỗ nào là ờ ừm, câu nào thừa, ai đang nói. Nó đo và xử lý cơ học; biên tập nội dung là việc của người (hoặc của người + bản gỡ băng).
- `clean` là chuỗi **chung cho giọng nói**, không có EQ riêng theo giọng/ micro, không khử vang phòng, không sửa vỡ tiếng, không tách người nói chung một track. Những việc đó cần công cụ chuyên (và thường vẫn không cứu trọn).
- `tighten` cắt theo **mức âm**: tiếng thở nhỏ, tiếng cười khẽ, khoảng dừng có chủ ý đều có thể bị rút. Nghe lại.
- Đã thử trên âm thanh tổng hợp và kiểm số đo; **chưa đánh giá bằng tai** trên bản thu giọng thật - mức khử ồn, nén là điểm khởi đầu, phải nghe và chỉnh.
- Mức LUFS theo nền tảng thay đổi và mỗi nơi một khác; yêu cầu sách nói theo từng nhà phát hành. Đối chiếu tài liệu hiện hành của nơi nhận.
- Nhạc, trích đoạn, giọng khách mời cần **quyền sử dụng** rõ ràng. Thu âm người khác cần sự đồng ý của họ; skill này không thẩm định pháp lý.
