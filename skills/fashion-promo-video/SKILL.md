---
name: fashion-promo-video
description: "Video giới thiệu thời trang, bộ ảnh, lookbook, KOL, người mẫu kiểu poster đỏ đen, cắt nhanh 9,8 giây: poster, dàn người bản sao, chữ viền khói đỏ, chữ lửa, ô cờ chữ cái, cửa sổ hình sao, chồng bóng. Chỉ cần 1-8 ảnh người, tự tách nền; xuất MP4 hoặc dự án CapCut. Use for: video thời trang, lookbook video, fashion promo, giới thiệu người mẫu, KOL intro."
---

# Video giới thiệu thời trang

Từ 1-8 ảnh người ra một video 9,8 giây, chín cảnh cắt nhanh, đỏ - đen - trắng - kem. Khung dọc xếp ba dải ngang giống nhau (đúng clip gốc), khung ngang ra một khung kín.

```bash
python scripts/lookkit.py --photos a.jpg,b.jpg,c.jpg --title "THỜI TRANG" --script "Chủ nhật" \
  --names "MINH ANH|HOÀNG AN" --brand "PHỐ NHỎ" --sheet xem.jpg --draft
python scripts/lookkit.py --photos ... --music nhac.mp3 --out look.mp4
python scripts/lookkit.py --photos ... --music nhac.mp3 --capcut du-an/ --name "Bo anh moi"
```

Cần `capcut-draft` (bộ dựng) và `subject-text-video` (tách người) nằm cạnh. Font lấy sẵn trên Windows.

## Cách làm

1. **Xin ảnh.** Tốt nhất 4-8 ảnh, mỗi ảnh một người, thấy rõ mặt, đầu không bị cắt. Ảnh đầu là nhân vật chính (poster, chữ chạy sàn, cảnh cuối). Ảnh 2 vào cảnh khói đỏ và cảnh trồi lên, ảnh 3 vào chân dung đêm. Ít ảnh vẫn chạy, ảnh sẽ lặp.
2. **Hỏi chữ thật.** Các chữ mặc định chỉ để thử. Hỏi tên người, tên hãng, tên bộ ảnh, ngày ra mắt; không tự bịa tên hay ngày.
3. **Ra bảng xem trước** `--sheet --draft`, xem đủ chín cảnh rồi mới xuất.
4. **Soát tách nền.** Viền tóc hỏng hoặc dính nền: tự tách rồi đặt `<tên>-tach.png` cạnh ảnh, máy sẽ dùng tệp đó.
5. **Xuất** MP4 hoặc CapCut. Trong CapCut mỗi cảnh là một clip riêng để chỉnh nhịp theo nhạc.

## Chữ

| Cờ | Chỗ hiện | Nên |
|---|---|---|
| `--title` | Poster đầu, in hai lần | 6-12 ký tự |
| `--script` | Chữ viết tay đè poster | 1-2 từ, để trống thì bỏ |
| `--words "A\|B\|C"` | Chữ cao uốn lượn sau dàn người, từ giữa đỏ | 3 từ ngắn |
| `--names "A\|B"` | Tên nhỏ, chữ dọc mép trái | hai tên |
| `--big "A\|B"` | Hai dòng lớn trượt từ hai bên | mỗi dòng dưới 12 ký tự |
| `--energy`, `--small` | Chữ viền trên khói đỏ, chữ vàng nhỏ | một cụm |
| `--crawl` | Chữ vàng chạy trên sàn | 1-3 câu |
| `--boom` | Chữ lửa | tối đa 9 ký tự |
| `--letters` | Ô cờ | đúng 7 chữ cái, đọc trái sang phải, trên xuống |
| `--info "a\|b\|c\|d"` | Bảng đỏ cuối | 2-5 dòng |
| `--brand` | Chữ nhỏ trang trí | tên hãng |

Khác: `--red "#0B2A6B"` đổi màu chủ đạo (chọn màu đậm), `--star 3` chọn ảnh cho cửa sổ hình sao (nên nhìn thẳng), `--speed 1.2`, `--scenes poster,lineup,boom` lấy riêng vài cảnh, `--size 1920x1080`.

## Lưu ý

- Mặt được canh theo dáng người chứ không nhận diện mặt. Người cúi, giơ tay quá đầu hay đội mũ rộng dễ bị canh lệch ở cảnh cận: đổi ảnh khác.
- Chữ có dấu dùng nghiêng có chân thay cho font viết tay, vì font viết tay có sẵn của Windows thiếu dấu tiếng Việt.
- Có loé trắng và cắt rất nhanh ở 0,6 s, 3,2 s, 4,35 s: cảnh báo nếu video chiếu cho người nhạy với ánh sáng nháy.
- Chỉ dùng ảnh người đã đồng ý. Nhạc phải có quyền dùng.

Mốc giây từng cảnh, đo theo khung hình clip gốc: [references/canh.md](references/canh.md).
