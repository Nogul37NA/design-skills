# Tech pack và sản xuất

## Thành phần tech pack
1. **Tổng quan**: mã mẫu, tên, mùa, nhóm hàng, phiên bản, ngày, người phụ trách; hình phẳng trước/ sau; ghi chú thiết kế.
2. **Bảng thông số (spec sheet)**: điểm đo, cách đo, dung sai, bước nhảy, thông số từng cỡ.
3. **BOM**: vải chính, vải lót, phụ liệu (chỉ, khuy, khoá, chun, mex, nhãn, thẻ bài, túi), nhà cung cấp, màu, định mức, đơn vị, vị trí.
4. **Phối màu**: màu từng bộ phận cho từng phối, mã lab dip/ Pantone.
5. **Họa tiết/ in/ thêu**: file, vị trí (khoảng cách từ điểm cố định: "cách đường may vai 8 cm, giữa thân"), kích thước, phương pháp, màu.
6. **Quy cách may**: loại đường may, mũi/ 3 cm, gập mép, diễu, đường may từng bộ phận; chi tiết phóng to.
7. **Nhãn, thẻ bài, bảo quản**: vị trí, nội dung, kích thước.
8. **Đóng gói**: cách gấp, túi, thùng, ghi nhãn thùng.
- `py scripts/textile.py techpack style.json --out out --pdf` dựng 1-8 gọn trong 4 trang; phần in/ thêu chi tiết thêm bằng bản vẽ riêng.

## Điểm đo và cách đo
- Đo **thành phẩm đặt phẳng**, không kéo căng; ghi rõ "1/2" (đo một nửa) hay vòng đầy đủ.
- Điểm đo áo cơ bản: 1/2 vòng ngực (dưới nách 2,5 cm), dài áo (từ điểm cao nhất vai sát cổ - HPS), rộng vai, dài tay (từ đầu vai hoặc từ giữa cổ sau - ghi rõ), 1/2 bắp tay, 1/2 cửa tay, rộng cổ, sâu cổ trước/ sau, 1/2 rộng gấu.
- Quần: 1/2 vòng eo (đặt phẳng/ kéo giãn với cạp chun), 1/2 vòng mông, đũng trước/ sau, dài dọc quần, dài giàng, 1/2 rộng ống.
- Váy: 1/2 vòng eo, 1/2 vòng mông (dưới eo X cm), dài váy, 1/2 rộng gấu.
- Ký hiệu điểm đo trên hình phẳng khớp mã trong bảng.

## Nhảy cỡ (grading)
- Chọn **cỡ gốc** (thường M), làm mẫu fit cỡ gốc trước, rồi nhảy cỡ.
- Bước nhảy theo điểm đo (ví dụ 1/2 ngực 2-3 cm/ cỡ, dài áo 1-2 cm/ cỡ, dài tay 0,5-1 cm/ cỡ); cỡ lớn có thể bước khác (`grade` dạng danh sách).
- Bảng cỡ theo **số đo cơ thể khách hàng mục tiêu**: thu thập số đo thật (người mẫu thử, khảo sát, dữ liệu trả hàng); tham khảo tiêu chuẩn số đo cơ thể hiện hành nếu có; không lấy nguyên bảng cỡ nước ngoài.
- Thông số thành phẩm = số đo cơ thể + **độ cử động** (ease) theo phom (ôm 2-6 cm vòng ngực, suông 10-16 cm, oversize 20+ cm).
- Bảng cỡ cho khách (trên web/ thẻ bài) là **số đo cơ thể** hoặc **số đo áo** - ghi rõ là loại nào, kèm hướng dẫn tự đo.

## Dung sai
- Ví dụ thường dùng: vòng ngực/ eo/ mông ±1-1,5 cm (1/2), dài áo ±1 cm, dài tay ±0,5-1 cm, chi tiết nhỏ (cổ, cửa tay) ±0,3-0,5 cm - thống nhất với xưởng.
- Dung sai quá chặt làm tăng giá/ tỉ lệ loại; quá lỏng làm cỡ lẫn nhau.

