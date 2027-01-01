"""NPC günlük yaşam eşyaları kiti (CW05: iş aletleri, iş istasyonları, sığınaklar). asset_kit / _prop_anim üstüne kurulur,
ikisini de DEĞİŞTİRMEZ.

Elde tutulan eşya kuralı (npc_hand_props.py):
- glb kökü = ana tutma noktası grip_R (elde tutulanlar) ya da sırt / kalça bağlama noktası (anchor_back / anchor_hip).
- Eşya TAŞIMA duruşunda modellenir: kişi Blender +Y'ye bakar (Godot -Z = ileri), sağ eli +X'te, yerçekimi -Z.
- Tutma noktası: "grip_R" / "grip_L" adlı boş (Empty). Yerel +Z = sap ekseni (Godot +Y), yerel +Y = avuç içinin baktığı yön.
  İki kişilik eşyada ikinci kişinin elleri "grip_R_b" / "grip_L_b".
- Hareketli eşya: tek iskelet + tek aksiyon "<asset>_loop" (240 kare = 4 sn @ 60 FPS, kare 0 = kare 240).
- Çarpışma yok (elde tutulanlar). Üçgen bütçesi 600.
"""
import sys, os, math, json, struct
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
sys.path.insert(0, HERE)
import bpy, bmesh
from mathutils import Vector, Matrix
import asset_kit as K
import _prop_anim as A

N = 240
RESULTS = os.path.join(K.ROOT_DIR, "_tmp", "assets", "npc_results.json")
_P = {}


