# Quy trình retouch: từ đọc ảnh đến lớp cuối cùng

## 1. Đọc ảnh trước khi chạm vào

Thu nhỏ ảnh còn cỡ con tem và hỏi:

- **Chủ thể** là gì? Mắt người xem dừng ở đâu trước - có đúng chỗ đó không?
- Cái gì **sáng nhất**, **bão hoà nhất**, **nét nhất**, **tương phản nhất**? Bốn thứ đó hút mắt. Nếu chúng không nằm trên chủ thể: đó là việc cần làm.
- Liệt kê 3-5 thứ gây phân tâm, xếp theo mức độ. Làm hết danh sách thì **dừng**.
- Lật ngang ảnh: lỗi bố cục và chỗ lệch hiện ra.

## 2. Đọc histogram và đường cong

| Dấu hiệu | Nghĩa | Xử lý |
|---|---|---|
| Dồn sát trái, phải trống | Thiếu sáng | Tăng phơi sáng; nhiễu vùng tối sẽ lộ |
| Dựng tường ở mép phải | Cháy sáng | Kéo highlights/ whites; RAW cứu được ~1-2 stop, JPEG gần như không |
| Dựng tường ở mép trái | Bệt tối | Nâng shadows/ blacks |
| Co cụm ở giữa | Tương phản thấp (sương, ngược sáng) | Đặt điểm đen và trắng |
| Một kênh màu cháy riêng (thường đỏ ở da, hoa) | Mất chi tiết màu | Giảm bão hoà/ độ sáng màu đó |

**Đường cong**: điểm giữa kéo lên = sáng vùng trung; hình chữ S = thêm tương phản; nâng điểm đáy = đen "phim" (mờ); chỉnh riêng kênh R/G/B = sửa ám màu theo vùng sáng. Tương phản bằng đường cong làm tăng bão hoà - đặt lớp ở chế độ **Luminosity** nếu chỉ muốn đổi sáng tối.

## 3. Cân trắng và màu

- Có thẻ xám/ vật trắng trong ảnh: lấy mẫu ở đó (`fix --wb-point`). Không có: lấy **lòng trắng mắt, răng, áo trắng, tường trắng** - rồi nhìn da để chỉnh nốt.
- "Đúng" kỹ thuật chưa chắc "đúng" cảm xúc: hoàng hôn, đèn vàng quán cà phê nên giữ ấm - chỉ khử phần làm da bẩn.
- Ánh sáng hỗn hợp (cửa sổ + đèn vàng): cân theo nguồn chiếu **vào mặt**, sửa vùng còn lại bằng mặt nạ.
- **HSL**: chỉnh từng dải màu. Thường gặp: cam (da) giảm bão hoà nhẹ, tăng sáng nhẹ; xanh lá giảm bão hoà và ngả vàng cho bớt "neon"; xanh trời giảm sáng cho trời sâu.
- **Vibrance** trước, **saturation** sau: vibrance nương màu da và màu đã đậm.

### Màu da

| Kiểm | Giá trị tham khảo |
|---|---|
| Quan hệ kênh | R > G > B, luôn luôn |
| Da sáng đến trung bình (phần lớn người Việt), đọc RGB vùng da sáng vừa | R cao hơn G khoảng 20-45, G cao hơn B khoảng 15-35 (thang 255) |
| CMYK (kiểm khi in) | Y nhỉnh hơn hoặc xấp xỉ M; C bằng 1/4-1/3 M; da ngăm C cao hơn và có K |
| Vectorscope | Điểm da nằm quanh **đường màu da** (giữa đỏ và vàng) |
| Vùng sáng nhất trên da | Không vượt ~245; vẫn còn chi tiết |

- Da **đỏ/ cam**: giảm bão hoà dải đỏ - cam, hoặc đẩy hue cam sang vàng một chút.
- Da **vàng/ xanh**: thêm magenta (tint) hoặc đẩy hue vàng về cam.
- Da **xám, chết**: thiếu bão hoà hoặc cân trắng lạnh; thêm ấm vào vùng trung.
- Da **lốm đốm đỏ**: dùng HSL thu hẹp dải đỏ về cam (đều màu) thay vì làm mịn.
- Không "trắng hoá" da khác với người thật trừ khi được yêu cầu rõ; mặc định giữ tông da.

