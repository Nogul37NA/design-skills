---
name: beat-sync-editing
description: Dựng cả video theo nhịp nhạc (beatkit.py) - dò BPM, slow rồi bắt beat, nhân vật trượt vào, dãy cột nhân vật, chia đôi so chi tiết, ngả đỏ có ô âm bản, ba dải phim, lưới 4 ảnh, tua ngược, mỗi phách một hình, chữ sau lưng người. Ra MP4 hoặc dự án CapCut. Luôn dùng khi cần dựng video bắt beat, giật giật, slow bắt beat, tua ngược theo nhạc, đảo ngược slow, edit theo nhạc, montage nhiều clip theo nhạc.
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
| Dạo đầu, 4 ảnh cùng loại | `grid` | 14 cả đoạn | bốn ảnh mở từng khe thành lưới 2x2; bóng trắng ở giữa hiện rồi lên màu từng phần; phách 9 nền hoá đen trắng, chữ đóng dấu; vật thứ hai viền trắng trồi lên thế chỗ |
| Ngay sau `grid` | `dissolve` | 1 mỗi ảnh | ảnh trước nhoè hoà sang ảnh sau rồi nét lại |
| Giới thiệu nhóm, 2-8 người | `columns` | 4 mỗi người + 3 lúc kết | mỗi người một cột nền trắng có bóng đổ, bung ra từ một vạch; máy quay lia theo, chỗ nối xé vệt ngang; cuối cùng lùi ra thấy cả dãy |
| So chi tiết | `halves` | 1 mỗi ảnh + 2 lúc mở | nửa khung là ảnh chính, máy quay nhảy tới từng chi tiết có nhãn mũi tên; nửa kia mỗi phách một ảnh |
| Giữa, clip nhảy | `mono` | 5 mỗi cảnh | cả khung ngả đỏ, ô vuông âm bản xanh kèm con trỏ chuột nhảy chỗ mỗi phách, nét phấn toả |
| Ngay sau `mono`, cùng clip | `trio` | 3 mỗi cảnh | một chữ xếp ba lần, lần lượt sáng từng chữ; ảnh màu, đen trắng, màu gắt; mỗi lần rung nhoè |
| Gần cuối | `bands` | 1-2 mỗi clip + 1 lúc kết | lùi ra thành ba dải phim lặp hình, đổi clip theo phách, cuối cùng tiến vào đầy khung rồi nhoè tâm |
| Nối sang cảnh kế | `hole` | 2 | nắp tròn (mâm xe, nắp ống kính) trượt ra, cảnh sau hiện trong lỗ, giữ một nhịp rồi bật tới chui qua; `"exit": "slide"`: vòng lốp trượt đi để lộ cảnh sau |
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

Kiểu lưới bốn ảnh (xe, giày, món ăn, bốn người trong nhóm):

```json
{"music": "nhac.mp3", "size": [1080, 1920], "sections": [
  {"style": "grid", "beats": 14, "items": ["1.jpg", "2.jpg", "3.jpg", "4.jpg"], "hero": "5-tach.png", "rise": "3-tach.png", "stamp": "WASTED", "word": "effective"},
  {"style": "dissolve", "beats": 1, "items": ["3.jpg", "1.jpg", "4.jpg", "2.jpg"]},
  {"style": "hole", "beats": 2, "items": [{"src": "banh-xe.jpg", "hole": [0.52, 0.53, 0.25]}]},
  {"style": "end", "beats": 2, "items": ["5.jpg"]}]}
```

`grid`: `items` theo thứ tự trên trái, trên phải, dưới trái, dưới phải; `hero` bắt buộc, `rise`, `stamp`, `word` bỏ được. `hero`, `rise` là PNG nền trong suốt, script tự cắt sát và thu vừa. `hole`: `[x, y, r]` đo trên **khung video**, r theo bề ngang; phải có cảnh ngay sau. Cảnh sau là clip thì ghi `in` lớn hơn số giây của cảnh `hole` để nó chạy sẵn trong lỗ, tới chỗ cắt nối liền.

Kiểu dãy cột, chia đôi, và bộ ba `mono` - `trio` - `bands` (mỗi khối là một phần trong `sections`):

```json
{"style": "columns", "beats": 4, "wide": 3, "items": ["1-tach.png", "2-tach.png", "3-tach.png", "4-tach.png", "5-tach.png"]}
{"style": "halves", "beats": 1, "lead": 2, "main": "giay.jpg", "items": [
  {"src": "de-1.jpg", "at": [0.4, 0.8, 3], "word": "ĐẾ"}, "de-2.jpg", "de-3.jpg",
  {"src": "day-1.jpg", "at": [0.6, 0.3, 4], "word": "DÂY", "tag": [0.6, 0.5]}, "day-2.jpg"]}
{"style": "mono", "beats": 5, "items": ["nhay.mp4"]}
{"style": "trio", "beats": 3, "word": "BÙNG", "items": [{"src": "nhay.mp4", "in": 2}]}
{"style": "bands", "beats": 1.5, "tail": 1.5, "items": ["a.mp4", "b.mp4", "c.mp4", "d.mp4"]}
```

