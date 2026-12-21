# Nhật ký thay đổi

Theo [Semantic Versioning](https://semver.org/lang/vi/): `MAJOR.MINOR.PATCH`. Đổi số phiên bản bằng `python tools/bump_version.py <X.Y.Z|minor|patch>`.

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
