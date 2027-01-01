"""Simge yer (landmark, lm_*) ortak yardımcıları. asset_kit / _cliff_kit / _water_kit / _flora_kit'i DEĞİŞTİRMEZ, yalnız kullanır.

- obj(): bmesh -> nesne; renk işlevi YEREL koordinat + DÜNYA normali ile çağrılır (döndürülmüş yar duvarında FacetWall.param
  yerel anahtarla çalışsın, cel tonu gerçek güneşe göre olsun). Kutu UV (tile m), köşe rengi "Col".
- loft() / ring() / tube(): heykel, kule, ayak gövdeleri için kesit süpürme.
- uv_all(): UV'siz meshlere dünya ölçekli kutu UV (mat_tex dokuları metre ölçeğinde döşensin).
- finish(): C._cam_fit ile kadraj + görünüm açıları; su akışı / iskelet varsa W.export_loop (tek '<ad>_loop').
"""
import math, random, os, json, struct
import bpy, bmesh
from mathutils import Vector, Matrix, noise
import asset_kit as K
import _cliff_kit as C
import _water_kit as W

V = Vector
LIGHT = C.LIGHT


def obj(root, name, bm, mats, face_fn=None, tile=4.0, rot_z=0.0, loc=(0, 0, 0), suffix="", smooth=False, mirror_x=False):
    bm.normal_update()
    R = Matrix.Rotation(rot_z, 3, 'Z')
    cols = []
    for f in bm.faces:
        n = f.normal.copy()
        if mirror_x:
            n.x = -n.x
        nw = R @ n
        if face_fn is not None:
            cols.append(face_fn(f.calc_center_median(), nw))
        else:
            cols.append((0, (1.0, 1.0, 1.0)))
    if mirror_x:
        for v in bm.verts:
            v.co.x = -v.co.x
        for f in bm.faces:
            f.normal_flip()
    if rot_z:
        bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=R, verts=bm.verts)
    if tuple(loc) != (0, 0, 0):
        bmesh.ops.translate(bm, vec=V(loc), verts=bm.verts)
    bm.normal_update()
    uvl = bm.loops.layers.uv.new("UVMap")
    cl = bm.loops.layers.color.new("Col")
    for f, (mi, col) in zip(bm.faces, cols):
        f.material_index = mi
        n = f.normal
        ax = max(range(3), key=lambda i: abs(n[i]))
        for l in f.loops:
            c = l.vert.co
            uv = (c.x, c.y) if ax == 2 else ((c.x, c.z) if ax == 1 else (c.y, c.z))
            l[uvl].uv = (uv[0] / tile, uv[1] / tile)
            l[cl] = (K._lin(col[0]), K._lin(col[1]), K._lin(col[2]), 1.0)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    for m in mats:
        me.materials.append(m)
    for p in me.polygons:
        p.use_smooth = smooth
    o = bpy.data.objects.new(name + suffix, me)
    return K._link(o, root)


# ------------------------------------------------------------------ kesit süpürme
def ring(c, rx, ry, n, fn=None, a0=0.0):
    """elips kesit (z sabit). fn(a) -> yarıçap çarpanı."""
    out = []
    for k in range(n):
        a = a0 + 2 * math.pi * k / n
        m = fn(a) if fn else 1.0
        out.append(V((c[0] + rx * m * math.cos(a), c[1] + ry * m * math.sin(a), c[2])))
    return out


def loft(bm, rings, cap0=True, cap1=True, closed=True):
    vs = [[bm.verts.new(p) for p in r] for r in rings]
    n = len(rings[0])
    for i in range(len(vs) - 1):
        a, b = vs[i], vs[i + 1]
        for k in range(n if closed else n - 1):
            l = (k + 1) % n
            bm.faces.new([a[k], a[l], b[l], b[k]])
    if cap0 and closed:
        bm.faces.new(vs[0][::-1])
    if cap1 and closed:
        bm.faces.new(vs[-1])
    return vs


def _frame(d):
    d = d.normalized()
    up = V((0, 0, 1)) if abs(d.z) < 0.95 else V((1, 0, 0))
    a = d.cross(up).normalized(); b = d.cross(a).normalized()
    return a, b


