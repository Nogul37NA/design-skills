# Nhật ký thay đổi

Theo [Semantic Versioning](https://semver.org/lang/vi/): `MAJOR.MINOR.PATCH`. Đổi số phiên bản bằng `python tools/bump_version.py <X.Y.Z|minor|patch>`.

## Chưa phát hành

### Thêm
- `tools/lint_skills.py`: soát frontmatter (`name` trùng thư mục, độ dài `description`), đường dẫn `references/`, `scripts/`, `assets/` nhắc trong SKILL.md có tồn tại không, tệp references bị bỏ quên, số phiên bản khớp giữa `plugin.json` và `marketplace.json`.
- `tools/smoke_test.py`: mọi script phải biên dịch được và chạy `--help` khi chỉ có numpy + Pillow (chưa cài Playwright, ffmpeg, Blender).
- `tools/bump_version.py`: đổi số phiên bản ở mọi nơi cùng lúc.
- CI GitHub Actions: lint + smoke trên Ubuntu và Windows; dựng thật mẫu `tet-2027`, PDF in và PNG bằng Chromium.
- Hướng dẫn cài thủ công cho macOS/ Linux.

### Sửa
- 27 script không còn gọi cứng Microsoft Edge: thử lần lượt Edge → Chrome → Chromium của Playwright, hoặc trình duyệt chỉ định qua biến `DESIGN_BROWSER`. Trước đây chỉ chạy được trên máy có Edge.
- `tools/design.py` và `render_print.py` nạp Playwright khi cần: `--help` chạy được khi chưa cài.
- Thông báo cài ffmpeg có lệnh cho cả Windows, macOS, Linux.
- `proofreading-pre-press`: SKILL.md trỏ tới `references/rounds-and-signoff.md` (trước đây Claude không biết tệp này tồn tại).

## 1.1.0 - 2026-12-11
- `charkit`: tóc dài mềm hơn.
- `motion-design`: thêm công thức ánh sáng, bóng đổ, phố phối cảnh, đám đông.

## 1.0.0 - 2026-12-11
- Bản đầu: 52 skill thiết kế tiếng Việt cho Claude Code.
