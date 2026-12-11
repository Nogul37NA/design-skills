# Color

## 1. Cấu trúc màu của một dự án
- Brand/primary: 1 màu thương hiệu (nhận diện, CTA chính).
- Accent: 0-1 màu nhấn tương phản (khoảnh khắc đặc biệt).
- Neutral: thang 10-12 bậc, ngả nhẹ theo sắc thương hiệu.
- Semantic: success, warning, danger, info (chỉ khi UI cần).
- Surface: nền trang, thẻ, overlay; text: chính, phụ, mờ, đảo.

## 2. Quy tắc 60-30-10
- 60%: nền và trung tính (nền trang, khoảng trắng).
- 30%: màu phụ/bề mặt (thẻ, khối nền section, chữ phụ).
- 10%: màu nhấn/brand (CTA, link, điểm nhấn, icon quan trọng).
Màu nhấn dùng càng ít càng có sức nặng. Mỗi màn hình chỉ 1 màu nhấn chính; CTA chính nên là phần tử duy nhất dùng màu nhấn ở mức bão hoà cao nhất.

## 3. Dựng palette từ màu thương hiệu
Cho màu brand B (hex):
1. Đổi sang HSL/OKLCH. Giữ hue H, tạo thang 50-950 bằng cách đổi lightness: 50≈97%, 100≈94%, 200≈86%, 300≈76%, 400≈64%, 500≈B (≈50-55%), 600≈44%, 700≈36%, 800≈27%, 900≈20%, 950≈12%. Giảm bão hoà ở hai đầu (rất sáng/rất tối) 10-25%.
2. Primary dùng cho nền nút = bậc 500-600 (kiểm tra chữ trắng ≥ 4.5:1; không đạt thì xuống 600-700).
3. Neutral: lấy hue của brand, saturation 4-10%, lightness theo thang trên. Ví dụ brand xanh dương → neutral xám xanh (#0F172A, #1E293B, #475569, #94A3B8, #E2E8F0, #F8FAFC).
4. Accent: chọn hue cách brand 150-210° (bù) hoặc ±30° (tương tự). Giữ lightness/chroma tương đương brand để hài hoà.
5. Semantic: success ~ hue 140-160, warning ~ 35-45, danger ~ 0-10, info ~ 210-220; tinh chỉnh để hợp độ bão hoà của palette.
6. Kiểm tra: mọi cặp text/nền dùng thật ≥ AA. Ghi bảng cặp đã kiểm.

Nếu không có màu thương hiệu: chọn theo ngành và cảm xúc rồi tinh chỉnh khác mặc định: xanh dương → tin cậy (tránh #3B82F6 mặc định, thử teal-xanh biển hoặc xanh cobalt); xanh lá → sức khoẻ/tăng trưởng; cam/đỏ gạch → ấm, ẩm thực; vàng kem + nâu → thủ công; đen/trắng + 1 màu nhấn → cao cấp. Tránh tím-xanh mặc định.

## 4. Tương phản (WCAG 2.2)
| Phần tử | Tỉ lệ tối thiểu AA | AAA |
|---|---|---|
| Chữ thường (< 24px, hoặc < 18.66px đậm) | 4.5:1 | 7:1 |
| Chữ lớn (≥ 24px hoặc ≥ 18.66px đậm) | 3:1 | 4.5:1 |
| Thành phần UI, viền input, icon có nghĩa | 3:1 | - |
| Focus indicator | 3:1 với nền kề | - |
Chữ trang trí/vô hiệu hoá được miễn nhưng vẫn nên đọc được.

Công thức: L = 0.2126 R + 0.7152 G + 0.0722 B (kênh đã tuyến tính hoá: c≤0.03928 ? c/12.92 : ((c+0.055)/1.055)^2.4); ratio = (L1+0.05)/(L2+0.05) với L1 sáng hơn. Dùng công cụ/hàm tính, không ước lượng bằng mắt.
Cặp tham khảo: #111827 trên #FFFFFF ≈ 17:1; #4B5563 trên #FFFFFF ≈ 7.6:1; #6B7280 trên #FFFFFF ≈ 4.8:1 (tối thiểu cho chữ phụ); #9CA3AF trên #FFFFFF ≈ 2.5:1 (không dùng cho chữ).
Chữ trên ảnh: thêm lớp phủ tối (gradient/scrim 40-60%) hoặc khối nền; kiểm tra ở vùng ảnh sáng nhất.
Đừng dùng màu làm tín hiệu duy nhất (lỗi đỏ/xanh cần thêm icon/chữ). Kiểm tra mô phỏng mù màu đỏ-xanh.

## 5. Dark mode
- Nền không đen thuần: #0F1115-#16181D; bề mặt nâng cao sáng dần (+3-6% lightness mỗi tầng) thay cho bóng đổ.
- Chữ chính không trắng thuần: #E6E8EC-#F2F3F5 (opacity 87%/60%/38% cho chính/phụ/mờ); tránh tương phản quá gắt gây chói.
- Giảm bão hoà màu nhấn 10-20% và tăng lightness (bậc 300-400 thay cho 500-600) để đạt ≥ 4.5:1 trên nền tối.
- Viền/divider: trắng alpha 8-14%.
- Ảnh và minh hoạ: giảm độ sáng nhẹ hoặc chuẩn bị biến thể; logo cần bản đảo màu.
- Cấu trúc: dùng semantic token và ghi đè trong `[data-theme="dark"]` hoặc `@media (prefers-color-scheme: dark)`; không viết lại component.
- Kiểm tra lại toàn bộ cặp tương phản ở dark mode, không giả định.

## 6. Dùng màu có chủ đích
- Hạn chế: tối đa 1 brand + 1 accent + neutral + semantic. Mỗi màu thêm vào cần lý do.
- Gradient: dùng ít, cùng họ màu (analogous, chênh hue ≤ 40°), góc và điểm dừng có chủ ý. Tránh gradient tím-xanh/tím-hồng mặc định, mesh gradient mờ nhoè làm nền chung chung.
- Nền section: xen kẽ 2-3 sắc nền (trắng, neutral-50, brand-50 hoặc brand đậm) thay vì mỗi section một màu.
- Trạng thái: hover = tối/sáng hơn 1 bậc; active = 2 bậc; disabled = giảm alpha + con trỏ not-allowed; focus = outline 2-3px tương phản.
- Màu chia sẻ cho in/social: kiểm tra màu trên màn hình nhỏ và dưới ánh sáng ngoài trời; sRGB là chuẩn an toàn. CMYK cần chuyển và kiểm tra riêng.

## 7. Bảng ví dụ palette (tham khảo, điều chỉnh theo brief)
| Gu | Nền | Chữ | Brand | Accent |
|---|---|---|---|---|
| Editorial ấm | #FAF7F2 | #1F1B16 | #B5472B | #2F5D50 |
| Fintech tin cậy | #F6F8FB | #0B1B33 | #0B5FFF -> tinh chỉnh #1D4ED8 | #F59E0B |
| Wellness | #F4F7F2 | #1C2A22 | #3E7C59 | #E8B04B |
| Tech tối | #0F1115 | #E6E8EC | #6EE7B7 | #F472B6 (dùng ít) |
| Sang trọng | #0E0E0E | #F2EBDD | #C8A25A | #8C1D2C |
Chỉ là điểm khởi đầu; luôn kiểm tra contrast và điều chỉnh cho brief thật.
