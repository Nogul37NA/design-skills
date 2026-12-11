---
name: editorial-layout
description: "Dàn trang ấn phẩm nhiều trang bằng HTML/CSS in: sách, tạp chí, báo cáo thường niên, catalogue, lookbook, brochure, ebook, bản tin; khổ và lưới, thứ bậc chữ, mục lục tự điền số trang, đầu trang, từ markdown ra PDF in. Luôn dùng khi dàn trang, layout sách/ báo cáo/ catalogue nhiều trang."
---

# Editorial Layout (dàn trang nhiều trang)

Dàn trang là nghệ thuật **sắp xếp để người đọc đi qua nhiều trang mà không nhận ra mình đang đọc**: chữ vừa mắt, nhịp trang có thở, thứ bậc rõ, hình và chữ phục vụ nhau. Khác `print-production` (kỹ thuật file in: bleed, CMYK, nhà in) và `typography-lettering` (chọn font, lettering): skill này lo **cấu trúc nhiều trang** - lưới, thứ bậc, nhịp, trang đầu/ cuối sách, mở chương, đầu trang. Dùng cùng: `design-foundations` (nguyên tắc), `typography-lettering` (font đủ dấu), `print-production` (xuất in), `dataviz` (biểu đồ trong báo cáo), `brand-identity` (màu, logo).

## Khi nào đọc file nào
- Chữ trong trang: cỡ chữ, line-height, độ dài dòng, thứ bậc, đoạn/ trích dẫn/ danh sách/ bảng/ chú thích, quy tắc dấu câu tiếng Việt: `references/page-typography.md`
- Khổ, lưới, lề, cấu trúc sách/ tạp chí/ báo cáo, trang mở chương, đầu trang/ số trang, ảnh, nhịp trang, mẫu bố cục tạp chí/ catalogue: `references/grid-and-structure.md`
- Sản xuất: số trang theo tay, ghép bản, gáy, bìa trải phẳng, xuất PDF, soát bản in thử, EPUB/ ebook, truy cập, giấy tờ xuất bản: `references/production-ebook.md`
- Công cụ: `scripts/layout.py`; mẫu: `assets/sample/` (book.md, layout.json, magazine.json, anh-tra.svg); lưới SVG sinh bằng `grid`

## Quy trình
1. **Brief gọn** (thiếu mới hỏi): loại ấn phẩm (sách chữ, ảnh, tạp chí, báo cáo, catalogue), khổ, số trang dự kiến, in hay đọc màn hình, ngân sách giấy/ số lượng, bản thảo có chưa (số chữ), ảnh/ biểu đồ, thương hiệu.
2. **Khổ và số trang**: chọn khổ phổ biến (xem `grid-and-structure.md`), rồi `py scripts/layout.py copyfit --words N --page WxH ...` ước lượng số trang; làm tròn về bội của 4/ 8/ 16 theo kiểu đóng (`signature`).
3. **Lưới và lề**: `py scripts/layout.py grid --page 148x210 --canon vandegraaf --cols 6 --leading 15 --out grid.svg` (hoặc `--margins`); xem số ký tự/ dòng, khớp đường cơ sở. Lề trong hẹp hơn lề ngoài (nhìn theo trang đối diện).
4. **Chữ**: chọn một họ chữ thân (serif cho sách dài, sans cho báo cáo/ màn hình) + một họ tiêu đề; kiểm đủ dấu bằng `typography-lettering/scripts/typetool.py vncheck`; đặt cỡ/ line-height/ độ dài dòng.
5. **Chuẩn bị bản thảo**: markdown (`# chương`, `## mục`, `> trích dẫn`, `:::pull`, `:::box`, bảng, ảnh); kiểm bằng `py scripts/layout.py check bai.md` (nháy, dấu chấm lửng, số, khoảng trắng); sửa chính tả với người dùng, không tự bịa nội dung.
6. **Dàn thử**: `py scripts/layout.py build layout.json --out book --pdf --preview`; xem ảnh từng trang (cần `pymupdf` tuỳ chọn) hoặc mở PDF; kiểm trang cuối chương quá ngắn (mồ côi), đoạn đơn độc đầu/ cuối trang, ảnh nhảy trang, trang trắng.
7. **Tinh chỉnh nhịp**: xen trang chữ - trang ảnh - trang thở; trích dẫn nổi, khung bên, mở chương; số trang cuối chia hết 4/ 8/ 16; sửa trang quá thưa/ quá dày.
8. **Giao**: `book.pdf` (ruột), `cover.pdf` (mặt bìa), HTML/ PNG nếu cần; bàn giao thông số (khổ, lề, font, cỡ, giấy gợi ý, số trang, gáy ước lượng) để chuyển sang `print-production` tạo file in có bleed.

