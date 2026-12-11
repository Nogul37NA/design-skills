---
name: fashion-textile
description: "Thời trang và họa tiết vải: concept bộ sưu tập, câu chuyện màu, phom dáng, hình phẳng kỹ thuật (flats), họa tiết in lặp liền mạch (half-drop, brick, gương), phối màu, in/ thêu, chất liệu, tech pack (thông số size, BOM, quy cách may). Luôn dùng khi thiết kế quần áo, bộ sưu tập, họa tiết vải, tech pack. Hình in lên áo có sẵn thì dùng apparel-merch."
---

# Fashion & Textile

Thiết kế thời trang là biến một ý tưởng thành **sản phẩm may được, mặc được, bán được** - qua họa tiết, chất liệu, phom dáng và một bộ hồ sơ đủ rõ để xưởng làm đúng ngay lần đầu. Dùng cùng: `brand-identity` (nhận diện, merch), `illustration-design` (vẽ họa tiết, motif), `art-direction-fine-art` (concept, mỹ thuật Việt), `photo-art-direction` (chụp lookbook), `editorial-layout` (lookbook, catalogue), `packaging-design` (hộp, túi, thẻ bài), `3d-design` (mockup), `print-production` (in ấn phụ liệu).

## Khi nào đọc file nào
- Bộ sưu tập: nghiên cứu, concept, câu chuyện màu, phom dáng, line sheet, hình phẳng, chất liệu Việt và văn hoá: `references/collection-design.md`
- Họa tiết và vải: kiểu lặp, tỉ lệ, phối màu, tách màu, phương pháp in/ thêu/ dệt, sợi và vải, g/m², định mức: `references/print-and-fabric.md`
- Tech pack và sản xuất: điểm đo, nhảy cỡ, dung sai, BOM, quy cách may, nhãn, bảo quản, các vòng mẫu, QC, tuyên bố bền vững: `references/techpack-production.md`
- Công cụ: `scripts/textile.py`; mẫu: `assets/print.example.json` + `motif-*.svg`, `assets/style.example.json` + `tee-*.svg`

## Quy trình
1. **Brief** (thiếu mới hỏi): sản phẩm gì (áo phông merch, đồng phục, bộ sưu tập, khăn, vải bọc), cho ai, dịp/ mùa, số mẫu, ngân sách và giá bán, số lượng, phương pháp sản xuất có sẵn (xưởng in lưới, in kỹ thuật số, thêu…), hạn.
2. **Nghiên cứu và concept**: câu chuyện một câu, moodboard (màu, chất liệu, phom, chi tiết), bảng màu 4-8 màu có tên và mã vải (TCX/ lab dip khi có).
3. **Họa tiết** (nếu có): vẽ motif SVG theo bảng màu (`illustration-design`), sắp vào ô gốc, chọn kiểu lặp và tỉ lệ theo sản phẩm, `py scripts/textile.py repeat print.json --out out --png` -> khối lặp sản xuất + xem thử + phối màu.
4. **Phom dáng và hình phẳng**: vẽ flats mặt trước/ sau (nét đều, không bóng, thấy đường may, đánh dấu điểm đo), chi tiết phóng to.
5. **Chất liệu và định mức**: chọn vải (sợi, kiểu dệt, g/m², khổ, co rút), `py scripts/textile.py fabric --gsm 180 --area 1.15 --width 180 --qty 200` để ước mét/ kg báo giá sơ bộ.
6. **Tech pack**: viết `style.json` (thông số + bước nhảy + dung sai, BOM, phối màu, thành phần sợi, bảo quản, quy cách may, nhãn, đóng gói), `py scripts/textile.py techpack style.json --out out --pdf`; lint báo tổng % sợi, bước nhảy, thiếu dung sai/ xuất xứ/ bảo quản.
7. **Mẫu và sửa**: mẫu đầu (proto) -> mẫu vừa (fit, chỉnh thông số) -> mẫu duyệt sản xuất (PP) -> hàng đầu chuyền (TOP); mỗi vòng cập nhật tech pack (phiên bản, ngày).
8. **Giao**: tech pack PDF + CSV thông số, file họa tiết (tile.svg đúng mm, file tách màu nếu in lưới), flats SVG, phối màu, ghi chú duyệt màu thật.

