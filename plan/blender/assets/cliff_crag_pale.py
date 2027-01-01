"""Yar duvarı modülü - Yıldırım / Kumo açık kaya (cliff_crag_pale_a/b/c), 2. geçiş. 40 m geniş, 70 m ön yüz; kubbe
tacı YOK: ön kenar geniş yuvarlak aşınma ile yeşil tepe yamacına döner (tek değişkene özgü büyük tümsek / burun / koyak).
Yüz: uzun yuvarlak sütun hücreleri (aralarında doğal oluk), kısmi eğik yastık rafları.
Kaynak: _tmp/plan_ref/kumo.jpg (bulut üstünde açık bej-gri sivri kayalar: yuvarlak aşınmış, boydan boya dikey oluk
çizgili, tepelerinde yeşil öbek), mevcut onaylı kumo_crag_needle_* (aynı renk / doku hattı). Yastık katmanlar (ortası
dışa şişkin, katman sınırında yürünebilir yuvarlak raf), dikey yuvarlak oluklar, bulut kuşağı yüksekliğinde (30-40 m)
hafif bel. Değişkenler: A düz oluklu duvar, B ortada öne şişen yuvarlak burun (tepesi ayrı kubbe), C derin yuvarlak
koyak (iki yanı burun) + saçak altı oyuk. Kenar 6 m ortak profil -> döşenebilir.
Kullanım: blender -b --python cliff_crag_pale.py -- [a b c]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from mathutils import Vector, Matrix, noise
import bpy
import asset_kit as K
import _flora_kit as F
import _cliff_kit as C

V = Vector
W, H, D = 40.0, 70.0, 34.0
P0 = (0.97, 0.93, 0.86); P1 = (0.94, 0.88, 0.79); P2 = (0.93, 0.91, 0.87); TOP = (0.62, 0.76, 0.46)
SPEC = [(12.0, "pillow", 0.6, 0.0, P1, 1.0), (14.0, "pillow", 0.7, 2.0, P0, 1.2), (10.0, "pillow", 0.5, 1.6, P2, 1.0),
        (16.0, "pillow", 0.7, 2.2, P0, 1.4), (11.0, "pillow", 0.6, 1.8, P1, 1.2), (10.0, "pillow", 0.5, 1.5, P0, 1.0)]


def bump(x, c, w):
    u = abs(x - c) / w
    return 0.0 if u >= 1 else 0.5 + 0.5 * math.cos(math.pi * u)


def cells(rnd, x0, x1):
    pts = C.scatter_cells(rnd, x0, x1, -3.0, H, 5.0, 15.0)
    return [(cx, cs, rnd.uniform(-2.6, 2.6), rnd.uniform(-0.45, 0.45), rnd.uniform(-0.06, 0.08)) for cx, cs in pts]


def build(var):
    name = "cliff_crag_pale_" + var
    K.reset()
    K.mat("_ground", (0.52, 0.58, 0.42))
    root = K.root(name)
    vs = {"a": 5, "b": 17, "c": 29}[var]
    rnd = random.Random(vs)
    srnd = random.Random(909)
    w = C.FacetWall(W, H, D, seed=9, vseed=vs, dx=0.9, ds=1.3, edge=7.0, lip_h=14.0, lip_d=8.0)
    w.top_rows = [(2.5, 1.0), (6.0, 2.0), (12.0, 2.8)]
    w.back_rise = 4.0
    # yuvarlak dikey sütunlar (uzun kubbe hücreleri, aralarında oluk) + yastık katman rafları + bulut kuşağı beli
    sh = C.facet_field(cells(srnd, -W / 2, W / 2), 0.07, kz=0.12, period=W)
    vr = C.facet_field(cells(rnd, -W / 2 - 3, W / 2 + 3), 0.07, kz=0.12)
    pil = []
    z = rnd.uniform(8, 14)
    while z < H - 18:
        pil.append(C.ledge_fn(z, rnd.uniform(1.0, 2.2), 1.2, rnd.uniform(-10, 10), rnd.uniform(9, 18), fade=6.0))
        z += rnd.uniform(10, 17)
    base = lambda x, s: 0.05 * s + 1.6 * C.ss(28, 34, s) * (1 - C.ss(36, 42, s)) - 0.4
    w.dep_sh = lambda x, s: base(x, s) + sh(x, s)
    feats = []
    top_feat = lambda x: 0.0
    if var == "a":
        top_feat = lambda x: 6.0 * bump(x, 4.0, 16.0)
    elif var == "b":
        feats.append(lambda x, s: -7.0 * bump(x, -3.0, 10.0) * (1 - C.ss(48, 66, s)))
        top_feat = lambda x: 2.5 * bump(x, -3.0, 14.0)
    else:
        feats.append(lambda x, s: 5.5 * bump(x, 3.0, 8.0) * (1 - C.ss(40, 60, s)))
        top_feat = lambda x: -3.5 * bump(x, 3.0, 9.0)
    w.dep_var = lambda x, s: base(x, s) + min(sh(x, s), vr(x, s)) + sum(f(x, s) for f in pil) + sum(f(x, s) for f in feats)
    kn = rnd.uniform(0, 50)
    tilt = math.tan(math.radians(rnd.uniform(2.0, 4.5))) * rnd.choice((-1, 1))
    w.warp_sh = lambda x, s: 0.8 * math.sin(2 * math.pi * x / W + 2.0)
    w.warp_var = lambda x, s: tilt * x + 1.2 * noise.noise(V((x * 0.05, s * 0.02, kn)))
    tsh = C.per_x(W, 2, 1.0, 77)
    w.top_sh = lambda x: H + tsh(x)
    w.top_var = lambda x: H + tsh(x) + top_feat(x) + 1.2 * noise.noise(V((x * 0.05, kn, 2.0)))
    m = F.tex_vc_mat("M_cliff_crag", "flora_rock_streak", (1.0, 0.98, 0.94), normal=False)
    C.soften_tex(m, 0.75)
    mg = F.tex_vc_mat("M_cliff_crag_top", "flora_rock", (1.0, 1.0, 1.0), normal=False)

    def fn(c, n):
        reg, x, s = w.param(c)
        if reg in ("top", "back") or (reg == "face" and s > H - 3.0 and n.z > 0.45):
            if reg == "back":
                return (0, C.mul(P1, 0.75))
            return (1, C.mul(TOP, C.shade_soft(n)))
        t = 0.5 + 0.4 * noise.noise(V((x * 0.03, s * 0.012, vs)))
        col = C.mixc(P1, P0, max(0.0, min(1.0, t)))
        if n.z > 0.7 and noise.noise(c * 0.2) > 0.15:
            col = C.mixc(col, TOP, 0.6)
        k = 0.95 * C.shade_soft(n) ** 1.8 * (0.9 + 0.1 * C.ss(-3.0, 10.0, c.z))
        return (0, C.mul(col, k))
    o = F.bm_obj(root, name + "_wall", w.build_bm(), [m, mg], fn, tile=11.0, smooth=True, suffix="-col")
    C.vertex_recolor(o, lambda c, n, co: fn(c, n)[1])
    C.finish(root, name)


args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
for v in (args or ["a", "b", "c"]):
    build(v)
