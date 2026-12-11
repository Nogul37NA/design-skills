# Dựng theo mood: công thức cho từng cảm giác

"Gu dựng" thực ra là chọn đúng **bộ thông số** cho cảm giác cần tạo, rồi giữ bộ đó nhất quán từ đầu đến cuối. Bộ thông số gồm: độ dài cảnh, kiểu cắt, chuyển cảnh, tốc độ, chữ, hiệu ứng tiếng, nhạc và màu. Video bị "lạc mood" khi các thông số này kéo về nhiều hướng khác nhau. Ví dụ hay gặp: nhạc sang trọng đi với chuyển cảnh glitch, hoặc màu ấm áp đi với cắt dồn dập.

**Cách dùng:** chốt mood với khách bằng **một từ và một video mẫu** trước khi dựng → lấy công thức bên dưới → dựng xong đo nhịp bằng `videdit.py scenes tinh.mp4 --mood <tên>` → so với bảng.

Mỗi video chọn **một mood chính**. Có thể chuyển sang mood thứ hai **đúng một lần**, có lý do, ví dụ "vấn đề" dựng theo mood hồi hộp rồi "giải pháp" chuyển sang năng động. Đặt điểm chuyển ở chỗ nhạc đổi đoạn.

## Bảng tổng hợp

| Mood (`--mood`) | Độ dài cảnh TB | Nhạc (BPM) | Chuyển cảnh | Hiệu ứng tiếng (`soundkit`) | Look (`gradekit`) |
|---|---|---|---|---|---|
| `hype`: năng động, trend | 0,4-1,2 s | 120-150, beat mạnh | Cắt theo phách, whip, zoom, flash 2-4 khung | whoosh, impact, riser, pop | `teal-orange`, `clean-pop` |
| `emotional`: cảm xúc, ấm áp | 3-7 s | 60-90, piano/ dây | Cắt thẳng, mờ chồng khi thời gian đổi | swell, nền không khí; gần như không có SFX "thiết kế" | `warm-film` |
| `luxury`: sang trọng, cao cấp | 2,5-6 s | 70-100, tối giản | Cắt thẳng, mờ chồng chậm, match cut | impact trầm nhẹ, swell; rất ít | `moody-dark`, `cool-clean` |
| `fun`: hài, meme, đời thường | 0,8-2,5 s | 100-130, vui, có chỗ dừng | Jump cut lộ, smash cut, zoom giật | pop, ding, beep, tiếng meme có giấy phép | `clean-pop` |
| `story`: kể chuyện, tài liệu | 3-8 s | 70-100, nền mỏng | Cắt thẳng, J/L-cut | roomtone, foley thật | `warm-film`, `moody-dark` |
| `tech`: công nghệ, doanh nghiệp | 1,5-3,5 s | 100-120, điện tử sạch | Cắt thẳng, trượt (slide), che bằng đồ hoạ | click, pop, whoosh nhẹ | `cool-clean` |
| `suspense`: hồi hộp, teaser | 1-4 s, ngắn dần | 80-110, nền trầm, nhịp tim | Cắt đen, cắt nhanh dần về cuối, lộ diện | riser, impact, beep, khoảng lặng | `moody-dark`, `bw-contrast` |
| `nostalgic`: hoài niệm, kỷ niệm | 2,5-6 s | 70-95, acoustic/ lo-fi | Mờ chồng, chớp sáng (light leak), khung hình phim | swell, tiếng máy chiếu/ băng có giấy phép | `vintage-fade` |

Khoảng độ dài cảnh là **mốc tham khảo** cho clip 15-90 giây, không phải luật. Video dài thì nhịp chậm hơn một chút.

Lệnh mẫu: `py ../sound-design/scripts/soundkit.py sfx whoosh`, `py ../color-grading/scripts/gradekit.py lut --look warm-film`.

## Chi tiết từng mood

