---
name: sound-design
description: "Âm thanh và nhạc cho video: nhạc nền, hiệu ứng tiếng (whoosh, pop, riser, impact), cắt/ kéo nhạc vừa thời lượng, dò nhịp và dựng theo phách, bảng cue, hạ nhạc dưới lời (ducking), LUFS, stem, nhạc không bản quyền. Luôn dùng khi thêm nhạc, hiệu ứng âm thanh, sound design cho video, hoặc khi lời bị chìm dưới nhạc nền trong một video có sẵn."
---

# Thiết kế âm thanh và nhạc cho video

Người xem tha thứ cho hình xấu nhanh hơn nhiều so với tiếng tệ. Âm thanh làm ba việc mà hình không làm được: nói cho người xem **cảm thấy gì** (nhạc), làm cho thứ trên màn hình **có trọng lượng và có thật** (hiệu ứng, tiếng nền), và **dẫn nhịp** (phách, khoảng lặng). Thiết kế âm thanh tốt thường không ai nhận ra - người ta chỉ thấy video "chuyên nghiệp hơn".

Liên quan: `audio-podcast-editing` (làm sạch và xử lý giọng nói, chuẩn hoá, xuất - làm lời **trước**), `video-editing` (dựng, đo loudness tệp video, xuất), `short-form-video` (nhịp dựng video ngắn, nhạc trong app), `motion-design` (chuyển động cần tiếng), `subtitle-captioning`, `video-storyboard` (ghi ý âm thanh từ khâu kịch bản), `game-ui-design`.

Hiệu ứng tiếng và nhạc theo mood video (năng động, sang trọng, hài, hồi hộp…): `video-editing/references/mood-recipes.md`. Thao tác tiếng trong CapCut và Fairlight (DaVinci): `video-editing/references/capcut-davinci.md`.

## Bốn lớp âm

| Lớp | Việc của nó | Mức tương đối (điểm xuất phát) |
|---|---|---|
| **Lời** (thoại, lời dẫn) | Mang thông tin - luôn rõ nhất | Mốc: 0 dB (đặt lời trước, mọi thứ cân theo lời) |
| **Nhạc** | Cảm xúc, nhịp, nối các cảnh | Dưới lời 12-18 dB khi có lời; lên gần mức lời khi không lời |
| **Hiệu ứng** (SFX, foley) | Làm chuyển động và hành động có thật | Dưới lời 6-12 dB; cú nhấn có thể ngang lời trong chốc lát |
| **Nền không gian** (ambience, room tone) | Nơi chốn, lấp khoảng chết giữa các câu | Dưới lời 20-30 dB - cảm thấy chứ không nghe ra |

## Quy trình

1. **Hỏi**: loại video, cảm xúc muốn có, nơi phát (mạng xã hội/ web/ sự kiện/ TV), có lời không, thời lượng đã khoá chưa, ngân sách nhạc, yêu cầu bản quyền.
2. **Khoá hình trước** (picture lock) khi có thể; nếu dựng theo nhạc thì chọn và cắt nhạc **trước** rồi dựng hình theo phách (`beats`).
3. **Xem và lập bảng cue** (spotting): xem video tắt tiếng, ghi mọi chỗ cần âm - mốc thời gian, lớp, mô tả. Xem `references/sound-layers-and-mix.md`.
4. **Lời**: làm sạch, cân mức (`audio-podcast-editing`).
5. **Nhạc**: chọn theo cảm xúc và cấu trúc; cắt vừa thời lượng (`fit`); đặt điểm đổi năng lượng của nhạc trùng điểm đổi của hình. Xem `references/music-editing-and-licensing.md`.
6. **Hiệu ứng và nền**: tiếng thật của hành động trước, tiếng "thiết kế" (whoosh, riser, impact) sau; nền phòng lấp khoảng chết.
7. **Trộn**: `cue` theo bảng → nghe trên **loa điện thoại**, tai nghe, loa thường → chỉnh `gain_db` → lặp lại.
8. **Xuất**: bản trộn + stem (lời/ nhạc/ hiệu ứng); ghép vào video và chuẩn hoá âm lượng khi xuất (`video-editing export`).
9. **Lưu giấy phép** nhạc và hiệu ứng cùng dự án.

## Nguyên tắc cốt lõi