def P():
    """Ortak palet (sRGB). Malzeme adları M_npc_*."""
    if _P and all(m.name in bpy.data.materials for m in _P.values()):
        return _P
    _P.clear()
    _P.update(
        bamboo=K.mat("M_npc_bamboo", (0.80, 0.70, 0.42), rough=0.7),
        bamboo_d=K.mat("M_npc_bamboo_dark", (0.56, 0.46, 0.26), rough=0.8),
        straw=K.mat("M_npc_straw", (0.86, 0.74, 0.42), rough=0.95),
        straw_d=K.mat("M_npc_straw_dark", (0.64, 0.52, 0.28), rough=0.95),
        wood=K.mat("M_npc_wood", (0.58, 0.40, 0.25), rough=0.9),
        wood_l=K.mat("M_npc_wood_light", (0.80, 0.65, 0.45), rough=0.9),
        wood_d=K.mat("M_npc_wood_dark", (0.32, 0.21, 0.13), rough=0.9),
        cord=K.mat("M_npc_cord", (0.36, 0.26, 0.18), rough=0.95),
        rope=K.mat("M_npc_rope", (0.72, 0.62, 0.44), rough=0.95),
        iron=K.mat("M_npc_iron", (0.26, 0.26, 0.28), rough=0.5, metal=0.6),
        steel=K.mat("M_npc_steel", (0.72, 0.74, 0.77), rough=0.3, metal=0.8),
        brass=K.mat("M_npc_brass", (0.70, 0.55, 0.28), rough=0.45, metal=0.7),
        paper=K.mat("M_npc_paper", (0.95, 0.92, 0.84), rough=0.95),
        black=K.mat("M_npc_lacquer_black", (0.08, 0.07, 0.07), rough=0.35),
        red=K.mat("M_npc_lacquer_red", (0.62, 0.12, 0.09), rough=0.35),
        indigo=K.mat("M_npc_cloth_indigo", (0.22, 0.28, 0.46), rough=0.95),
        white=K.mat("M_npc_cloth_white", (0.92, 0.90, 0.84), rough=0.95),
        beige=K.mat("M_npc_cloth_beige", (0.80, 0.72, 0.56), rough=0.95),
        green=K.mat("M_npc_cloth_green", (0.38, 0.50, 0.32), rough=0.95),
        crimson=K.mat("M_npc_cloth_red", (0.70, 0.18, 0.14), rough=0.95),
        leather=K.mat("M_npc_leather", (0.45, 0.30, 0.18), rough=0.8),
        ceramic=K.mat("M_npc_ceramic", (0.84, 0.84, 0.78), rough=0.5),
        ceramic_b=K.mat("M_npc_ceramic_blue", (0.26, 0.34, 0.52), rough=0.45),
        clay=K.mat("M_npc_clay", (0.62, 0.40, 0.28), rough=0.9),
        stone=K.mat("M_npc_stone", (0.56, 0.54, 0.50), rough=0.95),
        stone_d=K.mat("M_npc_stone_dark", (0.38, 0.37, 0.35), rough=0.95),
        leaf=K.mat("M_npc_leaf", (0.36, 0.60, 0.26), rough=0.9),
        leaf_d=K.mat("M_npc_leaf_dark", (0.20, 0.40, 0.18), rough=0.9),
        leaf_y=K.mat("M_npc_leaf_autumn", (0.80, 0.52, 0.18), rough=0.9),
        soil=K.mat("M_npc_soil", (0.34, 0.25, 0.17), rough=1.0),
        veg_o=K.mat("M_npc_veg_orange", (0.90, 0.48, 0.14), rough=0.7),
        veg_p=K.mat("M_npc_veg_purple", (0.32, 0.16, 0.36), rough=0.5),
        veg_w=K.mat("M_npc_veg_white", (0.95, 0.94, 0.88), rough=0.7),
        fish=K.mat("M_npc_fish", (0.66, 0.70, 0.74), rough=0.35, metal=0.2),
        fish_d=K.mat("M_npc_fish_dark", (0.28, 0.34, 0.42), rough=0.4),
        noodle=K.mat("M_npc_noodle", (0.96, 0.86, 0.55), rough=0.6),
        broth=K.mat("M_npc_broth", (0.82, 0.56, 0.28), rough=0.2),
        egg=K.mat("M_npc_egg", (0.98, 0.80, 0.36), rough=0.6),
        nori=K.mat("M_npc_nori", (0.10, 0.16, 0.10), rough=0.8),
        pork=K.mat("M_npc_pork", (0.80, 0.56, 0.42), rough=0.7),
        pink=K.mat("M_npc_naruto_pink", (0.95, 0.62, 0.70), rough=0.7),
        tea=K.mat("M_npc_tea", (0.55, 0.62, 0.22), rough=0.2),
        ink=K.mat("M_npc_ink", (0.06, 0.06, 0.08), rough=0.8),
        glow=K.mat("M_npc_lamp_glow", (1.0, 0.86, 0.58), emit=(1.0, 0.70, 0.36)),
        paper_glow=K.mat("M_npc_paper_glow", (0.96, 0.82, 0.60), rough=0.8, emit=(0.95, 0.55, 0.22)),
        paper_red_glow=K.mat("M_npc_paper_red_glow", (0.80, 0.10, 0.06), rough=0.8, emit=(0.70, 0.14, 0.05)),
        plaster=K.mat("M_npc_plaster", (0.86, 0.78, 0.62), rough=0.95),
        adobe=K.mat("M_npc_adobe", (0.80, 0.62, 0.42), rough=0.95),
        adobe_d=K.mat("M_npc_adobe_dark", (0.62, 0.46, 0.30), rough=0.95),
        tin=K.mat("M_npc_tin", (0.52, 0.55, 0.56), rough=0.45, metal=0.6),
        rust=K.mat("M_npc_rust", (0.50, 0.30, 0.20), rough=0.7, metal=0.3),
        snow=K.mat("M_npc_snow", (0.95, 0.97, 1.0), rough=0.6),
        ice=K.mat("M_npc_ice", (0.80, 0.90, 0.98), rough=0.1),
        tile=K.mat("M_npc_roof_tile", (0.30, 0.34, 0.40), rough=0.7),
        sand=K.mat("M_npc_sand", (0.86, 0.74, 0.52), rough=1.0),
    )
    w = K.mat("M_npc_water", (0.40, 0.70, 0.82), rough=0.05)
    w.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.75
    w.surface_render_method = 'BLENDED'
    _P["water"] = w
    return _P


def new(name):
    K.reset()
    _P.clear()
    return K.root(name)


# ------------------------------------------------------------------ geometri
def grip(root, name, loc, shaft=(0, 0, 1), palm=(0, 1, 0)):
    """Tutma boşu: yerel +Z = sap ekseni, yerel +Y = avuç içi yönü."""
    z = Vector(shaft).normalized()
    y = Vector(palm)
    y = (y - z * y.dot(z)).normalized()
    x = y.cross(z)
    m = Matrix.Identity(4)
    for r in range(3):
        m[r][0], m[r][1], m[r][2], m[r][3] = x[r], y[r], z[r], loc[r]
    e = bpy.data.objects.new(name, None)
    e.empty_display_type = 'ARROWS'
    e.empty_display_size = 0.06
    K._link(e, root)
    e.matrix_world = root.matrix_world @ m
    return e


def ell(c, rx, ry, n, rot=0.0, z=None, jag=None):
    cx, cy, cz = c
    out = []
    for k in range(n):
        a = rot + 2 * math.pi * k / n
        zz = cz if z is None else z
        if jag:
            zz += jag * (k % 2)
        out.append(Vector((cx + rx * math.cos(a), cy + ry * math.sin(a), zz)))
    return out


def rect(c, w, d, z=None):
    cx, cy, cz = c
    zz = cz if z is None else z
    return [Vector((cx - w / 2, cy - d / 2, zz)), Vector((cx + w / 2, cy - d / 2, zz)),
            Vector((cx + w / 2, cy + d / 2, zz)), Vector((cx - w / 2, cy + d / 2, zz))]


