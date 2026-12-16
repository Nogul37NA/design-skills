---
name: motion-design
description: "Chuyển động cho giao diện và video: 12 nguyên tắc hoạt hình, easing và thời lượng, micro-interaction, chuyển trang, kinetic typography, logo reveal, motion graphic; CSS/ GSAP/ SVG/ Lottie, xuất MP4/ GIF từ code. Luôn dùng khi làm animation, hiệu ứng chuyển động, logo động (kể cả từ logo người dùng đưa sẵn), kinetic typography, motion graphic, xuất MP4/ GIF."
---

# motion-design

Skill về NGUYÊN LÝ motion và MOTION GRAPHIC. Bổ sung cho `motion-web-design` (làm website/landing animation bằng GSAP, Framer Motion, Three.js — scroll, parallax, 3D). Skill anh em: `design-foundations` (nền: màu, type, layout, đọc trước nếu chưa có design system), `web-landing-design`, `social-visual-design`, `video-storyboard` (kịch bản/shot list; skill này lo phần chuyển động của từng cảnh).

## Khi nào dùng / không dùng

Dùng khi: cần quyết định cảm giác chuyển động (nhanh/chậm, easing, thứ tự), thiết kế micro-interaction, transition giữa màn hình/cảnh, kinetic typography, logo reveal/sting, intro/outro, explainer motion graphic, loop GIF, hoặc render animation HTML ra video.

Không dùng (chuyển sang `motion-web-design`): dựng cả website cuộn có ScrollTrigger, parallax, smooth scroll, WebGL/Three.js, Framer Motion trong React app. Nếu task vừa có vừa kia: dùng skill này để chọn nguyên lý + timing, rồi `motion-web-design` để triển khai.

## Đọc file nào

| Tình huống | Đọc |
|---|---|
| Chọn easing, duration, stagger, cubic-bezier | `references/easing-timing.md` |
| Cần code mẫu: kinetic type, logo reveal, transition, micro-interaction, SVG, Lottie | `references/recipes.md` |
| Xuất MP4/GIF/WebM, Remotion, frame-by-frame | `references/export-video.md` |
| Sản phẩm 3D bằng CSS (điện thoại, thẻ, hộp), video so sánh sản phẩm dọc | `references/recipes.md` mục 13–14 |
| Video kể chuyện có nhân vật 2D (du lịch, sự kiện): ánh sáng và bóng đổ theo nguồn sáng, phố có quán hai bên, đám đông xa | `references/recipes.md` mục 15 |
| Xem nhanh một demo chạy được | `assets/demo.html` |

Chỉ đọc file cần thiết; SKILL.md này đủ cho quyết định cấp cao.

## Engine chung (thư mục `tools/` của bộ skill)

Bộ skill có thư mục `tools/` ở gốc (cạnh `skills/`; cài dạng plugin thì ở `${CLAUDE_PLUGIN_ROOT}/tools`). Nếu tìm thấy thì dùng engine thay vì tự viết script xuất riêng:
- Trang HTML nạp `tools/scene-runtime.js` và gọi `Scene({ duration, fps, poster, formats, themes, safe, setup, render })`.
  Một file nguồn cho nhiều định dạng (`?format=story|post`) và theme (`?theme=`); xem thử bằng `?debug` (safe zone + đồng hồ), `?t=3.2` (dừng ở giây 3.2).
- `py tools/design.py check <thư mục>` — chấm lỗi đo được (contrast trên điểm ảnh thật, chữ ra ngoài safe zone/khung, font dự phòng cho ký tự có dấu, cỡ chữ tối thiểu, số font/bo góc/bóng, thang cỡ chữ) và xuất ảnh review: gốc · làm mờ · xám · cỡ feed · 8 khoảnh khắc video. **Chạy trước khi giao; phải 0 lỗi ❌**, rồi tự xem ảnh review.
- `py tools/design.py review <thư mục>` — `check` + số liệu cho hội đồng 5 vai; bắt buộc trước khi giao, quy trình ở `design-foundations/references/review-panel.md`.
- `py tools/design.py export <thư mục> [--still] [--gif] [--audio nhac.mp3] [--set from=… --tag ten]` — xuất JPG/PNG/MP4 cho mọi định dạng × theme vào `export/`.
- Mẫu tham khảo đầy đủ: `examples/tet-2027/index.html` (gốc bộ skill).

