# Công thức chuyển động cho hình cơ bản

Rút từ các bài motion graphics của kênh TikTok edit.v53.

## Đường cong

| Tình huống | Đường cong | Hàm trong `layerkit.py` |
|---|---|---|
| Vật bay vào rồi dừng | ra chậm mũ 3 | `e_out` |
| Vật rời khung | vào nhanh dần | `e_in` |
| Đi từ chỗ này sang chỗ kia, xoay một vòng | vào ra mũ 3 | `e_io` |
| Dừng gắt, hiện đại | ra chậm theo hàm mũ | `e_expo` |
| Vui, đàn hồi | vượt quá rồi về | `e_back` |
| Vừa va chạm | rung tắt dần | `damped` |

## Rung sau va chạm

Làm tay: sau cú rơi, cứ 3 khung hình đổi chiều một lần, biên độ nhỏ dần tới hết; không cần chỉnh đường cong. Hai vật chạm nhau cũng phải rung. Trong code: `damped(t, freq=5)` là đúng 3 khung hình mỗi chiều ở 30 hình/giây.

## Bóng đuôi

Làm tay: chép vật thành nhiều bản, mỗi bản lùi một khung hình và giảm độ rõ 20%, tới khi còn 20%. Gom thành clip ghép, bật *Làm mờ chuyển động*.

## Bay theo đường cong

Keyframe trục X và trục Y dùng hai đường cong khác nhau: X ra chậm mũ 2, Y vào ra mũ 3. Cùng một đường cong thì vật đi thẳng.

## Lệch nhịp

Nhiều vật giống nhau: cùng keyframe, mỗi vật trễ 2-4 khung hình. Đây là thứ làm hàng chấm tròn trông như sóng.

## Chất lỏng

Làm tay: một dòng 20 chữ I khít nhau, hiệu ứng sóng chữ, ba lớp lệch nhau, gom lại, nhân đôi với độ rõ 50% và tốc độ khác, rồi mặt nạ chữ nhật bo góc. Trong code: hai đa giác hình sin ngược pha.

## Đường điện tâm đồ

Làm tay: vẽ nét trên nền đen, mặt nạ gương xoay 90 độ quét từ trái sang phải, độ mờ viền từ 15 lên 100, đường cong nhanh trước chậm sau; nét sau xoá nét trước bằng mặt nạ ngược hướng; thêm *Phát sáng*.

## Thêm mẫu mới

Viết hàm `ten(a, W, H)` trong `shapekit.py`, trả `(thời lượng, hàm vẽ theo giây)`, rồi thêm vào `MODES`. Dòng đầu của docstring là mô tả trong `list`. Vẽ bằng `Pen` (toạ độ khung thật, tự khử răng cưa). Kích thước luôn tính theo `W`, `H` để đổi khổ không vỡ.
