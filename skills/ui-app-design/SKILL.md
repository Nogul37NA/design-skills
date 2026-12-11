---
name: ui-app-design
description: "Thiết kế UI/UX ứng dụng và sản phẩm số: app di động, web app, dashboard/ trang admin, công cụ nội bộ; nhiệm vụ người dùng, sơ đồ cấu trúc, luồng màn hình, wireframe, màn hình đủ trạng thái (trống, lỗi, tải), token sáng/ tối, prototype bấm được, đăng nhập OTP, thanh toán, địa chỉ, tiền đồng. Luôn dùng khi thiết kế app, màn hình, dashboard, wireframe, user flow, giao diện phần mềm."
---

# UI & App Design

Giao diện tốt giúp người dùng **hoàn thành một việc** nhanh, ít lỗi, không phải nghĩ. Trang trí đến sau. Khác với `web-landing-design` (trang thuyết phục, bán hàng): ở đây là **sản phẩm dùng lặp lại** - có trạng thái, dữ liệu, lỗi, nhiều màn. Nền tảng chữ/màu/bố cục: `design-foundations`; font Việt: `typography-lettering`; nhận diện: `brand-identity`; biểu đồ: `dataviz`; chuyển động: `motion-design`; ảnh/ minh hoạ trong app: `illustration-design`.

## Khi nào đọc file nào
- Quy trình UX: người dùng, nhiệm vụ, IA, luồng, wireframe, mẫu hình (form, danh sách, tìm kiếm, onboarding, thanh toán), trạng thái, văn bản giao diện: `references/ux-flows.md`
- Hệ thống thiết kế: lưới, khoảng cách, chữ, màu và token, thành phần và trạng thái, dark mode, bố cục dashboard, chuyển động, bàn giao: `references/ui-system.md`
- Nền tảng (iOS/Android/web), truy cập (WCAG), đặc thù Việt Nam, kiểm thử: `references/platform-a11y-vietnam.md`
- Công cụ: `scripts/uikit.py` (palette, proto, audit); mẫu: `assets/spec.example.json`, `assets/proto-template.html`

## Quy trình
1. **Brief gọn** (thiếu mới hỏi): ai dùng (tuổi, thiết bị, mạng, trình độ), **nhiệm vụ chính** (3 việc hay làm nhất), nền tảng (iOS/Android/web/cả hai), mục tiêu kinh doanh, ràng buộc (hệ thống có sẵn, thương hiệu, API, pháp lý), thành công đo bằng gì.
2. **Nhiệm vụ trước màn hình**: viết mỗi nhiệm vụ thành câu "Là [người dùng], tôi muốn [làm gì] để [kết quả]". Vẽ **luồng** từ điểm vào tới xong; đếm số bước, tìm bước bỏ được.
3. **Cấu trúc (IA)**: nhóm nội dung theo cách người dùng nghĩ; chọn điều hướng (thanh tab dưới <= 5 mục, menu bên, ngăn kéo); đặt tên mục bằng từ khách quen.
4. **Wireframe/ prototype thô** bằng spec JSON: `py scripts/uikit.py proto spec.json --out proto --png`. Duyệt luồng bấm được trước khi chăm chút hình thức. Mỗi màn thiết kế **đủ trạng thái** (mặc định, trống, đang tải, lỗi, thành công, ngoại tuyến).
5. **Hệ thống màu/ token**: `py scripts/uikit.py palette --brand "#HEX" --out tokens` (sáng + tối, chỉnh đạt tương phản); thêm chữ, khoảng cách, bo góc từ `ui-system.md`.
6. **Thiết kế chi tiết**: áp token, thành phần và trạng thái; văn bản giao diện tiếng Việt rõ, ngắn; dữ liệu mẫu **thật** (tên, tiền, ngày Việt), không "Lorem ipsum".
7. **Kiểm**: `py scripts/uikit.py audit trang.html [--desktop]` (vùng chạm, cỡ chữ, nhãn, alt, tương phản, heading); duyệt thủ công theo checklist; thử bằng bàn phím, phóng chữ 200%, dark mode.
8. **Bàn giao**: token CSS, danh sách thành phần + trạng thái, luồng, ghi chú hành vi (cuộn, bàn phím, tải, lỗi), quy tắc văn bản; xem `ui-system.md` mục bàn giao.

