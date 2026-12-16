---
name: icomfy-video-style
description: Dựng video dọc 9:16 theo đúng phong cách reel của page iComfy (nệm, gối foam, thuộc Vua Nệm) - font và bảng màu thương hiệu, chữ giá xanh viền trắng hiện bằng nhiễu màu, dòng vàng nhấn có tia sáng, từ khoá trong hộp xanh, thẻ checklist nền xanh nhạt, sản phẩm bật trên nền mờ, chia 4 khung, thẻ đánh giá, nhịp cắt 2-3 giây. Có script comfykit.py dựng MP4 từ spec hoặc tách lớp chữ trong suốt cho CapCut. Use when asked for "iComfy, icomfy, video iComfy, reel iComfy, phong cách iComfy, edit giống page iComfy, video nệm, video Vua Nệm, Comfy Cloud, Coolax, Comfy Lux, edit clip nệm".
---

# Phong cách video iComfy

Rút ra từ 3 reel xem kỹ (95, 73 và 95 giây), ảnh bìa của khoảng 20 reel khác, và CSS của icomfy.vn, tháng 12/2026. Chi tiết đo được: `references/style.md`. Đây là ghi chép phong cách từ nguồn công khai, **không phải tài liệu chính thức của iComfy**.

Ba điểm phải đạt: **đúng font thương hiệu, đúng bảng màu thương hiệu, nhịp và bố cục giống clip mẫu.**

Liên quan: `capcut-draft`, `video-effects` (bắt buộc có, script dùng chung), `video-editing` (cắt khoảng lặng), `subtitle-captioning`, `sound-design`.

## Trước khi dựng, hỏi đủ

Ghi câu trả lời vào `job.md` (tạo bằng `soat.py moi` của `video-editing`). Chưa đủ thì `build` dừng; `sheet` và `build --draft` vẫn chạy. Cả quy trình: `../video-editing/references/cong-soat.md`.

- **Clip mẫu cụ thể** khách muốn giống. Không có thì chọn một trong ba kiểu bên dưới và nói rõ đã chọn kiểu nào.
- **Font và màu**: xin tệp font và bộ nhận diện của khách, rồi khai báo `font` trong spec và sửa `assets/brand.json`. Màu có sẵn chỉ là số đo từ reel; font dự phòng là Montserrat (font của website).
- **Khách nhận gì**: MP4, hay dự án CapCut để tự sửa chữ và màu? Quyết định cách dựng ngay từ đầu, xem mục Giao dự án.
- Kịch bản, clip gốc, ảnh sản phẩm PNG tách nền, logo gốc, nhạc được phép dùng.
- **Giá, ngày khuyến mãi, thời gian bảo hành**: chỉ lấy từ kịch bản khách đưa. Số thấy trên reel cũ có thể đã hết hạn.

## Chọn kiểu

| Kiểu | Khi nào | Dấu hiệu | Style chữ |
|---|---|---|---|
| **A. Khuyến mãi** | sale, quà tặng, giá | mở bằng logo sự kiện đỏ - xanh + pháo giấy; giá rất lớn; nhiều sticker quà | `sale`, `gia`, cảnh `product`, `split4` |
| **B. Trải nghiệm sản phẩm** | thử nệm, đánh giá, so cảm giác | dòng xanh viền trắng + dòng vàng nghiêng, tia sáng, vòng nét đứt, icon tích | `trainghiem`, cảnh `review` |
| **C. Kiến thức, so sánh** | giải thích chất liệu, chọn loại nào | hình tối giản, nền xanh rất nhạt, thẻ bo góc, danh sách tích | `tukhoa`, `hop`, `nhan`, cảnh `card` |

Một video dùng **một kiểu**. Không trộn chữ vàng của B vào C.

## Quy trình

1. Cắt clip người nói cho gọn (`video-editing`: `videdit.py silence`), giữ tiếng gốc.
2. Nghe, ghi mốc của **ý chính**: tên sản phẩm, con số, lợi ích. Chỉ những ý này có chữ. Page không chạy phụ đề toàn bộ lời.
3. Viết `spec.json` theo `assets/spec.example.json`.
4. `python scripts/comfykit.py check spec.json`, rồi `sheet spec.json --out xem.jpg` và **mở ảnh ra xem**: chữ có che mặt, che sản phẩm không.
5. `build spec.json --out video.mp4` (thêm `--draft` khi thử).
6. Cần chỉnh trong CapCut: `capcut spec.json --dir capcut`, rồi `capkit.py build capcut/capcut.json`. Chuyển cảnh `into` không đi theo, thêm lại trong CapCut.
7. Soát theo danh sách cuối trang.

## Giao dự án CapCut

