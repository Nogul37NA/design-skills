"""blender_scene.py - chạy BÊN TRONG Blender: dựng cảnh chụp sản phẩm từ spec JSON và render.

    blender -b --factory-startup -P blender_scene.py -- scene.json ./out

(Thường gọi qua `py d3.py render scene.json --out ./out`.) Đã thử với Blender 5.2; dùng API ổn định từ 4.2.

Spec (mét, trục Z hướng lên, máy ảnh mặc định nhìn từ phía -Y):
{
  "resolution": [1600, 1600], "engine": "cycles|eevee", "samples": 96, "transparent": false,
  "backdrop": {"color": "#EDE6DA", "roughness": 0.85} | false,
  "lighting": "studio|soft|dramatic", "exposure": 0, "world": "#FFFFFF", "world_strength": 0.15,
  "camera": {"lens": 85, "azimuth": 20, "elevation": 12, "fill": 0.8, "dof": false, "fstop": 4},
  "objects": [
    {"type": "box", "size": [0.12, 0.12, 0.18], "bevel": 0.006, "location": [0, 0, 0], "rotation": [0, 0, 15], "material": {...}},
    {"type": "cylinder", "radius": 0.04, "depth": 0.12, ...}, {"type": "sphere", "radius": 0.05},
    {"type": "torus", "major": 0.05, "minor": 0.015}, {"type": "cone", "radius": 0.05, "depth": 0.1},
    {"type": "lathe", "profile": [[r, z], ...], "segments": 96}            # chai, cốc, lọ: xoay mặt cắt
    {"type": "text", "body": "Lộc Trà", "size": 0.05, "extrude": 0.008, "font": "C:/Windows/Fonts/segoeui.ttf"},
    {"type": "import", "path": "model.glb", "fit": 0.25}                    # obj/ glb/ gltf/ stl/ fbx, co về cao 0,25 m
  ],
  "turntable": {"frames": 36} (tuỳ chọn), "save_blend": true
}
material: {"preset": "plastic_matte|plastic_gloss|ceramic|metal|brushed_metal|gold|glass|paper|rubber|wood|emissive",
           "color": "#hex", "roughness": .., "metallic": .., "transmission": .., "coat": .., "image": "nhan.png"}
"location" là vị trí ĐÁY vật (z = 0 là đặt trên sàn). "rotation" độ (x, y, z).
"""
import json
import math
import os
import sys

import bpy
import bmesh
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SPEC_PATH = argv[0] if argv else "scene.json"
OUT = argv[1] if len(argv) > 1 else "out"
os.makedirs(OUT, exist_ok=True)
with open(SPEC_PATH, encoding="utf-8") as f:
    SPEC = json.load(f)
BASE = os.path.dirname(os.path.abspath(SPEC_PATH))


def log(*a):
    print("[scene]", *a, flush=True)


def hex_lin(h, a=1.0):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    c = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return (*c, a)


def setin(node, names, value):
    for n in names if isinstance(names, (list, tuple)) else [names]:
        if n in node.inputs:
            node.inputs[n].default_value = value
            return True
    return False


PRESETS = {
    "plastic_matte": dict(roughness=0.55, metallic=0.0),
    "plastic_gloss": dict(roughness=0.18, metallic=0.0, coat=0.3),
    "ceramic": dict(roughness=0.12, metallic=0.0, coat=0.6),
    "metal": dict(roughness=0.25, metallic=1.0),
    "brushed_metal": dict(roughness=0.38, metallic=1.0),
    "gold": dict(color="#D4A64A", roughness=0.22, metallic=1.0),
    "glass": dict(color="#FFFFFF", roughness=0.02, transmission=1.0, ior=1.45),
    "paper": dict(roughness=0.9, metallic=0.0),
    "rubber": dict(roughness=0.8, metallic=0.0),
    "wood": dict(color="#9C6B3F", roughness=0.6),
    "emissive": dict(roughness=0.5, emission=4.0),
}


