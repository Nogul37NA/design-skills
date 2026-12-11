# Look, LUT, đường ống màu và giao hàng

## 1. Look: chọn theo câu chuyện

Look là quyết định **cảm xúc**, đặt sau khi hình đã đúng. Bốn thứ tạo nên một look: **tương phản** (cứng/ mềm), **bão hoà** (rực/ trầm), **nhiệt độ tổng** (ấm/ lạnh), **tách tông** (màu vùng tối khác màu vùng sáng).

| Look (`--look`) | Đặc điểm | Hợp | Cẩn thận |
|---|---|---|---|
| `clean-pop` | Tương phản và bão hoà tăng nhẹ, màu trung thực | Sản phẩm, hướng dẫn, thương mại điện tử, doanh nghiệp | Sản phẩm phải đúng màu thật |
| `warm-film` | Ấm, mềm, đen hơi nâng, sáng ngả kem | Gia đình, ẩm thực, cưới, cà phê | Da dễ quá cam; tuyết/ áo trắng thành vàng |
| `teal-orange` | Tối ngả xanh ngọc, sáng ngả cam: da nổi trên nền | Du lịch, hành động, quảng cáo ngoài trời | Phổ biến tới mức sáo; cường độ thấp thôi |
| `cool-clean` | Mát, sạch, bão hoà hơi thấp | Công nghệ, y tế, tài chính | Da tái nếu quá tay |
| `vintage-fade` | Bạc màu, đen nâng rõ, bão hoà thấp | Hoài niệm, thời trang, nhạc | Mất tương phản → chữ trên hình khó đọc |
| `bw-contrast` | Đen trắng, tương phản cao | Chân dung, tài liệu, nhấn cảm xúc | Cần ánh sáng có khối; hình phẳng thành xám xịt |
| `moody-dark` | Tối, trầm, bão hoà thấp | Kể chuyện, chân dung, điện ảnh | Trên điện thoại ngoài trời gần như đen |

Nguyên tắc:
- **Một look cho cả phim** (hoặc một look mỗi không gian/ dòng thời gian nếu câu chuyện cần).
- **Cường độ 50-80%** thường đẹp hơn 100%. Bật/ tắt look để so: nếu tắt đi thấy "thật" hơn hẳn thì đang quá tay.
- Look phục vụ **thương hiệu**: lấy 2-3 màu chủ đạo từ bảng màu thương hiệu làm màu tách tông/ màu nhấn, đừng nhuộm cả hình bằng màu logo.
- **Màu thương hiệu trong hình** (bao bì, logo) phải giữ đúng sau khi áp look - chỉnh riêng vùng nếu look làm lệch.
- Chữ và đồ hoạ đặt **sau** look (không bị nhuộm màu), và kiểm tương phản trên hình đã chỉnh.

### Tự tạo look bằng `grade.json`

Bắt đầu từ look gần nhất (`"look": "warm-film"`), đổi từng tham số, xuất `apply --split --frame` ở 4-5 cảnh khác nhau (sáng, tối, có da, có màu thương hiệu) rồi mới chốt.

| Tham số | Khoảng thường dùng | Ghi chú |
|---|---|---|
| `exposure` | -0,5 … +0,5 stop | Sửa phơi sáng nên làm ở bước sửa, không ở look |
| `temperature`, `tint` | -20 … +20 | Dương = ấm; tint dương = ngả đỏ tím |
| `contrast` | 0,9 … 1,2 | Quanh `pivot` 0,435 (xám trung) |
| `curve` | 0 … 0,5 | Độ cong chữ S |
| `saturation` | 0,8 … 1,15 | 0 = đen trắng |
| `fade` | 0 … 0,08 | Nâng đen |
| `split.amount` | 0,05 … 0,2 | Màu `shadows`/ `highlights` chỉ lấy **sắc**, không đổi độ sáng |
| `lift`/ `gamma`/ `gain` | lift ±0,05; gamma 0,9-1,1; gain 0,9-1,1 | Theo [R, G, B] để nhuộm từng vùng |

## 2. LUT: hai loại, hai việc

| | LUT **kỹ thuật** (chuyển đổi) | LUT **sáng tạo** (look) |
|---|---|---|
| Việc | Đổi không gian màu: S-Log3 → Rec.709, V-Log → Rec.709… | Thêm phong cách |
| Nguồn | **Hãng máy quay** phát hành; đúng từng hồ sơ log | Tự làm (`lut`), mua, phần mềm kèm |
| Thứ tự | **Đầu tiên** | **Cuối cùng** |
| Sai lầm | Dùng LUT log của máy khác; áp hai lần | Áp lên hình chưa sửa; áp lên tư liệu log |

