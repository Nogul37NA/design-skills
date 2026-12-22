---
name: motion-tracking-video
description: "Bám chuyển động trong clip: hình vẽ hiện dần trên trang sổ, thay màn hình điện thoại, biển hiệu; chữ neon phát sáng đứng trong cảnh; ghim nhãn tên vào vật; khoanh lô đất có radar và kích thước; che biển số, khuôn mặt. Ra MP4 hoặc lớp CapCut. Dùng khi cần: motion tracking, planar tracking, chữ bám cảnh, chèn hình lên giấy, khoanh vùng flycam."
---

# Bám chuyển động

Đọc 4 góc hoặc một điểm ở MỘT khung hình, script tự bám qua cả clip. Clip gốc giữ nguyên, phần thêm vào là một lớp trong suốt.

## Chọn kiểu

| Kiểu | Dùng khi | Cần đưa |
|---|---|---|
| `surface` | thay màn hình điện thoại, laptop; hình hiện trên trang sổ, tường, biển hiệu, khung tranh | `--insert` ảnh hoặc clip, `--quad` 4 góc |
| `neon` | chữ to phát sáng đứng trong cảnh, máy quay lướt qua; quay sản phẩm, bàn làm việc | `--neon "x,y\|Chữ\|cỡ\|giây hiện"`, lặp lại được |
| `label` | giới thiệu bộ phận sản phẩm, đồ trong phòng, tên địa điểm | `--label "x,y\|Tên\|dòng phụ"`, lặp lại được |
| `zone` | khoanh lô đất flycam, chỗ đỗ xe, mảng tường, khu vực sàn | `--area` từ 3 điểm, `--text "Tên\|số"`; thêm `--sides`, `--radar` |
| `cover` | che biển số, giấy tờ, màn hình riêng tư, khuôn mặt | `--box x0,y0,x1,y1`, `--style blur\|mosaic\|color` |

Không cần bám (máy đặt cố định, vật đứng yên) thì đặt chữ, ảnh thẳng trong CapCut. Chữ đi theo người: `subject-text-video`.

## Chạy

Cần `ffmpeg` và `pip install numpy pillow opencv-python`. Toạ độ là tỉ lệ 0-1, trái trên là `0,0`.

```bash
K=skills/motion-tracking-video/scripts/trackkit.py
python $K grid clip.mp4 --ref 1.5 --sheet luoi.jpg                          # đọc toạ độ ở giây 1,5
python $K grid clip.mp4 --ref 1.5 --zoom 0.5,0.5,0.9,0.8 --sheet goc.jpg    # phóng to để đọc góc cho chính xác
python $K surface clip.mp4 --ref 1.5 --insert app.png --quad "0.59,0.54 0.77,0.54 0.82,0.74 0.60,0.74" --out dan.mp4
python $K surface so.mp4 --insert ve.png --quad "..." --blend paper --draw 3 --capcut du-an    # nét vẽ hiện dần trên giấy
python $K neon clip.mp4 --neon "0.3,0.4|104 PHÍM|0.15" --neon "0.6,0.5|LED RGB|0.12|1.5" --out neon.mp4
python $K label clip.mp4 --label "0.42,0.55|Vỏ gỗ sồi|chống ẩm" --label "0.7,0.3|Đèn cảm ứng" --out nhan.mp4
python $K zone flycam.mp4 --area "0.33,0.42 0.53,0.42 0.53,0.50 0.30,0.50" --text "Lô A12|120 m²" --capcut du-an
python $K cover clip.mp4 --box "0.40,0.62,0.58,0.70" --style mosaic --out che.mp4
```

