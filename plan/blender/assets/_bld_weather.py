"""Bina yıpranması (2026-12-15, "evler plastik, aşırı temiz"): _tex_map dokuladıktan sonra her nesneye KENDİ kirini
köşe rengi (Col -> glTF COLOR_0, taban rengiyle çarpılır) olarak yazar. Ortak döşenen doku + nesneye özgü kir.
Açma: ortam değişkeni BLDWX=1 (örnek onayından sonra varsayılan olacak).

Adımlar:
 1) Dokulanan (texmap) malzemelere Col çarpanı düğümü (doku x renk x Col).
 2) Köşe yoğunluğu: büyük dik duvar / çatı yüzleri dünya ızgarasında kesilir (z her 0,6 m; x / y her 1,5 m) ki
    dipteki 1,2 m kir bandı ve saçak altı akıntılar çözülebilsin. Küçük parçalara (çerçeve, kepenk) dokunulmaz.
 3) Köşe başına renk (dünya konumu, normal, malzeme türü, binanın kendi geometrisi):
    - zemin kiri + sıçrama: z < ~1,2 m (gürültülü üst sınır), toprak kahvesi
    - yağmur izi: yukarıya ışın; üstte saçak / pencere eşiği / kat bandı varsa ondan aşağı akan koyu şerit (uzunluk +
      x'e göre şeritli yoğunluk); saçağın hemen altı hafif is / gölge kiri
    - geniş lekeler (düşük frekans)
    - çatı: saçak (alt kenar) ve oluk boyunca yosun + kir, üst yüzde benekli yosun
    - metal: pas / kir akıntısı + dipte sıçrama
Üçgen sayısı yalnız 2. adımdaki kesimler kadar artar (rapor: BLDWX_STATS)."""
import math
import bpy, bmesh
from mathutils import Vector, noise
from mathutils.bvhtree import BVHTree

ZCUT = 0.9
XCUT = 2.2
WALL = {"M_plaster", "M_wood", "M_stone", "M_concrete", "M_paper", "flora_rock", "flora_bark_smooth"}
ROOF = {"M_roof_tile"}
METAL = {"M_metal_dark"}


def _add_vc_node(m):
    if m.get("bldwx"):
        return
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    if not b.inputs["Base Color"].is_linked:
        return
    src = b.inputs["Base Color"].links[0].from_socket
    va = nt.nodes.new("ShaderNodeVertexColor"); va.layer_name = "Col"
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1.0
    nt.links.new(src, mx.inputs[6]); nt.links.new(va.outputs["Color"], mx.inputs[7])
    nt.links.new(mx.outputs[2], b.inputs["Base Color"])
    m["bldwx"] = 1


def _kind(m):
    t = m.get("texmap") if m else None
    if not t:
        return None
    if t in ROOF or "roof" in m.name.lower():
        return "roof"
    if t in METAL:
        return "metal"
    return "wall"


