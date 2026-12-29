---
name: lyrics-video
description: Video lời bài hát từ ảnh/ clip và tệp lời .srt/ .lrc (lyrickit.py) - đĩa than có ảnh tròn xoay, thẻ ảnh có trình phát nhạc, lời nghiêng 3D sau lưng nhân vật, đĩa CD mở màn, một từ lặp xếp chồng theo nhịp trên nền ô bàn cờ, karaoke tô màu từng chữ. Ra MP4 hoặc dự án CapCut. Luôn dùng khi cần video lyrics, video lời nhạc, karaoke, trình phát nhạc, đĩa nhạc xoay, trend chữ lặp nền ca rô.
---

# Video lời bài hát

`scripts/lyrickit.py` dựng cả video từ một ảnh, một bài hát và tệp lời có mốc giờ.

Liên quan: `subtitle-captioning` (làm và căn giờ tệp `.srt`), `sound-design` (cắt nhạc, bản quyền), `photo-memory-video` (nhiều ảnh trôi kèm lời: `memkit.py reel`), `video-effects` (`fxkit.py player`, `wave`: đoạn lẻ, sóng nhạc), `capcut-draft` (đưa vào CapCut).

## Chọn bố cục

| Ảnh | Lệnh | Trông như | Khung gốc |
|---|---|---|---|
| Chân dung sáng, nền thoáng | `disc` | nền trắng, ảnh tan từ phải sang, dải xám ngang, đĩa than có ảnh tròn xoay, cụm chữ lớn, trình phát đen, lời nhỏ dưới phải | 1440x1080 |
| Ảnh tối, có không khí | `card` | nền là ảnh làm tối đung đưa nhẹ, thẻ bo góc, ảnh tròn trượt ra sau thẻ rồi xoay, đốm sáng, lời hiện dần có đốm sáng, vạch thời gian lớn ở đáy | 1920x1080 |
| Người đứng lệch phải, nền tối | `scroll` | cột lời nghiêng 3D nằm sau lưng nhân vật, câu đang hát to và tô màu | 1080x1440 |
| Chân dung bất kỳ, muốn có màn mở ấn tượng | `cd` | đĩa CD bay lên trên nền đen, xoay qua lại giữa hai chữ, loé trắng ở giây 2,1 rồi hiện trang nhạc: tên bài chuyển màu xanh, cột lời nhỏ, đĩa than có ảnh xoay, trình phát, ảnh lớn bên phải | 1920x1080 |
| Nhân vật tách nền, đoạn nhạc lặp một từ | `caro` | câu dẫn giữa nền hồng tím, rồi ô bàn cờ trôi chéo; mỗi lần từ vang lên: thêm một hàng chữ trượt xuống, nhân vật và bóng mờ của họ nhích lên, nhãn dán góc trái giật nhoè | 1920x1080 |

Bố cục đo theo khung hình của clip gốc. Bỏ trống `--size` là đúng khung gốc; đăng TikTok kín màn hình thì `--size 1080x1920`, script tự xếp lại.

```bash
python scripts/lyrickit.py disc anh.jpg --lyrics loi.srt --music nhac.mp3 --title "Tên bài" --artist "Ca sĩ" --note "dòng nhỏ 1|dòng nhỏ 2" --sheet xem.jpg --draft
python scripts/lyrickit.py card anh.jpg --lyrics loi.lrc --music nhac.mp3 --music-in 42 --dur 30 --title "Tên bài" --out video.mp4
python scripts/lyrickit.py card anh.jpg --lyrics loi.lrc --music nhac.mp3 --karaoke --out karaoke.mp4
python scripts/lyrickit.py scroll anh.jpg --lyrics loi.srt --music nhac.mp3 --title "Tên bài" --out video.mp4
python scripts/lyrickit.py cd anh.jpg --lyrics loi.srt --music nhac.mp3 --title "Tên bài" --artist "Ca sĩ" --words "NHỚ|QUÊN" --out video.mp4
python scripts/lyrickit.py caro nguoi1.png --people nguoi2.png --sticker dan1.png,dan2.png --lyrics loi.srt --music nhac.mp3 --out video.mp4
python scripts/lyrickit.py disc anh.jpg --lyrics loi.srt --music nhac.mp3 --capcut du-an --name "Tên dự án"
```

Khoá khác: `--cover` ảnh trên đĩa và thẻ, `--accent` màu chữ đang hát, `--focus 0..1` giữ phần trên hay dưới ảnh, `--shift` dời ảnh sang phải, `--turn` giây mỗi vòng, `--dim` độ sáng nền, `--words` hai chữ giữa đĩa và `--no-opening` bỏ màn mở cho `cd`, `--rain 110` thêm mưa cho `card`, `--no-cut` để lời nằm trước ảnh.