Các con số trên là điểm xuất phát, không phải chuẩn: so với **ảnh tham chiếu** và người thật.

## 4. Chỉnh cục bộ - dẫn mắt

- Sáng hơn, ấm hơn, nét hơn, tương phản hơn = **tiến lại gần**. Ngược lại = lùi ra.
- Mặt sáng hơn nền 1/3-2/3 stop; tối nhẹ bốn góc (vignette) vừa đủ không ai nhận ra.
- Mặt nạ mềm, chuyển dần; bật/ tắt lớp để kiểm - thấy "quầng" là quá tay.

## 5. Dọn (heal, clone)

- Lớp trống riêng, công cụ đặt **lấy mẫu lớp hiện tại và bên dưới**.
- **Spot Healing/ Healing Brush**: mụn, bụi, sợi tóc trên da - nơi kết cấu đều. **Clone Stamp**: sát cạnh (viền hàm, mép áo), nơi heal bị lem. **Content-Aware/ Generative Fill**: vật lớn, nền phức tạp - luôn kiểm ở 100% chỗ nối và kết cấu lặp.
- Cọ nhỏ vừa hơn vết; mẫu lấy **gần và cùng hướng sáng**; đổi điểm lấy mẫu liên tục để tránh hoa văn lặp.
- Thứ tự dọn chân dung: mụn và vết tạm thời → tóc bay ngang mặt → lông tơ, da khô môi → bụi quần áo → vật gây phân tâm ở nền.

## 6. Tách tần số (frequency separation)

Tách ảnh thành **lớp thấp** (màu, chuyển sáng tối) và **lớp cao** (kết cấu). Sửa loang màu trên lớp thấp mà không mất lỗ chân lông; sửa vết trên lớp cao mà không đổi màu.

**Dựng** (hoặc `retouchkit.py freqsep` cho sẵn hai lớp):

1. Nhân đôi nền hai lần: `Thấp`, `Cao`.
2. `Thấp`: Gaussian Blur, bán kính vừa đủ để kết cấu da biến mất (4-10 px với ảnh ~24 MP; mặt chiếm ít khung thì nhỏ hơn).
3. `Cao`: Apply Image từ `Thấp` - 8 bit: Subtract, Scale 2, Offset 128; 16 bit: Add, Invert, Scale 2, Offset 0. Chế độ hoà trộn **Linear Light**.
4. Tắt/ bật nhóm: ảnh phải **y hệt** gốc.

**Dùng**:

- Lớp thấp: chọn vùng bằng Lasso mềm (feather 15-30 px) → Gaussian Blur nhẹ, hoặc Mixer Brush/ cọ mềm độ mờ 10-20% để đều loang màu, quầng thâm, bóng dầu. **Không** quét qua đường viền (mũi, môi, hàm).
- Lớp cao: Clone Stamp (cứng vừa, 100%, lấy mẫu **Current Layer**) để thay kết cấu xấu bằng kết cấu tốt gần đó.

**Sai lầm**: bán kính quá lớn (mất khối mặt, da như sáp); blur lớp thấp tràn qua cạnh (viền bẩn); dùng cho mọi ảnh - ảnh tiêu chuẩn chỉ cần heal + dodge & burn nhẹ.

## 7. Dodge & burn

Làm sáng (dodge) chỗ tối, làm tối (burn) chỗ sáng ở cấp độ nhỏ để **đều da mà không mất kết cấu**; ở cấp độ lớn để **tạo khối**.

- **Lớp**: hai lớp Curves (một kéo sáng, một kéo tối) với mặt nạ đen, vẽ trắng lên mặt nạ; hoặc một lớp xám 50% chế độ Soft Light.
- **Cọ**: mềm, **flow 1-4%**, vẽ nhiều lượt. Thấy nét cọ là flow quá cao.
- **Lớp kiểm**: nhóm trên cùng gồm Black & White + Curves tăng tương phản để lộ loang sáng tối; tắt khi xong.
- **Vi mô** (zoom 100-200%): đốm tối, lỗ chân lông to, nếp nhỏ. **Vĩ mô** (zoom ra): sống mũi, gò má, trán, viền hàm, cầu vai - theo hướng sáng có sẵn, không vẽ ngược nguồn sáng.
- Dodge & burn làm lệch bão hoà (vùng làm tối đậm màu lên): thêm lớp Hue/Saturation cắt theo lớp burn để giảm.

