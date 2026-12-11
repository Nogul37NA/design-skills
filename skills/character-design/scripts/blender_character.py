"""blender_character.py - chạy BÊN TRONG Blender: dựng mascot 3D từ spec (do charkit.py render3d tạo), gắn khung xương,
đặt dáng, render 4 góc + các dáng, xoay 360° (tuỳ chọn), xuất GLB (có rig + hoạt ảnh vẫy tay), STL in 3D (tuỳ chọn), .blend.

    blender -b --factory-startup -P blender_character.py -- spec.json ./out

Đã thử với Blender 5.2; dùng API ổn định từ 4.2. Nhân vật nhìn về -Y, chân chạm Z = 0, +X là bên TRÁI nhân vật.
"""
import json
import math
import os
import sys

import bpy
import bmesh
from mathutils import Matrix, Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
S = json.load(open(argv[0], encoding="utf-8"))
OUT = argv[1] if len(argv) > 1 else "out3d"
os.makedirs(OUT, exist_ok=True)
G = S["geo"]
T = S["T"]
U = S["height_m"] / T  # mét mỗi đơn vị đầu
C = S["colors"]


def log(*a):
    print("[char]", *a, flush=True)


bpy.ops.wm.read_factory_settings(use_empty=True)
SC = bpy.context.scene
COLL = SC.collection


def hex_lin(h):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple((x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4) for x in c) + (1.0,)


def setin(node, names, val):
    for n in names:
        if n in node.inputs:
            node.inputs[n].default_value = val
            return True
    return False


MATS = {}


def mat(key, rough=None, emit=False):
    k = (key, rough, emit)
    if k in MATS:
        return MATS[k]
    col = C.get(key, key) if not key.startswith("#") else key
    m = bpy.data.materials.new(f"m_{key}")
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = hex_lin(col)
    style = S.get("material", "clay")
    r = rough if rough is not None else (0.62 if style == "clay" else 0.28)
    b.inputs["Roughness"].default_value = r
    setin(b, ["Specular IOR Level", "Specular"], 0.35 if style == "clay" else 0.5)
    if style == "clay" and not emit and key not in ("eye", "line", "mouth"):
        setin(b, ["Subsurface Weight", "Subsurface"], 0.04)
        setin(b, ["Subsurface Radius"], (0.08, 0.04, 0.03))
        setin(b, ["Subsurface Scale"], 0.05 * U * 10)
    if style == "plastic":
        setin(b, ["Coat Weight", "Clearcoat"], 0.35)
    if emit:
        setin(b, ["Emission Color", "Emission"], hex_lin(col))
        setin(b, ["Emission Strength"], 3.0)
    MATS[k] = m
    return m


PARTS = []  # (object, bone)


def to_obj(name, bm, m, bone, smooth=True):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    COLL.objects.link(ob)
    me.materials.append(m)
    PARTS.append((ob, bone))
    return ob


def V(x, y, z):
    return Vector((x * U, y * U, z * U))


def ellipsoid(name, center, radii, m, bone, rotm=None, seg=32, ring=16):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=ring, radius=1.0)
    M = Matrix.Diagonal((radii[0] * U, radii[1] * U, radii[2] * U, 1.0))
    if rotm is not None:
        M = rotm.to_4x4() @ M
    bmesh.ops.transform(bm, matrix=Matrix.Translation(center) @ M, verts=bm.verts)
    return to_obj(name, bm, m, bone)


def capsule(name, a, b, r, m, bone):
    """a, b: Vector (mét); r: đơn vị đầu."""
    bm = bmesh.new()
    d = b - a
    L = max(d.length, 1e-5)
    q = d.normalized().to_track_quat("Z", "Y")
    M = Matrix.Translation((a + b) / 2) @ q.to_matrix().to_4x4()
    bmesh.ops.create_cone(bm, cap_ends=False, cap_tris=False, segments=24, radius1=r * U, radius2=r * U, depth=L, matrix=M)
    for p in (a, b):
        bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=12, radius=r * U, matrix=Matrix.Translation(p))
    return to_obj(name, bm, m, bone)


def lathe(name, prof, m, bone, sy=1.0, seg=40):
    """prof: [(r, z)] đơn vị đầu, từ dưới lên; sy: hệ số sâu theo trục Y."""
    bm = bmesh.new()
    rings = []
    for r, z in prof:
        ring = [bm.verts.new((r * U * math.cos(2 * math.pi * i / seg), r * U * sy * math.sin(2 * math.pi * i / seg), z * U)) for i in range(seg)]
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        for i in range(seg):
            bm.faces.new((a[i], a[(i + 1) % seg], b[(i + 1) % seg], b[i]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bm.normal_update()
    return to_obj(name, bm, m, bone)


def cone(name, base, r1, r2, depth, m, bone, rotm=None, sy=1.0, cap=True):
    bm = bmesh.new()
    M = Matrix.Diagonal((1, sy, 1, 1)) @ Matrix.Translation((0, 0, depth * U / 2))
    if rotm is not None:
        M = rotm.to_4x4() @ M
    bmesh.ops.create_cone(bm, cap_ends=cap, cap_tris=False, segments=40, radius1=r1 * U, radius2=max(r2 * U, 1e-5), depth=depth * U,
                          matrix=Matrix.Translation(base) @ M)
    return to_obj(name, bm, m, bone)


def dome(name, center, radii, cut_z, m, bone):
    """Nửa trên ellipsoid, cắt ở cut_z (mét)."""
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=40, v_segments=20, radius=1.0)
    bmesh.ops.transform(bm, matrix=Matrix.Translation(center) @ Matrix.Diagonal((radii[0] * U, radii[1] * U, radii[2] * U, 1)), verts=bm.verts)
    geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
    bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, cut_z), plane_no=(0, 0, 1), clear_inner=True)
    return to_obj(name, bm, m, bone)


def curve(name, pts, r, m, bone):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = r * U
    cu.bevel_resolution = 4
    cu.use_fill_caps = True
    sp = cu.splines.new("POLY")
    sp.points.add(len(pts) - 1)
    for p_, v in zip(sp.points, pts):
        p_.co = (v.x, v.y, v.z, 1)
    ob = bpy.data.objects.new(name, cu)
    COLL.objects.link(ob)
    cu.materials.append(m)
    # chuyển thành lưới để xuất GLB/ STL
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    bpy.data.objects.remove(ob)
    o2 = bpy.data.objects.new(name, me)
    COLL.objects.link(o2)
    if not me.materials:
        me.materials.append(m)
    PARTS.append((o2, bone))
    return o2


# ---------- đầu: điểm trên mặt ellipsoid ----------
HRX, HRY, HRZ = G["rx"], G["rx"] * 0.95, 0.5
HCZ = G["hcy"]


def head_pt(phi, zrel, lift=0.0):
    """phi độ (+ về +X), zrel: cao so với tâm đầu (đơn vị đầu). Trả (điểm mét, pháp tuyến)."""
    sl = max(-0.98, min(0.98, zrel / HRZ))
    cl = math.sqrt(1 - sl * sl)
    a = math.radians(phi)
    x, y, z = HRX * cl * math.sin(a), -HRY * cl * math.cos(a), HRZ * sl
    n = Vector((x / HRX ** 2, y / HRY ** 2, z / HRZ ** 2)).normalized()
    return V(x, y, z + HCZ) + n * lift * U, n


def facing(n):
    return n.to_track_quat("-Y", "Z").to_matrix()


# ---------- dựng ----------
k = G["k"]
a1, a2, r = G["a1"], G["a2"], G["r"]
yt, yb = G["yt"], G["yb"]
DEPTH = 0.88

prof = []
for i in range(25):
    t = i / 24
    base = a2 + (a1 - a2) * t ** 1.3
    rnd = (1 - abs(2 * t - 1) ** 2.6) ** (1 / 2.6)
    prof.append((max(base * rnd, 0.015), yb + t * (yt - yb)))
