---
name: proofreading-pre-press
description: "Soát bông (đọc bông) bản đã dàn trang trước khi in hoặc phát hành: đối chiếu bản thảo với bản dàn, lỗi chữ, ngắt dòng, dòng goá/ mồ côi, số trang, mục lục, hình/ bảng, ký hiệu sửa bông, phiếu duyệt in. Luôn dùng cho sách, tạp chí, kỷ yếu, catalogue, PDF sắp in."
---

# Soát bông trước khi in

Soát bông là **lưới cuối cùng**: sau nó là máy in, và lỗi trở thành hàng nghìn bản không sửa được. Việc của người đọc bông không phải làm cho văn hay hơn - việc đó đã xong ở khâu biên tập - mà là bảo đảm **bản dàn đúng với bản đã duyệt** và **không còn lỗi lọt**. Sửa càng ít càng tốt: mỗi chữ thêm vào ở vòng bông có thể xô dòng, xô trang, và sinh lỗi mới.

Liên quan: `copy-editing-vi` (biên tập câu chữ, quy ước viết - làm **trước** skill này), `editorial-layout` (dàn trang, sửa lỗi dàn trang), `print-production` (tràn lề, CMYK, độ phân giải, checklist nhà in), `book-cover-design` (bìa, gáy, ISBN), `typography-lettering`, `business-documents`.

## Soát bông khác biên tập ở đâu

| | Biên tập câu chữ | Soát bông |
|---|---|---|
| Làm trên | Bản thảo (Word, Docs) | **Bản đã dàn** (PDF, bản in thử) |
| So với | Ý tác giả, quy ước | **Bản thảo đã duyệt** + bảng quy ước |
| Được sửa | Câu, từ, cấu trúc nhỏ | Chỉ **lỗi**; thay đổi lớn hơn một từ phải hỏi |
| Chi phí một thay đổi | Thấp | Cao: xô dòng, xô trang, mục lục, tham chiếu |
| Tìm thêm | - | Lỗi **do dàn trang sinh ra**: rơi chữ, vỡ dấu, ngắt dòng, goá/ mồ côi, số trang |

## Quy trình

1. **Nhận gói**: PDF bản dàn (đúng phiên bản, có số vòng), bản thảo đã duyệt cuối, bảng quy ước biên tập, danh sách sửa của vòng trước (nếu là bông 2). Hỏi: hạn, ai gom sửa, **nội dung đã đóng băng chưa**.
2. **Máy trước**: `check` (lỗi cơ học và dàn trang) và `compare` (rơi chữ, lệch số liệu so với bản thảo). Kết quả là danh sách **nghi vấn** để người kiểm, không phải kết luận.
3. **Đọc bằng mắt, nhiều lượt** - mỗi lượt một việc (xem `references/proofreading-method.md`): chữ → số và tên riêng → đề mục, mục lục, số trang → hình, bảng, chú thích → bìa và các trang đầu/ cuối.
4. **Ghi sửa** rõ ràng: mỗi lỗi một ghi chú trên PDF hoặc một dòng trong danh sách (`check --csv` → `sheet`): trang, dòng, sai gì, sửa thành gì.
5. **Gom về một danh sách duy nhất**, một người chuyển cho dàn trang. Mâu thuẫn giữa các người đọc được giải quyết **trước** khi gửi.
6. **Kiểm sửa** (bông sau): từng mục đã sửa đúng chưa → trang đó và trang kế có bị xô không → chạy lại `check` → so nhanh số trang, mục lục.
7. **Duyệt in**: phiếu ký. Sau chữ ký, mọi thay đổi phải qua người ký.

Số vòng bông, cách kiểm sửa, phiếu duyệt in và in thử với nhà in: `references/rounds-and-signoff.md`.

## Nguyên tắc cốt lõi

- **Đọc cái đang có trên trang, không đọc cái mình nghĩ là có.** Não tự sửa lỗi quen; phải phá thói quen đọc: chậm lại, che dòng, đọc thành tiếng, đổi cỡ hiển thị, in ra giấy.
- **Mỗi lượt một việc.** Không ai bắt được lỗi chính tả, số liệu và dàn trang cùng một lượt.
- **Chỗ dễ sai nhất là chỗ ít ai đọc**: tiêu đề cỡ lớn, bìa, chú thích ảnh, đầu trang, mục lục, số điện thoại, tên người, trang bản quyền.
- **Số và tên riêng phải đối chiếu, không đọc lướt**: từng chữ số, từng dấu thanh.
- **Sửa ít nhất, và nghĩ tới hậu quả.** Ưu tiên cách sửa không đổi số dòng (thay chữ cùng độ dài, chỉnh giãn chữ trong đoạn) hơn là thêm bớt câu.
- **Không tin "đã sửa".** Mỗi vòng sửa có thể sinh lỗi mới ở chỗ khác; luôn kiểm lại và xem các trang lân cận.
- **Hai người đọc độc lập** cho ấn phẩm quan trọng; tác giả không phải người đọc bông tốt cho chính sách của mình.
- **Dừng đúng lúc.** Vòng bông không phải lúc viết lại. Ý muốn sửa văn ghi riêng cho lần tái bản.

