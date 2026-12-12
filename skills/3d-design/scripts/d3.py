"""d3.py - công cụ 3D cho thiết kế (chỉ thư viện chuẩn).

  py d3.py iso     spec.json --out iso.svg          # hình khối isometric SVG (sơ đồ, minh hoạ, bố trí gian hàng)
  py d3.py inspect model.glb|gltf|obj|stl           # đếm tam giác, kích thước, vật liệu, cảnh báo cho web/AR/in 3D
  py d3.py texture label.html --wrap 0.045 0.13 --out label.png   # nhãn quấn trụ đúng tỉ lệ (Playwright + Edge)
  py d3.py render  scene.json --out out [--blender PATH] [--engine cycles|eevee] [--samples N]
                   [--turntable N] [--gif] [--preview]   # dựng cảnh sản phẩm bằng Blender và render

render cần Blender >= 4.2 (đã thử 5.2). Tìm theo: --blender, biến môi trường BLENDER, PATH, các thư mục cài thường gặp.
--gif / mp4 cho turntable cần ffmpeg trong PATH (hoặc biến FFMPEG).
"""
import argparse
import glob
import json
import math
import os
import shutil
import struct
import subprocess
import sys

for s in (sys.stdout, sys.stderr):
    try:
        s.reconfigure(encoding="utf-8")
    except Exception:
        pass

HERE = os.path.dirname(os.path.abspath(__file__))


# ---------------------------------------------------------------- iso
def _launch_browser(pw, **kw):
    """Mở Chromium qua Playwright: Edge -> Chrome -> Chromium của Playwright.
    Đặt biến DESIGN_BROWSER=<đường dẫn tới chrome/msedge/chromium> để chỉ định trình duyệt."""
    import os
    exe = os.environ.get("DESIGN_BROWSER")
    tries = ([{"executable_path": exe}] if exe else []) + [{"channel": "msedge"}, {"channel": "chrome"}, {}]
    err = None
    for t in tries:
        try:
            return pw.chromium.launch(**t, **kw)
        except Exception as e:  # thử trình duyệt kế tiếp
            err = e
    raise RuntimeError("Không mở được trình duyệt (Edge/Chrome/Chromium). Cài Edge hoặc Chrome, "
                       "hoặc chạy: python -m playwright install chromium, hoặc đặt DESIGN_BROWSER.\n" + str(err))


def hex_rgb(h):
    h = h.lstrip("#")
    return [int(h[i:i + 2], 16) for i in (0, 2, 4)]


def shade(h, f):
    r, g, b = hex_rgb(h)
    if f >= 1:
        return "#%02x%02x%02x" % tuple(round(c + (255 - c) * (f - 1)) for c in (r, g, b))
    return "#%02x%02x%02x" % tuple(round(c * f) for c in (r, g, b))


def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def order_boxes(boxes):
    """Thứ tự vẽ (xa trước). Người xem ở phía +X +Y +Z: A nằm sau B nếu A kết thúc trước khi B bắt đầu trên một trục.
    Sắp xếp tô-pô theo quan hệ này; hộp chồng lấn nhau (không tách được) thì theo tổng toạ độ tâm."""
    n = len(boxes)
    lo = [b["pos"] for b in boxes]
    hi = [[b["pos"][i] + b["size"][i] for i in range(3)] for b in boxes]
    eps = 1e-9

    def behind(i, j):
        return any(hi[i][k] <= lo[j][k] + eps for k in range(3))

    after = {i: set() for i in range(n)}  # i phải vẽ trước các j trong after[i]
    indeg = [0] * n
    for i in range(n):
        for j in range(n):
            if i != j and behind(i, j) and not behind(j, i):
                after[i].add(j)
                indeg[j] += 1
    key = lambda i: sum(lo[i][k] + hi[i][k] for k in range(3))
    ready = sorted([i for i in range(n) if indeg[i] == 0], key=key)
    out, done = [], set()
    while len(out) < n:
        if not ready:  # vòng lặp: lấy hộp chưa vẽ xa nhất
            ready = [min((i for i in range(n) if i not in done), key=key)]
        i = ready.pop(0)
        if i in done:
            continue
        done.add(i)
        out.append(boxes[i])
        for j in after[i]:
            indeg[j] -= 1
            if indeg[j] == 0 and j not in done:
                ready.append(j)
        ready.sort(key=key)
    return out


