---
name: capcut-draft
description: Tạo sẵn dự án CapCut máy tính (Windows) từ kịch bản và tư liệu - ghép cảnh ảnh/ clip, cắt đoạn, zoom ảnh, chữ và tiêu đề tiếng Việt, phụ đề từ SRT, nhạc và lời đọc - để người dùng mở bằng CapCut, tinh chỉnh rồi xuất. Dùng cho video dọc 9:16 và ngang 16:9, làm hàng loạt nhiều video từ một mẫu, kiểm dự án thiếu tệp, đóng gói dự án gửi khách sửa tiếp (zip, Space). Có script capkit.py (list, check, preview, build, verify, pack). Use when asked for "CapCut, dự án CapCut, draft CapCut, dựng bằng CapCut, đưa vào CapCut, mở bằng CapCut, phụ đề vào CapCut, làm hàng loạt video CapCut, nén dự án CapCut, gửi project CapCut cho khách, CapCut Space, CapCut project, CapCut draft".
---

# Dự án CapCut

Claude lo phần lặp lại (ghép cảnh, chữ, phụ đề, nhạc) bằng cách ghi một **dự án CapCut mới**; người dùng mở ra, chỉnh theo cảm nhận, thêm hiệu ứng trong kho CapCut và bấm xuất. Không điều khiển chuột trong CapCut khi ghi tệp làm được.

Liên quan: `short-form-video` (hook, kịch bản, nhịp), `video-storyboard` (shot list), `subtitle-captioning` (viết và ngắt phụ đề, tạo SRT), `video-editing` (cắt khoảng lặng), `sound-design` (nhạc, hiệu ứng tiếng), `video-effects` (đoạn hiệu ứng dựng sẵn để làm cảnh).

## Quy trình

1. **Chốt**: một ý của video, khung (dọc/ ngang), thời lượng, tư liệu có sẵn. Kịch bản theo `short-form-video`.
2. **Xem tư liệu** trước khi chọn đoạn: `ffprobe` để biết thời lượng, trích vài khung hình để nhìn nội dung.
3. **Viết `spec.json`** trong thư mục làm việc của người dùng, theo `assets/spec.example.json`. Phụ đề để ở tệp `.srt` riêng.
4. **Soát**: `python scripts/capkit.py check spec.json`. Sửa hết LỖI; đọc từng cảnh báo. Rồi **xem thử**: `python scripts/capkit.py preview spec.json --out xem-thu.jpg` và mở ảnh ra nhìn (chữ đè, chữ che mặt, xuống dòng xấu) trước khi tạo. Có lớp chuyển động thì dựng thêm **video nháp có tiếng**: `preview spec.json --video nhap.mp4` (chạy nền; 18 giây với ~50 lớp mất khoảng 3 phút) và gửi người dùng xem.
5. **Tạo**: `python scripts/capkit.py build spec.json`. Script tự kiểm lại dự án sau khi ghi.
6. **Giao**: bảo người dùng về trang chủ CapCut, dự án mới hiện ở mục Projects (không cần khởi động lại). Nêu rõ việc còn lại phải làm tay.
7. **Sửa theo góp ý**: sửa `spec.json`, đổi `name` (thêm v2, v3) và tạo bản mới. Không ghi đè bản người dùng có thể đã chỉnh.

**Cổng soát** (`../video-editing/references/cong-soat.md`): có `job.md` thì `build` dừng khi đầu vào chưa đủ, và `pack` cần `--duyet BAN.mp4` đã qua người soát độc lập, người dùng đã nghe. Làm cho khách mà chưa có `job.md` thì tạo bằng `soat.py moi` trước.

## Giao dự án cho khách sửa tiếp

Hỏi trước khi dựng: khách chỉ cần **video MP4**, hay cần **dự án sửa được**? Cần dự án thì ba thứ phải để mở:

- **Chữ là chữ CapCut** (`texts`), không phải hình hay clip. Hộp, thẻ, dấu tích nền để lớp riêng. Nói trước: hộp không tự giãn theo chữ.
- **Cảnh để màu gốc.** Đừng nướng màu vào clip: khách không gỡ ra được. Cần màu đẹp để duyệt thì làm ở bản MP4 và gửi ảnh so hai màu.
- **Cảnh, giọng, tiếng động** là các đoạn riêng trên timeline.

Cách giao:

1. `build spec.json --copy`: tư liệu và font (`media/fonts`) nằm trong dự án.
2. Mở trong CapCut **xem ít nhất ba mốc có hộp và chữ** rồi mới gửi. `preview` và `verify` đạt vẫn có thể sai trong CapCut.
3. Gửi một trong hai: **Space** (Spaces → Upload → Upload project; khách phải được mời vào Space) hoặc **zip**: `pack "Tên dự án"`. Không nén tay cả thư mục: CapCut ghi mã máy vào dự án sau khi mở.
4. Gửi kèm tệp font, dặn khách cài trước khi mở. Giải thích "dự án CapCut là một thư mục, không phải một tệp".
5. Nói rõ khách dùng bản nào, bỏ bản nào.

## Quy tắc an toàn

