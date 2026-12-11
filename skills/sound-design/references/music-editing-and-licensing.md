# Chọn nhạc, cắt nhạc, dựng theo phách và bản quyền

## 1. Chọn nhạc

Hỏi theo thứ tự:

1. **Cảm xúc** người xem nên có ở cuối video là gì? (tin cậy, hào hứng, ấm áp, tò mò, khẩn trương) - chọn theo cảm xúc, không theo thể loại mình thích.
2. **Có lời nói không?** Có → nhạc không lời, ít giai điệu ở dải trung, ít thay đổi đột ngột (underscore). Không → nhạc có thể dẫn dắt, có giai điệu rõ.
3. **Nhịp độ** khớp nhịp hình:

| BPM | Cảm giác | Hợp |
|---|---|---|
| 60-80 | Chậm, suy tư, sang | Phim tài liệu, thương hiệu cao cấp, cảm xúc |
| 80-100 | Thư thả, ấm | Vlog, ẩm thực, giới thiệu công ty |
| 100-120 | Tích cực, đi tới | Giải thích sản phẩm, quảng cáo thông thường |
| 120-140 | Năng lượng | Thể thao, công nghệ, mạng xã hội |
| 140+ | Gấp, phấn khích | Trailer, sale, hành động |

4. **Cấu trúc** bản nhạc có khớp cấu trúc video không: mở nhẹ → dâng → cao trào → kết? Bản nhạc phẳng từ đầu tới cuối khó dùng cho video có điểm lộ diện.
5. **Có kết thật** (ending) hay chỉ mờ dần? Kết thật cho video cảm giác hoàn chỉnh.
6. **Nhạc cụ, chất âm** khớp thương hiệu: piano/ dây - tin cậy; guitar mộc - gần gũi; synth - công nghệ; nhạc cụ dân tộc (đàn tranh, sáo, đàn bầu) - bản sắc, dùng có chủ ý, tránh sáo mòn.
7. Thư viện có **bản thay thế** không (không lời, 60 s/ 30 s/ 15 s, stem)? Bản cắt sẵn tiết kiệm nhiều công.

Thử nhanh: đặt 3 bản nhạc khác nhau dưới cùng 20 giây hình - cảm xúc đổi hoàn toàn; chọn bản làm **hình hay hơn**, không phải bản nghe hay nhất.

## 2. Cấu trúc bản nhạc - để cắt đúng

- Nhạc đại chúng: **phách** → **ô nhịp** (thường 4 phách) → **câu** (4 hoặc 8 ô) → **đoạn** (mở đầu, phiên khúc, điệp khúc, chuyển, kết).
- Thay đổi (thêm nhạc cụ, đổi hợp âm, vào điệp khúc) gần như luôn xảy ra ở **đầu câu** - tức mỗi 4/ 8/ 16 ô.
- Độ dài một ô (giây) = 240 / BPM (nhịp 4/4). 120 BPM → 2 s/ ô; câu 8 ô = 16 s.
- `soundkit.py beats` cho BPM, đầu ô, và các điểm đổi năng lượng.

## 3. Cắt nhạc cho vừa thời lượng

### Rút ngắn (thường gặp nhất)

1. Giữ **mở đầu** và **kết thật**; bỏ phần giữa.
2. Điểm cắt ra và điểm cắt vào đều ở **đầu ô nhịp**, tốt nhất đầu câu (bội số 4 ô), và ở **cùng vị trí trong cấu trúc** (ví dụ cuối phiên khúc 1 → đầu điệp khúc cuối).
3. Cắt ngay **trước** tiếng trống đầu ô (vài ms), nối chồng rất ngắn (10-150 ms); nếu có âm ngân dài qua chỗ nối, nối chồng dài hơn (0,5-1 ô).
4. Che chỗ nối bằng: một cú trống/ cymbal sẵn có, một impact, hoặc đặt dưới lời nói.
5. Nghe lại 2 ô trước và sau chỗ nối: hợp âm có nhảy không, giai điệu có bị cắt giữa câu không.