def cmd_iso(a):
    with open(a.spec, encoding="utf-8") as f:
        spec = json.load(f)
    u = spec.get("unit", 40)
    c30, s30 = math.cos(math.radians(30)), math.sin(math.radians(30))

    def P(x, y, z):
        return ((x - y) * c30 * u, (x + y) * s30 * u - z * u)

    boxes = spec.get("boxes", [])
    fs = spec.get("font_size", 15)
    polys, pts = [], []
    stroke = spec.get("stroke", "#1F2328")
    sw = spec.get("stroke_width", 1.2)
    for b in order_boxes(boxes):
        x, y, z = b["pos"]
        w, d, h = b["size"]
        col = b.get("color", "#9AA7B8")
        top = [P(x, y, z + h), P(x + w, y, z + h), P(x + w, y + d, z + h), P(x, y + d, z + h)]
        left = [P(x, y + d, z), P(x + w, y + d, z), P(x + w, y + d, z + h), P(x, y + d, z + h)]
        right = [P(x + w, y, z), P(x + w, y + d, z), P(x + w, y + d, z + h), P(x + w, y, z + h)]
        for face, f in ((left, 0.78), (right, 0.62), (top, 1.12)):
            pts += face
            d_ = "M" + " L".join(f"{px:.1f},{py:.1f}" for px, py in face) + " Z"
            polys.append(f'<path d="{d_}" fill="{shade(col, f)}" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"/>')
        if b.get("label"):  # vẽ ngay sau khối: khối gần hơn sẽ che nhãn của khối xa
            cx, cy = P(x + w / 2, y + d / 2, z + h)
            polys.append(f'<text x="{cx:.1f}" y="{cy + fs * 0.35:.1f}" font-size="{fs}" font-weight="600" text-anchor="middle" '
                         f'fill="{b.get("label_color", spec.get("label_color", "#1F2328"))}" paint-order="stroke" '
                         f'stroke="{shade(col, 1.12)}" stroke-width="3">{esc(b["label"])}</text>')
    if not pts:
        raise SystemExit("spec không có boxes")
    minx, maxx = min(p[0] for p in pts), max(p[0] for p in pts)
    miny, maxy = min(p[1] for p in pts), max(p[1] for p in pts)
    pad = spec.get("padding", 40)
    title = spec.get("title", "")
    th = fs * 2.2 if title else 0
    W, H = maxx - minx + 2 * pad, maxy - miny + 2 * pad + th
    ox, oy = pad - minx, pad - miny + th
    font = spec.get("font", "'Be Vietnam Pro', 'Segoe UI', Arial, sans-serif")
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W:.0f} {H:.0f}" width="{W:.0f}" height="{H:.0f}" font-family="{esc(font)}">',
           f"<title>{esc(title or 'Sơ đồ isometric')}</title>",
           f"<desc>{esc(', '.join(b.get('label', '') for b in boxes if b.get('label')))}</desc>"]
    if spec.get("background"):
        out.append(f'<rect width="100%" height="100%" fill="{spec["background"]}"/>')
    if title:
        out.append(f'<text x="{pad}" y="{pad * 0.5 + fs * 1.4:.0f}" font-size="{fs * 1.4:.0f}" font-weight="700" fill="{stroke}">{esc(title)}</text>')
    out.append(f'<g transform="translate({ox:.1f},{oy:.1f})">')
    out += polys
    out.append("</g></svg>")
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    with open(a.out, "w", encoding="utf-8") as f:
        f.write("\n".join(out))
    print(f"Đã ghi {a.out} ({W:.0f} x {H:.0f} px, {len(boxes)} khối)")


