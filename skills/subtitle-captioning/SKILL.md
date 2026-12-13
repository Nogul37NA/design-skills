---
name: subtitle-captioning
description: "Phụ đề và caption video tiếng Việt: SRT, VTT, ASS, đốt chữ vào video; tốc độ đọc, ngắt dòng theo nghĩa, căn lại thời gian, phụ đề cho người khiếm thính, song ngữ, caption chữ nổi từng từ kiểu Reels/ TikTok. Luôn dùng khi làm hoặc sửa phụ đề, sub, caption; khi có file SRT/ VTT/ ASS bị lệch tiếng, lệch giờ, cần dời hay căn lại thời gian thì dùng skill này trước khi tự viết script."
---

# Phụ đề và caption video

Phụ đề tốt là phụ đề **người xem không nhận ra mình đang đọc**: đủ thời gian để đọc xong, ngắt đúng chỗ để não không vấp, và không che mất hình. Ba thứ quyết định: **tốc độ đọc**, **chỗ ngắt dòng**, **độ chính xác của chữ** (nhất là tên riêng và số).

Liên quan: `video-storyboard` (kịch bản và phụ đề từ tiền kỳ), `motion-design` (chữ chuyển động, xuất MP4), `accessibility-localization` (tiếp cận, bản địa hoá chuỗi), `ux-writing` (quy ước viết tiếng Việt), `social-visual-design` (khung và vùng an toàn của ảnh dọc).

## Quy trình

1. **Hỏi** (thiếu thì giả định và nói rõ): giao ở đâu (YouTube, Facebook, TikTok/ Reels, web, TV, phòng chiếu), tỉ lệ khung, **tệp rời hay đốt vào hình**, đã có lời gỡ băng/ kịch bản chưa, ai nói (một hay nhiều người), có tiếng nước ngoài/ thuật ngữ/ tên riêng không, song ngữ không, có cần cho người khiếm thính (tiếng động, nhạc) không.
2. **Lấy chữ**: kịch bản có sẵn, hoặc gỡ băng (tự động rồi **người đọc lại**, xem `references/caption-workflow.md`). Lập bảng tên riêng, thương hiệu, thuật ngữ **trước khi** soát.
3. **Dựng cue**: có tệp thời gian thì dùng; chỉ có chữ thì `draft` ra bản nháp rồi căn giờ theo tiếng thật.
4. **Chạy** `lint` → `fix` → `lint` lại. Phần còn lại là việc của người: thiếu thời gian hiển thị thì kéo dài cue hoặc **rút chữ** (rút chữ gần như luôn tốt hơn nhét nhanh).
5. **Xem toàn bộ video có tiếng** ít nhất một lượt - script không nghe được. Đối chiếu tên riêng, số, từ đồng âm.
6. **Giao**: chọn định dạng (`references/caption-workflow.md`); đốt vào hình thì `burn --preview` xem khung trước, rồi mới xuất cả phim.

## Số liệu mặc định (đổi được bằng tham số)

| Hồ sơ | Dùng cho | Ký tự/ dòng | Dòng | Tốc độ đọc | Hiện tối thiểu | Hiện tối đa | Khe |
|---|---|---|---|---|---|---|---|
| `tv` | 16:9: YouTube, web, TV, phim | 42 | 2 | 17 ký tự/s | 0,83 s | 7 s | 80 ms |
| `social` | 9:16: Reels, TikTok, Shorts | 26 | 2 | 20 ký tự/s | 0,7 s | 5 s | 40 ms |
| `burst` | chữ nhảy 1-3 từ | 16 | 1 | 24 ký tự/s | 0,35 s | 2,5 s | 0 |

Tốc độ đọc đếm cả khoảng trắng, không đếm thẻ và dấu xuống dòng. Đây là quy ước phổ biến (kiểu Netflix/ BBC); **quy định của nền tảng/ đơn vị đặt hàng luôn thắng**. Video dạy trẻ em hoặc người lớn tuổi: hạ còn 12-14 ký tự/s.

## Luật cốt lõi (chi tiết ở `references/caption-craft.md`)

- **Tối đa 2 dòng.** Ngắt theo **cụm nghĩa**, không theo độ dài. Ưu tiên ngắt sau dấu câu và **trước** liên từ (và, nhưng, để, nếu, khi).
- **Không kết dòng bằng** từ đòi từ sau (của, và, là, để, với, những, các, một, rất, đã, sẽ, không…), **không mở dòng bằng** hư từ cuối câu (nhé, nhỉ, ạ, đấy, thôi, lắm, nữa…).
- **Không tách** từ ghép (chia | sẻ, chuyên | gia), tên riêng (Nguyễn | Văn An), số và đơn vị (5 | triệu). Máy không biết "chia sẻ" là một từ vì tiếng Việt viết cách từng âm tiết: dùng `--keep` để thêm danh sách của riêng dự án.
- **Dấu tiếng Việt phải là NFC** (một ký tự dựng sẵn). Dấu tổ hợp rời dễ vỡ dấu khi hiển thị và làm đo độ dài sai.
- **Số kiểu Việt**: 1.250.000; 3,5; 12/12; 8h30. Viết rõ khoản tiền, ngày, tên.
- Một cue hiện **đủ lâu để đọc xong và rời đi trước khi** câu kế tiếp bắt đầu; khe giữa hai cue >= 2 khung hình.
- **Không che mặt người nói và chữ có sẵn** trong hình; video dọc né vùng giao diện nền tảng ở đáy và bên phải.