### hype: năng động, trend
- **Cắt:** đúng phách (đặt dấu phách bằng *Beats* trong CapCut hoặc `soundkit.py beats`). Mỗi phách hoặc mỗi nửa phách một cảnh. Lúc nhạc drop thì cắt dày gấp đôi.
- **Chuyển động:** speed ramp (nhanh, chậm ở khoảnh khắc chính, nhanh), punch-in 100→115% trong 4-6 khung, rung khung nhẹ ở cú nhấn.
- **Chữ:** 1-3 chữ mỗi lần, to, hiện trong 2-4 khung kèm pop. Không để chữ dài.
- **Thở:** cứ 8-16 phách cho một cảnh dài 1-2 giây. Nếu không có chỗ thở, người xem mệt và lướt qua.
- **Lỗi hay gặp:** chuyển cảnh nào cũng là hiệu ứng. Hiệu ứng chỉ nên ở điểm đổi đoạn nhạc, còn lại là cắt thẳng theo phách.

### emotional: cảm xúc, ấm áp
- **Cắt:** theo câu nói và hơi thở, không theo phách. Cắt **sau** khi cảm xúc trên mặt đã hiện ra, chậm nửa giây so với cảm giác "đã đủ".
- **Hình:** cận mặt, tay, chi tiết. Ưu tiên cảnh phản ứng hơn cảnh người đang nói.
- **Tiếng:** lời nói rõ, nhạc rất nhỏ dưới lời. Có ít nhất một khoảnh khắc **tắt nhạc** để câu quan trọng nhất đứng một mình.
- **Chữ:** ít, phông mảnh, hiện và tắt bằng mờ dần 10-15 khung.
- **Lỗi hay gặp:** nhạc quá to và quá "bi", ép người xem khóc. Cảm xúc phải đến từ hình và lời.

### luxury: sang trọng, cao cấp
- **Cắt:** ít cảnh, mỗi cảnh **chuyển động chậm và có chủ đích** (dolly, xoay sản phẩm, ánh sáng lướt qua). Không giữ cảnh tĩnh quá lâu.
- **Khoảng trống:** để nhiều không gian âm trong khung, chữ nhỏ, giãn chữ rộng, nhiều khoảng lặng trong nhạc.
- **Chuyển cảnh:** cắt thẳng hoặc match cut (hình khối, chuyển động khớp nhau). Mờ chồng 15-25 khung khi đổi chương.
- **Màu:** đen sâu, bão hoà thấp, một màu nhấn là màu thương hiệu. Da và chất liệu (da thuộc, kim loại, vải) phải đúng.
- **Lỗi hay gặp:** sticker, chuyển cảnh trend, chữ chạy nảy, quá nhiều chữ. Bất cứ thứ gì "rẻ" đều phá mood ngay lập tức.

### fun: hài, meme, đời thường
- **Cắt:** jump cut để lộ có chủ ý, cắt ngay **sau** câu đùa (punchline), không đợi. Có thể giữ một nhịp im lặng ngắn để câu đùa thấm.
- **Kỹ thuật:** zoom giật vào mặt (cut zoom 130-150%), freeze frame kèm chữ, smash cut sang cảnh trái ngược, tua nhanh.
- **Tiếng:** pop, ding, beep che từ. Tiếng meme hoặc trend phải có quyền dùng: nhạc trong app thường chỉ được dùng khi đăng trong chính app đó.
- **Chữ:** phụ đề to, nhấn màu ở từ khoá, emoji vừa phải.
- **Lỗi hay gặp:** cắt trước khi câu đùa kết thúc, hoặc chèn hiệu ứng đè lên chính câu đùa.

### story: kể chuyện, tài liệu
- **Cắt:** dựng theo câu chuyện (dựng trên giấy bằng `videdit.py paper`). J/L-cut là chính. B-roll minh hoạ đúng điều đang nói.
- **Nhịp:** đi theo cấu trúc mở - căng - mở. Đoạn cao trào cắt nhanh hơn, đoạn suy ngẫm chậm lại.
- **Tiếng:** roomtone liền mạch, foley thật (bước chân, cửa, nước). Nhạc vào và ra theo đoạn, không chạy suốt.
- **Lỗi hay gặp:** nhạc phủ kín từ đầu đến cuối, B-roll chung chung không liên quan đến lời.

