---
name: display-ads
description: "Quảng cáo hiển thị: banner HTML5 và ảnh tĩnh đủ cỡ (300x250, 728x90, 160x600, 970x250, 320x50…), ảnh quảng cáo Facebook/ Instagram/ TikTok Ads, hoạt ảnh banner, clickTag, ảnh dự phòng, giới hạn dung lượng, chính sách quảng cáo, A/B, UTM. Luôn dùng khi làm banner quảng cáo, Google Display, Facebook Ads."
---

# Display Ads

Banner quảng cáo được nhìn **1-2 giây, ở rìa trang, không ai chủ động tìm**. Nó chỉ làm được một việc: để lại một ý và một lý do bấm. Thiết kế banner = một thông điệp + thứ bậc cực rõ + đúng thông số kỹ thuật của nền tảng (dung lượng, thời lượng, clickTag) trên **cả bộ cỡ**. Dùng cùng: `brand-identity` (màu, logo), `social-visual-design` (ảnh bài đăng, key visual), `motion-design` (nguyên lý chuyển động), `photo-art-direction` (ảnh sản phẩm), `web-landing-design` (trang đích khớp thông điệp), `accessibility-localization` (tương phản, song ngữ), `email-design` (cùng chiến dịch qua email).

## Khi nào đọc file nào
- Thiết kế creative: thông điệp, thứ bậc, bố cục theo cỡ, chữ, màu, nút, hoạt ảnh, bộ cỡ ưu tiên, creative mạng xã hội, thử nghiệm A/B: `references/ad-creative.md`
- Thông số kỹ thuật: HTML5 (cấu trúc zip, clickTag, ad.size, dung lượng, thời lượng, tài nguyên ngoài), ảnh tĩnh, quảng cáo thích ứng, vùng an toàn, quy trình nộp và lỗi bị từ chối: `references/ad-specs.md`
- Chính sách và đo lường: nội dung bị cấm/ hạn chế, tuyên bố và ưu đãi trung thực, quy định quảng cáo, UTM, chỉ số, tần suất: `references/policy-measurement.md`
- Công cụ: `scripts/adkit.py`; mẫu: `assets/campaign.example.json` + `logo.png`, `product-hop-sen.jpg`

## Quy trình
1. **Brief** (thiếu mới hỏi): mục tiêu (nhận biết, truy cập, mua), người xem, **một thông điệp/ ưu đãi**, trang đích, nền tảng (Google Ads, DV360/ CM360, mạng quảng cáo trong nước, Meta, TikTok), danh sách cỡ, hạn nộp, tài sản có sẵn (logo, ảnh sản phẩm).
2. **Thông điệp**: tiêu đề <= 6-8 tiếng, một lợi ích/ ưu đãi cụ thể, nút dạng động từ; nếu động: 2-3 khung, khung cuối tự đứng được (logo + ưu đãi + nút).
3. **Thiết kế cỡ gốc** 300x250 (hoặc 1080x1080 cho mạng xã hội): thứ bậc logo - thông điệp - sản phẩm - nút; kiểm ở kích thước thật 100%.
4. **Dựng cả bộ**: viết `campaign.json`, `py scripts/adkit.py build campaign.json --out out --png` -> HTML5 từng cỡ + zip, ảnh dự phòng, ảnh tĩnh, `overview.png`, `frames-*.png`.
5. **Kiểm**: đọc LỖI/ CẢNH BÁO (tràn chữ, dung lượng, thời lượng, clickTag, tương phản); xem `overview.png` ở 100%; chỉnh chữ cho cỡ khó (320x50, 160x600).
6. **Xem trước trên nền tảng**: tải zip lên công cụ kiểm tra/ xem trước của nền tảng, bấm thử, kiểm trang đích và UTM.
7. **Giao**: zip từng cỡ + ảnh dự phòng + ảnh tĩnh, bảng cỡ/ dung lượng, URL đích + UTM, ghi chú biến thể A/B, nguồn ảnh và quyền sử dụng.