lathe("torso", prof, mat("body"), "spine", sy=DEPTH)


def torso_r(z):
    t = max(0, min(1, (z - yb) / (yt - yb)))
    base = a2 + (a1 - a2) * t ** 1.3
    return base * (1 - abs(2 * t - 1) ** 2.6) ** (1 / 2.6)


if k > 0.05:
    capsule("neck", V(0, 0, G["chin"] + 0.1), V(0, 0, yt - 0.05), G["rx"] * 0.3, mat("body"), "spine")
_hd = ellipsoid("head", V(0, 0, HCZ), (HRX, HRY, HRZ), mat("body"), "head", seg=48, ring=24)
FACE = S.get("face") or {}
if FACE.get("shape") == "oval":
    for v in _hd.data.vertices:
        zr = (v.co.z - HCZ * U) / (HRZ * U)
        if zr < 0:
            f = 1 - float(FACE.get("jaw", 0.2)) * (-zr) ** 1.6
            v.co.x *= f
            v.co.y *= f
if FACE.get("nose"):
    _ey = G["eye_y"] - HCZ
    capsule("nosebump.b", head_pt(0, _ey + 0.03, -0.035)[0], head_pt(0, _ey - 0.12, 0.02)[0], 0.027, mat("body"), "head")
    ellipsoid("nosebump", head_pt(0, _ey - 0.135, 0.012)[0], (0.05, 0.05, 0.04), mat("body"), "head")
    for s_ in (-1, 1):
        ellipsoid(f"nosebump.w{s_}", head_pt(s_ * 5.5, _ey - 0.15, -0.01)[0], (0.028, 0.03, 0.026), mat("body"), "head")
    ellipsoid("chin", head_pt(0, -0.43, -0.07)[0], (0.12, 0.09, 0.075), mat("body"), "head")

# tay (nghỉ: buông thẳng), chân
L1 = G["arm"] * 0.5
A0 = 34.0  # độ dang tay ở thế nghỉ của lưới
SA0, CA0 = math.sin(math.radians(A0)), math.cos(math.radians(A0))
BONES = {}
for side, sfx in ((-1, "R"), (1, "L")):
    sx = side * (a1 * 0.96 - r * 0.35)
    sh = V(sx, 0, G["sh_y"])
    el = sh + V(side * SA0 * L1, 0, -CA0 * L1)
    wr = sh + V(side * SA0 * 2 * L1, 0, -CA0 * 2 * L1)
    capsule(f"upper_arm.{sfx}", sh, el, r, mat("body"), f"upper_arm.{sfx}")
    capsule(f"forearm.{sfx}", el, wr, r * 0.95, mat("body"), f"forearm.{sfx}")
    ellipsoid(f"hand.{sfx}", wr, (r * 1.25, r * 1.15, r * 1.25), mat("body"), f"forearm.{sfx}")
    BONES[f"upper_arm.{sfx}"] = (sh, el, "spine")
    BONES[f"forearm.{sfx}"] = (el, wr, f"upper_arm.{sfx}")
    hx = side * G["hip_x"]
    hip = V(hx, 0, G["hip_y"])
    ank = V(hx, 0, G["foot_ry"])
    capsule(f"leg.{sfx}", hip, ank, r * 1.08, mat("body"), f"leg.{sfx}")
    ellipsoid(f"foot.{sfx}", V(hx, -G["foot_rx"] * 0.35, G["foot_ry"] * 0.9), (G["foot_rx"] * 0.85, G["foot_rx"] * 1.25, G["foot_ry"]), mat("body"), f"leg.{sfx}")
    BONES[f"leg.{sfx}"] = (hip, ank, "root")
BONES["root"] = (V(0, 0, 0), V(0, 0, G["hip_y"] * 0.6), None)
BONES["spine"] = (V(0, 0, G["hip_y"]), V(0, 0, G["chin"]), "root")
BONES["head"] = (V(0, 0, G["chin"]), V(0, 0, T), "spine")

EY = G["eye_y"] - HCZ
MZ = -0.24 + 0.06 * k
MUZZLE = S["ears"] in ("cat", "bear", "rabbit", "round")


def build_face():
    # mặt
    ex = S.get("expr", "happy")
    EY = G["eye_y"] - HCZ
    eye_r = {"dot": (0.06, 0.06), "oval": (0.055, 0.085), "round": (0.075, 0.085)}[S["eyes"]]
    es_ = float(FACE.get("eye_scale", 1))
    eye_r = (eye_r[0] * es_, eye_r[1] * es_)
    if ex == "surprised":
        eye_r = (eye_r[0] * 1.25, eye_r[1] * 1.2)
    for side in (-1, 1):
        phi = side * G["eye_phi"]
        if ex == "happy":
            pts = [fpt(phi + u * 7, EY - 0.035 + 0.06 * (1 - u * u), 0.004)[0] for u in [i / 6 - 1 for i in range(13)]]
            curve(f"eye_{side}", pts, 0.016, mat("eye", 0.2), "head")
        elif FACE.get("eye_shape") == "narrow":
            p, n = fpt(phi, EY, 0.0)
            ew, eh = 0.078 * es_, 0.04 * es_ * (1.25 if ex == "surprised" else 1)
            ellipsoid(f"eye_white_{side}", p - n * 0.006 * U, (ew, 0.02, eh), mat("#F6F2EC", 0.25), "head", facing(n))
            ellipsoid(f"eye_{side}", p + n * 0.006 * U, (eh * 0.86, 0.016, eh * 0.9), mat("eye", 0.12), "head", facing(n))
            eye_r = (eh * 0.86, eh * 0.9)
        else:
            p, n = fpt(phi, EY, 0.0)
            ellipsoid(f"eye_{side}", p, (eye_r[0], 0.025, eye_r[1]), mat("eye", 0.15), "head", facing(n))
            hp, _ = fpt(phi + 3, EY + eye_r[1] * 0.4, 0.02)
            ellipsoid(f"eye_hl_{side}", hp, (eye_r[0] * 0.33, 0.01, eye_r[0] * 0.33), mat("#FFFFFF", emit=True), "head", facing(n))
        if ex in ("sad", "surprised"):
            lift = 0.07 if ex == "surprised" else 0.0
            bz = EY + 0.135 + lift
            pts = []
            for i in range(9):
                u = i / 8
                inner = -side * (1 - u) + side * u  # từ trong ra ngoài
                dz = (0.06 * (1 - u)) if ex == "sad" else 0.02 * math.sin(math.pi * u)
                pts.append(fpt(phi + (u - 0.5) * 2 * 8 * side, bz + dz, 0.004)[0])
            curve(f"brow_{side}", pts, 0.011, mat("eye", 0.3), "head")
        bl_ = max(0.0, min(1.0, float(FACE.get("blush", 1))))
        if bl_ > 0:
            cp, cn = fpt(side * 44, EY - 0.12, -0.004)
            ks_ = 0.45 + 0.55 * bl_
            ellipsoid(f"cheek_{side}", cp, (0.075 * ks_, 0.012, 0.042 * ks_), mat("cheek"), "head", facing(cn))
    MZ = -0.24 + 0.06 * k
    if ex == "surprised":
        p, n = fpt(0, MZ - 0.02, 0.0)
        ellipsoid("mouth", p, (0.035, 0.02, 0.045), mat("mouth", 0.3), "head", facing(n))
    else:
        w = 0.09 if ex == "happy" else 0.06
        sgn = -1 if ex != "sad" else 1
        pts = [fpt(u * w / HRX * 57.3, MZ + sgn * (0.012 if ex == "calm" else 0.035) * (1 - u * u) + (0.0 if sgn < 0 else -0.03), 0.004)[0] for u in [i / 8 - 1 for i in range(17)]]
        curve("mouth", pts, 0.013, mat("eye", 0.3), "head")



