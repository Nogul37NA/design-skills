---
name: photo-memory-video
description: Video ảnh kỷ niệm từ ảnh tĩnh (memkit.py) - bức tường ảnh thu nhỏ dần, vòng xoay theo phách, lưới 9 ô bậc thang, dải phim kèm lời hát, thẻ ảnh xếp hàng, đường hầm ảnh, thẻ bài đăng có người trồi khỏi lưới ảnh, khe nghiêng mở màn. Ra MP4 hoặc dự án CapCut nhiều lớp. Luôn dùng khi cần ghép nhiều ảnh thành video kỷ niệm, sinh nhật, đám cưới, kỷ yếu, nhìn lại năm, slideshow ảnh đẹp.
---

# Video ảnh kỷ niệm

`scripts/memkit.py` nhận một loạt ảnh và dựng cả đoạn video. Mỗi ảnh là một lớp riêng khi xuất sang CapCut.

Liên quan: `beat-sync-editing` (có clip quay, dựng cả bài theo nhạc), `video-effects` (một hiệu ứng lẻ: lật trang, khối lập phương, dải cong), `capcut-draft` (tạo dự án CapCut), `photo-puppet-animation` (làm một ảnh cử động), `sound-design`.

## Chọn kiểu

| Ý muốn nói | Lệnh | Số ảnh đẹp nhất | Nhịp |
|---|---|---|---|
| Nhiều kỷ niệm ùa về, một người đứng trước | `wall` + `--subject` | 8-12 | `--gap` 0,45 giây mỗi ảnh |
| Hồi tưởng nhanh, mơ màng | `spin` | 6-20 | hai phách mỗi ảnh, lệch nhau một phách |
| Mở đầu mạnh, giới thiệu 4-6 cảnh | `grid` | 4-6 | 15 khung hình mỗi ảnh, hoặc theo phách |
| Bài hát có lời, chậm | `reel` + `--lyrics` | 5-10 | 2 giây mỗi ảnh |
| Giới thiệu nhân vật, nhóm bạn, rồi vào nhịp nhanh | `stack` + `--pop nguoi.jpg` | 12-16 (4 thẻ, 8 ảnh nửa khung, còn lại cắt theo nhịp) | 0,47 giây mỗi nhịp (`--gap`) hoặc theo phách |
| Nhìn lại cả năm, một người đi vào giữa kỷ niệm | `tunnel` + `--subject nguoi.mov` | từ 20 (ít hơn thì ảnh lặp lại) | 1,11 vòng ảnh mỗi giây, mỗi vòng 5 ảnh lặp lại, có nhạc thì theo phách; dài `--sec` 8 giây |
| Khoe album như bài đăng mạng xã hội, người bước ra khỏi lưới ảnh | `post` + mỗi bộ ảnh một thư mục | 7 mỗi thẻ, 2-4 thẻ | 1,72 giây mỗi thẻ (`--each`), có nhạc thì tròn phách |
| Mở màn cho kiểu bất kỳ | thêm `--cover bia.jpg` | 1 ảnh bìa | khe mở xong ở giây 3 (`--open`) |

```bash
python scripts/memkit.py wall anh/*.jpg --subject nguoi.png --cover bia.jpg --sheet xem.jpg --draft
python scripts/memkit.py spin anh/*.jpg --music nhac.mp3 --out ky-niem.mp4
python scripts/memkit.py grid anh/*.jpg --bpm 120 --out mo-dau.mp4
python scripts/memkit.py reel anh/*.jpg --lyrics loi.srt --music nhac.mp3 --out reel.mp4
python scripts/memkit.py stack anh/*.jpg --size 1920x1080 --music nhac.mp3 --out the-anh.mp4
python scripts/memkit.py tunnel anh/*.jpg --subject nguoi.mov --music nhac.mp3 --size 1920x1080 --out nhin-lai-nam.mp4
python scripts/memkit.py post da-lat/ bien/ --who "Minh Anh" --say "Đi để nhớ" --say "Biển gọi" --out the.mp4
python scripts/memkit.py wall anh/*.jpg --capcut du-an --name "Kỷ niệm v1"
```

## Quy trình

1. **Xem ảnh trước.** Loại ảnh mờ, ảnh trùng. Xếp theo thời gian hoặc theo cảm xúc. Ảnh đáng xem nhất để **cuối**: `spin`, `grid`, `reel` đều dừng lại ở ảnh cuối.
2. **Chọn một kiểu chính**, thêm khe mở màn nếu cần. Không trộn quá hai kiểu trong một video.
3. **Xem nhanh** `--sheet xem.jpg --draft`. Nhìn mặt người có bị cắt không; sửa bằng `--focus` (0 giữ phần trên, 1 phần dưới).
4. **Có nhạc**: thêm `--music`, script tự dò nhịp và in BPM. Sai thì ghi `--bpm`.
5. **Dựng** `--out`, hoặc `--capcut` rồi chạy `capkit.py check`, `preview`, `build --copy` theo `capcut-draft`.
6. Mở tệp đã dựng xem lại, nói rõ phần tiếng cần người nghe.

Thông số, công thức làm tay trong CapCut: `references/recipes.md`.

## Giới hạn

- Chỉ nhận ảnh. Có clip quay thì dùng `beat-sync-editing`.
- `--subject` của `wall` cần PNG đã tách nền, chủ thể đứng yên. Của `tunnel` nhận cả clip .mov/ .webm nền trong suốt; chụp hoặc quay người từ **sau lưng**, đủ từ đầu tới chân. Tách nháp: `beat-sync-editing/scripts/beatkit.py tach`.
- `post` cần ảnh chính (`chinh.jpg`) **còn khoảng trống trên đầu**, người rõ, tay hoặc tóc vươn lên càng đẹp. Ảnh cắt sát đầu thì người nằm yên trong lưới. Đây là cả thẻ bài đăng; muốn một ảnh lẻ nhảy khỏi khung thì dùng `popout` của `video-effects`.
- Đổi ảnh trên 3 lần mỗi giây dễ gây khó chịu, script có cảnh báo. Kênh mẫu dùng 0,3 giây mỗi ảnh; bộ này mặc định 0,8.
- `wall` bản CapCut: mỗi ảnh một track, nên tối đa 12 ảnh, khoảng 15 MB mỗi ảnh.
- Trong CapCut thay được cả lớp, đổi thời điểm, sửa chữ; không sửa được đường bay của ảnh. Muốn đổi thì chạy lại lệnh.

## Soát trước khi gửi

- [ ] Không mặt ai bị cắt; ảnh dọc và ngang đều ổn.
- [ ] Không khung đen trống giữa chừng.
- [ ] Ảnh đổi đúng phách (nghe thử).
- [ ] Ảnh có người khác: người dùng được phép đăng.
