---
name: business-documents
description: "Tài liệu doanh nghiệp A4: báo giá, proposal/ đề xuất, thư và công văn, biên bản họp/ nghiệm thu/ bàn giao, khung hợp đồng, đề nghị thanh toán, giấy tiêu đề (letterhead); bảng số, thuế GTGT, số tiền bằng chữ, chữ ký, thể thức hành chính, xuất PDF. Luôn dùng khi làm báo giá, công văn, biên bản, mẫu giấy tờ công ty."
---

# Business Documents

Tài liệu doanh nghiệp được đọc bởi người **bận, cần quyết định, và sẽ lưu lại làm bằng chứng**. Thiết kế tốt = người đọc tìm thấy *ai gửi, về việc gì, bao nhiêu tiền, cần làm gì, trước ngày nào* trong 30 giây - và mọi con số đúng. Đẹp đến sau rõ và chính xác. Dùng cùng: `brand-identity` (logo, màu, chữ), `editorial-layout` (tài liệu dài nhiều chương, hồ sơ năng lực, báo cáo thường niên), `presentation-deck-design` (khi cần trình bày thay vì gửi đọc), `data-infographic` (biểu đồ trong báo cáo), `typography-lettering` (phông đủ dấu), `accessibility-localization` (song ngữ, PDF tiếp cận), `email-design` (thư gửi kèm), `print-production` (in tiêu đề thư, phong bì).

## Khi nào đọc file nào
- Cấu trúc và nội dung từng loại (báo giá, đề xuất, thư/ công văn, biên bản, thoả thuận, đề nghị thanh toán, hồ sơ năng lực, báo cáo, mẫu biểu): `references/document-types.md`
- Trình bày: khổ và lề, lưới, chữ, bảng số, tiêu đề thư, đầu/ chân trang, thể thức hành chính, mẫu Word/ Google Docs, PDF: `references/layout-typography.md`
- Viết và soát: văn phong, số - tiền - ngày, số tiền bằng chữ, song ngữ, quy trình soát, lưu ý pháp lý (hoá đơn, chữ ký, con dấu, dữ liệu cá nhân): `references/writing-review.md`
- Công cụ: `scripts/dockit.py`; mẫu: `assets/quote.example.json`, `proposal.example.json`, `letter.example.json`

## Quy trình
1. **Brief** (thiếu mới hỏi): loại tài liệu, ai gửi - ai nhận - ai quyết định, mục đích (xin duyệt, chào giá, thông báo, ghi nhận), hành động mong muốn và hạn, số liệu gốc (bảng tính), nhận diện (logo, màu), ngôn ngữ, gửi PDF hay in/ ký tay.
2. **Cấu trúc trước, chữ sau**: chọn khung theo loại (xem `document-types.md`); kết luận/ con số chính ở nửa trên trang 1.
3. **Số liệu**: lấy từ nguồn gốc, không gõ lại bằng tay nếu tránh được; ghi rõ đơn vị tiền, thuế đã gồm hay chưa, hiệu lực.
4. **Viết spec** JSON -> `py scripts/dockit.py check spec.json` -> sửa LỖI/ CẢNH BÁO.
5. **Dựng**: `py scripts/dockit.py build spec.json --out out --png` -> HTML + PDF; đọc dòng "Ước lượng ngắt trang", xem PDF từng trang.
6. **Soát chéo**: người thứ hai đối chiếu tên, số, ngày, số tài khoản với nguồn; kiểm `expect_total`.
7. **Giao**: PDF (tên tệp `SoHieu_TenKhach_Ngay.pdf`), tệp nguồn; ghi phiên bản; nếu cần sửa trong Word/ Google Docs, chuyển khung sang mẫu có style (xem `layout-typography.md`).

## Nguyên tắc cốt lõi
- **Trang 1 trả lời 5 câu**: ai gửi, gửi ai, về việc gì, bao nhiêu/ quyết định gì, hạn nào.
- **Mỗi tài liệu có danh tính**: số hiệu, ngày, phiên bản, hiệu lực - để trích dẫn và tra lại.
- **Số phải đúng và tự kiểm được**: bảng có đơn giá x số lượng = thành tiền, cộng dọc ra tổng; thuế tách riêng; số tiền bằng chữ khớp số.
- **Bảng số**: số canh phải, chữ canh trái, cùng số chữ số thập phân, đơn vị ở tiêu đề cột, kẻ ngang mảnh, không kẻ dọc dày.
- **Một thứ bậc chữ**: tiêu đề tài liệu - tiêu đề mục - thân - chú thích; 1-2 phông, đủ dấu tiếng Việt; thân 10-11 pt (hành chính 13-14 pt).
- **Thương hiệu tiết chế**: logo một lần ở đầu, một màu nhấn; không nền màu toàn trang, không hình trang trí che chữ; in đen trắng vẫn đọc được.
- **Điều kiện rõ ràng, không giấu chữ nhỏ**: thanh toán, giao hàng, phạm vi/ ngoài phạm vi, hiệu lực - viết thành mục đánh số.
- **Chữ ký không đứng một mình**: khối ký cùng trang với ít nhất vài dòng nội dung; bảng không tách khỏi dòng tổng.
- **Không bịa**: tên, mã số thuế, số tài khoản, điều luật, số liệu - thiếu thì để trống có đánh dấu và hỏi; mẫu minh hoạ ghi "(minh hoạ)".
- **Khung trình bày, không phải tư vấn pháp lý**: hợp đồng, điều khoản phạt, thuế, hoá đơn cần người có chuyên môn rà soát; báo giá/ đề nghị thanh toán không thay hoá đơn.
- **PDF để gửi, tệp nguồn để sửa**: nhúng phông, đặt tiêu đề tệp, kiểm trên điện thoại.

