---
name: design-handoff
description: "Bàn giao thiết kế cho lập trình và soát bản dựng: dọn file Figma, spec và redline (kích thước, khoảng cách, màu, chữ), trạng thái, điểm ngắt, token, xuất asset @1x/@2x/@3x, tài liệu bàn giao, so bản web/ app đã dựng với thiết kế và ghi lỗi giao diện. Luôn dùng khi handoff, giao file cho dev, design QA."
---

# Bàn giao thiết kế cho lập trình

Một thiết kế chỉ có giá trị khi được dựng đúng. Bàn giao tốt trả lời trước những câu hỏi lập trình viên sẽ hỏi: cái này co giãn thế nào, khi rỗng/ lỗi/ đang tải thì ra sao, chữ chính xác là gì, giá trị này là token nào.

Skill này đi sau `ui-app-design`/ `web-landing-design` (thiết kế) và đi cùng `accessibility-localization` (tiếp cận, đa ngôn ngữ), `icon-system` (icon), `motion-design` (chuyển động).

## Quy trình

1. **Hỏi bối cảnh**: nền tảng (web, iOS, Android), có hệ thống thiết kế/ thư viện thành phần chưa, công cụ (Figma, HTML nguyên mẫu), ai dựng, hạn, phạm vi đợt này.
2. **Dọn tệp thiết kế** - xem `references/handoff-prep.md`: đặt tên, tách trang "Sẵn sàng dựng", dùng thành phần và token thay giá trị rời, bố cục tự co.
3. **Phủ đủ trạng thái và điểm ngắt**: mỗi màn hình có mặc định - đang tải - rỗng - lỗi (và thành công nếu có); mỗi thành phần tương tác có rê chuột - tiêu điểm - nhấn - vô hiệu; ít nhất bố cục điện thoại và máy tính.
4. **Đo và soát** (khi có trang HTML/ nguyên mẫu): `handoff.py inspect` ra bảng thông số, ảnh đánh số, kiểm kê màu - chữ - khoảng cách và cảnh báo.
5. **Xuất và soát tài sản**: `handoff.py assets`.
6. **Viết tài liệu bàn giao**: điền `handoff.json` (mẫu `assets/handoff.example.json`), chạy `handoff.py doc` để lint và dựng `handoff.html` - xem `references/spec-writing.md`.
7. **Đi qua cùng lập trình viên** (30-45 phút), ghi câu hỏi mở kèm người trả lời và hạn.
8. **Soát bản dựng** (design QA) theo tiêu chí nghiệm thu, ghi lỗi có ảnh và mức độ - xem `references/design-qa.md`.

## Script

```bash
# Đo trang đã dựng/ nguyên mẫu (cần Edge + playwright)
py scripts/handoff.py inspect assets/sample-page.html --out out --select "h1,.card,.btn,input" --width 1280 --base 4
# -> out/spec.html (bảng thông số + kiểm kê), redline.png (ảnh đánh số), spec.json, tokens.suggested.json

# Soát thư mục tài sản xuất
py scripts/handoff.py assets export/ --max-kb 300

# Lint + dựng tài liệu bàn giao
py scripts/handoff.py doc assets/handoff.example.json --out out
```

`inspect` báo:
- **LỖI**: tương phản chữ dưới 4,5:1 (3:1 với chữ lớn), vùng bấm dưới 24x24 px, trang cuộn ngang ở 390 px.
- **CẢNH BÁO**: khoảng cách lệch thang (`--base`, mặc định 4), hơn 8 cỡ chữ, hơn 2 họ phông, màu gần trùng, ảnh thiếu `alt`, ô nhập không nhãn, nút không tên, chữ dưới 12 px, giãn dòng chật.
- **THÔNG TIN**: vùng bấm dưới 44x44, quá nhiều bậc khoảng cách/ bo/ bóng.

`--select` nhận bộ chọn CSS cách nhau dấu phẩy; mỗi bộ chọn đo tối đa 3 phần tử, tổng 24. Số đo là giá trị trình duyệt tính ra ở bề rộng `--width` - đo thêm ở bề rộng khác nếu bố cục đổi.

`doc` lint: trường bắt buộc, liên kết tệp thiết kế, điểm ngắt, trạng thái từng màn hình (ghi `states_na` cho trạng thái không áp dụng), ghi chú tiếp cận, chữ giữ chỗ (lorem ipsum, TODO), trạng thái thành phần, câu hỏi mở chưa có người trả lời, tiêu chí nghiệm thu.

## Giới hạn - nói rõ với người dùng

- `inspect` đo **trang HTML**, không đọc tệp Figma/ Sketch. Với tệp thiết kế, dùng chế độ dành cho lập trình của công cụ đó; skill này lo phần chuẩn bị, tài liệu và soát bản dựng.
- Kiểm tự động không thay việc thử bằng bàn phím, trình đọc màn hình, thiết bị thật. Tương phản trên nền ảnh/ chuyển màu không được tính.
- `tokens.suggested.json` là **kiểm kê**, chưa phải bộ token: cần người đặt tên và gom lại (xem skill `design-system` nếu có).
- Không bịa thông số: giá trị nào chưa quyết thì ghi vào câu hỏi mở, không đoán.

## Kiểm trước khi giao

- [ ] Mỗi màn hình: mặc định, đang tải, rỗng, lỗi (hoặc ghi rõ không áp dụng)
- [ ] Thành phần tương tác: rê chuột, tiêu điểm, nhấn, vô hiệu
- [ ] Ít nhất hai điểm ngắt, có ghi chú cái gì co, cái gì xuống dòng, cái gì ẩn
- [ ] Nội dung thật, đủ dấu; trường hợp chữ dài, số lớn, tên dài
- [ ] Giá trị là token; ngoại lệ được ghi chú
- [ ] Bảng nội dung chữ có khoá, kèm thông báo lỗi
- [ ] Ghi chú tiếp cận: thứ tự tiêu điểm, tên truy cập, tiêu đề, vùng chạm
- [ ] Tài sản xuất đúng tên, đủ mật độ, đã nén
- [ ] Tiêu chí nghiệm thu, câu hỏi mở có người trả lời và hạn
- [ ] Đã đi qua cùng lập trình viên; có nhật ký thay đổi

## Tài liệu tham khảo

- `references/handoff-prep.md` - dọn tệp, trạng thái, điểm ngắt, token, tài sản xuất
- `references/spec-writing.md` - viết thông số, tương tác, nội dung chữ, tiếp cận, cấu trúc `handoff.json`
- `references/design-qa.md` - buổi đi qua, soát bản dựng, ghi lỗi, quản lý thay đổi
