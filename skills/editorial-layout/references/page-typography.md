# Chữ trong trang dàn

## Chọn chữ thân
- **Sách chữ/ văn học**: serif có Việt đủ dấu, nét đều, x-height vừa (Lora, Source Serif 4, Noto Serif, Crimson Pro). Đã đóng gói **Lora** (và Playfair Display cho tiêu đề).
- **Báo cáo, tài liệu kỹ thuật, ấn phẩm màn hình**: sans dễ đọc (Be Vietnam Pro, Inter, Noto Sans).
- **Tạp chí**: tiêu đề cá tính (serif tương phản cao, sans đậm), thân serif/ sans vừa phải; tương phản bằng cỡ và độ đậm.
- Kiểm đủ dấu: `typography-lettering/scripts/typetool.py vncheck font.ttf`; xem specimen có dấu chồng. Font display (Playfair) không dùng cho đoạn dài.
- **Một họ thân + một họ tiêu đề**; thêm họ thứ ba chỉ cho một vai trò rất riêng (số, chú thích kỹ thuật).

## Cỡ chữ và dòng
| Vai trò | Cỡ (pt) | Line-height (pt) | Ghi chú |
|---|---|---|---|
| Thân sách | 10-11 | 14-16 | khổ A5/ 13x20: 10,5/15,5 |
| Thân tạp chí (cột hẹp) | 9-9,5 | 13-14 | cột 40-60 mm |
| Thân báo cáo | 9,5-10,5 | 14-15 | sans 10/15 |
| Chú thích ảnh | 8-8,5 | 11-12 | nghiêng hoặc xám |
| Chú thích chân trang/ nguồn | 8 | 11 | |
| Tiêu đề chương | 24-34 | 1,15-1,25× | dấu chồng cần khoảng thở |
| Tiêu đề mục (H2) | 13-16 | 1,25× | |
| Tiêu đề tiểu mục (H3) | cỡ thân, nghiêng/ đậm | đúng đường cơ sở | |
| Số trang/ đầu trang | 8-9 | | xám nhạt vừa đủ |
- **Chữ đọc màn hình** (ebook/ PDF xem trên máy): tăng 1-1,5 pt và line-height 1,5.
- **Tiếng Việt cần line-height rộng hơn tiếng Anh**: thân >= 1,35 (không dưới 1,3); tiêu đề >= 1,15; chữ hoa có dấu cần 1,3+.
- **Đường cơ sở (baseline grid)**: chọn line-height làm đơn vị (ví dụ 15,5 pt); tiêu đề, khoảng cách, ảnh đặt theo bội của đơn vị để dòng hai mặt giấy và hai cột thẳng nhau (khi mặt in mỏng, chữ mặt sau lộ xuyên: dòng thẳng giúp đỡ lộ).

## Độ dài dòng và cột
- **Một cột sách**: 45-75 ký tự (lý tưởng 55-65). Ước nhanh: số ký tự ≈ độ rộng (pt) ÷ (cỡ chữ × 0,5) cho serif. `layout.py grid` in số ký tự/ dòng theo cỡ.
- **Nhiều cột (tạp chí)**: cột 35-50 ký tự cho căn trái; rãnh 4-6 mm (>= 1 em); không chia cột khi dòng quá ngắn (< 25 ký tự).
- Dòng quá dài mệt mắt, quá ngắn đứt nhịp. Ghi chú bên lề, cột chính rộng, cột phụ hẹp là cấu trúc tốt cho sách tham khảo.

## Căn lề
- **Căn trái, không đều bên phải (ragged right)** là mặc định cho tiếng Việt và cho cột hẹp.
- **Căn đều hai bên** chỉ khi dòng dài (>= 55 ký tự), kiểm sông trắng; điều chỉnh bằng khoảng cách từ nhẹ (±3%), không cắt từ; tiếng Việt không dùng gạch nối cuối dòng.
- **Căn giữa**: tiêu đề ngắn, trang tên sách, trích dẫn ngắn; không dùng cho đoạn dài.
- **Căn phải**: nhãn, số, chú thích ảnh phía trái.
- Dùng `text-wrap: balance` cho tiêu đề (cân dòng), `text-wrap: pretty` cho thân để tránh một từ cuối dòng.

## Đoạn văn
- **Thụt đầu dòng** (1-1,5 em) **hoặc** cách đoạn (nửa dòng); không cả hai. Sách văn học: thụt; tài liệu/ báo cáo: cách đoạn.
- **Đoạn đầu sau tiêu đề/ ngăn cảnh/ trích dẫn/ ảnh không thụt.**
- **Chữ đầu to (drop cap)** hạ 2-3 dòng, cho đoạn mở chương; kiểm dấu chồng của chữ cái đầu ("Ế", "Ớ") không đè dòng trên; hoặc dùng chữ hoa nhỏ ở vài từ đầu.
- **Mồ côi/ góa phụ**: không để dòng đơn độc đầu hoặc cuối trang (`orphans:2; widows:2`); tiêu đề mục không đứng cuối trang (`break-after: avoid`).
- **Ngăn cảnh** (đoạn chuyển ý): dòng trống có biểu tượng nhỏ (· · ·) giữa, đoạn sau không thụt.

