---
name: icon-system
description: "Bộ icon nhất quán cho web, app, tài liệu: ẩn dụ, lưới 24 và hình khoá, độ dày nét, bo góc, cân bằng quang học, cặp nét/ đặc, SVG sạch currentColor, đặt tên, sprite/ icon font/ component, kiểm bộ icon. Luôn dùng khi vẽ hoặc chuẩn hoá bộ icon."
---

# Icon System

Một icon tốt được **nhận ra trong nửa giây ở 16-24 px**; một *bộ* icon tốt trông như do một bàn tay vẽ. Việc khó không phải là vẽ từng hình mà là giữ **cùng lưới, cùng nét, cùng mức chi tiết, cùng trọng lượng thị giác** cho hàng trăm hình - và giao chúng ở dạng lập trình viên dùng được ngay. Dùng cùng: `illustration-design` (minh hoạ, icon trang trí lớn), `ui-app-design` (dùng icon trong giao diện), `brand-identity` (cá tính hình), `signage-environmental` (pictogram biển báo), `accessibility-localization` (nhãn, RTL), `pixel-art-design` (icon điểm ảnh), `typography-lettering` (hoà hợp với chữ).

## Khi nào đọc file nào
- Thiết kế: ẩn dụ, lưới và hình khoá, nét - góc - bo, mức chi tiết, cân bằng quang học, cỡ nhỏ, biến thể nét/ đặc, icon có hướng, icon thương hiệu, kiểm tra bộ: `references/icon-design.md`
- Sản xuất và bàn giao: SVG sạch, currentColor, đặt tên, từ khoá, sprite/ component/ phông icon, PNG cho iOS - Android, cỡ dùng, tiếp cận, hiệu năng, phiên bản, giấy phép: `references/icon-production.md`
- Xây và vận hành bộ: kiểm kê, danh mục khái niệm, chọn bộ có sẵn hay tự vẽ, quy tắc bổ sung, tài liệu, lỗi thường gặp: `references/icon-governance.md`
- Công cụ: `scripts/iconkit.py`; mẫu: `assets/icons/` (17 icon nét lưới 24 + `iconset.json`), `assets/keyline-24.svg`

## Quy trình
1. **Brief**: dùng ở đâu (web, app, in, biển), cỡ nhỏ nhất, cá tính thương hiệu (tròn mềm/ vuông kỹ thuật), kiểu (nét/ đặc), đã có bộ nào, số lượng cần, nền tảng giao (SVG, React, iOS, Android).
2. **Kiểm kê và danh mục**: liệt kê khái niệm cần icon theo nhóm (điều hướng, hành động, trạng thái, đối tượng); gộp trùng; quyết định dùng bộ mã nguồn mở, mở rộng, hay tự vẽ.
3. **Đặt quy tắc** (ghi vào `iconset.json`): lưới, vùng đệm, độ dày nét, đầu nét, góc nối, bán kính bo, kiểu.
4. **Vẽ 8-12 icon nền** trải đủ dạng hình (tròn, vuông, đứng, nằm, chéo, phức tạp) trên `keyline` -> chỉnh quy tắc -> vẽ phần còn lại.
5. **Kiểm**: `py scripts/iconkit.py lint icons/` -> sửa LỖI/ CẢNH BÁO; xem `preview` ở 16 và 24 px, nền sáng và tối, đặt cạnh chữ.
6. **Thử nhận diện**: đưa icon không nhãn cho 5 người hỏi "đây là gì?" với icon quan trọng/ mới.
7. **Đóng gói**: `build` -> SVG sạch, sprite, manifest, CSS, PNG; viết hướng dẫn dùng (cỡ, màu, nhãn, khi nào không dùng icon).
8. **Vận hành**: quy trình xin icon mới, đặt tên, phiên bản, ngừng dùng.

## Nguyên tắc cốt lõi
- **Rõ nghĩa trước, đẹp sau**: dùng ẩn dụ quen (kính lúp = tìm, bánh răng = cài đặt); khái niệm trừu tượng thì **kèm nhãn chữ** - phần lớn icon không tự giải thích.
- **Một lưới, một bộ quy tắc**: cùng khung, vùng đệm, độ dày nét, đầu nét, bo góc, góc nghiêng (ưu tiên 45°/ 90°) cho cả bộ.
- **Cân bằng quang học hơn số đo**: hình tròn và tam giác vẽ lớn hơn hình vuông một chút để trông bằng nhau - đó là lý do có hình khoá.
- **Cùng trọng lượng thị giác**: đặt cạnh nhau không icon nào đậm hay nhạt hẳn; đếm bằng mắt ở cỡ thật, không phải ở 800%.
- **Giản lược tới mức nhận ra**: bỏ chi tiết không giúp nhận diện; khe hở giữa hai nét >= độ dày nét; ở 16 px mọi thứ nhỏ hơn 1 px đều thành mờ.
- **Bám lưới**: nét ngang/ dọc đặt trên toạ độ nguyên (hoặc nửa đơn vị với nét lẻ) để sắc nét.
- **Đơn sắc, theo màu chữ**: `currentColor`, không viết cứng màu; ý nghĩa không dựa riêng vào màu.
- **Nhất quán ngữ nghĩa**: một khái niệm một icon, một icon một nghĩa trong toàn sản phẩm.
- **Tên theo hình, từ khoá theo nghĩa**: `bell`, không phải `notification`; nghĩa (thông báo, nhắc) để ở từ khoá tìm kiếm.
- **Tiếp cận**: icon trang trí `aria-hidden`; icon mang nghĩa/ nút chỉ có icon phải có tên truy cập; vùng chạm >= 44 px dù icon 24.
- **Tôn trọng giấy phép**: bộ mã nguồn mở có điều kiện riêng; logo thương hiệu khác theo hướng dẫn của họ; không chép bộ thương mại.