## Mức nghiêm trọng - để quyết sửa hay để

| Mức | Ví dụ | Xử lý |
|---|---|---|
| **Chặn in** | Sai tên người/ thương hiệu, sai số liệu, giá, ngày, số điện thoại, ISBN/ mã vạch; rơi đoạn; vỡ dấu; mục lục sai; lỗi trên bìa; nội dung pháp lý | Phải sửa, ra bông mới cho trang liên quan |
| **Nên sửa** | Lỗi chính tả trong thân bài, đề mục cuối trang, dòng goá/ mồ côi, số tách đơn vị | Sửa nếu không gây xô lớn |
| **Tuỳ** | Dòng cụt, khoảng trắng hơi rộng, cách diễn đạt | Cân nhắc với hạn in; ghi lại cho tái bản |

## Script

```bash
py scripts/proofkit.py extract ban-dan.pdf --out ban-dan.txt        # rút chữ theo trang (kiểm PDF còn chữ không)
py scripts/proofkit.py check ban-dan.pdf --csv loi.csv              # soát bản dàn; mã thoát 1 nếu có LỖI
py scripts/proofkit.py check ban-dan.pdf --only L,N                 # chỉ nhóm dàn trang và đánh số
py scripts/proofkit.py compare ban-thao.md ban-dan.pdf              # câu rơi/ lặp/ đổi chữ, số liệu lệch
py scripts/proofkit.py sheet loi.csv --title "Tên sách" --round 1 --reader "Họ tên" --out phieu-soat-bong.md
```

Thử với `assets/sample-proof.pdf` và `assets/sample-manuscript.md` (đã cài sẵn lỗi).

| Nhóm mã | Nội dung |
|---|---|
| **T01-T05** chữ | ký tự hỏng/ dấu rời · khoảng trắng trước dấu câu, trong ngoặc · lặp từ (trong dòng và qua chỗ xuống dòng) · gạch nối cuối dòng · số tách đơn vị, danh xưng tách tên |
| **L01-L05** dàn trang | dòng goá · dòng mồ côi · đề mục cuối trang · dòng cụt · trang hụt |
| **N01-N04** đánh số | số trang in nhảy/ thiếu · mục lục lệch trang hoặc sai tiêu đề · Hình/ Bảng trùng, nhảy số · tham chiếu tới hình/ trang không tồn tại |

- Cần **pdftotext** (Poppler hoặc Xpdf) trong PATH để đọc PDF; hoặc đưa tệp `.txt` đã rút (các trang cách nhau bằng ký tự xuống trang).
- `check` tự bỏ số trang và đầu/ chân trang lặp lại trước khi xét; số dòng báo là dòng trong **thân trang**.
- `compare` so theo **câu**, bỏ khác biệt về xuống dòng, khoảng trắng, dấu câu; nhận bản thảo `.txt`, `.md`, `.pdf` (bản thảo Word: xuất ra PDF hoặc văn bản thuần trước).
- `sheet` dựng phiếu Markdown: danh sách sửa, mục kiểm bằng mắt, bảng ký duyệt.

## Giới hạn - nói rõ

- Script đọc **lớp chữ** của PDF. PDF là ảnh quét hoặc chữ đã chuyển thành đường nét (outline) thì **không soát được** - cần bản PDF còn chữ từ phần mềm dàn trang. Nó không nhìn thấy hình ảnh, màu, phông, cỡ chữ, khoảng cách, sông trắng, hình đặt sai, tràn lề: những thứ đó soát bằng mắt và theo `print-production`.
- Nhận biết đoạn văn, đề mục, dòng goá/ mồ côi là **suy đoán từ vị trí chữ** (dòng trống, thụt đầu dòng, độ dài dòng): sai với bố cục nhiều cột, bảng, thơ, hộp chữ, chữ chạy quanh hình. Trang nhiều cột có thể bị đọc lẫn cột. Mọi mã L là "xem lại", không phải "sai".
- Không soát **chính tả theo từ điển** và không hiểu nghĩa: dùng `copy-editing-vi` cho bản thảo, và đọc bằng mắt cho bản dàn.
- Mục lục chỉ được nhận khi có dạng "tiêu đề … số" hoặc "tiêu đề   số"; số trang La Mã (i, ii, iii) và đánh số theo chương (2-15) không được hiểu.
- `compare` có thể báo nhầm ở bảng, chú thích, chữ trong hình, hộp trích - nơi thứ tự chữ trong PDF khác thứ tự đọc.
- Mới thử trên PDF mẫu dựng bằng trình duyệt; kết quả với PDF từ InDesign/ Affinity/ Word có thể khác (cách ngắt dòng, khoảng trống giữa đoạn) - chạy thử vài trang và điều chỉnh kỳ vọng.
- Phiếu duyệt in là công cụ nội bộ; trách nhiệm pháp lý về nội dung xuất bản theo quy định của nhà xuất bản và pháp luật hiện hành.
