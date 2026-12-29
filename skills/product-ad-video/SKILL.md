---
name: product-ad-video
description: Video quảng cáo sản phẩm 16,5 giây kiểu đồ hoạ chuyển động (adkit.py), chỉ cần ảnh PNG tách nền và vài câu chữ - câu hỏi gợi nhu cầu, tấm màu trượt, tiêu đề rơi từng chữ, sản phẩm bật lên cùng cú té, vuốt nhanh, tường thẻ kêu gọi. Ra MP4 hoặc dự án CapCut, ngang và dọc. Luôn dùng khi cần quảng cáo sản phẩm, đồ uống, đồ ăn, mỹ phẩm, TVC ngắn, promo.
---

# Video quảng cáo sản phẩm

`scripts/adkit.py` dựng trọn một quảng cáo từ **một ảnh sản phẩm** và **sáu câu ngắn**. Mốc thời gian đo theo từng khung hình của clip gốc (quảng cáo cà phê, kênh edit.v53).

Liên quan: `photo-retouching` (tách nền sản phẩm), `video-storyboard` (nghĩ ý và lời), `sound-design` (nhạc, tiếng động), `short-form-video` (video có người, có lời), `logo-intro-video` (chỉ mở màn logo), `display-ads` (banner).

## Diễn biến

| Giây | Trên màn hình | Khoá |
|---|---|---|
| 0-2,4 | tấm màu trượt sang trái, câu 1 chui ra từ mép, hai dòng so le rồi thẳng hàng; hạt bay quanh | `--hook "BUỒN\|NGỦ?"` |
| 2,4-4,0 | tấm màu quét ngược lại, câu 2 hiện ở nửa kia | `--need "NGHỈ\|MỘT\|CHÚT"` |
| 4,0-5,8 | nửa nền chớp màu đậm, câu 3; hình nét lắc rồi phóng to, thu lại | `--ask "CÀ PHÊ?"`, `--icon` |
| 5,8-7,3 | tiêu đề bay lên từng chữ, đổi từ nâu sang đen; tên thương hiệu hiện dần | `--title`, `--brand`, `--logo` |
| 6,9-10,8 | sản phẩm bật lên cùng cú té, hai bản quay quanh nhau rồi dừng; dòng phụ trượt lên dưới tiêu đề | `--product`, `--sub`, `--splash` |
| 10,8-12,3 | vuốt dọc rất nhanh qua các thẻ, nhoè và cong, đậu ở thẻ vòng chữ | `--cards` |
| 12,3-16,5 | tường thẻ hai cột trôi ngược chiều, nền trắng tràn vào, câu kêu gọi | `--cta "...\|...\|..."` |

## Lệnh

```bash
# xem nhanh trước
python scripts/adkit.py --product ly.png --brand "PHỐ NHỎ" --hook "BUỒN|NGỦ?" --need "NGHỈ|MỘT|CHÚT" --ask "CÀ PHÊ?" \
  --title "LÀM MỘT NGỤM" --sub "TỈNH TÁO CẢ NGÀY!" --cta "CÒN CHỜ GÌ NỮA?|GHÉ PHỐ NHỎ|NGAY HÔM NAY" --sheet xem.jpg --draft
# thêm --size 1920x1080 cho video ngang (mặc định dọc 1080x1920), --out quang-cao.mp4 để xuất
# đổi màu và vật bay cho hàng khác, ví dụ kem dưỡng:
#   --accent "#F7B7C5" --dark "#8C2F4B" --prop ball --splash "#F3C9D3"
# dự án CapCut: --capcut du-an/ --name "Quang cao ca phe" rồi chạy capkit.py như lệnh in ra
```

Khoá khác: `--ink` màu chữ mạnh, `--prop hat.png` vật bay riêng (`bean` hạt cà phê, `ball` viên tròn), `--splash none` bỏ cú té, `--music`, `--speed 0.5-2`, `--font`, `--at` các giây cần xem.

## Quy trình

1. **Ảnh sản phẩm:** PNG nền trong suốt, cao từ 900 px, không dính bóng cũ. Dáng đứng (ly, chai, tuýp, hộp) hợp nhất.
2. **Lời:** mỗi dòng 1-2 từ ở câu 1-3, tiêu đề tối đa khoảng 14 ký tự. Dài hơn thì chữ tự nhỏ lại và mất lực. Câu 1 nêu cảm giác của khách, câu 2 nêu điều họ muốn, câu 3 gọi tên món hàng.
3. **Màu:** `--accent` là màu nền rực của thương hiệu, `--dark` cùng họ nhưng thật đậm để đọc được trên nền trắng lẫn nền màu.
4. Chạy `--sheet --draft`, xem các giây 2,2; 3,8; 5,1; 10; 14.
5. Có ảnh món, ảnh cửa hàng thật thì đưa vào `--cards a.jpg,b.jpg,...` (ảnh ngang): thay lần lượt các thẻ tự vẽ.
6. Thêm tiếng theo bảng mốc trong `references/moc-thoi-gian.md`. Nhạc cần quyền dùng thương mại.

## Giới hạn

- Sản phẩm là ảnh phẳng: bản gốc có cảm giác ly xoay 3D, ở đây hai bản sao nghiêng và đổi chỗ. Cần xoay thật thì dùng `3d-design`.
- Chữ là điểm ảnh, đổi chữ thì chạy lại lệnh. Trong CapCut, chữ, sản phẩm, cú té, vật bay là các lớp riêng; đoạn vuốt và tường thẻ là clip liền.
- Font mặc định Bahnschrift Bold Condensed có sẵn trên Windows, đủ dấu. Impact của Windows thiếu Ộ, Ủ, Ỉ...: script sẽ báo.

## Soát trước khi gửi

- [ ] Tên, giá, lời hứa đúng với hàng thật; không dùng "nhất", "số 1" khi không có chứng nhận.
- [ ] Thực phẩm chức năng, mỹ phẩm, thuốc: đủ câu bắt buộc theo quy định quảng cáo.
- [ ] Sản phẩm không che mất chữ cuối của tiêu đề và dòng phụ sau giây 9,5.
- [ ] Logo, tên thương hiệu đọc được trên nền màu.
- [ ] Đoạn vuốt nhanh có chớp sáng tối: tránh lặp lại nhiều lần liền nhau.