def make_material(spec, name):
    spec = dict(spec or {})
    p = PRESETS.get(spec.get("preset", "plastic_matte"), {})
    m = dict(p)
    m.update({k: v for k, v in spec.items() if k != "preset"})
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    col = hex_lin(m.get("color", "#B9B2A6"))
    setin(bsdf, "Base Color", col)
    setin(bsdf, "Roughness", float(m.get("roughness", 0.5)))
    setin(bsdf, "Metallic", float(m.get("metallic", 0.0)))
    if m.get("ior"):
        setin(bsdf, "IOR", float(m["ior"]))
    if m.get("transmission"):
        setin(bsdf, ["Transmission Weight", "Transmission"], float(m["transmission"]))
    if m.get("coat"):
        setin(bsdf, ["Coat Weight", "Clearcoat"], float(m["coat"]))
        setin(bsdf, ["Coat Roughness"], 0.08)
    if m.get("emission"):
        setin(bsdf, ["Emission Color", "Emission"], col)
        setin(bsdf, "Emission Strength", float(m["emission"]))
    if m.get("image"):
        path = m["image"] if os.path.isabs(m["image"]) else os.path.join(BASE, m["image"])
        if os.path.exists(path):
            tex = nt.nodes.new("ShaderNodeTexImage")
            tex.image = bpy.data.images.load(path)
            tex.extension = "CLIP" if m.get("clip", True) else "REPEAT"
            nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
            if m.get("image_alpha_mix", True) and "Alpha" in tex.outputs:
                mix = nt.nodes.new("ShaderNodeMix")
                mix.data_type = "RGBA"
                nt.links.new(tex.outputs["Alpha"], mix.inputs["Factor"])
                mix.inputs["A"].default_value = col
                nt.links.new(tex.outputs["Color"], mix.inputs["B"])
                nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
        else:
            log("KHÔNG THẤY ẢNH:", path)
    return mat


def link(obj):
    bpy.context.scene.collection.objects.link(obj)
    return obj


def smooth(obj):
    for p in obj.data.polygons:
        p.use_smooth = True


def add_bevel(obj, width, segments=4):
    if width and width > 0:
        md = obj.modifiers.new("Bevel", "BEVEL")
        md.width = width
        md.segments = segments
        md.limit_method = "ANGLE"
        try:
            md.harden_normals = True
        except Exception:
            pass
        smooth(obj)


def mesh_from(name, verts, faces, uvs=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    if uvs:
        uvl = me.uv_layers.new(name="UVMap")
        for poly in me.polygons:
            for li, vi in zip(poly.loop_indices, poly.vertices):
                uvl.data[li].uv = uvs[(poly.index, vi)] if (poly.index, vi) in uvs else uvs.get(vi, (0, 0))
    me.update()
    return link(bpy.data.objects.new(name, me))


def lathe(name, profile, segs):
    """profile: [[r,z],...] từ đáy lên. Tạo lưới quay + UV (u theo góc, v theo chiều cao) cho dán nhãn."""
    n = len(profile)
    zs = [p[1] for p in profile]
    z0, z1 = min(zs), max(zs)
    verts, faces = [], []
    for s in range(segs + 1):  # cột trùng ở seam để UV không bị kéo; u = 0,5 quay về máy ảnh (-Y)
        a = 2 * math.pi * s / segs - 1.5 * math.pi
        for r, z in profile:
            verts.append((r * math.cos(a), r * math.sin(a), z))
    for s in range(segs):
        for i in range(n - 1):
            a, b = s * n + i, (s + 1) * n + i
            faces.append((a, b, b + 1, a + 1))
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    uvl = me.uv_layers.new(name="UVMap")
    for poly in me.polygons:
        for li, vi in zip(poly.loop_indices, poly.vertices):
            s, i = divmod(vi, n)
            uvl.data[li].uv = (s / segs, (profile[i][1] - z0) / max(z1 - z0, 1e-6))
    me.update()
    obj = link(bpy.data.objects.new(name, me))
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)  # gộp seam và tâm nắp (r = 0)
    bm.to_mesh(me)
    bm.free()
    smooth(obj)
    try:  # cạnh gãy > 40° giữ sắc (Blender 4.1+)
        me.set_sharp_from_angle(angle=math.radians(40))
    except Exception:
        pass
    return obj