def _cut(o, kinds):
    """büyük dik / eğik yüzleri dünya ızgarasında kes (yalnız texmap'li yüzler)."""
    me = o.data
    bm = bmesh.new(); bm.from_mesh(me)
    mw = o.matrix_world; inv = mw.inverted_safe()
    nmw = mw.to_3x3().inverted_safe().transposed()
    before = len(bm.faces)
    big = []
    for f in bm.faces:
        if f.material_index not in kinds:
            continue
        ws = [mw @ v.co for v in f.verts]
        zs = [w.z for w in ws]
        n = (nmw @ f.normal).normalized()
        if abs(n.z) > 0.5 or kinds[f.material_index] == "roof":   # yalnız dik duvar; çatı eğimi tek gradyan yeter
            continue
        span = max(zs) - min(zs)
        ext = max((a - b).length for a in ws for b in ws)
        if span > ZCUT * 1.3 or ext > XCUT * 1.4:
            big.append(f)
    if not big:
        bm.free(); return 0
    lo = Vector((min((mw @ v.co).x for f in big for v in f.verts), min((mw @ v.co).y for f in big for v in f.verts),
                 min((mw @ v.co).z for f in big for v in f.verts)))
    hi = Vector((max((mw @ v.co).x for f in big for v in f.verts), max((mw @ v.co).y for f in big for v in f.verts),
                 max((mw @ v.co).z for f in big for v in f.verts)))
    geom = set(big)
    for f in big:
        geom.update(f.edges); geom.update(f.verts)

    def cut(axis, step):
        nonlocal geom
        a0 = math.floor(lo[axis] / step) * step + step
        a = a0
        while a < hi[axis] - 0.05:
            pw = Vector((0, 0, 0)); pw[axis] = a
            nw = Vector((0, 0, 0)); nw[axis] = 1.0
            co = inv @ pw
            no = (mw.to_3x3().transposed() @ nw).normalized()
            g = [e for e in geom if e.is_valid]
            r = bmesh.ops.bisect_plane(bm, geom=g, plane_co=co, plane_no=no, dist=0.01)
            geom = set(e for e in g if e.is_valid) | set(r["geom_cut"])
            for e in list(geom):
                if isinstance(e, bmesh.types.BMFace) and e.is_valid:
                    geom.update(e.edges); geom.update(e.verts)
            for e in r["geom_cut"]:
                if isinstance(e, bmesh.types.BMEdge):
                    for fl in e.link_faces:
                        geom.add(fl)
            a += step
    cut(2, ZCUT)
    cut(0, XCUT)
    cut(1, XCUT)
    after = len(bm.faces)
    bm.to_mesh(me); bm.free()
    return after - before


def _streak(x, s):
    a = noise.noise(Vector((x * 1.3, 0.0, s))) + 0.6 * noise.noise(Vector((x * 3.7, 0.0, s + 3)))
    return max(0.0, min(1.0, (a + 0.1) * 1.5))


def _col(p, n, kind, bvh, zg, zr, s):
    c = [1.0, 1.0, 1.0]

    def mul(t, rgb):
        t = max(0.0, min(1.0, t))
        for i in range(3):
            c[i] *= (1 - t) + t * rgb[i]
    h = p.z - zg
    hz = 1.2 + 0.35 * noise.noise(Vector((p.x * 0.7, p.y * 0.7, s)))
    st = noise.noise(Vector((p.x * 0.15, p.y * 0.15, p.z * 0.2 + s + 9)))
    if kind == "roof":
        lo, hi = zr
        t = 1.0 - (p.z - lo) / max(0.3, hi - lo)                     # 1 = saçak / oluk
        mz = noise.noise(Vector((p.x * 0.6, p.y * 0.6, p.z * 0.6 + s + 4)))
        mul(max(0.0, t - 0.45) / 0.55 * 0.9 * max(0.3, 0.7 + mz), (0.50, 0.66, 0.36))   # oluk yosunu
        mul(max(0.0, t - 0.4) * 0.5, (0.62, 0.58, 0.50))                                 # oluk kiri
        if mz > 0.35:
            mul((mz - 0.35) * 1.4, (0.68, 0.80, 0.52))                                   # benekli yosun
        mul(max(0.0, st - 0.2) * 0.6, (0.72, 0.70, 0.66))
        return c
    # zemin kiri + sıçrama
    g = max(0.0, 1.0 - h / hz)
    mul(g ** 1.2 * 0.8, (0.50, 0.42, 0.32))
    mul(max(0.0, 1.0 - h / 0.4) * 0.5, (0.45, 0.38, 0.30))
    # saçak / eşik / bant altından akan izler
    if bvh is not None and abs(n.z) < 0.6:
        o = p + n * 0.04 + Vector((0, 0, 0.02))
        hit = bvh.ray_cast(o, Vector((0, 0, 1)), 6.0)
        if hit[0] is not None:
            d = (hit[0] - o).length
            L = 1.6 + 1.4 * (0.5 + 0.5 * noise.noise(Vector((p.x * 0.4 + p.y * 0.4, 0, s + 2))))
            wet = math.exp(-d / L) * _streak(p.x + p.y, s + 1)
            mul(wet * (0.85 if kind == "wall" else 0.6), (0.42, 0.42, 0.44) if kind == "wall" else (0.58, 0.38, 0.26))
            mul(max(0.0, 1.0 - d / 0.6) * 0.5, (0.55, 0.52, 0.50))     # saçağın hemen altı is / kir
    if kind == "metal":
        mul(_streak(p.x * 2 + p.y * 2, s + 7) * 0.35, (0.70, 0.48, 0.32))
    # leke
    if st > 0.25:
        mul((st - 0.25) * 1.2, (0.74, 0.71, 0.66))
    elif st < -0.4:
        mul((-0.4 - st) * 1.0, (1.06, 1.05, 1.02))
    # yukarı bakan yatay yüz (eşik, bant üstü): toz + yosun
    if n.z > 0.6:
        mul(0.35, (0.68, 0.74, 0.55))
    return c