## Quy trình

1. **Xác định mục đích** (một câu): motion này giúp user hiểu gì? (phản hồi, định hướng, chú ý, cảm xúc/brand). Không có mục đích thì bỏ.
2. **Xác định đầu ra**: UI thật (CSS/WAAPI/GSAP) / asset nhúng (Lottie, SVG, GIF) / video (MP4). Quyết định công cụ theo bảng bên dưới.
3. **Lập bảng timeline** trước khi code: phần tử, thời điểm bắt đầu, duration, easing, thứ tự. Một cảnh có MỘT điểm nhấn chính.
4. **Code** theo `references/recipes.md`, dùng token (biến CSS) cho duration/easing để đổi đồng loạt.
5. **Kiểm**: scrub từng frame/slow-mo (x0.25), test reduced-motion, kiểm hiệu năng, chạy checklist cuối file.
6. **Giao**: file nguồn + bản export + ghi chú thông số (fps, kích thước, duration).

## 12 nguyên lý animation áp dụng cho UI / motion graphic

Gốc từ Disney (Johnston & Thomas), diễn giải lại cho UI và motion graphic.

1. **Squash & stretch** — co giãn thể hiện khối lượng/đàn hồi. UI: scale nhẹ 0.96 khi nhấn nút, 1.04 khi bật lên; logo bounce. Giữ thể tích (scaleX tăng thì scaleY giảm). Đừng quá 10–15% với UI.
2. **Anticipation** — chuẩn bị trước hành động chính. UI: nút lùi/nén 80–120ms trước khi bật; chữ lùi nhẹ trước khi lao vào. Dùng cho hành động quan trọng, bỏ ở phản hồi nhỏ.
3. **Staging** — dẫn mắt tới MỘT điều quan trọng nhất. Làm mờ/giảm chuyển động phần còn lại, một element chuyển động tại một thời điểm là chủ đạo.
4. **Straight ahead & pose to pose** — pose to pose (keyframe chính rồi nội suy) là mặc định cho code: định nghĩa trạng thái đầu/cuối rồi để easing lo. Straight ahead (từng frame) cho particle, nét vẽ, noise.
5. **Follow through & overlapping action** — các phần không dừng cùng lúc: phần phụ trễ hơn phần chính (đuôi, shadow, label, glow). Cài bằng offset 40–120ms hoặc overshoot rồi settle.
6. **Slow in & slow out** — easing. Không bao giờ dùng linear cho chuyển động vật lý (linear chỉ cho spinner, progress, scroll-linked, màu/opacity loop). Chi tiết ở `easing-timing.md`.
7. **Arcs** — chuyển động tự nhiên đi theo cung, không đường thẳng. Dùng motion path (SVG `offset-path`, GSAP MotionPath) hoặc tách trục X và Y với easing khác nhau để tạo cung.
8. **Secondary action** — chuyển động phụ bổ trợ chính (sparkle sau khi check thành công, icon rung nhẹ). Không được lấn át; nếu cạnh tranh sự chú ý thì cắt.
9. **Timing** — số frame/ms quyết định trọng lượng và cảm xúc. Nhanh = nhẹ/năng động, chậm = nặng/trang trọng. Bảng ở `easing-timing.md`.
10. **Exaggeration** — nhấn mạnh hơn thực tế một chút để dễ đọc. Brand playful thì overshoot lớn; fintech/enterprise thì giảm còn tinh tế. Nhất quán trong toàn sản phẩm.
11. **Solid drawing** — cảm giác có chiều sâu/khối. UI: shadow thay đổi theo elevation, parallax lớp, scale + blur + shadow đồng bộ khi "nhấc" card. Tránh scale phẳng không có shadow.
12. **Appeal** — hấp dẫn, rõ ràng, có cá tính. Chọn một "tính cách motion" (snappy / smooth / bouncy / precise) và dùng xuyên suốt; mọi easing/duration lấy từ cùng một bộ token.

