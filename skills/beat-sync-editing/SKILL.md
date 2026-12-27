---
name: beat-sync-editing
description: Dựng cả video theo nhịp nhạc (beatkit.py) - dò BPM và chỗ nhạc bùng, slow rồi bắt beat, nhân vật tách nền trượt vào, kéo giật, tua tới tua ngược theo phách, cảnh âm bản, mỗi phách một hình, chữ sau lưng người. Ra MP4 hoặc dự án CapCut giữ clip gốc. Luôn dùng khi cần dựng video bắt beat, giật giật, slow bắt beat, tua ngược theo nhạc, đảo ngược slow, edit theo nhạc, montage nhiều clip theo nhạc.
---

# Dựng video theo nhịp nhạc

Cả video được mô tả bằng **số phách**, không phải giây. Đổi nhạc thì chỉ đổi tệp nhạc rồi dựng lại.

Liên quan: `video-effects` (`beatcut`, `speedramp`: một đoạn lẻ ra MP4), `photo-memory-video` (chỉ có ảnh, kiểu kỷ niệm), `sound-design` (chọn và cắt nhạc), `capcut-draft`, `color-grading`.

## Cấu trúc đã chạy tốt

| Đoạn nhạc | `style` | Số phách | Việc |
|---|---|---|---|
| Dạo đầu | `slow` | 8 | một clip chạy nửa tốc độ, phóng nhẹ, tạo chờ đợi |
| Nhạc bùng | `hold` | 3-5 mỗi cảnh | nhân vật cảnh sau trượt vào trước chỗ cắt 0,33 giây, đổi bên trái phải |
| Giữa | `ramp` | 2 mỗi cảnh | clip nhanh trước chậm sau, khung co rồi giãn |
| Giữa, nhân vật | `rewind` | 2 mỗi cảnh | tua tới nhanh rồi gần đứng yên, tua ngược về; vụt nhoè và tối hẳn đúng chỗ nối; `"word"`: một chữ to mỗi cảnh |
| Giữa, sân khấu | `neg` | 1-2 mỗi cảnh, 0,6-0,8 giây | âm bản, lật đen trắng, rung ngang; năm chiêu tự thay phiên |
| Dạo hoặc giữa, ảnh chân dung | `slide` | 1 mỗi cảnh, 0,4-0,6 giây | chữ to và nhân vật cảnh sau trượt vào ảnh đang chiếu, chữ kẹp giữa hai người; vào từ dưới, phải, trái thay phiên |
| Ngay sau `slide` | `swing` | 1 mỗi cảnh | ảnh giật nhoè dọc rồi nét lại, chữ to sau lưng nhân vật nghiêng 20 độ rồi về thẳng, đổi chiều mỗi cảnh |
| Cao trào | `hit` | 1 mỗi hình | phóng vào rồi dừng, rung ngắn; 4-12 hình |
| Kết | `end` | 4 | một cảnh đứng yên, có chữ |

Sau đoạn `hit` luôn có `hold` hoặc `end`: mắt cần nghỉ.

## Quy trình

1. `python scripts/beatkit.py nhip nhac.mp3`: BPM, phách đầu, chỗ nhạc bùng. Đặt `slow` sao cho hết đúng chỗ bùng.
2. Viết `spec.json` theo `assets/spec.example.json`. Cảnh mạnh nhất vào phách bùng đầu tiên.
3. Cảnh `hold` có người: cần PNG tách nền **của đúng khung đầu cảnh đó**, ghi vào `subject`. Tách nháp: `beatkit.py tach anh.jpg --out anh-tach.png --box trái,trên,phải,dưới`. Tóc rối, nền rối thì tách trong CapCut hoặc Canva.
4. `beatkit.py ke-hoach spec.json`: đọc bảng cắt, xem clip có đủ dài không.
5. `beatkit.py dung spec.json --sheet xem.jpg --draft`, xem rồi mới `--out video.mp4`.
6. Giao CapCut: `--capcut thu-muc --name "Tên"`, rồi `capkit.py check`, `preview`, `build --copy`.