`soundkit.py fit --to 30` làm bước 1-3 tự động (chọn hai ô năng lượng gần nhau); bước 4-5 là của tai người.

### Kéo dài

- **Lặp** một đoạn trọn câu (4/ 8 ô) ít giai điệu; lặp quá 2 lần thì thêm biến đổi (bỏ bớt/ thêm stem).
- Dùng stem: kéo dài phần đệm (trống + bass) dưới lời, đưa giai điệu vào sau.
- Không kéo giãn thời gian (time-stretch) quá ±5-8%: nghe ra méo.

### Kết

- Tốt nhất: **kết thật** của bản nhạc rơi đúng khung cuối/ logo.
- Không có: cắt ở phách 1 của một ô và để đuôi vang tự tắt (thêm vang), hoặc mờ dần 1,5-3 s.
- Tính ngược: đặt kết nhạc ở cuối video trước, rồi lùi về đầu và cắt phần giữa.

### Nhạc có lời hát

- Cắt giữa câu hát là lộ ngay; chỉ nối ở chỗ nghỉ giữa các câu.
- Lời hát tranh chấp với lời nói: dùng bản không lời (instrumental) dưới thoại.

## 4. Dựng hình theo phách

- Chọn nhạc và cắt nhạc **trước**; nhập marker phách vào timeline (`beats --edl` hoặc đặt tay bằng cách gõ phím theo nhạc).
- **Không cắt ở mọi phách** - đều quá thành máy móc. Cắt ở phách 1 của ô cho thay đổi lớn; phách 3 hoặc phách lẻ cho nhấn nhỏ; thỉnh thoảng cắt **lệch** phách có chủ ý.
- Điểm đổi năng lượng của nhạc (vào điệp khúc, drop) ↔ điểm đổi của hình (lộ sản phẩm, đổi địa điểm, tiêu đề).
- Hành động **trong khung** trùng phách (bước chân, đặt ly, quay đầu) mạnh hơn chỗ cắt trùng phách.
- Cắt sớm hơn phách **1-2 khung** thường cảm giác "đúng" hơn cắt chính xác trên phách.
- Montage nhanh: mỗi cảnh 1-2 phách; cảnh cảm xúc: 1-2 ô.

## 5. Bản quyền nhạc và hiệu ứng

**Mặc định: mọi bản nhạc đều có chủ sở hữu.** "Tìm thấy trên mạng", "chỉ dùng vài giây", "có ghi nguồn", "không kiếm tiền" đều **không** phải là được phép.

Một bản nhạc có hai lớp quyền: **tác phẩm** (nhạc và lời - tác giả, nhà xuất bản âm nhạc) và **bản ghi** (bản thu cụ thể - hãng đĩa, nghệ sĩ). Dùng trong video cần quyền với cả hai (thường gọi là quyền đồng bộ hoá và quyền bản ghi gốc).