def tube(bm, pts, radii, segs=10, cap=True, sq=1.0):
    """pts boyunca boru (kemer / kol / halat). sq: ikinci eksen basıklığı."""
    rings = []
    pa = None
    for i, p in enumerate(pts):
        p = V(p)
        d = V(pts[min(i + 1, len(pts) - 1)]) - V(pts[max(i - 1, 0)])
        a, b = _frame(d)
        if pa is not None and a.dot(pa) < 0:
            a, b = -a, -b
        pa = a
        r = radii[i] if isinstance(radii, (list, tuple)) else radii
        rings.append([p + (a * math.cos(2 * math.pi * k / segs) + b * math.sin(2 * math.pi * k / segs) * sq) * r for k in range(segs)])
    return loft(bm, rings, cap, cap)


def box_bm(bm, center, size, rot=(0, 0, 0)):
    g = bmesh.ops.create_cube(bm, size=1.0)
    vs = g["verts"]
    bmesh.ops.scale(bm, vec=V(size), verts=vs)
    R = Matrix.Rotation(rot[0], 3, 'X') @ Matrix.Rotation(rot[1], 3, 'Y') @ Matrix.Rotation(rot[2], 3, 'Z')
    bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=R, verts=vs)
    bmesh.ops.translate(bm, vec=V(center), verts=vs)
    return vs


def seg_box(bm, p0, p1, w, h, up=V((0, 0, 1))):
    """p0->p1 kiriş / kalas (w yan, h dik)."""
    p0 = V(p0); p1 = V(p1)
    d = p1 - p0
    L = d.length
    x = d.normalized()
    y = V(up).cross(x).normalized()
    z = x.cross(y)
    m = Matrix((x, y, z)).transposed()
    g = bmesh.ops.create_cube(bm, size=1.0)
    vs = g["verts"]
    bmesh.ops.scale(bm, vec=(L, w, h), verts=vs)
    for v in vs:
        v.co = m @ v.co + (p0 + p1) / 2
    return vs


def uv_all(root, tile=2.4):
    """UV'siz meshlere dünya ölçekli kutu UV."""
    for o in root.children_recursive:
        if o.type != 'MESH' or o.data.uv_layers:
            continue
        me = o.data
        uvl = me.uv_layers.new(name="UVMap")
        mw = o.matrix_world
        for p in me.polygons:
            n = (mw.to_3x3() @ p.normal)
            ax = max(range(3), key=lambda i: abs(n[i]))
            for li in p.loop_indices:
                c = mw @ me.vertices[me.loops[li].vertex_index].co
                uv = (c.x, c.y) if ax == 2 else ((c.x, c.z) if ax == 1 else (c.y, c.z))
                uvl.data[li].uv = (uv[0] / tile, uv[1] / tile)


# ------------------------------------------------------------------ renk işlevleri
def stone_fn(base, moss=None, moss_dot=0.6, var=0.12, seed=0.0, dark_z=None, up=1.08, hi=1.0, mid=0.86, lo=0.72, down=0.6):
    """cel taş: 3 ton + hafif ton dalgası; yukarı bakan yüze yosun; dark_z=(z0,z1) altta ıslak koyu."""
    def fn(c, n):
        t = noise.noise(V((c.x * 0.05, c.y * 0.05, c.z * 0.05 + seed)))
        col = tuple(max(0.0, min(1.0, x * (1 + var * t))) for x in base)
        if moss is not None and n.z > moss_dot and noise.noise(c * 0.15 + V((seed, 0, 0))) > -0.3:
            col = moss
        k = C.shade(n, up=up, hi=hi, mid=mid, lo=lo, down=down)
        if dark_z is not None:
            k *= 0.7 + 0.3 * C.ss(dark_z[0], dark_z[1], c.z)
        return (0, C.mul(col, k))
    return fn


# ------------------------------------------------------------------ çıktı
def finish(root, name, M=None, views=((0, 12), (35, 24), (10, 58)), ground=None, closeups=(), anim=False):
    """Kadraj C._cam_fit; su akışı (M) ya da iskelet (anim) varsa W.export_loop ile tek '<ad>_loop' animasyonu."""
    K._cam = C._cam_fit
    uv_all(root)
    if ground is not None:
        W.lower_preview_ground(ground)
    if M is not None or anim:
        orig = K.finish

        def fin(r, n, **kw):
            kw.setdefault("views", views)
            return orig(r, n, **kw)
        K.finish = fin
        if M is None:
            class _M: flows = []
            M = _M()
        try:
            W.export_loop(root, name, M, closeups=closeups)
        finally:
            K.finish = orig
    else:
        K.finish(root, name, video=False, views=views)
        import _nature as N
        for tag, aim, off, lens in closeups:
            N.closeup(name, aim, off, tag, lens=lens)
    glb_report(name)


