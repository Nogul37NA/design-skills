---
name: game-ui-design
description: "Giao diện game cho di động, PC, console: HUD (máu, minimap, nút cảm ứng), menu chính, tạm dừng, cài đặt, túi đồ, cửa hàng, màn kết quả, onboarding; neo theo tỉ lệ màn hình, vùng chạm, điều hướng tay cầm, cỡ chữ theo khoảng nhìn. Luôn dùng khi thiết kế UI/ UX game."
---

# Thiết kế giao diện game

Giao diện game tốt là giao diện **người chơi không để ý tới**: họ nhìn thế giới game, liếc mép màn hình trong một phần tư giây và biết mình còn bao nhiêu máu. Mọi thứ trên màn hình cạnh tranh với hành động - chỉ hiện cái cần, đúng lúc cần, đủ lớn để đọc khi tay đang bận.

Liên quan: `ui-app-design` (giao diện ứng dụng thường), `pixel-art-design` (UI pixel), `icon-system`, `motion-design` (chuyển động, phản hồi), `accessibility-localization`, `ux-writing` (chữ giao diện), `design-handoff`, `ux-research` (thử với người chơi).

Giới hạn về nội dung: làm game gốc, hoặc game cùng thể loại/ cơ chế; **không dựng lại giao diện, nhân vật, hình ảnh của một game có sẵn** dù đổi tên.

## Quy trình

1. **Hỏi**: thể loại và vòng lặp chơi cốt lõi; nền tảng và cách điều khiển (cảm ứng, chuột + phím, tay cầm); cầm ngang hay dọc; phiên chơi dài bao lâu, chơi ở đâu; người chơi là ai (tuổi, mức quen game); phong cách hình ảnh của game; engine; ngôn ngữ; có mua trong game không.
2. **Liệt kê thông tin và hành động** của từng màn, xếp theo mức khẩn cấp - xem `references/game-ui-foundations.md`. Cái gì không ảnh hưởng quyết định trong 5 giây tới thì không ở HUD.
3. **Luồng màn hình**: viết `flow.json`, chạy `gameui.py flow`.
4. **Khung HUD và các màn** (wireframe xám): viết `hud.json`, chạy `gameui.py build`, xem trên từng thiết bị - `references/game-hud-screens.md`.
5. **Phong cách**: 2-3 hướng trên cùng một màn có ảnh game thật phía sau; chọn rồi mới làm bộ UI kit.
6. **Phản hồi và chuyển động**: mỗi hành động có đáp lại trong 100 ms.
7. **Thử với người chơi** trên máy thật, ở khoảng cách thật; sửa; rồi làm tài sản và bàn giao - `references/game-ui-production.md`.

## Script

```bash
py scripts/gameui.py check assets/hud.example.json
py scripts/gameui.py build assets/hud.example.json --out out   # hud-<thiết bị>.svg + sizes.csv
py scripts/gameui.py flow assets/flow.example.json --out out   # flow.svg + flow.md (Mermaid)
py scripts/gameui.py size --device tv-1080p-55 --px 28         # px -> mm, góc nhìn, ngưỡng gợi ý
py scripts/gameui.py devices
```

### `hud.json`
```json
{
  "name": "Tên màn", "platform": "mobile | pc | console | handheld", "screen": "hud | menu",
  "ref": [1920, 1080], "scale_mode": "min | height | width",
  "devices": ["phone-19.5x9-6.1"],
  "state_colors": {"Đồng minh": "#3B82F6", "Kẻ địch": "#F97316"},
  "elements": [
    {"name": "Tấn công", "kind": "button", "anchor": "bottom-right", "x": 90, "y": 90, "w": 200, "h": 200, "priority": 1},
    {"name": "Máu", "kind": "bar", "anchor": "top-left", "x": 40, "y": 36, "w": 420, "h": 40, "text_px": 30, "fg": "#FFFFFF", "bg": "#8E1B24"}
  ]
}
```
- Kích thước là điểm ảnh ở **khung tham chiếu** `ref`; script co theo `scale_mode` (`min`: lấy tỉ lệ nhỏ hơn của hai chiều) rồi tính ra mm thật trên từng thiết bị. `ref` cao hơn rộng thì coi là màn dọc.
- `anchor`: 9 điểm neo (`top-left` … `bottom-right`, `center`); `x`, `y` là khoảng lùi **vào trong** từ điểm neo (với `center`/ `top`/ `left`…: lệch khỏi tâm theo trục đó). Mặc định neo theo **vùng an toàn**; `safe: false` để neo theo mép màn hình.
- `kind`: `bar, button, joystick, text, icon, minimap, panel, counter, crosshair`. `button`, `joystick` mặc định chạm được (`interactive`).
- `priority`: 1 = điều khiển chính bấm liên tục (kiểm tầm ngón cái, cỡ lớn hơn); 2 mặc định; 3 ít dùng.
- `text_px` cỡ chữ; `fg`, `bg` để kiểm tương phản; `outline: true` nếu chữ có viền/ bóng; `layer: true` cho nền nằm dưới; `allow_center: true` nếu cố ý đặt giữa màn; `role: "pause"` cho nút tạm dừng.
- `devices` bỏ trống thì dùng bộ mẫu của `platform`.

