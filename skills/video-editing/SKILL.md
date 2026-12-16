---
name: video-editing
description: "Dựng và hậu kỳ video từ tư liệu quay tới tệp giao: video nói trước máy, phỏng vấn, vlog, video doanh nghiệp; cắt khoảng lặng, B-roll, J-cut/ L-cut, nhịp dựng, đổi tỉ lệ khung, xuất cho YouTube/ TikTok. Luôn dùng khi dựng, cắt ghép, xuất video (CapCut, Premiere, DaVinci, ffmpeg); khi có tệp video cần cắt ngắn, chọn đoạn hay, hoặc chỉ hỏi thông số xuất thì dùng skill này trước khi tự viết script."
---

# Dựng và hậu kỳ video

Dựng phim là **chọn và sắp xếp**: bỏ đi mọi thứ không phục vụ câu chuyện, rồi đặt phần còn lại theo thứ tự và nhịp khiến người xem muốn xem tiếp. Thứ tự làm việc: **câu chuyện → nhịp → tiếng → hình → kỹ thuật giao**. Hiệu ứng đứng cuối.

Liên quan: `video-storyboard` (tiền kỳ: kịch bản, shot list), `subtitle-captioning` (phụ đề, đốt chữ), `motion-design` (chữ và đồ hoạ chuyển động), `photo-art-direction` (ánh sáng, khung hình), `social-visual-design` (ảnh bìa, vùng an toàn).

## Quy trình

1. **Hỏi** (thiếu thì giả định và nói rõ). Tạo khung dự án bằng `init`, ghi vào `brief.md`, chốt **mood** bằng một từ và một video mẫu (`references/mood-recipes.md`): video để làm gì và cho ai, đăng ở đâu (tỉ lệ khung, độ dài), **một thông điệp và một lời kêu gọi**, tư liệu có gì (số máy, có tiếng rời không, fps, độ phân giải), có kịch bản/ gỡ băng chưa, nhạc và quyền dùng, logo/ phông/ màu thương hiệu, số vòng duyệt, hạn giao.
2. **Nhận tư liệu**: sao lưu 2 nơi trước khi làm; `probe` từng loại tệp - xử lý **VFR**, HDR, xoay, mono ngay từ đầu (xem `references/post-delivery.md`).
3. **Xem và ghi**: xem hết tư liệu, đánh dấu đoạn dùng được; với video có lời thì gỡ băng và **dựng trên giấy** (`paper`).
4. **Bản thô**: chỉ lo **cấu trúc và nội dung** - đúng ý, đúng thứ tự, chưa cần mượt. `silence` + `assemble` cho video nói trước máy.
5. **Bản tinh**: nhịp, kiểu cắt, B-roll che điểm cắt, J/L-cut, nhạc. Kiểm bằng `scenes --mood`. Xem `references/editing-craft.md` và `references/mood-recipes.md`.
6. **Khoá hình** (không đổi độ dài nữa) → tiếng (dọn, trộn, `loudness`) → màu → chữ/ đồ hoạ → phụ đề.
7. **Duyệt**: `export --preset review` (nhẹ, có mã giờ) gửi khách; gom ghi chú **theo mã giờ**, một người tổng hợp, sửa theo vòng.
8. **Giao**: `export` theo nơi đăng → `check` → **xem hết tệp đã xuất** → giao kèm bản master và ghi chú.

**Cổng bắt buộc** (`references/cong-soat.md`): video giao cho khách thì tạo `job.md`, qua `soat.py truoc` mới dựng bản đầy đủ, qua `soat.py gui` mới gửi. Phiên dựng không tự chấm bài mình: giao `soat.py phieu` cho một agent mới.

Làm trong phần mềm: `references/capcut-davinci.md` (chọn CapCut hay DaVinci, thao tác, phím tắt, cây node màu, xuất, nối với script). Giao gấp: `references/fast-turnaround.md` (bộ đồ nghề dựng sẵn, khung thời gian, bước không được bỏ).

## Nguyên tắc cốt lõi