- **Không sửa, không xoá dự án có sẵn** của người dùng. Script chỉ tạo mới và dừng khi trùng tên.
- **Không tự sửa `root_meta_info.json`**: CapCut tự quét thư mục và tự ghi tệp này.
- Mặc định dự án **trỏ tới tệp gốc**; dời hay xoá tư liệu là mất hình. Tư liệu nằm ở thư mục tạm hoặc ổ rời thì dùng `--copy`.
- Không chép `device_id`, `mac_address` trong tệp dự án của người dùng sang nơi khác.
- "Kiểm đạt" chỉ nghĩa là tệp đúng cấu trúc. Chỉ nói "mở được" khi đã thấy trong CapCut.

## Không chiếm màn hình

Tạo, soát và sửa dự án đều chạy nền bằng `capkit.py`; người dùng vẫn làm việc khác bình thường.

- **Không xin điều khiển toàn màn hình** (`request_full_control`) để mở hay kiểm dự án: lúc đó người dùng không dùng được máy.
- Cần soát kết quả thật: nhờ người dùng **xuất video** (720p là đủ) rồi đọc tệp MP4: trích khung hình theo từng cảnh, đo âm lượng. Đây là cách duy nhất chạy nền mà thấy đủ hình và tiếng.
- Chụp cửa sổ bằng `app_screenshot` chỉ thấy **timeline và tên dự án**; khung xem trước ra màu đen khi CapCut nằm nền. Dùng để biết dự án nào đang mở và các track có đủ không. Cửa sổ không được thu nhỏ; xin quyền cho `CapCut.exe` trong thư mục phiên bản (`Apps\<phiên bản>\`), không phải tệp khởi động ở `Apps\`.
- Được cho điều khiển màn hình để tải lên Space: xem danh sách tải trước khi bấm Upload (người dùng có thể vừa tự bấm), trả màn hình ngay khi lượt tải chạy, rồi xem tiến độ bằng `app_screenshot`. Lần sau phải xin lại.
- Nút bấm của CapCut không nhận bấm nền. Việc nào buộc phải bấm thì để người dùng làm; chỉ điều khiển khi họ yêu cầu rõ, và báo trước là máy sẽ bị chiếm trong lúc đó.

## Viết spec

Thời gian tính bằng giây, đường dẫn tính từ vị trí của `spec.json`. Khoá viết sai sẽ bị báo lỗi.

| Phần | Khoá |
|---|---|
| chung | `name`, `size` ([1080,1920]), `fps` (30), `font` (đường dẫn .ttf/.otf), `text_style`, `caption_style`, `captions` (tệp .srt), `copy_media`, `font_unit` (px mỗi đơn vị cỡ chữ) |
| `scenes[]` (nối tiếp nhau) | `src`, `duration`, `in` (điểm bắt đầu trong clip), `fit` (`cover` lấp khung/ `contain` vừa khung), `zoom` ([1.0, 1.1]), `volume`, `text` |
| `texts[]` (đặt tự do) | `text`, `start`, `duration`, `x`, `y` (0-1, gốc ở góc trên trái), `size`, `color`, `stroke` (hoặc null), `stroke_width`, `bg`, `bg_alpha`, `align`, `width`, `fade`, `font`, `highlight` (màu cho phần đặt trong `*...*`), `scale`, `rotation`, `alpha`, `anim` |
| `overlays[]` (lớp hình đè lên cảnh; viết sau nằm trên) | `src` (PNG trong suốt, ảnh, clip), `start`, `duration`, `in`, `x`, `y` (0-1), `scale` (1 = vừa khít khung), `rotation` (độ, dương là thuận kim đồng hồ), `alpha`, `anim`, `volume`, `layer` |
| `audio[]` | `src`, `start`, `duration`, `in`, `volume`, `fade_in`, `fade_out` |

- **Cỡ chữ** tính theo bề ngang khung. Khung dọc: tiêu đề 16-20, chữ thường 12, phụ đề 10. Khung ngang: khoảng một nửa.
- **Cỡ chữ mỗi font một khác**: một đơn vị là 6,7px với Segoe UI nhưng 5,36px với Aeonik Pro (ở khung rộng 1080). Font mới: làm một dự án ngắn, chụp trong CapCut, chia bề rộng đo được cho bề rộng Pillow tính ra, rồi ghi vào `FONT_UNITS` trong `capkit.py`. Không đo thì chữ lệch tới 20%.
- **Chữ tự ngắt dòng trước** theo bề rộng đo từ font, vì CapCut có thể cắt giữa một tiếng. Muốn ngắt theo nghĩa thì đặt `\n`.
- **Vùng an toàn dọc**: `y` trong 0.10-0.80; phụ đề khoảng 0.72.
- Font mặc định là Segoe UI Bold của Windows, đủ dấu tiếng Việt. Dùng font khác thì kiểm bằng `typography-lettering`.
- Có lời đọc: nhạc `volume` 0.1-0.2, tiếng gốc của clip minh hoạ đặt 0.
- Ảnh tĩnh: zoom nhẹ 1.0 -> 1.08, đổi chiều giữa các cảnh.

## Chuyển động

**Đã thấy lỗi trong CapCut 10.0.0 (12/2026), `preview` không báo:**

- Lớp hình có `anim` chỉ trượt ngang kèm mờ dần: CapCut đặt ngược trên dưới (thẻ tên lên đầu khung).
- Chữ có `fade` hoặc mốc `alpha`: nhấp nháy.

Cách đã chạy đúng: **dựng sẵn chuyển động vào clip `.mov` ProRes 4444 nền trong suốt** rồi đặt làm lớp không `anim`; chữ CapCut đứng yên, hiện sau khi hộp đáp 0,1-0,4 giây và tắt cùng lúc. Màu trong `.mov` phải **nhân sẵn alpha** (premultiplied), không thì mép mờ bị viền sáng trong CapCut; `check` cảnh báo và in lệnh sửa. Các mẫu `anim` dưới đây chỉ dùng khi đã thử trong CapCut. `scripts/layerkit.py` lo sẵn việc dựng từng lớp thành clip và ghi spec; bốn skill `photo-memory-video`, `beat-sync-editing`, `shape-motion-graphics`, `photo-puppet-animation` đều chạy trên nó.

Chỉ zoom ảnh và cắt thẳng thì video trông sơ sài. Video giới thiệu, quảng cáo nên có lớp và chuyển động.

`anim` là danh sách mốc `[giây tính từ đầu đoạn, {thuộc tính: giá trị}, easing]`, hoặc tên mẫu `"pop"`, `"up"`. Thuộc tính: `x`, `y`, `scale`, `rotation`, `alpha` (giá trị tuyệt đối). Easing: `linear`, `in`, `out`, `inout`, `back` (vượt quá rồi về).

```json
{"src": "de.png", "start": 2.3, "duration": 2.7,
 "anim": [[0, {"y": 1.35}], [0.4, {"y": 0.6}, "back"], [2.5, {"x": 0.5}], [2.7, {"x": -0.45}, "in"]]}
```

- **Tách lớp từ nguồn** (SVG, HTML, PSD) thay vì cắt từ ảnh phẳng. Xuất mọi lớp **cùng một khung**: dùng chung mốc là khớp nhau.
- **Chiều sâu**: chủ thể phóng hơn nền một chút và đi trễ 0,04-0,1 giây.
- **Máy quay**: bắt đầu từ chi tiết rồi kéo lùi ra cả vật (`inout`, 0,5 giây). Đổi hướng, đổi chiều nghiêng giữa các cảnh.
- **Chuyển cảnh đẩy**: lớp cũ bay ra và lớp mới bay vào trong cùng 0,2 giây, đáp đúng phách.
- **Theo phách**: 120 BPM thì một phách là 0,5 giây; đặt cú đáp, chữ bật và tiếng `pop`/ `whoosh` (`sound-design`) đúng phách.
- **Chữ**: bật từng ý, tô màu một từ khoá. Khung hình đầu tiên phải có chữ sẵn, không để mờ từ 0.
- **Giữ ít track**: trên khoảng 10 lớp thì đặt `layer` (số lớn nằm trên) cho mọi lớp và dùng lại track cho các cảnh luân phiên. Không đặt thì script tự xếp, dễ ra hàng chục track khó chỉnh.
- Nhiều lớp thì sinh `spec.json` bằng một script Python nhỏ, đặt cạnh tư liệu để còn sửa.

## Làm việc theo góp ý

- Sửa đúng chỗ được góp ý, giữ nguyên phần đang tốt.
- Trước khi dựng từ một thư mục tư liệu lạ: báo ảnh trùng, ảnh mờ, ảnh lạc đề và cảnh còn thiếu; không xoá tệp gốc.
- Có lời đọc thì lời đọc là trục chính: xử lý lời đọc xong mới tính mốc hình và phụ đề.

## Làm hàng loạt

Viết một `spec.json` chuẩn, cho người dùng duyệt **một** video trong CapCut, rồi mới sinh các spec còn lại từ bảng dữ liệu (mỗi dòng một `name`, tư liệu, chữ).

## Giới hạn

- Hiệu ứng, chuyển cảnh, bộ lọc, template, nhạc và giọng đọc trong **kho CapCut**: thêm bằng tay.
- **Xuất video**: người dùng bấm trong CapCut.
- CapCut không công bố định dạng tệp. Đã thấy chạy đúng trên **bản 10.0.0, Windows**: cảnh, zoom, chữ, nền chữ, phụ đề, `overlays` không `anim` (PNG và .mov trong suốt), font trong `media/fonts`, tải dự án lên Space. **Đã thấy lỗi**: `anim` trên lớp hình, mốc mờ dần trên chữ, lớp hình không bao giờ nằm trên chữ (không che chữ được). **Đọc `references/loi-da-gap.md` trước khi xuất** (các lỗi thật đã gặp và cách tránh). **Chưa xác nhận**: `highlight`, mở tệp `pack` trên máy khác; khi có kết quả thì sửa dòng này. Sau khi CapCut cập nhật, tạo một dự án ngắn và mở thử trước khi làm nhiều. Cách xử lý khi hỏng: `references/draft-format.md`.
