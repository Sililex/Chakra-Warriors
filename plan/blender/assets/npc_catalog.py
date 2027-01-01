"""CW05 NPC eşya kataloğu: her glb'yi (dışa aktarılmış dosyanın kendisini) içe alır, 1,7 m ölçek figürünün eline
(tutma boşu = figürün eli) yerleştirir, tutma boşlarını görünür işaretle çizer (pembe küre = tutma noktası, sarı çubuk =
sap ekseni +Z, camgöbeği = avuç +Y), iki hücre üretir: figürle tam boy + yakın çekim. Hücreler + ölçüm json'u
_tmp/assets/render/npc_cat/ altına; yazılı sayfaları tools tarafı (npc_catalog_sheet.py, sistem Python + PIL) birleştirir.
Kullanım: blender -b --python npc_catalog.py -- [cells | video]
"""
import sys, os, math, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _npc_kit as NK
from _npc_kit import K, Vector, Matrix
import bpy

OUT = os.path.join(K.ROOT_DIR, "_tmp", "assets", "render", "npc_cat")
os.makedirs(OUT, exist_ok=True)
SH_R = Vector((0.19, 0.0, 1.42)); SH_L = Vector((-0.19, 0.0, 1.42))
FRONT = (0.55, 1.0, 0.38)
BACK = (0.9, -0.75, 0.4)
SIDE = (-1.0, 0.45, 0.35)

# ad: (ana boşun hedefi figür çerçevesinde | None = modelin kişi koordinatı, bakış, ek figür)
ITEMS = {
    "npc_broom": ((0.30, 0.25, 0.80), FRONT),
    "npc_dustpan": ((0.25, 0.08, 0.80), FRONT),
    "npc_backbasket": (None, BACK),
    "npc_handbasket": ((0.25, 0.03, 0.78), FRONT),
    "npc_fish_creel": ((0.25, 0.03, 0.78), FRONT),
    "npc_fishing_rod": (None, (1.0, 0.25, 0.25)),
    "npc_scoop_net": ((0.25, 0.15, 0.85), FRONT),
    "npc_supply_crate": ((0.28, 0.32, 0.92), FRONT),
    "npc_towel_tray": ((0.222, 0.32, 1.0), FRONT),
    "npc_furoshiki": ((0.25, 0.04, 0.78), FRONT),
    "npc_sickle": ((0.25, 0.10, 0.80), FRONT),
    "npc_harvest_basket": ((0.52, 0.05, 0.90), FRONT),
    "npc_seed_tray": ((0.241, 0.32, 0.95), (0.4, 0.9, 0.8)),
    "npc_bucket": ((0.26, 0.03, 0.80), FRONT),
    "npc_hishaku": ((0.25, 0.10, 0.85), FRONT),
    "npc_messenger_pouch": (None, SIDE),
    "npc_lantern_pole": ((0.25, 0.20, 0.85), FRONT),
    "npc_guard_staff": ((0.30, 0.10, 1.05), FRONT),
    "npc_ledger": ((-0.18, 0.28, 1.0), FRONT),
    "npc_book": ((0.20, 0.25, 1.0), FRONT),
    "npc_student_bag": (None, SIDE),
    "npc_paper_stack": ((-0.16, 0.25, 1.05), FRONT),
    "npc_brush": ((0.18, 0.30, 1.0), FRONT),
    "npc_medicine_box": ((0.25, 0.04, 0.80), FRONT),
    "npc_stretcher": ((0.28, -0.08, 0.78), (1.0, 0.35, 0.45)),
    "npc_firstaid_bag": ((0.25, 0.04, 0.80), FRONT),
    "npc_crutch": ((0.26, 0.05, 0.80), FRONT),
    "npc_tea_tray": ((0.19, 0.30, 1.0), (0.4, 0.9, 0.8)),
    "npc_cloth_bolt": ((0.20, 0.25, 1.0), FRONT),
    "npc_shears": ((0.20, 0.25, 1.0), FRONT),
    "npc_hammer": ((0.25, 0.08, 0.80), FRONT),
    "npc_whetstone": ((0.20, 0.25, 1.0), FRONT),
    "npc_ramen_ladle": ((0.22, 0.25, 1.0), FRONT),
    "npc_ramen_bowl": ((0.18, 0.28, 1.0), (0.3, 0.7, 1.0)),
    "npc_scale": ((0.25, 0.30, 1.15), FRONT),
}


def setup():
    K.reset()
    sc = bpy.context.scene
    sc.render.fps = 60
    sc.render.engine = "BLENDER_EEVEE_NEXT"
    sc.eevee.taa_render_samples = 16
    sc.view_settings.view_transform = "Standard"
    w = bpy.data.worlds.new("w"); sc.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.42, 0.62, 0.86, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = 0.9
    sd = bpy.data.lights.new("sun", 'SUN'); sd.energy = 3.2; sd.angle = math.radians(3)
    so = bpy.data.objects.new("sun", sd); sc.collection.objects.link(so)
    so.rotation_euler = (math.radians(50), math.radians(10), math.radians(35))
    return sc


