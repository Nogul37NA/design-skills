# Chiến lược định hướng (wayfinding)

## Người ta tìm đường thế nào
1. **Định hướng**: tôi đang ở đâu? (biển định danh, bản đồ "bạn đang ở đây")
2. **Chọn đường**: đi lối nào đến nơi cần? (bảng chỉ dẫn tổng, biển chỉ hướng)
3. **Theo dõi**: mình vẫn đúng đường chứ? (biển xác nhận, mốc nhận biết, màu khu vực)
4. **Nhận ra đích**: đây là nơi cần đến? (biển định danh cửa/ phòng)
5. **Quay lại/ ra**: lối ra ở đâu, xe để đâu? (biển hai chiều, lối thoát)
Mỗi bước cần một loại biển; thiếu bước nào người dùng phải hỏi.

## Khảo sát
- Mặt bằng các tầng (bản vẽ hoặc ảnh chụp + đo), lối vào (chính, phụ, bãi xe, lối tiếp cận xe lăn), thang máy, thang bộ, điểm đến chính.
- **Đi thử** từ mỗi lối vào đến mỗi điểm đến quan trọng như người lần đầu; chụp ảnh ở mỗi chỗ phân vân.
- Hỏi lễ tân/ bảo vệ: khách hay hỏi đường đến đâu, lạc ở đâu? - đó là chỗ cần biển nhất.
- Ghi: chiều cao trần, vật cản (dầm, ống, sprinkler, camera), ánh sáng ngày/ đêm, vật liệu tường (gắn được không), nguồn điện cho biển sáng.
- Biển cũ: giữ, bỏ, thay; biển do người dùng tự dán (giấy A4) là dấu hiệu thiếu biển.

## Điểm ra quyết định
- Lối vào, sảnh, ngã rẽ/ ngã ba, đầu và cuối thang (máy và bộ), cửa ra bãi xe, chỗ đổi tầng/ khu.
- Biển đặt **trước** điểm rẽ đủ xa để người đi kịp quyết định (đi bộ 3-5 m; xe chạy: tính theo tốc độ - `sign.py size --speed`).
- Tuyến thẳng dài (> 30-50 m) không có biển: thêm biển xác nhận hoặc mốc (màu, đồ hoạ tường).
- Vẽ **sơ đồ luồng**: điểm đến (nút) và đường (cạnh), đánh số điểm ra quyết định; sơ đồ vị trí biển trong `build` dùng `x, y, face`.

## Đặt tên điểm đến
- Ngắn, quen thuộc với người dùng (không phải tên nội bộ): "Quầy thanh toán", không "Thu ngân khối B2".
- Danh sách **tên chuẩn** (bảng nomenclature) song ngữ, dùng cho biển, bản đồ, website, ứng dụng, lời lễ tân.
- Đánh số phòng có logic: tầng + số (101, 102… tầng 1), số chẵn một bên hành lang, số lẻ bên kia; tên + số cho phòng họp ("Phòng Sen 101").
- Gom khu: khu A/B/C, toà, màu khu; điểm đến xa chỉ khu, gần mới chỉ phòng.
- Tiếng Anh: dùng từ phổ biến ("Toilets", "Lift"/"Elevator" - chọn một), kiểm với người bản ngữ; không dịch tên riêng (Phòng Sen -> "Lotus room" chỉ khi muốn dịch nghĩa).

## Họ biển
| Loại | Mục đích | Nội dung | Vị trí |
|---|---|---|---|
| Biển mặt tiền/ pylon/ totem ngoài trời | nhận ra công trình, lối vào | tên, logo, số nhà, giờ mở cửa | mặt tiền, cổng, đường vào |
| Bảng chỉ dẫn tổng (directory) | tổng quan khu/ tầng | danh sách điểm đến + tầng/ khu, bản đồ "bạn đang ở đây" | sảnh, đầu thang |
| Biển chỉ hướng treo trần | chỉ hướng từ xa | 2-4 điểm đến + mũi tên | trên lối đi chính, ngã rẽ |
| Biển chỉ hướng gắn tường | chỉ hướng tầm gần | 4-6 điểm đến + mũi tên | ngã rẽ, cạnh thang |
| Biển định danh tầng/ thang | đang ở tầng nào | số tầng lớn, nội dung tầng | sảnh thang máy, chiếu nghỉ thang bộ |
| Biển định danh phòng/ cửa | nhận ra đích | tên, số phòng, chức năng | cạnh cửa phía tay nắm |
| Biển quy định/ thông tin | luật, giờ, cấm | biểu tượng + câu ngắn | nơi áp dụng |
| Biển an toàn/ PCCC | thoát nạn, thiết bị PCCC | theo quy chuẩn | theo quy chuẩn và thẩm duyệt |
| Biển tạm/ sự kiện | thay đổi ngắn hạn | rõ ràng, cùng phong cách | chân đứng, khung A |

## Viết nội dung biển
- Thứ tự trên biển chỉ hướng: **thẳng (↑) trước, rồi trái (←), rồi phải (→)**, hoặc nhóm theo hướng; trong nhóm sắp theo khoảng cách gần -> xa hoặc theo bảng chữ cái - chọn một quy tắc cho cả hệ.
- Mũi tên đặt cùng phía hướng chỉ (trái chỉ trái ở mép trái; phải ở mép phải); biển treo trần có thể chia hai cột trái/ phải (`columns: 2`).
- Mũi tên ↑ = đi thẳng (hoặc lên tầng khi đứng ở thang); mũi tên chéo ↗ = rẽ phải ở phía trước/ lên thang.
- Không viết câu ("Vui lòng đi thẳng để đến nhà vệ sinh") - chỉ "↑ Vệ sinh".
- Biển quy định: câu khẳng định lịch sự, ngắn ("Không hút thuốc" + biểu tượng), lý do khi cần ("Sàn ướt").

## Bản đồ "bạn đang ở đây"
- Xoay bản đồ **theo hướng người đứng nhìn** (phía trước mặt ở phía trên bản đồ), không nhất thiết hướng bắc lên trên.
- Chấm "Bạn đang ở đây" nổi bật, kèm mũi tên hướng nhìn; điểm đến chính có biểu tượng/ chữ; lối tiếp cận cho xe lăn, thang máy, nhà vệ sinh tiếp cận.
- Đơn giản hoá mặt bằng (khối, không chi tiết kiến trúc), đặt ở tầm mắt (giữa bản đồ ~1,4 m).

## Hệ thống số và màu khu
- Màu khu giúp nhớ ("Khu xanh"), nhưng **không dùng màu là kênh duy nhất** (kèm chữ/ số) - người mù màu.
- 4-6 màu khu tối đa, phân biệt rõ cả độ sáng.
- Số tầng: thống nhất "Tầng 1" = tầng trệt hay tầng trên trệt (Việt Nam thường gọi trệt = tầng 1, nhưng một số toà dùng G/ L); ghi rõ trong thang máy và bảng chỉ dẫn.

## Số lượng và ưu tiên
- Ít biển đúng chỗ tốt hơn nhiều biển: mỗi biển thêm là thêm chữ phải đọc.
- Ưu tiên ngân sách: lối vào và sảnh -> điểm ra quyết định chính -> định danh phòng -> biển xác nhận -> đồ hoạ trang trí.
- Biển kỹ thuật số (màn hình) cho nội dung thay đổi (lịch phòng họp, sự kiện); nội dung cố định vẫn dùng biển tĩnh (bền, không cần điện).