- `--ref` là giây đọc toạ độ. Chọn lúc rõ nét, mặt phẳng thấy đủ, không bị che. Script bám cả tới và lui từ đó.
- `grid` và lệnh dựng phải dùng cùng `--size`, `--focus`, vì toạ độ tính trên khung đã cắt.
- `--blend paper` nhân màu: nền trắng của hình biến mất, mực giữ thớ giấy và bóng đổ. Hình nên là nét đen nền trắng; `light` như máy chiếu.
- `--draw 3` cho nét hiện dần từng cụm từ trái sang phải trong 3 giây.
- `neon`: x,y là chân chữ, đặt lên điểm có chi tiết. Cỡ tính theo cạnh ngắn, 0,12-0,2 mới ra dáng gốc; đặt sát máy quay thì chữ lớn dần rồi lướt khỏi khung. `--glow` độ hắt sáng, `--accent` màu. Cảnh tối đẹp hơn cảnh sáng. Cho 4 góc thay vì một điểm thì chữ nằm hẳn trên mặt tường.
- `zone --sides "5 m|20 m"` vẽ đường kích thước theo thứ tự cạnh, `--radar x,y` thêm đĩa quét xanh nằm trên mặt đất.
- `--key "#00FF00"` khi màn hình quay sẵn phông xanh: ngón tay lướt qua vẫn nằm trước.
- `--start`, `--dur` lấy một đoạn clip; `--from`, `--hold` để lớp chỉ hiện một khoảng.

## Quy trình

1. Chạy `grid`, xem ảnh, đọc góc; góc nhỏ thì thêm `--zoom`. Không đoán toạ độ.
2. Chạy `--sheet` với `--at` rải đều đầu, giữa, cuối và lúc bị che. Đọc dòng báo cáo: mất dấu ở giây nào, bao nhiêu khung phải nối.
3. Lệch thì đổi `--ref`, chia clip thành hai đoạn, hoặc chọn vùng có nhiều chi tiết hơn.
4. Xem MP4 chạy thật rồi mới xuất `--capcut`: trượt nhẹ chỉ thấy khi hình chuyển động.

## Trong CapCut sửa được gì

`--capcut` tạo thư mục có clip gốc (kèm tiếng) và lớp bám `.mov` trong suốt; dựng thành dự án bằng `capcut-draft` (`capkit.py build`). Đổi nhạc, màu, thêm chữ, tắt hoặc giảm độ đậm lớp thoải mái. Không cắt, phóng, đổi tốc độ riêng một trong hai lớp: chúng khớp theo từng khung. Muốn đổi thì gộp thành clip ghép trước.

## Giới hạn

- Cần chi tiết để bám: tường trắng trơn, mặt kính, mặt nước không bám được. Khung bị nhoè nặng do lia nhanh dễ mất dấu.
- `surface` và `zone` giả định mặt phẳng. Áo đang mặc, trang giấy cong sẽ trượt ở mép.
- `neon` luôn nằm trên cùng: vật đi ngang trước chữ không che được chữ.
- Tay hay người đi ngang trước hình dán bị hình đè lên, trừ khi dùng `--key`.
- `cover` bám vùng cứng như biển số tốt hơn khuôn mặt. Mặt quay đi, cúi xuống thì phải chia đoạn.
- Đoạn mất dấu: `surface`, `label`, `zone` tự ẩn; `cover` giữ chỗ cuối và phủ rộng gấp đôi.

## Soát trước khi gửi

- [ ] Bốn góc dính vào mặt phẳng ở đầu, giữa, cuối và lúc máy quay lia nhanh.
- [ ] Không còn cảnh báo mất dấu ở đoạn quan trọng.
- [ ] `cover`: xem TỪNG khung, không khung nào lộ. Thông tin thật sự nhạy cảm dùng `--style color`, không dùng mờ.
- [ ] `cover`: chỉ gửi video đã xuất; dự án CapCut vẫn chứa clip gốc chưa che.
- [ ] Nhãn không che mặt người, không đè nhau, đứng đủ lâu để đọc.

Mẹo, cách làm tay và nguồn ý tưởng: [references/cach-lam.md](references/cach-lam.md).
