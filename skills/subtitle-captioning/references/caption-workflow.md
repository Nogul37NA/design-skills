# Quy trình, định dạng và bàn giao phụ đề

## 1. Lấy chữ

| Nguồn | Làm thế nào | Lưu ý |
|---|---|---|
| Có kịch bản/ lời thoại | Chia thành cue bằng `draft`, rồi căn giờ theo tiếng | Người nói thường **lệch** kịch bản: nghe lại, sửa chữ cho khớp tiếng |
| Gỡ băng tự động | Phần mềm dựng (Premiere, CapCut, DaVinci…), YouTube Studio, Whisper và các công cụ tương tự xuất SRT/ VTT | Chất lượng tiếng Việt phụ thuộc giọng, tạp âm, thuật ngữ. **Luôn người đọc lại toàn bộ.** Lỗi hay gặp: dấu hỏi/ ngã, tên riêng, số, tiếng Anh xen kẽ, câu không có dấu câu |
| Gỡ băng tay | Nghe từng đoạn 5-10 giây, gõ ngay vào khung cue | Chậm nhưng chắc nhất cho nội dung quan trọng (pháp lý, y tế, tài chính) |
| Dịch từ ngôn ngữ khác | Xem mục 4 | Giữ giờ gốc rồi lint lại |

**Bảng tên riêng và thuật ngữ** (làm trước khi soát): tên người (đủ dấu), thương hiệu, địa danh, chức danh, viết tắt, thuật ngữ nghề, số hiệu. Lưu thành `keep.txt` để `--keep` không ngắt giữa chừng, và để người soát tra nhanh.

**Chuyện riêng tư**: bản gỡ băng tự động qua dịch vụ trực tuyến nghĩa là **gửi âm thanh lên bên thứ ba**. Nội dung nội bộ, khách hàng, người dưới tuổi vị thành niên: kiểm tra chính sách trước khi dùng dịch vụ đám mây, hoặc dùng công cụ chạy tại máy.

## 2. Căn giờ

- Chuẩn nhất: giờ do công cụ gỡ băng xuất (cấp câu), người **chỉnh tay** ở các cue có dấu hiệu lệch (đầu câu, sau tiếng cười, nhạc).
- Chỉ có chữ: `draft` ra giờ ước lượng, mở trong phần mềm dựng/ trình phát và kéo từng cue, hoặc `retime --sync` (hai mốc) nếu cả tệp chỉ lệch tuyến tính.
- **Lệch đều toàn tệp** (cả phim sớm/ muộn cùng một lượng) → `retime --offset`.
- **Lệch tăng dần** (đầu đúng, cuối lệch) → thường do **khác fps**: `retime --fps 23.976:25` (phụ đề làm cho 23,976 fps, video chạy 25 fps) hoặc `--sync` hai mốc đo từ hai chỗ trong phim.
- Sau retime luôn **xem lại ba chỗ**: đầu, giữa, cuối.
- Khi video đã cắt/ nối lại sau khi làm phụ đề: phải dời giờ từng đoạn; dùng `retime` cho từng đoạn rồi ghép lại, hoặc làm lại từ bản cắt cuối.

## 3. Soát (QC) - tự động rồi bằng mắt và tai

1. `lint` sạch lỗi (E-). Cảnh báo (W-) đã xem từng cái và có lý do giữ.
2. `stats`: tốc độ đọc P90 trong ngưỡng; không có cue 0,2 giây.
3. **Xem hết video có tiếng** trong trình phát thật (không chỉ trong phần mềm dựng), ở **tốc độ thường**:
   - chữ khớp lời (tên, số, tiền, ngày, đơn vị);
   - cue vào/ ra không sớm/ muộn;
   - không che mặt, chữ quay sẵn, logo;
   - đọc được trên điện thoại.
4. Một người **khác** đọc lại (mắt mới bắt lỗi chính tả tốt hơn). Với nội dung công khai/ quảng cáo: người chịu trách nhiệm nội dung ký duyệt.
5. Kiểm **mọi** nơi đăng: tệp tải lên có hiển thị đúng dấu, đúng thứ tự cue.

## 4. Dịch phụ đề

- Dịch **theo cue**, giữ nguyên giờ, rồi **tái cân bằng**: rút gọn/ gộp cue để đạt tốc độ đọc đích.
- Dịch **nghĩa và giọng**, không dịch từng chữ; thành ngữ thay bằng cách nói tương đương; giữ thuật ngữ theo bảng.
- Ngôn ngữ đích **dài hơn** → cue có thể vượt tốc độ đọc/ vượt dòng: rút ý, không nhồi nhanh. Ngôn ngữ **không dùng dấu cách** (Trung, Nhật) tính theo ký tự, ngưỡng và độ dài dòng khác hẳn - đặt hồ sơ riêng bằng `--max-chars --cps`, đừng dùng `tv` mặc định.
- Từ Việt sang Anh: tên người Việt giữ **đủ dấu** nếu được (Nguyễn Văn An), tên thương hiệu giữ nguyên; thứ tự họ-tên theo quy ước của ấn phẩm.
- Chạy `lint --profile tv` (hoặc hồ sơ riêng) trên **tệp đã dịch**.
- Thêm **ngôn ngữ nguồn** trong tên tệp để khỏi nhầm.

## 5. Chọn định dạng và nơi giao