- **Cắt khi có lý do**: thông tin mới, cảm xúc đổi, hành động chuyển, hoặc người xem đã hiểu. Không cắt cho "đỡ chán" nếu cảnh đang làm tốt việc.
- **Mở bằng thứ hay nhất.** 3 giây đầu (mạng xã hội) hoặc 15 giây đầu (YouTube) quyết định giữ người xem: kết quả, câu hỏi, hình lạ - rồi mới giới thiệu.
- **Tiếng dẫn hình.** Người xem tha hình xấu, không tha tiếng tệ. Dựng theo lời trước, phủ hình sau; cho tiếng cảnh sau vào sớm (J-cut) để cắt mượt.
- **Mỗi cảnh một việc.** Nếu bỏ một cảnh mà không ai thấy thiếu thì bỏ.
- **Jump cut che bằng**: B-roll, đổi cỡ cảnh (phóng 110-120%), góc máy thứ hai, hoặc để lộ có chủ ý (vlog).
- **Nhịp có thở**: nhanh liên tục cũng mệt như chậm liên tục. Sau đoạn dồn dập cho một cảnh dài hơn.
- **Một kiểu chuyển cảnh** cho cả phim (thường là cắt thẳng); mờ chồng/ mờ đen dùng khi **thời gian hay không gian đổi**, không dùng để trang trí.
- **Khoá hình rồi mới làm tiếng, màu, đồ hoạ** - sửa độ dài sau khi trộn tiếng là làm lại từ đầu.
- **Một mood, giữ đến cuối.** Nhịp, chuyển cảnh, chữ, hiệu ứng tiếng, nhạc và màu phải cùng kéo về một cảm giác; chuyển mood tối đa một lần, ở chỗ nhạc đổi đoạn.
- **Nhanh nhờ chốt sớm, không nhờ bỏ bước.** Duyệt cấu trúc bằng bản thô trước khi làm chữ và màu; soát chữ, âm lượng, xem hết tệp thì không bỏ dù gấp.
- **Luôn giữ bản master không chữ, không logo**, và tệp dự án, để xuất lại phiên bản khác.

## Script

```bash
py scripts/videdit.py probe clip.mp4                                  # thông số + cảnh báo VFR/ HDR/ xoay/ mono
py scripts/videdit.py silence clip.mp4 --out cut.json                 # bỏ khoảng lặng; chỉnh --noise -35 --min 0.5 --pad 0.12
py scripts/videdit.py paper loi.srt                                   # liệt kê câu có số thứ tự
py scripts/videdit.py paper loi.srt --src clip.mp4 --keep 12-18,3-5,40 --out cut.json   # thứ tự ghi = thứ tự dựng
py scripts/videdit.py assemble cut.json --out tho.mp4 --edl tho.edl   # dựng danh sách cắt, fade âm 8 ms ở điểm cắt
py scripts/videdit.py edl cut.json --out cut.edl                      # CMX3600 để mở trong phần mềm dựng
py scripts/videdit.py init du-an-khach-a --mood hype --ratio 9:16     # thư mục 00_brief … 06_export + brief.md
py scripts/videdit.py mood                                            # 8 mood; `mood luxury` in công thức + lệnh LUT/ SFX
py scripts/videdit.py scenes tinh.mp4 --genre short                   # số cảnh, độ dài cảnh trung bình, cảnh quá dài
py scripts/videdit.py scenes tinh.mp4 --mood hype                     # so nhịp với mood, gợi ý chỉnh
py scripts/videdit.py loudness tinh.mp4 --target -14 --out tinh-am.mp4   # đo; có --out thì chuẩn hoá 2 lượt
py scripts/videdit.py export tinh.mp4 --preset vertical --fit blur --loudnorm --out reels.mp4
py scripts/videdit.py export tinh.mp4 --preset review --label "DUYET v2" --out duyet-v2.mp4
py scripts/videdit.py check reels.mp4 --preset vertical               # soát tệp giao; mã thoát 1 nếu có LỖI
```

### Soát job: `job.md` + `soat.py`

```bash
python scripts/soat.py moi THU_MUC --ten "Tên job"     # tạo job.md từ mẫu: điều phải chốt, thông số, việc chờ khách
python scripts/soat.py truoc job.md                    # trước khi dựng: ô chưa chốt, tệp tải dở, thiếu clip, font thiếu dấu
python scripts/soat.py sau job.md video.mp4            # trước khi gửi: khung, độ dài, khung đen, chớp hình, âm lượng, tiếng lệch hình, chữ đọc kịp + một bảng ảnh
python scripts/soat.py phieu job.md video.mp4          # lời giao cho người soát độc lập; có báo cáo rồi thì chạy `ghi`
python scripts/soat.py gui job.md video.mp4            # cổng gửi: máy đạt + không lỗi nặng + người dùng đã nghe, đúng tệp này
```

