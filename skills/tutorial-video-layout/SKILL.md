---
name: tutorial-video-layout
description: "Dựng video hướng dẫn thao tác dọc 9:16 kiểu 2 tầng hoặc 3 tầng (tutkit.py) - tầng trên xem trước kết quả, dải đen phụ đề chữ trắng rõ nét từ SRT, tầng giữa quay màn hình timeline/ app kèm mũi tên chỉ thao tác theo mốc giây, tầng dưới banner thương hiệu & CTA. Dùng khi làm video hướng dẫn CapCut, tutorial phần mềm/ app, review tính năng màn hình."
---

# Bố cục video hướng dẫn 2 tầng & 3 tầng (9:16)

Dựng nhanh video hướng dẫn thao tác phần mềm, app hoặc hiệu ứng CapCut theo định dạng dọc 9:16 chia tầng bằng `scripts/tutkit.py`. Người xem nhìn thấy **kết quả ngay ở tầng trên** song song với **thao tác thực tế ở tầng dưới/ giữa**, không cần cắt qua lại gây rối mắt.

Liên quan: `capcut-draft` (chỉnh tiếp trên CapCut), `subtitle-captioning` (soát phụ đề SRT), `video-editing` (cắt khoảng lặng lời đọc), `video-effects` (tạo clip kết quả cho tầng trên). Chi tiết tỉ lệ từng tầng và mẹo dựng: `references/layouts.md`.

## Chọn bố cục

| Bố cục (`layout`) | Chia tỉ lệ khung 9:16 | Khi nào dùng |
|---|---|---|
| **`2tier`** (2 tầng gọn) | Trên 42% kết quả · Dải đen phụ đề 8% · Dưới 50% quay màn hình | Hướng dẫn nhanh, ưu tiên nhìn rõ timeline/ nút bấm trên điện thoại |
| **`3tier`** (3 tầng thương hiệu) | Trên 29% kết quả · Dải đen phụ đề 7% · Giữa 46% quay màn hình · Dưới 18% banner thương hiệu + CTA | Xây kênh cá nhân, cần gắn nhận diện + lời mời liên hệ cố định ở đáy |

## Quy trình

1. **Chuẩn bị tư liệu:** 1 clip/ ảnh kết quả (`top`), 1 clip/ ảnh quay màn hình thao tác (`screen`), phụ đề `.srt` (hoặc mảng `captions`), và tuỳ chọn danh sách mốc chỉ điểm `pointers`.
2. **Viết `spec.json`** theo mẫu `assets/spec.example.json`.
3. **Kiểm tra & xem bảng khung hình:**
   ```bash
   python scripts/tutkit.py check spec.json
   python scripts/tutkit.py sheet spec.json --out xem.jpg --draft
   ```
4. **Dựng MP4:**
   ```bash
   python scripts/tutkit.py build spec.json --out tutorial.mp4
   ```

## Nguyên tắc dựng

- **Vào thẳng bước 1 trong 3 giây đầu:** không chào hỏi dài dòng; tầng trên chạy ngay thành phẩm để giữ chân người xem.
- **Phụ đề gọn 1 dòng** trong dải đen giữa (tối đa ~42 ký tự/ câu), chữ trắng không chân đậm, căn giữa.
- **Chỉ điểm có chủ đích:** chỉ đặt `pointers` vào đúng nút/ mốc keyframe quan trọng, mỗi mốc 1–2 giây.
- **Tắt tiếng gốc của clip quay màn hình**, dẫn bằng giọng đọc rõ ràng hoặc nhạc nền nhẹ (`audio`).