def glb_report(name):
    glb = os.path.join(K.OUT_GLB, name + ".glb")
    with open(glb, "rb") as fh:
        data = fh.read()
    ln = struct.unpack("<I", data[12:16])[0]
    js = json.loads(data[20:20 + ln])
    tris = 0
    for i, nd in enumerate(js["nodes"]):
        pass
    for m in js["meshes"]:
        for p in m["primitives"]:
            if "indices" in p:
                tris += js["accessors"][p["indices"]]["count"] // 3
    cols = [nd["name"] for nd in js["nodes"] if nd.get("name", "").endswith(("-col", "-colonly"))]
    lo = [1e9] * 3; hi = [-1e9] * 3
    for m in js["meshes"]:
        for p in m["primitives"]:
            a = js["accessors"][p["attributes"]["POSITION"]]
            if "min" in a:
                lo = [min(x, y) for x, y in zip(lo, a["min"])]; hi = [max(x, y) for x, y in zip(hi, a["max"])]
    print("LM_REPORT", name, "tris_all=%d" % tris, "col_nodes=%d" % len(cols), "anims=%s" % [a.get("name") for a in js.get("animations", [])],
          "size_mb=%.1f" % (len(data) / 1e6))


def arch_solid(bm, xs, zlo_fn, zhi_fn, y0, y1):
    """X boyunca dilimlerden kemer / tabliye katısı: her x'te YZ dikdörtgeni (alt zlo(x), üst zhi(x)), y0..y1 kalınlık.
    Kemer: zlo = karın eğrisi (iki uçta zemine iner). Kapalı katı."""
    rings = []
    for x in xs:
        a, b = zlo_fn(x), zhi_fn(x)
        rings.append([V((x, y0, a)), V((x, y1, a)), V((x, y1, b)), V((x, y0, b))])
    vs = loft(bm, rings, True, True)
    bmesh.ops.recalc_face_normals(bm, faces=[f for f in bm.faces])
    return vs


def soft_mist(M, objs, alpha=0.2, name="M_water_mist_soft"):
    """W.mist nesnelerine daha saydam sis malzemesi (yarık sisi; şelale serpintisinden ince). Akış kaydırması M.flows'a eklenir."""
    base = M.mist()
    m2 = base.copy(); m2.name = name
    nt = m2.node_tree
    for nd in nt.nodes:
        if nd.type == 'MATH' and nd.operation == 'MULTIPLY':
            nd.inputs[1].default_value = alpha
    M.flows.append((nt.nodes["flow_map"], 1))
    for o in objs:
        o.data.materials[0] = m2
    return m2


def hip_roof(bm, cx, cy, z, lx, ly, h, over=1.2, flare=0.5, thick=0.35):
    """kalça çatı: saçak (dışa taşan, uçları hafif kalkık) -> mahya (lx >= ly ise X boyunca)."""
    rings = []
    for t, k in ((0.0, 1.0), (0.12, 0.93), (0.45, 0.62), (1.0, 0.05)):
        ex, ey = (lx / 2 + over) * k, (ly / 2 + over) * k
        zz = z + h * t + (flare if t == 0.0 else 0.0)
        r = [V((cx - ex, cy - ey, zz)), V((cx + ex, cy - ey, zz)), V((cx + ex, cy + ey, zz)), V((cx - ex, cy + ey, zz))]
        if t == 1.0:
            rx = max(0.0, (lx - ly) / 2); ry = max(0.0, (ly - lx) / 2)
            r = [V((cx - rx - 0.15, cy - ry - 0.15, zz)), V((cx + rx + 0.15, cy - ry - 0.15, zz)),
                 V((cx + rx + 0.15, cy + ry + 0.15, zz)), V((cx - rx - 0.15, cy + ry + 0.15, zz))]
        rings.append(r)
    under = [V((p.x, p.y, p.z - thick)) for p in rings[0]]
    return loft(bm, [under] + rings)
