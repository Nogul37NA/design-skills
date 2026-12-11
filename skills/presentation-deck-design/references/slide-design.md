# Thiết kế slide

## Canvas và lưới
- **16:9** (1920×1080 ở deck này; PDF 1920×1080 px). Dùng 4:3 chỉ khi máy chiếu cũ bắt buộc.
- **Lề**: ~140 px hai bên, ~110 px trên; vùng chân trang ~96 px dưới cùng chỉ cho số trang/ nguồn.
- **Lưới**: một cột chính trái (chữ), tận dụng khoảng trắng; căn trái cho chữ nhiều dòng; căn giữa chỉ cho slide tiêu đề/ phân đoạn/ trích dẫn.
- **Khoảng trắng là nội dung**: để trống 30-40% diện tích; slide kín chữ không có chỗ cho mắt.

## Chữ
| Vai trò | Cỡ trên canvas 1920 | Ghi chú |
|---|---|---|
| Tiêu đề bìa | 110-130 px | 1-2 dòng |
| Tiêu đề slide | 60-72 px | <= 2 dòng, câu kết luận |
| Chữ thân/ gạch đầu dòng | 40-48 px | tối thiểu 32 px |
| Chữ trong thẻ/ bảng | 32-38 px | tối thiểu 28 px |
| Chú thích/ nguồn | 24-28 px | không quan trọng; không dùng cho ý chính |
- Quy tắc nhanh: người ngồi cuối phòng đọc được = chữ thân >= 24 pt trên slide 13,33 in (≈ 32 px trên 1920).
- **Hai họ chữ tối đa** (serif tiêu đề + sans thân), 2-3 độ đậm; xem `typography-lettering`.
- **Line-height**: tiêu đề >= 1.15 (dấu tiếng Việt), thân 1.35-1.5. Không `overflow:hidden` sát chữ.
- **Căn chữ trái**, không căn đều hai bên. Dòng <= 60-70 ký tự.
- **Chữ hoa**: chỉ nhãn nhỏ (kicker) với giãn chữ +0.12em; không đặt tiêu đề dài bằng chữ hoa.
- **Gạch đầu dòng**: <= 5, mỗi câu <= 12 từ; **in đậm** từ khoá đầu câu để quét mắt.

## Màu
- **Nền sáng** cho phòng sáng và tài liệu gửi đọc; **nền tối** cho hội trường tối/ máy chiếu mạnh; deck dùng cả hai theo vai trò (phân đoạn/ kết tối).
- **1 màu nhấn** (accent) cho điều quan trọng nhất; thêm màu thứ hai chỉ khi dữ liệu cần phân loại.
- **Tương phản** chữ thân >= 4.5:1; chữ lớn >= 3:1; kiểm bằng `deck.py themes` hoặc `brand-identity/scripts/brand_kit.py`.
- Máy chiếu làm nhạt màu: tránh xám nhạt trên trắng, pastel trên pastel; tăng tương phản hơn trên màn hình.
- Màu không phải kênh duy nhất (dùng thêm nhãn, hình dạng) cho người mù màu.
- **Màu thương hiệu**: dùng cho nhấn và phân đoạn, không phủ cả nền nếu giảm tương phản.

## Layout theo ý
| Muốn nói | Layout |
|---|---|
| Mở đầu | `title` |
| Chuyển phần | `section` |
| 3-5 ý ngắn | `bullets` |
| Hai mặt của một vấn đề; trước/ sau | `two-col` (tô nhấn bên quan trọng) |
| So 2-3 lựa chọn | `compare` |
| Con số làm nên câu chuyện | `stat` (1-4 số, mỗi số <= 6 ký tự) |
| Tiếng nói khách hàng/ chuyên gia | `quote` (lời thật, ghi nguồn) |
| Sản phẩm, địa điểm, con người | `image` |
| Lộ trình, quy trình | `timeline` (3-5 mốc) |
| Hành động cuối | `closing` |
Thiếu layout phù hợp (bảng, biểu đồ, sơ đồ): thêm vào `deck-template.html` hoặc dùng `dataviz`/ SVG chèn vào slide.