def loft(parent, name, rings, material, cap0=True, cap1=True, smooth=False, mats=None, ring_mats=None):
    """Aynı köşe sayılı halkalar arası yüzey. ring_mats[i]: i. bant malzeme indisi (mats listesine)."""
    bm = bmesh.new()
    vr = [[bm.verts.new(p) for p in r] for r in rings]
    n = len(rings[0])
    for i in range(len(vr) - 1):
        for k in range(n):
            f = bm.faces.new([vr[i][k], vr[i][(k + 1) % n], vr[i + 1][(k + 1) % n], vr[i + 1][k]])
            if ring_mats:
                f.material_index = ring_mats[i]
    if cap0:
        bm.faces.new(vr[0][::-1])
    if cap1:
        bm.faces.new(vr[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = K.mesh_obj(parent, name, bm, material if not mats else None, smooth=smooth)
    if mats:
        for m in mats:
            o.data.materials.append(m)
    return o


def lathe(parent, name, prof, material, segs=10, center=(0, 0, 0), smooth=True, cap=True):
    return A.lathe(parent, name, prof, material, segs=segs, center=center, smooth=smooth, cap=cap)


def rod(parent, name, p0, p1, r, material, segs=6, r1=None):
    """p0->p1 silindir (r1: uç yarıçapı, sivrilen sap)."""
    p0 = Vector(p0); p1 = Vector(p1)
    d = p1 - p0
    o = K.cyl(parent, name, (0, 0, 0), r, d.length, material, segs=segs, r2=r1)
    o.location = (p0 + p1) / 2
    o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    return o


def tube(parent, name, pts, r, material, segs=4):
    return A.tube(parent, name, [Vector(p) for p in pts], r, material, segs)


def arc(c, r, a0, a1, n, plane='XZ'):
    """Yay noktaları (derece)."""
    cx, cy, cz = c
    out = []
    for i in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * i / n)
        if plane == 'XZ':
            out.append((cx + r * math.cos(a), cy, cz + r * math.sin(a)))
        elif plane == 'YZ':
            out.append((cx, cy + r * math.cos(a), cz + r * math.sin(a)))
        else:
            out.append((cx + r * math.cos(a), cy + r * math.sin(a), cz))
    return out


def ico(parent, name, c, r, material, sub=1, scale=(1, 1, 1)):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r)
    bmesh.ops.scale(bm, vec=Vector(scale), verts=bm.verts)
    bmesh.ops.translate(bm, vec=Vector(c), verts=bm.verts)
    return K.mesh_obj(parent, name, bm, material, smooth=True)


def leaf_blade(parent, name, base, direction, length, width, material, twist=0.0):
    """Yaprak / fide: 4 köşeli ince eğik yaprak (iki yüz)."""
    b = Vector(base); d = Vector(direction).normalized()
    side = d.cross(Vector((0, 0, 1)))
    if side.length < 1e-3:
        side = Vector((1, 0, 0))
    side.normalize()
    side = Matrix.Rotation(twist, 3, d) @ side
    bm = bmesh.new()
    v0 = bm.verts.new(b)
    v1 = bm.verts.new(b + d * length * 0.45 + side * width / 2 + Vector((0, 0, 0.0)))
    v2 = bm.verts.new(b + d * length)
    v3 = bm.verts.new(b + d * length * 0.45 - side * width / 2)
    bm.faces.new([v0, v1, v2, v3])
    bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=0.002)
    return K.mesh_obj(parent, name, bm, material)


def join(parent, name, objs):
    return A.merge(parent, name, [o for o in objs if o is not None])


# ------------------------------------------------------------------ hareket
def swing_rig(root, name, items, n=N):
    """items: [dict(bone, pivot, tail=(0,0,-0.2), objs=[...], fn=lambda ph: (rx, ry, rz), parent=None)]
    Kemik asılma noktasında, kuyruğu aşağı; yerel X = dünya X (öne-arkaya salınım), yerel Z = dünya Y (yana)."""
    rig = A.Rig(root, name)
    for it in items:
        piv = Vector(it["pivot"])
        rig.bone(it["bone"], piv, piv + Vector(it.get("tail", (0, 0, -0.2))), it.get("parent"))
    rig.done()
    for it in items:
        objs = [o for o in it.get("objs", []) if o is not None]
        if not objs:
            continue
        o = objs[0] if len(objs) == 1 else join(root, it["bone"] + "_part", objs)
        rig.bind_rigid(o, it["bone"])

    def pose(f, ph):
        out = {}
        for it in items:
            if "mat_fn" in it:
                out[it["bone"]] = it["mat_fn"](f, ph, rig.obj.data.bones[it["bone"]].matrix_local.copy())
            else:
                out[it["bone"]] = it["fn"](ph)
        return out
    rig.animate(n, pose)
    return rig