# tai
ears = S["ears"]
EARS3 = {}
if MUZZLE:
    ellipsoid("muzzle", head_pt(0, MZ + 0.01, -0.03)[0], (0.17, 0.1, 0.105), mat("body"), "head")
for side in (-1, 1):
    sfx = "R" if side < 0 else "L"
    if ears in ("round", "bear"):
        R = 0.2 if ears == "round" else 0.17
        p, n = head_pt(side * 52, 0.37, 0.04)
        rot = Matrix.Rotation(math.radians(side * 30), 3, "Z")
        ellipsoid(f"ear.{sfx}", p, (R, R * 0.42, R), mat("body"), "head", rot)
        EARS3[f"ear.{sfx}"] = ("disc", p, rot, R * 0.6, R * 0.6)
    elif ears == "cat":
        p, n = head_pt(side * 40, 0.3, -0.02)
        rot = Matrix.Rotation(math.radians(side * 25), 3, "Z") @ Matrix.Rotation(math.radians(-side * 14), 3, "Y")
        cone(f"ear.{sfx}", p, 0.19, 0.01, 0.32, mat("body"), "head", rot, sy=0.45)
        EARS3[f"ear.{sfx}"] = ("tri", p, rot, 0.19, 0.32)
    elif ears == "rabbit":
        p, n = head_pt(side * 22, 0.4, 0.0)
        rot = Matrix.Rotation(math.radians(-side * 8), 3, "Y")
        ellipsoid(f"ear.{sfx}", p + V(0, 0, 0.26), (0.1, 0.05, 0.34), mat("body"), "head", rot)
        EARS3[f"ear.{sfx}"] = ("disc", p + V(0, 0, 0.26), rot, 0.055, 0.25)
    elif ears == "human":
        p, n = head_pt(side * 88, EY - 0.03, -0.01)
        ellipsoid(f"ear.{sfx}", p, (0.055, 0.09, 0.12), mat("body"), "head")
if ears == "leaf":
    capsule("leaf_stem", V(0, 0, HCZ + 0.46), V(0.06, 0, HCZ + 0.66), 0.022, mat("line"), "head")
    ellipsoid("leaf", V(0.15, 0, HCZ + 0.76), (0.17, 0.028, 0.1), mat("accent"), "head", Matrix.Rotation(math.radians(-32), 3, "Y"))

# nón
hat = S["hat"]
if hat == "non-la":
    cone("hat", V(0, 0, HCZ + 0.2), S["head_w"] * 0.9, 0.0, 0.58, mat("hat"), "head")
elif hat == "cap":
    dome("hat", V(0, 0, HCZ + 0.12), (HRX * 1.05, HRY * 1.05, 0.42), (HCZ + 0.2) * U, mat("hat"), "head")
    cone("hat_bill", V(0, -HRY * 0.95, HCZ + 0.2), 0.3, 0.3, 0.035, mat("hat"), "head", sy=1.0)
elif hat == "beanie":
    dome("hat", V(0, 0, HCZ + 0.14), (HRX * 1.04, HRY * 1.04, 0.5), (HCZ + 0.14) * U, mat("hat"), "head")
    cone("hat_band", V(0, 0, HCZ + 0.1), HRX * 1.07, HRX * 1.07, 0.13, mat("accent"), "head", sy=0.96)
    ellipsoid("hat_pom", V(0, 0, HCZ + 0.62), (0.11, 0.11, 0.11), mat("accent"), "head")
elif hat == "bow":
    bphi = 60 if ears in ("cat", "round", "bear") else 38
    p, n = head_pt(bphi, 0.3 if bphi == 60 else 0.42, 0.05)
    rz = Matrix.Rotation(math.radians(bphi), 3, "Z")
    for s_ in (-1, 1):
        rot = rz @ Matrix.Rotation(math.radians(90 * s_), 3, "Y")
        cone(f"bow_{s_}", p + rot @ Vector((0, 0, 0.2 * U)), 0.12, 0.02, 0.2, mat("accent"), "head", rot @ Matrix.Rotation(math.pi, 3, "X"), sy=0.5)
    ellipsoid("bow_knot", p, (0.055, 0.055, 0.055), mat("accent"), "head")

# tóc, trang phục (khối rời gắn theo xương; hình in trên áo chỉ là huy hiệu tròn)
OF = S.get("outfit") or {}
HAIR = S.get("hair", "none")
HT = yt - yb


def shell(name, z0, z1, pad, m, bone="spine", flare=None):
    n = 14
    prof = []
    for i in range(n + 1):
        z = z0 + (z1 - z0) * i / n
        rr = torso_r(min(max(z, yb), yt)) + pad
        if flare:
            rr = flare[0] + (flare[1] - flare[0]) * i / n
        prof.append((max(rr, 0.02), z))
    return lathe(name, prof, m, bone, sy=DEPTH)


def sheet3(name, pts_fn, nu, nv, m, bone, thick=0.03):
    """Tấm cong dày: pts_fn(u, v) -> Vector, u, v trong 0..1."""
    bm = bmesh.new()
    grid = [[bm.verts.new(pts_fn(i / nu, j / nv)) for j in range(nv + 1)] for i in range(nu + 1)]
    for i in range(nu):
        for j in range(nv):
            bm.faces.new((grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]))
    bm.normal_update()
    bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=thick * U)
    return to_obj(name, bm, m, bone)


top = OF.get("top", "none")
bot = OF.get("bottom", "none")
if bot in ("shorts", "pants"):
    shell("bottom_body", yb - 0.02, yb + HT * 0.3, 0.03, mat("bottom"))
    for sfx in ("R", "L"):
        hip, ank, _ = BONES[f"leg.{sfx}"]
        capsule(f"bottom_leg.{sfx}", hip, hip.lerp(ank, 0.45 if bot == "shorts" else 0.9), r * 1.27, mat("bottom"), f"leg.{sfx}")
if top in ("tee", "polo", "hoodie", "dress"):
    hem = {"tee": 0.34, "polo": 0.34, "hoodie": 0.2, "dress": 0.3}[top]
    if bot in ("shorts", "pants"):
        hem = min(hem, 0.26)
    shell("top_body", yb + HT * hem, yt + 0.01, 0.04, mat("top"))
    for sfx in ("R", "L"):
        sh, el, _ = BONES[f"upper_arm.{sfx}"]
        _e, wr, _ = BONES[f"forearm.{sfx}"]
        if top == "hoodie":
            capsule(f"sleeve.{sfx}", sh, el, r * 1.2, mat("top"), f"upper_arm.{sfx}")
            capsule(f"sleeve_low.{sfx}", el, el.lerp(wr, 0.82), r * 1.17, mat("top"), f"forearm.{sfx}")
        else:
            capsule(f"sleeve.{sfx}", sh, sh.lerp(el, 0.6), r * 1.24, mat("top"), f"upper_arm.{sfx}")
    if top == "hoodie":
        dome("hood", V(0, HRY * 0.22, HCZ - 0.06), (HRX * 1.1, HRY * 1.0, 0.56), (HCZ - 0.6) * U, mat("top"), "head")
if top == "polo":
    ellipsoid("collar", V(0, -0.01, yt + 0.0), (a1 * 0.66, a1 * 0.62 * DEPTH, 0.075), mat("top"), "spine")
    for t_ in (0.13, 0.25):
        zb = yt - HT * t_
        ellipsoid(f"button_{t_}", V(0, -(torso_r(zb) + 0.045) * DEPTH, zb), (0.018, 0.01, 0.018), mat("emblem"), "spine")
if top == "apron":
    za, zz = yt - HT * 0.2, yb + HT * 0.08

    def ap(u, v):
        z = zz + (za - zz) * v
        a = math.radians(-52 + 104 * u)
        rr = torso_r(z) + 0.035
        return V(rr * math.sin(a), -rr * DEPTH * math.cos(a), z)

    sheet3("apron", ap, 16, 10, mat("top"), "spine")
    for s_ in (-1, 1):
        capsule(f"apron_strap_{s_}", ap(0.5 + s_ * 0.32, 1.0), V(s_ * a1 * 0.5, -0.02, yt + 0.02), 0.028, mat("top"), "spine")