## Công cụ (`scripts/iconkit.py`, chỉ thư viện chuẩn; đo hình và PNG cần Edge + playwright)
```
py scripts/iconkit.py grid --size 24 --out keyline.svg
py scripts/iconkit.py lint assets/icons
py scripts/iconkit.py build assets/icons --out dist --png --export 24,48
```
- **iconset.json** (đặt trong thư mục icon): `name`, `prefix` (tiền tố id trong sprite), `grid` (24), `stroke` (2), `style` (`stroke` | `fill`), `linecap`, `linejoin`, `padding` (mặc định lưới/12), `tags` {tên icon: [từ khoá]}. Có thể ghi đè bằng `--grid`, `--stroke`, `--style`.
- **grid**: khung vẽ SVG có lưới đơn vị, vùng đệm (đỏ), hình khoá tròn/ vuông (xanh dương), chữ nhật đứng/ nằm (xanh lá), trục và đường chéo - đặt làm lớp nền khi vẽ.
- **lint** từng tệp: SVG lỗi cú pháp, `viewBox` sai lưới, màu viết cứng (không phải `currentColor`/ `none`), độ dày nét - đầu nét - góc nối khác chuẩn, hình tô đặc lẫn trong bộ nét (và ngược lại), `transform`, `style` nội tuyến, ảnh/ chữ/ `<style>`/ bộ lọc, chuyển màu - mask - clipPath, thuộc tính của phần mềm vẽ, số quá nhiều chữ số thập phân, toạ độ lệch lưới, quá phức tạp, tên tệp, nội dung trùng, thiếu nửa cặp trái/ phải - lên/ xuống. **Cả bộ** (dựng bằng trình duyệt, tính cả độ dày nét): chạm mép khung, lấn vùng đệm, hình nhỏ hơn 70% vùng vẽ, trọng tâm lệch, độ phủ mực lệch xa trung vị, dựng ra trống. `--no-render` bỏ phần đo.
- **build**: `svg/` đã làm sạch (bỏ id, class, kích thước cứng, rác; làm tròn 3 chữ số), `sprite.svg` (`<symbol id="prefix-tên">`), `icons.json` (tên, id, từ khoá, dung lượng), `icons.css` + cách dùng, `preview.html` (từng icon trên lưới có vùng đệm, cỡ 16-48 px, nền sáng/ tối); `--png` chụp trang xem thử; `--export 24,48 [--color #1F2328]` xuất PNG nền trong suốt.
- Script không vẽ icon, không chuyển nét thành hình (outline stroke), không sinh phông icon hay component - các bước đó làm trong phần mềm vẽ/ công cụ build của dự án.
- Thông tin về độ đậm/ lệch tâm là gợi ý: icon vốn thưa (dấu trừ) hay có hướng (mũi tên) sẽ được nhắc - người thiết kế quyết định.

## Checklist
- [ ] Mỗi khái niệm một icon; ẩn dụ quen thuộc; icon mơ hồ có nhãn chữ.
- [ ] Cùng lưới, vùng đệm, độ dày nét, đầu nét, góc nối, bo góc; `lint` không LỖI.
- [ ] Xem cả bộ ở cỡ nhỏ nhất dùng thật (16/ 20/ 24 px), nền sáng và tối: không icon nào đậm, nhạt, to, nhỏ hẳn.
- [ ] Khe hở và chi tiết còn rõ ở cỡ nhỏ; nét thẳng sắc (bám lưới).
- [ ] SVG sạch: `viewBox` đúng, `currentColor`, không transform/ style/ id thừa, không ảnh và chữ.
- [ ] Tên tệp chữ thường gạch ngang theo hình; có từ khoá tiếng Việt và tiếng Anh để tìm.
- [ ] Icon có hướng có đủ cặp; đã quyết định icon nào lật khi RTL.
- [ ] Hướng dẫn dùng: cỡ, màu, khoảng cách với chữ, vùng chạm, tên truy cập, trạng thái.
- [ ] Giấy phép của icon gốc/ bộ mượn đã ghi; logo bên thứ ba theo quy định của họ.
- [ ] Có quy trình bổ sung icon và người duyệt; ghi phiên bản.
