# Nhật ký thay đổi

Theo [Semantic Versioning](https://semver.org/lang/vi/): `MAJOR.MINOR.PATCH`. Đổi số phiên bản bằng `python tools/bump_version.py <X.Y.Z|minor|patch>`.

## 1.8.0 - 2026-12-31

### Thêm
2 skill video dựng lại theo từng khung hình của các clip hướng dẫn công khai trên kênh TikTok edit.v53, ra MP4 hoặc dự án CapCut:
- `birthday-video`: thiệp sinh nhật động khung dọc khoảng 60 giây, 17 cảnh (`bdaykit.py`).
- `event-promo-video`: quảng bá giải đấu, sự kiện, đêm nhạc, hai kiểu `blocks`, `poster` (`eventkit.py`).

Kiểu mới cho skill đã có:
- `countdown-video`: `may-bay` (máy bay kéo số cũ đi, thả số mới vào, pháo hoa).
- `logo-intro-video`: `comet`, `capsule`, `bounce`, `blueprint`, `moon`.
- `character-intro-video`: `tear` (tay cạy khe giấy, nhân vật xé ra thành poster).
- `product-ad-video`: TVC Tết 25-30 giây (`tetkit.py`).
- `photo-conveyor-video`: `water` (tường ảnh cong trôi ngang soi bóng mặt nước), `--night` ám đêm cho ảnh sáng.

## 1.7.0 - 2026-12-29

### Thêm
8 skill video dựng lại theo từng khung hình của các clip hướng dẫn công khai trên kênh TikTok edit.v53. Skill nào cũng ra MP4 hoặc dự án CapCut:
- `character-intro-video`: giới thiệu nhân vật, đội nhóm, sáu kiểu `freeze`, `moon`, `stage`, `giant`, `gold`, `split` (`introkit.py`).
- `countdown-video`: đồng hồ lật đếm ngược, pháo hoa và số năm (`countkit.py`).
- `logo-intro-video`: mở màn logo năm kiểu `spin`, `flip`, `swoop`, `badge`, `hourglass` (`logokit.py`).
- `product-ad-video`: quảng cáo sản phẩm 16,5 giây (`adkit.py`).
- `fashion-promo-video`: giới thiệu thời trang đỏ đen 9,8 giây (`lookkit.py`).
- `app-promo-video`: giới thiệu ứng dụng, cửa hàng 14 giây (`appkit.py`).
- `artist-promo-video`: giới thiệu ca sĩ, nghệ sĩ 46 giây, bản ngắn 35 giây (`starkit.py`).
- `course-promo-video`: quảng bá khoá học, sự kiện 30 giây (`coursekit.py`).

Kiểu mới cho skill đã có:
- `mask-transition`: `ink`, `watch`, `eye`, `ember`, `scan`, `blinds`, `rings`, `shards`, `flip`; `--rail` thêm hàng gạch.
- `beat-sync-editing`: `slide`, `swing`, `grid`, `dissolve`, `hole`, `columns`, `halves`, `mono`, `trio`, `bands`.
- `photo-memory-video`: `stack` (thẻ ảnh xếp hàng), `tunnel` (đường hầm ảnh), `post` (thẻ bài đăng, người trồi khỏi lưới ảnh).
- `lyrics-video`: `cd` (đĩa CD mở màn), `caro` (một từ lặp xếp chồng trên nền ca rô).

## 1.6.0 - 2026-12-22

### Thêm
11 skill video dựng lại theo từng khung hình của các clip hướng dẫn công khai trên kênh TikTok edit.v53. Skill nào cũng ra MP4 hoặc lớp, dự án CapCut:
- `subject-text-video`: chữ sau lưng, vòng chữ xoay quanh vật, nét vẽ phát sáng rồi màu loang vào, thẻ kính mờ có logo và số liệu (`subjectkit.py`).
- `mask-transition`: chuyển cảnh mặt nạ theo nhạc (`maskkit.py`).
- `lyrics-video`: video lời bài hát từ .srt/ .lrc (`lyrickit.py`).
- `audio-reactive-video`: hình chạy theo âm thanh thật (`soundkit.py`).
- `kinetic-text-video`: chữ động mở màn (`textkit.py`).
- `vlog-intro`: mở đầu vlog 2-4 giây (`vlogkit.py`).
- `split-screen-video`: chia màn hình, trước sau có thanh kéo (`splitkit.py`).
- `hand-drawn-video`: nét vẽ, ghi chú viết tay tiếng Việt, chữ ký do vệt sáng viết ra (`penkit.py`).
- `photo-conveyor-video`: băng ảnh cong, dải phim kèm lời nhạc, hành lang ảnh 3D, màn hình phối cảnh, vòng người quanh mặt đồng hồ (`beltkit.py`).
- `motion-tracking-video`: bám chuyển động, hình vẽ hiện dần trên giấy, chữ neon trong cảnh, radar khoanh lô đất (`trackkit.py`).
- `freeze-frame-video`: dừng hình, nhãn dán, phân thân, tàn ảnh (`freezekit.py`).
- `beat-sync-editing`: kiểu `neg` (cảnh âm bản, năm chiêu), `fx` cho từng cảnh (màn mở trắng, mảng âm bản, đen trắng, loé sáng kết), `word` một chữ to mỗi cảnh.

### Sửa
- `beat-sync-editing`: tua ngược chỉ tối và nhoè đúng chỗ nối, giữa cảnh gần đứng yên như clip gốc.

## 1.5.0 - 2026-12-21

### Thêm
- `interview-meme-style`: video phỏng vấn hài kiểu "REJECTED" dựng theo số đo của một clip mẫu; `rejectkit.py` check, sheet, build, capcut, words; spec mẫu hư cấu.
- `hibi-cake-style`: phong cách reel tiệm bánh, đo từ một reel công khai, không phải tài liệu chính thức.
- `vfx-compositing`: 14 kỹ xảo năng lượng, tu tiên, hạt (`vfxkit.py`).
- `after-effects-vfx`: lửa, logo cát chảy, biến hình (`aekit.py`) và công thức làm tay trong After Effects.
- `tutorial-video-layout`: video hướng dẫn dọc 2-3 tầng (`tutkit.py`).
- `beat-sync-editing`: dựng cả video theo nhịp nhạc (`beatkit.py`).
- `photo-memory-video`: video kỷ niệm từ ảnh tĩnh (`memkit.py`).
- `photo-puppet-animation`: ảnh tĩnh cử động, lặp liền mạch (`puppetkit.py`).
- `shape-motion-graphics`: đồ hoạ chuyển động từ hình cơ bản (`shapekit.py`).
- `video-effects`: mở rộng từ 21 lên 39 hiệu ứng.
- `capcut-draft`: `layerkit.py` xuất lớp chuyển động dựng sẵn; `references/loi-da-gap.md` ghi lỗi đã gặp với CapCut 10.
- `color-grading`: hướng dẫn chỉ màu trong CapCut. `3d-design`: Blender mô phỏng vải, rigging IK, bóng nảy.

### Sửa
- Lớp `.mov` nền trong suốt nhân sẵn alpha (đo trong CapCut 10), hết viền sáng quanh hình ở `capcut-draft`, `icomfy-video-style` và các bộ dựng mới; `capkit.py check` cảnh báo tệp chưa nhân sẵn.
- `capkit.py preview`: hết lệch màu so với CapCut.

## 1.4.0 - 2026-12-16

### Thêm
- `video-editing`: `soat.py` và mẫu `job.md` - soát đầu vào trước khi dựng, soát tệp trước khi gửi (khung đen, hình tối, âm lượng, tiếng lệch hình, chữ đọc kịp), lời giao cho người soát độc lập và cổng gửi.
- `capcut-draft`, `icomfy-video-style`: có `job.md` thì lệnh dựng tự chạy cổng soát; `capkit.py pack` cần `--duyet VIDEO.mp4`.
- `video-effects`: lệnh `moc` đo giây chuyển động mạnh để đặt tiếng; `--bg` nhận dải hai màu ở `cards`, `cube`, `popout`.

## 1.3.1 - 2026-12-16

### Sửa
- `game-ui-design`: `gameui.py` chạy được với Python dưới 3.12.

## 1.3.0 - 2026-12-16

### Thêm
- `capcut-draft`: tạo dự án CapCut máy tính (Windows) từ một tệp spec; soát, xem thử, kiểm dự án, đóng gói gửi khách.
- `video-effects`: 21 hiệu ứng dựng video chạy bằng lệnh (ảnh/ clip vào, MP4 ra), chạy hàng loạt và nối clip, tự dò phách nhạc.
- `icomfy-video-style`: dựng video dọc theo phong cách reel iComfy, đo từ nguồn công khai, không phải tài liệu chính thức; cần `video-effects`.

## 1.2.0 - 2026-12-13

### Thêm
- `tools/lint_skills.py`: soát frontmatter (`name` trùng thư mục, độ dài `description`), đường dẫn `references/`, `scripts/`, `assets/` nhắc trong SKILL.md có tồn tại không, tệp references bị bỏ quên, số phiên bản khớp giữa `plugin.json` và `marketplace.json`.
- `tools/smoke_test.py`: mọi script phải biên dịch được và chạy `--help` khi chỉ có numpy + Pillow (chưa cài Playwright, ffmpeg, Blender).
- `tools/bump_version.py`: đổi số phiên bản ở mọi nơi cùng lúc.
- CI GitHub Actions: lint + smoke trên Ubuntu và Windows; dựng thật mẫu `tet-2027`, PDF in và PNG bằng Chromium.
- Hướng dẫn cài thủ công cho macOS/ Linux.
- Bộ đo gọi skill: 38 câu khó (dễ nhầm, nhắc tới tệp, gần lĩnh vực); `run.py` có `--repeat`, `--rerun`, `--turns`, tự sinh tệp mẫu, tách lượt chạy hỏng.

### Sửa
- Mô tả 13 skill (photo-retouching, video-editing, design-foundations, subtitle-captioning, typography-lettering, sound-design, motion-design, copy-editing-vi, data-infographic, print-production, signage-environmental, cv-portfolio, brand-identity): gọi skill cả khi người dùng đưa sẵn tệp và khi chỉ hỏi nhanh. Sonnet gọi đúng skill 89% → 99% (187 câu), không gọi nhầm câu không liên quan. Chi tiết: `evals/trigger/KET-QUA.md`.
- 27 script không còn gọi cứng Microsoft Edge: thử lần lượt Edge → Chrome → Chromium của Playwright, hoặc trình duyệt chỉ định qua biến `DESIGN_BROWSER`. Trước đây chỉ chạy được trên máy có Edge.
- `tools/design.py` và `render_print.py` nạp Playwright khi cần: `--help` chạy được khi chưa cài.
- Thông báo cài ffmpeg có lệnh cho cả Windows, macOS, Linux.
- `proofreading-pre-press`: SKILL.md trỏ tới `references/rounds-and-signoff.md` (trước đây Claude không biết tệp này tồn tại).

## 1.1.0 - 2026-12-11
- `charkit`: tóc dài mềm hơn.
- `motion-design`: thêm công thức ánh sáng, bóng đổ, phố phối cảnh, đám đông.

## 1.0.0 - 2026-12-11
- Bản đầu: 52 skill thiết kế tiếng Việt cho Claude Code.
