# Chiến lược và bố cục thực đơn

## Bắt đầu từ quán, không từ mẫu
- **Định vị**: bình dân nhanh - gọn - rõ giá; tầm trung - gợi ngon, có điểm nhấn; cao cấp - ít món, nhiều khoảng trống, không ảnh, giá tiết chế.
- **Bối cảnh đọc**: tại bàn (cầm tay, vài phút), tại quầy (đứng xếp hàng, vài chục giây, đọc từ xa), mang về/ giao hàng (điện thoại).
- **Mục tiêu kinh doanh**: tăng giá trị đơn (món kèm, cỡ lớn, combo), đẩy món lãi cao, giảm thời gian gọi món, giảm hỏi nhân viên.

## Số món và cấu trúc
- 4-7 mục; mỗi mục khoảng 5-7 món (tối đa ~10). Nhiều hơn: khách mỏi, quay về món quen, bếp tồn nguyên liệu.
- Thứ tự mục theo trình tự gọi: khai vị -> chính -> kèm -> tráng miệng -> đồ uống; quán cà phê: cà phê -> trà -> đá xay/ nước ép -> bánh.
- Mục "Đặc biệt của quán"/ "Theo mùa" đặt đầu hoặc trong khung riêng.
- Món kèm, topping, thêm cỡ: đặt ngay dưới nhóm món liên quan ("Thêm trân châu +8").
- Combo/ set: nêu rõ gồm gì, tiết kiệm gì; đặt cạnh món lẻ tương ứng.

## Điểm nhìn và vị trí
- Nghiên cứu về "vùng vàng" (giữa trên, góc phải trên) không nhất quán; điều chắc hơn: **khách đọc thực đơn gần như đọc sách** - từ trên trái, lướt theo cột, dừng ở chỗ nổi bật.
- Hiệu ứng đầu - cuối: món đầu và cuối mỗi mục được nhớ và gọi nhiều hơn -> đặt món muốn bán ở đó; món phổ biến ai cũng tìm (cà phê sữa) để giữa cũng bán.
- **Đóng khung/ nền nhạt/ biểu tượng** kéo mắt: dùng cho 1-2 món mỗi mục (Ngôi sao hoặc Câu đố lãi cao). Mọi thứ nổi bật = không gì nổi bật.
- Khoảng trống quanh một món cũng là cách nhấn (sang hơn khung).
- Món neo giá: một món giá cao đặt đầu mục làm các món sau trông hợp lý - dùng có chủ ý, đừng lạm dụng.

## Trình bày giá
- Giá đặt ngay sau tên/ cuối dòng tên, cùng kiểu chữ, không đậm hơn tên.
- Tránh cột giá dóng phải với **chấm dẫn** kéo mắt đọc dọc cột giá để so giá; nếu bố cục cần dóng phải, giữ cột hẹp, không chấm dẫn. (Bình dân/ nhanh: dóng cột giúp tìm nhanh - chấp nhận được.)
- Bỏ ký hiệu tiền lặp lại: "65" hoặc "65K" + một dòng "Giá tính bằng nghìn đồng". Quán nhắm khách du lịch: cân nhắc ghi đủ "65.000" để khỏi nhầm.
- Không xếp theo giá tăng/ giảm dần.
- Giá tròn (65, 70) trông sạch và sang; giá 49/ 69/ 99 gợi "hời" - hợp bình dân, chuỗi. Nhất quán một kiểu.
- Nhiều cỡ: tiêu đề cột S/ M/ L một lần ở đầu mục, giá dóng theo cột.
- Phụ thu (lễ Tết, phòng riêng, mang đồ ngoài) và phí phục vụ: ghi rõ ở chân thực đơn.

## Phân tích thực đơn (menu engineering)
- Dữ liệu mỗi món, cùng một kỳ (ví dụ 4 tuần): số phần bán, giá bán (trừ thuế), giá vốn nguyên liệu một phần.
- **Lãi gộp/ phần** = giá bán - giá vốn. **% giá vốn** = giá vốn/ giá bán (tham khảo phổ biến: đồ ăn 28-35%, đồ uống 20-30% - tuỳ mô hình).
- So trong **cùng một mục**: ngưỡng phổ biến = 70% x (100%/ số món); ngưỡng lãi = lãi gộp bình quân có trọng số theo số bán.
| Nhóm | Phổ biến | Lãi | Việc làm |
|---|---|---|---|
| Ngôi sao | cao | cao | giữ vị trí đẹp, giữ chất lượng, không khuyến mãi |
| Ngựa thồ | cao | thấp | tăng giá nhẹ, giảm giá vốn/ định lượng, ghép món lãi cao, bớt nổi bật |
| Câu đố | thấp | cao | đổi tên/ mô tả, đưa lên đầu mục/ đóng khung, nhân viên gợi ý, cho thử |
| Yếu | thấp | thấp | bỏ, hoặc đổi công thức; giữ nếu có lý do (món cho trẻ em, món chay duy nhất) |
- Nhìn lãi gộp tuyệt đối, không chỉ %: món giá vốn 40% nhưng lãi 60.000/ phần có thể tốt hơn món 25% lãi 30.000.
- Lặp lại mỗi quý; mỗi lần đổi thực đơn chỉ đổi vài thứ để biết cái gì có tác dụng.
- `menukit.py engineer` tính các số này từ `cost`, `sold`; chưa tính nhân công, hao hụt, thời gian chế biến.

## Các loại thực đơn
- **Thực đơn chính** (à la carte): theo các nguyên tắc trên.
- **Set/ thực đơn cố định/ thực đơn tiệc**: trình bày theo trình tự món, canh giữa, ít chữ, một giá cho cả set; ghi số người, đồ uống gồm hay chưa; tiệc cưới/ hội nghị: tên sự kiện, ngày (xem `event-invitation-design`).
- **Đồ uống/ rượu**: nhóm theo loại (bia, rượu vang theo vùng/ giống nho, cocktail, không cồn); vang ghi niên vụ, vùng, giá ly/ chai; cocktail ghi thành phần chính.
- **Trẻ em**: ít món, chữ lớn, phần nhỏ, ghi dị ứng rõ.
- **Theo mùa/ hôm nay**: tờ rời/ bảng phấn/ kẹp bàn - dễ thay, kích thích thử món mới.
- **Mang về/ giao hàng**: món chịu được vận chuyển, ảnh rõ, tên ngắn; giá có thể khác tại quán - chủ ý và nhất quán.
- **Kẹp bàn/ tent card**: 1-3 món muốn đẩy (tráng miệng, đồ uống theo mùa), có ảnh, đặt trong tầm mắt suốt bữa.