# ---------------------------------------------------------------- inspect
def fmt(n):
    return f"{n:,}".replace(",", ".")


def size_report(mn, mx):
    s = [mx[i] - mn[i] for i in range(3)]
    return s


def inspect_obj(path):
    v = vt = vn = 0
    tris = 0
    mats, mtllibs = set(), []
    mn, mx = [1e30] * 3, [-1e30] * 3
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            if line.startswith("v "):
                p = [float(t) for t in line.split()[1:4]]
                v += 1
                for i in range(3):
                    mn[i], mx[i] = min(mn[i], p[i]), max(mx[i], p[i])
            elif line.startswith("vt "):
                vt += 1
            elif line.startswith("vn "):
                vn += 1
            elif line.startswith("f "):
                tris += max(len(line.split()) - 3, 0)
            elif line.startswith("usemtl "):
                mats.add(line.split(None, 1)[1].strip())
            elif line.startswith("mtllib "):
                mtllibs.append(line.split(None, 1)[1].strip())
    tex = []
    for lib in mtllibs:
        lp = os.path.join(os.path.dirname(path), lib)
        if os.path.exists(lp):
            with open(lp, encoding="utf-8", errors="replace") as f:
                for line in f:
                    if line.strip().lower().startswith("map_"):
                        tex.append(line.split()[-1])
        else:
            tex.append(f"(thiếu file {lib})")
    return dict(fmt="OBJ", vertices=v, triangles=tris, has_uv=vt > 0, has_normals=vn > 0,
                materials=sorted(mats), textures=tex, bounds=(mn, mx) if v else None, units="không ghi (thường là mét hoặc mm)",
                up=1, up_note="OBJ thường xuất Y lên (mặc định Blender); nếu xuất Z lên thì đọc trục Z")


def inspect_stl(path):
    with open(path, "rb") as f:
        data = f.read()
    mn, mx = [1e30] * 3, [-1e30] * 3
    tris = 0
    binary = len(data) >= 84 and 84 + 50 * struct.unpack("<I", data[80:84])[0] == len(data)
    if binary:
        n = struct.unpack("<I", data[80:84])[0]
        tris = n
        for k in range(n):
            o = 84 + 50 * k + 12
            for j in range(3):
                p = struct.unpack("<3f", data[o + 12 * j:o + 12 * j + 12])
                for i in range(3):
                    mn[i], mx[i] = min(mn[i], p[i]), max(mx[i], p[i])
    else:
        for line in data.decode("utf-8", "replace").splitlines():
            t = line.split()
            if t and t[0] == "vertex":
                p = [float(x) for x in t[1:4]]
                for i in range(3):
                    mn[i], mx[i] = min(mn[i], p[i]), max(mx[i], p[i])
            elif t and t[0] == "facet":
                tris += 1
    return dict(fmt="STL " + ("nhị phân" if binary else "ASCII"), vertices=tris * 3, triangles=tris, has_uv=False, has_normals=True,
                materials=[], textures=[], bounds=(mn, mx) if tris else None, units="không ghi (in 3D thường là mm)", up=2)


