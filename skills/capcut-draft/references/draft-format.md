# Định dạng dự án CapCut (bản 10.0.0, Windows)

Đọc khi cần sửa `capkit.py` hoặc khi CapCut bản mới không mở được dự án.

## Tệp

Mỗi dự án là một thư mục trong `%LOCALAPPDATA%\CapCut\User Data\Projects\com.lveditor.draft\` (người dùng đổi được; xem `currentCustomDraftPath` trong `User Data\Config\globalSetting`).

- `draft_content.json`: timeline. `draft_meta_info.json`: tên, thời lượng, danh sách tư liệu.
- Chỉ cần hai tệp này; khi mở lần đầu CapCut tự tạo phần còn lại (`Timelines/`, `common_attachment/`...).
- Sau khi CapCut đã mở, `Timelines/<id>/draft_content.json` là bản song song. Sửa một tệp bên ngoài không chắc có tác dụng: tạo dự án mới thay vì sửa.
- `assets/skeleton.json` là khung rút từ dự án thật, đã bỏ mã máy.

## Quy ước

- Thời gian là micro giây; làm tròn về mép khung hình.
- `scale` 1.0 = hình vừa khít trong khung. Lấp khung = max(W/w, H/h) / min(W/w, H/h).
- `transform` tính theo nửa khung: x +1 là mép phải, **y +1 là mép trên**.
- Ảnh là `type: "photo"`, `duration` 10800000000.
- `content` của chữ là một chuỗi JSON lồng; `range` đếm theo UTF-16.
- Một đơn vị cỡ chữ = 6,7 px với Segoe UI (Aeonik Pro: 5,36 px, đo 12/2026) trên khung rộng 1080, tỉ lệ theo **bề ngang** (đã đo ở 1080x1920 và 1920x1080).
- Keyframe nằm ở `common_keyframes` của đoạn. Zoom: `KFTypeScaleX` với `uniform_scale.on = true`. Độ mờ của chữ: `KFTypeGlobalAlpha` (`KFTypeAlpha` không có tác dụng với chữ). Lớp hình: `KFTypePositionX`, `KFTypePositionY` (nửa khung, y dương là lên), `KFTypeRotation`, `KFTypeAlpha`.
- Đã thấy lỗi: đoạn hình chỉ có `KFTypePositionX` + `KFTypeAlpha` (không có `KFTypePositionY`) bị đặt ngược trên dưới; chữ có `KFTypeGlobalAlpha` bị nhấp nháy. Chưa tìm ra nguyên nhân gốc, cùng vị trí mà không mốc thì đúng.
- Sau khi mở, CapCut đổi đường dẫn thành `##_draftpath_placeholder_0E685133-18CE-45ED-8CB8-2904A212EC80_##/media/...` (meta: `./media/...`) và ghi `device_id`, `mac_address`, `hard_disk_id`. `pack` dùng dạng đường dẫn này và xoá các mã.
- Nội suy chỉ dùng `Line`; easing cong được chia thành mốc cách 2 khung hình.
- Lớp hình là các track `video` sau track chính, `render_index` tăng dần.

## Khi bản mới bị hỏng

1. Nhờ người dùng tạo tay một dự án nhỏ có đúng thứ đang hỏng (một ảnh, một chữ, một nhạc), về trang chủ để lưu.
2. `capkit.py verify "<tên>"`. Báo không phải JSON thường nghĩa là tệp đã bị mã hoá: cách này không dùng được, chuyển sang xuất MP4 từng cảnh + SRT để nhập tay.
3. So từng phần với tệp do `capkit.py` tạo, cập nhật `skeleton.json` (xoá `device_id`, `hard_disk_id`, `mac_address` và mọi đường dẫn).
4. Tạo dự án thử và nhìn trong CapCut: hình, chữ có dấu, phụ đề, nhạc.
