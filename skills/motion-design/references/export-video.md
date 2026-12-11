# Xuất motion graphic ra MP4 / GIF / WebM

## Chọn đường

| Đường | Khi nào |
|---|---|
| Playwright chụp frame + ffmpeg | Đã có cảnh HTML/CSS/GSAP/SVG; cần MP4/GIF nhanh, deterministic |
| Remotion | Dự án video nhiều cảnh, tham số hóa, audio, dùng React; cần render lặp lại/batch |
| Quay màn hình realtime | Chỉ cho demo thô; dễ rớt frame, KHÔNG dùng cho bản giao |

Yêu cầu: Node 18+, ffmpeg trong PATH (`ffmpeg -version`), `npm i -D playwright` (+ `npx playwright install chromium`).

## Chuẩn bị cảnh để chụp được

- Viewport cố định = kích thước output (vd 1920x1080), `deviceScaleFactor: 1` (2 nếu cần nét rồi scale xuống).
- Cảnh phải seek được: `window.seek(t)` (giây) và `window.duration` — xem recipe #10 trong `recipes.md`.
- Chờ font/ảnh tải xong trước khi chụp: `await page.evaluate(() => document.fonts.ready)`.
- Nền: nếu cần trong suốt (overlay) dùng `omitBackground: true` + PNG và xuất ProRes 4444 / WebM VP9 alpha; mặc định nền đặc.
- Không để cảnh chạy tự động bằng realtime; đặt `gsap.ticker.lagSmoothing(0)` và dùng timeline paused.

## Script Playwright: chụp frame

`render-frames.mjs`:
```js
import { chromium } from "playwright";
import { mkdirSync } from "node:fs";
import { pathToFileURL } from "node:url";
import path from "node:path";

const [,, input = "scene.html", out = "frames", fps = "30", w = "1920", h = "1080"] = process.argv;
mkdirSync(out, { recursive: true });

const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: +w, height: +h }, deviceScaleFactor: 1 });
await page.goto(pathToFileURL(path.resolve(input)).href);
await page.evaluate(() => document.fonts.ready);
await page.waitForFunction(() => typeof window.seek === "function" && window.duration > 0);

const duration = await page.evaluate(() => window.duration);
const total = Math.round(duration * +fps);
for (let i = 0; i < total; i++) {
  await page.evaluate((t) => window.seek(t), i / +fps);
  await page.screenshot({ path: `${out}/f_${String(i).padStart(5, "0")}.png` });
}
await browser.close();
console.log(`done: ${total} frames @ ${fps}fps (${duration}s)`);
```
Chạy: `node render-frames.mjs scene.html frames 30 1920 1080`

Mẹo tốc độ: `type: "jpeg", quality: 95` nhanh hơn PNG (mất alpha); chia frame cho nhiều page chạy song song; giảm độ phức tạp blur/shadow.

## ffmpeg: MP4 (H.264)

```bash
ffmpeg -y -framerate 30 -i frames/f_%05d.png \
  -c:v libx264 -pix_fmt yuv420p -crf 18 -preset slow -movflags +faststart out.mp4
```
- `yuv420p` bắt buộc để phát trên mọi trình duyệt/điện thoại; kích thước phải chẵn.
- Social: 1080x1920 (Reels/TikTok/Shorts), 1080x1350 (feed 4:5), 1080x1080; giữ `-crf 18–23`.
- Thêm nhạc: `-i music.mp3 -c:a aac -b:a 192k -shortest`; fade out: `-af "afade=t=out:st=<dur-1>:d=1"`.
- Chất lượng cao để chỉnh tiếp: `-c:v prores_ks -profile:v 3` (.mov); có alpha: `-profile:v 4444 -pix_fmt yuva444p10le`.

## ffmpeg: WebM (nhẹ, có alpha)

```bash
ffmpeg -y -framerate 30 -i frames/f_%05d.png -c:v libvpx-vp9 -pix_fmt yuva420p -b:v 0 -crf 30 out.webm
```

## ffmpeg: GIF chất lượng tốt (2 bước palette)

```bash
ffmpeg -y -framerate 30 -i frames/f_%05d.png \
  -vf "fps=15,scale=720:-1:flags=lanczos,split[a][b];[a]palettegen=stats_mode=diff[p];[b][p]paletteuse=dither=bayer:bayer_scale=4" \
  -loop 0 out.gif
```
- Giới hạn: fps ≤ 15, rộng ≤ 720 (README/chat: 480–600), thời lượng ngắn (≤ 6s) hoặc loop nhỏ.
- Dung lượng > vài MB thì giảm fps/kích thước/`max_colors=128` trong palettegen, hoặc đổi sang MP4/WebM trong `<video autoplay muted loop playsinline>`.
- Loop liền mạch: frame cuối khớp frame đầu (timeline kết thúc trước 1 frame so với trạng thái đầu); bỏ frame cuối trùng.

## Thay thế gọn: không lưu frame, pipe thẳng

```bash
node render-frames-pipe.mjs | ffmpeg -y -f image2pipe -framerate 30 -i - -c:v libx264 -pix_fmt yuv420p out.mp4
```
(script ghi buffer `page.screenshot()` ra `process.stdout`; tiết kiệm đĩa, khó debug hơn — dùng khi frame nhiều.)

## Remotion

```bash
npx create-video@latest          # chọn template Blank, TypeScript
npx remotion studio              # xem trước, scrub timeline
npx remotion render src/index.ts MyComp out/video.mp4 --codec=h264 --crf=18
npx remotion render src/index.ts MyComp out/clip.gif --every-nth-frame=2   # GIF
```
Mẫu component:
```tsx
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig, Easing } from "remotion";

export const Title: React.FC<{ text: string }> = ({ text }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const pop = spring({ frame, fps, config: { damping: 12 } });
  const opacity = interpolate(frame, [0, 12], [0, 1], { extrapolateRight: "clamp" });
  const y = interpolate(frame, [0, 20], [40, 0], { easing: Easing.out(Easing.cubic), extrapolateRight: "clamp" });
  return (
    <AbsoluteFill style={{ background: "#0b0b10", justifyContent: "center", alignItems: "center" }}>
      <h1 style={{ color: "#fff", fontSize: 120, opacity, transform: `translateY(${y}px) scale(${0.9 + 0.1 * pop})` }}>{text}</h1>
    </AbsoluteFill>
  );
};
```
Quy tắc Remotion: mọi chuyển động suy ra từ `useCurrentFrame()` (không CSS transition/animation, không `setTimeout`); dùng `<Sequence from durationInFrames>` cho cảnh, `<Series>` nối tiếp, `<Audio>` cho nhạc; `staticFile()` cho asset trong `public/`. Lưu ý license Remotion (miễn phí cho cá nhân/nhóm nhỏ, công ty lớn cần license) — kiểm tra trước khi dùng thương mại.

## Kiểm tra bản xuất

- `ffprobe -v error -show_entries stream=width,height,r_frame_rate,duration,pix_fmt -of default=nw=1 out.mp4`
- Xem lại file thật ở tốc độ 0.25x: không rớt frame, không nhảy đầu/cuối, chữ không vỡ, màu không lệch (banding ở gradient tối: thêm nhẹ noise/grain hoặc `-crf` thấp hơn).
- Dung lượng: MP4 web ≤ ~5MB cho clip 10s; poster tĩnh (frame đẹp nhất) kèm theo.
- Safe area cho social dọc: chừa ~120px trên, ~250px dưới cho UI nền tảng.
