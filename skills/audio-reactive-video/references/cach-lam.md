# Hình theo âm thanh: mẹo và cách làm tay

## Chỉnh cho đẹp

| Thấy | Chỉnh |
|---|---|
| dây rung quá nhẹ hoặc quá mạnh | `--amp 0.02` tới `0.08` |
| dây che chủ thể | `--cy 0.75`, hoặc `--vertical --cx 0.15` |
| vòng phổ chỉ nhảy phần đáy | nhạc thiếu tiếng bổng; đổi đoạn nhạc hoặc dùng `bars` |
| vòng neon đè mặt người | ghi `--spots` ở chỗ trống |
| `lights` đổi ảnh quá nhanh | `--beats 2` |
| đốm màu rơi vào chỗ vốn xám | ghi `--spots` vào vùng nhiều màu nhất |
| vật trong `flash` dính cả nền | thu `--box` sát hơn, hoặc `--cut` |

Màu nhấn lấy từ chính cảnh quay thì lớp hoà vào hình; màu tương phản thì nổi bật nhưng dễ rẻ tiền.

## Làm tay trong CapCut

**Dây đàn**: ảnh trắng làm lớp phủ, mặt nạ gương thu mảnh như sợi tóc, làm mềm nhẹ. Cắt ở chỗ hết ngân, thêm hiệu ứng gợn sóng vào đoạn đầu. Nhân đôi, thay bằng nền đen, dịch xuống một chút làm bóng. Thêm vòng sáng hoà trộn **Làm sáng** ở chỗ gảy. Clip gốc kết bằng bốn dây dọc sát mép trái và một dây ngang, cảnh từ mờ nét dần rồi ngả màu xám lạnh (phần mờ nét, ngả màu này script chưa làm).

**Vòng neon loang màu**: mỗi ảnh dài đúng một phách (clip gốc 14 khung hình). Lớp dưới là ảnh màu, lớp trên là ảnh đó hạ hết bão hoà. Nhãn dán vòng tròn neon đặt ở một chỗ, bóng tím rơi vào tâm đúng phách. Bốn khung hình sau, ảnh màu lên trên với mặt nạ tròn đặt tại vòng, keyframe phóng kín khung trong khoảng tám khung hình; lớp đen dưới mép làm bóng. Ảnh kế đặt vòng ở chỗ khác, bóng bay sang đó.

**Đốm màu**: clip dưới kéo độ bão hoà về thấp nhất và tăng sáng, chồng ảnh gốc lên trên với mặt nạ tròn, làm mềm mép. Đốm thứ hai, thứ ba hiện ở phách sau, đốm cũ giữ nguyên; đốm cuối phóng kín màn hình. Tăng bão hoà ảnh màu.

**Vật cháy sáng**: nhân ảnh thành nhiều lớp, tách mỗi lớp một vật, kéo độ sáng lên hết, cắt mỗi lớp còn ba khung hình rồi rải theo phách. Ảnh nền không làm tối.

Tên nút có thể đổi theo phiên bản CapCut.

## Nguồn ý tưởng

Kênh TikTok @edit.v53, làm lại bằng code, không dùng tư liệu của kênh:

- 7613728119349906706: dây đàn rung.
- 7618844686710492423: ảnh đen trắng, vòng neon, màu loang theo nhịp.
- 7615605423692991752: đốm màu trên ảnh đen trắng.
- 7606599308456037650: vật trong ảnh cháy sáng theo nhạc.

`ring` và `bars` là phần bổ sung, không lấy từ clip nào.