`caro` đọc tệp lời thế này: dòng `lắc lư x6` là chồng sáu hàng, sáu lần gõ chia theo nhịp clip gốc trong khoảng giờ của dòng đó; muốn trúng từng tiếng thì ghi mỗi tiếng một dòng, cùng một từ, script tự gộp. Dòng thường là câu dẫn giữa màn. Mỗi chồng chữ dùng một nhân vật và một nhãn dán theo thứ tự đưa vào; không có `--sticker` thì lấy phần đầu nhân vật. Đổi màu: `--check "#B61DA0,#F9F9F9"`, `--bg sáng,vừa,đậm`; cỡ người: `--figure`.

## Quy trình

1. **Lời: lấy từ người dùng hoặc tệp họ đưa.** Không chép lời bài hát từ trí nhớ, không tự thêm câu. Chưa có mốc giờ thì làm `.srt` bằng `subtitle-captioning` rồi nghe lại để căn.
2. **Chọn đoạn 15-40 giây**, thường là điệp khúc. Mốc giờ trong tệp lời giữ theo bài gốc; đặt `--music-in` là giây bắt đầu, script tự trừ.
3. Chọn ảnh đúng bố cục: `disc` cần mặt người nằm nửa phải sau khi dời, `scroll` cần chỗ trống bên trái đầu nhân vật.
4. `--sheet --draft`, xem: chữ có đè mặt người không, câu dài có vỡ dòng xấu không.
5. Xuất. Muốn sửa lời trong CapCut: `disc` sửa được sẵn, `card` thêm `--plain`; cần chữ đổi màu theo tiếng hát thì `--karaoke`.
6. Mở lại nghe từ đầu đến cuối: câu hiện sớm 0,1 giây thì tự nhiên, hiện trễ thì thấy sai ngay.

Định dạng tệp lời, số đo bố cục, cách làm tay trong CapCut: `references/bo-cuc.md`.

## Giới hạn

- `cd`: lời là cột chữ nhỏ, hợp màn ngang; xem trên điện thoại khung dọc khó đọc hết, cần lời to thì dùng `card`. Hai chữ giữa đĩa nên dưới 6 chữ cái. Màn mở có loé trắng cả khung. Nhạc và lời vẫn chạy từ giây 0, nên chọn đoạn nhạc có dạo đầu ít nhất 2 giây.
- Lời trong `scroll`, `cd`, `caro`, `card` mặc định và `--karaoke` là hình, muốn sửa thì chạy lại lệnh. `disc` và `card --plain` để lời là chữ CapCut.
- `caro`: từ lặp ngắn một hai chữ; quá sáu lần thì xoá màn xếp lại từ trên. Ảnh thường được tách bằng `rembg`, nhưng PNG đã tách nền, cao từ 1000 px, thấy rõ mặt và vai cho mép sạch hơn. Nhân vật phim, truyện có bản quyền: chỉ dùng thử, đăng quảng cáo dễ bị khiếu nại.
- `scroll` tách nhân vật bằng `rembg` và skill `subject-text-video`; một phần lời bị người che là chủ ý của bố cục, script báo khi che quá nhiều.
- Câu quá 3 dòng (`card`: 2) tự thu nhỏ, thấp nhất 60%; máy báo "quá dài" thì tách câu trong tệp lời. Câu đè giờ câu sau tự tắt sớm.
- Không có mốc từng chữ thì `--karaoke` chia đều thời gian câu cho số chữ; tiếng ngân dài sẽ lệch. Muốn đúng thì dùng `.lrc` có mốc từng chữ.
- Bản `--capcut` nặng khoảng 4-13 MB mỗi giây: chỉ dùng cho đoạn ngắn; cả bài thì xuất MP4.
- Nhạc: chỉ dùng bài có quyền dùng. Đăng TikTok/ Reels thì nên gắn âm thanh từ thư viện của nền tảng.

## Soát trước khi gửi

- [ ] Lời khớp bản người dùng đưa từng chữ, đủ dấu; tên bài, ca sĩ đúng.
- [ ] Câu nào cũng hiện ít nhất 0,7 giây (script cảnh báo nếu ngắn hơn).
- [ ] Chữ không đè mặt; đọc được trên điện thoại.
- [ ] Đã nghe hết video, lời khớp tiếng hát.
- [ ] Đã báo người dùng tình trạng bản quyền nhạc.
