# Bố cục video lời bài hát

Nguồn cách làm: kênh TikTok @edit.v53, các clip 7646800665871682824, 7568011922663050503 (đĩa than), 7565739608609164551 (thẻ và trình phát), 7649389084636466440 (lời nghiêng 3D). Vị trí dưới đây đo trên khung thành phẩm của clip.

## Tệp lời

`.srt` như phụ đề thường. `.lrc` mỗi dòng một câu:

```
[00:12.40]Câu thứ nhất
[00:15.10]<00:15.10>Từng <00:15.60>chữ <00:16.30>có mốc
[00:18.00]
```

Dòng chỉ có mốc giờ, không có chữ, là chỗ nghỉ: câu trước tắt tại đó. `.lrc` không ghi giờ kết thúc, nên câu tắt khi câu sau bắt đầu, và tối đa 8 giây.

## Vị trí (tỉ lệ khung 0-1, khung gốc)

| | disc 4:3 | card 16:9 | scroll 3:4 |
|---|---|---|---|
| Nền | trắng; ảnh tan từ x 0,34 tới 0,60 | chính ảnh đó, còn khoảng 62% sáng | ảnh giữ nguyên, nền sau lưng tối |
| Hình phụ | dải xám #808080, y 0,335-0,665 | thẻ x 0,087, y 0,265, cạnh 0,38 chiều cao | không |
| Hình tròn | tâm (0,32; 0,505), đĩa 0,465 chiều cao, ảnh 79% đĩa | bằng thẻ, trượt tới tâm cách mép trái thẻ 1,3 cạnh | không |
| Chữ lớn | góc trên trái, hai dòng so le, nhãn đen | tên bài ngay trên thẻ | tên bài, ca sĩ trên cùng |
| Trình phát | x 0,17-0,465, vạch y 0,83 | dưới thẻ, bằng bề ngang thẻ | không |
| Lời | tâm (0,765; 0,82), chữ nhỏ | tâm (0,62; 0,78) | x 0,035, câu đang hát y 0,27 |
| Khác | vỏ đĩa đứng yên, chỉ ảnh tròn xoay | vạch thời gian kín bề ngang, y 0,953, chấm trắng to | câu đang hát to hơn, tô màu ngọc |

Khung dọc: script xếp lại từ trên xuống: chữ lớn hoặc thẻ, đĩa, lời, trình phát; từ y 0,85 trở xuống để trống cho nút của TikTok.

## Làm tay trong CapCut

**Đĩa than**
1. Lớp phủ nền trắng trên ảnh chính: mặt nạ tuyến tính xoay -90 độ, mềm viền khoảng 70; dời ảnh chính sang phải.
2. Lớp phủ nền xám: mặt nạ chữ nhật kéo thành dải ngang, đẩy sát mép trái.
3. Lớp phủ cùng ảnh đó: mặt nạ tròn, thu nhỏ. Keyframe đầu video; cuối video xoay một vòng.
4. Nhãn dán đĩa nhạc đặt dưới ảnh tròn; nhãn dán trình phát nhạc ở dưới đĩa; hai nhãn dán chữ tiếng Anh ở trên trái và dưới phải.

**Thẻ và trình phát**
1. Hai lớp cùng một ảnh: lớp dưới giảm độ mờ làm nền; lớp trên cắt 1:1, mặt nạ chữ nhật bo góc.
2. Chép lớp thẻ, thay bằng nền đen, mềm viền, đặt ngay dưới thẻ để làm bóng.
3. Ảnh tròn đặt dưới thẻ: keyframe đầu nằm khuất sau thẻ, giây thứ 1 trượt sang phải, cuối video xoay trọn một vòng.
4. Thanh thời gian: chữ gồm nhiều dấu gạch, giảm khoảng cách ký tự; chấm tròn chạy bằng hai keyframe đầu - cuối.
5. Hiệu ứng "giọt mưa", giảm tốc độ và độ mờ; thêm hiệu ứng lắc trái phải.

**Lời nghiêng 3D**
1. Quay màn hình phần lời trên điện thoại, cắt bỏ viền, phóng to, đặt lệch trái.
2. Cắt ảnh - khoá màu, hút màu nền đen để bỏ nền.
3. Hiệu ứng "máy phát nhạc 3" áp lên lớp lời: tốc độ 100, tăng phát sáng, góc khoảng 70.

`lyrickit.py scroll` vẽ lại từ tệp lời nên nét hơn quay màn hình và không dính giao diện của ứng dụng khác.
