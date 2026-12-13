---
name: brand-identity
description: "Nhận diện thương hiệu: định vị, cá tính, tên và slogan, logo và biến thể, hệ màu, font, brand guideline, danh thiếp, văn phòng phẩm; sinh tokens.css và trang guideline từ brand.json. Luôn dùng khi làm logo, bộ nhận diện, thương hiệu mới, đặt tên thương hiệu, brand guideline (kể cả cho logo có sẵn), rebrand."
---

# Brand Identity

Nhận diện thương hiệu = một hệ thống nhỏ, nhất quán, dùng được ở mọi nơi (web, in, bao bì, mạng xã hội), chứ không chỉ là logo. Skill nền: `design-foundations` (chữ, màu, bố cục). Skill ứng dụng dùng hệ này: `web-landing-design`, `social-visual-design`, `event-invitation-design`, `packaging-design`, `print-production`.

## Khi nào đọc file nào
- Chiến lược: định vị, cá tính, giọng nói, đặt tên, slogan, brief thương hiệu: `references/strategy.md`
- Logo: loại logo, quy trình, vẽ SVG, biến thể, vùng trống, cỡ nhỏ nhất, lỗi, checklist: `references/logo.md`
- Hệ màu, chữ, họa tiết, hình ảnh, icon, lưới, token: `references/visual-system.md`
- Ứng dụng: danh thiếp, văn phòng phẩm, social, bao bì, bảng hiệu, email, đồng phục; thứ tự làm: `references/applications.md`
- Dựng nhanh guideline + token: `scripts/brand_kit.py` với `assets/brand.example.json`
- Danh thiếp 90 x 54 mm in được: `assets/business-card-template.html` (xuất bằng `print-production`)

## Quy trình (theo thứ tự)
1. **Brief thương hiệu** (một lượt, thiếu mới hỏi): doanh nghiệp làm gì, cho ai, khác đối thủ ở điểm nào; 3 từ tính cách; đối tượng và kênh chính; đối thủ/ví dụ thích và không thích; đã có tên, logo, màu, font chưa (**giữ cái đã có** nếu người dùng không nói đổi); ngân sách in và gia công; cần những ứng dụng nào.
2. **Chiến lược tối thiểu** trong một trang (`strategy.md`): câu định vị, 3 giá trị, 3 từ cá tính (và 3 từ "không phải"), giọng nói, khách hàng mẫu. Không có chiến lược thì mọi lựa chọn hình ảnh sau chỉ là thẩm mỹ cá nhân.
3. **Hai đến ba hướng** (concept) khác nhau thật: mỗi hướng có tên, ý tưởng, thử trên 3 ứng dụng (logo + danh thiếp + một ảnh social). Người dùng chọn, rồi mới tinh chỉnh một hướng.
4. **Logo trước, hệ thống sau**: logo, biến thể, kiểm tra nhỏ/đơn sắc (`logo.md`); rồi màu, chữ, họa tiết, ảnh (`visual-system.md`).
5. **Ghi vào `brand.json`** và chạy `scripts/brand_kit.py` để có `tokens.css`, bảng tương phản và trang guideline. Số liệu (màu, font) chỉ ở một chỗ, mọi nơi khác đọc từ đó.
6. **Dựng ứng dụng ưu tiên** (`applications.md`): danh thiếp, avatar/cover social, mẫu bài đăng, rồi in ấn/bao bì. In ấn theo `print-production`; bao bì theo `packaging-design`.
7. **Bàn giao**: guideline (HTML/PDF), logo SVG + PNG các biến thể, tokens.css, bảng màu (HEX, RGB, CMYK gần đúng, Pantone gần đúng nếu có), font và giấy phép, mẫu ứng dụng. Danh sách việc người dùng cần làm: kiểm tra đăng ký nhãn hiệu, mua/kiểm giấy phép font, in thử màu.

