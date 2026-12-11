---
name: accessibility-localization
description: "Tiếp cận (WCAG 2.2) và bản địa hoá: tương phản màu, mù màu, alt ảnh, bàn phím, form, chuyển động, phụ đề, PDF tiếp cận; dịch giao diện, giãn nở và tràn chữ, số nhiều, định dạng số/ ngày/ tiền theo locale, phông đủ dấu, RTL. Luôn dùng khi hỏi WCAG, accessibility, a11y, người khuyết tật, mù màu, alt text, dịch/ đa ngôn ngữ, localization, i18n."
---

# Accessibility & Localization

Thiết kế tốt phải **dùng được bởi người nhìn kém, mù màu, dùng bàn phím, trình đọc màn hình, đọc chậm, lớn tuổi** và **đúng ngôn ngữ, quy ước của người đọc**. Hai việc này chung một tinh thần: không giả định người dùng giống mình. Làm từ đầu thì rẻ, sửa sau thì đắt. Skill này là lớp kiểm và nguyên tắc dùng chung cho mọi skill khác: `ui-app-design` (audit trang web: vùng chạm, nhãn, heading), `web-landing-design`, `data-infographic` (biểu đồ không chỉ dựa vào màu), `presentation-deck-design`, `editorial-layout` (PDF), `signage-environmental` (biển, chữ nổi), `motion-design` (giảm chuyển động), `video-storyboard` (phụ đề), `typography-lettering` (phông đủ dấu).

## Khi nào đọc file nào
- Tiếp cận: WCAG 2.2 theo nhóm việc thiết kế, màu, chữ, bố cục, tương tác, form, media, PDF, in và không gian, kiểm thử với người thật, pháp lý: `references/accessibility.md`
- Bản địa hoá: chuỗi, biến, số nhiều, định dạng theo locale, giãn nở, phông và hệ chữ, RTL, văn phong Việt - Anh, thuật ngữ, quy trình dịch: `references/localization.md`
- Nội dung dễ hiểu: viết rõ, alt ảnh, chữ liên kết, thông báo lỗi, phụ đề, văn bản cho người lớn tuổi: `references/inclusive-content.md`
- Công cụ: `scripts/a11y.py`; mẫu: `assets/palette.example.json`, `assets/strings.example.json`, `assets/content.example.md`

## Quy trình
1. **Xác định phạm vi**: sản phẩm gì (web/app/PDF/in/video/biển), mức mục tiêu (thường WCAG 2.2 AA), ngôn ngữ và thị trường (vi, en, khác; có RTL/ CJK?), người dùng đặc thù (người lớn tuổi, vùng sâu, màn hình nhỏ, mạng chậm).
2. **Nền móng thiết kế**: bảng màu qua `contrast --palette` và `cvd` (chọn sẵn cặp chữ/ nền đạt), cỡ chữ cơ bản >= 16 px (web/app), khung chữ co giãn được, trạng thái không chỉ bằng màu, phông đủ dấu cho mọi ngôn ngữ dự kiến.
3. **Thiết kế có tính đến dịch**: chừa chỗ giãn 30-40% (vi -> en ngắn hơn nhưng en -> de/fr/vi dài hơn), không chữ trong ảnh, nút co theo chữ, không ghép câu từ mảnh.
4. **Nội dung**: tiêu đề rõ cấp, chữ link nói đích đến, alt cho ảnh có ý nghĩa, thông báo lỗi nói cách sửa, câu ngắn; `text noidung.md`.
5. **Chuỗi đa ngôn ngữ**: gom chữ giao diện vào `strings.json` (khoá, nguồn, bản dịch, bề rộng khung `max_px`, giá trị mẫu), `strings --fit --png` -> lỗi biến, plural, số/ tiền sai kiểu, thiếu dấu, tràn khung thật; `pseudo` trước khi có bản dịch để bắt chữ viết cứng và chỗ tràn.
6. **Kiểm**: chạy script + `ui-app-design audit` cho trang; thử bàn phím (Tab, Enter, Esc), phóng to 200%/ 400% (reflow), trình đọc màn hình (NVDA/ VoiceOver/ TalkBack), chế độ tối/ tương phản cao, điện thoại thật ngoài nắng; người bản ngữ đọc bản dịch trên giao diện thật.
7. **Giao**: bảng màu đã kiểm, báo cáo (ma trận tương phản, mô phỏng mù màu, báo cáo chuỗi), danh sách vấn đề còn lại + mức ưu tiên, tệp chuỗi, bảng thuật ngữ, hướng dẫn viết alt/ phụ đề cho người vận hành nội dung.

