---
name: typography-lettering
description: "Chữ và lettering cho tiếng Việt: kiểm font đủ dấu (186 ký tự), chọn và ghép font, thang cỡ chữ, specimen, kerning, logotype/ lettering, nạp font web và subset, giấy phép font. Luôn dùng khi chọn font, kiểm font tiếng Việt (kể cả tệp font hay logo người dùng đưa sẵn), nhận diện/ tìm font tương tự, ghép font, vẽ chữ logo."
---

# Typography & Lettering

Chữ là hình ảnh của giọng nói. Với tiếng Việt, **dấu thanh và dấu mũ** là phần khó nhất: dấu chồng ("Ể", "Ặ", "Ỗ"), dấu bị cắt, font thiếu glyph rơi về font khác. Skill này đi sâu hơn `design-foundations/references/typography.md` (cơ bản: danh sách font, cặp font, thang cỡ). Skill ứng dụng: `brand-identity` (logotype), `event-invitation-design` (thiệp), `packaging-design` (nhãn), `social-visual-design`, `web-landing-design`.

## Khi nào đọc file nào
- Dấu tiếng Việt, tiêu chí chọn font, line-height cho dấu, chữ hoa, lỗi Unicode, hyphen/ngắt dòng, số/tiền/ngày, dự phòng font: `references/vietnamese-type.md`
- Thiết kế logotype và lettering: cấu trúc chữ, kerning thủ công, chỉnh quang học, thiết kế dấu, chữ viết tay/ thư pháp, quy trình dựng bằng SVG: `references/lettering.md`
- Nạp font web, subset, variable font, in ấn/outline, PDF, giấy phép, đặc tính OpenType: `references/web-print-licensing.md`
- Công cụ: `scripts/typetool.py` (vncheck, specimen, pair, scale); lưới lettering mẫu có vùng dấu: `assets/lettering-grid.svg`

## Quy trình (theo thứ tự)
1. **Brief gọn** (một lượt, thiếu mới hỏi): chữ dùng để làm gì (tiêu đề, đoạn dài, logo, nhãn, poster), ở đâu (web, in, màn hình nhỏ, bảng hiệu), giọng/ cá tính (ấm, sang, trẻ, trang nghiêm), nội dung thật (đoạn mẫu có dấu), giới hạn giấy phép/ ngân sách, font đã có.
2. **Chọn ứng viên 3-5 font** theo vai trò và cá tính (`design-foundations/references/typography.md`), ưu tiên font **đủ dấu tiếng Việt** và có nhiều weight.
3. **Kiểm đủ dấu bằng script**, không đoán:
   ```
   py scripts/typetool.py vncheck duong-dan/font.ttf
   py scripts/typetool.py vncheck --system --filter segoe       # liệt kê font hệ thống đủ dấu
   ```
   Thiếu chữ nào thì loại hoặc ghép với font dự phòng đủ dấu.
4. **Xem specimen có dấu chồng** (đây mới là phép thử thật): `py scripts/typetool.py specimen font1.ttf font2.ttf --out mau.html --png`. Nhìn: dấu chồng ở line-height 1.0/1.15/1.3, chữ hoa giãn, kerning tắt/bật, cỡ nhỏ, số, đoạn văn.
5. **Thử cặp font** trên nội dung thật: `py scripts/typetool.py pair --heading "Playfair Display" --body "Be Vietnam Pro" --out cap.html --png`.
6. **Chốt hệ chữ**: tối đa 2 họ; thang cỡ chữ (`typetool.py scale`), line-height/ tracking theo vai trò; ghi vào tokens (`brand-identity`).
7. **Logotype/ lettering** (nếu cần): theo `lettering.md`: phác -> dựng SVG -> kerning thủ công -> thử nhỏ/ một màu -> outline.
8. **Giao**: tệp font + giấy phép, hoặc outline; CSS (`@font-face`, `unicode-range`, fallback); bảng cỡ chữ; checklist.

