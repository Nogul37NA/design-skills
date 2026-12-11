# Nghệ thuật sinh (generative) và mỹ thuật Việt

## Generative art: nguyên lý
- **Luật + ngẫu nhiên có kiểm soát + chọn lọc.** Tác giả đặt luật (thuật toán), thông số, bảng màu; máy sinh nhiều biến thể; tác giả chọn.
- **Seed**: cùng seed + thông số = cùng tranh. Ghi seed vào tên tác phẩm (`dong-chay_seed7.svg`) để tái lập và để làm bản in giới hạn.
- **Ràng buộc là thẩm mỹ**: ít màu, một luật chính; thêm luật thứ hai chỉ khi cần.
- **Chọn lọc là phần nghệ thuật**: sinh 20-50 biến thể, giữ 1-3; chỉnh tay (cắt khung, đổi nền, bỏ vùng rối).
- **Mật độ**: để vùng thưa (nghỉ) và vùng dày (nhấn); thuật toán thuần tuý thường đều quá: dùng mặt nạ, khung, hoặc gradient mật độ.
- **Kết hợp thủ công + thuật toán**: dùng đầu ra làm nền/ hoạ tiết, rồi thêm một điểm nhấn vẽ tay (hình, chữ).

## Bản đồ kỹ thuật -> lệnh trong `genart.py`
| Kỹ thuật | Cảm giác | Lệnh | Chỉnh |
|---|---|---|---|
| Trường dòng chảy (flow field) | Gió, nước, tóc, vân gỗ | `flow` | `--scale` (độ cuộn: nhỏ = xoáy nhiều), `--sep` (thưa/ dày), `--stroke`, `--n` |
| Ô Truchet | Hoạ tiết lặp, mê cung, mạng | `truchet` | `--cols` (ô), `--stroke`, màu 2-3 |
| Đường lượn xếp chồng (ridges) | Núi, sóng, tín hiệu | `ridges` | `--rows`, `--amp`, `--multi` (màu từng hàng) |
| Xếp vòng tròn (packing) | Tế bào, bong bóng, hạt | `pack` | `--rmax`, `--rmin`, `--gap`, `--n` |
| Xoắn ốc hướng dương (phyllotaxis) | Thiên nhiên, hoa, thiên hà | `phyllo` | `--n`, `--angle` (137.5 là góc vàng; đổi nhẹ ra dạng khác) |
Thử nhanh: đổi `--seed` 8-10 lần, ghép lưới ảnh xem.
Mở rộng ngoài script: noise nhiều lớp, L-system (cây), Voronoi, reaction-diffusion, particle; viết thêm bằng Python/JS thuần, xuất SVG.

## In và trình bày generative
- **SVG vector** in khổ lớn không vỡ; dung lượng lớn thì giảm số đường hoặc làm tròn toạ độ.
- **Plotter/ khắc laser**: nét liền, không tô; tách lớp theo màu bút; thứ tự vẽ tối ưu.
- Bản in giới hạn (edition): ghi seed, thông số, số bản; không bán/ công bố như "tranh sơn dầu".
- Ghi rõ **chất liệu**: "tranh generative vector, in giclée trên giấy cotton" (xem `presentation.md`).

