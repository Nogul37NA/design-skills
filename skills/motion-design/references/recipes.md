# Recipes (snippet code)

Tất cả dùng token từ `easing-timing.md`. Mọi recipe phải có nhánh reduced-motion.

## 0. Khung reduced-motion dùng chung

```css
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after {
    animation-duration: 0.01ms !important;
    animation-iteration-count: 1 !important;
    transition-duration: 0.01ms !important;
    scroll-behavior: auto !important;
  }
}
```
JS/GSAP:
```js
const mm = gsap.matchMedia();
mm.add("(prefers-reduced-motion: no-preference)", () => { /* animation đầy đủ */ });
mm.add("(prefers-reduced-motion: reduce)", () => { gsap.set(".reveal", { opacity: 1, y: 0 }); });
```

## 1. Micro-interaction (CSS)

```css
.btn { transition: transform 120ms var(--ease-out), box-shadow 120ms var(--ease-out); }
.btn:hover { transform: translateY(-1px); }
.btn:active { transform: scale(0.97); box-shadow: 0 1px 2px rgb(0 0 0 / .2); }

/* Lỗi: lắc ngang */
@keyframes shake { 0%,100%{transform:translateX(0)} 20%{transform:translateX(-7px)} 40%{transform:translateX(6px)} 60%{transform:translateX(-4px)} 80%{transform:translateX(2px)} }
.field.error { animation: shake 360ms var(--ease-out); }

/* Tick thành công: vẽ stroke */
.tick path { stroke-dasharray: 24; stroke-dashoffset: 24; animation: draw 350ms var(--ease-out) 80ms forwards; }
@keyframes draw { to { stroke-dashoffset: 0; } }
```

## 2. Web Animations API

```js
const el = document.querySelector(".card");
const anim = el.animate(
  [{ opacity: 0, transform: "translateY(16px)" }, { opacity: 1, transform: "none" }],
  { duration: 400, easing: "cubic-bezier(0.22,1,0.36,1)", fill: "both" }
);
anim.finished.then(() => anim.commitStyles());   // giữ trạng thái cuối
// anim.reverse(); anim.pause(); anim.currentTime = 200; (scrub)
```
Stagger: `delay: i * 60` trong options của từng phần tử.

## 3. Stagger list (GSAP)

```js
gsap.from(".item", {
  opacity: 0, y: 24, duration: 0.6, ease: "power4.out",
  stagger: { each: Math.min(0.06, 0.6 / items.length), from: "start" },
});
```

## 4. Kinetic typography

HTML: `<h1 class="kt" aria-label="Motion that means something">Motion that means something</h1>`

Tách line/word với mask (không cần plugin):
```js
function splitWords(el) {
  const text = el.textContent.trim();
  el.setAttribute("aria-label", text);
  el.innerHTML = text.split(/\s+/).map(w =>
    `<span class="w" aria-hidden="true"><span class="wi">${w}</span></span>`).join(" ");
  return el.querySelectorAll(".wi");
}
```
```css
.kt .w { display:inline-block; overflow:hidden; vertical-align:top; padding-bottom:.08em; }
.kt .wi { display:inline-block; will-change: transform; }
```
```js
const words = splitWords(document.querySelector(".kt"));
const tl = gsap.timeline();
tl.from(words, { yPercent: 110, rotate: 4, duration: 0.8, ease: "expo.out", stagger: 0.07 })
  // nhấn từ khóa: scale + đổi màu sau khi vào
  .to(words[2], { color: "#ff4d2e", scale: 1.06, duration: 0.3, ease: "back.out(2)" }, "-=0.2");
```
Biến thể: char-by-char (tách bằng `[...word]`, stagger 0.02), blur-in (`filter: blur(8px)`→0, chỉ tiêu đề nhỏ), scale-down (`scale:1.4`→1 + opacity), tracking (`letterSpacing: "0.3em"`→`0`), count/odometer cho số.
Tách theo line thật cần đo layout (SplitText của GSAP hoặc đo `offsetTop` từng word) và tách lại khi resize.

## 5. Logo reveal