def flat(name, rgb, emit=False):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = K.mat(name, rgb, emit=rgb if emit else None)
    return m


def add_mesh(fn, name, mat, **kw):
    fn(**kw)
    o = bpy.context.object
    o.name = "_c_" + name
    o.data.materials.append(mat)
    return o


def figure(pos, hands):
    """Basit 1,7 m figür (+Y'ye bakar). hands: {'R': Vector|None, 'L': Vector|None} dünya konumu."""
    px, py = pos
    fm = flat("_fig", (0.62, 0.62, 0.66)); sk = flat("_skin", (0.92, 0.75, 0.62))
    for s in (-1, 1):
        add_mesh(bpy.ops.mesh.primitive_cylinder_add, "leg%d" % s, fm, radius=0.075, depth=0.84, vertices=10, location=(px + s * 0.09, py, 0.42))
    t = add_mesh(bpy.ops.mesh.primitive_cylinder_add, "torso", fm, radius=0.165, depth=0.62, vertices=14, location=(px, py, 1.14))
    t.scale = (1, 0.65, 1)
    add_mesh(bpy.ops.mesh.primitive_uv_sphere_add, "head", sk, radius=0.11, location=(px, py + 0.01, 1.60))
    add_mesh(bpy.ops.mesh.primitive_cone_add, "nose", sk, radius1=0.025, depth=0.05, vertices=6, location=(px, py + 0.125, 1.60), rotation=(-math.pi / 2, 0, 0))
    out = {}
    for side, sh in (("R", SH_R), ("L", SH_L)):
        S = Vector((px, py, 0)) + sh
        T = hands.get(side)
        if T is None:
            T = S + Vector((0.05 * (1 if side == "R" else -1), 0.0, -0.62))
        T = Vector(T)
        L = (T - S).length
        out[side] = round(L, 3)
        d = T - S
        bpy.ops.mesh.primitive_cylinder_add(radius=0.04, depth=max(0.01, L), vertices=8, location=(S + T) / 2)
        a = bpy.context.object; a.name = "_c_arm" + side; a.data.materials.append(fm)
        a.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
        add_mesh(bpy.ops.mesh.primitive_uv_sphere_add, "hand" + side, sk, radius=0.045, segments=10, ring_count=6, location=T)
    return out


def marker(e):
    mg = flat("_m_grip", (1.0, 0.1, 0.8), emit=True)
    my = flat("_m_shaft", (1.0, 0.9, 0.1), emit=True)
    mc = flat("_m_palm", (0.1, 0.9, 1.0), emit=True)
    mw = e.matrix_world
    p = mw.translation
    add_mesh(bpy.ops.mesh.primitive_uv_sphere_add, "gm", mg, radius=0.018, segments=10, ring_count=6, location=p)
    for ax, L, m in ((Vector((0, 0, 1)), 0.12, my), (Vector((0, 1, 0)), 0.07, mc)):
        d = (mw.to_3x3() @ ax).normalized()
        bpy.ops.mesh.primitive_cylinder_add(radius=0.006, depth=L, vertices=6, location=p + d * L / 2)
        c = bpy.context.object; c.data.materials.append(m)
        c.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()


def load(name, target, frame=0):
    res = json.load(open(NK.RESULTS, encoding="utf-8"))[name]
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(K.OUT_GLB, name + ".glb"))
    new = [o for o in bpy.data.objects if o not in before]
    for o in list(new):
        if o.type == 'MESH' and o.name.startswith("Icosphere"):   # içe alıcının kemik görüntü şekli (glb'de yok)
            new.remove(o); bpy.data.objects.remove(o, do_unlink=True)
    tgt = Vector(res["origin_was"]) if target is None else Vector(target)
    for o in new:
        if o.parent is None:
            o.location += tgt
    bpy.context.scene.frame_set(frame)
    bpy.context.view_layer.update()
    return new, res


def item_bounds(objs):
    dg = bpy.context.evaluated_depsgraph_get()
    lo = Vector((1e9,) * 3); hi = Vector((-1e9,) * 3)
    for o in objs:
        if o.type != 'MESH':
            continue
        ev = o.evaluated_get(dg); me = ev.to_mesh()
        for v in me.vertices:
            w = ev.matrix_world @ v.co
            lo = Vector(map(min, lo, w)); hi = Vector(map(max, hi, w))
        ev.to_mesh_clear()
    return lo, hi


