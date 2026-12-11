# Làm trên CapCut và DaVinci Resolve

Nguyên tắc dựng không đổi theo phần mềm. Tài liệu này chỉ nói **làm ở đâu, bằng nút nào** trong hai phần mềm hay gặp nhất khi đi làm dựng clip ngắn, quảng cáo và video doanh nghiệp.

> Tên menu và phím tắt đổi theo phiên bản và ngôn ngữ giao diện. Ở đây ghi theo giao diện tiếng Anh. Trước khi làm việc lớn, mở bảng phím tắt của bản đang dùng để kiểm: CapCut ở *Settings → Shortcuts*, DaVinci ở *DaVinci Resolve → Keyboard Customization*.

## 1. Chọn phần mềm nào

| Tình huống | Nên dùng | Lý do |
|---|---|---|
| Clip TikTok/ Reels cần giao trong ngày, nhiều chữ động, hiệu ứng theo trend | **CapCut** (bản máy tính) | Thư viện chữ, hiệu ứng, sticker, auto caption tiếng Việt, mẫu có sẵn, xuất dọc nhanh |
| Phỏng vấn nhiều máy, phim doanh nghiệp, quảng cáo cần màu chuẩn | **DaVinci Resolve** | Chỉnh màu bằng node, scope thật, quản lý màu, trộn tiếng ở Fairlight, xuất master |
| Tư liệu log (S-Log, V-Log, D-Log), quay nhiều máy khác hãng | **DaVinci** | Chuyển đổi màu (CST) và khớp màu đúng cách. CapCut không đọc được log đúng |
| Khách cần sửa lặt vặt nhiều vòng, nhanh | CapCut, hoặc DaVinci trang **Cut** | Thao tác ít bước |
| Kết hợp | Dựng và chữ trên CapCut, xuất bản sạch không chữ (master), chỉnh màu ở DaVinci, rồi ghép chữ lại | Chỉ làm khi màu là yêu cầu chính. Mỗi lần chuyển qua lại tốn thời gian |

**Bản miễn phí và bản trả phí.** Một số tính năng chỉ có ở bản trả phí: CapCut Pro (một phần hiệu ứng, xoá nền nâng cao, xuất không watermark tuỳ thời điểm), DaVinci Resolve Studio (Magic Mask, Voice Isolation, Smart Reframe, khử nhiễu, xuất H.265 10-bit bằng GPU, một số hiệu ứng). Kiểm bản trên máy trước khi hứa với khách một tính năng.

**Bản quyền trong CapCut.** Nhạc, hiệu ứng và mẫu trong CapCut có thể chỉ được phép dùng trong phạm vi nhất định, ví dụ không được dùng cho quảng cáo thương mại hoặc khi đăng ngoài TikTok. Video cho thương hiệu thì dùng nhạc có giấy phép thương mại (xem `sound-design`).

## 2. CapCut (bản máy tính)

### Thiết lập dự án
- Đặt tỉ lệ khung trước khi dựng: *Ratio* ở góc khung xem (9:16, 16:9, 1:1, 4:5). Đổi tỉ lệ sau khi dựng xong sẽ làm lệch vị trí chữ.
- Đặt fps của dự án bằng fps nguồn. Nếu quay điện thoại (VFR), chạy `videdit.py probe` trước. VFR nặng thì chuyển sang CFR bằng ffmpeg rồi mới nhập.
- Tư liệu 4K nặng: bật *Proxy* trong *Settings → Performance* để dựng mượt. Khi xuất, phần mềm vẫn dùng bản gốc.

### Cắt ghép
| Việc | Cách làm |
|---|---|
| Cắt tại đầu đọc | `Ctrl+B` (*Split*) |
| Xoá phần bên trái/ phải đầu đọc | `Q` / `W` |
| Xoá đoạn, kéo đoạn sau lên lấp chỗ trống | Chọn đoạn → `Delete`. Bật *Main track magnet* để tự lấp |
| Tách tiếng khỏi hình (để làm J/L-cut) | Chuột phải → *Extract audio*, rồi kéo tiếng lệch trước hoặc sau điểm cắt hình |
| Lớp B-roll phủ lên lời | Kéo B-roll lên track trên track chính. Lời nói vẫn chạy ở track dưới |
| Nhóm đoạn để di chuyển cùng nhau | Chọn nhiều đoạn → `Ctrl+G` |
| Cắt khoảng lặng hoặc lời thừa | *Auto cut*, hoặc dựng theo văn bản: tạo phụ đề xong thì xoá câu trong bảng chữ. **Luôn nghe lại**, vì công cụ cắt cả hơi thở và khoảng dừng có chủ ý. Cách khác: dùng `videdit.py silence` rồi nhập bản đã cắt |
| Đánh dấu phách nhạc | Chọn đoạn nhạc → *Beats* (*Auto generate*), hoặc nhấn `M` theo nhịp khi đang phát. Cắt hình rơi đúng các dấu này |