## Công cụ (`scripts/dockit.py`, chỉ thư viện chuẩn; PDF cần Edge + playwright)
```
py scripts/dockit.py check assets/quote.example.json
py scripts/dockit.py build assets/quote.example.json --out out --png
py scripts/dockit.py words 74023200
```
- **Spec**: `type` (`quote` | `proposal` | `letter` | `minutes` | `agreement` | `payment`), `layout` (`admin` = thể thức hành chính: quốc hiệu, Times New Roman 13,5 pt, lề trái 30 mm; mặc định = kiểu thương hiệu), `lang` (`vi` | `en`), `currency` (mặc định `VND`; ngoại tệ 2 số lẻ), `org` {`name`, `address`, `phone`, `email`, `website`, `tax_code`, `logo`, `parent`}, `brand` {`primary`, `tint`, `font`, `heading_font`}, `doc` {`title`, `subtitle`, `number`, `date` YYYY-MM-DD, `valid_until`, `place`, `subject`, `meta`}, `to` {`name`, `contact`, `address`, `tax_code`, `also`}, `blocks`, `margins_mm` [trên, phải, dưới, trái], `footer_note`.
- **Khối**: `heading`, `text` (`lead`, `**đậm**`), `list`, `meta` (lưới nhãn - giá trị), `table`, `items` (bảng hàng: `qty`, `price`, `discount_pct`, `vat` từng dòng hoặc chung; `discount`/ `discount_pct` toàn đơn; `prices_include_vat`; `expect_total`), `terms`, `clauses` ("Điều 1." + khoản 1.1), `bank`, `note`, `signatures` (`parties`, `recipients` = "Nơi nhận"), `pagebreak`.
- **build**: HTML + PDF A4 có chân trang (tên đơn vị · số hiệu · Trang x/y); tự tính thành tiền, chiết khấu, thuế GTGT theo từng mức, tổng, **số tiền bằng chữ**; lặp tiêu đề bảng khi sang trang; đo phần tử tràn lề; ước lượng khối nào rơi trang nào, cảnh báo chữ ký một mình một trang/ dòng tổng tách khỏi bảng; `--png` thêm ảnh xem thử (dòng chảy liên tục).
- **check**: trường bắt buộc theo loại, ngày sai dạng/ hết hiệu lực, MST - điện thoại - email lạ, chỗ chưa điền (`[...]`, TODO, xxx, ....), NFC, số lượng/ đơn giá/ chiết khấu vô lý, mức thuế lạ, thiếu thuế, tổng khác `expect_total`, thiếu điều khoản/ chữ ký/ thông tin chuyển khoản, bảng lệch cột, màu thương hiệu thiếu tương phản.
- **words**: đọc số thành chữ ("Bảy mươi tư triệu không trăm hai mươi ba nghìn hai trăm đồng").
- Script không biết quy định thuế hiện hành, không kiểm tính pháp lý, không phát hành hoá đơn.

## Checklist trước khi gửi
- [ ] Trang 1: người gửi, người nhận, việc gì, số tiền/ quyết định, hạn - thấy ngay.
- [ ] Số hiệu, ngày, hiệu lực, phiên bản đúng; tên tệp theo quy ước.
- [ ] Tên công ty, người nhận, chức danh, MST, địa chỉ đối chiếu với nguồn chính thức.
- [ ] Từng dòng: SL x đơn giá = thành tiền; tổng khớp bảng tính gốc; thuế đúng mức hiện hành; số tiền bằng chữ khớp.
- [ ] Điều khoản thanh toán, giao hàng, phạm vi, ngoài phạm vi, hiệu lực có mặt và không mâu thuẫn nhau.
- [ ] Số tài khoản, tên chủ tài khoản đối chiếu từng chữ số.
- [ ] Không còn chỗ trống, chữ mẫu, example.com, ghi chú nội bộ.
- [ ] Ngắt trang: bảng không mồ côi dòng tổng, chữ ký không một mình, tiêu đề mục không cuối trang.
- [ ] PDF mở được trên điện thoại, phông đủ dấu, in đen trắng vẫn rõ.
- [ ] Nội dung pháp lý/ thuế đã có người có chuyên môn xem; người có thẩm quyền đã duyệt trước khi ký.
