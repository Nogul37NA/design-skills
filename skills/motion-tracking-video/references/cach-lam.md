# Bám chuyển động: mẹo và cách làm tay

## Quay để dễ bám

- Màn hình thay nội dung: để sáng một màu xanh lá, giảm độ sáng để không loé, tránh phản chiếu. Viền máy và mặt bàn nên có chi tiết.
- Trang sổ: đặt cạnh vật có hoa văn, đừng để tay che quá nửa trang lâu hơn nửa giây.
- Flycam: bay chậm, đều. Lấy `--ref` lúc thấy trọn lô đất.
- Lia nhanh làm nhoè: tăng tốc độ màn trập hoặc cắt bỏ khúc đó.

## Đọc góc cho chuẩn

- Đọc góc của phần muốn dán, không phải góc của cả vật: màn hình sáng chứ không phải viền máy.
- Góc nằm ngoài khung vẫn ghi được, ví dụ `-0.05,0.4`, nhưng nên chọn giây thấy đủ 4 góc.
- Hình bị ngược hay xoay: đổi thứ tự góc, góc đầu tiên là góc trái trên của ảnh dán.

## Vì sao lớp trượt

| Thấy | Nguyên nhân | Cách chữa |
|---|---|---|
| trượt đều dần | góc đọc sai mặt phẳng | đọc lại bằng `--zoom` |
| méo một góc lúc bị che | còn ít chi tiết nhìn thấy | tách đoạn bị che bằng `--from`, `--hold` |
| nhãn lệch khi máy quay vòng | điểm ở gần, nền ở xa trôi khác nhau | chọn điểm có hoa văn ngay trên vật |
| lớp biến mất | mất dấu, script tự ẩn | đổi `--ref` hoặc chia đoạn |

## Làm tay trong CapCut

1. Hình lên giấy, màn hình: đặt hình ở lớp trên, mở **Theo dõi mặt phẳng**. Kéo thanh thời gian tới lúc nhìn rõ, kéo 4 góc khớp mặt phẳng, lấy cả chỗ có chi tiết dễ nhận, rồi bắt đầu theo dõi. Hình nét đen nền trắng thì đổi hoà trộn sang **Nhân** cho nền trắng biến mất, giảm nhẹ độ đậm.
2. Chữ, nhãn dán: dùng theo dõi chuyển động thường, đặt khung lên vật.
3. Che: hiệu ứng làm mờ hoặc khảm, thêm mặt nạ, keyframe theo vật.

Nhãn trong CapCut có thể đổi theo phiên bản. Dùng script khi làm nhiều clip, cần phông xanh có tay che, hoặc cần nhãn, vùng khoanh vẽ sẵn.

## Nguồn ý tưởng

Kênh TikTok @edit.v53, làm lại bằng code, không dùng tư liệu của kênh:

- 7614868386421411080: `surface --blend paper --draw`, tranh hiện dần trên cuốn sổ, hoà trộn nhân.
- 7578435461140565255: `neon`, chữ phát sáng bám theo cảnh (After Effects).
- 7577096096451792146: `zone --radar --sides`, radar quét và khoanh vùng bất động sản.