## Nguyên tắc cốt lõi
- **Một ý chính, nhắc lại ở mọi nơi.** Một hình/đường nét/quy tắc màu đặc trưng, không phải nhiều chi tiết mỗi nơi một kiểu. Hệ thống tốt nhận ra được khi che logo.
- **Hạn chế để nhận diện**: tối đa 2 font family, 1 màu chủ đạo + 1 nhấn + neutral, 1 phong cách hình. Nhiều lựa chọn = không có nhận diện.
- **Logo phải sống sót ở cỡ nhỏ và một màu**: thử ở 16 px favicon, 20 mm in, đen trắng, nền màu, nền ảnh. Chi tiết nhỏ hoặc gradient là rủi ro lớn nhất.
- **Chữ là xương sống ở Việt Nam**: font phải đủ dấu tiếng Việt (kiểm "Ắ Ệ Ữ Ợ Ẳ" ở mọi cỡ); logo có dấu cần thiết kế dấu, không để dấu đè lên nét khác.
- **Màu có vai trò**: mỗi màu có việc (nền, chữ, nhấn, cảnh báo) và cặp chữ/nền đã kiểm tỉ lệ >= 4,5:1; kiểm bằng script, không đoán bằng mắt.
- **Màu in khác màu hình**: định nghĩa màu trên màn hình (HEX) và bản in (CMYK/Pantone gần đúng), ghi rõ cái nào là chuẩn; xem `print-production/references/color-print.md`.
- **Phù hợp ngành và tầm cỡ**: quán nhỏ cần logo vẽ tay ấm, công ty tài chính cần chắc chắn; nhưng khác biệt trong ngành mới là giá trị.
- **Pháp lý**: không dùng ảnh, icon, font, mẫu logo có bản quyền hoặc đã có người đăng ký; khuyên người dùng **kiểm tra trùng nhãn hiệu** (Cục Sở hữu trí tuệ, tra cứu trực tuyến) trước khi in số lượng lớn. Skill không phải tư vấn pháp lý.
- **Thành thật về giới hạn**: AI/HTML làm tốt logo chữ, biểu tượng hình học, hệ thống và ứng dụng; logo minh hoạ phức tạp cần hoạ sĩ. Nói rõ khi vượt khả năng.
- **Tên và slogan**: chỉ đề xuất, người dùng quyết; kiểm đọc to, dấu, nghĩa ở tiếng Việt và tiếng Anh, tên miền và mạng xã hội còn trống (người dùng tự kiểm).

## Dựng guideline và token
```
py scripts/brand_kit.py assets/brand.example.json --out-dir ./brand
```
Đầu ra trong `./brand/`:
- `tokens.css`: biến CSS `--color-*`, `--font-*`, `--radius`, `--space-*`
- `brand-guideline.html`: bìa, câu chuyện, logo (vùng trống, cỡ nhỏ nhất), màu (HEX/RGB/CMYK gần đúng), chữ (mẫu có tiếng Việt), **ma trận tương phản** chữ/nền, giọng nói, việc nên/không nên
- `contrast.txt`: danh sách cặp màu và tỉ lệ; cặp dưới 4,5:1 được cảnh báo
Sửa `brand.json` và chạy lại; đừng sửa tay trong HTML sinh ra. Muốn PDF: mở HTML bằng Edge, in ra PDF khổ A4 ngang, hoặc `print-production/scripts/render_print.py`.

## Checklist trước khi giao
- [ ] Brief và chiến lược một trang đã chốt; cá tính nhìn thấy được trong thiết kế (không chỉ nằm trong chữ).
- [ ] Logo: thu nhỏ 16 px/20 mm vẫn đọc; đơn sắc đen/trắng; nền tối/sáng/ảnh; vùng trống và cỡ nhỏ nhất đã ghi.
- [ ] Biến thể logo đủ: chính, ngang/dọc, biểu tượng riêng, một màu, đảo màu; file SVG vector sạch.
- [ ] Màu: mỗi màu có vai trò; mọi cặp chữ/nền dùng thật đạt >= 4,5:1 (chữ lớn >= 3:1); có HEX, RGB, CMYK gần đúng.
- [ ] Chữ: <= 2 family, đủ dấu tiếng Việt, giấy phép dùng thương mại rõ, có thang cỡ.
- [ ] Hệ thống nhận ra khi che logo (màu + chữ + họa tiết).
- [ ] Ứng dụng ưu tiên đã dựng thử (danh thiếp, social, một món in/bao bì) và đặt cạnh nhau như một bộ.
- [ ] Guideline có "nên / không nên" bằng hình; file bàn giao đủ, tên rõ.
- [ ] Đã dặn người dùng: kiểm nhãn hiệu, giấy phép font/ảnh, in thử màu; không bịa chứng nhận, số liệu, câu chuyện thương hiệu.