```json
{"music": "nhac.mp3", "sections": [
  {"style": "slow", "beats": 8, "speed": 0.5, "items": ["bien.mp4"]},
  {"style": "hold", "beats": 4, "items": [{"src": "a.mp4", "in": 2.5}, {"src": "b.mp4", "subject": "b-tach.png"}]},
  {"style": "hit", "beats": 1, "items": ["1.jpg", "2.jpg", "3.jpg", "4.jpg"]}],
 "texts": [{"text": "Đà Lạt 2026", "section": 1, "y": 0.2, "size": 16}]}
```

Kiểu chữ sau lưng nhân vật, chỉ cần ảnh chân dung và bản tách nền của từng ảnh:

```json
{"music": "nhac.mp3", "size": [1920, 1080], "sections": [
  {"style": "slide", "beats": 1, "word": "Fashion", "items": [{"src": "1.jpg", "subject": "1-tach.png"}, {"src": "2.jpg", "subject": "2-tach.png"}, {"src": "3.jpg", "subject": "3-tach.png"}]},
  {"style": "swing", "beats": 1, "word": "Fashion", "items": [{"src": "4.jpg", "subject": "4-tach.png"}, {"src": "5.jpg", "subject": "5-tach.png"}]}]}
```

`word` ghi cho cả phần hoặc từng mục; cấp ngoài cùng có `word_font` đổi phông, `word_y` độ cao chữ (mặc định 0.49, khung dọc 0.2 ngang đầu người vì thân che hết chữ); `"dust": false` trong phần `swing` bỏ vết xước phim.

`fx` theo từng mục:

| `fx` | Dùng với | Việc |
|---|---|---|
| `trang` | cảnh đầu tiên | màn đen mở ra hai bên, trắng loá rồi tan |
| `manh` | `rewind` | mảng âm bản cam nhảy ba chỗ lúc vào cảnh |
| `dentrang` | `rewind` | giữa cảnh chuyển đen trắng, chớp trắng, về màu |
| `phong`, `lat`, `rung`, `mat`, `nhip` | `neg` | chọn chiêu cho cảnh; bỏ trống thì lần lượt theo thứ tự này |
| `loe` | `end` | loé trắng rồi co thành vệt sáng ngang |

Cảnh `neg` và `dentrang` chớp nhanh: người nhạy cảm ánh sáng có thể khó chịu, ghi cảnh báo khi đăng.

Khoá chung: `music_in` (giây bắt đầu trong bài), `bpm` + `offset` (khi dò sai), `size`, `fps`. Mỗi mục: `src`, `in`, `subject`, `focus`, `word` (chữ to giữa cảnh), `fx`. Cách dùng từng kiểu và cách làm tay: `references/patterns.md`.

## Trong CapCut sửa được gì

- `hold`, `end`, `slide`: là **tệp gốc**, đổi đoạn, chỉnh màu, thay clip được.
- `slow`, `ramp`, `rewind`, `neg`, `hit`, `swing` và cảnh có `fx`: là clip dựng sẵn vì CapCut chưa nhận đường cong tốc độ từ ngoài. Thay bằng *Thay thế* thì mất rung và kéo giật.
- Chữ là chữ CapCut. Nhân vật trượt là lớp `.mov` riêng.

## Giới hạn

- Dò nhịp tin được với nhạc có trống rõ và BPM đều. Nhạc sống, đổi nhịp giữa bài: ghi `bpm`, `offset` và cắt thành nhiều video.
- Nhạc trên 180 BPM: dùng `hit` với `beats` 2 (đổi hình không quá 3 lần mỗi giây).
- `slide`, `swing`: ảnh tách nền phải cùng khung với ảnh gốc (cùng cỡ, cùng vị trí người), không thì người bị đôi. Người nên đứng giữa để che 2-3 chữ cái; chữ 5-8 chữ cái là đẹp. Mặt cận kín khung thì che hết chữ: để trống `word` ở mục đó.
- Không tự tách người khỏi video.
- Claude không nghe được nhạc: luôn nhờ người dùng nghe lại bản cuối.

## Soát trước khi gửi

- [ ] Chỗ bùng của nhạc trùng cảnh `hold` đầu tiên.
- [ ] Nhân vật trượt vào khớp vị trí với khung đầu cảnh sau, không giật.
- [ ] Không clip nào đứng hình ở cuối (script có cảnh báo).
- [ ] Nhạc được phép dùng trên kênh sẽ đăng.