## Nguyên tắc cốt lõi
- **Người đọc trước.** Chữ thân sách 9,5-11 pt (đọc màn hình cao hơn), line-height 1,35-1,5; **45-75 ký tự/ dòng**; tiếng Việt cần line-height rộng hơn cho dấu chồng (>= 1,35 thân; tiêu đề >= 1,15).
- **Lưới là kỷ luật, không phải gông.** Một lưới (lề, cột, đường cơ sở) dùng xuyên suốt; phá lưới có chủ đích (ảnh tràn, tiêu đề lấn cột) tạo điểm nhấn.
- **Thứ bậc rõ**: tối đa 4-5 mức (tên chương, mục, tiểu mục, thân, chú thích); phân biệt bằng cỡ, độ đậm, kiểu, khoảng cách; không dùng quá 2 họ chữ.
- **Lề không đều, trang đối xứng.** Lề trong nhỏ hơn lề ngoài/ lề dưới (thiết kế theo hai trang đối diện - spread); chừa phần ăn vào gáy cho sách dày (thêm 3-6 mm vào lề trong).
- **Nhịp trang.** Xen chữ dày - ảnh - khoảng trắng; tránh 10 trang chữ đặc liên tục; mở chương cho người đọc nghỉ.
- **Căn trái là mặc định cho tiếng Việt.** Căn đều hai bên (justify) tạo sông trắng vì tiếng Việt đơn âm tiết, không có gạch nối cuối dòng; chỉ dùng khi dòng đủ dài (>= 55 ký tự) và kiểm bằng mắt.
- **Không gạch nối cuối dòng** (tiếng Việt không tách âm tiết); xử lý bằng cách đổi độ rộng cột/ tracking nhẹ, không cắt từ.
- **Chữ hoa nhỏ, đoạn ngắn, thụt đầu dòng hoặc cách đoạn, không cả hai.** Đoạn đầu sau tiêu đề không thụt.
- **Mồ côi và góa phụ**: tránh dòng đơn độc đầu/ cuối trang (đặt `widows/orphans` >= 2), tránh tiêu đề mục cuối trang một mình (`break-after: avoid`), tránh trang cuối chương chỉ vài chữ.
- **Hình và chú thích đi cùng nhau**; chú thích cỡ nhỏ hơn thân, ghi nguồn/ bản quyền ảnh; ảnh >= 300 ppi ở kích thước in.
- **Số trang đúng**: trang phải là lẻ; chương mở trang phải; mục lục khớp; trang đầu sách và trang mở chương thường không in số.
- **Số nhất quán**: tiếng Việt dùng dấu chấm hàng nghìn, dấu phẩy thập phân; ngày `20/12/2026`; gạch ngang en cho khoảng số (2020–2024); dấu chấm lửng … một ký tự; nháy cong “ ”.
- **In ấn có giới hạn**: đóng ghim 4k trang, <= ~64-80 trang; keo cần gáy; lề an toàn cho ghim/ keo; hỏi nhà in trước; in thử bản mẫu.
- **Bản thảo và bản quyền là của người dùng**: không bịa nội dung, trích dẫn, số liệu, ISBN; ảnh/ font có quyền dùng; thủ tục xuất bản (giấy phép, ISBN, nộp lưu chiểu) theo quy định, **người dùng xác nhận với nhà xuất bản/ cơ quan có thẩm quyền**.