## Mỹ thuật Việt: kho chất liệu và cách diễn giải
| Loại | Đặc trưng thị giác | Cách diễn giải hiện đại (ví dụ) | Gợi ý màu (`palette --named`) |
|---|---|---|---|
| **Tranh Đông Hồ** | Khắc gỗ in giấy điệp; mảng màu phẳng, viền đen đậm, đối xứng, hài hước, chữ chú | Cắt khối phẳng, đảo vai, ghép vào poster hiện đại, giữ viền đen và nền điệp | `dong-ho` |
| **Sơn mài** | Đen, đỏ cánh gián, vàng son, vỏ trứng; bề mặt bóng, chiều sâu lớp | Nền đen sâu + một nét vàng/ bạc; ánh kim bằng ép kim hoặc UV (print) | `son-mai` |
| **Tranh lụa / thuỷ mặc** | Màu nhạt, nét mềm, khoảng trống, ý hơn hình | Tương phản thấp, nhiều khoảng trống, một điểm mực đậm | `thuy-mac` |
| **Gốm (Chu Đậu, Bát Tràng)** | Xanh chàm trên trắng, hoạ tiết hoa lá, men rạn | Hoạ tiết lặp (rings, leaves) xanh trắng, bố cục đối xứng | `cham` |
| **Thổ cẩm / dệt** | Hình học lặp (thoi, zigzag, hình sao), màu đậm tương phản | Dùng `chevron`, `truchet` với 3-4 màu rực | tự chọn |
| **Trống đồng** | Vòng đồng tâm, tia sáng ở trung tâm, người/ chim lặp theo vòng | `rings`, vòng xoắn; tia từ tâm | `son-mai`, `cham` |
| **Tranh khắc/ in khắc gỗ** | Đường khắc thô, ít màu | Nét dày đều, tương phản đen trắng | tự chọn |
| **Hoa văn truyền thống** | Mây xoắn, sóng, hoa sen, long-ly-quy-phụng | Đơn giản hoá thành vài đường, dùng như hoạ tiết nền | theo ngữ cảnh |
Nguyên tắc: **hiểu ý nghĩa trước khi dùng**, ghi nguồn cảm hứng, diễn giải sáng tạo thay vì bắt chước, không dùng biểu tượng thiêng liêng cho mục đích xúc phạm, mời nghệ nhân/ người am hiểu khi làm nội dung thương mại về một làng nghề.

## Thư pháp (Việt)
- **Thư pháp chữ Quốc ngữ**: nét bút lông hoặc bút dạ, mực đậm nhạt, chữ có dấu thanh uyển chuyển; đặt trên giấy dó/ giấy xuyến chỉ; con dấu đỏ nhỏ ở góc.
- **Không sinh bằng code**: thư pháp thật là nét tay; skill dùng font viết tay hoặc đề xuất nhờ nghệ nhân. Chữ có dấu phải kiểm bằng chuỗi "Ắ Ệ Ữ Ợ Ẳ ắ ệ ữ ợ ẳ ế ồ ở".
- Font viết tay có hỗ trợ tiếng Việt (kiểm trước khi chốt, từng font): Be Vietnam Pro (sans), Playwrite VN, Dancing Script, Pacifico, Great Vibes, Allura (đã dùng trong bộ skill). Có nhiều font không đủ dấu: **luôn thử**.
- Bố cục thư pháp: chữ chính lớn dọc hoặc ngang, câu phụ nhỏ, con dấu, khoảng trống lớn; màu mực đen trên giấy kem; hoặc đỏ trên giấy điệp.
- Nội dung (câu chữ, câu đối, trích dẫn): kiểm nguồn, đúng chính tả, đúng ý nghĩa văn hoá; không tự bịa "ca dao/ tục ngữ".

## Hoạ tiết Việt trong thiết kế hiện đại
- Tách **một hình** (trống đồng, sen, mây) thành nhịp lặp; đừng nhồi nhiều hoạ tiết.
- Giữ ít màu truyền thống + một nền trung tính; tránh bão hoà toàn bộ.
- Dùng làm điểm nhấn: viền, góc, nền mờ; nội dung chính vẫn rõ.
- Với Tết: đỏ-vàng, mai/đào, con giáp: xem `event-invitation-design`.

## Cách làm việc với người dùng
1. Hỏi: đích dùng, cảm xúc mong muốn, mức "hiện đại" hay "truyền thống", ngân sách chất liệu in.
2. Đề xuất 2-3 hướng (ví dụ: Đông Hồ hiện đại, sơn mài tối giản, thuỷ mặc thưa) bằng bảng màu + một phác nhanh.
3. Làm một hướng đến khi hoàn chỉnh; ghi nguồn cảm hứng; nói rõ phần nào là diễn giải số.
4. Nhắc người dùng: thử in và xem trên chất liệu thật; tranh thật (sơn mài, tranh khắc) là việc của nghệ nhân.