## Nguyên tắc cốt lõi
- **Thiết kế cho cách sản xuất**: số màu in, khổ in, kiểu lặp, kỹ thuật may quyết định chi phí và độ khả thi - hỏi xưởng trước khi vẽ chi tiết.
- **Họa tiết lặp phải liền mạch**: không thấy đường nối, không tạo sọc/ khoảng trống lặp lại; xem thử nhiều khối và ở tỉ lệ thật trên cơ thể.
- **Tỉ lệ theo sản phẩm**: họa tiết to cho váy/ khăn/ rèm, nhỏ cho áo sơ mi/ đồ trẻ em; motif to bị cắt khi may - kiểm vị trí trên rập ở ngực, mông.
- **Màu duyệt trên vải thật**: hex/ RGB chỉ để trao đổi; duyệt lab dip/ strike-off dưới đèn D65 và đèn cửa hàng; ghi rõ dung sai màu.
- **Thông số có cách đo**: mỗi điểm đo có mô tả cách đo, dung sai và bước nhảy; không có cách đo thì mỗi xưởng đo ra một số.
- **Tech pack là hợp đồng kỹ thuật**: đủ để một xưởng chưa từng gặp bạn làm ra mẫu đúng; đánh số phiên bản, ghi thay đổi.
- **Văn hoá và nguồn gốc**: họa tiết thổ cẩm, trang phục dân tộc có chủ nhân văn hoá - học ý nghĩa, hợp tác/ ghi công nghệ nhân, không dùng họa tiết thiêng sai ngữ cảnh, không gọi "thổ cẩm" cho vải in công nghiệp nếu gây hiểu sai.
- **Nhãn đúng sự thật**: thành phần sợi đúng (tổng 100%), bảo quản đúng thử nghiệm, xuất xứ thật; nhãn hàng hoá theo quy định hiện hành (không phải tư vấn pháp lý).
- **Bền vững nói có bằng chứng**: "hữu cơ", "tái chế", "thân thiện môi trường" chỉ khi có chứng nhận/ tài liệu; không tự vẽ logo chứng nhận.
- **Không sao chép**: không chép họa tiết, logo, thiết kế đặc trưng của thương hiệu khác; tham khảo xu hướng để lấy tinh thần.

## Công cụ (`scripts/textile.py`, chỉ thư viện chuẩn)
```
py scripts/textile.py repeat   assets/print.example.json --out out --png
py scripts/textile.py techpack assets/style.example.json --out out --pdf
py scripts/textile.py fabric   --gsm 180 --area 1.15 --width 180 --qty 200 --efficiency 0.8 --shrink 5
```
- **repeat**: ô gốc `tile` [mm], `type` (`straight` | `half-drop` | `brick` | `mirror`), motif SVG đặt theo tâm `x, y`, cỡ `w`, `rot`, `flip`; ra `tile.svg` là **khối lặp thẳng** dùng cho sản xuất (half-drop = 2 ô ngang, brick = 2 ô dọc, mirror = 2 × 2), `preview.svg/png` (nhiều khối, viền đỏ đánh dấu một khối), `colorways.html/png` (mọi phối màu, tương phản nền/ màu chính). Báo số màu (= số khuôn/ trục), màu ngoài bảng, số khối trên khổ vải.
- **Motif SVG** chỉ dùng màu có trong `palette` (`palette[0]` = nền) để phối màu thay đúng; phối màu = danh sách màu cùng thứ tự.
- **techpack**: 4 trang A4 ngang - tổng quan + hình phẳng, bảng thông số nhảy cỡ (bước đều hoặc danh sách từng bước), BOM + phối màu, quy cách may + thành phần sợi + ký hiệu bảo quản + bản phác nhãn + đóng gói; `measurements.csv`. Ký hiệu bảo quản vẽ giản lược kèm chữ (tham khảo hệ ISO 3758) - nhãn thật dùng bộ ký hiệu chuẩn theo kết quả thử.
- **fabric**: g/m² <-> oz/yd², ước mét và kg vải theo diện tích rập, khổ, hiệu suất giác sơ đồ, co rút, hao hụt.
- PNG/ PDF cần Microsoft Edge + `py -m pip install playwright`.

## Checklist trước khi giao
- [ ] Họa tiết liền mạch, tỉ lệ đã thử ở kích thước thật; số màu đúng phương pháp in; khối lặp chia hết (hoặc đã tính) theo khổ in.
- [ ] Phối màu có tên, mã; đã/ sẽ duyệt màu trên vải thật.
- [ ] Hình phẳng đủ mặt trước/ sau, chi tiết, điểm đo khớp bảng thông số.
- [ ] Thông số: cách đo, dung sai, bước nhảy, cỡ gốc; không giá trị âm; đã cập nhật sau mẫu fit.
- [ ] BOM đủ định mức, đơn vị, vị trí; thành phần sợi tổng 100%; bảo quản, xuất xứ, nhãn đủ nội dung bắt buộc (đã nhờ doanh nghiệp xác nhận).
- [ ] Không sao chép thiết kế người khác; họa tiết văn hoá có ghi công/ hợp tác; tuyên bố bền vững có chứng từ.
- [ ] `techpack` không còn LỖI; giao PDF + CSV + tile.svg + flats + phối màu, có số phiên bản.
