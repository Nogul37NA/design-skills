---
name: birthday-video
description: Video thiệp sinh nhật dọc 9:16 khoảng 60 giây (bdaykit.py) - tên người nhận chữ bóng 3D, ảnh tách nền, hình dán bánh kem, sổ, lịch, 17 cảnh mỗi cảnh một kiểu chữ và chuyển cảnh, lời chúc tự viết. Ra MP4 hoặc dự án CapCut. Luôn dùng khi cần video sinh nhật, thiệp sinh nhật động, chúc mừng sinh nhật, happy birthday, video tặng bạn, video tặng người yêu.
---

# Thiệp sinh nhật động

`scripts/bdaykit.py` dựng cả video từ một tệp mô tả `.json`: tên, ngày sinh, lời chúc, ảnh, hình dán. Nhịp, vị trí và kiểu chữ đo theo từng khung hình của clip gốc.

Liên quan: `photo-memory-video` (kỷ niệm bằng nhiều ảnh), `kinetic-text-video` (chỉ có chữ), `event-invitation-design` (thiệp mời in), `sound-design` (nhạc, tiếng động), `capcut-draft` (mở và sửa trong CapCut).

## Cách làm

1. Hỏi: tên gọi thân mật, ngày sinh, 3-5 ảnh của người nhận (một ảnh hồi bé nếu có), giọng lời chúc (bạn thân, gia đình, người yêu), bài nhạc.
2. Ghi tệp mẫu rồi sửa: `python scripts/bdaykit.py --mau thiep.json`
3. Tìm hình dán đẹp, đặt vào thư mục `hinh/` cạnh tệp mô tả (tên tệp ở `references/canh.md`). Chưa có thì script dùng emoji của Windows, chạy được nhưng kém xinh.
4. Xem bảng khung hình, sửa chữ dài, ảnh lệch, rồi mới dựng bản đủ cỡ.

```bash
python scripts/bdaykit.py thiep.json --sheet xem.jpg --draft                      # xem nhanh 12 khung
python scripts/bdaykit.py thiep.json --sheet xem.jpg --draft --at 4.3,12.5,28.7   # xem đúng giây cần soi
python scripts/bdaykit.py thiep.json --canh 3-5 --out thu.mp4 --draft             # chỉ dựng cảnh 3 tới 5
python scripts/bdaykit.py thiep.json --out thiep.mp4 --music nhac.mp3
python scripts/bdaykit.py thiep.json --capcut du-an/ --name "Thiep sinh nhat"
```

Muốn ngắn 15-30 giây: giữ các cảnh `ten`, `khung-anh`, `hai-banh`, `luc-be`, `ket`, bỏ bớt cảnh còn lại trong `canh`. Đổi thứ tự cảnh được, chuyển cảnh tự nối.

## 17 cảnh

| `kieu` | Trông như | Số dòng `loi` |
|---|---|---|
| `ten` | tên bóng bay lượn trên trời, máy lùi ra cả cảnh cỏ, cầu vồng, nấm, đàn | lấy từ `ten`, `ngay`, `tuoi`, `cau` |
| `khung-anh` | ảnh trong khung hồng, chữ giãn rồi khép, sau đó văng ra và xếp lại | 3 |
| `vong-tron` | cửa sổ tròn lăn vào, chữ cong, chữ tan thành sợi | 5 |
| `ban-nho` | nền dâu tây, nhân vật nhỏ đội vòng sáng | 3 |
| `hai-banh` | nền nơ xanh, miếng bánh rồi bánh tầng | 4 và 4 (`loi2`) |
| `reo` | một tiếng reo thật to, 0,8 giây | 1 |
| `the-xien` | thẻ nghiêng bốn dòng, lần sau lật bên | 4 |
| `trong` | người trước khung ảnh hoa, trống gõ nhịp | 3 |
| `banh-to` | bánh to phập phồng, bong bóng xà phòng | 4 |
| `luc-be` | ảnh hồi bé trong khung ảnh in, đầu nhô khỏi khung, nhịp tim chạy | 4 |
| `bang-cheo` | ba dải băng chéo mang chữ | 3 |
| `cuon-so` | nền xanh, rồi cuốn sổ bay lên và sang trang | 3, thêm `nhan`, `trang` |
| `trai-tim` | hai trái tim sáng lồng nhau, ảnh người | 2 |
| `vom-kinh` | vòm kính, thú nhỏ nhô lên, một chữ cong to | 3, thêm `nhan` |
| `to-lich` | tờ lịch ghi số, thu nhỏ rồi hiện lời nhắn | 4, thêm `so` |
| `ket` | trái tim tự vẽ rồi tan, phong thư | 4 |

Khoá riêng từng cảnh, tên hình dán, nền thay thế, chuyển cảnh: `references/canh.md`. Mốc giây và cách làm tay trong CapCut: `references/moc-thoi-gian.md`.

## Lời chúc

- Viết câu mới cho đúng người nhận. Không chép lời bài hát lên hình; nhạc nền có bản quyền thì dùng nhạc trong thư viện của ứng dụng lúc đăng.
- Mỗi dòng 2-4 chữ, câu chạy nối qua các dòng: "MỖI NĂM QUA / LẠI THÊM / MỘT ĐIỀU ĐÁNG NHỚ".
- Có ít nhất ba chi tiết chỉ người đó mới có: biệt danh, món thích, chuyện chung.

## Kiểm trước khi giao

- [ ] Tên đúng dấu, ngày sinh và tuổi khớp nhau
- [ ] Đã xem bảng khung hình: không dòng nào tràn, không hình dán nào che mặt hay che chữ
- [ ] Ảnh tách nền sạch quanh tóc và tay; ảnh dọc, thấy từ đùi trở lên, rộng từ 1000 px
- [ ] Hình dán cùng một kiểu vẽ (cùng 3D hoặc cùng nét phẳng), được phép dùng
- [ ] Người trong ảnh đồng ý; ảnh trẻ nhỏ chỉ gửi riêng nếu gia đình chưa cho đăng
- [ ] Đã xem có tiếng từ đầu tới cuối trên điện thoại