### Tốc độ
- *Speed → Normal*: đổi tốc độ cả đoạn. Bật *Pitch* nếu muốn giọng không bị méo.
- *Speed → Curve* (speed ramp): dùng mẫu có sẵn (*Montage*, *Hero*, *Bullet*) hoặc tự kéo điểm. Kiểu hay dùng: nhanh, chậm lại ở khoảnh khắc chính, rồi nhanh trở lại.
- Đoạn chậm bị giật: bật *Smooth slow-mo* (nội suy khung). Xem lại các cạnh vật thể vì có thể bị nhoè. Tư liệu quay 50/60 fps làm slow-mo đẹp hơn nhiều.

### Keyframe, phóng to, che jump cut
- Nút hình thoi cạnh *Position/ Scale/ Rotation/ Opacity* để đặt keyframe. Hai keyframe là đủ cho một chuyển động phóng chậm (*punch in* 100% → 110%).
- Che jump cut: đoạn sau phóng 110-120% so với đoạn trước, đổi tâm khung một chút.
- Đường chuyển động mặc định là đều (tuyến tính). Chọn keyframe → *Graphs* để đổi sang *ease*. Chuyển động đều nhìn rất cứng.

### Chuyển cảnh và hiệu ứng
- Tab *Transitions*: kéo vào **giữa hai đoạn**. Đặt độ dài 0,2-0,5 giây cho clip nhanh. Cả video nên dùng **một hoặc hai** kiểu chuyển cảnh.
- Chuyển cảnh kiểu trend (*zoom*, *spin*, *glitch*, *whip*) chỉ hợp với mood năng động hoặc hài. Đừng đưa vào video sang trọng hay doanh nghiệp (xem `mood-recipes.md`).
- Tab *Effects*: hiệu ứng hình (rung, nháy, VHS). Đặt lên track riêng để dễ tắt và dễ chỉnh độ dài.

### Chữ và phụ đề
- *Captions → Auto captions*, chọn ngôn ngữ tiếng Việt. Máy thường sai dấu, tên riêng và số. **Đọc soát từng dòng** (`subtitle-captioning`, `copy-editing-vi`).
- Mỗi dòng 1-2 dòng chữ, đặt trong vùng an toàn (tránh đáy khung 9:16 nơi có tên tài khoản và nút). Xem `social-visual-design`.
- Lưu kiểu chữ thương hiệu bằng *Save preset* để dùng lại ở clip sau.

### Âm thanh
- *Audio → Voice enhance*, *Noise reduction*: dùng mức vừa phải vì mức mạnh làm giọng méo như robot.
- *Loudness normalization* (nếu bản đang dùng có) hoặc tự cân để lời nói đứng trên nhạc. Bản cuối đo lại bằng `videdit.py loudness`, mục tiêu -14 LUFS.
- Hạ nhạc khi có lời: keyframe âm lượng nhạc hạ 10-15 dB tại các đoạn nói. Bản mới có thể có tính năng tự hạ (ducking).
- Hiệu ứng tiếng (whoosh, pop, impact) tự tạo bằng `sound-design` (`soundkit.py sfx all`) để không vướng bản quyền, rồi nhập vào thư viện *Audio → Local*.

### Màu trong CapCut
- *Adjust → Basic*: *Exposure, Contrast, Highlight, Shadow, Temp, Tint, Saturation*. Làm theo thứ tự: phơi sáng → cân trắng → tương phản → bão hoà (xem `color-grading`).
- *Adjust → HSL*: kéo riêng một màu, ví dụ giảm bão hoà màu cam nếu da bị đỏ, hoặc làm xanh lá dịu lại.
- *Adjust → Curves*: chữ S nhẹ để tăng tương phản.
- *Adjust → LUT*: nhập tệp `.cube` tạo bằng `gradekit.py` (cùng một look cho mọi clip của thương hiệu). Đặt cường độ khoảng 60-80%.
- Áp cùng một chỉnh màu cho nhiều đoạn: tạo lớp *Adjustment* phủ lên các đoạn, hoặc copy rồi *Paste attributes*.
- CapCut **không có scope** đáng tin. Kiểm da và độ cháy sáng bằng `gradekit.py analyze` trên tệp xuất, hoặc xuất một khung hình để đo.
- Filter có sẵn dễ làm da bị lệch màu. Nếu dùng filter, giảm cường độ xuống 30-50%.

