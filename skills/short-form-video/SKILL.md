---
name: short-form-video
description: "Video ngắn dọc 9:16 cho TikTok, Reels, Shorts từ ý tưởng tới đăng: kịch bản, hook 3 giây đầu, giữ chân người xem, nhịp dựng, chữ trong vùng an toàn, nhạc xu hướng, chuyển video ngang sang dọc, cắt video dài thành clip, chú thích, hashtag, đọc số liệu. Luôn dùng khi làm hoặc sửa video TikTok/ Reels/ Shorts, video ít view."
---

# Video ngắn dọc (TikTok, Reels, Shorts)

Video ngắn thắng hay thua ở **giây đầu tiên** và ở việc người xem có **ở lại tới cuối** không. Mọi quyết định - kịch bản, quay, dựng, chữ - phục vụ hai điều đó, cho **một ý duy nhất** mỗi video. Nền tảng không thưởng cho video đẹp; nó thưởng cho video được xem hết, xem lại, lưu và gửi cho người khác.

Liên quan: `video-storyboard` (kịch bản và shot list cho video dài hơn, prompt AI video), `video-editing` (dựng, cắt khoảng lặng, xuất tệp), `subtitle-captioning` (phụ đề, preset chữ nổi kiểu Reels), `audio-podcast-editing` (làm sạch giọng), `sound-design` (nhạc, hiệu ứng tiếng), `color-grading`, `social-visual-design` (ảnh bìa, bài đăng ảnh), `motion-design` (chữ chuyển động).

## Quy trình

1. **Chốt một dòng**: *Ai* xem, họ được *gì* sau khi xem, và muốn họ *làm gì* (xem hết, lưu, theo dõi, bấm link, mua). Không viết được một dòng thì chưa quay.
2. **Chọn dạng và viết kịch bản theo nhịp** (`references/hooks-and-structure.md`): hook → lời hứa/ bối cảnh → các ý → kết + kêu gọi. Ghi vào JSON theo `assets/script.example.json`, chạy `plan` để soát.
3. **Quay**: dọc, khung đầu tiên là hình mạnh nhất, tiếng rõ; quay thừa B-roll và cảnh cận.
4. **Dựng** (`references/editing-and-publishing.md`): cắt hết khoảng chết, đổi hình mỗi 2-4 giây, chữ trong vùng an toàn, phụ đề, nhạc dưới giọng. Video nguồn ngang: `reframe`.
5. **Kiểm trước khi đăng**: `pace` (nhịp, 3 giây đầu, thông số) + `sheet` (nhìn 3 giây đầu tắt tiếng) + `safezone --check` (chữ không bị che) + xem trên **điện thoại thật**.
6. **Đăng**: ảnh bìa, chú thích có từ khoá ở dòng đầu, 3-5 hashtag đúng chủ đề.
7. **Đọc số sau 24-72 giờ**, sửa đúng chỗ rơi, làm bản sau. Một loạt 5-10 video cùng dạng dạy được nhiều hơn một video "hoàn hảo".

## Nguyên tắc cốt lõi

- **Một video, một ý.** Hai ý là hai video.
- **Hook là hình + chữ + lời cùng lúc**, trong 1-3 giây: nói được video về gì và vì sao *người này* nên xem tiếp. Không chào hỏi, không logo mở đầu, không "hôm nay mình sẽ".
- **Vào việc ngay, kết quả trước, giải thích sau.** Cho thấy thành phẩm/ kết luận ở đầu rồi mới quay lại cách làm.
- **Mỗi 2-4 giây có gì đó đổi**: cỡ cảnh, góc, B-roll, chữ, zoom nhấn, âm thanh. Đứng hình là bị lướt.
- **Xem được khi tắt tiếng, nghe được khi không nhìn.** Chữ trên hình mang ý chính; lời nói đủ rõ.
- **Chữ to, ít, ở giữa vùng an toàn.** Tối đa 7-10 tiếng một thẻ chữ; chữ sát đáy và mép phải sẽ bị giao diện che.
- **Cắt mọi thứ không phục vụ ý chính** - kể cả đoạn mình thích nhất.
- **Kết nhanh.** Xong ý cuối thì kêu gọi một câu và dừng, hoặc nối vòng về khung đầu. Kết dài kéo tỉ lệ xem hết xuống.
- **Cho thấy, đừng dán nhãn.** Vấn đề phải *diễn ra trên hình*: nói "video đứng hình" thì khung hình phải giật rồi đứng thật, không phải một dòng chữ "Đang tải". Người xem tắt tiếng chỉ tin cái họ thấy xảy ra.
- **Lợi ích trả lời đúng vấn đề đã nêu.** Kể "mất sóng" rồi bán "nhiều data" là lệch mạch; soát từng cặp vấn đề - lợi ích trước khi dựng.
- **Thật hơn bóng bẩy.** Video ngắn là người nói với người; quá "quảng cáo" là bị lướt.
- **Số liệu quyết định, không phải cảm giác.**