## Nguyên tắc cốt lõi
- **Nhiệm vụ thắng trang trí.** Mỗi màn có **một việc chính** và **một nút chính**; việc phụ lùi xuống.
- **Giảm công sức**: ít bước, ít trường, điền sẵn, nhớ lựa chọn, đúng bàn phím (tel, email, numeric), tự điền, dán được.
- **Mọi màn có đủ trạng thái.** Trống (hướng dẫn việc kế tiếp), tải (khung xương), lỗi (nói gì sai + cách sửa), thành công (xác nhận + bước tiếp), ngoại tuyến. Màn đẹp ở trạng thái đầy là chưa xong.
- **Phản hồi tức thì**: bấm là có phản ứng (< 100 ms); việc lâu có tiến trình; hành động nguy hiểm có xác nhận hoặc hoàn tác (ưu tiên hoàn tác).
- **Nhất quán**: cùng việc, cùng thành phần, cùng vị trí, cùng từ. Dùng token, không giá trị lẻ.
- **Quen thuộc hơn sáng tạo**: theo mẫu nền tảng (back, tab, sheet); sáng tạo ở nội dung và khoảnh khắc đáng nhớ, không ở điều hướng.
- **Chữ giao diện là thiết kế**: nút là động từ cụ thể ("Đặt hàng · 590.000đ"), lỗi nói cách sửa, không đổ lỗi người dùng, không thuật ngữ nội bộ.
- **Chạm được**: vùng chạm >= 44×44 pt/ px (mobile), >= 24 px (desktop); khoảng cách giữa mục chạm >= 8 px; việc chính trong tầm ngón cái (nửa dưới màn hình).
- **Đọc được**: chữ thân >= 16 px (mobile), tương phản >= 4,5:1 (viền ô nhập, focus >= 3:1), cho phép phóng chữ tới 200%, không dùng riêng màu để truyền ý.
- **Dark mode là bộ vai trò màu riêng**, không đảo màu; chọn lại độ sáng chính và kiểm tương phản (palette làm sẵn).
- **Hiệu năng là trải nghiệm**: tải nhanh, tối ưu cho mạng yếu và máy trung bình (thị trường Việt Nam nhiều Android tầm trung); hạn chế ảnh nặng, hiệu ứng.
- **Dữ liệu và quyền riêng tư**: xin quyền (vị trí, thông báo, danh bạ) đúng lúc, giải thích lý do; chỉ hỏi thông tin cần thiết; không dùng "dark pattern" (nút huỷ khó thấy, mặc định đồng ý).
- **Thử với người thật**: 5 người dùng đúng nhóm là đủ để thấy hầu hết lỗi lớn; skill không thay nghiên cứu thật, chỉ chuẩn bị thứ để thử.

## Công cụ (`scripts/uikit.py`, chỉ thư viện chuẩn)
```
py scripts/uikit.py palette --brand "#2F6B45" --out tokens        # tokens.css (sáng+tối), palette.json, contrast.txt
py scripts/uikit.py proto assets/spec.example.json --out proto --png   # prototype bấm được + screen-<id>.png + overview.png
py scripts/uikit.py audit proto/index.html?only=home              # kiểm HTML (thêm --desktop cho web máy tính)
```
- **palette**: thang 50-950 dựng trong OKLCH; vai trò: bg, surface, text, muted, border, primary (+hover, text, soft), focus, success/warning/danger/info (+soft). Mọi cặp được chỉnh đạt WCAG; mã thoát 1 nếu còn cặp không đạt.
- **proto**: 15 thành phần (appbar, heading, text, input, button, list, card, chips, segmented, stats, banner, toggle, empty, spacer, tabbar...), điều hướng bằng `goto`; kích thước `mobile|tablet|desktop`. Dùng để duyệt luồng và hình dạng, **không phải mã sản phẩm**.
- **audit**: chỉ báo, không sửa; bắt vùng chạm nhỏ, chữ nhỏ, ô nhập thiếu nhãn, ảnh thiếu alt, tương phản trên nền đặc, heading, cuộn ngang. Không thay trình đọc màn hình và thử bàn phím thật.
- Cần Microsoft Edge + `py -m pip install playwright` cho `--png` và `audit`.
- Làm sản phẩm thật: dùng token và thành phần này làm đặc tả, rồi dựng bằng framework của dự án (React, SwiftUI, Compose...).

## Checklist trước khi giao
- [ ] Có nhiệm vụ chính và luồng; mỗi màn một việc chính, một nút chính.
- [ ] Mọi màn quan trọng có đủ trạng thái: trống, tải, lỗi, thành công, ngoại tuyến.
- [ ] Vùng chạm >= 44 px, chữ thân >= 16 px, tương phản >= 4,5:1, viền ô/ focus >= 3:1; `audit` không còn LỖI.
- [ ] Form: nhãn luôn hiện, kiểu bàn phím đúng, lỗi nêu cách sửa tại chỗ, không xoá dữ liệu khi lỗi.
- [ ] Văn bản giao diện tiếng Việt đủ dấu, nhất quán từ ngữ; số tiền "1.250.000đ", ngày "20/12/2026".
- [ ] Dark mode có bộ vai trò riêng đã kiểm tương phản.
- [ ] Hành động nguy hiểm có xác nhận/ hoàn tác; xin quyền đúng lúc.
- [ ] Phóng chữ 200% và xoay màn hình không vỡ; thử bằng bàn phím; nhãn cho trình đọc màn hình.
- [ ] Token, thành phần, luồng, ghi chú hành vi đã bàn giao; dữ liệu mẫu thật.
- [ ] Đã nêu rõ phần chưa kiểm với người dùng thật.
