---
name: certificate-voucher-design
description: "Giấy chứng nhận, giấy khen, chứng nhận hoàn thành khoá học, phiếu quà tặng (voucher), coupon, thẻ tích điểm, vé sự kiện có cuống/ QR; in hàng loạt tên và số hiệu từ Excel/ CSV, chống làm giả. Luôn dùng khi làm certificate, giấy khen, voucher, phiếu giảm giá, vé."
---

# Giấy chứng nhận, voucher và vé

Ba loại ấn phẩm này giống nhau ở một điểm: **mỗi tờ là một cam kết có giá trị riêng** - công nhận một người, một khoản tiền, một chỗ ngồi. Vì vậy ngoài việc đẹp, chúng phải **đúng từng tờ** (tên, số, mã), **khó nhầm - khó giả**, và in được hàng loạt từ một danh sách.

Nền chung: `design-foundations`. Chữ trang trọng: `typography-lettering`. Thiệp mời, thẻ tên, backdrop: `event-invitation-design`. Tài liệu doanh nghiệp, công văn: `business-documents`. Giấy, gia công, xuất tệp in: `print-production`. Soát chữ trước khi in: `copy-editing-vi`.

## Quy trình

1. **Xác định loại và giá trị** - tờ giấy này chứng nhận/ đổi được gì, ai cấp, ai nhận, giữ bao lâu, có ai muốn làm giả không? Mức giá trị quyết định mức kiểm soát (số hiệu, mã, giấy).
2. **Chốt nội dung cố định và phần thay đổi** - viết mẫu chữ với các trường `{name}`, `{serial}`…; xem `references/certificate-design.md` hoặc `references/voucher-ticket-design.md`.
3. **Làm sạch danh sách** - CSV UTF-8, mỗi người/ phiếu một dòng; `names` chuẩn hoá họ tên; `serial` cấp số/ mã; **người nhận hoặc người phụ trách xác nhận tên**.
4. **Thiết kế mẫu** - khổ, thứ bậc, khung, màu; thử với **tên ngắn nhất và dài nhất** trong danh sách.
5. **Soát** - `check` mẫu + danh sách cho tới khi hết LỖI.
6. **Dựng và xem từng trang lạ** - `build`; mở các trang bị cảnh báo co chữ/ tràn; in thử một tờ cỡ thật.
7. **In, hoàn thiện, phát** - ký, đóng dấu, cắt, đánh số, đối chiếu sổ; xem `references/variable-data-production.md`.

## Script

`scripts/certkit.py` (Python 3.8+; `build` cần Playwright + Microsoft Edge).

```
py scripts/certkit.py check assets/certificate.example.json --data assets/learners.example.csv
py scripts/certkit.py build assets/certificate.example.json --data assets/learners.example.csv --out out/gcn
py scripts/certkit.py build assets/voucher.example.json --data assets/gifts.example.csv --out out/voucher
py scripts/certkit.py build assets/ticket.example.json --data assets/seats.example.csv --out out/ve --split
py scripts/certkit.py names danh-sach.csv --col name --out danh-sach-chuan.csv
py scripts/certkit.py serial --prefix GCN-2026- --count 50 --out so.csv
py scripts/certkit.py serial --random 8 --prefix QT- --data khach.csv --col code --out khach-co-ma.csv
```

**Spec JSON** - chung: `type` (`certificate` | `voucher` | `ticket`), `size` (`A4L`, `A4P`, `A5L`, `A5P`, `DL`, `VOUCHER`, `TICKET` hoặc `RxC` mm), `style` (`classic` | `modern`), `bleed` (mm), `colors` (`paper`, `ink`, `accent`), `org`, `logo`, `qr_dir`. Mọi trường chữ nhận `{cột}` lấy từ CSV.
- `certificate`: `title`, `preline`, `name`, `body`, `date_place`, `signers[]` (`role`, `name`), `serial`, `verify`.
- `voucher`: `headline`, `value`, `name` (người được tặng, tuỳ chọn), `terms[]`, `valid_from`, `valid_to` (dd/mm/yyyy), `code`, `contact`.
- `ticket`: `event`, `datetime`, `venue`, `seat`, `price`, `note`, `serial`, `stub` (bề rộng cuống mm, 0 = không cuống).