- **Lời là vua.** Bất cứ thứ gì che lời thì hạ xuống, cắt tần số, hoặc dời đi.
- **Ít mà đúng chỗ.** Mỗi âm phải có lý do; 5 hiệu ứng đặt chính xác hơn 30 hiệu ứng rải đều. Whoosh cho mọi chuyển cảnh là dấu hiệu nghiệp dư.
- **Đồng bộ tới khung hình.** Tiếng lệch 2-3 khung là thấy "sai" dù không gọi được tên. Tiếng va chạm đặt **đúng** khung chạm; whoosh **kết thúc** ở khung vật dừng.
- **Nhạc có cấu trúc - dùng nó.** Đoạn dâng của nhạc trùng khoảnh khắc lộ diện; chỗ lắng trùng lời quan trọng. Cắt nhạc ở **đầu ô nhịp**, không ở giữa.
- **Khoảng lặng là một âm thanh.** Tắt nhạc nửa giây trước điều quan trọng có sức nặng hơn tăng âm lượng.
- **Không bao giờ để lặng tuyệt đối** dưới lời: luôn có nền phòng, nếu không mỗi chỗ cắt là một "lỗ".
- **Chuyển mượt**: mọi clip âm có mờ đầu/ cuối dù chỉ 10 ms để không lụp bụp; nhạc ra bằng kết thật hoặc mờ dần 1,5-3 s.
- **Nghe ở nơi người xem nghe.** Phần lớn là loa điện thoại: bass dưới ~150 Hz gần như mất, nên cú đập trầm cần thêm thành phần trung/ cao để còn nghe thấy.
- **Bản quyền trước, thích sau.** Không dùng nhạc chưa rõ quyền - kể cả "chỉ 10 giây".

## Âm lượng đích

| Nơi phát | Tích hợp | Đỉnh thật |
|---|---|---|
| Mạng xã hội, YouTube, web | khoảng -14 LUFS | ≤ -1 dBTP |
| Podcast, lời nói | -16 LUFS (stereo) | ≤ -1 dBTP |
| Phát sóng TV (chuẩn châu Âu) | -23 LUFS | ≤ -1 dBTP |
| Sự kiện, trình chiếu | Theo hệ thống âm thanh tại chỗ - thử trước | - |

Nền tảng tự hạ âm thanh to hơn mức của họ (và một số không nâng âm thanh nhỏ hơn) - quá to không có lợi. Mức cụ thể của từng nền tảng thay đổi; yêu cầu bàn giao của đài, rạp, khách hàng thắng bảng này.

## Script

```bash
py scripts/soundkit.py beats nhac.mp3 --json phach.json --labels phach.txt --edl phach.edl --fps 30
py scripts/soundkit.py fit nhac.mp3 --to 30 --out nhac-30s.wav            # rút ngắn, giữ mở đầu + kết gốc
py scripts/soundkit.py fit nhac.mp3 --to 95 --out nhac-95s.wav --allow-longer   # kéo dài bằng lặp đoạn giữa
py scripts/soundkit.py list                                                # các hiệu ứng có sẵn
py scripts/soundkit.py sfx all --out sfx/                                  # tạo cả 9 hiệu ứng .wav
py scripts/soundkit.py sfx riser --out riser-3s.wav --dur 3 --gain -6
py scripts/soundkit.py music --out nhac.wav --dur 21 --bpm 120 --switch 9.5   # nhạc nền tổng hợp: thưa tới giây 9,5 rồi có trống (cần numpy)
py scripts/soundkit.py cue cues.json --dry                                 # soát bảng cue, chưa xuất (chép mẫu assets/cues.example.json rồi đổi tên tệp)
py scripts/soundkit.py cue cues.json --out mix.wav --stems stems/ --target -14
py scripts/soundkit.py cue cues.json --out mix.wav --target -14 --normalize   # bù gain bản trộn về đúng mức đích, chặn đỉnh ở --ceiling
py scripts/nhacnen.py --dur 34 --bpm 92.3 --key D --drop 3.6 --dip 19.2 --outro 29.6 --out nhac-nen.wav   # soạn nhạc nền gốc khớp mốc cảnh
```