def inspect_gltf(path):
    ext = os.path.splitext(path)[1].lower()
    bin_chunk = None
    if ext == ".glb":
        with open(path, "rb") as f:
            data = f.read()
        magic, ver, length = struct.unpack("<4sII", data[:12])
        if magic != b"glTF":
            raise SystemExit("Không phải GLB hợp lệ")
        off = 12
        js = None
        while off < len(data):
            clen, ctype = struct.unpack("<I4s", data[off:off + 8])
            chunk = data[off + 8:off + 8 + clen]
            if ctype == b"JSON":
                js = json.loads(chunk.decode("utf-8"))
            elif ctype == b"BIN\x00":
                bin_chunk = chunk
            off += 8 + clen
        g = js
    else:
        with open(path, encoding="utf-8") as f:
            g = json.load(f)
    acc = g.get("accessors", [])
    tris = verts = 0
    has_uv = has_n = True
    mn, mx = [1e30] * 3, [-1e30] * 3

    def mat_of(n):
        if "matrix" in n:
            m = n["matrix"]  # cột chính
            return [[m[c * 4 + r] for c in range(4)] for r in range(4)]
        tx, ty, tz = n.get("translation", [0, 0, 0])
        qx, qy, qz, qw = n.get("rotation", [0, 0, 0, 1])
        sx, sy, sz = n.get("scale", [1, 1, 1])
        R = [[1 - 2 * (qy * qy + qz * qz), 2 * (qx * qy - qz * qw), 2 * (qx * qz + qy * qw)],
             [2 * (qx * qy + qz * qw), 1 - 2 * (qx * qx + qz * qz), 2 * (qy * qz - qx * qw)],
             [2 * (qx * qz - qy * qw), 2 * (qy * qz + qx * qw), 1 - 2 * (qx * qx + qy * qy)]]
        return [[R[0][0] * sx, R[0][1] * sy, R[0][2] * sz, tx], [R[1][0] * sx, R[1][1] * sy, R[1][2] * sz, ty],
                [R[2][0] * sx, R[2][1] * sy, R[2][2] * sz, tz], [0, 0, 0, 1]]

    def mul(A, B):
        return [[sum(A[i][k] * B[k][j] for k in range(4)) for j in range(4)] for i in range(4)]

    nodes = g.get("nodes", [])
    world_of_mesh = {}  # mesh index -> danh sách ma trận thế giới

    def walk(i, M):
        n = nodes[i]
        W = mul(M, mat_of(n))
        if "mesh" in n:
            world_of_mesh.setdefault(n["mesh"], []).append(W)
        for c in n.get("children", []):
            walk(c, W)

    I4 = [[1 if i == j else 0 for j in range(4)] for i in range(4)]
    scenes = g.get("scenes", [])
    roots = scenes[g.get("scene", 0)].get("nodes", []) if scenes else range(len(nodes))
    for r_ in roots:
        walk(r_, I4)
    for mi, m in enumerate(g.get("meshes", [])):
        for p in m.get("primitives", []):
            at = p.get("attributes", {})
            pa = acc[at["POSITION"]] if "POSITION" in at else None
            if pa:
                verts += pa.get("count", 0)
                if "min" in pa and "max" in pa:
                    lo, hi = pa["min"], pa["max"]
                    for W in world_of_mesh.get(mi, [I4]):
                        for cx in (lo[0], hi[0]):
                            for cy in (lo[1], hi[1]):
                                for cz in (lo[2], hi[2]):
                                    q = [W[i][0] * cx + W[i][1] * cy + W[i][2] * cz + W[i][3] for i in range(3)]
                                    for i in range(3):
                                        mn[i], mx[i] = min(mn[i], q[i]), max(mx[i], q[i])
            if "TEXCOORD_0" not in at:
                has_uv = False
            if "NORMAL" not in at:
                has_n = False
            mode = p.get("mode", 4)
            if "indices" in p:
                n = acc[p["indices"]].get("count", 0)
            else:
                n = pa.get("count", 0) if pa else 0
            tris += n // 3 if mode == 4 else max(n - 2, 0)
    imgs = []
    for im in g.get("images", []):
        nm = im.get("uri") or im.get("name") or f"ảnh nhúng ({im.get('mimeType', '?')})"
        if bin_chunk is not None and "bufferView" in im:
            bv = g["bufferViews"][im["bufferView"]]
            nm += f", {fmt(round(bv.get('byteLength', 0) / 1024))} KB"
            raw = bin_chunk[bv.get("byteOffset", 0):bv.get("byteOffset", 0) + 32]
            if raw[:8] == b"\x89PNG\r\n\x1a\n":
                w, h = struct.unpack(">II", raw[16:24])
                nm += f", {w}x{h}"
        imgs.append(nm)
    ext_used = g.get("extensionsUsed", [])
    return dict(fmt="glTF " + g.get("asset", {}).get("version", "?") + (" (GLB)" if ext == ".glb" else ""), vertices=verts, triangles=tris,
                has_uv=has_uv, has_normals=has_n, materials=[m.get("name", "?") for m in g.get("materials", [])], textures=imgs,
                bounds=(mn, mx) if verts else None, units="mét (chuẩn glTF)", up=1, extensions=ext_used,
                animations=len(g.get("animations", [])), nodes=len(g.get("nodes", [])))