**Lệnh**
- **check** - trường bắt buộc theo loại; `{trường}` không có cột CSV; ô trống; số hiệu/ mã trùng; tên viết toàn hoa/ thường, thừa khoảng trắng, có số, chỉ một từ, tên trùng; chỗ chưa điền; hạn dùng sai/ đã qua; mã phiếu chạy liên tiếp; tương phản; tên giấy dùng từ của văn bằng; thiếu người ký, điều kiện. Thoát mã 1 khi có LỖI.
- **build** - `all.pdf` (mỗi dòng một trang, đã cộng tràn lề), `all.html`, `preview.png`; `--split` thêm `rieng/<số hiệu>.pdf`; `--limit N` dựng thử N dòng đầu. Tên/ tiêu đề dài **tự co cỡ chữ** cho vừa một dòng; báo trang co dưới 75%, trang vẫn tràn, nội dung chạm phần chân.
- **names** - chuẩn hoá họ tên: NFC, bỏ khoảng trắng thừa, viết hoa chữ đầu mỗi từ; in từng thay đổi để soát.
- **serial** - số liên tiếp có tiền tố và độ rộng, hoặc mã ngẫu nhiên (`--random N`, bảng chữ bỏ 0 O 1 I L); ghi thành cột mới của CSV; không ghi đè cột đã có số trừ khi `--force`.

Script **không** vẽ chữ ký, con dấu, mã QR hay hoa văn bảo an; không xếp nhiều phiếu lên một tờ in (xưởng in hoặc `print-production`); không gửi email. Mã QR: đặt ảnh do công cụ tin cậy tạo vào `qr_dir` với tên `<số hiệu>.png`.

## Nguyên tắc

- **Tên người là nhân vật chính** của giấy chứng nhận: lớn nhất sau tên giấy, đúng từng dấu. Sai tên là lỗi nặng nhất và hay gặp nhất.
- **Một thứ bậc rõ**: ai cấp → giấy gì → cho ai → vì điều gì → khi nào, ai ký. Voucher: giá trị → dùng ở đâu → hạn → mã.
- **Trang trọng bằng khoảng trống và chữ**, không bằng số lượng hoa văn. Một khung, một màu nhấn, hai phông.
- **Thiết kế cho tên dài nhất.** Danh sách thật luôn có tên 6-7 từ; chữ tự co chỉ là lưới an toàn.
- **Mỗi tờ một số.** Số hiệu/ mã là thứ nối tờ giấy với sổ theo dõi - thiếu nó thì không tra cứu, không cấp lại, không chống dùng lại được.
- **Không giả chữ ký, con dấu.** Chừa chỗ ký/ đóng dấu thật; chữ ký quét chỉ dùng khi chính người ký đồng ý bằng văn bản.
- **Không dùng tên văn bằng nhà nước** ("bằng tốt nghiệp", "văn bằng"…) cho giấy của khoá học/ sự kiện; không mô phỏng quốc huy, mẫu văn bằng, tiền, hoá đơn. Thông tin chung, không phải tư vấn pháp lý.
- **Voucher nói rõ điều kiện** ngay trên phiếu: dùng cho gì, hạn ngày cụ thể, một lần hay nhiều lần, không đổi tiền mặt.
- **Danh sách là dữ liệu cá nhân**: chỉ giữ cột cần in, không gửi cả danh sách cho người không cần.

## Kiểm trước khi giao

- [ ] `check` hết LỖI; mọi CẢNH BÁO đã xem.
- [ ] Tên trong danh sách đã được người nhận/ người phụ trách xác nhận; đã soát tay tên lạ.
- [ ] Đã mở trang có tên dài nhất, ngắn nhất và mọi trang bị báo co chữ.
- [ ] Số hiệu/ mã không trùng, có sổ đối chiếu lưu riêng; mã voucher không đoán được.
- [ ] Ngày, chức danh, tên người ký, tên khoá/ sự kiện đúng; chính tả đã soát.
- [ ] Voucher: giá trị, điều kiện, hạn, nơi dùng đủ; vé: giờ, địa điểm, chỗ, số vé ở cả thân và cuống.
- [ ] In thử một tờ cỡ thật trên giấy thật; mã QR (nếu có) quét được từ bản in.
- [ ] Tệp in có tràn lề, đúng khổ; đã thống nhất với xưởng cách cắt, đánh số, răng cưa.

## Tài liệu

- `references/certificate-design.md` - loại giấy, nội dung và lời văn, khổ, thứ bậc, khung viền, chữ, tên dài, chữ ký - dấu, số hiệu và xác thực, giấy và gia công.
- `references/voucher-ticket-design.md` - phiếu quà tặng, coupon, thẻ tích điểm; vé và cuống; mã, hạn dùng, điều kiện; chống gian lận ở mức thiết kế.
- `references/variable-data-production.md` - chuẩn bị danh sách, họ tên tiếng Việt, cấp số và mã, dựng hàng loạt, soát, in - cắt - đánh số, phát bản điện tử, lưu sổ.
