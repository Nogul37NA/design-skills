---
name: course-promo-video
description: "Video quảng bá khoá học, workshop, hội thảo, sự kiện 30 giây phong cách neon trên nền đá xám: mảng màu loang, sét trắng, tên khoá, từng buổi học kèm ảnh giảng viên, màn đăng ký, kết đen trắng nhiễu hình. Xuất MP4 hoặc dự án CapCut. Use for: video khoá học, mở lớp, tuyển sinh, course promo, event promo, workshop."
---

# Video quảng bá khoá học, sự kiện

`scripts/coursekit.py` dựng video 30,6 giây theo từng khung hình clip gốc. Bốn buổi cộng màn đăng ký là 30,6 giây; thêm bớt một buổi là 2,57 giây.

```bash
python scripts/coursekit.py --title "KHOÁ HỌC DỰNG PHIM" --photos thay.png --sessions "BUỔI 1 > Làm quen" --sheet xem.jpg --draft
python scripts/coursekit.py --title "KHOÁ HỌC DỰNG PHIM" --teacher "Giảng viên: Minh Anh" --time "Khai giảng: 20/3/2027" \
  --photos a.png,b.png,c.png,d.png,e.png --icons "Cắt|Chữ|Màu|Nhạc" \
  --sessions "BUỔI 1 > Làm chủ quy trình dựng / Rút ngắn nửa thời gian|BUỔI 2 > Chữ động và nhạc nền|BUỔI 3 > Tiếng động|BUỔI 4 > Tách nền" \
  --cta "ĐĂNG KÝ > Bình luận KHOÁ HỌC để nhận link" --footer "KHOÁ HỌC DỰNG PHIM - KHAI GIẢNG 20/3/2027" \
  --end "HỌC MIỄN PHÍ" --end-sub "20/3/2027 - Bình luận để nhận link" --music nhac.mp3 --out khoa-hoc.mp4
python scripts/coursekit.py --title "..." ... --capcut du-an/ --name "Quang ba khoa hoc"
```

Cần skill `capcut-draft` nằm cạnh. Font lấy sẵn trên Windows, đủ dấu tiếng Việt. Khung: ngang 1920x1080 (mặc định, như gốc), dọc `--size 1080x1920`, vuông `--size 1080x1080`.

Gần giống: `app-promo-video` (ứng dụng, cửa hàng), `artist-promo-video` (ca sĩ), `fashion-promo-video` (thời trang).

## Cách làm

1. **Hỏi đủ:** tên khoá, người dạy, ngày, nội dung từng buổi, cách đăng ký, ảnh người. Ngày, giá, chữ "miễn phí" và cách đăng ký phải lấy từ người dùng, không tự bịa.
2. **Ảnh người:** 1-5 ảnh, chụp từ hông trở lên, nhìn thẳng, áo tối là đẹp nhất. PNG tách nền dùng ngay; ảnh thường tự tách bằng rembg. Nên có năm dáng khác nhau, vì màn đội hình xếp năm người; ít ảnh hơn thì lặp lại. Ảnh bị cắt mất vai sẽ lộ mép thẳng khi đứng cạnh người khác.
3. **Xem trước** `--sheet --draft`, soát chữ và mặt người có bị chữ che không, rồi mới xuất.
4. **CapCut:** mỗi cảnh và mỗi buổi là một clip, đổi thứ tự hoặc bỏ bớt dễ.

## Chữ

| Cờ | Chỗ hiện | Nên |
|---|---|---|
| `--title` | Chữ lớn mở màn, trên áp phích | 8-18 ký tự, chữ hoa |
| `--teacher`, `--time` | Hai dòng nửa đặc nửa rỗng | dưới 30 ký tự |
| `--icons` | Hàng ô nhỏ dưới tên khoá | 3-5 ô: tệp PNG hoặc một từ ngắn |
| `--sessions "TÊN > dòng / dòng"` | Mỗi buổi một cảnh, đổi bên trái phải | tên dưới 10 ký tự, mỗi dòng dưới 35 |
| `--cta "TÊN > cách đăng ký"` | Cảnh đăng ký màu `--accent2` | bỏ trống thì không có cảnh này |
| `--footer` | Dòng nhỏ chân trang | một dòng |
| `--end`, `--end-sub` | Màn kết | dưới 15 ký tự và một dòng |

Màu: `--accent` (neon chính), `--accent2` (cảnh đăng ký). Chọn màu tươi, sáng; màu tối làm mất quầng. `--bg` thay nền đá bằng ảnh riêng.

## Lưu ý

- Video có nhiều chớp trắng, chớp đỏ và nhiễu nhanh ở giây 5,3-8,8 và đoạn kết: báo trước cho người dùng nếu chiếu ở sự kiện đông người, vì có thể gây khó chịu cho người nhạy cảm với ánh sáng nháy.
- Biểu tượng phần mềm (Premiere, CapCut...) không vẽ sẵn; muốn dùng thì đưa tệp logo chính thức vào `--icons`.
- Nhịp cắt hợp nhạc bass mạnh khoảng 93 phách một phút (mỗi buổi bốn phách); lệch thì chỉnh `--speed`.

Mốc giây từng cảnh và chỗ khác gốc: [references/moc-thoi-gian.md](references/moc-thoi-gian.md).