def cmd_inspect(a):
    path = a.model
    ext = os.path.splitext(path)[1].lower()
    if ext == ".obj":
        r = inspect_obj(path)
    elif ext == ".stl":
        r = inspect_stl(path)
    elif ext in (".gltf", ".glb"):
        r = inspect_gltf(path)
    else:
        raise SystemExit("Hỗ trợ: .obj .stl .gltf .glb (FBX/ USDZ: mở trong Blender rồi xuất glTF để kiểm)")
    fsz = os.path.getsize(path)
    print(f"{os.path.basename(path)}  -  {r['fmt']}, {fmt(round(fsz / 1024))} KB")
    print(f"  Tam giác: {fmt(r['triangles'])}   Đỉnh: {fmt(r['vertices'])}")
    warn, err = [], []
    if r["bounds"]:
        mn, mx = r["bounds"]
        s = size_report(mn, mx)
        up = r.get("up", 2)
        ax = "XYZ"
        hz = [i for i in range(3) if i != up]
        print(f"  Kích thước: {s[0]:.4g} x {s[1]:.4g} x {s[2]:.4g} (X x Y x Z; đơn vị: {r['units']})")
        print(f"  Trục lên {ax[up]}: cao {s[up]:.4g}, mặt bằng {s[hz[0]]:.4g} x {s[hz[1]]:.4g}" + (f"  ({r['up_note']})" if r.get("up_note") else ""))
        big = max(s)
        if "mét" in r["units"]:
            if big > 50:
                warn.append(f"Cạnh lớn nhất {big:.4g} m: có thể xuất nhầm từ mm/cm (AR sẽ hiện vật khổng lồ).")
            if big < 0.005:
                warn.append(f"Cạnh lớn nhất {big:.4g} m: quá nhỏ, có thể sai đơn vị.")
        tol = big * 0.02
        cen = [(mn[i] + mx[i]) / 2 for i in hz]
        print(f"  Đáy ({ax[up]} nhỏ nhất) = {mn[up]:.4g}; tâm mặt bằng = {cen[0]:.4g}, {cen[1]:.4g}")
        if abs(mn[up]) > tol or max(abs(c) for c in cen) > big * 0.1:
            warn.append(f"Gốc không ở tâm đáy (đáy {ax[up]} = {mn[up]:.4g}): AR/ web viewer đặt vật lơ lửng hoặc lệch; đặt gốc ở tâm đáy trước khi xuất.")
    print(f"  UV: {'có' if r['has_uv'] else 'KHÔNG'}   Pháp tuyến: {'có' if r['has_normals'] else 'KHÔNG'}")
    if r["materials"]:
        print(f"  Vật liệu ({len(r['materials'])}): {', '.join(r['materials'][:12])}")
    if r["textures"]:
        print(f"  Texture ({len(r['textures'])}):")
        for t in r["textures"][:20]:
            print("   -", t)
    for k in ("extensions", "animations", "nodes"):
        if r.get(k):
            print(f"  {k}: {r[k]}")
    t = r["triangles"]
    target = a.target
    budgets = {"web": 100_000, "ar": 100_000, "mobile": 50_000, "hero": 500_000, "print3d": 2_000_000}
    if target in budgets and t > budgets[target]:
        warn.append(f"{fmt(t)} tam giác vượt ngân sách gợi ý cho '{target}' ({fmt(budgets[target])}): giảm lưới (Decimate) hoặc nướng chi tiết vào normal map.")
    if target in ("web", "ar", "mobile") and fsz > 10 * 1024 * 1024:
        warn.append(f"File {fsz / 1048576:.1f} MB: web/AR nên < 5-10 MB (nén Draco/ meshopt, texture KTX2/ WebP, giảm 2048 -> 1024).")
    if not r["has_uv"] and r["textures"]:
        err.append("Có texture nhưng thiếu UV.")
    if not r["has_uv"] and target in ("web", "ar", "mobile", "hero"):
        warn.append("Thiếu UV: không dán được nhãn/ texture.")
    if not r["has_normals"]:
        warn.append("Thiếu pháp tuyến: bóng đổ bề mặt có thể bị gãy/ phẳng.")
    if target == "ar" and r["fmt"].startswith("glTF") is False:
        warn.append("AR: Android dùng GLB, iOS Quick Look dùng USDZ; xuất từ Blender.")
    if target == "print3d":
        warn.append("In 3D: kiểm lưới kín (manifold), độ dày thành >= 1-2 mm, đơn vị mm - script không kiểm được kín/ thủng; dùng 3D-Print Toolbox của Blender.")
    for e in err:
        print("  LỖI:", e)
    for w in warn:
        print("  CẢNH BÁO:", w)
    if not err and not warn:
        print("  OK cho mục tiêu", target)
    return 1 if err else 0


