"""CW03 iç mekân mobilya kiti yardımcıları (asset_kit + _prop_anim üstüne; ikisini de DEĞİŞTİRMEZ).

Kurallar (CW03 paketi, _tmp/cw03/x/CLAUDE-CW03.md + modeller.csv):
- Pivot taban ortası (z=0 zemin). Ön yüz Blender +Y (glTF Y-up aktarımında Godot yerel -Z = plan "+d").
  "Ön" = kullanan kişinin olduğu / baktığı yüz: sandalyede oturanın baktığı yön, masada oturanın / çekmecenin yüzü,
  dolapta kapakların yüzü, bankoda GÖREVLİ tarafı (müşteri paneli -Y; plan: görevli d+1,1, müşteri d-1,1).
- Ölçüler modeller.csv'den birebir (en = X, derinlik = Y, yükseklik = Z).
- Malzemeler ortak M_f* adları (bölgesel aşınma varyantı ileride yalnız bu adlar değişerek; bina malzemelerinden ayrı).
- Durağan modelde görünen her şey tek mesh'e birleşir (raflar tek mesh). Çarpışma: sade -colonly kutu.
- Üç değer grubu: açık / orta / koyu + koyu temas izi (ayak dibinde 1,5 cm koyu pabuç).
"""
import sys, os, math, json, struct
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
sys.path.insert(0, HERE)
import bpy, bmesh
from mathutils import Vector, Matrix
import asset_kit as K
import _prop_anim as A

SIZES = {}
with open(os.path.join(K.ROOT_DIR, "_tmp", "cw03", "x", "modeller.csv"), encoding="utf-8-sig") as fh:
    import csv
    for r in csv.DictReader(fh):
        SIZES[r["id"]] = (float(r["en"]), float(r["derinlik"]), float(r["yukseklik"]))

RESULTS = os.path.join(K.ROOT_DIR, "_tmp", "assets", "furn_results.json")


def M():
    """Ortak palet (sRGB). Üç değer grubu: açık (L) / orta (M) / koyu (D)."""
    return dict(
        wl=K.mat("M_fwood_light", (0.80, 0.65, 0.45), rough=0.9),
        wm=K.mat("M_fwood", (0.58, 0.40, 0.25), rough=0.9),
        wd=K.mat("M_fwood_dark", (0.30, 0.20, 0.13), rough=0.9),
        ct=K.mat("M_fcontact", (0.09, 0.07, 0.06), rough=1.0),
        paper=K.mat("M_fpaper", (0.94, 0.91, 0.82), rough=0.95),
        white=K.mat("M_fcloth_white", (0.92, 0.90, 0.84), rough=0.95),
        linen=K.mat("M_flinen", (0.80, 0.74, 0.62), rough=0.95),
        indigo=K.mat("M_fcloth_indigo", (0.24, 0.30, 0.45), rough=0.95),
        red=K.mat("M_fcloth_red", (0.62, 0.20, 0.16), rough=0.95),
        green=K.mat("M_fcloth_green", (0.40, 0.50, 0.34), rough=0.95),
        metal=K.mat("M_fmetal", (0.28, 0.28, 0.30), rough=0.6, metal=0.5),
        brass=K.mat("M_fbrass", (0.66, 0.52, 0.28), rough=0.5, metal=0.6),
        stone=K.mat("M_fstone", (0.60, 0.58, 0.54), rough=0.95),
        stone_d=K.mat("M_fstone_dark", (0.40, 0.39, 0.37), rough=0.95),
        plaster=K.mat("M_fplaster", (0.88, 0.83, 0.72), rough=0.95),
        ceramic=K.mat("M_fceramic", (0.78, 0.84, 0.82), rough=0.55),
        grout=K.mat("M_fgrout", (0.42, 0.44, 0.43), rough=0.95),
        ink=K.mat("M_fink", (0.08, 0.08, 0.10), rough=0.8),
        clay=K.mat("M_fclay", (0.55, 0.36, 0.26), rough=0.95),
        clay_d=K.mat("M_fclay_dark", (0.27, 0.22, 0.20), rough=0.95),
        tatami=K.mat("M_ftatami", (0.74, 0.70, 0.48), rough=0.95),
        leaf=K.mat("M_fleaf", (0.30, 0.52, 0.26), rough=0.9),
        leaf_d=K.mat("M_fleaf_dark", (0.18, 0.36, 0.18), rough=0.9),
    )


