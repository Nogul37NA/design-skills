/* scene-runtime.js — khung chung cho mọi thiết kế ảnh/motion trong bộ skill design
 *
 * Một file HTML gọi Scene({...}) một lần. Runtime lo phần lặp lại mà trước đây mỗi dự án tự chép:
 *   - Khung (stage) đúng pixel cho từng định dạng, tự co cho vừa cửa sổ khi xem trước.
 *   - Tham số URL:  ?format=story|post|…   ?theme=…   ?t=giây   ?export   ?debug (safe zone + đồng hồ)
 *   - Hợp đồng xuất: window.seek(t), window.duration, window.fps, window.scene (cấu hình), window.sceneReady (Promise)
 *   - Phát lặp, Space dừng/chạy, ← → tua 0.1s (Shift: 1s), tôn trọng prefers-reduced-motion.
 *
 * Cấu hình:
 *   Scene({
 *     duration: 8, fps: 30,
 *     poster: 6.5,                       // giây dùng làm ảnh tĩnh / ảnh bìa
 *     loopGap: .6,                       // nghỉ giữa hai vòng khi xem trước
 *     formats: { story: [1080, 1920], post: [1080, 1350] },   // định dạng đầu tiên là mặc định
 *     themes: ['', 'kem'],               // '' = theme mặc định; theme khác thêm class t-<tên> vào <body>
 *     safe: { story: { top: 250, bottom: 340, left: 60, right: 60 }, post: 60 },
 *     params: { from: 'mô tả' },          // tham số cá nhân hoá qua URL (?from=…); design.py export --set from=…
 *     setup({ w, h, format, theme, stage }) {},   // chạy một lần sau khi khung đã đúng kích thước
 *     render(t, info) {},                          // vẽ khung hình tại thời điểm t (giây) — phải tất định
 *   });
 *
 * HTML cần có <div class="stage">…</div>. Mọi thứ của thiết kế nằm trong .stage.
 */
(function () {
  const css = `
    html,body{margin:0;height:100%;overflow:hidden;background:#141414;}
    .stage{position:absolute;left:50%;top:50%;width:var(--w);height:var(--h);overflow:hidden;
      transform:translate(-50%,-50%) scale(var(--fit,1));transform-origin:50% 50%;}
    body.export .stage{left:0;top:0;transform:none;}
    .scene-safe{position:absolute;pointer-events:none;outline:2px dashed rgba(0,255,170,.85);z-index:9998;}
    .scene-clock{position:fixed;left:12px;bottom:12px;font:13px/1.2 ui-monospace,Consolas,monospace;color:#9f9;
      background:rgba(0,0,0,.6);padding:6px 9px;border-radius:4px;z-index:9999;}`;

  const clamp = (v, a, b) => Math.min(b, Math.max(a, v));

  window.Scene = function Scene(cfg) {
    const q = new URLSearchParams(location.search);
    const formats = cfg.formats || { default: [cfg.width || 1080, cfg.height || 1920] };
    const names = Object.keys(formats);
    const format = names.includes(q.get('format')) ? q.get('format') : names[0];
    const [w, h] = formats[format];
    const themes = cfg.themes || [''];
    const theme = q.get('theme') || themes[0] || '';
    const duration = cfg.duration || 0, fps = cfg.fps || 30;
    const poster = cfg.poster ?? duration;
    const exporting = q.has('export');
    const debug = q.has('debug');

    const style = document.createElement('style');
    style.textContent = css;
    document.head.prepend(style);

    const body = document.body, root = document.documentElement;
    body.dataset.format = format;
    if (theme) body.classList.add('t-' + theme);
    if (exporting) body.classList.add('export');
    root.style.setProperty('--w', w + 'px');
    root.style.setProperty('--h', h + 'px');
    const stage = document.querySelector('.stage');
    if (!stage) throw new Error('Scene: thiếu <div class="stage">');

    const fit = () => root.style.setProperty('--fit', Math.min(innerWidth / w, innerHeight / h));
    fit(); addEventListener('resize', fit);

    // Safe zone: số = cùng một lề cho 4 cạnh; object = từng cạnh
    let safe = (cfg.safe || {})[format] ?? 0;
    if (typeof safe === 'number') safe = { top: safe, bottom: safe, left: safe, right: safe };
    safe = { top: 0, bottom: 0, left: 0, right: 0, ...safe };

    const info = { w, h, format, theme, stage, safe, duration, fps };
    window.scene = { formats, themes, duration, fps, poster, format, theme, w, h, safe, params: cfg.params || {},
                     name: cfg.name || document.title };
    window.duration = duration;
    window.fps = fps;

    let clock = null;
    if (debug) {
      const s = document.createElement('div');
      s.className = 'scene-safe';
      Object.assign(s.style, { left: safe.left + 'px', top: safe.top + 'px',
        width: (w - safe.left - safe.right) + 'px', height: (h - safe.top - safe.bottom) + 'px' });
      stage.appendChild(s);
      clock = document.createElement('div');
      clock.className = 'scene-clock';
      body.appendChild(clock);
    }

    let current = 0;
    window.seek = t => {
      current = clamp(+t || 0, 0, duration);
      cfg.render(current, info);
      if (clock) clock.textContent = `${format} ${w}×${h}${theme ? ' · ' + theme : ''} · t=${current.toFixed(2)}s / ${duration}s`;
      return current;
    };

    window.sceneReady = (async () => {
      if (document.fonts) {
        // Nạp trước font cho đúng từng ký tự đang có trên trang (Google Fonts chia font theo bộ ký tự:
        // không nạp sẵn thì chữ có dấu như "Đ" có thể bị vẽ bằng font dự phòng lúc xuất)
        const walker = document.createTreeWalker(stage, NodeFilter.SHOW_TEXT), loads = [];
        for (let n; (n = walker.nextNode());) {
          if (!n.textContent.trim()) continue;
          const s = getComputedStyle(n.parentElement);
          loads.push(document.fonts.load(`${s.fontStyle} ${s.fontWeight} 16px ${s.fontFamily}`, n.textContent).catch(() => {}));
        }
        await Promise.all(loads);
        await document.fonts.ready;
      }
      if (cfg.setup) await cfg.setup(info);
      window.seek(q.has('t') ? +q.get('t') : (exporting ? poster : 0));
      return true;
    })();

    window.sceneReady.then(() => {
      const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
      if (exporting || q.has('t') || reduce || !duration) { if (reduce && !exporting) window.seek(poster); return; }
      const cycle = duration + (cfg.loopGap ?? 0);
      let t0 = performance.now(), paused = false;
      addEventListener('keydown', e => {
        if (e.code === 'Space') { paused = !paused; t0 = performance.now() - current * 1000; e.preventDefault(); }
        if (e.code === 'ArrowLeft' || e.code === 'ArrowRight') {
          paused = true;
          window.seek(current + (e.code === 'ArrowLeft' ? -1 : 1) * (e.shiftKey ? 1 : .1));
        }
      });
      (function loop(now) {
        if (!paused) window.seek(((now - t0) / 1000) % cycle);
        requestAnimationFrame(loop);
      })(performance.now());
    });
  };
})();