def import_model(o):
    path = o["path"] if os.path.isabs(o["path"]) else os.path.join(BASE, o["path"])
    ext = os.path.splitext(path)[1].lower()
    before = set(bpy.data.objects)
    if ext == ".obj":
        bpy.ops.wm.obj_import(filepath=path)
    elif ext in (".glb", ".gltf"):
        bpy.ops.import_scene.gltf(filepath=path)
    elif ext == ".stl":
        bpy.ops.wm.stl_import(filepath=path)
    elif ext == ".fbx":
        bpy.ops.import_scene.fbx(filepath=path)
    else:
        raise SystemExit("Định dạng chưa hỗ trợ: " + ext)
    new = [ob for ob in bpy.data.objects if ob not in before]
    meshes = [ob for ob in new if ob.type == "MESH"]
    piv = bpy.data.objects.new(o.get("name", "Imported"), None)
    link(piv)
    for ob in new:
        if ob.parent is None:
            ob.parent = piv
    bpy.context.view_layer.update()
    mn, mx = bbox(meshes)
    size = mx - mn
    if o.get("fit"):
        sc = o["fit"] / max(size.z, 1e-6) if o.get("fit_axis", "z") == "z" else o["fit"] / max(size.x, size.y, size.z)
        piv.scale = (sc, sc, sc)
        bpy.context.view_layer.update()
        mn, mx = bbox(meshes)
    c = (mn + mx) / 2
    piv.location -= Vector((c.x, c.y, mn.z))
    bpy.context.view_layer.update()
    if o.get("material"):
        mat = make_material(o["material"], "Mat_" + piv.name)
        for ob in meshes:
            ob.data.materials.clear()
            ob.data.materials.append(mat)
    log(f"Nhập {os.path.basename(path)}: {len(meshes)} lưới, kích thước {size.x:.3f} x {size.y:.3f} x {size.z:.3f} (trước khi co)")
    return piv, meshes


def bbox(objs):
    pts = []
    for ob in objs:
        if ob.type in ("MESH", "FONT", "CURVE"):
            pts += [ob.matrix_world @ Vector(c) for c in ob.bound_box]
    if not pts:
        return Vector((0, 0, 0)), Vector((0, 0, 0))
    mn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    return mn, mx


def build_object(o, k):
    t = o.get("type", "box")
    name = o.get("name", f"{t}_{k}")
    loc = Vector(o.get("location", [0, 0, 0]))
    obj, extra = None, []
    if t == "box":
        sx, sy, sz = o.get("size", [0.1, 0.1, 0.1])
        bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0))
        obj = bpy.context.active_object
        obj.scale = (sx, sy, sz)
        bpy.ops.object.transform_apply(scale=True)
        obj.location = loc + Vector((0, 0, sz / 2))
        add_bevel(obj, o.get("bevel", min(sx, sy, sz) * 0.04))
    elif t == "cylinder":
        r, d = o.get("radius", 0.04), o.get("depth", 0.1)
        bpy.ops.mesh.primitive_cylinder_add(vertices=o.get("segments", 96), radius=r, depth=d, location=(0, 0, 0), calc_uvs=True)
        obj = bpy.context.active_object
        obj.location = loc + Vector((0, 0, d / 2))
        add_bevel(obj, o.get("bevel", r * 0.06))
    elif t == "sphere":
        r = o.get("radius", 0.05)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=96, ring_count=48, radius=r, calc_uvs=True)
        obj = bpy.context.active_object
        obj.location = loc + Vector((0, 0, r))
        smooth(obj)
    elif t == "torus":
        R, r = o.get("major", 0.05), o.get("minor", 0.015)
        bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=96, minor_segments=32)
        obj = bpy.context.active_object
        obj.location = loc + Vector((0, 0, r))
        smooth(obj)
    elif t == "cone":
        r, d = o.get("radius", 0.05), o.get("depth", 0.1)
        bpy.ops.mesh.primitive_cone_add(vertices=96, radius1=r, depth=d, calc_uvs=True)
        obj = bpy.context.active_object
        obj.location = loc + Vector((0, 0, d / 2))
        add_bevel(obj, o.get("bevel", r * 0.04))
    elif t == "lathe":
        obj = lathe(name, o["profile"], o.get("segments", 96))
        obj.location = loc
    elif t == "text":
        cu = bpy.data.curves.new(name, "FONT")
        cu.body = o.get("body", "Text")
        fp = o.get("font") or next((p for p in ("C:/Windows/Fonts/segoeuib.ttf", "C:/Windows/Fonts/segoeui.ttf", "C:/Windows/Fonts/arial.ttf",
                                                "/System/Library/Fonts/Supplemental/Arial.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf") if os.path.exists(p)), None)
        if fp and os.path.exists(fp):
            cu.font = bpy.data.fonts.load(fp)
        cu.size = o.get("size", 0.05)
        cu.extrude = o.get("extrude", 0.006)
        cu.bevel_depth = o.get("bevel", 0.0012)
        cu.align_x, cu.align_y = "CENTER", "BOTTOM"
        obj = link(bpy.data.objects.new(name, cu))
        obj.rotation_euler = (math.radians(90), 0, 0)
        obj.location = loc
    elif t == "import":
        piv, meshes = import_model(o)
        piv.location += loc
        if o.get("rotation"):
            piv.rotation_euler = [math.radians(a) for a in o["rotation"]]
        return piv, meshes
    else:
        raise SystemExit("Loại vật thể không biết: " + t)
    obj.name = name
    if o.get("rotation"):
        rx, ry, rz = [math.radians(a) for a in o["rotation"]]
        base = obj.rotation_euler
        obj.rotation_euler = (base.x + rx, base.y + ry, base.z + rz)
    mat = make_material(o.get("material"), "Mat_" + name)
    if obj.data is not None and hasattr(obj.data, "materials"):
        obj.data.materials.append(mat)
    return obj, [obj]