def drop_mat(rest, top, ground, ph0, k, f, n=N, hang=0.35):
    """Damla: [0, hang) uçta büyür (asılı boncuk), [hang, 1) ivmeli düşer, yere değince biter (ölçek ~0).
    rest = kemiğin matrix_local'i; top / ground = dünya z. Döndürür Rig.animate 'mat' sözlüğü."""
    p = (ph0 + k * f / n) % 1.0
    if p < hang:
        s = max(0.001, (p / hang) ** 0.7)
        dz = 0.0
    else:
        u = (p - hang) / (1 - hang)
        dz = -(top - ground) * u * u
        s = 1.0 if u < 0.97 else 0.001
    m = Matrix.Translation(Vector((0, 0, dz))) @ rest
    return {'mat': m, 'scale': s}


# ------------------------------------------------------------------ çıktı
def eval_tris(root):
    dg = bpy.context.evaluated_depsgraph_get()
    t = 0
    for o in root.children_recursive:
        if o.type != 'MESH' or o.name.endswith("-colonly"):
            continue
        ev = o.evaluated_get(dg)
        me = ev.to_mesh()
        me.calc_loop_triangles()
        t += len(me.loop_triangles)
        ev.to_mesh_clear()
    return t


def _glb_json(path):
    with open(path, "rb") as fh:
        data = fh.read()
    ln = struct.unpack("<I", data[12:16])[0]
    return json.loads(data[20:20 + ln])


def record(name, **kw):
    try:
        with open(RESULTS, encoding="utf-8") as fh:
            d = json.load(fh)
    except Exception:
        d = {}
    d[name] = kw
    with open(RESULTS, "w", encoding="utf-8") as fh:
        json.dump(d, fh, indent=1, ensure_ascii=False)


def export(root, name, budget=600, **meta):
    """glb aktar (yalnız asset koleksiyonu) + glb içeriği denetimi + sonuç kaydı."""
    bpy.context.scene.frame_set(0)
    glb = os.path.join(K.OUT_GLB, name + ".glb")
    lc = bpy.context.view_layer.layer_collection.children[root.name]
    bpy.context.view_layer.active_layer_collection = lc
    bpy.ops.export_scene.gltf(filepath=glb, export_format="GLB", use_active_collection=True,
                              export_apply=True, export_yup=True)
    js = _glb_json(glb)
    nodes = [n.get("name") for n in js.get("nodes", [])]
    anims = [a.get("name") for a in js.get("animations", [])]
    tris = eval_tris(root)
    lo, hi = K._bounds(root)
    grips = {o.name: [round(v, 3) for v in o.matrix_world.translation] for o in root.children_recursive if o.type == 'EMPTY'}
    ok_grips = [g for g in grips if g in nodes]
    cols = [n for n in nodes if n and (n.endswith("-col") or n.endswith("-colonly"))]
    flag = "OK" if tris <= budget else "OVER"
    print("NPC", name, "tris=%d/%d" % (tris, budget), flag, "size=%.2fx%.2fx%.2f" % tuple(hi - lo),
          "grips=%s" % ok_grips, "anims=%s" % anims, "cols=%d" % len(cols))
    record(name, tris=tris, budget=budget, size=[round(v, 3) for v in hi - lo], lo=[round(v, 3) for v in lo],
           hi=[round(v, 3) for v in hi], grips=grips, anims=anims, cols=len(cols), **meta)
    blend = os.path.join(K.OUT_GLB, name + ".blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend)
    return glb


def loop_check(root, n=N):
    def snap(f):
        bpy.context.scene.frame_set(f)
        dg = bpy.context.evaluated_depsgraph_get()
        out = []
        for o in root.children_recursive:
            if o.type == 'MESH' and not o.name.endswith("-colonly"):
                ev = o.evaluated_get(dg)
                me = ev.to_mesh()
                out += [ev.matrix_world @ v.co for v in me.vertices]
                ev.to_mesh_clear()
        return out
    a = snap(0); b = snap(n); q = snap(n // 4)
    d = max((p - r).length for p, r in zip(a, b)) if a else 0
    mv = max((p - r).length for p, r in zip(a, q)) if a else 0
    bpy.context.scene.frame_set(0)
    print("LOOP_CHECK", root.name, "maxdiff_0_vs_N=%.6f" % d, "max_move_quarter=%.3f" % mv)
    return d, mv


def argv():
    a = sys.argv
    return a[a.index("--") + 1:] if "--" in a else []


def run(builders):
    want = [x for x in argv() if x in builders] or list(builders)
    for k in want:
        builders[k]()