- LUT là **bảng tra cố định**: không biết nội dung, không sửa được phơi sáng sai, không chỉnh vùng. Hình vào khác nhau → kết quả khác nhau.
- Đặt chỉnh sửa (phơi sáng, cân trắng) **trước** LUT look trong chuỗi xử lý; LUT ở cuối.
- `.cube` 33 điểm là đủ cho look; 65 điểm cho chuyển đổi chính xác. LUT kéo quá mạnh trên tư liệu 8 bit gây vệt màu.
- LUT mua/ tải về: xem nó được làm cho đầu vào nào (Rec.709 hay log nào). Áp LUT cho log lên hình Rec.709 → tương phản và bão hoà gắt.

## 3. Đường ống màu

- **Rec.709 "thường"**: hình ra khỏi máy đã xem được; ít dải động, ít chỗ sửa. Hợp việc nhanh.
- **Log** (S-Log, V-Log, C-Log, F-Log, D-Log…): hình bạc, giữ nhiều dải động; **bắt buộc** chuyển đổi trước khi xem. Cần phơi sáng đúng theo hướng dẫn của hãng (nhiều hồ sơ log cần phơi dư).
- **RAW**: cân trắng và ISO quyết định ở hậu kỳ; tệp nặng.
- **8 bit và 10 bit**: 8 bit có 256 mức mỗi kênh - kéo mạnh là vệt màu. Quay log thì nên 10 bit.
- **HDR** (HLG, PQ/ HDR10, Dolby Vision): điện thoại đời mới hay quay HDR mặc định; đưa vào dự án SDR mà không tone-map thì bạc hoặc gắt. Giao HDR là một đường ống riêng (màn hình HDR, metadata) - ngoài phạm vi skill này; với video mạng xã hội thông thường, **quay hoặc chuyển về SDR Rec.709**.
- **Quản lý màu trong phần mềm** (ví dụ chế độ color managed của DaVinci Resolve, ACES): khai báo không gian màu **vào** cho từng nguồn và không gian **ra**; phần mềm tự chuyển đổi, thay cho LUT kỹ thuật thủ công. Nhiều loại máy trong một dự án thì nên dùng.

## 4. Màn hình và phòng

- Màn hình **cân chỉnh** (thiết bị đo + phần mềm) theo Rec.709/ sRGB, điểm trắng D65, gamma 2.4 (phòng tối) hoặc 2.2 (phòng sáng/ web), độ sáng khoảng 100-120 nit cho SDR.
- Tắt chế độ "sống động", True Tone/ Night Shift, tự chỉnh sáng, HDR tự động khi chỉnh màu.
- Phòng: ánh sáng **ổn định**, trung tính, không chiếu thẳng vào màn hình; tường sau màn hình trung tính. Không chỉnh màu cạnh cửa sổ nắng thay đổi.
- Không có màn hình chuẩn: dựa **scope** cho phần sửa, và kiểm kết quả trên 2-3 thiết bị phổ biến (điện thoại iOS, điện thoại Android, laptop). Phần lớn người xem dùng điện thoại, độ sáng cao, ngoài trời.
- **Nghỉ mắt**: cứ 20-30 phút nhìn ra chỗ khác; xem lại bản chỉnh vào hôm sau trước khi giao.

## 5. Xuất và lệch màu

- SDR: gắn nhãn **BT.709** cho primaries, transfer, matrix (lệnh `export` của `video-editing` làm sẵn). Tệp không nhãn → mỗi trình phát đoán một kiểu.
- **Lệch gamma** kinh điển: xuất từ phần mềm dựng trên macOS, xem bằng QuickTime/ Safari thấy **nhạt hơn**; trên Chrome/ VLC/ Windows thấy đậm hơn. Cách sống chung: chọn **nền tảng đích** làm chuẩn (YouTube trên Chrome và điện thoại), xuất thử một đoạn 10 giây có da và vùng tối, tải lên ở chế độ riêng tư, so rồi mới xuất cả phim.
- **Dải mức** (levels): video dùng dải giới hạn 16-235; ảnh và đồ hoạ dùng dải đầy 0-255. Nhầm dải → đen thành xám hoặc bệt. Để phần mềm tự xử lý, đừng ép tay nếu không chắc.
- Nền tảng **nén lại**: vùng tối chuyển sắc mịn và màu đỏ bão hoà bị hỏng trước tiên. Thêm chút hạt mịn giúp giấu vệt màu; tránh nền tối trơn rộng.
- **Phát sóng**: có giới hạn mức sáng và bão hoà hợp lệ theo đặc tả của đài - dùng bộ lọc "broadcast safe" và đo theo đặc tả, không tự suy.
- **Ảnh tĩnh**: xuất **sRGB** có nhúng hồ sơ màu cho web; in ấn theo `print-production` (CMYK, hồ sơ nhà in).

## 6. Bàn giao

- Tệp đã chỉnh màu + **LUT/ preset** của look (`.cube`) + `grade.json` + ảnh so sánh trước - sau ở 3-5 cảnh.
- Ghi chú: không gian màu nguồn và đích, look và cường độ, cảnh nào chỉnh riêng, màn hình đã dùng để duyệt.
- Dự án nhiều tập/ nhiều video: lưu look thành **bộ chuẩn** (một LUT + quy tắc da, màu thương hiệu) để các video sau khớp nhau.
