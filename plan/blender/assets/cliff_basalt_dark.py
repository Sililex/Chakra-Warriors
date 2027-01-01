"""Yar duvarı modülü - Su (Kiri) + Sıcak Su (Yu) koyu sütunlu bazalt (cliff_basalt_dark_a/b/c). 40 m geniş, 45 m duvar,
2. geçiş: sütun başı tacı YOK; sütunlar tepede kademeli kırılıp yosunlu yamaca döner. Sütun genişliği 1.2-3.2 m
rastgele, sütunlar hafif kıvrık, kırık hatları eğik (2-6 derece) ve kısmi; kademe altları eğik pah.
Kaynak: _tmp/plan_ref/kiri.jpg (sisli koyu kaya iğneleri, yeşil yosun / bitki raflar), onaylı flora_bazalt (altıgen
sütun dili, koyu mavi-gri, tepe yüzleri açık), 01_HARITA §4 Su "kıyı yarları", Sıcak Su "volkan yamacı (siyah bazalt)".
Dikey altıgen sütunlar: her sütunun ön yüzü 3 düzlem (orta düz + iki açılı yüz), sütunlar kendi derinliğinde, yatay
kırık hatlarında (3-5 m) kademeli -> basamak / raf; yukarı bakan yüzlerde yosun. Tepede ön kenarda ayrı sütun başları.
Değişkenler: A düzenli kolonad, B ortası çökmüş (geri çekilmiş sütun boşluğu + dipte devrik sütunlar), C üstte düzensiz
saçaklı tavan kütlesi (entablatür) + altında oyuk. Kenar 6 m ortak profil -> döşenebilir.
Kullanım: blender -b --python cliff_basalt_dark.py -- [a b c]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from mathutils import Vector, Matrix, noise
import bpy, bmesh
import asset_kit as K
import _flora_kit as F
import _cliff_kit as C

V = Vector
W, H, D = 40.0, 45.0, 24.0
B0 = (0.66, 0.68, 0.78); B1 = (0.60, 0.62, 0.72); B2 = (0.72, 0.72, 0.80); MOSS = (0.46, 0.62, 0.32); TOP = (0.40, 0.56, 0.30)


def bump(x, c, w):
    u = abs(x - c) / w
    return 0.0 if u >= 1 else 0.5 + 0.5 * math.cos(math.pi * u)


def col_layout(rnd, x0, x1):
    out = []
    x = x0
    while x < x1 - 0.5:
        cw = rnd.uniform(1.2, 3.2)
        if x + cw > x1 - 0.9:
            cw = x1 - x
        out.append(x + cw)
        x += cw
    return out[:-1]          # iç eklemler


def build(var):
    name = "cliff_basalt_dark_" + var
    K.reset()
    K.mat("_ground", (0.32, 0.42, 0.30))
    root = K.root(name)
    vs = {"a": 3, "b": 13, "c": 23}[var]
    rnd = random.Random(vs)
    srnd = random.Random(4242)
    w = C.FacetWall(W, H, D, seed=2, vseed=vs, dx=1.6, ds=1.5, edge=7.0, lip_h=4.0, lip_d=1.8)
    w.top_rows = [(2.0, 0.5), (6.0, 1.4), (12.0, 2.2)]
    w.back_rise = 3.0
    # sütun eklemleri: kenar bandında stil-ortak, ortada değişkene özgü; genişlik 1.2-3.2 m (eşit ızgara yok)
    jsh = col_layout(srnd, -W / 2, W / 2)
    jv = col_layout(rnd, -11.0, 11.0)
    joints = sorted([x for x in jsh if abs(x) > 11.0] + jv)
    def col_of(x, js):
        for k, xj in enumerate(js):
            if x <= xj + 0.015:
                return k
        return len(js)
    for xj in joints:
        w.extra_x += [xj, xj + 0.03]
    edges = [-W / 2] + joints + [W / 2]
    for a, b in zip(edges[:-1], edges[1:]):
        hw = (b - a) / 2
        w.extra_x += [a + hw * 0.6, b - hw * 0.6]
    ncol = len(edges) - 1
    # kırık hatları: stil-ortak 8 düzey (warp ile eğik); her sütun bir kısmında kademelenir
    levels = sorted(srnd.uniform(3, H - 5) for _ in range(8))
    for z in levels:
        w.extra_s += [z - 0.5, z + 0.5]
    shoff = [srnd.uniform(-0.6, 0.6) for _ in range(len(jsh) + 1)]
    voff = []
    for k in range(ncol):
        b0 = rnd.uniform(-0.8, 0.8)
        steps = []
        for z in levels:
            if rnd.random() < 0.38:
                steps.append((z, rnd.uniform(0.3, 1.6)))
        voff.append((b0, steps))

    def facet(x):
        k = col_of(x, joints)
        a, b = edges[k], edges[k + 1]
        hw = (b - a) / 2
        u = abs(x - (a + b) / 2) / hw
        return hw * 0.35 * max(0.0, (u - 0.4) / 0.6)
    def facet_sh(x):
        e2 = [-W / 2] + jsh + [W / 2]
        k = col_of(x, jsh)
        a, b = e2[k], e2[k + 1]
        hw = (b - a) / 2
        u = abs(x - (a + b) / 2) / hw
        return hw * 0.35 * max(0.0, (u - 0.4) / 0.6)
    def coloff(x, s):
        b0, steps = voff[col_of(x, joints)]
        d = b0
        for z, st in steps:
            d += st * C.ss(z - 0.5, z + 0.5, s)     # kademe: dar eğik geçiş (düz koyu tavan yok)
        return d
    LEAN = 0.06
    # büyük kütle düzlemleri (birkaç sütun birlikte 3-8 m'lik düz yüz) -> çizgili ızgara yerine okunur kütleler
    def bcells(r, x0, x1):
        return [(cx, cs, r.uniform(-1.4, 1.4), r.uniform(-0.6, 0.6), r.uniform(-0.05, 0.08))
                for cx, cs in C.scatter_cells(r, x0, x1, -3.0, H, 7.0, 12.0)]
    bsh = C.facet_field(bcells(srnd, -W / 2, W / 2), 0.012, kz=0.5, period=W)
    bvr = C.facet_field(bcells(rnd, -W / 2 - 4, W / 2 + 4), 0.012, kz=0.5)
    w.dep_sh = lambda x, s: LEAN * s + shoff[col_of(x, jsh)] + facet_sh(x) + bsh(x, s)
    feats = []
    top_feat = lambda x: 0.0
    if var == "a":
        top_feat = lambda x: 4.0 * bump(x, -7.0, 9.0)       # tek yüksek sütun omzu
    elif var == "b":
        feats.append(lambda x, s: 3.5 * bump(x, 2.0, 6.5) * C.ss(2.0, 6.0, s) * (1 - C.ss(28, 36, s)))
        top_feat = lambda x: -2.0 * bump(x, 2.0, 7.0)
    else:
        # entablatür: 31 m üstü öne taşan düzensiz kütle; alt yüzü 24->31 eğik pah
        feats.append(lambda x, s: (-3.0 * C.ss(24.0, 31.0, s) * bump(x, -1.0, 15.0)))
    w.dep_var = lambda x, s: LEAN * s + coloff(x, s) + facet(x) + min(bsh(x, s), bvr(x, s)) + sum(f(x, s) for f in feats)
    kn = rnd.uniform(0, 50)
    tilt = math.tan(math.radians(rnd.uniform(2.0, 6.0))) * rnd.choice((-1, 1))
    w.warp_sh = lambda x, s: 0.5 * math.sin(2 * math.pi * x / W + 1.0)
    w.warp_var = lambda x, s: tilt * x + 0.8 * noise.noise(V((x * 0.05, s * 0.03, kn)))
    w.xwarp = lambda x, s: 1.0 * noise.noise(V((x * 0.03, s * 0.025, kn + 5)))
    ctop = [srnd.uniform(-0.4, 0.4) for _ in range(len(jsh) + 1)]
    vtop = [rnd.uniform(-0.5, 0.5) for _ in range(ncol)]
    w.top_sh = lambda x: H + ctop[col_of(x, jsh)]
    w.top_var = lambda x: H + vtop[col_of(x, joints)] + top_feat(x)
    wet = set(rnd.sample(range(ncol), max(2, ncol // 5)))
    m = F.tex_vc_mat("M_cliff_basalt", "flora_rock_streak", (1.0, 1.0, 1.0), normal=False)
    C.soften_tex(m, 0.4)
    mg = F.tex_vc_mat("M_cliff_basalt_top", "flora_rock", (1.0, 1.0, 1.0), normal=False)
    tint = [rnd.choice((B0, B1, B2)) for _ in range(ncol)]

    def fn(c, n):
        reg, x, s = w.param(c)
        if reg in ("top", "back") or (reg == "face" and s > H - 1.5 and n.z > 0.35):
            if reg == "back":
                return (0, C.mul(B1, 0.7))
            return (1, C.mul(TOP, C.shade(n, up=1.0, hi=0.95, mid=0.86, lo=0.76, down=0.7)))
        k = col_of(x, joints)
        col = tint[k]
        if k in wet:
            col = C.mul(col, 0.84)
        if var == "c" and s > 30.5:
            col = C.mixc(col, (0.52, 0.48, 0.48), 0.5)
        if n.z > 0.6:
            col = MOSS if noise.noise(c * 0.4) > -0.3 else C.mixc(col, MOSS, 0.4)
        kk = C.shade_facet(n) * (0.86 + 0.14 * C.ss(-3.0, 6.0, c.z))
        return (0, C.mul(col, kk))
    F.bm_obj(root, name + "_wall", w.build_bm(), [m, mg], fn, tile=5.0, suffix="-col")
    if var == "b":   # devrik sütunlar dipte
        bm = bmesh.new()
        for i in range(5):
            pb = bmesh.new()
            r = rnd.uniform(0.9, 1.2); L = rnd.uniform(4, 9)
            C.hex_prism(pb, (0, 0), r, -r, L - r)
            bmesh.ops.rotate(pb, cent=(0, 0, 0), matrix=Matrix.Rotation(rnd.uniform(1.2, 1.5), 3, 'X') @ Matrix.Rotation(rnd.uniform(-0.5, 0.5), 3, 'Y'), verts=pb.verts)
            bmesh.ops.rotate(pb, cent=(0, 0, 0), matrix=Matrix.Rotation(rnd.uniform(-0.6, 0.6), 3, 'Z'), verts=pb.verts)
            bmesh.ops.translate(pb, vec=(2.0 + rnd.uniform(-4, 4), rnd.uniform(-6, -1), r * 0.7), verts=pb.verts)
            me = bpy.data.meshes.new("_t"); pb.to_mesh(me); bm.from_mesh(me); bpy.data.meshes.remove(me); pb.free()
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)

        def fnc(c, n):
            if n.z > 0.75:
                return (0, C.mul(C.mixc(B2, MOSS, 0.6 if noise.noise(c * 0.5) > 0 else 0.1), C.shade(n)))
            return (0, C.mul(B0, C.shade_facet(n)))
        F.bm_obj(root, name + "_fallen", bm, [m], fnc, tile=5.0, suffix="-col")
    C.finish(root, name)


args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
for v in (args or ["a", "b", "c"]):
    build(v)