## Bảng thông số nhanh

| Mục | Giá trị thường dùng |
|---|---|
| Khung | 1080 x 1920 (9:16), 30 fps (hoặc 24/ 25/ 60 nhất quán) |
| Hook | ≤ 3 giây; khung đầu tiên đã có chủ thể và chữ |
| Thời lượng | Dài vừa đủ ý: mẹo 15-35 s, hướng dẫn 30-60 s, kể chuyện 45-90 s |
| Tốc độ lời | 3,5-4,5 tiếng/ giây (nhanh hơn nói thường); trên ~5 là không kịp nghe |
| Chữ trên hình | ≤ 7-10 tiếng/ thẻ; hiện đủ lâu để đọc (≈ 0,6 s + 0,3 s mỗi tiếng) |
| Cỡ chữ (khung 1080) | Tiêu đề ≥ 70 px, thân ≥ 44-48 px, viền hoặc nền để tách khỏi hình |
| Độ dài cảnh | 1,5-4 s cho phần lớn cảnh; cảnh dài phải có chuyển động trong khung |
| Vùng an toàn | Chừa trên ~15%, dưới ~25-35%, phải ~12-17% (`safezone`) |
| Tiếng | Giọng rõ, nhạc thấp hơn giọng ~15-20 dB; xuất khoảng -14 LUFS (`video-editing`) |

Các con số là điểm xuất phát rút từ thực hành chung, không phải quy tắc của nền tảng; thuật toán và giao diện thay đổi liên tục.

## Script

```bash
py scripts/shortkit.py plan assets/script.example.json                 # soát kịch bản; mã thoát 1 nếu có LỖI
py scripts/shortkit.py safezone --platform tiktok --out vung-an-toan.png      # PNG trong suốt phủ lên timeline
py scripts/shortkit.py safezone --platform chung --check hop-chu.json --out kiem.svg
py scripts/shortkit.py pace video.mp4 --platform reels --list           # nhịp, 3 giây đầu, thông số
py scripts/shortkit.py reframe ngang.mp4 --out doc.mp4 --x 0.4          # cắt dọc, tâm ở 40% bề ngang
py scripts/shortkit.py reframe ngang.mp4 --out doc.mp4 --keys lia.json  # lia theo mốc [{t, x}]
py scripts/shortkit.py reframe ngang.mp4 --out doc.mp4 --mode blur      # giữ nguyên khung, nền mờ
py scripts/shortkit.py mux hinh.mp4 mix.wav --out xong.mp4 --lufs -14      # ghép tiếng, giữ nguyên hình, bù về -14 LUFS và chặn đỉnh
py scripts/shortkit.py sheet doc.mp4 --out bang.jpg --platform tiktok   # 3 giây đầu + toàn bộ, phủ vùng che
```