# ---------------------------------------------------------------- texture
def cmd_texture(a):
    """HTML/SVG -> PNG cho nhãn/ texture. --wrap R H: nhãn quấn quanh trụ bán kính R, cao H (mét) -> tỉ lệ 2πR : H."""
    if a.wrap:
        R, H = a.wrap
        w = a.width
        h = round(w * H / (2 * math.pi * R))
        print(f"Nhãn quấn: chu vi {2 * math.pi * R * 1000:.1f} mm x cao {H * 1000:.1f} mm -> {w} x {h} px; "
              f"mặt nhìn thấy từ trước ~ 1/3 chiều ngang ở giữa (u 0,33-0,67)")
    else:
        w, h = a.size
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        raise SystemExit("Cần: py -m pip install playwright (dùng Microsoft Edge có sẵn)")
    url = "file:///" + os.path.abspath(a.src).replace("\\", "/")
    with sync_playwright() as p:
        b = _launch_browser(p, args=["--allow-file-access-from-files"])
        pg = b.new_page(viewport={"width": w, "height": h})
        pg.goto(url + f"?w={w}&h={h}")
        pg.wait_for_timeout(400)
        pg.evaluate("document.fonts.ready")
        pg.screenshot(path=a.out, clip={"x": 0, "y": 0, "width": w, "height": h})
        b.close()
    print(f"Đã ghi {a.out} ({w} x {h})")


# ---------------------------------------------------------------- render
def find_blender(arg):
    cands = [arg, os.environ.get("BLENDER"), shutil.which("blender"), shutil.which("blender.exe")]
    pats = [r"C:\Program Files\Blender Foundation\Blender*\blender.exe",
            os.path.expanduser(r"~\AppData\Local\Programs\Blender Foundation\Blender*\blender.exe"),
            r"C:\Program Files (x86)\Steam\steamapps\common\Blender\blender.exe",
            "/Applications/Blender.app/Contents/MacOS/Blender", "/usr/bin/blender", "/snap/bin/blender"]
    for p in pats:
        cands += sorted(glob.glob(p), reverse=True)
    for c in cands:
        if c and os.path.isfile(c):
            return c
    raise SystemExit("Không tìm thấy Blender. Cài Blender (blender.org) hoặc chỉ đường dẫn: --blender PATH / biến BLENDER.")


def find_ffmpeg():
    c = os.environ.get("FFMPEG") or shutil.which("ffmpeg")
    if c:
        return c
    hits = glob.glob(os.path.expanduser(r"~\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg*\*\bin\ffmpeg.exe"))
    return hits[0] if hits else None