## Các vòng mẫu
| Vòng | Mục đích | Ghi lại |
|---|---|---|
| Proto (mẫu đầu) | kiểm ý tưởng, phom, chi tiết | sửa thiết kế |
| Fit (mẫu vừa) | thử trên người mẫu cỡ gốc, chỉnh thông số | bình luận fit có ảnh, đo lại, cập nhật bảng |
| Size set | kiểm nhảy cỡ (mỗi cỡ một chiếc) | chỉnh bước nhảy |
| PP (duyệt sản xuất) | đúng vải, phụ liệu, màu, quy cách thật | duyệt ký - là chuẩn sản xuất |
| TOP (đầu chuyền) | hàng đầu tiên từ chuyền | kiểm trước khi chạy hết |
- Mỗi vòng: đo theo bảng, ghi chênh lệch so với tech pack, ảnh có chú thích, quyết định (đạt/ sửa/ làm lại), cập nhật phiên bản tech pack.

## Kiểm tra chất lượng (QC)
- Thông số trong dung sai (đo mẫu ngẫu nhiên mỗi cỡ).
- Màu khớp mẫu duyệt, đồng màu giữa các bộ phận (cắt cùng cây vải/ cùng lô nhuộm).
- Họa tiết: đúng vị trí, khớp ở đường may khi yêu cầu, một chiều đúng chiều.
- Đường may: thẳng, đều mũi, không bỏ mũi, không sùi chỉ; chỉ thừa cắt sạch.
- Nhãn đúng cỡ, đúng thành phần, đúng vị trí; đóng gói đúng quy cách.
- Thử giặt mẫu: co rút, phai màu, bong tróc hình in.

## Nhãn hàng dệt may (thông tin chung, không phải tư vấn pháp lý)
- Nhãn hàng hoá tại Việt Nam theo quy định hiện hành về nhãn hàng hoá (ví dụ Nghị định 43/2017/NĐ-CP, sửa đổi bởi Nghị định 111/2021/NĐ-CP) và quy định riêng ngành dệt may nếu có - doanh nghiệp đối chiếu văn bản hiện hành.
- Nội dung thường gặp: tên hàng hoá, tổ chức/ cá nhân chịu trách nhiệm, xuất xứ, **thành phần/ hàm lượng sợi**, thông số kỹ thuật (cỡ), **hướng dẫn sử dụng, bảo quản**, cảnh báo nếu có; tiếng Việt.
- Thành phần: liệt kê % theo khối lượng, tổng 100%, sợi nhiều trước; từng bộ phận nếu khác nhau (vải chính, lót, bo).
- Ký hiệu bảo quản: hệ ký hiệu quốc tế (ISO 3758; các ký hiệu là nhãn hiệu của GINETEX ở nhiều nước) - chọn theo **kết quả thử giặt thực tế**, kèm chữ khi có thể.
- Hàng trẻ em, đồ lót, sản phẩm tiếp xúc da: có thể có yêu cầu kỹ thuật/ an toàn riêng (hàm lượng formaldehyde, amin thơm…) - kiểm quy chuẩn hiện hành.
- Xuất khẩu: theo quy định nước nhập (thành phần, xuất xứ, nhãn bảo quản, ngôn ngữ).

## Tuyên bố bền vững
- Chỉ ghi "bông hữu cơ", "polyester tái chế", "nhuộm tự nhiên" khi có chứng nhận/ chứng từ chuỗi cung ứng (ví dụ các chứng nhận dệt may hữu cơ/ tái chế phổ biến) - ghi đúng tên chương trình và mã chứng nhận theo quy định của tổ chức cấp.
- Không vẽ/ dùng logo chứng nhận khi chưa được cấp phép sử dụng logo.
- Tránh từ mơ hồ ("xanh", "thân thiện môi trường") không có giải thích; nói cụ thể ("thân áo 100% bông hữu cơ có chứng nhận …, nhãn và chỉ chưa").

## Bàn giao cho xưởng
- Tech pack PDF (có số phiên bản) + `measurements.csv` + flats SVG + file họa tiết (`tile.svg` đúng mm; file tách màu nếu in lưới; file vị trí in) + bảng màu + mẫu vải/ lab dip đã duyệt.
- Ghi đầu mối liên hệ, lịch mẫu, điều kiện duyệt; lưu toàn bộ bình luận mẫu theo phiên bản.
