# Giấy và gia công

Giá và khả năng thay đổi theo nhà in: dùng đây để **chọn hướng và đặt câu hỏi**, đừng báo giá. Gợi ý luôn kèm "hỏi nhà in mẫu giấy thật".

## Giấy thường gặp ở Việt Nam
| Giấy | Đặc điểm | Hợp với |
|---|---|---|
| Couche (bóng/mờ) | Mịn, màu rực, bề mặt kín | Brochure, poster, catalogue, tem nhãn, bao bì giấy cứng |
| Bristol / Ivory | Cứng, trắng/kem, hơi xốp | Thiệp, danh thiếp, thẻ treo, hộp mỏng |
| Mỹ thuật (Fedrigoni, Conqueror, Gmund, Fancy) | Có vân/texture, màu đẹp, hút mực | Thiệp cưới cao cấp, danh thiếp thương hiệu |
| Kraft | Nâu tự nhiên, hút mực, màu in sẫm đi | Túi, hộp ecofriendly, tag |
| Duplex (xám/trắng) | Bìa carton ép giấy | Hộp quà, hộp thực phẩm |
| Giấy cotton | Dày, xốp mềm, sang | Thiệp cưới, dập nổi/ép kim đẹp |
| Decal (giấy/PP/PVC) | Dán, chống nước tuỳ loại | Tem nhãn |

Định lượng gợi ý (gsm): flyer 120-150; tờ rơi/brochure 150-200; poster 150-250; lì xì 150-200 (giấy mềm dễ gấp; cứng quá nứt nếp); thiệp 250-350; danh thiếp 300-400; bìa catalogue 250-300; hộp thực phẩm nhẹ 300-350.
Giấy dày hơn 300 gsm cần **cấn** trước khi gấp, nếu không gáy nứt mực.

## Công nghệ in
- **Offset**: số lượng lớn (từ khoảng 500-1000 trở lên), màu đều, chi phí đầu cao. Tách màu CMYK + màu pha.
- **Kỹ thuật số (digital)**: số lượng nhỏ/biến dữ liệu (tên khách), nhanh; màu có thể lệch so với offset.
- **In lụa/in UV phẳng**: vật liệu lạ, chữ in trên nhựa/kim loại.
- **Riso**: in 1-2 màu, hạt đặc trưng, hợp zine/poster nghệ thuật.
- **In khổ lớn (decal, bạt, PP, canvas)**: banner, backdrop; hỏi dpi và bleed riêng (thường 72-100 dpi, bleed 5-10 mm, chừa mép may/lỗ khoen).

## Gia công (post-press)
| Gia công | Làm gì | Cách chuẩn bị file | Lưu ý |
|---|---|---|---|
| Cán màng bóng/mờ/nhám (soft touch) | Phủ lớp màng bảo vệ | Không cần file riêng | Nền đen/đậm dễ trầy khi cán mờ; soft touch sang nhưng đắt |
| Phủ UV toàn phần/**UV chọn vùng (spot UV)** | Bóng cục bộ | Lớp riêng 100% đen, đặt tên `SPOT_UV` | Họa tiết lớn, nét dày >= 0,3 mm; đừng đặt sát mép |
| **Ép kim (hot foil)** vàng/bạc/hồng/hologram | Kim loại dập nhiệt | Lớp riêng 100% đen một màu `FOIL_GOLD`; kèm chọn màu kim | Nét >= 0,25 mm, khoảng hở >= 0,4 mm; không gradient/bán sắc; cần khuôn kẽm |
| **Dập nổi / dập chìm (emboss/deboss)** | Tạo khối | Lớp riêng, có thể kèm kiểu nổi | Cần khuôn đồng; giấy dày >= 250 gsm |
| **Bế (die-cut)** | Cắt hình dáng bất kỳ | File khuôn `CUT` đường vector | Khuôn kẽm; xem dieline; góc nhọn dễ rách giấy |
| **Cấn, bẻ gấp** | Tạo nếp gấp sạch | Đường `FOLD` | Giấy dày: cấn bắt buộc; chiều thớ giấy theo nếp gấp |
| Đục lỗ, xé răng cưa, bo góc | Phụ kiện | Đánh dấu trong khuôn | Bo góc 3-5 mm cho danh thiếp/thiệp |
| Dán keo, bồi, đóng cuốn, lò xo | Hoàn thiện | Ghi chú nhà in | Chừa tai dán 10-15 mm, gáy keo thêm lề |
| Nhũ in lụa, nhũ phát quang, mực nổi | Hiệu ứng | Lớp riêng | Chỉ làm số lượng đủ lớn |

## Lỗi hay gặp
1. Ép kim lên vùng có nền đậm: nhũ vàng trên nền đỏ thường đẹp; vàng trên vàng thì mất. Ghi rõ vùng ép nằm trên màu nào.
2. Nét ép kim quá mảnh hoặc chữ serif nhỏ: bị bít, nhà in sẽ báo.
3. Chữ sát đường bế: dao lệch 1 mm là cắt vào chữ. Cách đường bế/gấp >= 3 mm.
4. Không tính độ dày giấy khi gấp nhiều lớp (hộp, lì xì nhiều nắp): các nắp chồng lệch. Nhờ nhà in chạy mẫu trắng (blank dummy).
5. Chữ trên nắp bị gấp ra sau: **xoay 180 độ** để khi gấp lại đọc xuôi (lì xì nắp trên/đáy).
6. Nền đen kín cán mờ bị trầy: đổi sang cán bóng hoặc UV chọn vùng.

## Câu hỏi cần hỏi nhà in
Chiều thớ giấy? Giấy mẫu thật? Ép kim cần nét tối thiểu bao nhiêu? Có phí khuôn (kẽm/đồng/bế) không và dùng lại lần sau được không? Số lượng tối thiểu? In thử (proof/digital proof) mất mấy ngày? Nhận định dạng nào (PDF/X-1a, AI)? Thời gian giao?