## Nguyên tắc cốt lõi
- **Tương phản đủ**: chữ thường >= 4,5:1, chữ lớn và thành phần giao diện/ đồ hoạ >= 3:1 (AA); chữ phụ màu xám nhạt là lỗi phổ biến nhất.
- **Không chỉ dùng màu**: lỗi, trạng thái, chú giải biểu đồ, link trong đoạn văn cần thêm chữ, biểu tượng, gạch chân, hoa văn.
- **Co giãn được**: chữ phóng 200% không mất nội dung; bố cục tái chảy ở 320 px; không khoá chiều cao khung chữ.
- **Thao tác được bằng mọi cách**: bàn phím, trình đọc màn hình, giọng nói; vùng chạm >= 24 px (WCAG 2.2) và nên 44-48 px; tiêu điểm nhìn thấy rõ.
- **Cấu trúc có nghĩa**: tiêu đề theo cấp, thứ tự đọc logic, nhãn cho ô nhập, ngôn ngữ trang (`lang="vi"`), PDF có thẻ.
- **Chuyển động có kiểm soát**: tôn trọng `prefers-reduced-motion`, không nhấp nháy > 3 lần/ giây, có nút dừng cho nội dung tự chạy > 5 giây.
- **Media có thay thế**: phụ đề cho video có tiếng, bản ghi lời cho âm thanh, alt cho ảnh, mô tả dài cho biểu đồ.
- **Chuỗi tách khỏi mã và thiết kế**: không chữ trong ảnh, không ghép câu, biến có tên, số nhiều theo quy tắc từng ngôn ngữ, định dạng số/ ngày/ tiền theo locale (vi: 1.250.000 ₫, 3,5; en: VND 1,250,000).
- **Tiếng Việt đúng chuẩn**: Unicode NFC, đủ dấu (không viết không dấu trên giao diện), phông hiển thị dấu chồng đẹp, ngắt dòng không tách âm tiết.
- **Bản dịch là thiết kế lại**: dịch nghĩa và giọng, không dịch từng chữ; người bản ngữ duyệt trên giao diện thật; bảng thuật ngữ nhất quán.
- **Kiểm tự động chỉ bắt một phần** (ước khoảng 30-40% lỗi): luôn có thử nghiệm thủ công và với người dùng thật. Không tuyên bố "đạt chuẩn WCAG" khi chưa kiểm đủ tiêu chí.

## Công cụ (`scripts/a11y.py`, chỉ thư viện chuẩn)
```
py scripts/a11y.py contrast "#8A8A85" "#F3EBDD"
py scripts/a11y.py contrast --palette assets/palette.example.json --out out --png
py scripts/a11y.py cvd assets/palette.example.json --out out --png
py scripts/a11y.py cvd trang.html --out out        # hoặc ảnh .png/.jpg, .svg
py scripts/a11y.py strings assets/strings.example.json --out out --fit --png
py scripts/a11y.py pseudo assets/strings.example.json --out strings.pseudo.json
py scripts/a11y.py text assets/content.example.md
```
- **contrast**: tỉ lệ WCAG 2.x, đạt/ trượt từng mức, gợi ý màu chữ gần nhất đạt (giữ sắc độ, đổi độ sáng OKLab); `--palette` ra ma trận mọi cặp chữ/ nền (cặp < 3:1 làm mờ).
- **cvd**: mô phỏng mù đỏ/ lục/ lam/ đơn sắc (Machado 2009, mức nặng nhất). Bảng màu: báo cặp gần trùng (khoảng cách OKLab < 0,06) và cặp chỉ khác sắc mà cùng độ sáng. Trang/ ảnh: ảnh 5 ô so sánh.
- **strings**: khoá có `vi`, `en`…, `max` (ký tự), `max_px` + `lines` (khung thật), `sample` (giá trị biến, `_n` cho plural), `link`, `note`; toàn tệp có `source`, `locales`, `font`, `glossary`, `allow_same`. Kiểm: thiếu bản dịch, biến/ thẻ không khớp, plural thiếu `other`/`one`, NFC, khoảng trắng, không dấu, số/ tiền/ ngày sai kiểu locale, tiếng Việt lọt vào bản Anh, thuật ngữ, chữ link mơ hồ, quá ký tự; `--fit` đo tràn bằng trình duyệt với phông thật; `strings.html/png` hiển thị mọi ngôn ngữ trong khung thật.
- **pseudo**: thêm locale `pseudo` (ký tự có dấu, dài thêm 35%, khung ⟦ ⟧, giữ nguyên biến/ thẻ) để thử giao diện trước khi có bản dịch.
- **text**: markdown/ văn bản: câu quá dài (đếm tiếng), đoạn dài, tiêu đề nhảy cấp, ảnh thiếu alt/ alt là tên tệp/ "hình ảnh…", chữ link "bấm vào đây", VIẾT HOA dài, viết tắt chưa giải thích, NFC.
- PNG và `--fit` cần Microsoft Edge + `py -m pip install playwright`. Mã thoát 1 khi có LỖI.

## Checklist trước khi giao
- [ ] Mọi cặp chữ/ nền đang dùng đạt mức mục tiêu (kể cả chữ phụ, placeholder, nút vô hiệu hoá có ghi rõ ngoại lệ, chữ trên ảnh).
- [ ] Thông tin không chỉ bằng màu; đã xem mô phỏng mù màu và bản đơn sắc.
- [ ] Chữ cơ bản >= 16 px (màn hình) / >= 9-10 pt (in đại chúng), phóng 200% không vỡ, vùng chạm đủ, tiêu điểm rõ.
- [ ] Tiêu đề đúng cấp, alt ảnh, chữ link rõ, nhãn form và lỗi có hướng dẫn sửa, `lang` đúng, PDF có thẻ và thứ tự đọc.
- [ ] Chuyển động tôn trọng giảm chuyển động; không nhấp nháy nguy hiểm; video có phụ đề.
- [ ] Chuỗi: không thiếu bản dịch, biến/ plural đúng, định dạng số/ ngày/ tiền theo locale, không tràn khung (đã thử pseudo + bản dịch thật), NFC, đủ dấu.
- [ ] Người bản ngữ đã duyệt bản dịch trên giao diện; bảng thuật ngữ cập nhật.
- [ ] Đã thử bằng bàn phím và một trình đọc màn hình; ghi rõ phần chưa kiểm, không tuyên bố đạt chuẩn khi chưa đánh giá đủ.