## Hình ảnh
- **Ảnh thật, lớn, một ảnh mỗi slide** hơn nhiều ảnh nhỏ. Ảnh stock chung chung làm deck nhạt; không dùng nếu không giúp hiểu.
- **Ảnh toàn nền**: lớp phủ gradient (đã có `.scrim`) để chữ đạt tương phản; để chữ ở vùng ít chi tiết.
- Độ phân giải >= 1920 px cạnh dài; không kéo giãn; không watermark.
- **Quyền sử dụng**: chỉ dùng ảnh tự chụp, được cấp phép hoặc nguồn mở (ghi nguồn); không bịa logo/ ảnh khách hàng.
- **Icon**: một bộ cùng phong cách (nét, độ dày); không trộn.
- Ảnh người: có sự đồng ý; chú ý đa dạng và bối cảnh Việt.

## Biểu đồ và bảng
- **Một biểu đồ - một thông điệp**; tiêu đề slide là kết luận ("Kênh trực tuyến vượt cửa hàng từ quý II").
- Chọn loại: so sánh -> cột; xu hướng -> đường; thành phần -> cột xếp chồng/ donut (<= 4 phần); tương quan -> điểm; xếp hạng -> cột ngang đã sắp.
- **Tô sáng** phần cần nhìn (màu nhấn), phần còn lại xám; nhãn trực tiếp thay chú giải; bỏ lưới, viền, 3D.
- Trục bắt đầu từ 0 với cột; ghi **đơn vị, nguồn, thời điểm** (chữ nhỏ ở chân).
- **Bảng**: <= 5 hàng × 4 cột; làm nổi hàng/ ô cần nhìn; số căn phải, cùng số lẻ; chữ >= 28 px. Bảng chi tiết để phụ lục.
- Số liệu minh hoạ phải ghi "minh hoạ". Xem skill `dataviz` cho palette và quy tắc.

## Sơ đồ
- Hộp - mũi tên đơn giản, <= 7 nút; luồng trái -> phải hoặc trên -> dưới; chữ >= 28 px.
- Quy trình thì dùng `timeline`; kiến trúc/ luồng phức tạp thì vẽ SVG riêng (xem `illustration-design`) hoặc tách nhiều slide dẫn dần.

## Hoạt ảnh và chuyển cảnh
- Mặc định **không**; chỉ hiện dần khi cần dẫn mắt (liệt kê từng bước một), chuyển cảnh nhanh (<= 0.3 s) và nhất quán.
- Không hoạt ảnh trang trí/ âm thanh; deck gửi đọc và PDF không có hoạt ảnh.
- Nếu cần chuyển động thật (logo reveal, video), xem `motion-design`.

## Lỗi hay gặp
1. **Slide là tài liệu**: đoạn văn dài, chữ 18 px. -> tách slide, chi tiết sang ghi chú/ phát tay.
2. **Tiêu đề là nhãn** ("Giới thiệu", "Tổng quan"). -> viết thành kết luận.
3. **Mục lục slide 2**. -> thay bằng tóm tắt kết luận.
4. **Quá nhiều màu/ font/ hiệu ứng.**
5. **Biểu đồ mặc định** (nhiều màu, lưới dày, chú giải xa). -> tô sáng một điểm.
6. **Ảnh stock chung chung**, logo méo, ảnh mờ.
7. **Chữ trên ảnh không có lớp phủ**; dấu tiếng Việt nhoè.
8. **Số liệu không nguồn/ bịa**.
9. **Chữ nhỏ để "nhét vừa"**. -> bớt nội dung, không giảm cỡ.
10. **Slide "Cảm ơn"/ "Hỏi đáp" trống** thay vì hành động + liên hệ.
11. **Không nhất quán** vị trí tiêu đề, lề, màu qua các slide.
12. **Không kiểm trên màn hình/ máy chiếu thật**: màu nhạt, chữ nhỏ biến mất.