| Nguồn | Được gì | Lưu ý |
|---|---|---|
| **Thư viện nhạc trả phí** (thuê bao hoặc mua từng bài) | Giấy phép rõ ràng theo gói | Đọc phạm vi: cá nhân/ thương mại, quảng cáo trả tiền, phát sóng, số kênh, thời hạn; video làm trong thời gian thuê bao thường vẫn hợp lệ sau khi dừng - **kiểm điều khoản** |
| **Thư viện miễn phí của nền tảng** (ví dụ thư viện âm thanh của YouTube) | Dùng theo điều kiện từng bài | Có bài yêu cầu ghi nguồn; phạm vi thường gắn với nền tảng đó |
| **Nhạc trong app** (TikTok, Instagram…) | Dùng **trong app đó**, cho video tạo trong app | Tài khoản doanh nghiệp/ quảng cáo thường chỉ được dùng **thư viện nhạc thương mại** riêng; tải video ra đăng nơi khác là ngoài phạm vi |
| **Creative Commons** | Tuỳ loại: BY (ghi nguồn), SA (chia sẻ tương tự), **NC (không thương mại)**, ND (không sửa đổi) | NC loại trừ hầu hết việc dùng cho doanh nghiệp; ND có thể loại trừ việc cắt ghép; ghi nguồn đúng mẫu |
| **Phạm vi công cộng** | Tác phẩm hết thời hạn bảo hộ | **Bản ghi** của tác phẩm đó vẫn có thể được bảo hộ; thời hạn khác nhau theo nước |
| **Đặt sáng tác riêng** | Nhạc đúng ý, quyền theo hợp đồng | Hợp đồng ghi rõ: chuyển nhượng hay cấp phép, phạm vi, thời hạn, độc quyền |
| **Nhạc tạo bằng AI** | Theo điều khoản của công cụ và gói | Quyền thương mại tuỳ gói; tình trạng pháp lý về quyền tác giả với sản phẩm AI **chưa ngã ngũ** và khác nhau theo nước |
| **Nhạc thương mại nổi tiếng** | Phải xin phép chủ quyền - đắt, lâu | Bản cover vẫn cần quyền với **tác phẩm** |

- **"Royalty-free" không có nghĩa là miễn phí**: là trả một lần (hoặc thuê bao), không trả theo lượt dùng.
- **Hệ thống nhận diện nội dung** của nền tảng có thể gắn cờ cả nhạc đã mua giấy phép: giữ giấy phép/ mã cấp phép để khiếu nại; một số thư viện có cơ chế đăng ký kênh để gỡ cờ.
- Hiệu ứng tiếng cũng có giấy phép: thường cho dùng trong tác phẩm, **không** cho phát hành lại dưới dạng thư viện.
- Giọng nói, tiếng người nhận ra được: cần sự đồng ý của người đó.
- Tại Việt Nam, quyền tác giả và quyền liên quan theo Luật Sở hữu trí tuệ; việc cấp phép và thu tiền bản quyền âm nhạc thường qua các tổ chức đại diện tập thể hoặc trực tiếp với chủ sở hữu. Đây là thông tin định hướng, **không phải tư vấn pháp lý** - dự án thương mại lớn nên hỏi người có chuyên môn.

### Lưu hồ sơ cho mỗi dự án

Một bảng trong thư mục dự án:

| Tệp | Tên bài/ hiệu ứng | Tác giả | Nguồn (URL) | Loại giấy phép | Phạm vi được dùng | Ngày tải/ mua | Mã giấy phép/ hoá đơn | Yêu cầu ghi nguồn |
|---|---|---|---|---|---|---|---|---|

Kèm bản PDF/ ảnh chụp giấy phép **tại thời điểm tải** (điều khoản trên web có thể đổi).

### Ghi nguồn (khi giấy phép yêu cầu)

> Nhạc: "Tên bài" - Tên tác giả · Giấy phép: CC BY 4.0 · Nguồn: [đường dẫn]

Đặt trong phần mô tả video hoặc bảng chữ cuối, đúng mẫu mà giấy phép nêu.

## 6. Lỗi thường gặp

- Nhạc quá to dưới lời; hoặc hạ nhạc trễ sau khi lời đã bắt đầu.
- Cắt nhạc giữa ô, mờ dần giữa câu nhạc → cảm giác "đứt".
- Nhạc có giai điệu mạnh/ có lời hát dưới lời nói.
- Một bản nhạc phẳng lặp suốt 3 phút.
- Nhạc "hoành tráng" cho nội dung nhỏ - lệch tông.
- Bắt đầu nhạc đúng khung đầu với âm lượng đầy (giật mình) - cho mờ vào ngắn hoặc bắt đầu ở đầu câu nhạc nhẹ.
- Dùng nhạc xu hướng tải từ app cho video quảng cáo của doanh nghiệp.