### Xuất
- *Export*: độ phân giải 1080p (clip dọc 1080x1920), fps bằng nguồn (tối đa 30 cho mạng xã hội là đủ), định dạng MP4 H.264, bitrate *Recommended* hoặc *Higher*.
- Nên xuất thêm một bản không chữ (tắt track chữ) làm master để sửa sau.
- Sau khi xuất: `videdit.py check reels.mp4 --preset vertical`, rồi xem hết tệp trên điện thoại.

## 3. DaVinci Resolve

### Bảy trang và việc của từng trang
| Trang | Làm gì |
|---|---|
| **Media** | Nhập, sắp thư mục (bin), đồng bộ tiếng rời (*Auto Sync Audio*), tạo proxy |
| **Cut** | Dựng nhanh: *Source tape*, *Sync bin* cho nhiều máy, *Smart insert*. Hợp với clip ngắn và giao gấp |
| **Edit** | Dựng đầy đủ: nhiều track, trim chính xác, chữ, keyframe, retime |
| **Fusion** | Đồ hoạ chuyển động theo node: track chữ, xoá vật nhỏ. Dùng khi trang Edit không làm được |
| **Color** | Chỉnh màu bằng node, scope, khớp cảnh, mask |
| **Fairlight** | Trộn tiếng: EQ, nén, hạ nhạc tự động, đo LUFS |
| **Deliver** | Xuất theo preset, hàng đợi xuất nhiều bản |

### Thiết lập dự án (làm trước khi nhập tư liệu)
- *File → Project Settings → Master Settings*: độ phân giải timeline và **fps timeline**. Fps timeline **không đổi được sau khi đã có đoạn trên timeline**, nên chọn đúng ngay từ đầu.
- *Color Management*: chọn *DaVinci YRGB Color Managed*, preset *SDR Rec.709* cho video mạng xã hội. Tư liệu log tự được chuyển đổi nếu metadata đúng. Nếu không đúng: chuột phải đoạn → *Input Color Space*.
- *General Options → Conform Options*: dùng khi nhập EDL từ `videdit.py edl`.
- Máy yếu: *Playback → Proxy Handling* và *Render Cache → Smart*. Tạo *Optimized media* cho tư liệu H.265 hoặc 10-bit.