## 8. Mắt, răng, môi, tóc

| Vùng | Làm | Đừng |
|---|---|---|
| Mắt | Làm sáng mống mắt nhẹ ở phía đối diện đốm sáng, tăng tương phản mống mắt, dọn mạch máu đỏ một phần | Lòng trắng trắng tinh (lòng trắng thật có xám và bóng mi); đốm sáng giả |
| Quầng mắt | Giảm 40-60% trên lớp thấp, giữ nếp mí dưới | Xoá phẳng - mất cấu trúc mắt |
| Răng | Hue/Saturation dải vàng: giảm bão hoà 30-50%, tăng sáng nhẹ, mặt nạ | Trắng xanh phát sáng |
| Môi | Dọn da khô, đều màu, giữ vân môi | Viền quá sắc |
| Tóc | Dọn sợi bay cắt ngang mặt và viền đầu; lấp khe hở bằng clone theo hướng tóc | Viền tóc mịn như cắt giấy |
| Lông mày, mi | Lấp chỗ thưa nhẹ bằng cọ 1-2 px theo hướng mọc | Vẽ lại hoàn toàn |

## 9. Liquify và hình thể

- Hợp lệ: sửa méo do ống kính góc rộng, nếp vải phồng, tóc xẹp, tư thế tạm thời (vai lệch, cằm đôi do cúi).
- **Hỏi trước** mọi thay đổi kích thước cơ thể, khuôn mặt. Mặc định: không.
- Cọ **lớn hơn vùng sửa**, áp lực thấp, đẩy ít; bật lưới (mesh) để thấy nền có bị cong. Đường thẳng phía sau (cửa, đường chân trời) bị uốn là dấu hiệu lộ nhất.
- Một số thị trường yêu cầu **ghi nhãn** ảnh quảng cáo đã chỉnh hình thể; ảnh báo chí và tư liệu không được chỉnh hình thể.

## 10. Khử nhiễu và làm nét

- **Khử nhiễu trước, làm nét sau.** Khử nhiễu màu (chroma) mạnh tay được; nhiễu sáng (luminance) khử vừa phải - hạt mịn dễ chịu hơn da nhựa.
- Làm nét ba tầng: **bù mềm khi chụp** (nhẹ, trên RAW) → **sáng tạo** (cục bộ: mắt, mi, trang sức, chữ trên sản phẩm) → **theo đầu ra** (sau khi đổi cỡ, cuối cùng).
- Unsharp Mask tham khảo: web 60-100% / 0,3-0,6 px; in giấy bóng 100-150% / 0,8-1,2 px; giấy mờ, canvas mạnh hơn. Xem ở **100%** (web) hoặc 50% (in).
- Dùng mặt nạ cạnh/ ngưỡng (masking, threshold) để không làm nét da và trời.
- Viền sáng quanh cạnh tương phản = quá tay (`check` mã S01).

## 11. Tổ chức lớp (từ dưới lên)

```
Nền (khoá, không sửa)
Dọn (heal/ clone)
Tách tần số: Thấp / Cao
Dodge & Burn: vi mô / vĩ mô
Liquify (smart object)
Màu: cân trắng cục bộ, HSL, tông da
Tương phản, look
Làm nét theo đầu ra (chỉ ở bản xuất)
[Lớp kiểm - tắt khi xuất]
```

Tệp làm việc PSD/ TIFF có lớp, 16 bit khi còn chỉnh tông; bản giao làm phẳng từ tệp làm việc, không lưu đè.

## 12. Tự kiểm trước khi gửi

- [ ] Bật/ tắt từng nhóm lớp: mỗi nhóm có làm ảnh tốt hơn không?
- [ ] Xem 100%: chỗ nối clone, kết cấu lặp, viền mặt nạ, quầng sáng
- [ ] Xem cỡ thật người dùng sẽ thấy (điện thoại, bản in thử)
- [ ] Da còn lỗ chân lông; mắt, răng không phát sáng; đường thẳng nền không cong
- [ ] Màu da khớp ảnh tham chiếu và các ảnh khác trong bộ
- [ ] `check goc sau` không còn LỖI; cảnh báo đã xem từng cái
- [ ] Nghỉ mắt rồi xem lại; so cạnh ảnh gốc (`compare`)
