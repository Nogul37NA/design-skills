# Ảnh sản phẩm 3D và mockup

## Loại ảnh và cách dựng
| Loại | Mục đích | Phông/ đèn | Máy ảnh |
|---|---|---|---|
| Packshot nền trắng/ trơn | sàn TMĐT (Shopee, Lazada, Tiki), catalogue | phông cong sáng, `soft` hoặc `studio`, nền gần trắng (#F2F2F2-#FFFFFF) | 85 mm, 5-12°, vật chiếm 80-85% khung |
| Hero/ key visual | banner, landing page, quảng cáo | phông màu thương hiệu, `studio`/ `dramatic`, có đạo cụ | 85-135 mm, chừa vùng chữ |
| Bộ sản phẩm (range) | giới thiệu dòng sản phẩm | xếp theo chiều cao/ màu, lặp nhịp | 70-100 mm, 15-30° |
| Flat lay | đồ phẳng, hộp quà mở | nền chất liệu (giấy, gỗ, vải), đèn trên | 90° từ trên, orthographic hoặc 100 mm |
| Cắt lớp/ bung chi tiết (exploded) | giải thích cấu tạo | nền trơn, đèn đều | 30-45°, có thể orthographic |
| Lifestyle/ bối cảnh | cảm xúc, cách dùng | bàn trà, bếp, kệ; HDRI nội thất | 35-50 mm |
| Turntable 360° | trang sản phẩm, mạng xã hội | đèn cố định, vật xoay | cố định, 36-72 khung, 12-24 fps |

## Bố cục
- Vật chính **một**, nổi bật bằng sáng/ tương phản; đạo cụ (lá trà, chén, khăn) nhỏ hơn, cùng tông, không lấn.
- Nhóm 3 vật hoặc số lẻ; xếp tam giác, chồng lấn nhẹ tạo chiều sâu; chừa khoảng thở giữa các vật.
- Banner: vật lệch 1/3, nửa kia cho tiêu đề; tính trước tỉ lệ khung (1:1, 4:5, 16:9, 9:16) trong `resolution`.
- Sàn TMĐT: ảnh vuông 1:1, nền trắng, vật chiếm phần lớn khung, không chữ khuyến mãi đè lên sản phẩm ở ảnh chính (theo quy định từng sàn - kiểm trang người bán).
- Góc ảnh cho bao bì hộp: thấy **mặt trước + một mặt bên** (phương vị 20-35°) để thể hiện khối; hộp vuông chính diện 0° nhìn phẳng như ảnh 2D.

## Kiểu đèn cho từng chất liệu
| Chất liệu | Đèn | Lưu ý |
|---|---|---|
| Giấy/ bìa mờ | `soft`, đèn lớn | chi tiết in hiện rõ; tránh bóng gắt |
| Hộp thiếc sơn bóng, gốm men | `studio` + đèn dải dọc | dải sáng dọc thân tạo khối; tránh dải cắt ngang chữ |
| Kim loại, vàng, ép kim | `studio`/ `dramatic`, môi trường có vùng tối | kim loại chỉ đẹp khi có cái để phản chiếu |
| Thuỷ tinh, chai nhựa trong | đèn sau/ viền, phông tối hoặc gradient | Cycles; viền đen/ sáng định hình mép; chất lỏng là vật riêng có IOR |
| Mỹ phẩm, lọ nhựa mờ | `soft`, nền pastel | bóng mềm, phản xạ nhẹ |
| Đồ công nghệ | `dramatic`, phông tối | đường viền sáng mảnh định hình |

## Nhãn và bao bì
- **Từ dieline** (`packaging-design`): xuất từng mặt thành PNG đúng mm -> dán lên các mặt hộp (UV theo mặt), hoặc dựng hộp bằng các tấm phẳng theo dieline.
- **Nhãn quấn trụ** (lon, chai, hộp trụ): rộng = chu vi (2πR), cao = chiều cao vùng nhãn. `py scripts/d3.py texture nhan.html --wrap R H`. Mặt nhìn thấy từ chính diện ≈ 1/3 giữa; chữ ở hai bên sẽ cong và mờ dần - đúng như ảnh chụp thật.
- **Nhãn dán một phần** (chai thuỷ tinh): nhãn là một trụ mỏng riêng, R lớn hơn thân 0,2 mm, chiều cao bằng nhãn; nền trong suốt dùng kênh alpha.
- Độ phân giải texture: chiều ngang ảnh >= 2 × số pixel vật chiếm trong ảnh render (nhãn 2048 px cho ảnh 1600 px là đủ).
- Chữ nhỏ trên nhãn (thành phần, HSD) trong ảnh 3D thường không đọc được - đó là bình thường; nội dung pháp lý vẫn phải đúng trên file in.
- **Không dựng** tem chứng nhận, mã vạch thật của sản phẩm khác, logo sàn/ đối tác khi chưa được phép.

## Phông và sàn
- **Phông cong** (cyclorama): không thấy góc tường, nền chuyển mềm - mặc định của script (`backdrop`).
- Màu phông: trung tính ấm (#E9E1D3) hợp đồ thủ công/ trà/ thực phẩm; xám lạnh hợp công nghệ; màu thương hiệu nhạt cho key visual; tối (#1E2421-#2A302D) cho `dramatic`.
- Sàn phản chiếu nhẹ (roughness 0,2-0,4) cho mỹ phẩm/ công nghệ; mờ (0,85-0,95) cho đồ mộc mạc.
- Nền trong suốt (`"transparent": true`): giữ bóng nhờ shadow catcher, ghép vào thiết kế khác. Bóng có alpha - đặt trên nền tối sẽ nhạt hơn mong đợi; kiểm trên nền thật.

## Turntable và chuyển động
- 36 khung (10°/ khung) cho GIF nhẹ; 72-120 khung cho MP4 mượt; 12-24 fps; vòng lặp liền (khung cuối không trùng khung đầu - script đã chia 360/N).
- Xoay vật, không xoay đèn: phản xạ chạy trên bề mặt cho cảm giác thật.
- GIF nặng: giảm còn 600-720 px, 24-36 khung; MP4 H.264 yuv420p cho mạng xã hội. Chuyển động máy quay phức tạp hơn: xem `motion-design`, `video-storyboard`.

## Hậu kỳ
- Cân trắng, tương phản, làm nét nhẹ; giữ màu thương hiệu (so mẫu Pantone/ file nhận diện).
- Thêm bóng tiếp xúc/ phản chiếu sàn nếu render nền trong suốt.
- Không "làm đẹp" sản phẩm khác sự thật (màu, kích thước, chất liệu) trong ảnh bán hàng.

## Isometric (minh hoạ khối, không cần Blender)
- Dùng cho sơ đồ gian hàng, bố trí cửa hàng, quy trình nhà máy, hạ tầng, infographic không gian.
- Phép chiếu 30°: không phối cảnh, kích thước đo được, mọi trục song song.
- Ba mặt ba sắc độ cùng màu: trên sáng nhất, trái trung bình, phải tối nhất - đèn giả định từ trên trái.
- Người xem nhìn từ phía +X +Y: tường/ vật cao đặt ở x = 0, y = 0 để không che đồ phía trước.
- Nhãn ngắn trên mặt trên; ghi kích thước thật trong tiêu đề hoặc chú thích.
- `py scripts/d3.py iso spec.json` -> SVG, chỉnh tiếp trong Figma/ Illustrator hoặc ghép vào infographic (`data-infographic`).

## Brief mẫu
> Mockup 3D hộp trà thiếc Ø 90 × 130 mm, nắp vàng bóng, thân sơn xanh rêu bóng, nhãn giấy kem quấn quanh (file nhãn kèm). Ảnh vuông 1600 px nền kem ấm cho Shopee + bản nền trong suốt + GIF xoay 360°. Kèm chén gốm trắng làm đạo cụ. Ánh sáng studio mềm, góc thấp 10°, thấy chữ "Lộc Trà" rõ.