Ví dụ SVG: symbol vẽ stroke → fill → wordmark trượt vào → light sweep.
```html
<svg id="logo" viewBox="0 0 400 160">
  <defs>
    <clipPath id="clip"><rect id="wm-clip" x="150" y="40" width="240" height="80"/></clipPath>
    <linearGradient id="sweep" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".7"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
  </defs>
  <path id="mark" d="M60 120 L100 40 L140 120 Z" fill="none" stroke="#fff" stroke-width="6" stroke-linejoin="round"/>
  <g clip-path="url(#clip)"><text id="wm" x="160" y="100" fill="#fff" font-size="56" font-weight="700">Brand</text></g>
  <rect id="shine" x="-80" y="0" width="80" height="160" fill="url(#sweep)" style="mix-blend-mode:overlay"/>
</svg>
```
```js
const mark = document.querySelector("#mark");
const len = mark.getTotalLength();
gsap.set(mark, { strokeDasharray: len, strokeDashoffset: len, fillOpacity: 0, transformOrigin: "50% 60%" });
gsap.set("#wm", { x: -40, opacity: 0 });

const tl = gsap.timeline({ defaults: { ease: "power4.out" } });
tl.to(mark, { strokeDashoffset: 0, duration: 0.7, ease: "power2.inOut" })        // build-up
  .to(mark, { attr: { fill: "#fff" }, fillOpacity: 1, duration: 0.3 }, "-=0.1")
  .fromTo(mark, { scale: 0.92 }, { scale: 1, duration: 0.6, ease: "back.out(2)" }, "<")
  .to("#wm", { x: 0, opacity: 1, duration: 0.7 }, "-=0.35")                         // reveal
  .to("#shine", { x: 520, duration: 0.9, ease: "power2.inOut" }, "-=0.2")           // sweep
  .to({}, { duration: 0.8 });                                                       // hold
```
Quy tắc: text trong logo phải là path (outline) khi giao asset; chỉ một hiệu ứng chủ đạo; hold cuối ≥ 0.8s.

## 6. Transition

View Transitions (SPA / MPA hiện đại):
```js
function go(update) {
  if (!document.startViewTransition) return update();
  document.startViewTransition(update);
}
```
```css
::view-transition-old(root) { animation: 200ms var(--ease-in) both fade-out; }
::view-transition-new(root) { animation: 320ms var(--ease-out) both fade-in; }
.hero-img { view-transition-name: hero; }   /* shared element */
@keyframes fade-out { to { opacity: 0; } } @keyframes fade-in { from { opacity: 0; } }
```
FLIP (thay đổi layout mà vẫn chỉ animate transform):
```js
const first = el.getBoundingClientRect();
// ... đổi layout/class ...
const last = el.getBoundingClientRect();
el.animate([{ transform: `translate(${first.left-last.left}px,${first.top-last.top}px) scale(${first.width/last.width},${first.height/last.height})` }, { transform: "none" }],
  { duration: 350, easing: "cubic-bezier(0.65,0,0.35,1)" });
```
Wipe mask trong video/HTML scene: `clip-path: inset(0 100% 0 0)` → `inset(0)` (animate được bằng GSAP/WAAPI; paint nhẹ hơn width).

## 7. SVG animation

- Line draw: `stroke-dasharray = stroke-dashoffset = getTotalLength()` rồi animate offset về 0. Dùng `pathLength="1"` để khỏi tính: `stroke-dasharray:1; stroke-dashoffset:1`.
- Motion path (arcs): `offset-path: path("M0 0 C 100 -80, 200 -80, 300 0"); animation: move 1.2s var(--ease-in-out) forwards; @keyframes move { to { offset-distance: 100% } }`.
- Morph path: GSAP MorphSVG (cần số điểm tương thích) hoặc flubber; hoặc crossfade 2 shape.
- Tránh SMIL cho sản phẩm mới; set `transform-box: fill-box; transform-origin: center` để xoay/scale quanh tâm shape.

## 8. Lottie

```html
<div id="anim" style="width:200px;height:200px"></div>
<script src="https://cdn.jsdelivr.net/npm/lottie-web@5/build/player/lottie.min.js"></script>
<script>
  const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const a = lottie.loadAnimation({ container: document.getElementById("anim"),
    renderer: "svg", loop: true, autoplay: !reduce, path: "anim.json" });
  if (reduce) a.goToAndStop(a.totalFrames - 1, true);   // hiển thị frame cuối tĩnh
</script>
```
Lưu ý: giữ file < 100KB, tránh effect/expression không hỗ trợ, dùng dotLottie (.lottie) để nhỏ hơn; render canvas cho nhiều layer; kiểm trên mobile; luôn có fallback tĩnh.

## 9. Count-up số