def apply(root, name, s=None):
    s = s if s is not None else (sum(map(ord, name)) % 97) * 0.37
    objs = [o for o in root.children_recursive if o.type == 'MESH' and not o.name.endswith("-colonly")]
    tri0 = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in objs)
    seen_mats = set()
    work = []
    for o in objs:
        kinds = {}
        for i, sl in enumerate(o.material_slots):
            k = _kind(sl.material)
            if k:
                kinds[i] = k
                if sl.material.name not in seen_mats:
                    _add_vc_node(sl.material); seen_mats.add(sl.material.name)
        if kinds:
            if o.data.users > 1:
                o.data = o.data.copy()
            work.append((o, kinds))
    added = 0
    for o, kinds in work:
        added += _cut(o, kinds)
    # binanın kendi geometrisi (ışın için), dünya koordinatında
    bm = bmesh.new()
    for o in objs:
        tmp = o.data.copy(); tmp.transform(o.matrix_world)
        bm.from_mesh(tmp); bpy.data.meshes.remove(tmp)
    bvh = BVHTree.FromBMesh(bm); bm.free()
    zg = root.get("wx_ground", root.matrix_world.translation.z)   # duvar eşyası: zemin kiri yok (zemin aşağıda)
    for o, kinds in work:
        me = o.data
        mw = o.matrix_world; nmw = mw.to_3x3().inverted_safe().transposed()
        ca = me.color_attributes.get("Col")
        if ca is None:
            ca = me.color_attributes.new("Col", 'BYTE_COLOR', 'CORNER')
        if ca.domain != 'CORNER':
            me.color_attributes.remove(ca)
            ca = me.color_attributes.new("Col", 'BYTE_COLOR', 'CORNER')
        zs = [(mw @ v.co).z for v in me.vertices]
        zr = (min(zs), max(zs)) if zs else (0, 1)
        cache = {}
        for poly in me.polygons:
            k = kinds.get(poly.material_index)
            pn = (nmw @ poly.normal).normalized()
            for li in poly.loop_indices:
                if not k:
                    ca.data[li].color = (1, 1, 1, 1); continue
                vi = me.loops[li].vertex_index
                key = (vi, k, round(pn.x, 1), round(pn.y, 1), round(pn.z, 1))
                if key not in cache:
                    cache[key] = _col(mw @ me.vertices[vi].co, pn, k, bvh, zg, zr, s)
                ca.data[li].color_srgb = (*cache[key], 1.0)
        try:
            me.color_attributes.active_color = ca
            me.color_attributes.render_color_index = me.color_attributes.find("Col")
        except Exception:
            pass
    tri1 = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in objs)
    print("BLDWX_STATS %s objects=%d mats=%d tris %d -> %d (+%.1f%%)" % (name, len(work), len(seen_mats), tri0, tri1,
                                                                        100.0 * (tri1 - tri0) / max(1, tri0)))