- **Kịch bản JSON**: `title`, `platform` (tiktok/ reels/ shorts/ chung), `goal`, `duration`, `caption`, `beats[]` với `role` (hook, ý…, cta), `dur` (giây), `vo` (lời), `text` (chữ trên hình), `visual`, `cuts` (số lần đổi hình trong nhịp).
- `plan` mã: **H** hook (dài, thiếu chữ, mở bằng lời chào) · **V** tốc độ lời · **T** chữ trên hình · **P** nhịp đứng · **C** kêu gọi · **D** thời lượng · **M** chú thích, mục tiêu.
- `safezone --check`: hộp chữ `[{name, x, y, w, h, font_px}]` theo px trên khung 1080x1920. `--platform chung` lấy phần che lớn nhất của cả ba - dùng khi đăng chéo. Ghi đè số đo bằng `--top/--bottom/--left/--right`.
- `plan` mạch vấn đề - giải pháp: **S01** phần vấn đề > 40% thời lượng · **S02** giải pháp tới sau nửa video · **C03** lời kêu gọi không nói làm bằng cách nào. Chỉ soát theo `role` và từ khoá; lợi ích có trả lời đúng vấn đề hay không vẫn phải tự đọc.
- `mux` mã: **M01** hình và tiếng lệch thời lượng · **M02** đỉnh vượt trần sau khi mã hoá · **M03** bù hơn 6 dB.
- `pace` mã: **F** khung/ tệp · **H05/ H06** khung đen, lặng đầu clip · **P** nhịp cắt · **D** thời lượng.
- `reframe --keys`: `x` là **tâm khung dọc** theo bề ngang nguồn (0 = mép trái, 1 = mép phải), nội suy đều giữa các mốc.

## Video quảng cáo dựng bằng code (không quay)

Khi không có cảnh quay (demo, minh hoạ, motion graphic), dựng theo chuỗi sau - chi tiết và các lỗi đã gặp ở `references/hooks-and-structure.md` mục 9:

1. Kịch bản JSON → `shortkit.py plan`.
2. Cảnh HTML theo engine `tools/scene-runtime.js` (xem `motion-design`), một tệp cho cả bản dọc và ngang, mỗi định dạng có toạ độ riêng.
3. `py tools/design.py review <thư mục> --scenes` → sửa hết ❌ → `export`. `--scenes` soát tương phản và cỡ chữ ở **mọi cảnh** (mỗi 0,5 giây); không có nó máy chỉ nhìn khung poster và bỏ sót chữ ở các cảnh khác.
4. Tiếng: `sound-design` (`soundkit.py sfx`, `cue --normalize`), đặt mốc cắt cảnh trên phách nhạc.
5. Ghép tiếng: `shortkit.py mux hinh.mp4 mix.wav --out xong.mp4` (giữ nguyên hình, bù về -14 LUFS, báo lệch thời lượng).

## Giới hạn - nói rõ

- **Vùng an toàn là ước lượng.** Giao diện từng app thay đổi theo phiên bản, loại máy, loại nội dung (quảng cáo che nhiều hơn) và độ dài chú thích. Chụp màn hình app hiện tại trên máy thật để đo lại và ghi đè số đo; luôn xem bản nháp trong app trước khi đăng.
- Các ngưỡng (hook 3 giây, tốc độ lời, thời lượng "nên dừng") là kinh nghiệm chung, **không phải số liệu của tài khoản bạn** và không phải quy định nền tảng. Không có công thức bảo đảm lượt xem; skill này không hứa viral.
- `plan` chỉ kiểm cấu trúc và số đếm; nó không biết hook có **hay** không, ý có đáng xem không.
- `pace` dò đổi cảnh theo khác biệt hình ảnh: bỏ sót chuyển mờ dần, cắt giữa hai hình giống nhau (jump cut cùng khung), và có thể báo nhầm khi hình chớp sáng/ chuyển động mạnh. Không đo được zoom nhấn, chữ xuất hiện, chất lượng nội dung.
- `reframe` lia theo mốc **do người đặt**; không tự nhận diện khuôn mặt hay chủ thể. Video có người di chuyển nhiều cần nhiều mốc hoặc công cụ tự bám chủ thể trong phần mềm dựng.
- Quy định về nhạc (tài khoản doanh nghiệp thường chỉ được dùng thư viện nhạc thương mại), nội dung có tài trợ/ quảng cáo phải gắn nhãn, và giới hạn thời lượng tải lên **thay đổi** - kiểm quy định hiện hành của từng nền tảng. Mới thử script trên video tổng hợp, chưa thử trên footage điện thoại thật.