Khách cần tự sửa thì theo mục "Giao dự án cho khách sửa tiếp" của `capcut-draft`: chữ là chữ CapCut, cảnh để màu gốc. Lệnh `capcut` của `comfykit.py` tách chữ thành clip trong suốt, **chữ không sửa được**, chỉ dùng khi khách không cần sửa.

Cảnh có sẵn giá trên tem hay trong nền: cắt khung để giá không lọt vào hình.

## Spec

Thời gian tính bằng giây, đường dẫn tính từ vị trí `spec.json`.

| Cảnh (`scenes[]`) | Ý nghĩa |
|---|---|
| `src`, `in`, `duration`, `volume` | clip hoặc ảnh; có `voice` thì tiếng clip mặc định tắt |
| `layout` | `full`; `split4` (4 src); `card` (+ `title`, `items`, `product`); `product` (+ `product`, `title`); `review` (+ `reviews`: `name`, `text`, `stars`) |
| `zoom` | [1.0, 1.05]. Đổi cỡ khung giữa hai câu của người nói: [1.15, 1.2] |
| `into` | `cut`, `blur`, `push`, `zoom` |
| `focus` | 0 giữ phần trên, 1 giữ phần dưới khi cắt khung |

| Chữ (`texts[]`) | Dùng khoá | Hiện ra |
|---|---|---|
| `gia` | `small` trắng, `big` xanh viền trắng | từng ký tự rơi xuống, rồi số lớn nhiễu đỏ - lam |
| `sale` | `small` xanh đậm, `big` đỏ | như trên |
| `trainghiem` | `small` xanh, `big` vàng, `ring`, `rays` | dòng trên trồi lên, dòng dưới thu về, tia bật ra |
| `tukhoa` | `text`, đánh dấu `*từ khoá*` | hiện từng từ |
| `hop` / `nhan` | `text` | bật lên; `nhan` là nhãn nhỏ đặt cạnh sản phẩm |

Chung: `start`, `duration`, `x`, `y` (0-1), `size` (nhân cỡ chữ). Toàn video: `music`, `music_volume` (0.14), `voice`, `audio[]` (tiếng động), `font` (`bold`, `italic`).

## Quy tắc chính

- **Giây đầu có chữ lớn** hoặc hình lạ. Không mở bằng logo.
- **Đổi hình 2-3 giây một lần**: xen người nói, cận chất liệu, cảnh gia đình trên nệm. Người nói liền quá 5 giây thì đổi cỡ khung.
- **Mỗi lúc một cụm chữ**, tối đa hai dòng, nhỏ trên lớn dưới; đặt ở khoảng trống, không che mặt và logo trên nệm.
- **Hình sáng, trong**: trắng sạch, ngả xanh nhẹ, da tự nhiên. Không ám vàng, không look điện ảnh tối.
- Bối cảnh: cửa hàng sáng, phòng ngủ ngăn nắp. Người nói mặc áo kem, đứng hoặc ngồi trên nệm.
- Hiệu ứng `pop`, `whoosh`, `ding` đúng lúc chữ đáp (`sound-design`); nhạc vui nhẹ, dưới giọng nói.
- Kết bằng lời mời rõ: đến cửa hàng, ngày hết khuyến mãi.

## Không làm

- Không bịa đánh giá khách hàng, số liệu, giải thưởng, công dụng chữa bệnh. "Phù hợp người hay đau mỏi" là mức tối đa, và chỉ khi khách đã duyệt câu này.
- Không tải clip, ảnh, logo của page về dùng lại khi chưa có người phụ trách đưa. Không vẽ lại logo.
- Không đăng thay khách.

## Soát trước khi giao

Danh sách này để tự sửa trong lúc dựng. Chấm bản cuối là việc của một agent mới, theo `soat.py phieu`; phiên dựng không tự đóng vai chấm điểm. Gửi khách chỉ khi `soat.py gui` đạt.

- [ ] `check` không còn cảnh báo font.
- [ ] Giao dự án: chữ bấm sửa được, cảnh màu gốc, đã xem trong CapCut.
- [ ] Giá, ngày, tên sản phẩm khớp kịch bản từng ký tự.
- [ ] Chữ trong `y` 0.10-0.80, không che mặt, đọc kịp (từ 1 giây).
- [ ] Màu chỉ lấy trong `assets/brand.json`.
- [ ] Xem khung hình của bản đã ghép: chữ không che mặt, kể cả lúc chuyển cảnh.
- [ ] Không lặp một người hay một clip ở nhiều đoạn, trừ khi cố ý.
- [ ] Tiếng động khớp hình: đo bằng `fxkit.py moc` của `video-effects`; đổi thời lượng thì đo lại.
- [ ] Tắt tiếng vẫn hiểu được ý chính.
- [ ] Đặt cạnh reel mẫu, xem liền hai video: cùng cỡ chữ, cùng nhịp.

Dùng cho thương hiệu khác: chép thư mục skill, đổi `assets/brand.json` và font.