def backdrop(c, r, spec):
    """Phông cong liền (cyclorama): sàn -> cung tròn -> tường, phía sau vật (+Y)."""
    W, Lf, R, H = 40 * r, 30 * r, 6 * r, 22 * r
    prof = [(-Lf, 0.0)]
    y0 = 4 * r
    for i in range(0, 17):
        a = math.pi / 2 * i / 16
        prof.append((y0 + R * math.sin(a), R - R * math.cos(a)))
    prof.append((y0 + R, H))
    verts, faces = [], []
    for x in (-W / 2, W / 2):
        for y, z in prof:
            verts.append((c.x + x, c.y + y, z))
    n = len(prof)
    for i in range(n - 1):
        faces.append((i, i + 1, n + i + 1, n + i))
    obj = mesh_from("Backdrop", verts, faces)
    smooth(obj)
    mat = make_material({"color": spec.get("color", "#EDE6DA"), "roughness": spec.get("roughness", 0.85)}, "Mat_Backdrop")
    obj.data.materials.append(mat)
    return obj


def look_at(obj, target):
    d = target - obj.location
    obj.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


def sph(c, d, az, el):
    az, el = math.radians(az), math.radians(el)
    return c + Vector((d * math.cos(el) * math.sin(az), -d * math.cos(el) * math.cos(az), d * math.sin(el)))


