"""Yar duvarı modülü - Rüzgâr / Suna kızıl kanyonu (cliff_canyon_red_a/b/c), 2. geçiş. 40 m geniş, 60 m ön yüz,
tepe kenarı yuvarlanıp kuru çimli / topraklı yamaç olarak geriye yükselir.
Kaynak: _tmp/plan_ref/suna.jpg, refs/atmosphere/sandstorm_technique.png: kat kat kumtaşı; sert katman (kızıl, okr)
dik düz yüz, yumuşak katman (krem) içe oyuk eğim. 2. geçiş: katman kalınlıkları rastgele (stil-ortak -> komşu modülde
sürer), sınırlar 2-6 derece eğik + dalgalı, yüz 3-8 m'lik düz yüzlere kırılır, birkaç kısmi koyu dikey yarık, katman
çıkıntılarının altı eğik pah (koyu dikdörtgen yok). Değişkenler (tek büyük özellik): A geniş düz duvar + tepede alçak
tümsek, B öne çıkan payanda kule, C derin baca yarığı (tepede çentik). Kenar 7 m stil-ortak -> karışık döşenir.
Kullanım: blender -b --python cliff_canyon_red.py -- [a b c]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from mathutils import Vector, noise
import asset_kit as K
import _flora_kit as F
import _cliff_kit as C

V = Vector
W, H, D = 40.0, 60.0, 30.0
RUST = (0.66, 0.36, 0.26); RED = (0.80, 0.44, 0.30); ORANGE = (0.90, 0.58, 0.34)
OCHRE = (0.92, 0.64, 0.44); CREAM = (0.99, 0.82, 0.70)
SOFT = [(0.74, 0.48, 0.34), (0.80, 0.56, 0.38), (0.78, 0.54, 0.40)]
DRYGRASS = (0.74, 0.70, 0.42); SOIL = (0.76, 0.56, 0.40)


def bump(x, c, w):
    u = abs(x - c) / w
    return 0.0 if u >= 1 else 0.5 + 0.5 * math.cos(math.pi * u)


def bands():
    """stil-ortak katman tablosu: [z0, z1, kind, amp, off0, off1, col, phase]; yumuşak katmanda geri çekilme."""
    rnd = random.Random(505)
    out = []
    z, off = -3.0, 0.0
    hard_cols = [RUST, RED, ORANGE, CREAM, OCHRE, RED, OCHRE, CREAM]
    i = 0
    while z < H - 4:
        th = rnd.uniform(3.5, 11.0)
        out.append([z, z + th, "hard", rnd.uniform(0.8, 1.5), off, off, hard_cols[i % len(hard_cols)], rnd.uniform(0, 6.28)])
        z += th
        if rnd.random() < 0.8 and z < H - 4:
            th = rnd.uniform(1.2, 3.2)
            st = rnd.uniform(1.0, 2.8)
            out.append([z, z + th, "soft", rnd.uniform(0.8, 1.6), off, off + st, rnd.choice(SOFT), rnd.uniform(0, 6.28)])
            off += st
            z += th
        i += 1
    out[-1][1] = H
    return out


BANDS = bands()


def band_of(s):
    for b in BANDS:
        if s <= b[1]:
            return b
    return BANDS[-1]


def prof(s, x, var_k):
    """katman profili: sert = düz yüz + alt / üst pah; yumuşak = içe oyuk eğim (geri çekilme bunun içinde)."""
    b = band_of(s)
    z0, z1, kind, amp, o0, o1, col, ph = b
    t = max(0.0, min(1.0, (s - z0) / max(0.01, z1 - z0)))
    if kind == "hard":
        a = amp * (1 + 0.3 * math.sin(2 * math.pi * x / W + ph)) * var_k
        h = z1 - z0
        return o0 - a * min(1.0, (s - z0) / min(1.2, h * 0.25), (z1 - s) / min(0.8, h * 0.2))
    return o0 + (o1 - o0) * C.ss(0, 1, t) + amp * math.sin(math.pi * t) ** 0.7


def cells(rnd, x0, x1):
    pts = C.scatter_cells(rnd, x0, x1, -3.0, H, 8.0, 9.0)
    return [(cx, cs, rnd.uniform(-1.8, 1.8), rnd.uniform(-0.7, 0.7), rnd.uniform(-0.05, 0.05)) for cx, cs in pts]


def build(var):
    name = "cliff_canyon_red_" + var
    K.reset()
    K.mat("_ground", (0.80, 0.62, 0.42))
    root = K.root(name)
    vs = {"a": 11, "b": 23, "c": 37}[var]
    rnd = random.Random(vs)
    srnd = random.Random(707)
    w = C.FacetWall(W, H, D, seed=5, vseed=vs, dx=1.0, ds=1.2, edge=7.0, lip_h=5.0, lip_d=2.5)
    w.top_rows = [(2.5, 0.7), (7.0, 1.6), (13.0, 2.4)]
    w.back_rise = 4.0
    for b in BANDS:
        h = b[1] - b[0]
        w.extra_s += [b[0], b[0] + min(1.2, h * 0.25), b[1] - min(0.8, h * 0.2)] if b[2] == "hard" else [b[0]]
    sh = C.facet_field(cells(srnd, -W / 2, W / 2), 0.012, kz=1.4, period=W)
    vr = C.facet_field(cells(rnd, -W / 2 - 4, W / 2 + 4), 0.012, kz=1.4)
    kn = rnd.uniform(0, 50)
    var_k = lambda x, s: 1.0 + 0.4 * noise.noise(V((x * 0.06, s * 0.05, kn)))
    w.dep_sh = lambda x, s: 0.04 * s + prof(s, x, 1.0) + 0.6 * sh(x, s)
    feats = []
    top_feat = lambda x: 0.0
    if var == "a":
        top_feat = lambda x: 5.0 * bump(x, -4.0, 14.0)
        cr = [(-8, -2, 30, 88), (9, 22, 26, 94), (2, 40, 14, 80)]
    elif var == "b":
        # payanda kule: alt 40 m öne çıkar (iki eğik yan düzlem), tepesi eğik pah ile geri
        feats.append(lambda x, s: -(6.0 - 0.6 * abs(x + 5.0)) * (abs(x + 5.0) < 10) * (1 - C.ss(30, 42, s)))
        top_feat = lambda x: 3.0 * bump(x, 10.0, 10.0)
        cr = [(-5.3, -2, 36, 91), (12.5, 8, 30, 86), (-13, 30, 18, 95)]
    else:
        # baca yarığı: x=4'te 3 m genişlikte 7 m derin oluk (tabanı eğik), tepede çentik
        feats.append(lambda x, s: 7.0 * bump(x, 4.0, 3.2) * C.ss(-3, 6, s))
        top_feat = lambda x: -7.0 * bump(x, 4.0, 6.0) + 4.0 * bump(x, -11.0, 8.0)
        cr = [(-13, 26, 26, 87), (11, 4, 22, 93)]
        w.extra_x += [0.8, 4.0, 7.2]
    for cx, cs, L, ang in cr:
        w.cracks.append(dict(pts=C.crack_path(rnd, cx, cs, L, ang, jag=8), w=1.2, dep=2.0, rw=0.22))
    w.dep_var = lambda x, s: (0.04 * s + prof(s, x, var_k(x, s)) + 0.6 * min(sh(x, s), vr(x, s))
                              + sum(f(x, s) for f in feats))
    tilt = math.tan(math.radians(rnd.uniform(2.0, 5.0))) * rnd.choice((-1, 1))
    w.warp_sh = lambda x, s: 0.7 * math.sin(2 * math.pi * x / W + 0.8)
    w.warp_var = lambda x, s: tilt * x + 1.0 * noise.noise(V((x * 0.04, s * 0.015, kn + 3)))
    tsh = C.per_x(W, 2, 1.5, 55)
    w.top_sh = lambda x: H + tsh(x)
    w.top_var = lambda x: H + tsh(x) + top_feat(x) + 1.0 * noise.noise(V((x * 0.05, kn, 0.7)))

    m = F.tex_vc_mat("M_cliff_canyon", "flora_rock_streak", (1.0, 0.97, 0.94), normal=False)
    C.soften_tex(m, 0.4)
    mg = F.tex_vc_mat("M_cliff_canyon_top", "flora_rock", (1.0, 1.0, 1.0), normal=False)

    def fn(c, n):
        reg, x, s = w.param(c)
        if reg in ("top", "back") or (reg == "face" and s > H - 2.0 and n.z > 0.35):
            if reg == "back":
                return (0, C.mul(RUST, 0.7))
            col = SOIL if (reg == "face" or s < 1) and n.z < 0.75 else DRYGRASS
            return (1, C.mul(col, C.shade(n, up=1.0, hi=0.95, mid=0.86, lo=0.76, down=0.7)))
        b = band_of(s)
        col = b[6]
        if n.z > 0.6:
            col = C.mixc(col, CREAM, 0.45)
        k = C.shade_facet(n)
        if b[2] == "soft" and n.z <= 0.6:
            k = min(k, 0.86)
        k *= 0.84 + 0.16 * C.ss(-3.0, 6.0, c.z)
        return (0, C.mul(col, k))
    F.bm_obj(root, name + "_wall", w.build_bm(), [m, mg], fn, tile=7.0, suffix="-col")
    mk = F.vc_only_mat("M_cliff_crack", (1.0, 1.0, 1.0))
    w.crack_ribbons(root, name + "_cracks", mk, col=(0.30, 0.16, 0.12))
    C.finish(root, name)


args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
for v in (args or ["a", "b", "c"]):
    build(v)