```js
const obj = { v: 0 };
gsap.to(obj, { v: 12840, duration: 1.2, ease: "power3.out", onUpdate: () => el.textContent = Math.round(obj.v).toLocaleString("vi-VN") });
```
Dùng `font-variant-numeric: tabular-nums` để số không nhảy chiều rộng.

## 10. Timeline có thể seek (nền cho export video)

```js
window.tl = gsap.timeline({ paused: true });
// ... dựng cảnh ...
window.seek = (t) => { window.tl.time(t); };   // Playwright gọi seek(frame / fps)
window.duration = window.tl.duration();
```
Quy tắc: không dùng `setTimeout`, `Date.now()`, video/CSS animation chạy theo realtime trong cảnh cần export; mọi thứ phải điều khiển được bằng một timeline. CSS keyframes thì dùng WAAPI: `document.getAnimations().forEach(a => { a.pause(); a.currentTime = t*1000; })`.

## 11. Màn hình giật lag rồi đứng hình (cho cảnh "mạng yếu", "máy treo")

Dán chữ "Đang tải" chưa phải là lag. Người xem phải thấy một thứ đang chuyển động mượt **bị khựng lại**. Ba pha, tất cả là hàm của `t` (seek được, xuất frame nào ra đúng frame đó):

```js
const ST = 1.15, STEP = .2, FR = 1.95;                 // bắt đầu giật, độ dài một nấc, lúc đứng hẳn
const k  = Math.floor((Math.min(lt, FR) - ST) / STEP); // nấc hiện tại
const vt = lt < ST ? lt : ST + Math.max(0, k) * .055;  // "thời gian trong màn hình": sau ST chỉ nhích từng nấc
const hit = lt >= ST && lt < FR ? 1 - clamp(((lt - ST) % STEP) / .09) : 0;   // 1 ở đầu mỗi nấc, tắt sau 90 ms
// mọi chuyển động bên trong màn hình dùng vt thay cho lt:  arm.rotate = Math.sin(vt * 7) * 16
// nhiễu chỉ bật theo hit, vị trí lấy từ hàm băm theo k (không dùng Math.random):
const R = i => { const x = Math.sin(i * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
```

| Pha | Thời lượng | Hình | Tiếng |
|---|---|---|---|
| Mượt | 0,6-1 s | Nội dung chạy bình thường (người nói, biểu đồ mọc, bản đồ trượt) - phải đủ lâu để mắt kịp quen | - |
| Giật | 3-5 nấc, mỗi nấc 0,15-0,25 s | Nội dung nhảy cóc theo `vt`; đầu mỗi nấc: khung lệch ngang vài chục px, 2-4 vệt ngang màu cyan/ magenta (`mix-blend-mode: screen`), vài ô vuông vỡ hình | Một tiếng "tách" mỗi nấc |
| Đứng | phần còn lại | Giữ nguyên `vt`, giảm bão hoà + mờ nhẹ, phủ lớp tối và vòng quay; phần trăm tải gần như không nhích | Bíp ngắn |

Nhân vật **ngoài** màn hình vẫn chuyển động mượt và phản ứng sau khi đứng hình 0,1-0,3 s (gục đầu, gõ tay) - tương phản mượt/ giật làm lag rõ hơn. Thanh tiến trình: phần đã phát dừng theo `vt`, phần đệm vẫn nhích theo `lt`.

## 12. Làm dày hình khi cảnh phẳng bị chê "đơn giản"

Thêm theo thứ tự tác động; mỗi lớp là một hàm dựng riêng để bật tắt được:

1. **Bối cảnh có nghĩa** thay nền màu trơn (phòng, phố, cửa hàng) - cùng tông với nền, không tối hơn chữ; có một chi tiết kể chuyện (đèn đỏ khi "kẹt", kệ hàng khi "bán").
2. **Khối và bóng cho nhân vật**: mảng tối 7-12% ở một bên mặt và thân, bóng dưới cằm, vệt sáng trên tóc, tai, mũi, một phụ kiện nghề nghiệp. Mỗi nhân vật khác nhau ở bề ngang thân, nét mặt và tư thế tay - không chỉ đổi màu áo.
3. **Chuyển động phụ có lý do**: mây trôi, tim bay rồi tắt khi người xem bỏ đi, biểu tượng xám dần khi hết data. Hạt trang trí (pháo giấy, tia lấp lánh) chỉ ở khoảnh khắc trả thưởng.
4. **Chất liệu**: chấm halftone mờ ở một góc, bóng cứng dưới thẻ, nền trượt chậm hơn tiền cảnh khi vào cảnh.