def cmd_render(a):
    with open(a.spec, encoding="utf-8") as f:
        spec = json.load(f)
    if a.engine:
        spec["engine"] = a.engine
    if a.samples:
        spec["samples"] = a.samples
    if a.turntable:
        spec["turntable"] = {"frames": a.turntable}
    if a.preview:  # nháp nhanh
        spec["samples"] = min(spec.get("samples", 96), 24)
        r = spec.get("resolution", [1600, 1600])
        spec["resolution"] = [r[0] // 2, r[1] // 2]
    os.makedirs(a.out, exist_ok=True)
    # spec tạm cạnh spec gốc để đường dẫn tương đối (ảnh nhãn, model) vẫn đúng
    tmp = os.path.join(os.path.dirname(os.path.abspath(a.spec)), "._render_spec.json")
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(spec, f, ensure_ascii=False)
    bl = find_blender(a.blender)
    print("Blender:", bl)
    cmd = [bl, "-b", "--factory-startup", "-noaudio", "-P", os.path.join(HERE, "blender_scene.py"), "--", tmp, os.path.abspath(a.out)]
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    finally:
        try:
            os.remove(tmp)
        except OSError:
            pass
    log = p.stdout + p.stderr
    with open(os.path.join(a.out, "blender.log"), "w", encoding="utf-8") as f:
        f.write(log)
    for line in log.splitlines():
        if line.startswith("[scene]") or "Error" in line or "Traceback" in line:
            print(" ", line)
    if p.returncode != 0 or "Traceback" in log:
        print("Render lỗi, xem", os.path.join(a.out, "blender.log"))
        return 1
    if spec.get("turntable") and (a.gif or a.mp4):
        ff = find_ffmpeg()
        if not ff:
            print("Không có ffmpeg: bỏ qua GIF/MP4")
            return 0
        fps = spec["turntable"].get("fps", 12)
        src = os.path.join(a.out, "turn_%03d.png")
        if a.gif:
            g = os.path.join(a.out, "turntable.gif")
            subprocess.run([ff, "-y", "-loglevel", "error", "-framerate", str(fps), "-i", src, "-vf",
                            "scale=720:-1:flags=lanczos,split[a][b];[a]palettegen=stats_mode=diff[p];[b][p]paletteuse=dither=sierra2_4a",
                            "-loop", "0", g], check=True)
            print("GIF:", g)
        if a.mp4:
            m = os.path.join(a.out, "turntable.mp4")
            subprocess.run([ff, "-y", "-loglevel", "error", "-framerate", str(fps), "-stream_loop", "2", "-i", src,
                            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-vf", "pad=ceil(iw/2)*2:ceil(ih/2)*2", m], check=True)
            print("MP4:", m)
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    p = sp.add_parser("iso")
    p.add_argument("spec")
    p.add_argument("--out", default="iso.svg")
    p = sp.add_parser("inspect")
    p.add_argument("model")
    p.add_argument("--target", default="web", choices=["web", "ar", "mobile", "hero", "print3d"])
    p = sp.add_parser("texture")
    p.add_argument("src")
    p.add_argument("--out", default="label.png")
    p.add_argument("--wrap", type=float, nargs=2, metavar=("R", "H"))
    p.add_argument("--width", type=int, default=2048)
    p.add_argument("--size", type=int, nargs=2, default=[2048, 2048])
    p = sp.add_parser("render")
    p.add_argument("spec")
    p.add_argument("--out", default="out")
    p.add_argument("--blender")
    p.add_argument("--engine", choices=["cycles", "eevee"])
    p.add_argument("--samples", type=int)
    p.add_argument("--turntable", type=int)
    p.add_argument("--gif", action="store_true")
    p.add_argument("--mp4", action="store_true")
    p.add_argument("--preview", action="store_true")
    a = ap.parse_args()
    sys.exit({"iso": cmd_iso, "inspect": cmd_inspect, "texture": cmd_texture, "render": cmd_render}[a.cmd](a) or 0)


if __name__ == "__main__":
    main()