| Mục đích | Định dạng | Ghi chú |
|---|---|---|
| Tải lên YouTube, Facebook, LinkedIn... | **SRT** (UTF-8) hoặc VTT | Nền tảng thường tự áp kiểu chữ; không điều khiển được màu/ cỡ. Kiểm giới hạn tệp/ cú pháp theo hướng dẫn hiện hành của nền tảng |
| Web (`<track>` của HTML5) | **VTT** | `<track kind="subtitles" srclang="vi" label="Tiếng Việt" src="vi.vtt" default>`; phục vụ cùng tên miền hoặc có CORS |
| Kiểu chữ riêng, vị trí riêng, karaoke | **ASS** | Chỉ trình phát/ phần mềm hỗ trợ libass mới hiện đúng; đa số nền tảng **không** nhận |
| TikTok, Reels, Shorts, quảng cáo, nơi xem không bật phụ đề | **Đốt vào hình** (`burn`) | Chữ không tắt được, không đổi được: giữ bản gốc không chữ; chừa vùng an toàn |
| Chuyển cho người dựng/ kiểm | **SRT + TXT** | TXT là bản đọc thuần để soát chính tả/ làm bài đăng |
| TV, rạp, OTT | Theo **bản đặc tả giao hàng** của nơi nhận (thường STL, TTML/ IMSC, SCC…) | Không tự suy ra; hỏi đặc tả. Có thể làm chữ đúng chuẩn trong SRT rồi chuyển bằng công cụ chuyên dụng |

- **Mã hoá UTF-8**; thêm BOM (`--bom`) chỉ khi phần mềm cũ hiển thị vỡ dấu.
- **Tên tệp** có mã ngôn ngữ: `ten-phim.vi.srt`, `ten-phim.en.srt` (`vi`, `en`, `vi-VN`…). Bản SDH: `.vi.sdh.srt`; bản "chỉ phụ đề cho lời ngoại ngữ" (forced): `.vi.forced.srt`.
- **Đừng đặt phụ đề ở cả hai nơi** (đốt cứng + tệp rời cùng một ngôn ngữ) trừ khi chủ ý, người xem sẽ thấy chữ chồng.

## 6. Đốt phụ đề (burn-in)

1. Chốt **khung** (tỉ lệ, độ phân giải) và **vùng an toàn** nền tảng.
2. Chọn kiểu: `youtube` (viền), `box` (nền mờ, cảnh phức tạp), `reels` (dọc, nâng đáy), `burst` (to, giữa). Ghi đè bằng `--style`.
3. **Xem trước**: `burn video.mp4 sua.srt --preview 12.5 --out kiem.png` ở **cue dài nhất** và ở cảnh sáng nhất/ tối nhất; xem trên điện thoại.
4. Xuất: `burn video.mp4 sua.srt --out ra.mp4 --preset reels`. Mặc định H.264, CRF 18, âm thanh giữ nguyên (`-c:a copy`), pixel 4:2:0 để phát được rộng rãi.
5. **Xem bản xuất** từ đầu đến cuối (hoặc ít nhất đầu, giữa, cuối, và mọi cue dài).
6. Video có xoay (metadata rotation) hoặc tỉ lệ pixel lạ có thể làm kích thước bị đo sai: kiểm `--preview` trước.

**Phông**: Arial mặc định. Dùng phông khác: để tệp `.ttf`/`.otf` vào một thư mục và `--fontsdir thu-muc`; tên phông trong `--style` phải **trùng tên họ phông** hệ thống thấy. Kiểm phông có đủ **dấu chồng** (ệ, ữ, ặ, ổ). Giấy phép phông phải cho phép nhúng vào video thương mại.

## 7. Kiểu chữ ASS và công cụ khác

- `convert … --out x.ass --preset … --res WxH` để mở tệp trong Aegisub/ phần mềm dựng hỗ trợ ASS rồi chỉnh tay. Đặt `--res` đúng độ phân giải video, cỡ chữ tính theo chiều cao khung.
- Premiere/ DaVinci/ CapCut nhập SRT thành **lớp caption** có sẵn kiểu; mở bằng SRT rồi chỉnh kiểu ở phần mềm, bỏ qua ASS.
- Cần phụ đề **chuẩn từng từ** (karaoke thật): xuất tệp thời gian cấp từ từ công cụ gỡ băng (JSON/ VTT có thẻ giờ), sau đó dựng ASS bằng `\k` từ giờ thật - `--karaoke` của `subkit.py` chỉ ước lượng theo độ dài chữ.

## 8. Bàn giao

Gói giao gồm: tệp phụ đề từng ngôn ngữ (đặt tên có mã ngôn ngữ), bản TXT, bản đốt chữ (nếu có) **và bản gốc không chữ**, `keep.txt`/ bảng thuật ngữ, ghi chú (hồ sơ dùng, người soát, ngày). Nếu giao cho nền tảng: ghi **nền tảng đã kiểm**, ngày và tệp nào đã tải.

### Checklist trước khi giao

- [ ] `lint` không còn LỖI; cảnh báo còn lại đều có chủ ý
- [ ] Đã xem **toàn bộ** video có tiếng, ở trình phát thật
- [ ] Tên riêng, số, tiền, ngày, đơn vị đối chiếu với nguồn
- [ ] Dấu NFC, UTF-8, không dấu vỡ trên thiết bị đích
- [ ] Không che mặt/ chữ có sẵn; vùng an toàn nền tảng
- [ ] Đọc được trên điện thoại; cỡ chữ và tương phản đạt
- [ ] Mã ngôn ngữ và tên tệp đúng; bản gốc giữ riêng
- [ ] Người thứ hai đã đọc (nội dung công khai/ quảng cáo)