- `columns`: `beats` là phách mỗi người, `wide` là phách đoạn kết. Ảnh tách nền toàn thân hay nửa người đều được, script tự cắt ngang đùi. `bg` (ảnh hoặc clip), `bg_in` thay nền trăng đêm mặc định.
- `halves`: `main` phải là ảnh; `lead` là số phách ảnh chính đứng một mình lúc mở. `at` là `[x, y, phóng]`: chỗ trên ảnh chính máy quay nhảy tới, phóng 2-5; mục không ghi `at` thì giữ chỗ cũ và nhãn cũ. `tag` là chỗ đầu mũi tên trong nửa khung (0-1). Khung dọc tự chia trên dưới.
- `mono`: `"boxes": [[trái, trên, cạnh], ...]` (0-1, cạnh theo bề ngang) khi muốn tự đặt chỗ ô âm bản, ô thứ mấy đứng đúng phách thứ mấy. Không ghi thì ô chạy theo quỹ đạo của clip gốc. Ngay sau là `trio` có `word` thì chữ ló ra trước hai khung hình.
- `bands`: `tail` là phách của đoạn kết đầy khung.

`fx` theo từng mục:

| `fx` | Dùng với | Việc |
|---|---|---|
| `trang` | cảnh đầu tiên | màn đen mở ra hai bên, trắng loá rồi tan |
| `manh` | `rewind` | mảng âm bản cam nhảy ba chỗ lúc vào cảnh |
| `dentrang` | `rewind` | giữa cảnh chuyển đen trắng, chớp trắng, về màu |
| `phong`, `lat`, `rung`, `mat`, `nhip` | `neg` | chọn chiêu cho cảnh; bỏ trống thì lần lượt theo thứ tự này |
| `roi` | mọi kiểu trừ `grid`; cảnh sau có `subject` | vật của cảnh sau rơi nghiêng từ trên xuống 0,15 giây cuối rồi cắt sang |
| `bat` | như trên | vật của cảnh sau bật ra giữa khung, biến mất, rồi cảnh sau sáng dần từ đen |
| `song` | `end` | 0,3 giây cuối cả khung lượn sóng rồi tắt |
| `loe` | `end` | loé trắng rồi co thành vệt sáng ngang |

Cảnh `neg` và `dentrang` chớp nhanh: người nhạy cảm ánh sáng có thể khó chịu, ghi cảnh báo khi đăng.

Khoá chung: `music_in` (giây bắt đầu trong bài), `bpm` + `offset` (khi dò sai), `size`, `fps`. Mỗi mục: `src`, `in`, `subject`, `focus`, `word` (chữ to giữa cảnh), `fx`. Cách dùng từng kiểu và cách làm tay: `references/patterns.md`.

## Trong CapCut sửa được gì

- `hold`, `end`, `slide`: là **tệp gốc**, đổi đoạn, chỉnh màu, thay clip được.
- `slow`, `ramp`, `rewind`, `neg`, `hit`, `swing`, `grid`, `dissolve`, `hole`, `columns`, `halves`, `mono`, `trio`, `bands` và cảnh có `fx`: là clip dựng sẵn vì CapCut chưa nhận đường cong tốc độ từ ngoài. Thay bằng *Thay thế* thì mất rung và kéo giật.
- Chữ là chữ CapCut. Nhân vật trượt là lớp `.mov` riêng.

## Giới hạn

- Dò nhịp tin được với nhạc có trống rõ và BPM đều. Nhạc sống, đổi nhịp giữa bài: ghi `bpm`, `offset` và cắt thành nhiều video.
- Nhạc trên 180 BPM: dùng `hit` với `beats` 2 (đổi hình không quá 3 lần mỗi giây).
- `slide`, `swing`: ảnh tách nền phải cùng khung với ảnh gốc (cùng cỡ, cùng vị trí người), không thì người bị đôi. Người nên đứng giữa để che 2-3 chữ cái; chữ 5-8 chữ cái là đẹp. Mặt cận kín khung thì che hết chữ: để trống `word` ở mục đó.
- `grid`: mốc bên trong chia đều theo số phách của phần (28 nửa phách), nên để 14 phách ở 85-110 BPM; nhạc nhanh hơn để 20-28. Chữ đóng dấu dùng Impact; chữ có dấu mà Impact thiếu (ế, ộ, ư, ơ...) thì tự đổi sang Segoe UI đậm.
- `hole`: chỉ lỗ tròn, nhìn thẳng. Bánh xe chụp chéo thành hình bầu dục thì sẽ lộ mép. Lỗ đo đúng mép trong của lốp, vì phần trong lỗ chính là cái nắp trượt đi.
- `columns`: người đứng thẳng, tay gần thân là đẹp; dang tay rộng thì tay đè sang cột bên. Khung dọc quá 3 người thì đoạn kết lia ngược từ người cuối về người đầu, không thấy hết cả dãy một lúc.
- `halves`: ảnh chính nên từ 2000 điểm ảnh trở lên, vì phóng 4 lần là thấy mờ. Nhãn 2-8 chữ cái.
- `trio`: chữ 3-6 chữ cái; dài hơn thì tự thu nhỏ, khung ngang nhìn rất bé.
- `mono`, `trio` đổi màu cả khung theo phách: nhạc trên 180 BPM thì tăng `beats` của `trio`, và ghi cảnh báo nhấp nháy khi đăng.
- `roi`: `subject` phải cùng khung với ảnh của cảnh sau, không thì rơi lệch chỗ; `bat` nhận ảnh tách nền cỡ nào cũng được.
- Không tự tách người khỏi video.
- Claude không nghe được nhạc: luôn nhờ người dùng nghe lại bản cuối.

## Soát trước khi gửi

- [ ] Chỗ bùng của nhạc trùng cảnh `hold` đầu tiên.
- [ ] Nhân vật trượt vào khớp vị trí với khung đầu cảnh sau, không giật.
- [ ] Không clip nào đứng hình ở cuối (script có cảnh báo).
- [ ] Nhạc được phép dùng trên kênh sẽ đăng.