## Easing & timing — tóm tắt (đầy đủ ở references/easing-timing.md)

| Loại chuyển động | Duration | Easing gợi ý |
|---|---|---|
| Hover, press, toggle, ripple | 100–200ms | ease-out |
| Tooltip, dropdown, popover | 150–250ms | ease-out; đóng nhanh hơn mở |
| Modal, drawer, sheet | 250–400ms | ease-out vào, ease-in ra |
| Chuyển trang / view | 300–500ms | ease-in-out |
| Reveal text / hero | 500–900ms | ease-out mạnh (expo/quart) |
| Logo reveal / sting | 1.2–3s tổng | custom + overshoot nhẹ |
| Loop ambient | 3–12s | sine / linear |

Quy tắc: vào màn hình = ease-out (decelerate); rời màn hình = ease-in (accelerate); di chuyển trong màn hình = ease-in-out. Đóng/thoát nhanh hơn mở ~30%. Khoảng cách xa thì duration dài hơn nhưng có trần (đừng > 500ms cho UI).

Cubic-bezier chuẩn:
- `--ease-out: cubic-bezier(0.22, 1, 0.36, 1)` (easeOutQuint) — mặc định cho vào.
- `--ease-in: cubic-bezier(0.64, 0, 0.78, 0)` — cho ra.
- `--ease-in-out: cubic-bezier(0.65, 0, 0.35, 1)` — chuyển trong màn hình.
- `--ease-overshoot: cubic-bezier(0.34, 1.56, 0.64, 1)` — pop/bounce nhẹ.

## Choreography & stagger

- Thứ tự theo ý nghĩa: cha trước con, tiêu đề trước nội dung, theo hướng đọc (trái→phải, trên→dưới), hoặc từ tâm tỏa ra.
- Stagger 40–80ms/item cho list; ≤ 12 item thì stagger đều, nhiều hơn thì cap tổng stagger ≤ 600ms (tăng tốc hoặc chia nhóm).
- Tổng thời gian cảnh vào ≤ 1s cho UI; item đầu phải bắt đầu ngay (không delay đầu dài).
- Cùng một nhóm dùng cùng easing; khác nhóm mới khác. Đừng stagger mọi thứ — chỉ stagger cái cùng loại.
- Overlap: item sau bắt đầu khi item trước đạt ~60–70% tiến trình (GSAP position param `"<0.1"`, `"-=0.3"`).

## Kinetic typography

- Tách theo đơn vị phù hợp: line > word > char. Char-level chỉ cho tiêu đề ngắn (< 20 ký tự); giữ `aria-label` trên phần tử gốc và `aria-hidden` cho các span con.
- Hiệu ứng an toàn: translateY + opacity + mask (overflow hidden) theo từng line; scale từ 1.1→1; blur 8→0 (chỉ cho tiêu đề nhỏ, blur tốn GPU).
- Nhịp theo nội dung: nhấn từ khóa (chậm lại, to hơn, đổi màu), từ nối đi nhanh. Đồng bộ với beat nếu có nhạc.
- Đọc được: mỗi từ ở trạng thái cuối ≥ 0.4s/từ ngắn; câu dài cần ≥ 250ms/từ. Đừng để chữ chuyển động khi người xem đang đọc.
- Code mẫu: `recipes.md` (mục Kinetic type).

## Logo reveal

Cấu trúc 3 nhịp: (1) build-up/anticipation 0.2–0.5s, (2) reveal chính 0.5–0.9s với easing mạnh, (3) settle + hold ≥ 0.8s để nhận diện. Tổng 1.5–3s; bản sting cho video ≤ 3s.
Kỹ thuật: vẽ stroke (stroke-dashoffset) rồi fill; mask wipe; scale + overshoot; tách ký hiệu và wordmark vào lệch nhịp 100–200ms; light sweep (gradient trượt). Chọn MỘT kỹ thuật chính. Cần SVG sạch (path đã outline, text chuyển thành path). Mẫu ở `recipes.md`.

