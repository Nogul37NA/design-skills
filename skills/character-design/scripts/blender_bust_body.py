"""blender_bust_body.py - chạy BÊN TRONG Blender: lấy một tượng bán thân tả thực (GLB có texture, ví dụ từ công cụ
AI/ photogrammetry), giữ nguyên đầu - cổ - vai, dựng tiếp thân - tay - chân tỉ lệ người thật nối liền bên dưới,
lấy màu áo và màu da từ chính texture, gắn khung xương 15 xương, đặt dáng, render và xuất GLB.

    blender -b --factory-startup -P blender_bust_body.py -- bust.glb ./out [--height 1.70] [--preview]
            [--pants #2B2F3A] [--shoes #F4F4F2] [--turntable 24]

Giả định: tượng nhìn về -Y, trục Z hướng lên, đáy tượng cắt ngang ngực/ vai. Đã thử với Blender 5.2.
"""
import math
import os
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SRC, OUT = argv[0], argv[1]


def opt(name, dflt):
    return argv[argv.index(name) + 1] if name in argv else dflt


HEIGHT = float(opt("--height", 1.70))
PV = "--preview" in argv
TURN = int(opt("--turntable", 0))
K = HEIGHT / 1.70
os.makedirs(OUT, exist_ok=True)


def log(*a):
    print("[bust]", *a, flush=True)