## Công cụ (`scripts/layout.py`, chỉ thư viện chuẩn)
```
py scripts/layout.py grid      --page 148x210 --canon vandegraaf --cols 6 --leading 15 --out grid.svg
py scripts/layout.py copyfit   --words 20000 --page 148x210 --margins 20,22,24,18 --font 10.5 --leading 15.5
py scripts/layout.py signature --pages 62                       # sách ghim: bội 4 + thứ tự ghép bản
py scripts/layout.py signature --pages 200 --type perfect --sig 16
py scripts/layout.py spine     --pages 240 --gsm 80 --bulk 1.25
py scripts/layout.py check     bai-viet.md
py scripts/layout.py build     assets/sample/layout.json --out book --pdf --preview
```
- **build**: markdown -> `index.html` + `book.pdf` (ruột) + `cover.pdf`. Có bìa, trang tên sách, bản quyền, mục lục **tự điền số trang** (đếm trang từng chương), chương mở trang phải (tự chèn trang trắng), đầu trang chạy theo chương, số trang ngoài lề, ảnh + chú thích, `:::pull` trích dẫn nổi, `:::box` khung bên, bảng, `---` ngăn cảnh.
- **layout.json**: `title, subtitle, author, year, source, style (book|magazine|report), page ("148x210"), margins [trên,ngoài,dưới,trong], accent, font_size, leading, columns, justify, dropcap, opener (page|inline), running_head, folio (outer|center), chapter_start (recto|any), toc, colophon, smart_quotes`. Kiểu mặc định: book = Lora 10,5/15,5 một cột; magazine = hai cột; report = Be Vietnam Pro.
- **Giới hạn đã biết**: số trang in là số thứ tự trang PDF (chưa đặt lại bộ đếm); Chromium chưa hỗ trợ `:first` theo từng chương nên với `opener: inline` đầu trang vẫn hiện trên trang mở chương (mặc định sách dùng trang mở chương riêng); không có chú thích cuối trang, chỉ mục, thả ảnh quanh chữ (text wrap) hay bố cục tạp chí tự do - phần này dùng CSS tuỳ biến hoặc công cụ dàn trang chuyên dụng (InDesign, Affinity Publisher, Scribus).
- `build --pdf` cần Microsoft Edge + `py -m pip install playwright`; `--preview` cần `pymupdf` (tuỳ chọn).
- Với dự án in thật, xuất PDF ruột ở đây là **bản dàn**; chuyển sang `print-production` để thêm bleed/ dấu cắt/ CMYK theo yêu cầu nhà in, hoặc chuyển sang phần mềm dàn trang chuyên nghiệp khi cần kiểm soát từng dòng.

## Checklist trước khi giao
- [ ] Khổ, số trang, kiểu đóng đã chốt; số trang cuối chia hết 4/ 8/ 16 theo kiểu đóng; gáy đã ước lượng (và hỏi nhà in).
- [ ] Lưới, lề (trong < ngoài), đường cơ sở thống nhất; 45-75 ký tự/ dòng; line-height cho dấu >= 1,35 thân.
- [ ] Font đủ dấu tiếng Việt; tối đa 2 họ; tiêu đề không bị cắt dấu.
- [ ] Bản thảo qua `check`; nháy cong, chấm lửng, gạch số, kiểu số nhất quán; chính tả đã duyệt.
- [ ] Chương mở trang phải; mục lục khớp số trang; đầu trang/ số trang đúng chiều; trang mở chương và trang đầu sách không số.
- [ ] Không mồ côi/ góa phụ rõ; không tiêu đề mục cuối trang; không trang cuối chương quá ngắn; không ảnh nhảy trang bất ngờ.
- [ ] Ảnh >= 300 ppi, có chú thích/ nguồn; biểu đồ rõ khi in trắng đen nếu cần.
- [ ] Đã xem từng trang (ảnh hoặc PDF) và cặp trang đối diện; bản in thử hoặc mẫu giấy (dummy).
- [ ] Thông số bàn giao + file ruột/ bìa; phần thủ tục xuất bản/ bản quyền do người dùng xác nhận.
