---
name: design-system
description: "Xây và vận hành design system: kiểm kê giao diện, token ba tầng (gốc - ngữ nghĩa - thành phần), thang màu, chữ, khoảng cách, bo, bóng, chế độ tối, đa thương hiệu, component (biến thể, trạng thái, API, tài liệu), phiên bản, đồng bộ sang code. Luôn dùng khi chuẩn hoá giao diện, làm design system, thư viện component, design token."
---

# Hệ thống thiết kế

Hệ thống thiết kế là **sản phẩm phục vụ các sản phẩm khác**: một bộ quyết định dùng chung (token), các khối dựng sẵn (thành phần), cách ghép chúng (mẫu) và quy trình giữ cho chúng sống. Nó tốt khi nhóm làm nhanh hơn và giao diện nhất quán hơn - không phải khi có nhiều thành phần.

Liên quan: `design-foundations` (nguyên tắc thị giác), `brand-identity` (màu, chữ thương hiệu - đầu vào của token), `ui-app-design` (thiết kế màn hình), `icon-system`, `design-handoff`, `accessibility-localization`.

## Quy trình

1. **Hỏi bối cảnh**: mấy sản phẩm/ nền tảng, ai dùng hệ thống (mấy người thiết kế, mấy lập trình viên), công nghệ giao diện, đã có thư viện nào, vấn đề đang đau nhất (không nhất quán, làm chậm, khó đổi thương hiệu, chế độ tối).
2. **Kiểm kê** giao diện hiện có: chụp và gom nút, ô nhập, màu, cỡ chữ, khoảng cách; `dskit.py audit` đếm giá trị viết cứng trong mã; `handoff.py inspect` (skill `design-handoff`) kiểm kê trên trang đã dựng.
3. **Nền tảng** - xem `references/tokens-foundations.md`: thang màu (`ramp`), thang chữ (`scale`), khoảng cách, bo, bóng, chuyển động; viết `tokens.json` ba tầng; khai `$pairs` để kiểm tương phản.
4. **Lint và build**: `dskit.py lint` rồi `build` ra biến CSS và trang tài liệu.
5. **Thành phần** - xem `references/components-patterns.md`: bắt đầu từ 8-12 thành phần dùng nhiều nhất; mỗi cái có cấu tạo, biến thể, trạng thái, tiếp cận, tài liệu.
6. **Áp dụng và vận hành** - xem `references/governance-adoption.md`: thay dần giá trị viết cứng, đo tỉ lệ dùng token, phiên bản, quy trình đóng góp.

Quy mô nhỏ (1-3 người): token + 8-12 thành phần + một trang tài liệu là đủ. Đừng dựng bộ máy của công ty nghìn người.

## Script

```bash
py scripts/dskit.py ramp "#1F5E3F" --name green          # thang 50-900 + tương phản từng bậc
py scripts/dskit.py scale --base 16 --ratio 1.25         # thang chữ + giãn dòng gợi ý
py scripts/dskit.py lint assets/tokens.example.json
py scripts/dskit.py build assets/tokens.example.json --out dist --prefix lt
py scripts/dskit.py audit assets/sample-src --tokens assets/tokens.example.json --prefix lt
```

### Định dạng `tokens.json`
Theo kiểu DTCG (Design Tokens Community Group): nhóm lồng nhau, lá có `$value`; `$type` đặt ở nhóm được thừa hưởng xuống.
```json
{
  "$name": "Tên bộ token",
  "$pairs": [["color.text.primary", "color.bg.page", 4.5]],
  "color": {
    "$type": "color",
    "green": {"700": {"$value": "#1F5E3F"}},
    "action": {"primary": {"$value": "{color.green.700}", "$dark": "{color.green.300}", "$description": "Nền nút chính"}}
  },
  "space": {"$type": "dimension", "4": {"$value": "16px"}}
}
```
- Tham chiếu `{nhóm.tên}`; `build` giữ tham chiếu thành `var(--…)` trong CSS.
- `$dark`: giá trị chế độ tối - **mở rộng riêng của script này**, không thuộc chuẩn DTCG; công cụ khác (Style Dictionary, Tokens Studio) dùng tệp/ chế độ riêng.
- `$pairs`: cặp `[chữ, nền, mức]` (4,5 cho chữ thường; 3 cho chữ lớn, viền ô nhập, icon) - kiểm ở cả sáng và tối.

### Kết quả `build`
`tokens.css` (`:root`, `@media (prefers-color-scheme: dark)`, `[data-theme="dark"]`), `tokens.scss`, `tokens.flat.json` (đã giải tham chiếu), `tokens.js`, `tokens.html` (trang tài liệu có mẫu màu, thanh khoảng cách, cỡ chữ).

### `audit`
Quét `.css .scss .less .html .jsx .tsx .vue .svelte`: màu hex viết cứng (khớp token nào/ gần token nào), số đo px của margin/ padding/ gap/ font-size/ border-radius ngoài thang, `var()` trỏ tới token không tồn tại (LỖI), tỉ lệ dùng token = số `var()` / (số `var()` + số giá trị viết cứng). Tỉ lệ này là **chỉ báo thô** để theo dõi xu hướng, không phải thước đo chất lượng.

## Giới hạn - nói rõ

- `ramp` sinh bằng công thức OKLCH: là điểm xuất phát, cần mắt người chỉnh (nhất là vàng, cam, bậc rất nhạt/ rất đậm).
- `lint` chỉ tính tương phản với màu hex đặc; màu có độ trong, chuyển màu, chữ trên ảnh phải kiểm tay.
- `audit` dùng biểu thức chính quy: không hiểu CSS-in-JS phức tạp, Tailwind class, giá trị tính toán; không quét `rgb()`/ `hsl()`.
- Script không sinh thành phần; thành phần do người thiết kế và lập trình viên dựng theo tài liệu.
- Không bịa số liệu áp dụng: chỉ báo cáo cái đã đo.

## Kiểm trước khi phát hành một phiên bản

- [ ] `lint` không còn LỖI; cảnh báo đã xem xét
- [ ] Mọi cặp chữ/ nền dùng thật đều có trong `$pairs` và đạt ở cả sáng lẫn tối
- [ ] Token ngữ nghĩa tham chiếu token gốc, có `$description`
- [ ] Thành phần mới: đủ trạng thái, dùng bàn phím được, có tài liệu khi dùng/ không dùng
- [ ] Thay đổi phá vỡ (đổi tên, xoá) có hướng dẫn chuyển đổi và giữ bí danh một phiên bản
- [ ] Nhật ký thay đổi, số phiên bản; thư viện thiết kế và mã khớp nhau

## Tài liệu tham khảo

- `references/tokens-foundations.md` - ba tầng token, đặt tên, màu, chữ, khoảng cách, bo, bóng, chuyển động, chế độ tối, đa thương hiệu
- `references/components-patterns.md` - chọn thành phần, cấu tạo, biến thể, trạng thái, API, tiếp cận, tài liệu, mẫu
- `references/governance-adoption.md` - kiểm kê, lộ trình, đóng góp, phiên bản, ngừng dùng, đo lường, lỗi thường gặp