## Nguyên tắc cốt lõi
- **Một banner, một ý**: một tiêu đề, một hình, một nút. Thêm ý là giảm hiệu quả.
- **Đọc được trong 1 giây ở kích thước thật**: tiêu đề lớn, tương phản >= 4,5:1, không chữ dưới 9-10 px; thử thu nhỏ bằng bàn tay che.
- **Thương hiệu luôn hiện**: logo có mặt ở mọi khung (kể cả khi người xem chỉ thấy 1 giây).
- **Nút rõ là nút**: khối màu tương phản, động từ ("Đặt quà Tết", "Xem ưu đãi"), không "Bấm vào đây".
- **Khung cuối là quảng cáo hoàn chỉnh**: hoạt ảnh dừng ở đó; ảnh dự phòng = khung cuối.
- **Chuyển động phục vụ đọc**: xuất hiện nhẹ, mỗi khung >= 2-3 giây, tổng <= 30 giây, <= 3 vòng, không nhấp nháy; tôn trọng giảm chuyển động.
- **Mỗi tỉ lệ một bố cục**: không co kéo một thiết kế cho mọi cỡ - hộp, dọc, ngang, dải mỏng sắp xếp lại; dải 320x50 chỉ còn logo + một dòng + nút.
- **Nhẹ và tự chứa**: zip <= 150 KB (thông dụng), không tải tài nguyên ngoài, phông nhúng chỉ tập ký tự cần; ảnh nén.
- **clickTag, không URL viết cứng**: nền tảng cần thay URL để đo lượt bấm.
- **Trung thực**: ưu đãi, giá, hạn đúng với trang đích; không giả nút hệ thống, không "Bạn đã trúng thưởng", không trước/ sau gây hiểu lầm; tuân thủ chính sách ngành hàng.
- **Trang đích khớp banner**: cùng thông điệp, hình, ưu đãi - nếu không, lượt bấm thành lượt thoát.

## Công cụ (`scripts/adkit.py`, chỉ thư viện chuẩn)
```
py scripts/adkit.py build assets/campaign.example.json --out out --png
py scripts/adkit.py check out
```
- **Spec**: `name` (không dấu), `brand_name`, `platform` (`google-ads` | `generic`), `click_url` (https, có UTM), `brand` {`bg`, `text`, `primary`, `on_primary`, `font`, `heading_font`}, `font_mode` (`embed` nhúng tập latin + vietnamese ~34 KB/ phông, hoặc `system`), `logo`, `product`, `frames` [{`text`, `sub`, `dur` giây}], `static_frame` (khung cho ảnh tĩnh, mặc định khung cuối), `cta`, `legal`, `loops` (<= 3), `html5_sizes`, `static_sizes`, `border`.
- **build**: mỗi cỡ HTML5 một thư mục tự chứa (`index.html` CSS nội tuyến, ảnh, phông) + zip; bố cục chọn theo tỉ lệ (`box`, `tall`, `wide`, `strip`), vùng an toàn trên 14%/ dưới 20% cho story; chữ tự co để vừa hộp (ước lượng) rồi **trình duyệt đo lại** khi `--png` và báo LỖI nếu còn tràn; hoạt ảnh CSS theo khung, dừng ở khung cuối; `clickTag` kiểu Google Ads hoặc đọc từ tham số URL (`generic`); `meta ad.size`; viền 1 px khi nền gần trắng; `--png` ra ảnh dự phòng JPG (khung cuối), ảnh tĩnh JPG, `overview.png`, `frames-<cỡ>.png`.
- **check**: zip/ thư mục > 150 KB, số tệp, loại tệp, tên tệp có dấu, thiếu `index.html`/ `ad.size`/ `clickTag`, URL viết cứng, tài nguyên ngoài, iframe/ video/ form, hoạt ảnh vô hạn hoặc > 30 s, chữ < 9 px, ảnh > 150 KB; khi build thêm: https, UTM, độ dài tiêu đề, thời lượng khung, VIẾT HOA/ "!!", tương phản, thiếu logo, dòng điều kiện dài.
- Giới hạn trong script là mức thông dụng - **đối chiếu trang thông số hiện hành của nền tảng** (chúng thay đổi và khác nhau giữa mạng quảng cáo).

## Checklist trước khi nộp
- [ ] Một thông điệp, tiêu đề <= 6-8 tiếng, nút động từ; logo ở mọi khung; khung cuối đủ nghĩa.
- [ ] Đã xem từng cỡ ở 100%: không tràn/ cắt chữ, chữ nhỏ nhất đọc được, sản phẩm rõ.
- [ ] Tương phản đạt; không nhấp nháy; hoạt ảnh <= 30 s, <= 3 vòng, dừng ở khung cuối.
- [ ] Mỗi zip <= giới hạn nền tảng, có `index.html`, `ad.size`, clickTag, không tài nguyên ngoài, tên tệp không dấu.
- [ ] Ảnh dự phòng và ảnh tĩnh đúng kích thước, <= 150 KB (hoặc theo nền tảng); story giữ vùng an toàn.
- [ ] `click_url` https, đúng trang, có UTM; trang đích khớp ưu đãi và hoạt động trên điện thoại.
- [ ] Ưu đãi, giá, hạn, điều kiện chính xác; nội dung đúng chính sách ngành; có quyền dùng ảnh, phông, nhạc.
- [ ] Đã tải lên công cụ xem trước/ kiểm tra của nền tảng và bấm thử.