def sstep(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def s2l(c):
    c = np.asarray(c, dtype=float)
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def hex_lin(h):
    h = h.lstrip("#")
    return s2l([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])


bpy.ops.wm.read_factory_settings(use_empty=True)
SC = bpy.context.scene
COLL = SC.collection
try:
    bpy.ops.import_scene.gltf(filepath=SRC, merge_vertices=True)  # hàn đỉnh tách ở đường nối UV, nếu không giảm lưới sẽ rách
except TypeError:
    bpy.ops.import_scene.gltf(filepath=SRC)
meshes = [o for o in SC.objects if o.type == "MESH"]
if len(meshes) > 1:
    bpy.ops.object.select_all(action="DESELECT")
    for o in meshes:
        o.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    bpy.ops.object.join()
BUST = [o for o in SC.objects if o.type == "MESH"][0]
for o in list(SC.objects):
    if o is not BUST:
        bpy.data.objects.remove(o)
BUST.parent = None
BUST.data.transform(BUST.matrix_world)
BUST.matrix_world = Matrix.Identity(4)
# đổi texture thành màu đỉnh TRƯỚC khi giảm lưới: giảm lưới làm vỡ UV, còn màu đỉnh thì nội suy liền mạch
_me = BUST.data
_img = None
for m in _me.materials:
    if m and m.node_tree:
        for n in m.node_tree.nodes:
            if n.type == "TEX_IMAGE" and n.image:
                _img = n.image
_nv = len(_me.vertices)
_col = np.ones((_nv, 4), dtype=np.float32)
if _img and _me.uv_layers.active:
    px = np.array(_img.pixels[:], dtype=np.float32).reshape(_img.size[1], _img.size[0], -1)
    nl = len(_me.loops)
    uv = np.zeros(nl * 2, dtype=np.float32)
    _me.uv_layers.active.data.foreach_get("uv", uv)
    uv = uv.reshape(-1, 2)
    vi = np.zeros(nl, dtype=np.int32)
    _me.loops.foreach_get("vertex_index", vi)
    xi = np.clip((uv[:, 0] % 1 * (px.shape[1] - 1)).astype(np.int32), 0, px.shape[1] - 1)
    yi = np.clip((uv[:, 1] % 1 * (px.shape[0] - 1)).astype(np.int32), 0, px.shape[0] - 1)
    _col[vi, :3] = s2l(px[yi, xi, :3])
    del px, uv
else:
    log("CẢNH BÁO: không thấy texture/ UV - tượng sẽ không có màu")
_ca = _me.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
_ca.data.foreach_set("color", _col.ravel())
_pos = np.zeros(_nv * 3, dtype=np.float32)
_me.vertices.foreach_get("co", _pos)
_pos = _pos.reshape(-1, 3)
tris0 = sum(len(p.vertices) - 2 for p in BUST.data.polygons)
target = 110000 if PV else 380000
if tris0 > target:
    wd = BUST.modifiers.new("weld", "WELD")  # đỉnh trùng vị trí ở mép mảnh UV phải hàn lại, nếu không giảm lưới xé thành lỗ
    wd.merge_threshold = 1e-5
    md = BUST.modifiers.new("dec", "DECIMATE")
    md.ratio = target / tris0
    bpy.context.view_layer.update()
    me2 = bpy.data.meshes.new_from_object(BUST.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    BUST.modifiers.clear()
    old = BUST.data
    BUST.data = me2
    bpy.data.meshes.remove(old)
me = BUST.data
# pháp tuyến tuỳ biến của tệp gốc không còn đúng sau khi giảm lưới -> bỏ, để Blender tính lại
for _an in ("custom_normal", "sharp_face", "sharp_edge"):
    if _an in me.attributes:
        me.attributes.remove(me.attributes[_an])
# gán lại màu cho lưới đã giảm theo 4 đỉnh gốc gần nhất (giảm lưới có thể để lại đỉnh trắng)
from mathutils.kdtree import KDTree
_step = max(1, _nv // 900000)
_ids = np.arange(0, _nv, _step)
kd = KDTree(len(_ids))
for j, i in enumerate(_ids):
    kd.insert(_pos[i], j)
kd.balance()
_src = _col[_ids]
nc = np.ones((len(me.vertices), 4), dtype=np.float32)
for v in me.vertices:
    hits = kd.find_n(v.co, 4)
    w = np.array([1.0 / (h[2] + 1e-6) for h in hits])
    nc[v.index, :3] = (_src[[h[1] for h in hits], :3] * w[:, None]).sum(axis=0) / w.sum()
if "Col" in me.color_attributes:
    me.color_attributes.remove(me.color_attributes["Col"])
me.color_attributes.new("Col", "FLOAT_COLOR", "POINT").data.foreach_set("color", nc.ravel())
del kd, _pos, _col, _src
_E = np.array([e.vertices[:] for e in me.edges])
# lọc trung vị: đỉnh nằm trên mép mảnh UV hay lấy nhầm màu nền của texture -> thành hạt lấm tấm
_n = len(me.vertices)
_deg = np.zeros(_n, dtype=np.int64)
_nb = np.full((_n, 10), -1, dtype=np.int64)
for _a, _b in np.vstack([_E, _E[:, ::-1]]):
    if _deg[_a] < 10:
        _nb[_a, _deg[_a]] = _b
        _deg[_a] += 1
for _ in range(3):
    _v = np.where(_nb[:, :, None] >= 0, nc[np.maximum(_nb, 0), :3], np.nan)
    _m = np.nanmedian(_v, axis=1)
    _bad = (np.abs(nc[:, :3] - _m).max(axis=1) > 0.07) & (_deg > 2)
    nc[_bad, :3] = _m[_bad]
me.color_attributes["Col"].data.foreach_set("color", nc.ravel())
_d = np.abs(nc[_E[:, 0], :3] - nc[_E[:, 1], :3]).max(axis=1)
_ei = np.zeros(len(me.loops), dtype=np.int64)
me.loops.foreach_get("edge_index", _ei)
_open = int((np.bincount(_ei, minlength=len(me.edges)) == 1).sum())
log(f"sau giảm lưới: {len(me.vertices):,} đỉnh, {_open:,} cạnh hở ({100 * _open / max(1, len(me.edges)):.1f}%)")
log(f"tượng: {tris0:,} -> {sum(len(p.vertices) - 2 for p in me.polygons):,} tam giác")


def coords():
    a = np.zeros(len(me.vertices) * 3)
    me.vertices.foreach_get("co", a)
    return a.reshape(-1, 3)


co = coords()
zt, zb = co[:, 2].max(), co[:, 2].min()
Hb = zt - zb
best = (1e9, 0, 0, 0)
for zi in np.linspace(zb + 0.22 * Hb, zb + 0.72 * Hb, 70):
    sel = co[np.abs(co[:, 2] - zi) < Hb * 0.012]
    if len(sel) > 20:
        w = np.ptp(sel[:, 0])
        if w < best[0]:
            best = (w, zi, sel[:, 0].mean(), sel[:, 1].mean())
neck_w, zn, ncx, ncy = best
head_h = (zt - zn) * 0.84
SCL = (HEIGHT / 7.4) / head_h
me.transform(Matrix.Translation((0, 0, HEIGHT)) @ Matrix.Scale(SCL, 4) @ Matrix.Translation((-ncx, -ncy, -zt)))
co = coords()
zb = co[:, 2].min()
ZN = HEIGHT - (zt - zn) * SCL
Z0 = zb + 0.075 * (HEIGHT - zb)
bm = bmesh.new()
bm.from_mesh(me)
bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, Z0), plane_no=(0, 0, 1), clear_inner=True)
bm.to_mesh(me)
me.update()
bm.faces.ensure_lookup_table()
BVH = BVHTree.FromBMesh(bm)
co = coords()
sl = co[np.abs(co[:, 2] - Z0) < 0.01]
CX, CY = float((sl[:, 0].max() + sl[:, 0].min()) / 2), float((sl[:, 1].max() + sl[:, 1].min()) / 2)
log(f"tỉ lệ x{SCL:.3f}; cao {HEIGHT:.2f} m; cổ z={ZN:.3f}; mặt cắt nối z={Z0:.3f}; vai rộng {np.ptp(sl[:, 0]):.3f} m, sâu {np.ptp(sl[:, 1]):.3f} m")

CL = bm.verts.layers.float_color.get("Col")


def tex_at(face_index):
    if CL is None or face_index is None:
        return None
    f = bm.faces[face_index]
    return np.mean([np.array(v[CL][:3]) for v in f.verts], axis=0)


NR = 96
RING, RCOL = [], []
for i in range(NR):
    a = 2 * math.pi * i / NR
    d = Vector((math.sin(a), -math.cos(a), 0))
    loc, nor, idx, dist = BVH.ray_cast(Vector((CX, CY, Z0 + 0.004)) + d * 2.0, -d, 4.0)
    RING.append(None if loc is None else (loc - Vector((CX, CY, loc.z))).length)
    RCOL.append(tex_at(idx))
med = float(np.median([r for r in RING if r]))
RING = [r if r else med for r in RING]
cols_ok = [c for c in RCOL if c is not None]
POLO = np.mean(cols_ok, axis=0) if cols_ok else hex_lin("#1F4FC4")
RCOL = [c if c is not None else POLO for c in RCOL]
sk = []
for fz in (0.42, 0.5, 0.58, 0.8):
    for dx in (-0.055, -0.035, 0.035, 0.055):
        loc, nor, idx, dist = BVH.ray_cast(Vector((dx * K, -1.0, HEIGHT - (HEIGHT - ZN) * fz)), Vector((0, 1, 0)), 3.0)
        c = tex_at(idx)
        if c is not None:
            sk.append(c)
if sk:
    sk = sorted(sk, key=lambda c: c[0] * 0.3 + c[1] * 0.6 + c[2] * 0.1)
    SKIN = np.mean(sk[len(sk) // 2:], axis=0)
else:
    SKIN = hex_lin("#E8B690")
PANTS, SHOES = hex_lin(opt("--pants", "#2B2F3A")), hex_lin(opt("--shoes", "#D9D9D4"))
log("màu áo (tuyến tính)", np.round(POLO, 3), "màu da", np.round(SKIN, 3))

# ---------- dựng thân ----------
PARTS = []  # (object, bone, label)


def add(name, bmx, bone):
    m = bpy.data.meshes.new(name)
    bmx.to_mesh(m)
    bmx.free()
    o = bpy.data.objects.new(name, m)
    COLL.objects.link(o)
    PARTS.append((o, bone, name))
    return o


def ellipsoid(name, cen, rad, bone, rot=None):
    b = bmesh.new()
    M = Matrix.Translation(cen) @ (rot.to_4x4() if rot is not None else Matrix.Identity(4)) @ Matrix.Diagonal((*rad, 1))
    bmesh.ops.create_uvsphere(b, u_segments=28, v_segments=14, radius=1.0, matrix=M)
    return add(name, b, bone)


def limb(name, a, b_, ra, rb, bone):
    b = bmesh.new()
    d = b_ - a
    q = d.normalized().to_track_quat("Z", "Y").to_matrix().to_4x4()
    bmesh.ops.create_cone(b, cap_ends=False, segments=24, radius1=ra, radius2=rb, depth=d.length, matrix=Matrix.Translation((a + b_) / 2) @ q)
    bmesh.ops.create_uvsphere(b, u_segments=24, v_segments=12, radius=ra, matrix=Matrix.Translation(a))
    bmesh.ops.create_uvsphere(b, u_segments=24, v_segments=12, radius=rb, matrix=Matrix.Translation(b_))
    return add(name, b, bone)


HEM = 0.875 * K
ZS = [Z0 - 0.13 * K, 1.07 * K, HEM]
AS = [0.158 * K, 0.142 * K, 0.158 * K]
# độ sâu thân lấy theo chính mặt cắt của tượng, không cho ngực phồng hơn tượng
_fr = float(np.mean([RING[i] for i in (0, 1, NR - 1)]))
_bk = float(np.mean([RING[NR // 2 + i] for i in (-1, 0, 1)]))
_dp = min(max((_fr + _bk) / 2, 0.088 * K), 0.105 * K)
BS = [_dp * 1.16, _dp * 1.08, _dp * 1.14]
YB = CY + (_bk - _fr) / 2  # trục thân - chân đặt dưới tâm lồng ngực của tượng, không phải dưới cổ
log(f"dáng nghiêng: sâu ngực {2 * _dp:.3f} m, trục thân lệch {YB:+.3f} m so với cổ")


def r_ell(a, a_, b_):
    n = 2.5
    return 1.0 / ((abs(math.sin(a)) / a_) ** n + (abs(math.cos(a)) / b_) ** n) ** (1 / n)


b = bmesh.new()
rings = []
zlist = [Z0 + 0.03 * K, Z0] + list(np.linspace(Z0 - 0.02 * K, HEM, 26))
for z in zlist:
    t = sstep(0.0, 0.13 * K, Z0 - z)
    a_ = float(np.interp(-z, [-ZS[0], -ZS[1], -ZS[2]], AS))
    b_ = float(np.interp(-z, [-ZS[0], -ZS[1], -ZS[2]], BS))
    ring = []
    for i in range(NR):
        a = 2 * math.pi * i / NR
        rr = (RING[i] * (0.965 if z > Z0 else 0.99)) * (1 - t) + r_ell(a, a_, b_) * t
        cx, cy = CX * (1 - t), CY * (1 - t) + YB * t
        ring.append(b.verts.new((cx + rr * math.sin(a), cy - rr * math.cos(a), z)))
    rings.append(ring)
for r1, r2 in zip(rings, rings[1:]):
    for i in range(NR):
        b.faces.new((r1[i], r2[i], r2[(i + 1) % NR], r1[(i + 1) % NR]))
b.faces.new(rings[0])
b.faces.new(list(reversed(rings[-1])))
b.normal_update()
add("torso", b, "spine")
ellipsoid("pelvis", Vector((0, YB, 0.93 * K)), (0.154 * K, min(0.104 * K, _dp * 1.05), 0.13 * K), "spine")
BONES = {"root": (Vector((0, 0, 0)), Vector((0, 0, 0.3 * K)), None),
         "spine": (Vector((0, YB, 0.95 * K)), Vector((0, 0, ZN)), "root"),
         "head": (Vector((0, 0, ZN)), Vector((0, 0, HEIGHT)), "spine")}
A0 = 28.0
SA, CA = math.sin(math.radians(A0)), math.cos(math.radians(A0))
SHJ = {}
for s_, sfx in ((-1, "R"), (1, "L")):
    side_r = RING[NR // 4] if s_ > 0 else RING[3 * NR // 4]
    sh = Vector((CX + s_ * (side_r - 0.062 * K), CY + 0.005, Z0 + 0.02 * K))
    d = Vector((s_ * SA, 0, -CA))
    el = sh + d * 0.285 * K
    wr = el + d * 0.25 * K
    tip = wr + d * 0.15 * K
    SHJ[sfx] = sh
    limb(f"upper_arm.{sfx}", sh, el, 0.049 * K, 0.041 * K, f"upper_arm.{sfx}")
    limb(f"sleeve.{sfx}", sh, sh.lerp(el, 0.55), 0.056 * K, 0.055 * K, f"upper_arm.{sfx}")
    limb(f"forearm.{sfx}", el, wr, 0.041 * K, 0.031 * K, f"forearm.{sfx}")
    rot = d.to_track_quat("Z", "Y").to_matrix()
    ellipsoid(f"hand.{sfx}", wr + d * 0.07 * K, (0.043 * K, 0.024 * K, 0.08 * K), f"hand.{sfx}", rot)
    ellipsoid(f"thumb.{sfx}", wr + d * 0.05 * K + Vector((0, -0.03 * K, 0)), (0.015 * K, 0.016 * K, 0.04 * K), f"hand.{sfx}", rot)
    BONES[f"upper_arm.{sfx}"] = (sh, el, "spine")
    BONES[f"forearm.{sfx}"] = (el, wr, f"upper_arm.{sfx}")
    BONES[f"hand.{sfx}"] = (wr, tip, f"forearm.{sfx}")
    hip = Vector((s_ * 0.09 * K, YB, 0.90 * K))
    kn = Vector((s_ * 0.086 * K, YB - 0.005 * K, 0.49 * K))
    an = Vector((s_ * 0.082 * K, YB + 0.012 * K, 0.08 * K))
    limb(f"thigh.{sfx}", hip, kn, 0.084 * K, 0.06 * K, f"thigh.{sfx}")
    limb(f"shin.{sfx}", kn, an, 0.058 * K, 0.045 * K, f"shin.{sfx}")
    ellipsoid(f"foot.{sfx}", Vector((s_ * 0.084 * K, YB - 0.04 * K, 0.036 * K)), (0.046 * K, 0.102 * K, 0.036 * K), f"foot.{sfx}")
    BONES[f"thigh.{sfx}"] = (hip, kn, "root")
    BONES[f"shin.{sfx}"] = (kn, an, f"thigh.{sfx}")
    BONES[f"foot.{sfx}"] = (an, Vector((s_ * 0.084 * K, YB - 0.14 * K, 0.02 * K)), f"shin.{sfx}")
ORDER = ["root", "spine", "head"] + [f"{n}.{s}" for s in ("R", "L") for n in ("upper_arm", "forearm", "hand", "thigh", "shin", "foot")]
bidx = {n: i for i, n in enumerate(ORDER)}

# gộp thân thành một lưới liền
src = bmesh.new()
trees = []
for o, bn, nm in PARTS:
    b1 = bmesh.new()
    b1.from_mesh(o.data)
    trees.append((BVHTree.FromBMesh(b1), bn, nm))
    src.from_mesh(o.data)
m0 = bpy.data.meshes.new("body_src")
src.to_mesh(m0)
src.free()
o0 = bpy.data.objects.new("body_src", m0)
COLL.objects.link(o0)
rm = o0.modifiers.new("remesh", "REMESH")
rm.mode = "VOXEL"
rm.voxel_size = (0.011 if PV else 0.0065) * K
rm.use_smooth_shade = True
sm = o0.modifiers.new("smooth", "SMOOTH")
sm.factor = 0.5
sm.iterations = 4 if PV else 7
bpy.context.view_layer.update()
bme = bpy.data.meshes.new_from_object(o0.evaluated_get(bpy.context.evaluated_depsgraph_get()))
bpy.data.objects.remove(o0)
for o, _, _ in PARTS:
    bpy.data.objects.remove(o)
# bỏ phần chui lên trong tượng để không lộ qua khe
bb = bmesh.new()
bb.from_mesh(bme)
bmesh.ops.bisect_plane(bb, geom=bb.verts[:] + bb.edges[:] + bb.faces[:], plane_co=(0, 0, Z0 + 0.012 * K), plane_no=(0, 0, -1), clear_inner=True)
bb.to_mesh(bme)
bb.free()
for p in bme.polygons:
    p.use_smooth = True
BODY = bpy.data.objects.new("body", bme)
COLL.objects.link(BODY)
NV = len(bme.vertices)
W = np.zeros((NV, len(ORDER)))
cols = np.ones((NV, 4))
for i, v in enumerate(bme.vertices):
    bi, bd = 0, 1e9
    for j, (tr, bn, nm) in enumerate(trees):
        d = tr.find_nearest(v.co)[3]
        if d is not None and d < bd:
            bd, bi = d, j
    bn, nm = trees[bi][1], trees[bi][2]
    W[i, bidx[bn]] = 1.0
    base = nm.split(".")[0]
    if base == "torso":
        a = math.atan2(v.co.x - CX, -(v.co.y - CY)) % (2 * math.pi)
        rc = RCOL[int(round(a / (2 * math.pi) * NR)) % NR]
        f = sstep(Z0 - 0.11 * K, Z0 - 0.005 * K, v.co.z)
        c = POLO * (1 - f) + rc * f
    elif base in ("sleeve", "upper_arm"):
        sfx_ = nm.split(".")[1]
        h_, t_ = BONES[f"upper_arm.{sfx_}"][0], BONES[f"upper_arm.{sfx_}"][1]
        ta = (v.co - h_).dot((t_ - h_).normalized()) / (t_ - h_).length
        c = POLO if ta < 0.55 else SKIN
        if 0.50 < ta < 0.55:
            c = POLO * 0.8
    elif base in ("forearm", "hand", "thumb"):
        c = SKIN
    elif base == "foot":
        c = SHOES
    else:
        c = POLO if v.co.z > HEM + 0.004 * K else PANTS  # gấu áo thẳng: mọi thứ trên gấu là áo
    cols[i, :3] = c
E = np.array([e.vertices[:] for e in bme.edges])
for _ in range(6 if PV else 12):
    acc = W.copy()
    cnt = np.ones(NV)
    np.add.at(acc, E[:, 0], W[E[:, 1]])
    np.add.at(acc, E[:, 1], W[E[:, 0]])
    np.add.at(cnt, E[:, 0], 1)
    np.add.at(cnt, E[:, 1], 1)
    W = acc / cnt[:, None]
for bnm, j in bidx.items():
    vg = BODY.vertex_groups.new(name=bnm)
    for i in np.nonzero(W[:, j] > 0.003)[0]:
        vg.add([int(i)], float(W[i, j]), "REPLACE")
ca = bme.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
ca.data.foreach_set("color", cols.ravel())
bm_ = bpy.data.materials.new("m_body")
bm_.use_nodes = True
nt = bm_.node_tree
bs = nt.nodes.get("Principled BSDF")
va = nt.nodes.new("ShaderNodeVertexColor")
va.layer_name = "Col"
nt.links.new(va.outputs["Color"], bs.inputs["Base Color"])
bs.inputs["Roughness"].default_value = 0.85
tc = nt.nodes.new("ShaderNodeTexCoord")
nz = nt.nodes.new("ShaderNodeTexNoise")
nz.inputs["Scale"].default_value = 260
nz.inputs["Detail"].default_value = 4
bp = nt.nodes.new("ShaderNodeBump")
bp.inputs["Strength"].default_value = 0.12
bp.inputs["Distance"].default_value = 0.002
nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
nt.links.new(nz.outputs["Fac"], bp.inputs["Height"])
nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
bme.materials.append(bm_)
me.materials.clear()
me.materials.append(bm_)
me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
me.update()
for nm_ in ("Specular IOR Level", "Specular"):
    if nm_ in bs.inputs:
        bs.inputs[nm_].default_value = 0.18
        break
log(f"thân: {NV:,} đỉnh, {sum(len(p.vertices) - 2 for p in bme.polygons):,} tam giác")

# trọng số cho tượng: đầu / thân, vai theo bắp tay một phần
co = coords()
gh, gs = BUST.vertex_groups.new(name="head"), BUST.vertex_groups.new(name="spine")
ga = {sfx: BUST.vertex_groups.new(name=f"upper_arm.{sfx}") for sfx in ("R", "L")}
for i in range(len(co)):
    x, y, z = co[i]
    wh = sstep(ZN - 0.035 * K, ZN + 0.03 * K, z)
    sfx = "L" if x > 0 else "R"
    dj = (Vector((x, y, z)) - SHJ[sfx]).length
    wa = 0.75 * (1 - sstep(0.035 * K, 0.1 * K, dj)) * (1 - wh)
    ws = max(0.0, 1 - wh - wa)
    if wh > 0.003:
        gh.add([i], wh, "REPLACE")
    if ws > 0.003:
        gs.add([i], ws, "REPLACE")
    if wa > 0.003:
        ga[sfx].add([i], wa, "REPLACE")

# ---------- khung xương ----------
ad = bpy.data.armatures.new("rig")
ARM = bpy.data.objects.new("rig", ad)
COLL.objects.link(ARM)
bpy.context.view_layer.objects.active = ARM
ARM.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
for nm in ORDER:
    h, t_, par = BONES[nm]
    eb = ad.edit_bones.new(nm)
    eb.head, eb.tail = h, t_
    if par:
        eb.parent = ad.edit_bones[par]
bpy.ops.object.mode_set(mode="OBJECT")
for o in (BUST, BODY):
    o.parent = ARM
    am = o.modifiers.new("rig", "ARMATURE")
    am.object = ARM
bpy.context.view_layer.update()
QREST = {}
for s_, sfx in ((-1, "R"), (1, "L")):
    q = Matrix.Rotation(math.radians(-s_ * A0), 3, "Y")
    QREST[f"upper_arm.{sfx}"] = QREST[f"forearm.{sfx}"] = QREST[f"hand.{sfx}"] = q


def RY(d):
    return Matrix.Rotation(math.radians(d), 3, "Y")


def RX(d):
    return Matrix.Rotation(math.radians(d), 3, "X")


def RZ(d):
    return Matrix.Rotation(math.radians(d), 3, "Z")


def arm(s, out_, fwd=0.0):
    return RY(-s * out_) @ RX(-fwd)


POSES = {
    "idle": {"upper_arm.R": arm(-1, 9, 4), "upper_arm.L": arm(1, 9, 4), "forearm.R": RX(-10), "forearm.L": RX(-10)},
    "wave": {"upper_arm.R": arm(-1, 9, 4), "forearm.R": RX(-10), "upper_arm.L": arm(1, 118, 10), "forearm.L": RY(-58), "hand.L": RY(-8), "head": RY(-4)},
    "walk": {"upper_arm.R": arm(-1, 8, 26), "forearm.R": RX(-22), "upper_arm.L": arm(1, 8, -22), "forearm.L": RX(-10),
             "thigh.L": RX(-24), "shin.L": RX(10), "thigh.R": RX(18), "shin.R": RX(26), "foot.R": RX(12), "spine": RX(2)},
    "arms_crossed": {"upper_arm.R": arm(-1, 16, 42), "forearm.R": RY(-96) @ RX(-10), "upper_arm.L": arm(1, 16, 36), "forearm.L": RY(96) @ RX(-10)},
}


def apply_pose(P):
    for pb in ARM.pose.bones:
        pb.matrix_basis = Matrix.Identity(4)
    bpy.context.view_layer.update()
    R = {}
    for nm in ORDER:
        pb = ARM.pose.bones[nm]
        bn = pb.bone
        own = P.get(nm, Matrix.Identity(3))
        par = bn.parent.name if bn.parent else None
        Racc = (R[par] @ own) if par else own
        R[nm] = Racc
        hr = bn.head_local
        if par:
            pp = ARM.pose.bones[par]
            hnow = pp.matrix @ pp.bone.matrix_local.inverted() @ hr
        else:
            hnow = hr
        Rapp = Racc @ QREST[nm].inverted() if nm in QREST else Racc
        pb.matrix = Matrix.Translation(hnow) @ Rapp.to_4x4() @ Matrix.Translation(-hr) @ bn.matrix_local
        bpy.context.view_layer.update()


# ---------- cảnh, render ----------
world = bpy.data.worlds.new("w")
SC.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = (*hex_lin(opt("--background", "#E9ECF1")), 1)
world.node_tree.nodes["Background"].inputs["Strength"].default_value = 1.0


def light(name, loc, power, size):
    ld = bpy.data.lights.new(name, "AREA")
    ld.energy = power * HEIGHT ** 2
    ld.size = size * HEIGHT
    o = bpy.data.objects.new(name, ld)
    COLL.objects.link(o)
    o.location = Vector(loc) * HEIGHT
    o.rotation_euler = (Vector((0, 0, HEIGHT * 0.55)) - o.location).to_track_quat("-Z", "Y").to_euler()


light("key", (-1.4, -2.2, 1.7), 60, 1.8)
light("fill", (1.8, -1.6, 0.9), 30, 2.2)
light("rim", (0.6, 2.2, 1.6), 40, 1.4)
cd = bpy.data.cameras.new("cam")
cd.type = "ORTHO"
CAM = bpy.data.objects.new("cam", cd)
COLL.objects.link(CAM)
SC.camera = CAM


def set_cam(scale, zc, deg=0.0):
    el = math.radians(deg)
    cd.ortho_scale = scale
    CAM.location = (0, -10 * math.cos(el), zc + 10 * math.sin(el))
    CAM.rotation_euler = (math.radians(90) - el, 0, 0)


for e in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
    try:
        SC.render.engine = e
        break
    except TypeError:
        pass
try:
    SC.eevee.taa_render_samples = 16 if PV else 64
except AttributeError:
    pass
SC.view_settings.view_transform = "Standard"
SC.render.image_settings.file_format = "PNG"


def render(name, w, h):
    SC.render.resolution_x, SC.render.resolution_y = (w // 2, h // 2) if PV else (w, h)
    SC.render.filepath = os.path.join(OUT, name)
    bpy.ops.render.render(write_still=True)


apply_pose(POSES["idle"])
for nm, deg in (("front", 0), ("three_quarter", 45), ("side", 90), ("back", 180)):
    ARM.rotation_euler = (0, 0, math.radians(deg))
    set_cam(HEIGHT * 1.12, HEIGHT * 0.5)
    render(f"view_{nm}.png", 700, 1200)
ARM.rotation_euler = (0, 0, math.radians(20))
set_cam(HEIGHT * 0.5, HEIGHT * 0.8)
render("closeup.png", 900, 900)
for nm in ("wave", "walk", "arms_crossed"):
    apply_pose(POSES[nm])
    ARM.rotation_euler = (0, 0, math.radians(22))
    set_cam(HEIGHT * 1.2, HEIGHT * 0.52, 6)
    render(f"pose_{nm}.png", 800, 1200)
if TURN:
    apply_pose(POSES["idle"])
    set_cam(HEIGHT * 1.15, HEIGHT * 0.5, 6)
    for i in range(TURN):
        ARM.rotation_euler = (0, 0, 2 * math.pi * i / TURN)
        render(f"turn_{i:03d}.png", 480, 800)
log("đã render 4 góc, cận cảnh, 3 dáng" + (f", {TURN} khung xoay" if TURN else ""))

# hoạt ảnh vẫy tay + xuất
ARM.rotation_euler = (0, 0, 0)
ARM.animation_data_create()
act = bpy.data.actions.new("wave")
ARM.animation_data.action = act
for pb in ARM.pose.bones:
    pb.rotation_mode = "QUATERNION"
for fr, nm, ex in ((1, "idle", 0), (12, "wave", 0), (20, "wave", -34), (28, "wave", 0), (36, "wave", -34), (48, "idle", 0)):
    P = dict(POSES[nm])
    if ex:
        P["forearm.L"] = RY(-58 - ex)
    apply_pose(P)
    for pb in ARM.pose.bones:
        pb.keyframe_insert("rotation_quaternion", frame=fr)
        pb.keyframe_insert("location", frame=fr)
SC.frame_start, SC.frame_end = 1, 48
SC.render.fps = 24
apply_pose(POSES["idle"])
SC.frame_set(1)
bpy.ops.object.select_all(action="DESELECT")
for o in (ARM, BUST, BODY):
    o.select_set(True)
bpy.context.view_layer.objects.active = ARM
glb = os.path.join(OUT, "character.glb")
kw = dict(filepath=glb, export_format="GLB", use_selection=True, export_animations=True, export_yup=True)
try:
    try:
        bpy.ops.export_scene.gltf(export_vertex_color="MATERIAL", **kw)
    except TypeError:
        bpy.ops.export_scene.gltf(**kw)
    tr = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in (BUST, BODY))
    log(f"GLB: character.glb ({tr:,} tam giác, {os.path.getsize(glb) / 1e6:.1f} MB, rig {len(ORDER)} xương, hoạt ảnh 'wave')")
except Exception as ex:
    log("GLB lỗi:", ex)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "character.blend"))
log("đã lưu character.blend")