LIGHTS = {
    # (tên, phương vị, độ cao, khoảng cách × r, kích thước × r, công suất tương đối)
    "studio": [("Key", -45, 40, 7, 5, 1.0), ("Fill", 55, 18, 8, 7, 0.32), ("Rim", 160, 35, 7, 3, 0.85)],
    "soft": [("Top", 0, 80, 7, 9, 1.0), ("FillL", -70, 20, 8, 7, 0.35), ("FillR", 70, 20, 8, 7, 0.35)],
    "dramatic": [("Key", -75, 25, 6, 2.5, 1.4), ("Rim", 145, 30, 6, 1.5, 1.6)],
}
WORLD = {"studio": 0.08, "soft": 0.2, "dramatic": 0.01}


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    objs, meshes = [], []
    for k, o in enumerate(SPEC.get("objects", [])):
        ob, ms = build_object(o, k)
        objs.append(ob)
        meshes += ms
    bpy.context.view_layer.update()
    mn, mx = bbox(meshes)
    c = (mn + mx) / 2
    size = mx - mn
    r = max(size.length / 2, 0.02)
    log(f"Khối cảnh {size.x:.3f} x {size.y:.3f} x {size.z:.3f} m, bán kính {r:.3f}")
    # pivot cho turntable
    piv = bpy.data.objects.new("Turntable", None)
    link(piv)
    piv.location = Vector((c.x, c.y, 0))
    for ob in objs:
        if ob.parent is None:
            mw = ob.matrix_world.copy()
            ob.parent = piv
            ob.matrix_world = mw
    bd_spec = SPEC.get("backdrop", {})
    bd = None
    if bd_spec is not False:
        bd = backdrop(Vector((c.x, c.y, 0)), r, bd_spec if isinstance(bd_spec, dict) else {})
    # thế giới
    w = bpy.data.worlds.new("World")
    sc.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = hex_lin(SPEC.get("world", "#FFFFFF"))
    preset = SPEC.get("lighting", "studio")
    bg.inputs["Strength"].default_value = SPEC.get("world_strength", WORLD.get(preset, 0.1))
    # đèn
    tgt = c.copy()
    kmul = SPEC.get("light_power", 1.0)
    for name, az, el, dist, siz, pw in LIGHTS.get(preset, LIGHTS["studio"]):
        L = bpy.data.lights.new(name, "AREA")
        L.shape = "RECTANGLE"
        L.size, L.size_y = siz * r, siz * r * 0.7
        d = dist * r
        L.energy = 26.0 * pw * kmul * d ** 2  # bù luật nghịch đảo bình phương: độ sáng không đổi theo cỡ cảnh
        ob = link(bpy.data.objects.new(name, L))
        ob.location = sph(tgt, d, az, el)
        look_at(ob, tgt)
    # máy ảnh
    cs = SPEC.get("camera", {})
    cam = bpy.data.cameras.new("Camera")
    cam.lens = cs.get("lens", 85)
    cam.sensor_width = 36
    res = SPEC.get("resolution", [1600, 1600])
    aspect = res[0] / res[1]
    cam.sensor_fit = "AUTO"
    fov = 2 * math.atan(18 / cam.lens)
    if aspect < 1:
        fov = 2 * math.atan(math.tan(fov / 2) * aspect)
    dist = (r / math.tan(fov / 2)) / cs.get("fill", 0.8)
    cobj = link(bpy.data.objects.new("Camera", cam))
    aim = c + Vector(cs.get("target_offset", [0, 0, 0]))
    cobj.location = sph(aim, dist, cs.get("azimuth", 20), cs.get("elevation", 12))
    look_at(cobj, aim)
    cam.clip_start, cam.clip_end = dist / 100, dist * 50
    if cs.get("dof"):
        cam.dof.use_dof = True
        cam.dof.focus_distance = (cobj.location - aim).length
        cam.dof.aperture_fstop = cs.get("fstop", 4)
    sc.camera = cobj
    # render
    eng = SPEC.get("engine", "cycles").lower()
    if eng == "cycles":
        sc.render.engine = "CYCLES"
        sc.cycles.samples = SPEC.get("samples", 96)
        sc.cycles.use_denoising = True
        try:
            sc.cycles.device = "GPU" if SPEC.get("gpu") else "CPU"
        except Exception:
            pass
    else:
        for e in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
            try:
                sc.render.engine = e
                break
            except TypeError:
                continue
        try:
            sc.eevee.taa_render_samples = SPEC.get("samples", 64)
        except Exception:
            pass
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.resolution_percentage = 100
    sc.view_settings.view_transform = "AgX"
    try:
        sc.view_settings.look = SPEC.get("look", "AgX - Medium High Contrast")
    except Exception:
        pass
    sc.view_settings.exposure = SPEC.get("exposure", 0)
    sc.render.image_settings.file_format = "PNG"
    if SPEC.get("transparent"):
        sc.render.film_transparent = True
        sc.render.image_settings.color_mode = "RGBA"
        if bd is not None:
            try:
                bd.is_shadow_catcher = True
            except Exception:
                pass
    else:
        sc.render.image_settings.color_mode = "RGB"
    tt = SPEC.get("turntable")
    if SPEC.get("save_blend", True):
        bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(os.path.join(OUT, "scene.blend")))
    if tt:
        n = int(tt.get("frames", 36))
        for i in range(n):
            piv.rotation_euler = (0, 0, 2 * math.pi * i / n)
            sc.render.filepath = os.path.abspath(os.path.join(OUT, f"turn_{i:03d}.png"))
            bpy.ops.render.render(write_still=True)
        log(f"Đã render {n} khung xoay: {OUT}/turn_000.png ...")
    else:
        sc.render.filepath = os.path.abspath(os.path.join(OUT, SPEC.get("output", "render.png")))
        bpy.ops.render.render(write_still=True)
        log("Đã render:", sc.render.filepath)


main()