# ------------------------------------------------------------------ geometri
def bv(o, w=0.008, seg=1):
    md = o.modifiers.new("bev", 'BEVEL')
    md.width = w; md.segments = seg; md.limit_method = 'ANGLE'
    return o


def B(root, name, c, s, m, bev=0.0, rot=(0, 0, 0)):
    o = K.box(root, name, c, s, m, rot=rot)
    if bev > 0:
        bv(o, bev)
    return o


def leg(root, name, x, y, w, d, h, m, m_ct, z0=0.0, bev=0.004):
    """Ayak + dipte koyu temas izi (1,5 cm koyu pabuç)."""
    B(root, name, (x, y, z0 + 0.015 + (h - 0.015) / 2), (w, d, h - 0.015), m, bev)
    B(root, name + "_ct", (x, y, z0 + 0.0075), (w * 0.96, d * 0.96, 0.015), m_ct)


def colonly(root, name, center, size, rot=(0, 0, 0)):
    o = K.box(root, name, center, size, None, rot=rot)
    o.name = name + "-colonly"
    return o


def col_full(root, name, w, d, h, y=0.0, x=0.0, z0=0.0):
    return colonly(root, name + "_col", (x, y, z0 + h / 2), (w, d, h))


def pillow(root, name, cx, cy, z0, w, d, h, sag, m, nx=6, ny=6, edge_drop=0.35, crown=0.0):
    """Yumuşak yastık / minder: üst yüz ızgarası (kenarlar yuvarlak düşer, merkez 'sag' kadar basık), düz taban."""
    bm = bmesh.new()
    top = []
    for j in range(ny + 1):
        row = []
        for i in range(nx + 1):
            u = i / nx * 2 - 1; v = j / ny * 2 - 1
            e = max(abs(u), abs(v))
            z = h * (1 - edge_drop * e ** 4) - sag * (1 - u * u) * (1 - v * v) + crown * (1 - u * u) * (1 - v * v)
            # kenar köşkü: yan yüzde hafif şişkinlik için x/y'yi uçta biraz içeri al
            k = 1.0
            row.append(bm.verts.new((cx + u * w / 2 * k, cy + v * d / 2 * k, z0 + z)))
        top.append(row)
    for j in range(ny):
        for i in range(nx):
            bm.faces.new([top[j][i], top[j][i + 1], top[j + 1][i + 1], top[j + 1][i]])
    ring = [top[0][i] for i in range(nx + 1)] + [top[j][nx] for j in range(1, ny + 1)] + \
           [top[ny][i] for i in range(nx - 1, -1, -1)] + [top[j][0] for j in range(ny - 1, 0, -1)]
    bot = [bm.verts.new((v.co.x, v.co.y, z0)) for v in ring]
    n = len(ring)
    for i in range(n):
        bm.faces.new([ring[i], bot[i], bot[(i + 1) % n], ring[(i + 1) % n]])
    bm.faces.new(bot[::-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return K.mesh_obj(root, name, bm, m, smooth=True)


def torus(root, name, center, R, r, m, maj=12, mnr=4, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=maj, minor_segments=mnr,
                                     location=center, rotation=rot)
    t = bpy.context.object
    for c_ in t.users_collection:
        c_.objects.unlink(t)
    t.name = name
    t.data.materials.append(m)
    K._link(t, root)
    return t


def prism_xz(root, name, pts_xz, y0, y1, m):
    """XZ düzleminde çokgen profil, Y0..Y1 kalınlığında (ön görünüşte kesik/kırık şekiller)."""
    bm = bmesh.new()
    vs = [bm.verts.new((x, y0, z)) for x, z in pts_xz]
    f = bm.faces.new(vs)
    r = bmesh.ops.extrude_face_region(bm, geom=[f])
    top = [g for g in r["geom"] if isinstance(g, bmesh.types.BMVert)]
    bmesh.ops.translate(bm, vec=(0, y1 - y0, 0), verts=top)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return K.mesh_obj(root, name, bm, m)


# ------------------------------------------------------------------ bitiriş
def _tris_of(objs):
    dg = bpy.context.evaluated_depsgraph_get()
    t = 0
    for o in objs:
        ev = o.evaluated_get(dg)
        me = ev.to_mesh()
        t += sum(len(p.vertices) - 2 for p in me.polygons)
        ev.to_mesh_clear()
    return t


def visible_meshes(root):
    return [o for o in root.children_recursive if o.type == 'MESH' and not o.name.endswith("-colonly")]


def merge_static(root, name, keep=()):
    """Görünen durağan parçaları tek mesh'e topla (keep önekli nesneler ayrı kalır: sürgü kanadı vb.)."""
    objs = [o for o in visible_meshes(root) if o.parent == root and not any(o.name.startswith(k) for k in keep)]
    if objs:
        return A.merge(root, name + "_mesh", objs)


def bounds(root):
    lo, hi = K._bounds(root)
    return lo, hi


def export_glb(root, name):
    glb = os.path.join(K.OUT_GLB, name + ".glb")
    lc = bpy.context.view_layer.layer_collection.children[root.name]
    bpy.context.view_layer.active_layer_collection = lc
    bpy.ops.export_scene.gltf(filepath=glb, export_format="GLB", use_active_collection=True,
                              export_apply=True, export_yup=True)
    return glb


def record(name, **kw):
    try:
        with open(RESULTS, encoding="utf-8") as fh:
            d = json.load(fh)
    except Exception:
        d = {}
    d[name] = kw
    with open(RESULTS, "w", encoding="utf-8") as fh:
        json.dump(d, fh, indent=1, ensure_ascii=False)


def fin(root, name, keep=(), variants=None, anim=False, render=True):
    """Birleştir, ölç, glb aktar (K.finish video=False), renk varyantlarını aynı geometriyle ayrı glb olarak yaz.
    variants: {"v2": {"M_x_v1": mat2, ...}, ...}  ->  <name>_v2.glb ..."""
    if not anim:
        merge_static(root, name, keep)
    vis = visible_meshes(root)
    tris = _tris_of(vis)
    lo, hi = bounds(root)
    cols = [o.name for o in root.children_recursive if o.name.endswith("-colonly")]
    print("FURN", name, "tris=%d" % tris, "size=%.3fx%.3fx%.3f" % tuple(hi - lo),
          "lo=(%.3f,%.3f,%.3f)" % tuple(lo), "cols=%d" % len(cols))
    out = [name]
    if variants:
        for vn, swap in variants.items():
            changed = []
            for o in vis:
                for i, sl in enumerate(o.material_slots):
                    if sl.material and sl.material.name in swap:
                        changed.append((o, i, sl.material))
                        o.material_slots[i].material = swap[sl.material.name]
            export_glb(root, name + "_" + vn)
            out.append(name + "_" + vn)
            for o, i, m in changed:
                o.material_slots[i].material = m
    # varyantlar ÖNCE: K.finish görüntü sahnesini (zemin, figür) etkin koleksiyona ekliyor
    if render:
        K.finish(root, name, video=False)
    else:
        export_glb(root, name)
    record(name, tris=tris, size=[round(v, 3) for v in (hi - lo)], lo=[round(v, 3) for v in lo],
           cols=len(cols), glbs=out)
    return tris


def run(builders, argv):
    """builders: {id: fn}. argv'de id verilirse yalnız onlar."""
    want = [a for a in argv if a in builders] or list(builders)
    for k in want:
        builders[k]()
