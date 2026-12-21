# Tỉ lệ bố cục & mẹo dựng video hướng dẫn (`tutkit.py`)

## 1. Bố cục `2tier` (1080×1920)
- **Tầng trên (`0% – 42%`):** Clip/ ảnh kết quả (tự cắt vừa khung hoặc giữ tỉ lệ theo `--fit`).
- **Dải đen phụ đề (`42% – 50%`):** Nền `#0A0D14`, chữ trắng sans-serif đậm căn giữa, tự thu cỡ nếu câu dài.
- **Tầng dưới (`50% – 100%`):** Quay màn hình CapCut / app / trình duyệt; toạ độ `pointers` (`x`, `y` từ `0` đến `1`) tính theo **toàn khung 9:16** (nên `y` của vùng quay màn hình nằm trong khoảng `0.52 – 0.92`).

## 2. Bố cục `3tier` (1080×1920)
- **Tầng trên (`0% – 29%`):** Kết quả trực quan.
- **Dải đen phụ đề (`29% – 36%`):** Phụ đề 1 dòng rõ nét.
- **Tầng giữa (`36% – 82%`):** Quay màn hình thao tác (`pointers` đặt trong `y: 0.38 – 0.80`).
- **Tầng dưới (`82% – 100%`):** Banner thương hiệu nền tối có ảnh đại diện (`brand.avatar`, tuỳ chọn), tiêu đề nhận diện (`brand.name`, màu `brand.accent`) và dòng CTA (`brand.cta`).

## 3. Cấu trúc `spec.json`
Xem mẫu đầy đủ ở `assets/spec.example.json`:
- `layout`: `"2tier"` hoặc `"3tier"`
- `duration`: tổng thời lượng (giây)
- `top` / `screen`: đường dẫn tệp (tương đối theo vị trí `spec.json`), hoặc `{"src": "...", "in": 0}`
- `srt`: đường dẫn tệp phụ đề `.srt` (hoặc dùng `captions`: `[{"start": 0, "end": 2.5, "text": "..."}]`)
- `pointers`: `[{"start": 1.0, "end": 2.4, "x": 0.55, "y": 0.68, "label": "Bấm Mặt nạ"}]`
- `brand`: `{"name": "EDIT & DESIGN", "role": "EDITOR · 3D ARTIST", "cta": "Liên hệ công việc qua tiểu sử", "accent": "#FFD54A"}`
- `audio`: đường dẫn nhạc nền/ lời đọc (tuỳ chọn)
