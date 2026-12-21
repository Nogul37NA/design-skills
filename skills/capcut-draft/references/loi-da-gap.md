# Lỗi đã gặp khi xuất dự án CapCut (đọc trước khi xuất)

Rút từ một job video phỏng vấn kiểu REJECTED (tháng 12/2026, CapCut 10.0.0 Windows). Video MP4 dựng đúng ngay từ đầu. Mọi vòng sửa (v2 → v5) đều do bản CapCut. Mỗi mục ghi: lỗi, vì sao, cách làm đúng.

## Trước khi dựng

1. **Clip gốc phải nằm trên máy dựng.** Phiên cloud không đọc được tệp của máy người dùng, nên lỗi phát hiện sau không sửa được. Đồ đã in vào clip (dấu, nhịp thu khung) không gỡ ra được. Giữ spec có đường dẫn tuyệt đối tới clip gốc cạnh dự án, để dựng lại được.
2. **Hỏi thứ tự vòng.** Khách xếp theo tên tệp trong thư mục Drive, không theo thứ tự trong spec mẫu. Không đọc được ảnh chụp thì đối chiếu dung lượng tệp.
3. **Nhạc thật có sẵn ở đâu.** Khách có thể đã có nhạc trong một dự án CapCut cũ (`media/*.wav`). Đọc `draft_content.json` của dự án đó để biết đoạn nào đặt ở đâu: nhạc intro ở đầu vòng, nhạc drop ở lúc đóng dấu, âm lượng bao nhiêu.

## Cái gì để trong clip, cái gì để CapCut lo

4. **Chữ nào khách có thể muốn sửa thì làm chữ CapCut, đừng in vào clip.** Lỗi gặp: dấu REJECTED in vào clip nên khách không sửa được. Cách làm đúng: clip chỉ chứa hình bắt buộc phải là điểm ảnh (khung bo góc, zoom, thu khung, viền dấu). Chữ dấu là chữ CapCut, đập xuống bằng keyframe scale.
5. **Nhịp tính một chỗ, dùng chung cho MP4 và CapCut.** Lỗi gặp: chữ bật còn trên khung đã thu nhỏ, vì nhánh CapCut "giữ chữ tới lúc đóng dấu" khi chữ chốt rơi vào từ cuối. Clip mẫu tắt chữ đúng lúc khung bắt đầu thu. Cách làm đúng: lùi lúc thu khung (`pop_hold`) chứ đừng kéo dài chữ. Xem lại clip mẫu trước khi chọn cách "đỡ".

## Giới hạn của CapCut 10 (đã thử)

6. **Chữ luôn nằm trên lớp hình.** `render_index` của lớp hình cao hơn chữ cũng vô ích: timeline vẫn xếp track chữ lên trên. Không che hay làm mờ chữ bằng PNG dải đen được.
7. **Chữ chạy dài:** đừng gộp 14 dòng vào một chữ rồi cho chạy chậm lại. Làm vậy khúc dưới không kịp lên màn hình. Mỗi khối "tiêu đề / nội dung" một chữ, chạy đúng tốc độ mẫu, tắt ở giữa vùng mờ. Muốn mờ dần thật thì phải dựng thành `.mov` trong suốt (lúc đó không sửa chữ trong CapCut được). Hỏi khách ưu tiên cái nào.
8. **Keyframe scale trên chữ cần cả `KFTypeScaleX` lẫn `KFTypeScaleY`** (chữ không có `uniform_scale`). CapCut tự ghi cả hai.
9. **Mốc mờ dần trên chữ** (`KFTypeGlobalAlpha`) và `anim` trên lớp hình vẫn hay lỗi: tránh dùng.
   - **Lớp chuyển cảnh phủ kín (sọc, xé giấy):** vì chữ luôn ở trên, chữ phải tắt đúng lúc lớp đó bắt đầu, không phải lúc nó phủ kín. Kiểm bằng cách so `start + duration` của chữ với `start` của lớp.
   - **Cỡ chữ khác nhau theo font:** cùng số cỡ, Bricolage Grotesque hiện nhỏ hơn font mặc định khoảng 22%. Đã đo và ghi vào `FONT_UNITS`. Font lạ: dựng bản thử, đo bề ngang một dòng trong CapCut, thêm vào bảng rồi mới chỉnh cỡ.

## Chuyển động và màu (12/2026, bộ bốn skill học từ kênh edit.v53)

- **Viền sáng quanh lớp `.mov` trong suốt:** CapCut 10 coi màu trong `.mov` là **đã nhân sẵn alpha** (premultiplied). Xuất màu thẳng thì mép mờ, vệt nhoè, bóng đổ bị cháy sáng; vùng trong suốt hẳn mà còn màu thì hiện trắng. PNG thì ngược lại: màu thẳng. Đo bằng dự án 3 dải trong CapCut thật ngày 20/12/2026. `capkit check` tự cảnh báo, `preview` vẽ đúng như CapCut.
- **Soát bằng computer-use:** chụp nền (`app_screenshot`) luôn thấy khung xem đen vì CapCut vẽ bằng card đồ hoạ. Phải chụp toàn màn hình.
- **Nhiều lớp cùng chuyển động:** dùng `scripts/layerkit.py` (memkit, beatkit, shapekit, puppetkit đều dùng). Mỗi lớp là một `.mov` trong suốt cùng cỡ khung; lớp đứng yên là PNG. Không dùng `anim`.
- **Trích khung ra JPG bị lệch màu:** clip ghi nhãn BT.709 mà trích thẳng ra JPG thì xanh lá sáng hơn khoảng 10%. Thêm `scale=out_color_matrix=bt601:out_range=pc`, hoặc trích ra PNG. Đã sửa trong `capkit preview`.
- **Dung lượng:** ProRes 4444 khoảng 5-10 MB mỗi giây mỗi lớp kín khung. 8 ảnh kiểu tường ảnh là khoảng 120 MB. Báo trước khi giao bằng zip.

## Khi sửa và giao

10. **Đừng sửa dự án đang mở trong CapCut.** CapCut giữ tệp `.locked` và ghi đè `draft_content.json` khi đóng. Dựng bản mới với tên mới (v3, v4...). `build` không bao giờ ghi đè.
11. **Kiểm trong CapCut thật, đừng chỉ chạy `verify`.** `verify` chỉ kiểm tệp và đoạn chồng nhau, không kiểm thứ tự lớp hay chuyển động. Muốn xem bằng computer-use: cửa sổ thuộc `capcut.exe` trong `apps\<phiên bản>\`, không phải `apps\capcut.exe`. Tua thanh thời gian cần full control.
12. **Không gửi font của Windows** (vd. `arialbd.ttf`, bản quyền Microsoft). Đã tự động: `build --copy` trỏ font trong `C:/Windows/Fonts` bằng đường dẫn, không chép vào dự án, và `pack` chấp nhận đường dẫn đó. Máy Mac của khách sẽ thay bằng font mặc định. Font OFL (Shantell Sans, Texturina, Alfa Slab One) thì gửi kèm được. Font dấu (Alfa Slab One) cần có trên máy trước khi dựng.
13. **Clip ngắn hơn vòng thì đứng hình** ở cuối (có vòng đứng 2 giây). Báo khách, hoặc giảm `tail` của vòng đó.