In tối đa 20 dòng, mã thoát 1 khi còn LỖI. Dòng CHƯA là điều script không kết luận được: phải xem hoặc nghe. Muốn đo tiếng khớp hình thì xuất riêng một WAV chỉ có tiếng động rồi khai ở `tieng-dong`.

### Danh sách cắt `cut.json` (xem `assets/cutlist.example.json`)
```json
{"title": "Ten ban dung", "fps": 25,
 "clips": [{"src": "A001.mp4", "in": 12.4, "out": 18.92, "note": "hook"},
           {"src": "broll/tay.mp4", "in": "0:00:03.5", "out": "0:00:06"}]}
```
`src` tương đối theo thư mục chứa tệp JSON; `in`/`out` là giây hoặc `h:mm:ss.mmm`. Nhiều nguồn khác cỡ được đưa về cỡ và fps của nguồn đầu (hoặc `--res`, `--fps`), giữ tỉ lệ, thêm viền nếu lệch.

### Preset xuất

| Preset | Khung | fps tối đa | Hình | Tiếng | LUFS đích |
|---|---|---|---|---|---|
| `youtube` | 1920x1080 | 60 | H.264 CRF 17 | AAC 256k | -14 |
| `youtube-4k` | 3840x2160 | 60 | H.264 CRF 16 | AAC 256k | -14 |
| `vertical` | 1080x1920 | 30 | H.264 CRF 20 | AAC 192k | -14 |
| `square` / `feed45` | 1080x1080 / 1080x1350 | 30 | H.264 CRF 20 | AAC 192k | -14 |
| `web` | 1280x720 | 30 | H.264 CRF 23 | AAC 128k | -16 |
| `review` | 960x540 | 30 | H.264 CRF 28 + mã giờ | AAC 96k | - |
| `master` | như nguồn | - | ProRes 422 HQ (.mov) | PCM 24 bit | - |

Mọi preset H.264: yuv420p, gắn nhãn màu BT.709, `faststart`, 48 kHz stereo. Khung nguồn khác tỉ lệ: `--fit crop` (cắt, chỉnh tâm bằng `--focus`/ `--focus-y`), `pad` (viền đen), `blur` (nền mờ từ chính hình).

## Giới hạn - nói rõ

- Script **không xem và không nghe được nội dung**: không biết cảnh nào hay, lời nào đúng. Nó làm phần cơ học (cắt lặng, dựng danh sách, đo, xuất, soát); quyết định dựng là của người.
- `silence` cắt theo **mức âm**, không theo nghĩa: có thể cắt mất hơi thở, khoảng dừng có chủ ý, hoặc giữ tiếng ồn. Luôn xem lại danh sách cắt/ bản dựng; phòng ồn thì nâng `--noise` (ví dụ -28).
- `scenes` dò theo thay đổi hình giữa hai khung: sót chuyển cảnh mờ, tính thừa khi chớp sáng/ lia nhanh. Khoảng độ dài cảnh theo thể loại là **mốc tham khảo**.
- `export --fit crop` cắt **tâm cố định** cho cả phim, không bám theo người. Cảnh có người di chuyển phải đổi khung từng cảnh trong phần mềm dựng.
- EDL đã kiểm cú pháp CMX3600 nhưng **chưa thử nhập vào từng phần mềm dựng**; fps lẻ (23,976/ 29,97) dùng mã giờ không rớt khung - kiểm vài điểm cắt sau khi nhập.
- Công thức mood và khoảng độ dài cảnh là **điểm xuất phát**, không thay được mắt người dựng; `scenes --mood` chỉ đo nhịp, không biết hình có đúng cảm giác không.
- Tên menu, phím tắt và tính năng của CapCut/ DaVinci **đổi theo phiên bản** và theo bản miễn phí/ trả phí: kiểm bảng phím tắt của bản đang dùng trước khi hứa với khách.
- Không tone-map HDR, không khử xen kẽ, không sửa màu. Thông số nền tảng (độ dài tối đa, bitrate, LUFS) thay đổi theo thời gian: **đối chiếu hướng dẫn hiện hành** nơi đăng; mức -14 LUFS là mức thường dùng cho video trực tuyến, phát sóng TV theo chuẩn riêng (ví dụ EBU R128: -23 LUFS).
- Nhạc, phông chữ, tư liệu của bên thứ ba cần **giấy phép đúng mục đích** (thương mại, quảng cáo, nền tảng). Skill này không thẩm định pháp lý.