Vị trí và pha của hạt lấy từ hàm băm theo chỉ số (như `R` ở mục 11) để `render(t)` vẫn tất định. Sau mỗi lớp chạy lại `design.py check`: bối cảnh dễ làm tụt tương phản chữ.

## 13. Sản phẩm 3D bằng CSS (điện thoại, thẻ, hộp) — và bẫy opacity

Dựng vật mỏng có độ dày thật mà không cần WebGL: một khối `transform-style: preserve-3d` chứa mặt trước, mặt sau (`backface-visibility: hidden`) và 12–16 **lát** cùng hình xếp theo trục Z làm cạnh viền. Lát giữa sáng hơn lát rìa thì cạnh trông bo tròn bắt sáng. Độ dày quy theo mm thật (163,4 mm cao → 640 px ⇒ 3,92 px/mm).

```js
for (let i = 0; i < n; i++) {
  const z = -depth / 2 + 1 + (depth - 2) * i / (n - 1), mid = 1 - Math.abs(i / (n - 1) - .5) * 2;
  html += `<div class="slice" style="transform:translateZ(${z}px);background:${shade(mid)}"></div>`;
}
html += `<div class="face back"  style="transform:rotateY(180deg) translateZ(${depth / 2}px)">…</div>
         <div class="face front" style="transform:translateZ(${depth / 2}px)">…</div>`;
// tư thế: translate3d(x,y,0) rotateX() rotateY() scale(); máy thứ hai là ảnh gương: x → W − x, ry → −ry
```

- Vệt phản chiếu chạy theo góc xoay: lớp `.sheen` gradient chéo, vị trí `50% + sin(ry) * 70%`. Kính bóng sáng hơn nhôm phủ mờ.
- Giữa các cảnh, vật **đi liên tục** từ tư thế này sang tư thế kia (ease-in-out 1,2 s, bắt đầu 0,35 s trước mốc cảnh) thay vì cắt; khi đứng yên trôi nhẹ ±5° như bàn xoay studio, tắt dần gần điểm chuyển.
- **Bẫy:** `opacity < 1` (và `filter`, `mask`, `overflow: hidden`) trên chính khối `preserve-3d` làm trình duyệt **làm phẳng 3D**: mọi mặt vẽ theo thứ tự DOM, mặt sau lộ ra (máy bạc hiện thành mặt đen). Mờ dần thì đặt opacity lên **từng con**:

```js
const op = p(t, 0, .35), ov = op < 1 ? op.toFixed(3) : '';
for (const part of phone.children) part.style.opacity = ov;   // không đặt lên phone.style.opacity
```

- Hình tự dựng sản phẩm có thật: mô phỏng màu và bố cục (cụm camera, góc bo), **không** logo, không giao diện thật của hãng; ghi "Hình máy là mô phỏng minh họa".

## 14. Video so sánh sản phẩm (dọc 9:16 cho Reels/TikTok)

Cấu trúc đã kiểm (34 s): **hook 0–3,6 s** → 5 thẻ hạng mục × 5,2 s → tổng kết + kêu gọi bình luận 4,4 s.

- **Giây đầu phải thấy chủ thể.** Hai sản phẩm hiện ngay từ 0 s (mặt nhận diện được, ví dụ mặt lưng có cụm camera), câu hỏi gõ xong trước 1,3 s. Mở bằng quả cầu/logo trên nền trống là mất người lướt.
- **Một thẻ = một hạng mục:** dòng nhỏ "01 · Thiết kế" → tiêu đề là **câu kết luận** ("Galaxy nhẹ và mỏng hơn"), to hơn con số → 3 dòng so sánh hai cột (trái phải canh vào vạch giữa), số đếm lên, giá trị kém hơn tô mờ. Thẻ ra ease-in nhanh hơn vào; thẻ sau vào sớm 0,4 s để không có khoảnh khắc trống.
- **Màn hình sản phẩm minh hoạ đúng ý thẻ đang nói** (không phải hình nền chung, không phải app thật): ảnh nắng gắt khi nói độ sáng; máy nghiêng thì màn tối khi nói chống nhìn trộm; mạch chip chạy khi nói hiệu năng; vòng pin đầy theo tỉ lệ giờ khi nói pin. Không chữ trong màn hình (quá nhỏ ở cỡ feed).
- **Số liệu chỉ từ trang chính thức của hãng**; hãng không công bố thì ghi "không công bố" (không đoán, không lấy trang tổng hợp); các nguồn giá lệch nhau thì bỏ giá. Ghi nguồn + tháng ở thẻ cuối.
- **Khoảng thở:** sản phẩm cách thanh tiến độ và thẻ ≥ 24 px ở mọi cảnh, đo bằng khung thật sau transform 3D (`design.py check` cảnh báo "Khối … chỉ cách nhau …"). Muốn kính đè hình thì đè hẳn (cảnh camera), đừng để gần chạm.
- Thanh tiến độ kiểu Story (mỗi vạch đầy theo thời lượng hạng mục) cho người xem biết còn bao lâu; kết bằng một câu hỏi để bình luận.
- Thang chữ 4 cỡ ở 1080 px: 26 (nhãn, chú thích) / 34 (thân) / 46 (số) / 56 (tiêu đề).