## Script

```bash
py scripts/subkit.py lint assets/sample-bad.srt                       # soát theo hồ sơ tv; thêm --profile social, --json, --keep tên.txt
py scripts/subkit.py fix  assets/sample-bad.srt --out sua.srt         # chuẩn hoá, ngắt dòng, tách cue dài, giãn cue ngắn
py scripts/subkit.py stats sua.srt                                    # tốc độ đọc trung bình/ P90, cue quá nhanh
py scripts/subkit.py convert sua.srt --out sua.vtt                    # .srt .vtt .ass .txt (đọc được cả 4)
py scripts/subkit.py convert sua.srt --out sua.ass --preset reels --res 1080x1920 --karaoke
py scripts/subkit.py retime sua.srt --out lech.srt --offset -1.5      # dời cả tệp sớm 1,5 giây
py scripts/subkit.py retime sua.srt --out lech.srt --fps 23.976:25    # phụ đề làm cho 23,976 fps, video 25 fps
py scripts/subkit.py retime sua.srt --out lech.srt --sync 0:01:10=0:01:12.4 --sync 1:20:00=1:20:03   # kéo giãn qua 2 điểm
py scripts/subkit.py draft kich-ban.txt --out nhap.srt --profile social   # bản nháp từ chữ; GIỜ LÀ ƯỚC LƯỢNG
py scripts/subkit.py burn video.mp4 sua.srt --out ra.mp4 --preset reels --preview 5   # xem 1 khung PNG trước
py scripts/subkit.py burn video.mp4 sua.srt --out ra.mp4 --preset reels
```

- Mọi lệnh đọc tệp UTF-8 (có/ không BOM), UTF-16 hoặc cp1258. `lint` thoát mã 1 nếu có LỖI; `--fail-on warn` để chặn cả cảnh báo.
- `lint` ra mã: E01 giờ sai, E02 chồng cue, E03 cue rỗng, E04 quá số dòng, E05 quá nhanh (không kịp đọc), W01 dòng dài, W02 hơi nhanh, W03/ W04 hiện quá ngắn/ dài, W05 khe hẹp, W06 ngắt sai chỗ, W07 hai dòng nhưng vừa một dòng, W08 dấu không NFC, W09 khoảng trắng/ dấu câu, W10 gạch đối thoại lệch, W11 ngắt giữa cụm giữ liền, I01-I03 ghi chú (số kiểu Anh, cả cue viết hoa, trộn `…` và `...`).
- `fix` **không bịa giờ**: nó tách cue dài theo tỉ lệ chữ trong khoảng giờ gốc, chỉ giãn cue sang khe trống kế bên. Cue nói nhanh hơn khả năng đọc vẫn bị báo - người phải rút chữ hoặc dời giờ.
- Kiểu chữ `--preset`: `youtube` (viền, đáy), `box` (nền mờ), `reels` (dọc, nâng lên khỏi giao diện), `burst` (to, giữa khung). Ghi đè bằng `--style assets/style.example.json`. Phông mặc định Arial (đủ dấu Việt, có sẵn trên Windows); phông khác thì `--fontsdir` trỏ tới thư mục .ttf/.otf (libass **không** đọc .woff2).
- `--karaoke` tô sáng từng từ theo lời nhưng **mốc từng từ là ước lượng theo độ dài chữ**, không phải căn theo âm thanh. Muốn chuẩn tới từng từ phải có tệp thời gian cấp từ (từ công cụ gỡ băng) - xem `references/caption-workflow.md`.
- Ước lượng tràn ngang trong `burn` dựa trên bề rộng chữ trung bình, chỉ để cảnh báo sớm; luôn xem `--preview` ở dòng dài nhất.

## Giới hạn - nói rõ

- Script **không nghe được âm thanh**: không biết cue đúng/ sai lời, không căn giờ theo tiếng. Giờ lấy từ tệp có sẵn hoặc do người căn.
- Ngắt dòng theo nghĩa là **heuristic**: danh sách từ ghép có sẵn chỉ là phần phổ biến. Luôn đọc lại bản đã `fix`, nhất là tên riêng và thuật ngữ.
- Dịch phụ đề: giữ nguyên giờ, nhưng chữ đích dài/ ngắn khác nên **phải `lint` lại** sau khi dịch (xem `references/caption-workflow.md`).
- Quy định phát sóng TV, rạp, phụ đề cho người khiếm thính theo luật và đặc tả riêng từng nơi: đối chiếu yêu cầu bàn giao thật của nơi nhận; skill này không thay cho điều khoản đó.
- `burn` mã hoá lại video (mất một thế hệ chất lượng, mặc định CRF 18). Giữ bản gốc không chữ.
