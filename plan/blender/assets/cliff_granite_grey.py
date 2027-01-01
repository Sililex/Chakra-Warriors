"""Yar duvarı modülü - Toprak / Iwa gri graniti (cliff_granite_grey_a/b/c), 2. geçiş. 40 m geniş (tam), 88 m ön yüz,
tepe sırtı 80-105 m, ön yüz kenarı yuvarlanıp çimli yamaç halinde geriye yükselir (sivri taç YOK).
Kaynak: _tmp/plan_ref/iwa.jpg, refs/iwa: gri granit, birkaç büyük düz levha yüzü (ışık / yan / gölge tonu), az sayıda
uzun eğik koyu kırık çizgisi, kısmi raflar (tabakalanma eklemi, 2-6 derece eğik), raflarda ve tepede cılız çamlar.
Değişkenler (her birinde TEK büyük özellik): A sol tepede yuvarlak granit kubbe omzu, B öne çıkan burun (prow),
C ortada saçak (altı eğik pah, pencere gibi koyu dikdörtgen yok). Kenar 7 m stil-ortak -> a/b/c karışık döşenir.
Çamlar rüzgârda yavaş salınır: cliff_granite_grey_<v>_loop (4 sn).
Kullanım: blender -b --python cliff_granite_grey.py -- [a b c]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from mathutils import Vector, noise
import bpy
import asset_kit as K
import _flora_kit as F
import _cliff_kit as C

V = Vector
W, H, D = 40.0, 88.0, 36.0
G0 = (0.90, 0.91, 0.94); G1 = (0.80, 0.84, 0.93); G2 = (0.94, 0.92, 0.88)
GRASS = (0.56, 0.70, 0.40); SOIL = (0.70, 0.62, 0.50); MOSS = (0.68, 0.76, 0.56)
LEAN = 0.075


def bump(x, c, w):
    u = abs(x - c) / w
    return 0.0 if u >= 1 else 0.5 + 0.5 * math.cos(math.pi * u)


def cells(rnd, x0, x1):
    pts = C.scatter_cells(rnd, x0, x1, -3.0, H, 7.0, 13.0)
    return [(cx, cs, rnd.uniform(-2.2, 2.2), rnd.uniform(-0.85, 0.85), rnd.uniform(-0.12, 0.16)) for cx, cs in pts]


def build(var):
    name = "cliff_granite_grey_" + var
    K.reset()
    K.mat("_ground", (0.50, 0.50, 0.44))
    root = K.root(name)
    vs = {"a": 7, "b": 19, "c": 31}[var]
    rnd = random.Random(vs)
    srnd = random.Random(1234)                     # stil-ortak (kenar bandı)
    w = C.FacetWall(W, H, D, seed=3, vseed=vs, dx=1.0, ds=1.3, edge=7.0, lip_h=9.0, lip_d=5.0)
    w.top_rows = [(3.0, 1.3), (8.0, 2.8), (15.0, 4.0)]
    w.back_rise = 7.0
    sh = C.facet_field(cells(srnd, -W / 2, W / 2), 0.014, kz=0.3, period=W)
    vr = C.facet_field(cells(rnd, -W / 2 - 4, W / 2 + 4), 0.014, kz=0.3)
    w.dep_sh = lambda x, s: LEAN * s + sh(x, s)
    # tabakalanma eklemleri: kısmi, eğik (warp), basamak üstü geri çekilir -> yürünebilir raf
    ledges = []
    z = rnd.uniform(9, 16)
    while z < H - 16:
        st = rnd.uniform(1.0, 2.6)
        ledges.append(C.ledge_fn(z, st, 0.5, rnd.uniform(-12, 12), rnd.uniform(7, 17)))
        w.extra_s += [z - 0.5, z + 0.5]
        z += rnd.uniform(9, 19)
    feats = []
    tilt = math.tan(math.radians(rnd.uniform(2.0, 6.0))) * rnd.choice((-1, 1))
    top_feat = lambda x: 0.0
    if var == "a":
        top_feat = lambda x: 15.0 * bump(x, -6.0, 12.0) ** 0.8
        cr = [(-11, 4, 36, 84), (4, 18, 30, 96), (10, 52, 22, 78), (-3, 40, 14, 62)]
    elif var == "b":
        # burun: x=-6 çevresinde öne çıkan, iki eğik düzlemli kama (yüzleri sağa / sola döner)
        feats.append(lambda x, s: -(5.5 - 0.55 * abs(x + 6.0)) * (abs(x + 6.0) < 10) * (1 - C.ss(58, 76, s)))
        top_feat = lambda x: 3.5 * bump(x, 9.0, 14.0) - 2.0 * bump(x, -6.0, 8.0)
        cr = [(-6.2, 6, 48, 92), (9, 30, 26, 80), (13, 6, 16, 98)]
    else:
        # saçak: 42-50 m bandı öne taşar; alt yüzü 35->42 m boyunca eğik pah (düz koyu tavan yok)
        feats.append(lambda x, s: (-4.5 * C.ss(35.0, 42.5, s) * (1 - C.ss(49, 55, s))) * bump(x, 1.0, 13.0))
        top_feat = lambda x: 3.0 * bump(x, 12.0, 10.0) - 3.0 * bump(x, -2.0, 12.0)
        cr = [(-12, 4, 30, 86), (11, 52, 26, 100), (-4, 54, 18, 70), (6, 8, 22, 82)]
    for cx, cs, L, ang in cr:
        w.cracks.append(dict(pts=C.crack_path(rnd, cx, cs, L, ang, jag=12), w=1.1, dep=1.5, rw=0.24))
    nz = rnd.uniform(0, 100)
    w.dep_var = lambda x, s: LEAN * s + min(sh(x, s), vr(x, s)) + sum(f(x, s) for f in ledges) + sum(f(x, s) for f in feats)
    w.warp_sh = lambda x, s: 0.9 * math.sin(2 * math.pi * x / W + s * 0.045)
    w.warp_var = lambda x, s: tilt * x + 1.4 * noise.noise(V((x * 0.05, s * 0.02, nz)))
    tsh = C.per_x(W, 2, 1.2, 99)
    w.top_sh = lambda x: H + tsh(x)
    w.top_var = lambda x: H + tsh(x) + top_feat(x) + 1.5 * noise.noise(V((x * 0.05, nz, 1.3)))

    m = F.tex_vc_mat("M_cliff_granite", "flora_rock_streak", (1.0, 1.0, 1.0), normal=False)
    C.soften_tex(m, 0.45)
    mg = F.tex_vc_mat("M_cliff_grass", "flora_rock", (1.0, 1.0, 1.0), normal=False)

    def fn(c, n):
        reg, x, s = w.param(c)
        if reg in ("top", "back") or (reg == "face" and s > H - 3.0 and n.z > 0.35):
            if reg == "back":
                return (0, C.mul(G1, 0.7))
            col = SOIL if (reg == "face" or s < 1) and n.z < 0.7 else GRASS
            return (1, C.mul(col, C.shade(n, up=1.0, hi=0.95, mid=0.86, lo=0.76, down=0.7)))
        t = 0.5 + 0.3 * noise.noise(V((x * 0.02, s * 0.01, vs * 0.3)))
        col = C.mixc(G1, G2, max(0.0, min(1.0, t)))
        if n.z > 0.6:
            col = C.mixc(col, MOSS, 0.7)
        k = C.shade_facet(n)
        k *= 0.84 + 0.16 * C.ss(-3.0, 8.0, c.z)
        return (0, C.mul(col, k))
    wall = F.bm_obj(root, name + "_wall", w.build_bm(), [m, mg], fn, tile=8.0, suffix="-col")
    mk = F.vc_only_mat("M_cliff_crack", (1.0, 1.0, 1.0))
    w.crack_ribbons(root, name + "_cracks", mk, col=(0.22, 0.23, 0.28))

    # çamlar: raflarda (yukarı bakan yüz) + tepe çimliğinde; |x| < 17.5 -> modül tam 40 m
    bpy.context.view_layer.update()
    bvh = C.bvh_of([wall])
    mp = F.vc_only_mat("M_cliff_pine", (1.0, 1.0, 1.0))
    items = []
    tries = 0
    while len(items) < 9 and tries < 400:
        tries += 1
        x = rnd.uniform(-17.0, 17.0)
        zz = rnd.uniform(8, H - 6)
        hit = bvh.ray_cast(V((x, -30, zz)), V((0, 1, 0)), 120)
        if hit[0] is None:
            continue
        h2 = C.ray_down(bvh, x, hit[0].y + 1.2, zz + 3.0, zz - 4.0)
        if h2[0] is None or h2[1].z < 0.75:
            continue
        p = h2[0] - V((0, 0, 0.3))
        if any((p - q[2]).length < 6 for q in items):
            continue
        h = rnd.uniform(2.8, 5.5)
        lean = V((rnd.uniform(-0.3, 0.3), -h * 0.22, 0))
        o = C.pine_small(root, "%s_pine%d" % (name, len(items)), p, h, rnd, mp, lean=lean)
        items.append((o, [p, p + V((0, 0, h * 0.5)) + lean * 0.25, p + V((0, 0, h)) + lean], p))
    nw = len(items)
    tries = 0
    while len(items) < nw + 6 and tries < 300:
        tries += 1
        x = rnd.uniform(-16.5, 16.5)
        y = w.depth(x, H) + rnd.uniform(3, 13)
        h2 = C.ray_down(bvh, x, y, H + 40, H - 30)
        if h2[0] is None or h2[1].z < 0.8:
            continue
        p = h2[0] - V((0, 0, 0.3))
        if any((p - q[2]).length < 5 for q in items):
            continue
        h = rnd.uniform(5.0, 9.0)
        o = C.pine_small(root, "%s_pine%d" % (name, len(items)), p, h, rnd, mp)
        items.append((o, [p, p + V((0, 0, h * 0.5)), p + V((0, 0, h))], p))
    print("PINES", nw, len(items) - nw)
    an = C.sway_anim(root, name, [(o, pts) for o, pts, _ in items], amp=2.0)
    C.finish_anim(root, name, an)


args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
for v in (args or ["a", "b", "c"]):
    build(v)