### Phím tắt trang Edit
| Phím | Việc |
|---|---|
| `A` / `B` | Công cụ chọn / dao cắt |
| `Ctrl+B` (hoặc `Ctrl+\`) | Cắt tại đầu đọc |
| `T` | Chế độ trim (ripple, roll, slip, slide tuỳ vị trí con trỏ) |
| `I` / `O` | Điểm vào / ra |
| `F9` / `F10` / `F12` | Chèn (*Insert*) / ghi đè (*Overwrite*) / đặt lên trên (*Place on top*) |
| `Shift+Backspace` (Windows: `Delete`) | Xoá và kéo đoạn sau lên lấp (ripple delete) |
| `Backspace` | Xoá, giữ chỗ trống |
| `Ctrl+Shift+[` / `]` | Cắt bỏ từ đầu đoạn tới đầu đọc / từ đầu đọc tới cuối đoạn (ripple) |
| `Alt+kéo` tiếng | Kéo riêng tiếng hoặc hình (làm J/L-cut). Hoặc tắt *Linked selection* (`Ctrl+Shift+L`) |
| `Ctrl+R` | Hiện thanh retime để đổi tốc độ, speed ramp |
| `M` | Đặt marker. Bấm 2 lần để ghi chú theo mã giờ của khách |
| `Shift+Z` | Thu timeline vừa màn hình |

*Speed ramp:* `Ctrl+R` → *Retime Curve* → thêm điểm và kéo cong. Đặt *Retime Process: Optical Flow* để đoạn chậm mượt.

*Speed Warp* (chất lượng cao hơn) chỉ có ở bản Studio.

### Trang Color: cây node chuẩn
Dựng một cây node cố định rồi lưu thành mẫu, dùng cho mọi dự án:

```
[01 Chuyển đổi/ CST] → [02 Phơi sáng + cân trắng] → [03 Tương phản] → [04 Bão hoà]
      → [05 Da (qualifier)] → [06 Vùng (window)] → [07 Look/ LUT sáng tạo] → [08 Vignette]
```

- `Alt+S`: thêm node nối tiếp. `Alt+P`: thêm node song song. `Ctrl+D`: tắt hoặc bật node đang chọn. `Shift+D`: so trước/ sau cả bản chỉnh màu.
- Mỗi node làm **một việc**. Đặt tên node (chuột phải → *Node Label*) để người sau đọc được.
- **Scope**: *Workspace → Video Scopes*, chọn *Waveform* / *Parade* / *Vectorscope* (bật *skin tone indicator*). Đọc scope theo `color-grading`.
- Khớp cảnh: *Grab still* (`Ctrl+Alt+G`) cảnh mẫu → mở *Gallery* → chọn cảnh cần khớp → bật *wipe* để so → chỉnh. Hoặc chuột phải cảnh mẫu → *Shot Match to This Clip* làm bước đầu, rồi chỉnh tay.
- Chép màu: chọn cảnh đích, bấm nút giữa chuột lên cảnh nguồn (hoặc `=`). Dùng **Group** (*Pre-clip/ Post-clip*) để một look chung áp cho cả nhóm.
- Look chung cả phim: đặt ở node *Timeline* (chọn *Timeline* trong menu node). LUT từ `gradekit.py` đặt vào *Project Settings → Color Management → Lookup Tables* (bấm *Open LUT Folder*, chép vào, *Update Lists*). Cường độ chỉnh bằng *Key Output Gain* của node.
- Da: node qualifier HSL chọn da → làm mềm, chỉnh sắc độ về đường màu da trên vectorscope. Đổ màu bằng window có *Tracker* bám theo mặt.

### Fairlight: chuỗi xử lý giọng nói
- Bảng mixer: mỗi track có *EQ* và *Dynamics* sẵn. Với lời nói: cắt dưới 80 Hz → nén nhẹ (tỉ lệ 3:1) → *De-Esser* nếu xì.
- *Voice Isolation* (bản Studio) để lọc tạp âm. Dùng mức 50-70%, đừng để tối đa.
- Hạ nhạc khi có lời: trên track nhạc bật *Dynamics → Compressor → Sidechain* nhận từ bus lời nói. Cách đơn giản hơn: keyframe âm lượng.
- *Loudness meter*: đặt *Target* -14 LUFS cho mạng xã hội, đỉnh thật -1 dBTP. Bản cuối đo lại bằng `videdit.py loudness`.

### Deliver
- Preset *YouTube 1080p*, hoặc *Custom*: MP4, H.264, chất lượng *Restrict to* 16-20 Mbps cho 1080p, tiếng AAC 320 kb/s.
- Clip dọc: tạo **timeline riêng** 1080x1920 (chuột phải timeline → *Timeline Settings* → bỏ *Use project settings*), rồi đổi khung từng cảnh. *Smart Reframe* chỉ có ở bản Studio.
- Thêm nhiều bản vào *Render Queue* (dọc, ngang, bản duyệt, master ProRes) rồi xuất một lần.
- **Lệch màu khi xem trên Mac/ QuickTime** (hình nhạt hơn): đó là chuyện gamma của trình phát, không phải lỗi chỉnh màu. Xem cách xử lý trong `color-grading` (*lệch gamma khi xuất*). Đừng chỉnh màu lại để bù.
- Sau khi xuất: chạy `videdit.py check`.

## 4. Đi qua lại giữa phần mềm và script

| Việc | Cách |
|---|---|
| Cắt thô bằng script rồi mở trong DaVinci | `videdit.py silence` hoặc `paper` → `edl cut.json --out cut.edl` → DaVinci *File → Import → Timeline* (chọn EDL, trỏ tới thư mục tư liệu). Kiểm vài điểm cắt sau khi nhập |
| CapCut không đọc EDL | Dùng `videdit.py assemble` dựng sẵn bản thô MP4 rồi nhập vào CapCut |
| LUT dùng chung cho cả hai phần mềm | `gradekit.py lut` tạo `.cube` → CapCut *Adjust → LUT*, DaVinci thư mục LUT |
| Hiệu ứng tiếng, nhạc vừa thời lượng | `soundkit.py sfx`, `soundkit.py fit` → nhập như tệp tiếng bình thường |
| Phụ đề | Xuất SRT từ CapCut/ DaVinci → soát bằng `subtitle-captioning` → nhập lại hoặc đốt chữ |
| Soát trước khi giao | Mọi tệp xuất đều qua `videdit.py check` và `loudness` |