## 15. Video kể chuyện có nhân vật 2D: ánh sáng, bóng đổ, phố phối cảnh, đám đông

Dùng khi dựng video nhóm nhân vật (du lịch, sự kiện, team building) bằng canvas + nhân vật `charkit.py parts` (SVG tách lớp, xoay tay chân quanh `data-pivot`). Rút ra từ các lần bị chê: "nhân vật như dán lên nền", "cảnh chợ không ra chợ", "bóng và ánh sáng không hợp lý".

**1. Mỗi cảnh khai báo nguồn sáng, mọi thứ khác suy ra từ đó.** Không vẽ bóng tay từng nhân vật. Khai báo `LIGHTS` ở đầu cảnh, hàm `pose()` tự gọi `shade()`:

| Cảnh | Nguồn sáng | Bóng | Viền sáng (rim) |
|---|---|---|---|
| Sương mù, trời đục | tản, từ trên | chỉ bóng tiếp xúc dưới chân, mờ | rất nhẹ, lạnh |
| Lửa bếp, bếp than | điểm, nhấp nháy `1+sin(t*11)*.06` | toả ra xa lửa; càng gần lửa càng đậm và ngắn | cam, phía quay về lửa; sáng thêm theo khoảng cách |
| Hoàng hôn ngược sáng | điểm ở mặt trời (xa vô cực) | dài 1-1,2 lần chiều cao, đổ về phía máy quay | cam đậm viền trên; thân hơi tối (`AMB≈.9`) |
| Đèn dây trên đầu | hướng từ trên | ngắn ngay dưới chân | vàng nhẹ ở đỉnh đầu, vai |
| Phố có quán hai bên | hai điểm hai bên + đèn dây giữa | hai bóng mờ toả chéo hai phía | hai viền mỏng hai bên |
| Flash điện thoại | hướng từ máy quay, chỉ trong 0,1-0,6 s | ngắn, đổ thẳng ra sau | trắng, sáng cả người (`AMB+.4`) |

```js
let LIGHTS=[],AMB=1,CONTACT=.34; // reset đầu mỗi frame, từng cảnh ghi đè
// {kind:'point',x,y | kind:'dir',dx,dy, col:'r,g,b', rim, bloom, sh, len, range, lift, squash}
function castShadow(x,y,w,h,vx,vy,len,alpha){ // bóng thuôn, mờ dần, vẽ lên lớp NỀN (dưới nhân vật)
  const L=len*h,n=Math.hypot(vx,vy)||1;vx/=n;vy/=n;const ex=x+vx*L,ey=y+vy*L,px=-vy,py=vx;
  bg.save();bg.filter=`blur(${Math.max(4,L*.04)}px)`;const g=bg.createLinearGradient(x,y,ex,ey);
  g.addColorStop(0,`rgba(10,8,20,${alpha})`);g.addColorStop(1,'rgba(10,8,20,0)');bg.fillStyle=g;bg.beginPath();
  bg.moveTo(x+px*w*.26,y+py*w*.26);bg.lineTo(ex+px*w*.36,ey+py*w*.36);bg.lineTo(ex-px*w*.36,ey-py*w*.36);bg.lineTo(x-px*w*.26,y-py*w*.26);
  bg.closePath();bg.fill();bg.restore()}
function shade(a,o,w,h){ // gọi cuối pose(): bóng tiếp xúc + bóng đổ + rim/độ sáng qua CSS filter
  let bri=AMB;const rims=[];/* bóng tiếp xúc: ellipse mờ w*.34 × h*.035 tại chân */
  for(const L of LIGHTS){let vx,vy,f=1;
    if(L.kind==='point'){vx=o.x-L.x;vy=o.y-L.y;f=clamp(1-Math.hypot(vx,vy)/(L.range||1400))}else{vx=L.dx;vy=L.dy}
    if(L.sh)castShadow(o.x,o.y-4,w,h,vx,vy*(L.squash??.55),L.len||.6,L.sh*f);   // squash: nén trục dọc theo phối cảnh mặt đất
    bri+=(L.lift||0)*f;
    if(L.rim){/* hướng về nguồn sáng */rims.push(`drop-shadow(${dx*3.5}px ${dy*3.5}px 1px rgba(${L.col},${L.rim*f}))`)}}
  a.div.style.filter=`brightness(${bri}) `+rims.join(' ')}
```