## Chuyển cảnh / transition

- Giữ liên tục không gian: element chung "đi" từ vị trí A sang B (shared element / FLIP) thay vì cắt rồi hiện.
- Hướng nhất quán: tiến = sang trái/lên; lùi = ngược lại.
- Loại: fade-through (ít liên quan), slide/push (chuỗi tuyến tính), scale + fade (drill-down), mask/wipe (kể chuyện), morph (shared element).
- Trên web: View Transitions API (`document.startViewTransition`) cho SPA; fallback fade. Trong video: match cut, whip pan, wipe theo hình dạng nội dung; transition ≤ 0.5s, cắt ở nhịp nhạc.
- Màn hình cũ và mới không nên cùng chuyển động mạnh; một bên làm nền (nhẹ), bên kia làm chủ.

## Micro-interaction

Cấu trúc: trigger → rule → feedback → loop/mode. Quy tắc:
- Phản hồi ≤ 100ms sau input (cảm giác tức thì); kết thúc ≤ 300ms.
- Press: scale 0.97 + giảm shadow; release: trả lại bằng ease-out nhẹ overshoot.
- Toggle: thumb trượt + màu đổi cùng lúc, 150–200ms.
- Loading: skeleton/shimmer > spinner khi chờ > 1s; spinner linear; progress xác định thì dùng bar thật.
- Thành công/lỗi: tick vẽ stroke 300–400ms; lỗi lắc ngang 3 chu kỳ biên độ 6–8px trong 300–400ms, kèm màu/text (đừng chỉ dựa vào chuyển động).
- Không animate thứ người dùng làm lặp lại hàng trăm lần/ngày (menu thường dùng) quá 150ms.

## Chọn công cụ

| Nhu cầu | Công cụ |
|---|---|
| Hover/transition trạng thái, loader, đơn giản | CSS `transition` / `@keyframes` |
| Điều khiển bằng JS (play/pause/reverse, tính duration động), không thêm thư viện | Web Animations API (`el.animate()`) |
| Chuỗi nhiều bước, timeline có label, stagger phức tạp, SVG morph | GSAP timeline |
| Icon/illustration vector, chia sẻ giữa web/mobile, designer làm trong After Effects | Lottie (`lottie-web` / dotLottie); ưu tiên file nhỏ < 100KB |
| Vẽ nét, morph path, line draw | SVG animation (stroke-dashoffset, SMIL tránh dùng, hoặc GSAP) |
| Xuất video/GIF từ HTML | Playwright chụp frame + ffmpeg; hoặc Remotion (React) |

Quy tắc chọn: dùng công cụ nhẹ nhất đủ việc. CSS trước, WAAPI nếu cần JS, GSAP khi timeline phức tạp. Chi tiết và code: `recipes.md`.

## Motion graphic dạng video bằng code (tóm tắt)

Công thức riêng cho video kể chuyện: **màn hình giật lag rồi đứng hình** (`recipes.md` mục 11) và **làm dày hình khi cảnh phẳng bị chê đơn giản** (mục 12).

Hai đường:
1. **HTML/CSS/GSAP rồi quay/xuất frame**: dựng cảnh HTML với timeline GSAP có thể seek (`tl.progress(t)` / `tl.time(t)`), Playwright chụp từng frame theo `t = frame / fps` (KHÔNG chạy realtime rồi quay), ffmpeg ghép thành MP4/GIF. Kết quả xác định (deterministic), không rớt frame.
2. **Remotion**: React component theo `useCurrentFrame()`, `interpolate`, `spring`; `npx remotion render` ra MP4.

Thông số mặc định: 1920x1080 hoặc 1080x1920 (social dọc) / 1080x1080; 30fps (24 cho cảm giác phim, 60 cho UI capture); H.264 `yuv420p`, `-crf 18`, `+faststart`. GIF: ≤ 15fps, ≤ 720px rộng, dùng palettegen; ưu tiên MP4/WebM nếu nền tảng cho phép. Lệnh đầy đủ: `references/export-video.md`.