### `flow.json`
```json
{"name": "Luồng", "start": "title", "screens": [
  {"id": "title", "name": "Màn tiêu đề", "type": "title", "to": [{"id": "menu", "label": "Bắt đầu"}]},
  {"id": "pause", "name": "Tạm dừng", "type": "pause", "back": true, "to": ["settings"]}
]}
```
`type`: `title, menu, gameplay, pause, settings, modal, result, shop, loading, other`. `back: true` có lối quay lại/ đóng; `exit: true` thoát game; `confirm: true` (cửa hàng) có bước xác nhận.

### Script kiểm gì
- **HUD, trên từng thiết bị**: tràn màn hình (LỖI); ngoài vùng an toàn; cỡ chữ theo **góc nhìn** (< 15 phút góc LỖI, < 20 CẢNH BÁO, kèm cỡ gợi ý); vùng chạm < 6,8 mm, nút chính < 9 mm; hai vùng chạm đè nhau (LỖI) hoặc sát nhau < 1,3 mm; điều khiển chính ngoài tầm ngón cái (60 mm từ góc dưới, điện thoại cầm ngang; 1/3 trên với màn dọc); che vùng hành động giữa màn; chồng lấn; HUD phủ > 25% màn hình; > 12 phần tử.
- **Chung**: tương phản chữ/ nền (4,5:1; chữ lớn 3:1), hình/ nền 3:1; chữ không nền không viền; màu trạng thái trùng nhau hoặc khó phân biệt với người mù đỏ/ mù lục.
- **Luồng**: đích không tồn tại, ngõ cụt (LỖI); màn không tới được; > 3 bước từ đầu tới màn chơi; màn chơi không có tạm dừng; không có cài đặt; hộp thoại/ cài đặt/ cửa hàng không có lối đóng; hộp thoại chồng hộp thoại; màn kết quả thiếu chơi lại/ về menu; cửa hàng thiếu xác nhận.

## Giới hạn - nói rõ

- Ngưỡng (20 phút góc, 6,8/ 9 mm, 60 mm, 25%, 3 bước) là **quy tắc kinh nghiệm**; thiết bị mẫu, lề an toàn và khoảng cách xem là **gần đúng**. Yêu cầu chứng nhận của từng nền tảng (console, cửa hàng ứng dụng) thay đổi theo thời gian - đọc tài liệu chính thức của nền tảng; script không thay được việc đó.
- Script coi mọi phần tử là hình chữ nhật tĩnh; không biết hình thật, chuyển động, trạng thái ẩn/ hiện, nội dung game phía sau, độ dài chữ khi dịch.
- Tầm ngón cái tính bằng một cung tròn từ hai góc dưới - tay người và cách cầm khác nhau; cho người chơi tự chỉnh vị trí/ cỡ nút nếu được.
- Mô phỏng mù màu là xấp xỉ; không thay việc thử với người thật.
- Bản vẽ là **khung bố trí** để duyệt, không phải thiết kế hình ảnh. Không có gì thay được thử trên máy thật với người chơi thật.

## Kiểm trước khi bàn giao

- [ ] Mỗi phần tử HUD trả lời một câu hỏi người chơi thật sự hỏi khi đang chơi; phần còn lại ẩn hoặc hiện theo ngữ cảnh
- [ ] Vùng giữa màn trống; thông tin sống còn đọc được bằng liếc mắt
- [ ] Chạy đúng trên mọi tỉ lệ màn hình mục tiêu; không gì nằm ngoài vùng an toàn
- [ ] Chữ đọc được ở khoảng cách chơi thật trên thiết bị nhỏ nhất; dấu tiếng Việt không bị cắt
- [ ] Vùng chạm đủ lớn, điều khiển chính trong tầm ngón cái; tay cầm đi tới được mọi mục, luôn thấy tiêu điểm
- [ ] Mọi hành động có phản hồi (hình, tiếng, rung) trong 100 ms; trạng thái nút đủ (thường, tiêu điểm, nhấn, khoá)
- [ ] Tạm dừng được ở mọi lúc chơi đơn; từ tạm dừng mở được cài đặt; không có ngõ cụt
- [ ] Màu không phải tín hiệu duy nhất; có phụ đề, chỉnh cỡ chữ/ âm lượng/ điều khiển
- [ ] Chữ chịu được bản dịch dài hơn 30-40%; số, ngày, tiền theo ngôn ngữ
- [ ] Mua hàng: giá rõ, có xác nhận, không mẫu tối (dark pattern)
- [ ] Tài sản: 9-slice, atlas, tên tệp thống nhất, bảng thông số neo/ co giãn cho lập trình

## Tài liệu tham khảo

- `references/game-ui-foundations.md` - phân loại giao diện, thứ bậc thông tin, nền tảng và cách điều khiển, cỡ chữ và vùng chạm, phản hồi, phong cách
- `references/game-hud-screens.md` - HUD theo thể loại, điều khiển cảm ứng, menu, tạm dừng, cài đặt, túi đồ, cửa hàng, kết quả, hướng dẫn, hộp thoại
- `references/game-ui-production.md` - trợ năng, bản địa hoá, kiếm tiền có đạo đức, tài sản và bàn giao engine, thử với người chơi, lỗi thường gặp