- Bóng vẽ lên canvas nền **sau** khi vẽ nền và **trước** lớp nhân vật, nên `pose()` phải gọi sau hàm vẽ nền của cảnh.
- Rim dùng `drop-shadow` lệch 3-4 px về phía nguồn sáng, blur ≤ 1 px. Nếu blur lớn hoặc có nguồn sáng ở cả hai bên cùng `bloom`, viền sẽ thành hào quang bao quanh người, nhìn như sticker. `bloom` ≤ .18 và chỉ cho lửa hoặc mặt trời.
- Khi bàn ăn hoặc quầy che chân, đặt `CONTACT=0` và bỏ `sh`, chỉ giữ rim và `lift`.

**2. Phố có quán hai bên: phối cảnh một điểm, không xếp quán thành một dải ngang.** Một dải quán phía sau và nhóm người phía trước sẽ che hết quán, không ra chợ. Thay vào đó đặt điểm tụ giữa khung và chiếu từng quán:

```js
const HZ=900,FOC=820,CAMH=250,WF=.78;            // đường chân trời, tiêu cự, độ cao máy, độ rộng phố
const P=(x,y,z)=>[W/2+FOC*x/z, HZ+FOC*(CAMH-y)/z];  // thế giới → màn hình
// quán ở x=±430*WF, dài SL=300, lặp N=11 quán; z = ZMIN + ((k*SL + cam) % RANGE): cam tăng = máy lùi, quán trôi về điểm tụ
// vẽ xa → gần (sort z giảm dần); mỗi quán: tường sau + đèn trong, người bán, quầy (mặt trên + mặt trước), hàng trên quầy,
// mái sọc dốc ra đường, biển tên món, đèn lồng; dây bóng đèn ngang phố ở đầu mỗi quán
```

- **Biển tên trên mặt bên**: biến đổi affine theo cạnh trên của biển, góc `atan2(dy,dx)`. Nếu `|góc| > π/2` (dãy bên phải) thì cộng π, không thì chữ bị ngược.
- Nhóm nhân vật chính đi giữa phố về phía máy quay, máy lùi cùng tốc độ. Dừng bằng `eout` dần tốc độ máy, đồng thời trộn `walk` sang `idle` theo cùng tiến độ.
- Hạ `HZ` và thu hẹp `WF` để quán gần ôm sát hai bên nhóm người. Nếu nhóm đứng tách khỏi phố, có khoảng sàn trống giữa nhóm và quán, là do máy đặt quá cao.

**3. Đám đông ở xa**: 40-50 người chibi tối giản (đầu tròn, thân bo góc màu áo trầm, hai chân đánh nhịp, tóc hoặc mũ đổi theo `i%5`), đặt cùng danh sách sắp xếp z với quán. Mỗi người có hướng ±1 và tốc độ riêng, `z` quay vòng trong khoảng [600, 4000]. Thêm khách đứng yên ở quầy cho khoảng 55% số quán. Người ở xa được phủ màu sương (`far*.65`) và có hai bóng mờ toả chéo giống nhân vật chính. Không vẽ hình chữ nhật đen làm bóng người: nhìn như cột, không ra đám đông.

**4. Kiểm trước khi render cả video**: chụp 3-4 khung mỗi cảnh rồi phóng to vùng chân nhân vật. Hỏi: bóng có đổ ngược hướng nguồn sáng không? Ở cảnh ngược sáng, bóng có đổ về phía máy quay không? Viền sáng có nằm đúng phía nguồn sáng không? Ở cảnh đêm, nhân vật có sáng hơn nền không (`AMB` 0,84-0,9 cộng `lift` gần nguồn sáng)?