### tech: công nghệ, doanh nghiệp
- **Cắt:** gọn, đều tay. Mỗi cảnh một thông tin. Che điểm cắt bằng đồ hoạ (thẻ chữ, icon, số liệu).
- **Chuyển động:** trượt và phóng có ease, chuyển động có quán tính, khung lưới thẳng hàng.
- **Tiếng:** click và pop đồng bộ với đồ hoạ xuất hiện, whoosh nhẹ khi trượt. Lời đọc rõ, nhạc điện tử sạch.
- **Màu:** sạch, trung tính hơi mát, trắng ra trắng. Da vẫn phải tự nhiên.
- **Lỗi hay gặp:** quá nhiều kiểu chuyển động, thiếu khoảng nghỉ, chữ nhỏ không đọc kịp trên điện thoại.

### suspense: hồi hộp, teaser
- **Cắt:** ngắn dần về cuối (ví dụ 4 s → 2 s → 1 s → 0,3 s) rồi **cắt đen** và im lặng 0,5-1 s trước khi lộ diện.
- **Hình:** che bớt thông tin: cận chi tiết, bóng tối, ngược sáng, lấy nét chậm. Chỉ lộ đầy đủ ở cuối.
- **Tiếng:** nền trầm và riser dẫn tới impact đúng khung lộ diện (xem `sound-design`). Khoảng lặng là công cụ mạnh nhất.
- **Lỗi hay gặp:** lộ sản phẩm quá sớm, hoặc nhạc kín không có chỗ lặng.

### nostalgic: hoài niệm, kỷ niệm
- **Cắt:** chậm, mờ chồng dài, có thể chèn khung tĩnh (ảnh cũ) với chuyển động phóng chậm kiểu Ken Burns.
- **Hình:** hạt phim nhẹ, light leak, khung bo góc. Dùng **một** kiểu hiệu ứng thời gian cho cả video.
- **Tiếng:** acoustic hoặc lo-fi, tiếng không khí (mưa, xe, chợ) nhỏ ở nền.
- **Lỗi hay gặp:** chồng quá nhiều lớp hiệu ứng cũ (VHS, phim cháy, sọc), làm mất hẳn khuôn mặt người.

## Chốt mood với khách

1. Hỏi **3 tính từ** mô tả cảm giác khi xem xong, và **1-2 video mẫu** khách thích. Nếu có, hỏi thêm một video khách **không** thích.
2. Đối chiếu với bảng trên, chọn một mood chính rồi nói lại cho khách bằng thông số: "Cắt khoảng 1 giây một cảnh theo nhạc 128 BPM, màu xanh cam, chữ to 1-3 chữ". Khách duyệt câu này **trước khi dựng**.
3. Mood mẫu khách gửi khác với thương hiệu (ví dụ thương hiệu sang trọng mà mẫu là clip meme): nói rõ chỗ lệch, đề xuất giữ mood thương hiệu và mượn một hai kỹ thuật từ mẫu.
4. Ghi mood đã chốt vào `brief.md` của dự án (xem `fast-turnaround.md`) để mọi vòng sửa giữ đúng hướng.

## Kiểm mood sau khi dựng

- `py scripts/videdit.py scenes tinh.mp4 --mood hype`: so độ dài cảnh trung bình với khoảng của mood và in nhắc việc cho mood đó.
- Nhạc: `soundkit.py beats nhac.mp3` để biết BPM, so với bảng.
- Màu: `gradekit.py analyze` để kiểm da và độ bão hoà có khớp look không.
- Xem một lượt **tắt tiếng** và một lượt **chỉ nghe**. Mood phải còn rõ ở cả hai.