def cam_fit(sc, lo, hi, view, margin=1.15, name="cam", res=(640, 640)):
    c = (lo + hi) / 2
    d = Vector(view).normalized()
    cd = bpy.data.cameras.new(name); cd.type = 'ORTHO'
    co = bpy.data.objects.new(name, cd); sc.collection.objects.link(co)
    co.location = c + d * 30
    co.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    bpy.context.view_layer.update()
    inv = co.matrix_world.inverted()
    xs, ys = [], []
    for x in (lo.x, hi.x):
        for y in (lo.y, hi.y):
            for z in (lo.z, hi.z):
                q = inv @ Vector((x, y, z)); xs.append(q.x); ys.append(q.y)
    w = max(xs) - min(xs); h = max(ys) - min(ys)
    cx = (max(xs) + min(xs)) / 2; cy = (max(ys) + min(ys)) / 2
    co.location = co.matrix_world @ Vector((cx, cy, 0))
    asp = res[0] / res[1]
    cd.ortho_scale = (max(w, h * asp) if asp >= 1 else max(h, w / asp)) * margin
    cd.ortho_scale = max(cd.ortho_scale, 0.12)
    cd.clip_end = 100
    sc.camera = co
    sc.render.resolution_x, sc.render.resolution_y = res
    return co


def render(sc, path):
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)


def cells(names):
    meta = {}
    for name in names:
        target, view = ITEMS[name]
        sc = setup()
        gm = flat("_ground", (0.45, 0.55, 0.32))
        bpy.ops.mesh.primitive_plane_add(size=12, location=(0, 0, 0)); bpy.context.object.data.materials.append(gm)
        new, res = load(name, target)
        grips = {o.name.split(".")[0]: o for o in new if o.type == 'EMPTY' and (o.name.startswith("grip_") or o.name.startswith("anchor_"))}
        hands = {}
        if "grip_R" in grips:
            hands["R"] = grips["grip_R"].matrix_world.translation.copy()
        if "grip_L" in grips:
            hands["L"] = grips["grip_L"].matrix_world.translation.copy()
        arms = figure((0, 0), hands)
        extra = None
        if "grip_R_b" in grips:
            rb = grips["grip_R_b"].matrix_world.translation; lb = grips["grip_L_b"].matrix_world.translation
            fy = (rb.y + lb.y) / 2 - 0.10
            extra = figure((0, fy), {"R": rb.copy(), "L": lb.copy()})
        for g in grips.values():
            marker(g)
        lo, hi = item_bounds(new)
        flo = Vector((min(lo.x, -0.45), min(lo.y, -0.3), 0.0)); fhi = Vector((max(hi.x, 0.45), max(hi.y, 0.3), max(hi.z, 1.75)))
        cam_fit(sc, flo, fhi, view, 1.08, "full", (480, 640))
        render(sc, os.path.join(OUT, name + "_full.png"))
        cam_fit(sc, lo, hi, view, 1.25, "close", (640, 640))
        render(sc, os.path.join(OUT, name + "_close.png"))
        floating = []
        meta[name] = dict(tris=res["tris"], size=res["size"], grips=sorted(grips), arms=arms, arms_b=extra,
                          anims=res["anims"], role=res.get("role", ""), main=res.get("main"),
                          hand_h={k: round(v.z, 3) for k, v in hands.items()}, low=round(lo.z, 3))
        print("CELL", name, meta[name])
    try:
        old = json.load(open(os.path.join(OUT, "meta.json"), encoding="utf-8"))
    except Exception:
        old = {}
    old.update(meta)
    json.dump(old, open(os.path.join(OUT, "meta.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)


def video(names):
    """Hareketli eşyaların yakın çekim sırası (yan yana), 240 kare 60 FPS."""
    sc = setup()
    sc.eevee.taa_render_samples = 8
    x = 0.0
    allo = []
    for name in names:
        new, res = load(name, (0, 0, 0))
        lo, hi = item_bounds(new)
        w = hi.x - lo.x
        shift = Vector((x - lo.x, 0, -lo.z))
        for o in new:
            if o.parent is None:
                o.location += shift
        x += w + 0.25
        allo += new
    bpy.context.view_layer.update()
    lo, hi = item_bounds(allo)
    cam_fit(sc, lo, hi, (0.25, 1.0, 0.3), 1.1, "vid", (1600, 560))
    sc.frame_start = 0; sc.frame_end = NK.N - 1
    fdir = os.path.join(OUT, "vid"); os.makedirs(fdir, exist_ok=True)
    for f in range(NK.N):
        sc.frame_set(f)
        render(sc, os.path.join(fdir, "%04d.png" % f))
    import subprocess
    mp4 = os.path.join(K.OUT_SHOT, "npc_catalog_anim.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "60", "-i", os.path.join(fdir, "%04d.png"),
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", mp4], check=False)
    print("VIDEO", mp4)


if __name__ == "__main__":
    a = NK.argv()
    mode = a[0] if a else "cells"
    rest = [x for x in a[1:] if x in ITEMS] or list(ITEMS)
    if mode == "video":
        anim = [n for n in rest if json.load(open(NK.RESULTS, encoding="utf-8"))[n]["anims"]]
        video(anim)
    else:
        cells(rest)