## Nguyên tắc cốt lõi
- **Kiểm bằng nội dung thật.** Thử trên chính tên, địa chỉ, câu của dự án, cùng chuỗi "Ắ Ệ Ữ Ợ Ẳ ắ ệ ữ ợ ẳ". Lorem ipsum không bộc lộ lỗi dấu.
- **Đủ dấu chưa là đẹp.** Font có đủ glyph vẫn có thể đặt dấu xấu (dấu chồng chạm, dấu mũ-móc lệch). Nhìn specimen.
- **Dấu cần không gian.** Headline có dấu chồng: line-height >= 1.15 (tiêu đề nhiều dòng), padding trên cho dòng đầu, không `overflow:hidden` sát chữ, không dùng `line-height` dưới 1.1.
- **Một họ, nhiều weight** thường tốt hơn hai họ na ná; ghép phải **khác rõ** (serif + sans) hoặc cùng họ.
- **Kerning là thủ công khi cần.** Tiêu đề lớn, logo: nhìn từng cặp chữ, chỉnh theo thị giác (khoảng trắng bằng nhau), không tin tuyệt đối vào kerning tự động.
- **Chữ hoa tiếng Việt khó đọc hơn** (dấu cao): nhãn ALL CAPS cần giãn 0.08-0.14em, cỡ >= 7 pt in / 12 px web, line-height rộng.
- **Chọn font theo vai trò**: đoạn dài cần font dễ đọc, x-height vừa, nét đều; display/ tiêu đề mới được cá tính; chữ viết tay chỉ cho tên/ lời chào lớn, không cho thông tin.
- **Giấy phép là một phần của thiết kế.** Font mở (SIL OFL: Google Fonts) dùng thương mại được; font thương mại cần giấy phép đúng phạm vi (in, web, ứng dụng, logo). Không hứa "dùng miễn phí" nếu chưa đọc giấy phép (`typetool.py vncheck` in dòng bản quyền để đọc).
- **Logotype phải outline.** Chữ trong logo chuyển thành đường dẫn; nếu để chữ sống, phải đóng gói font.
- **Hạn chế = nhận diện.** Hai họ, ba cỡ chính, ba weight; càng nhiều lựa chọn càng ít cá tính.
- **Unicode đúng**: lưu NFC (dấu dựng sẵn), không NFD (tách dấu) trừ khi cần; chuẩn hoá văn bản nhập (`unicodedata.normalize("NFC", s)`).

## Công cụ (`scripts/typetool.py`, chỉ thư viện chuẩn)
```
py scripts/typetool.py vncheck  font.ttf [font2.otf ...]       # 186 ký tự có dấu: đủ/ thiếu; variable; GPOS/kern; bản quyền
py scripts/typetool.py vncheck  --system [--filter ten]        # font hệ thống đủ dấu
py scripts/typetool.py specimen a.ttf b.ttf --out mau.html --png
py scripts/typetool.py pair --heading "Tên họ hoặc file" --body "Tên họ hoặc file" --out cap.html --png
py scripts/typetool.py scale --base 16 --ratio 1.25 --steps 8  # thang cỡ chữ + biến CSS
```
- Đọc TTF/OTF/TTC; WOFF/WOFF2 phải giải nén. Tên họ font Google (ví dụ "Playfair Display") dùng được ở `pair` khi có mạng.
- `specimen` cần Microsoft Edge + `py -m pip install playwright` cho `--png`.
- Muốn outline chữ hoặc subset font: dùng `fonttools` (người dùng tự cài: `pip install fonttools`) hoặc Inkscape; xem `web-print-licensing.md`.

## Checklist trước khi giao
- [ ] Font đã qua `vncheck`: đủ 186 ký tự (hoặc có font dự phòng đủ dấu).
- [ ] Đã xem specimen: dấu chồng không chạm, không cắt ở line-height dùng thật; chữ hoa giãn đọc được.
- [ ] Tối đa 2 họ font; thang cỡ chữ rõ; body >= 16 px web / >= 9 pt in; chữ nhỏ >= 12 px / 7 pt.
- [ ] Line-height đúng vai trò (tiêu đề dấu chồng >= 1.15; thân 1.5-1.65); tracking chữ hoa +0.08-0.14em.
- [ ] Logotype: đã kerning thủ công, thử 16 px / 20 mm / một màu, đã outline.
- [ ] Web: `@font-face` có `unicode-range` vietnamese, `font-display: swap`, fallback đủ dấu; font nhẹ (WOFF2, subset).
- [ ] In: font nhúng hoặc outline; font biến thiên kiểm tra khi xuất PDF (có thể thành Type 3).
- [ ] Giấy phép dùng thương mại (web/in/logo/app) đã xác nhận; đã ghi nguồn font.
- [ ] Văn bản NFC; không ký tự lạ; số/tiền/ngày định dạng nhất quán.