## prefers-reduced-motion & hiệu năng

Reduced motion (bắt buộc cho UI web):
- Mặc định tôn trọng `@media (prefers-reduced-motion: reduce)`: bỏ chuyển động không thiết yếu (parallax, bounce, auto-play loop, scale lớn, slide xa); GIỮ phản hồi trạng thái bằng fade/đổi màu nhanh (≤ 150ms) hoặc đổi tức thì.
- JS: `window.matchMedia('(prefers-reduced-motion: reduce)').matches`; với GSAP dùng `gsap.matchMedia()`.
- Auto-play > 5s phải có nút pause/stop (WCAG 2.2.2). Không nhấp nháy > 3 lần/giây (WCAG 2.3.1).
- Video/GIF xuất ra: cung cấp bản tĩnh (poster) khi nhúng web.

Hiệu năng:
- Chỉ animate `transform` và `opacity` (compositor, không layout/paint). Tránh animate `width/height/top/left/margin/box-shadow/filter nặng`; thay width bằng `scaleX`, top/left bằng `translate`.
- `will-change: transform, opacity` chỉ đặt tạm trên phần tử sắp animate, gỡ sau khi xong; đừng đặt toàn trang.
- Tránh layout thrash (đọc rồi ghi DOM xen kẽ); dùng FLIP cho thay đổi layout.
- Blur/backdrop-filter/mask động tốn GPU: giới hạn vùng nhỏ, test trên máy yếu.
- Dùng `requestAnimationFrame` hoặc GSAP ticker, không `setInterval`. Dừng animation khi tab ẩn/offscreen (IntersectionObserver).
- Mục tiêu 60fps; kiểm bằng DevTools Performance (không thấy Layout/Paint trong chuỗi animation).

## Checklist trước khi giao

- [ ] Mỗi chuyển động có mục đích rõ (phản hồi/định hướng/chú ý/brand); đã cắt cái trang trí thừa.
- [ ] Một điểm nhấn chính mỗi cảnh; thứ tự và stagger có chủ ý.
- [ ] Duration trong khoảng bảng; vào = ease-out, ra = ease-in; không linear sai chỗ.
- [ ] Cùng một bộ token easing/duration xuyên suốt (một "tính cách").
- [ ] Chỉ animate transform/opacity; không thấy Layout/Paint thừa; 60fps.
- [ ] `prefers-reduced-motion` đã xử lý; auto-play dài có pause; không nhấp nháy.
- [ ] Text animate vẫn đọc được, có `aria-label`; trạng thái cuối đúng ngay cả khi animation bị tắt.
- [ ] Không phụ thuộc chuyển động để truyền thông tin (kèm màu/text/icon).
- [ ] Đã scrub từng frame / slow-mo; không giật đầu/cuối, không "pop" ở frame cuối loop.
- [ ] Loop mượt: frame cuối khớp frame đầu.
- [ ] Video mạng xã hội: chủ thể (sản phẩm/người) thấy rõ trong 1 giây đầu, không mở bằng màn hình trống.
- [ ] Khối lớn (hình, thẻ, thanh) cách nhau ≥ 24 px hoặc chồng hẳn lên nhau ở mọi khoảnh khắc (`check` đo sau transform).
- [ ] Không đặt `opacity`/`filter` < 1 lên khối `preserve-3d` (làm phẳng 3D, lộ mặt sau) — mờ từng mặt con.
- [ ] So sánh sản phẩm thật: số liệu từ trang chính thức, ghi nguồn + tháng, hình tự dựng ghi "mô phỏng", không logo hãng.
- [ ] Cảnh có nhân vật: bóng đổ và viền sáng theo đúng nguồn sáng khai báo của từng cảnh (lửa, nắng ngược, đèn hai bên, flash); bóng tiếp xúc dưới chân; viền sáng không thành hào quang bao quanh (`recipes.md` mục 15).
- [ ] Export: đúng kích thước, fps, `yuv420p`, dung lượng hợp lý, đã xem lại file thật.
- [ ] Giao kèm file nguồn, thông số, và bản tĩnh/poster nếu nhúng web.