## Tiêu đề và thứ bậc
- **Tối đa 4-5 mức**. Mỗi mức khác ở **hai** trục (cỡ + độ đậm, hoặc kiểu + màu), không ba.
- Khoảng cách **trên tiêu đề lớn hơn dưới** (gắn với đoạn nó dẫn): ví dụ trên 1,5 dòng, dưới 0,5 dòng.
- Tiêu đề **là câu có nghĩa**; không đánh số quá sâu (1.1.1.2).
- Tiêu đề chương ở trang mở chương: cỡ lớn, nhiều khoảng trắng, số chương nhỏ phía trên (nhãn), một đường nhấn mảnh.
- Chữ hoa trong nhãn nhỏ cần giãn chữ 0,08-0,14 em.

## Trích dẫn, khung, danh sách, bảng
- **Trích dẫn dài** (blockquote): thụt hai bên, nghiêng hoặc cỡ nhỏ hơn, nguồn đứng riêng sau dấu gạch ngang em; không đặt trong nháy khi đã tách khối.
- **Trích dẫn nổi (pull quote)**: lặp lại câu hay trong bài; cỡ lớn (14-18 pt), màu nhấn, hai đường mảnh trên/ dưới; **không cắt nghĩa**; chỉ dùng 1 cái mỗi 2-3 trang; xuyên cột (column-span) trong tạp chí.
- **Khung bên (box)**: tóm tắt/ mẹo/ định nghĩa; nền nhạt, đường nhấn trái; không để chạy qua trang (`break-inside: avoid`); chữ nhỏ hơn thân một chút.
- **Danh sách**: lề trái có chỗ cho dấu; mỗi mục ngắn, cùng cấu trúc; dùng số khi thứ tự quan trọng; không lồng quá 2 cấp.
- **Bảng**: không kẻ ô dày; chỉ đường ngang mảnh (đầu bảng đậm hơn), số căn phải, `tabular-nums`; tiêu đề cột rõ; không để bảng tách trang giữa hàng; bảng lớn đưa sang phụ lục hoặc trang ngang.
- **Chú thích ảnh**: 1-2 câu, cỡ nhỏ; ghi nguồn/ tác giả; đặt cố định (dưới ảnh), cùng độ rộng ảnh.
- **Chú thích cuối trang/ cuối chương**: số mũ nhỏ; cuối trang cần phần mềm chuyên dụng; ở layout.py dùng chú thích cuối chương hoặc trong ngoặc.

## Dấu câu và quy ước tiếng Việt
- **Nháy**: “ ” (cong) cho trích dẫn; nháy đơn ‘ ’ cho trích lồng; không dùng nháy thẳng " khi dàn trang.
- **Dấu chấm lửng**: … (một ký tự), không "..."; không đặt hai dấu cách sau.
- **Gạch ngang**: en (–) cho khoảng ("2020–2024", "10–20 phút"); em (—) cho ngắt ý; gạch nối (-) chỉ trong từ ghép/ tên riêng. Không viết gạch nối có khoảng trắng hai bên thay cho gạch ngang.
- **Khoảng trắng**: một dấu cách giữa các câu; không dấu cách trước dấu câu (, . ; : ! ?); dấu ngoặc sát chữ bên trong.
- **Số**: 1.250.000 (chấm hàng nghìn), 3,5 (phẩy thập phân); đơn vị tách số bằng khoảng không ngắt (12 kg, 20 °C); năm không có dấu (2026).
- **Từ viết tắt/ tên riêng**: giữ không xuống dòng giữa "TP. Hồ Chí Minh", "Quận 1" bằng khoảng trắng không ngắt (U+00A0).
- **Chữ in nghiêng** cho tựa tác phẩm, từ nước ngoài, nhấn nhẹ; **in đậm** cho từ khoá/ đầu mục; không in hoa cả đoạn.
- **Viết hoa** đầu câu và tên riêng; tiêu đề viết hoa chữ đầu (không viết hoa mỗi từ).
- Kiểm bản thảo: `py scripts/layout.py check bai.md`.

## Kiểm bằng mắt
- Nheo mắt xem trang: có mảng đậm/ nhạt đều không; có "sông" trắng chạy dọc không; tiêu đề có nổi đúng mức không.
- Xem **hai trang đối diện** cùng lúc, không từng trang riêng.
- In thử 100% ở A4 hoặc khổ thật, đọc một đoạn; chữ dấu chồng ("Ể", "Ộ") có dính dòng trên không.
- So sánh trang dày nhất với trang thưa nhất: có cùng "giọng" không.