- `beats`: nhịp độ (BPM), mọi phách, đầu ô nhịp (giả định 4/4), các điểm đổi năng lượng. `--labels` mở được trong Audacity (File > Import > Labels); `--edl` là marker đầu ô cho phần mềm dựng nhận EDL marker. Biết trước nhịp độ thì thêm `--bpm 96`.
- `fit`: chọn hai đầu ô có năng lượng gần nhau để nối chồng ngắn; rút ngắn thì **giữ phần kết thật** của bản nhạc; in rõ đã bỏ/ lặp đoạn nào. Luôn **nghe lại chỗ nối**.
- `music`: nhạc nền hai đoạn tổng hợp bằng numpy - đoạn "thưa" (giọng thứ, không trống) cho phần vấn đề/ chờ đợi, đoạn "có trống" (giọng trưởng) cho phần giải pháp, cú kết cách cuối khoảng 1 giây. In ra độ dài phách và ô nhịp để đặt mốc cắt cảnh. Chỉ là nhạc nháp/ demo: nghe đơn giản, bản phát hành nên thay nhạc có giấy phép.
- `sfx`: whoosh, riser, impact, pop, click, ding, beep, swell, roomtone - tổng hợp bằng ffmpeg, WAV 48 kHz 24 bit, đỉnh chuẩn hoá về `--gain` (mặc định -3 dBFS).
- `nhacnen.py`: **nhạc nền gốc** khi người dùng không có nhạc - electronic êm (pad, arp có vọng, kick/clap/hat, sub bass, sidechain, reverb), giọng thứ i–VI–III–VII, cần numpy. Chọn `--bpm` để một cảnh = số nguyên ô nhịp (cảnh 5,2 s ⇒ 2 ô ở 92,3 BPM); `--drop` (mốc trống vào) rơi đúng đầu ô nhịp; `--dip` nén 1,6 s trước một khoảnh khắc lộ diện; `--outro` trống rút, pad dâng, tắt dần. Sau đó trộn với hiệu ứng bằng `cue --normalize`.
- `cue`: mỗi cue có `bus` (dialogue/ music/ sfx/ ambience), `file`, `at`, và tuỳ chọn `gain_db`, `fade_in`, `fade_out`, `trim_start`, `dur`, `loop`, `name`. `duck` hạ nhạc **đúng số dB** trong các khoảng có cue lời (`amount_db`, `attack`, `release`, `buses`), đặt `"duck": false` để tắt. Xuất WAV 48 kHz 24 bit, giới hạn đỉnh ở `--ceiling` (-1 dBFS), in LUFS của bản trộn và từng stem. Mẫu: `assets/cues.example.json`.

## Giới hạn - nói rõ

- **Dò phách là ước lượng**: giả định nhịp độ **không đổi** và nhịp 4/4; hay nhầm gấp đôi/ một nửa nhịp độ; "phách mạnh đầu ô" là phỏng đoán theo năng lượng. Kém tin cậy với nhạc không trống, cổ điển, rubato, nhạc đổi nhịp độ, nhịp 3/4 và 6/8. Luôn nghe lại với tiếng gõ nhịp.
- `fit` nối đúng lưới ô nhịp nhưng **không hiểu hoà âm, giai điệu, lời hát**: chỗ nối có thể đổi hợp âm đột ngột hoặc cắt giữa câu hát. Với nhạc có lời, thường phải chọn điểm nối bằng tai trong phần mềm dựng.
- `nhacnen.py` chỉ có **một phong cách** (electronic êm, giọng thứ, 4/4) và chưa ai nghe duyệt bằng tai ngoài số đo LUFS/ hình dáng âm lượng - nghe lại trước khi giao; muốn nhạc có cá tính thương hiệu thì dùng nhạc thư viện có giấy phép.
- Hiệu ứng `sfx` là **âm tổng hợp đơn giản** - đủ cho bản nháp, motion graphic và video mạng xã hội; không thay thư viện hiệu ứng thu thật cho phim và quảng cáo. Không có foley (bước chân, vải, đồ vật).
- `cue` hạ nhạc theo **mốc thời gian của cue lời**, không theo tín hiệu: tệp lời có khoảng lặng dài bên trong thì nhạc vẫn bị hạ suốt - tách lời thành từng câu, hoặc trộn trong phần mềm có sidechain. Không có EQ, nén, vang, pan theo cue.
- Script không ghép âm vào video (dùng `video-editing`/ ffmpeg) và mặc định không chuẩn hoá về đúng LUFS - nó **đo và báo lệch**; thêm `--normalize` để bù gain bản trộn (stem giữ mức gốc). Bản trộn chỉ có nhạc + hiệu ứng thường ra khoảng -22 LUFS, bù 8 dB là bình thường - nghe lại các cú nhấn sau khi bù.
- Mới thử trên âm thanh tổng hợp (nhạc thử 120 BPM đều); chưa thử trên nhạc thật nhiều thể loại. Tệp EDL marker viết theo định dạng marker của DaVinci Resolve nhưng **chưa thử nhập** vào phần mềm.
- Phần bản quyền là kiến thức chung, **không phải tư vấn pháp lý**; điều khoản từng thư viện, từng nền tảng khác nhau và thay đổi - đọc giấy phép cụ thể.