if top == "dress" or bot == "skirt":
    z1 = yb + HT * (0.42 if top == "dress" else 0.3)
    z0 = max(yb - 0.14, 0.2)
    shell("skirt", z0, z1, 0, mat("top" if top == "dress" else "bottom"), flare=(a2 * 1.36, torso_r(z1) + 0.04))
if OF.get("emblem", "none") != "none" and top != "none":
    ze = yb + HT * (0.5 if top == "apron" else 0.68)
    ellipsoid("emblem", V(0, -(torso_r(ze) + (0.07 if top == "apron" else 0.045)) * DEPTH, ze), (0.085, 0.015, 0.085), mat("emblem"), "spine")
if OF.get("shoes"):
    for side, sfx in ((-1, "R"), (1, "L")):
        hx = side * G["hip_x"]
        ellipsoid(f"shoe.{sfx}", V(hx, -G["foot_rx"] * 0.35, G["foot_ry"] * 0.95), (G["foot_rx"] * 0.97, G["foot_rx"] * 1.4, G["foot_ry"] * 1.14), mat("shoes"), f"leg.{sfx}")
if OF.get("scarf"):
    ellipsoid("scarf", V(0, 0, yt + 0.04), (a1 * 0.95, a1 * 0.9 * DEPTH, 0.095), mat("scarf"), "spine")
    capsule("scarf_end", V(a1 * 0.4, -a1 * 0.78 * DEPTH, yt + 0.02), V(a1 * 0.44, -(torso_r(yt - 0.26) + 0.06) * DEPTH, yt - 0.26), 0.065, mat("scarf"), "spine")
if HAIR != "none":
    Lb = {"bob": -0.42, "long": -0.42, "spiky": -0.18, "crop": -0.1}.get(HAIR, -0.24)
    Lf = {"bob": -0.34, "long": -0.34, "spiky": -0.02, "crop": 0.12}.get(HAIR, 0.02)
    half = 46 if HAIR in ("bob", "long") else 58

    def hair_cap(name, Lf, Lb, sxy, sz, key):
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=128, v_segments=64, radius=1.0)
        kill = []
        for v in bm.verts:
            phi = math.degrees(math.atan2(v.co.x * HRX, -v.co.y * HRY))
            hz = v.co.z * 0.54
            t = (half - phi) / (2 * half)
            if HAIR == "spiky":
                fz = 0.2 + 0.1 * (abs(((phi / 12) % 2) - 1) * 2 - 1)
            elif HAIR in ("crop", "undercut"):
                fz = 0.32 + 0.05 * max(0, min(1, 1 - t))
            elif HAIR in ("bob", "long"):
                fz = 0.18 - 0.03 * math.sin(math.pi * max(0, min(1, t)))
            else:
                fz = 0.29 - 0.17 * t + 0.03 * math.sin(math.pi * max(0, min(1, t)))
            low = Lf if abs(phi) < 100 else Lb
            if hz < low or (abs(phi) < half and hz < fz):
                kill.append(v)
        bmesh.ops.delete(bm, geom=kill, context="VERTS")
        bmesh.ops.transform(bm, matrix=Matrix.Translation(V(0, 0, HCZ + 0.01)) @ Matrix.Diagonal((HRX * sxy * U, HRY * sxy * U, sz * U, 1)), verts=bm.verts)
        bm.normal_update()
        bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=-0.035 * U)
        to_obj(name, bm, mat(key), "head")

    if HAIR == "undercut":
        hb = bmesh.new()
        for cen, rad, rx_ in ((V(0, 0.03, HCZ + 0.28), (HRX * 0.96, HRY * 0.98, 0.33), 0),
                              (V(0.03, -HRY * 0.5, HCZ + 0.47), (HRX * 0.72, 0.3, 0.21), -16),
                              (V(HRX * 0.3, -HRY * 0.15, HCZ + 0.53), (0.26, 0.36, 0.17), -8),
                              (V(-HRX * 0.25, -HRY * 0.3, HCZ + 0.5), (0.22, 0.3, 0.15), -10)):
            M = Matrix.Translation(cen) @ Matrix.Rotation(math.radians(rx_), 4, "X") @ Matrix.Diagonal((rad[0] * U, rad[1] * U, rad[2] * U, 1))
            bmesh.ops.create_uvsphere(hb, u_segments=32, v_segments=16, radius=1.0, matrix=M)
        hme = bpy.data.meshes.new("hair_src")
        hb.to_mesh(hme)
        hb.free()
        ho = bpy.data.objects.new("hair_src", hme)
        COLL.objects.link(ho)
        hr_ = ho.modifiers.new("remesh", "REMESH")
        hr_.mode = "VOXEL"
        hr_.voxel_size = 0.016 * U
        hr_.use_smooth_shade = True
        hs_ = ho.modifiers.new("smooth", "SMOOTH")
        hs_.factor = 0.6
        hs_.iterations = 8
        bpy.context.view_layer.update()
        hme2 = bpy.data.meshes.new_from_object(ho.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        bpy.data.objects.remove(ho)
        for p_ in hme2.polygons:
            p_.use_smooth = True
        hm_ = mat("hair", 0.42).copy()
        hnt = hm_.node_tree
        hbs = hnt.nodes.get("Principled BSDF")
        htc = hnt.nodes.new("ShaderNodeTexCoord")
        hwv = hnt.nodes.new("ShaderNodeTexWave")
        hwv.wave_type = "BANDS"
        hwv.bands_direction = "X"
        hwv.inputs["Scale"].default_value = 60 / S["height_m"]
        hwv.inputs["Distortion"].default_value = 2.5
        hwv.inputs["Detail"].default_value = 2.0
        hbp = hnt.nodes.new("ShaderNodeBump")
        hbp.inputs["Strength"].default_value = 0.2
        hbp.inputs["Distance"].default_value = 0.006 * S["height_m"]
        hnt.links.new(htc.outputs["Object"], hwv.inputs["Vector"])
        hnt.links.new(hwv.outputs["Fac"], hbp.inputs["Height"])
        hnt.links.new(hbp.outputs["Normal"], hbs.inputs["Normal"])
        hme2.materials.clear()
        hme2.materials.append(hm_)
        hob = bpy.data.objects.new("hair", hme2)
        COLL.objects.link(hob)
        PARTS.append((hob, "head"))
    else:
        hair_cap("hair", Lf, Lb, 1.035, 0.52, "hair")
    if HAIR == "long":
        z1 = max(yt - 0.32, HCZ - 1.1)
        ellipsoid("hair_back", V(0, HRY * 0.5, (HCZ + 0.2 + z1) / 2), (HRX * 1.04, HRY * 0.55, (HCZ + 0.2 - z1) / 2 + 0.06), mat("hair"), "head")
    elif HAIR == "buns":
        for s_ in (-1, 1):
            ellipsoid(f"hair_bun_{s_}", head_pt(s_ * 48, 0.42, 0.1)[0], (0.17, 0.17, 0.17), mat("hair"), "head")
    elif HAIR == "ponytail":
        ellipsoid("hair_tail", head_pt(180, 0.3, 0.14)[0] + V(0, 0.05, -0.06), (0.14, 0.15, 0.3), mat("hair"), "head", Matrix.Rotation(math.radians(-28), 3, "X"))

# đuôi
TAIL3 = None
if S["tail"] == "round":
    z = yb + 0.14
    ellipsoid("tail", V(0, torso_r(z) * DEPTH * 0.95, z), (0.13, 0.13, 0.13), mat("body"), "spine")
    TAIL3 = (V(0, torso_r(z) * DEPTH * 0.95, z), 0.13)
elif S["tail"] == "long":
    z = yb + 0.14
    y0 = torso_r(z) * DEPTH * 0.9
    pts = [V(-0.34 * t ** 1.6, y0 - 0.06 + 0.34 * math.sin(t * 1.9), z + 0.6 * t * t + 0.05 * math.sin(t * 3)) for t in [i / 14 for i in range(15)]]
    curve("tail", pts, r * 0.8, mat("body"), "spine")
    ellipsoid("tail_end", pts[-1], (r * 0.8, r * 0.8, r * 0.8), mat("body"), "spine")
    TAIL3 = (pts[0], sum((b - a).length for a, b in zip(pts, pts[1:])) / U)

# ---------- thân liền: gộp các khối da, làm mượt chỗ nối, skin theo xương, tô màu đỉnh ----------
import numpy as np
from mathutils.bvhtree import BVHTree

ORDER = ["root", "spine", "head", "upper_arm.R", "forearm.R", "upper_arm.L", "forearm.L", "leg.R", "leg.L"]
SKIN_KEYS = {"torso", "neck", "head", "upper_arm", "forearm", "hand", "leg", "foot", "ear", "tail", "tail_end", "muzzle", "nosebump", "chin"}
MARKS = set(S.get("markings") or [])


def lin3(key):
    return np.array(hex_lin(C.get(key, key))[:3])


def sstep(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def skin_merge(sel, name, vox, iters, material, wsmooth=7):
    """Gộp các khối thành một lưới liền (voxel remesh + làm mượt), gán trọng số xương theo khối gốc gần nhất."""
    PARTS[:] = [t for t in PARTS if t not in sel]
    src = bmesh.new()
    trees = []
    for ob, bn in sel:
        b1 = bmesh.new()
        b1.from_mesh(ob.data)
        trees.append((BVHTree.FromBMesh(b1), bn, ob.name))
        src.from_mesh(ob.data)
    me0 = bpy.data.meshes.new(name + "_src")
    src.to_mesh(me0)
    src.free()
    o0 = bpy.data.objects.new(name + "_src", me0)
    COLL.objects.link(o0)
    rm = o0.modifiers.new("remesh", "REMESH")
    rm.mode = "VOXEL"
    rm.voxel_size = vox * U
    rm.use_smooth_shade = True
    sm = o0.modifiers.new("smooth", "SMOOTH")
    sm.factor = 0.6
    sm.iterations = iters
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(o0.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(o0)
    for ob, _ in sel:
        bpy.data.objects.remove(ob)
    for p_ in me.polygons:
        p_.use_smooth = True
    me.materials.clear()
    me.materials.append(material)
    obj = bpy.data.objects.new(name, me)
    COLL.objects.link(obj)
    nv = len(me.vertices)
    W = np.zeros((nv, len(ORDER)))
    lab = []
    for i, v in enumerate(me.vertices):
        best, bd = 0, 1e9
        for j, (tr, bn, nm) in enumerate(trees):
            d = tr.find_nearest(v.co)[3]
            if d is not None and d < bd:
                bd, best = d, j
        W[i, bidx[trees[best][1]]] = 1.0
        lab.append(trees[best][2])
    E = np.array([e.vertices[:] for e in me.edges])
    for _ in range(wsmooth):
        acc = W.copy()
        cnt = np.ones(nv)
        np.add.at(acc, E[:, 0], W[E[:, 1]])
        np.add.at(acc, E[:, 1], W[E[:, 0]])
        np.add.at(cnt, E[:, 0], 1)
        np.add.at(cnt, E[:, 1], 1)
        W = acc / cnt[:, None]
    for b, j in bidx.items():
        vg = obj.vertex_groups.new(name=b)
        for i in np.nonzero(W[:, j] > 0.002)[0]:
            vg.add([int(i)], float(W[i, j]), "REPLACE")
    return obj, lab


bidx = {b: i for i, b in enumerate(ORDER)}
PV = bool(S.get("preview"))
SKIN_MAT = mat("body").copy()
SKIN_MAT.name = "m_skin"
nt = SKIN_MAT.node_tree
bs = nt.nodes.get("Principled BSDF")
va = nt.nodes.new("ShaderNodeVertexColor")
va.layer_name = "Col"
nt.links.new(va.outputs["Color"], bs.inputs["Base Color"])
tc = nt.nodes.new("ShaderNodeTexCoord")
nz = nt.nodes.new("ShaderNodeTexNoise")
nz.inputs["Scale"].default_value = 110 / S["height_m"]
nz.inputs["Detail"].default_value = 3.0
bp = nt.nodes.new("ShaderNodeBump")
bp.inputs["Strength"].default_value = 0.1 if S.get("material", "clay") == "clay" else 0.02
bp.inputs["Distance"].default_value = 0.004 * S["height_m"]
nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
nt.links.new(nz.outputs["Fac"], bp.inputs["Height"])
nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
skin = [(ob, bn) for ob, bn in PARTS if ob.name.split(".")[0] in SKIN_KEYS]
BODY, LAB = skin_merge(skin, "body", 0.03 if PV else 0.018, 5 if PV else 9, SKIN_MAT)
me = BODY.data
NV = len(me.vertices)
BODY_BVH = BVHTree.FromPolygons([v.co.copy() for v in me.vertices], [tuple(p_.vertices) for p_ in me.polygons])
# áo, quần: gộp thân áo + tay áo (và cạp quần + ống quần) thành lưới liền uốn theo xương
GARMENTS = []
for gname, keys in (("top", {"top_body", "sleeve", "sleeve_low", "collar"}), ("bottom", {"bottom_body", "bottom_leg"})):
    sel = [(ob, bn) for ob, bn in PARTS if ob.name.split(".")[0] in keys]
    if len(sel) > 1:
        GARMENTS.append(skin_merge(sel, "outfit_" + gname, 0.03 if PV else 0.02, 4 if PV else 6, sel[0][0].data.materials[0])[0])


def fpt(phi, zrel, lift=0.0):
    """Điểm trên mặt thân đã gộp, chiếu từ ngoài vào theo pháp tuyến đầu."""
    p0, n = head_pt(phi, zrel, 0.6)
    loc, nor, _i, _d = BODY_BVH.ray_cast(p0, -n, 1.3 * U)
    if loc is None:
        return head_pt(phi, zrel, lift)
    return loc + nor * lift * U, nor


# màu đỉnh
c_body, c_belly, c_mark = lin3("body"), lin3("belly"), lin3("marking")
c_hs = lin3("hair_side") if "hair_side" in C else c_body
bh_ = (yt - yb) * 0.62
bz_ = yb + bh_ * 0.62
SPOTS = []
if "spots" in MARKS:
    SPOTS = [(head_pt(-48, 0.24)[0], 0.17), (V(0.12, a2 * DEPTH * 0.8, yb + 0.6 * (yt - yb)), 0.16),
             (V(-a2 * 0.8, 0.05, yb + 0.3 * (yt - yb)), 0.13)]
MASKC = head_pt(G["eye_phi"], EY)[0]
cols = np.zeros((NV, 4))
cols[:, 3] = 1
for i, v in enumerate(me.vertices):
    co, n, lab = v.co, v.normal, LAB[i]
    base = lab.split(".")[0]
    x, y, z = co.x / U, co.y / U, co.z / U
    col = c_body.copy()
    mk = 0.0  # vằn/ đốm
    hs = 0.0  # tóc cạo sát
    wh = 0.0  # mảng sáng (bụng, mõm, tai trong, tất)
    if base in ("torso", "neck"):
        if S["belly"]:
            d = math.hypot(x / (a2 * 0.62), (z - bz_) / (bh_ / 2))
            wh = (1 - sstep(0.82, 1.06, d)) * sstep(0.02, 0.2, -y / (a2 * DEPTH))
        if "stripes" in MARKS:
            ang = abs(math.degrees(math.atan2(x, y)))
            t = (z - yb) / (yt - yb)
            band = sstep(0.45, 0.8, math.cos(2 * math.pi * z / 0.19 + 0.5 * math.sin(ang * 0.06)))
            mk = band * (1 - sstep(60, 110, ang)) * sstep(0.1, 0.22, t) * (1 - sstep(0.8, 0.95, t))
    elif base in ("head", "muzzle"):
        hz = z - HCZ
        phi = math.degrees(math.atan2(x, -y))
        if MUZZLE:
            d = math.hypot(x / 0.21, (hz - MZ - 0.005) / 0.135)
            wh = (1 - sstep(0.8, 1.05, d)) * (1.0 if y < 0 else 0.0)
        if "stripes" in MARKS:
            for f0, lo in ((-19, 0.27), (0, 0.2), (19, 0.27)):
                w = 3.0 + 5.0 * sstep(lo, 0.46, hz)
                mk = max(mk, (1 - sstep(w * 0.55, w, abs(phi - f0))) * sstep(lo, lo + 0.07, hz) * (1 - sstep(0.47, 0.5, hz)))
            for f0, lo in ((158, 0.1), (180, -0.02), (202, 0.1)):
                w = 3.0 + 5.0 * sstep(lo, 0.46, hz)
                mk = max(mk, (1 - sstep(w * 0.55, w, abs(phi % 360 - f0))) * sstep(lo, lo + 0.07, hz) * (1 - sstep(0.47, 0.5, hz)))
        if "mask" in MARKS:
            mk = max(mk, 1 - sstep(0.15, 0.2, (co - MASKC).length / U))
        if HAIR == "undercut":
            hs = 0.92 * sstep(50, 64, abs(phi)) * sstep(-0.32, -0.04, hz)
            hs = max(hs, 0.92 * sstep(0.2, 0.26, hz))
    elif base == "ear" and lab in EARS3:
        kind, p0, rot, ew, eh = EARS3[lab]
        dl = rot.inverted() @ (co - p0) / U
        nl = rot.inverted() @ n
        if nl.y < -0.25:
            if kind == "tri":
                h = dl.z / eh
                wh = sstep(0.08, 0.16, h) * (1 - sstep(0.6, 0.72, h)) * (1 - sstep(0.45, 0.62, abs(dl.x) / max(ew * (1 - h), 1e-4)))
            else:
                wh = 1 - sstep(0.85, 1.05, math.hypot(dl.x / ew, dl.z / eh))
    elif base in ("upper_arm", "forearm", "hand", "leg", "foot"):
        bone = base if base in ("upper_arm", "forearm", "leg") else ("forearm" if base == "hand" else "leg")
        hd, tl_, _par = BONES[bone + lab[-2:]]
        axis = (tl_ - hd)
        L = axis.length / U
        sdist = (co - hd).dot(axis.normalized()) / U
        if "stripes" in MARKS and base in ("upper_arm", "forearm", "leg"):
            off = 0.0 if base != "forearm" else L
            mk = sstep(0.5, 0.82, math.cos(2 * math.pi * (sdist + off) / 0.2)) * (1 - sstep(L * 0.8, L * 0.95, sdist) if base != "upper_arm" else 1.0)
            mk *= sstep(0.06, 0.14, sdist + off)
        if "socks" in MARKS:
            if base in ("hand", "foot"):
                wh = 1.0
            elif base in ("forearm", "leg"):
                wh = sstep(L * 0.8, L * 0.9, sdist)
    elif base in ("tail", "tail_end") and TAIL3:
        d = (co - TAIL3[0]).length / U
        if isinstance(TAIL3[1], float) and base != "tail_end" or base == "tail_end":
            Lt = TAIL3[1]
            if "stripes" in MARKS and Lt > 0.3:
                mk = sstep(0.5, 0.82, math.cos(2 * math.pi * d / 0.2)) * sstep(0.1, 0.2, d)
            if "tail_tip" in MARKS:
                wh = sstep(0.8, 0.88, d / max(Lt * 0.86, 1e-4)) if Lt > 0.3 else 1.0
    for sp, sr in SPOTS:
        mk = max(mk, 1 - sstep(sr * 0.8, sr, (co - sp).length / U))
    col = col * (1 - hs) + c_hs * hs
    col = col * (1 - mk) + c_mark * mk
    col = col * (1 - wh) + c_belly * wh
    cols[i, :3] = col
ca = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
ca.data.foreach_set("color", cols.ravel())
try:
    me.color_attributes.active_color = ca
    me.color_attributes.render_color_index = 0
except Exception:
    pass
log(f"thân liền: {NV:,} đỉnh, vân màu: {', '.join(sorted(MARKS)) or 'không'}")

build_face()
if MUZZLE:
    p, n = fpt(0, MZ + 0.075, 0.0)
    ellipsoid("nose", p, (0.042, 0.03, 0.03), mat("nose", 0.3), "head", facing(n))
if FACE.get("eye_shape") == "narrow" and S.get("expr", "happy") != "happy":
    es2 = float(FACE.get("eye_scale", 1))
    for side in (-1, 1):
        pts = [fpt(side * G["eye_phi"] + u * 11, EY + 0.04 * es2 * (1.2 - 0.85 * u * u) + 0.004, 0.016)[0] for u in [i / 5 - 1 for i in range(11)]]
        curve(f"lid_{side}", pts, 0.0095, mat("eye", 0.4), "head")
if FACE.get("nose") and S.get("expr", "happy") != "surprised":
    cb_, cc_ = hex_lin(C["body"]), hex_lin(C["cheek"])
    lipc = [0.55 * a + 0.45 * b for a, b in zip(cb_[:3], cc_[:3])]
    lm = mat("body").copy()
    lm.node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value = (*lipc, 1)
    lp, ln = fpt(0, MZ - 0.03, -0.006)
    lo_ = ellipsoid("lip", lp, (0.05, 0.014, 0.02), lm, "head", facing(ln))
if FACE.get("brows") in ("thick", "straight") and S.get("expr", "happy") not in ("sad", "surprised"):
    st_ = FACE.get("brows") == "straight"
    for side in (-1, 1):
        pts = [fpt(side * (G["eye_phi"] + u * 9), EY + 0.15 + (0.005 * u if st_ else 0.012 * (1 - u * u)), 0.006)[0] for u in [i / 4 - 1 for i in range(9)]]
        curve(f"brow_{side}", pts, 0.02, mat("eye", 0.4), "head")
if S.get("glasses", "none") != "none":
    gm = mat("glasses", 0.3)
    ep = G["eye_phi"]
    dp, dz = (10, 0.085) if S["glasses"] in ("rect", "halfrim") else (9, 0.095)
    for side in (-1, 1):
        if S["glasses"] == "halfrim":
            ring = [(-dp, dz), (dp, dz), (dp, -dz), (-dp, -dz), (-dp, dz)]
            curve(f"glass_low_{side}", [fpt(side * ep + a, EY + b, 0.035)[0] for a, b in ring], 0.0045, gm, "head")
            ring = [(-dp, dz * 0.2), (-dp, dz), (dp, dz), (dp, dz * 0.2)]
            curve(f"glass_{side}", [fpt(side * ep + a, EY + b, 0.035)[0] for a, b in ring], 0.014, gm, "head")
            curve(f"glass_arm_{side}", [fpt(side * (ep + dp), EY + 0.06, 0.035)[0], head_pt(side * 60, EY + 0.055, 0.04)[0], head_pt(side * 88, EY + 0.05, 0.03)[0]], 0.009, gm, "head")
            continue
        if S["glasses"] == "rect":
            ring = [(-dp, dz), (dp, dz), (dp, -dz), (-dp, -dz), (-dp, dz)]
        else:
            ring = [(dp * math.cos(a * math.pi / 8), dz * math.sin(a * math.pi / 8)) for a in range(17)]
        curve(f"glass_{side}", [fpt(side * ep + a, EY + b, 0.035)[0] for a, b in ring], 0.011, gm, "head")
        curve(f"glass_arm_{side}", [fpt(side * (ep + dp), EY + 0.04, 0.035)[0], head_pt(side * 60, EY + 0.045, 0.04)[0], head_pt(side * 88, EY + 0.05, 0.03)[0]], 0.009, gm, "head")
    curve("glass_bridge", [fpt(-ep + dp, EY + 0.03, 0.035)[0], fpt(0, EY + 0.045, 0.045)[0], fpt(ep - dp, EY + 0.03, 0.035)[0]], 0.009, gm, "head")
if S["ears"] in ("cat", "rabbit"):
    for side in (-1, 1):
        for j, (dz, up) in enumerate(((0.02, 0.05), (-0.03, -0.03))):
            p0 = fpt(side * 15, MZ + dz, -0.005)[0]
            curve(f"whisker_{side}_{j}", [p0, p0 + V(side * 0.14, -0.05, up * 0.5), p0 + V(side * 0.3, -0.04, up)], 0.006, mat("line", 0.4), "head")


# ---------- khung xương ----------
ad = bpy.data.armatures.new("rig")
ARM = bpy.data.objects.new("rig", ad)
COLL.objects.link(ARM)
bpy.context.view_layer.objects.active = ARM
ARM.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
order = ORDER
for nm in order:
    h, t_, par = BONES[nm]
    eb = ad.edit_bones.new(nm)
    eb.head, eb.tail = h, t_
    if (t_ - h).length < 1e-4:
        eb.tail = h + Vector((0, 0, 0.01))
    if par:
        eb.parent = ad.edit_bones[par]
bpy.ops.object.mode_set(mode="OBJECT")
bpy.context.view_layer.update()
for ob, bn in PARTS:
    mw = ob.matrix_world.copy()
    ob.parent = ARM
    ob.parent_type = "BONE"
    ob.parent_bone = bn
    bpy.context.view_layer.update()
    ob.matrix_world = mw
for sk_ in [BODY] + GARMENTS:
    sk_.parent = ARM
    am = sk_.modifiers.new("rig", "ARMATURE")
    am.object = ARM
    PARTS.append((sk_, None))
bpy.context.view_layer.update()
QREST = {}
for s_, sfx in ((-1, "R"), (1, "L")):
    QREST[f"upper_arm.{sfx}"] = QREST[f"forearm.{sfx}"] = Matrix.Rotation(math.radians(-s_ * A0), 3, "Y")


def RY(d):
    return Matrix.Rotation(math.radians(d), 3, "Y")


def RX(d):
    return Matrix.Rotation(math.radians(d), 3, "X")


def arm_rot(s, out_, fwd=0.0):
    """s: +1 bên +X (trái nhân vật). out_: độ dang ra ngoài; fwd: độ đưa ra trước."""
    return RY(-s * out_) @ RX(-fwd)


def pose3d(name):
    I = Matrix.Identity(3)
    P = {"root": (I, 0.0)}
    if name in S["poses"] and name not in ("run", "sit", "point", "sad"):
        pz = S["poses"][name]
        P["upper_arm.R"] = arm_rot(-1, pz["armR"][0])
        P["forearm.R"] = RY(pz["armR"][1])
        P["upper_arm.L"] = arm_rot(1, pz["armL"][0])
        P["forearm.L"] = RY(-pz["armL"][1])
        P["leg.R"] = RY(pz["legR"][0])
        P["leg.L"] = RY(-pz["legL"][0])
        P["head"] = RY(-pz["tilt"])
        dz = pz["dy"] if isinstance(pz["dy"], (int, float)) else 0
        P["root"] = (I, dz)
    elif name == "run":
        P.update({"spine": RX(8), "upper_arm.R": arm_rot(-1, 12, 50), "forearm.R": RX(-60), "upper_arm.L": arm_rot(1, 12, -35),
                  "forearm.L": RX(-50), "leg.L": RX(-40), "leg.R": RX(28), "root": (I, 0.06)})
    elif name == "sit":
        P.update({"leg.R": RY(12) @ RX(-85), "leg.L": RY(-12) @ RX(-85), "upper_arm.R": arm_rot(-1, 25, 25),
                  "upper_arm.L": arm_rot(1, 25, 25), "head": RY(-4), "root": (I, r * 1.15 - G["hip_y"])})
    elif name == "point":
        P.update({"upper_arm.L": arm_rot(1, 15, 85), "upper_arm.R": arm_rot(-1, 16), "head": RY(-5) @ Matrix.Rotation(math.radians(12), 3, "Z")})
    elif name == "sad":
        P.update({"head": RX(14), "upper_arm.R": arm_rot(-1, 6), "upper_arm.L": arm_rot(1, 6)})
    return P


def apply_pose(P):
    for pb in ARM.pose.bones:
        pb.matrix_basis = Matrix.Identity(4)
    bpy.context.view_layer.update()
    R = {}
    dz = P.get("root", (None, 0.0))[1]
    for nm in order:
        pb = ARM.pose.bones[nm]
        b = pb.bone
        own = P.get(nm, Matrix.Identity(3))
        if isinstance(own, tuple):
            own = own[0]
        par = b.parent.name if b.parent else None
        Racc = (R[par] @ own) if par else own
        R[nm] = Racc
        rest = b.matrix_local
        hr = b.head_local
        if par:
            pp = ARM.pose.bones[par]
            hnow = pp.matrix @ pp.bone.matrix_local.inverted() @ hr
        else:
            hnow = hr + Vector((0, 0, dz * U))
        Rapp = Racc @ QREST[nm].inverted() if nm in QREST else Racc
        pb.matrix = Matrix.Translation(hnow) @ Rapp.to_4x4() @ Matrix.Translation(-hr) @ rest
        bpy.context.view_layer.update()


# ---------- cảnh ----------
Htot = (T + G["extra_top"]) * U
bg = S.get("background", "#EFE9E1")
world = bpy.data.worlds.new("w")
SC.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = hex_lin(bg)
world.node_tree.nodes["Background"].inputs["Strength"].default_value = 1.0
# không dựng sàn: máy ảnh trực giao nhìn ngang, nền = màu world, để bảng xoay đúng hình chiếu và màu nền đúng mã


def light(name, loc, power, size, col=(1, 1, 1)):
    ld = bpy.data.lights.new(name, "AREA")
    ld.energy = power * (S["height_m"] ** 2)
    ld.size = size * S["height_m"]
    ld.color = col
    ob = bpy.data.objects.new(name, ld)
    COLL.objects.link(ob)
    ob.location = Vector(loc) * S["height_m"]
    d = Vector((0, 0, Htot * 0.45)) - ob.location
    ob.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    return ob


light("key", (-1.6, -2.4, 2.2), 85, 1.6, (1, 0.97, 0.92))
light("fill", (2.2, -1.8, 1.0), 22, 2.0, (0.92, 0.95, 1))
light("rim", (0.8, 2.4, 2.0), 80, 1.2)
cd = bpy.data.cameras.new("cam")
cd.type = "ORTHO"
cd.ortho_scale = Htot * 1.3
CAM = bpy.data.objects.new("cam", cd)
COLL.objects.link(CAM)
SC.camera = CAM
dist = Htot * 6


def set_cam(deg):
    el = math.radians(deg)
    CAM.location = (0, -dist * math.cos(el), Htot * 0.5 + dist * math.sin(el))
    CAM.rotation_euler = (math.radians(90) - el, 0, 0)
    SHADOW.hide_render = deg < 1


sd = bmesh.new()
bmesh.ops.create_circle(sd, cap_ends=True, segments=48, radius=1.0)
sme = bpy.data.meshes.new("shadow")
sd.to_mesh(sme)
sd.free()
SHADOW = bpy.data.objects.new("shadow", sme)
COLL.objects.link(SHADOW)
SHADOW.scale = (G["a2"] * U * 2.1, G["a2"] * U * 1.7, 1)
SHADOW.location = (0, 0, 0.0005)
sm_ = bpy.data.materials.new("m_shadow")
sm_.use_nodes = True
nt = sm_.node_tree
bs = nt.nodes.get("Principled BSDF")
bs.inputs["Base Color"].default_value = (0.05, 0.03, 0.02, 1)
bs.inputs["Roughness"].default_value = 1.0
tc = nt.nodes.new("ShaderNodeTexCoord")
gr = nt.nodes.new("ShaderNodeTexGradient")
gr.gradient_type = "SPHERICAL"
mu = nt.nodes.new("ShaderNodeMath")
mu.operation = "MULTIPLY"
mu.inputs[1].default_value = 0.42
nt.links.new(tc.outputs["Object"], gr.inputs["Vector"])
nt.links.new(gr.outputs["Fac"], mu.inputs[0])
nt.links.new(mu.outputs[0], bs.inputs["Alpha"])
try:
    sm_.surface_render_method = "BLENDED"
except AttributeError:
    sm_.blend_method = "BLEND"
sme.materials.append(sm_)
set_cam(0)

pv = S.get("preview")
SC.render.resolution_x, SC.render.resolution_y = (400, 520) if pv else (800, 1040)
ok = False
for e in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
    try:
        SC.render.engine = e
        ok = True
        break
    except TypeError:
        pass
if not ok:
    SC.render.engine = "CYCLES"
    SC.cycles.samples = 32 if pv else 96
try:
    SC.eevee.taa_render_samples = 16 if pv else 64
except AttributeError:
    pass
SC.view_settings.view_transform = "Standard"  # giữ màu nhân vật gần mã HEX
SC.render.image_settings.file_format = "PNG"


def render(path):
    SC.render.filepath = os.path.join(OUT, path)
    bpy.ops.render.render(write_still=True)


views = (("front", 0), ("three_quarter", 45), ("side", 90), ("back", 180))
apply_pose(pose3d("idle"))
for nm, deg in views:
    ARM.rotation_euler = (0, 0, math.radians(deg))
    bpy.context.view_layer.update()
    render(f"view_{nm}.png")
log("4 góc:", ", ".join(f"view_{n}.png" for n, _ in views))
done = []
for nm in S["poses"]:
    if nm == "idle":
        continue
    apply_pose(pose3d(nm))
    set_cam(9)
    ARM.rotation_euler = (0, 0, math.radians(20))
    bpy.context.view_layer.update()
    render(f"pose_{nm}.png")
    done.append(nm)
log("dáng:", ", ".join(done) or "-")

# xoay 360°
N = int(S.get("turntable") or 0)
if N:
    apply_pose(pose3d("idle"))
    rx, ry = SC.render.resolution_x, SC.render.resolution_y
    SC.render.resolution_x, SC.render.resolution_y = 540, 702
    set_cam(9)
    for i in range(N):
        ARM.rotation_euler = (0, 0, 2 * math.pi * i / N)
        bpy.context.view_layer.update()
        render(f"turn_{i:03d}.png")
    SC.render.resolution_x, SC.render.resolution_y = rx, ry
    log(f"xoay 360°: {N} khung turn_###.png")

# hoạt ảnh vẫy tay cho GLB
ARM.rotation_euler = (0, 0, 0)
ARM.animation_data_create()
act = bpy.data.actions.new("wave")
ARM.animation_data.action = act
for pb in ARM.pose.bones:
    pb.rotation_mode = "QUATERNION"
keys = [(1, "idle", 0), (10, "wave", 0), (18, "wave", -40), (26, "wave", 0), (34, "wave", -40), (44, "idle", 0)]
for fr, nm, extra in keys:
    P = pose3d(nm)
    if extra and "forearm.L" in P:
        P["forearm.L"] = RY(-(S["poses"].get("wave", {"armL": (0, 30)})["armL"][1] + extra))
    apply_pose(P)
    for pb in ARM.pose.bones:
        pb.keyframe_insert("rotation_quaternion", frame=fr)
        pb.keyframe_insert("location", frame=fr)
SC.frame_start, SC.frame_end = 1, 44
SC.render.fps = 24
apply_pose(pose3d("idle"))
SC.frame_set(1)

# GLB
bpy.ops.object.select_all(action="DESELECT")
ARM.select_set(True)
for ob, _ in PARTS:
    ob.select_set(True)
bpy.context.view_layer.objects.active = ARM
glb = os.path.join(OUT, "character.glb")
try:
    kw = dict(filepath=glb, export_format="GLB", use_selection=True, export_animations=True, export_yup=True)
    try:
        bpy.ops.export_scene.gltf(export_vertex_color="MATERIAL", **kw)
    except TypeError:
        bpy.ops.export_scene.gltf(**kw)
    tris = sum(sum(len(p.vertices) - 2 for p in ob.data.polygons) for ob, _ in PARTS)
    log(f"GLB: character.glb ({tris:,} tam giác, cao {S['height_m']:.2f} m, rig {len(order)} xương, hoạt ảnh 'wave' 44 khung)")
except Exception as ex:
    log("GLB lỗi:", ex)

# STL in 3D
if S.get("stl"):
    ARM.animation_data.action = None
    apply_pose(pose3d("idle"))
    dg = bpy.context.evaluated_depsgraph_get()
    bm = bmesh.new()
    for ob, _ in PARTS:
        if ob.name.startswith(("whisker", "glass_")):
            continue
        me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
        me.transform(ob.matrix_world)
        bm.from_mesh(me)
        bpy.data.meshes.remove(me)
    me = bpy.data.meshes.new("print")
    bm.to_mesh(me)
    bm.free()
    po = bpy.data.objects.new("print", me)
    COLL.objects.link(po)
    mm = S["print_mm"]
    sc = (mm / 1000) / Htot
    po.scale = (sc, sc, sc)
    rm = po.modifiers.new("remesh", "REMESH")
    rm.mode = "VOXEL"
    rm.voxel_size = Htot * 0.006
    bpy.ops.object.select_all(action="DESELECT")
    po.select_set(True)
    bpy.context.view_layer.objects.active = po
    stl = os.path.join(OUT, "character_print.stl")
    try:
        bpy.ops.wm.stl_export(filepath=stl, export_selected_objects=True, apply_modifiers=True, global_scale=1000.0)
    except AttributeError:
        bpy.ops.export_mesh.stl(filepath=stl, use_selection=True, use_mesh_modifiers=True, global_scale=1000.0)
    unit_mm = mm / (T + G["extra_top"])
    limb_mm = 2 * r * unit_mm
    log(f"STL: character_print.stl cao {mm:.0f} mm (1 đầu = {unit_mm:.1f} mm), tay/ chân dày ~{limb_mm:.1f} mm")
    thin = []
    if limb_mm < 2:
        thin.append(f"tay/ chân {limb_mm:.1f} mm")
    if ears in ("round", "bear"):
        e_mm = 2 * 0.2 * 0.42 * unit_mm
        if e_mm < 2:
            thin.append(f"tai {e_mm:.1f} mm")
    if ears == "leaf":
        thin.append(f"lá {2 * 0.028 * unit_mm:.1f} mm, cuống {2 * 0.022 * unit_mm:.1f} mm")
    if ears == "rabbit":
        thin.append(f"tai thỏ {2 * 0.05 * unit_mm:.1f} mm")
    if S.get("glasses", "none") != "none":
        log(f"STL: bỏ gọng kính (chỉ dày ~{2 * 0.011 * unit_mm:.1f} mm, không in được) - in rời bằng dây/ tấm mỏng hoặc vẽ lên mặt")
    if thin:
        log("CẢNH BÁO chi tiết mỏng khi in (FDM nên ≥ 1,2-2 mm, resin ≥ 0,8-1 mm): " + "; ".join(thin) + " - làm dày, dán vào thân hoặc tăng cỡ in")
    log("STL: kiểm lại trong slicer (thành dày, phần nhô cần giá đỡ, đế); chân nhỏ có thể cần đế")

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "character.blend"))
log("đã lưu character.blend")
