"""Isobu (Sanbi) teknik efektleri - her teknik kendi Blender agi + kendi boyali dokusu (hazir efekt yok).

Altyapi shukaku_fx'ten (Seq: sekil anahtari dizisi, ag sablonlari, glb cikisi); her efektin sekli, hareketi ve dokusu burada sifirdan.
Kaynaklar refs/bijuu/isobu (Narutopedia + Storm Revolution video kareleri); kaynagi olmayanlar icin once isobu_<teknik>_story.md yazilir.

Calistir:  blender -b --python plan/blender/assets/isobu_fx.py -- probe          (isobu.blend'den kuyruk ucu / kalca yolu olcumu)
           blender -b --python plan/blender/assets/isobu_fx.py -- build [ad]     (efektler + glb + json)
           blender -b --python plan/blender/assets/isobu_fx.py -- render [ad]    (model + efekt kare seritleri)
           python plan/blender/assets/isobu_fx.py compose                         (kaynak | model sayfalari)
Eksen: Blender Z yukari, +Y ileri (agiz / atis yonu). Birim: Isobu modelinin metresi (bas tepesi 26.4 m). Kare hizi 30.
"""
import math, os, sys, random, json

ROOT_DIR = r"D:\Naruto 3D Game"
FXDIR = os.path.join(ROOT_DIR, "_tmp", "assets", "glb", "isobu", "fx")
TMP = os.path.join(ROOT_DIR, "_tmp", "isobu", "fx")
REFS = os.path.join(ROOT_DIR, "refs", "bijuu", "isobu")
SHOTS = os.path.join(ROOT_DIR, "Ekran görüntüleri", "2026-12-17", "isobu")
BLEND = os.path.join(ROOT_DIR, "_tmp", "assets", "glb", "isobu", "isobu.blend")
PROBE = os.path.join(TMP, "probe.json")
FPS = 30
HEAD_TOP = 26.41
try:                                   # v4+: model olculeri isobu_info.json'dan (bas tepesi, kalca, kabuk takla yaricapi)
    _INF = json.load(open(os.path.join(ROOT_DIR, "_tmp", "assets", "glb", "isobu", "isobu_info.json"), encoding="utf8"))
    HEAD_TOP = float(_INF["height_head_top_m"])
    MGEO = _INF.get("geo", {})
except Exception:
    MGEO = {}
HIPS_Z = 12.0 + float(MGEO.get("lift", 0.0))
ROLL_R = float(MGEO.get("roll_r", 34.0))

try:
    import bpy, bmesh
    from mathutils import Vector, Quaternion
    HAVE_BPY = True
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import gedo_mazo as G
    import shukaku_fx as SF          # yalniz altyapi (Seq, sablonlar, malzeme kurucu, glb cikisi); efektleri kullanilmaz
except ImportError:
    HAVE_BPY = False

if HAVE_BPY:
    V = SF.V; ss = SF.ss; win = SF.win; lin = SF.lin
    t_ico, t_grid, t_sphere, xf = SF.t_ico, SF.t_grid, SF.t_sphere, SF.xf
    ribbon_pts, ribbon_topo, rnd_dir = SF.ribbon_pts, SF.ribbon_topo, SF.rnd_dir
    mat, mat_rim, _noise2, save_png = SF.mat, SF.mat_rim, SF._noise2, SF.save_png


def T(name):
    return os.path.join(TMP, "tex", name + ".png")


# ====================================================================== Isobu'nun kendi dokulari
def tex_coral(name, seed=1, T_=256):
    """Sangosho mercani: soluk kemik-gri, lavanta golge, hafif pembe uc; gozenek noktalari (3 ton, toon sinir)"""
    import numpy as np
    y, x = np.meshgrid(np.arange(T_) / T_, np.arange(T_) / T_, indexing='ij')
    n = _noise2(x, y, 6, seed) * 0.6 + _noise2(x, y, 16, seed + 1) * 0.4
    base = np.array((0.84, 0.80, 0.80)); shade = np.array((0.60, 0.55, 0.64)); tip = np.array((0.90, 0.72, 0.72))
    col = np.where((n < 0.40)[..., None], shade, base)
    col = np.where(((y > 0.78) & (n > 0.45))[..., None], tip, col)          # dal ucu (v ~ 1) pembe
    pore = _noise2(x, y, 64, seed + 2)
    col = np.where((pore > 0.80)[..., None], shade * 0.72, col)
    ring = np.abs(np.sin(y * 18 * math.pi + _noise2(x, y, 4, seed + 3) * 3))
    col = np.where((ring < 0.06)[..., None], shade * 0.85, col)              # bogum cizgisi
    img = np.ones((T_, T_, 4), dtype=np.float32); img[..., :3] = col
    return save_png(T(name), img)


def tex_water(name, deep, mid, light, seed=1, T_=256, alpha=(1.0, 1.0), streak=8):
    """su: derin / orta / acik 3 ton, u boyunca akan dalga bantlari + acik kopuk cizgileri; istege bagli alfa"""
    import numpy as np
    y, x = np.meshgrid(np.arange(T_) / T_, np.arange(T_) / T_, indexing='ij')
    w = _noise2(x, y, 4, seed) * 2.0 + _noise2(x, y, 9, seed + 1)
    s_ = np.sin((y * streak + w) * math.pi)
    col = np.where((s_ > 0.35)[..., None], np.array(mid), np.array(deep))
    crest = np.abs(np.sin((y * streak * 2 + w * 1.3 + x * 2) * math.pi))
    col = np.where(((crest < 0.08) & (_noise2(x, y, 7, seed + 2) > 0.45))[..., None], np.array(light), col)
    img = np.ones((T_, T_, 4), dtype=np.float32); img[..., :3] = col
    a0, a1 = alpha
    img[..., 3] = np.where(s_ > 0.35, a1, a0)
    return save_png(T(name), img)


def tex_mist(name, tint=(0.80, 0.80, 0.86), seed=1, T_=256):
    """kiri: yumusak olmayan 2 kat sis tutamlari (toon), kenara dogru saydam"""
    import numpy as np
    y, x = np.meshgrid(np.arange(T_) / T_, np.arange(T_) / T_, indexing='ij')
    n = _noise2(x, y, 5, seed) * 0.6 + _noise2(x, y, 13, seed + 1) * 0.4
    a = np.where(n > 0.55, 0.55, np.where(n > 0.38, 0.32, 0.10))
    col = np.array(tint)[None, None, :] * np.where(n > 0.55, 1.0, 0.86)[..., None]
    img = np.ones((T_, T_, 4), dtype=np.float32); img[..., :3] = col; img[..., 3] = a
    return save_png(T(name), img)


def tex_earth(name, base, dark, light, seed=1, T_=128):
    import numpy as np
    y, x = np.meshgrid(np.arange(T_) / T_, np.arange(T_) / T_, indexing='ij')
    n = _noise2(x, y, 8, seed) * 0.6 + _noise2(x, y, 20, seed + 1) * 0.4
    col = np.where((n > 0.64)[..., None], np.array(light), np.where((n < 0.36)[..., None], np.array(dark), np.array(base)))
    img = np.ones((T_, T_, 4), dtype=np.float32); img[..., :3] = col
    return save_png(T(name), img)


def tex_vortex(name, seed=3, T_=256):
    """bijudama cekirdegi (Isobu's_Tailed_Beast_Ball): mor-siyah; boylam boyunca kivrilan koyu mor girdap kollari"""
    import numpy as np
    y, x = np.meshgrid(np.arange(T_) / T_, np.arange(T_) / T_, indexing='ij')
    w = _noise2(x, y, 3, seed) * 1.6 + _noise2(x, y, 8, seed + 1) * 0.6
    arm_ = np.abs(np.sin((x * 4 + (y - 0.5) * 5 + w) * math.pi))
    col = np.array((0.05, 0.02, 0.09)) * np.ones((T_, T_, 3))
    col = np.where((arm_ < 0.32)[..., None], np.array((0.20, 0.07, 0.32)), col)
    col = np.where((arm_ < 0.10)[..., None], np.array((0.42, 0.18, 0.62)), col)
    img = np.ones((T_, T_, 4), dtype=np.float32); img[..., :3] = col
    return save_png(T(name), img)


def tex_bead(name, base, hi, T_=64):
    """chakra boncugu (refteki kucuk kirmizi / mavi kureler): dolu renk + acik halka kenar + koyu alt"""
    import numpy as np
    y, x = np.meshgrid((np.arange(T_) + 0.5) / T_, (np.arange(T_) + 0.5) / T_, indexing='ij')
    col = np.ones((T_, T_, 3)) * np.array(base)
    col = np.where((y < 0.35)[..., None], np.array(base) * 0.55, col)
    col = np.where((np.abs(y - 0.62) < 0.05)[..., None], np.array(hi), col)
    img = np.ones((T_, T_, 4), dtype=np.float32); img[..., :3] = col
    return save_png(T(name), img)


def tex_band2(name, c_a, c_b, seed=1, T_=256, alpha=(1.0, 1.0), sc=5):
    import numpy as np
    y, x = np.meshgrid(np.arange(T_) / T_, np.arange(T_) / T_, indexing='ij')
    n = _noise2(x, y, sc, seed) * 0.65 + _noise2(x, y, sc * 3, seed + 1) * 0.35
    t = (n > 0.5).astype(np.float32)[..., None]
    img = np.ones((T_, T_, 4), dtype=np.float32); img[..., :3] = np.array(c_a) * (1 - t) + np.array(c_b) * t
    img[..., 3] = np.where(n > 0.42, alpha[1], alpha[0])
    return save_png(T(name), img)


def tex_streak(name, tint, seed=3, T_=256, lines=6):
    """akan cizgi (su sicramasi / girdap izi): u boyunca ince serit, uclar saydam"""
    import numpy as np
    y, x = np.meshgrid(np.arange(T_) / T_, np.arange(T_) / T_, indexing='ij')
    w = _noise2(x, y, 4, seed)
    s_ = np.abs(np.sin((y * lines + w * 0.8) * math.pi))
    core = np.clip(1 - s_ / 0.4, 0, 1)
    fade = np.sin(np.clip(x, 0, 1) * math.pi) ** 0.6 * np.sin(np.clip(y, 0, 1) * math.pi) ** 0.4
    a = np.where(core * fade > 0.25, 0.9, np.where(core * fade > 0.08, 0.4, 0.0))
    img = np.ones((T_, T_, 4), dtype=np.float32); img[..., :3] = np.array(tint); img[..., 3] = a
    return save_png(T(name), img)


def tex_turtle(name, T_=128):
    """mini Isobu kopyasi: ust gri kabuk (2 ton + cukur halkalari), ekvator alti kirmizi yaka bandi"""
    import numpy as np
    y, x = np.meshgrid((np.arange(T_) + 0.5) / T_, (np.arange(T_) + 0.5) / T_, indexing='ij')
    n = _noise2(x, y, 6, 4)
    col = np.where((n > 0.5)[..., None], np.array((0.70, 0.69, 0.76)), np.array((0.56, 0.55, 0.63)))
    dim = np.abs(np.sin(x * 40) * np.sin(y * 30))
    col = np.where((dim > 0.96)[..., None], np.array((0.30, 0.29, 0.36)), col)
    col = np.where((y < 0.46)[..., None], np.array((0.70, 0.24, 0.27)), col)
    col = np.where((y < 0.30)[..., None], np.array((0.48, 0.14, 0.17)), col)
    img = np.ones((T_, T_, 4), dtype=np.float32); img[..., :3] = col
    return save_png(T(name), img)


# ====================================================================== sablonlar (Isobu'ya ozgu)
class SeqT(SF.Seq if HAVE_BPY else object):
    """ornek kareleri elle verilen dizi (buyume yogun, bekleme seyrek: tutulan mercan icin az anahtar)"""
    def __init__(self, name, n, ts):
        SF.Seq.__init__(self, name, n, 1)
        self._ts = sorted(set([0, n] + [t for t in ts if 0 <= t <= n]))

    def times(self):
        return self._ts


def dense(*spans):
    out = []
    for a, b, s in spans:
        out += list(range(a, b + 1, s))
    return out


def t_tube(ns, nr):
    """uca kapanan boru: (ns+1) halka x nr + uc kosesi. tube_pts ile konum verilir"""
    vs = [None] * ((ns + 1) * nr + 1)
    fs = []; uvs = []
    for s in range(ns):
        for i in range(nr):
            a = s * nr + i; b = s * nr + (i + 1) % nr
            fs.append((a, b, b + nr, a + nr))
            uvs.append([(i / nr, s / ns), ((i + 1) / nr, s / ns), ((i + 1) / nr, (s + 1) / ns), (i / nr, (s + 1) / ns)])
    tip = (ns + 1) * nr
    for i in range(nr):
        a = ns * nr + i; b = ns * nr + (i + 1) % nr
        fs.append((a, b, tip)); uvs.append([(i / nr, 0.97), ((i + 1) / nr, 0.97), ((i + 0.5) / nr, 1.0)])
    return vs, fs, uvs


def tube_pts(path, radii, nr, lump=None, tip_len=0.6):
    out = []
    n = len(path)
    prev = None
    for k in range(n):
        a = path[max(0, k - 1)]; b = path[min(n - 1, k + 1)]
        Tg = b - a
        if Tg.length < 1e-6:
            Tg = V(0, 0, 1)
        Tg.normalize()
        up = V(1, 0, 0) if abs(Tg.x) < 0.9 else V(0, 1, 0)
        s1 = Tg.cross(up).normalized() if prev is None else (prev - Tg * prev.dot(Tg)).normalized()
        if s1.length < 1e-6:
            s1 = Tg.cross(up).normalized()
        prev = s1
        s2 = Tg.cross(s1)
        for i in range(nr):
            th = 2 * math.pi * i / nr
            r = radii[k] * (lump[k * nr + i] if lump else 1.0)
            out.append(path[k] + (s1 * math.cos(th) + s2 * math.sin(th)) * r)
    a = path[-2] if n > 1 else path[-1] - V(0, 0, 1)
    Tg = (path[-1] - a); Tg = Tg.normalized() if Tg.length > 1e-6 else V(0, 0, 1)
    out.append(path[-1] + Tg * max(0.01, radii[-1] * tip_len * 2))
    return out


def curve(pts, u):
    """parcali dogru yol uzerinde 0..1 konum"""
    if u <= 0:
        return pts[0].copy()
    L = [0.0]
    for i in range(1, len(pts)):
        L.append(L[-1] + (pts[i] - pts[i - 1]).length)
    s = u * L[-1]
    for i in range(1, len(pts)):
        if s <= L[i] or i == len(pts) - 1:
            k = (s - L[i - 1]) / max(1e-6, L[i] - L[i - 1])
            return pts[i - 1].lerp(pts[i], min(1.0, k))
    return pts[-1].copy()


class Coral:
    """dallanan mercan: govde + 2-4 dal + uclarda yumru (Sangosho_2'deki kemik-beyaz yumrulu dal).
    buyume g 0..1: yol ucu ileri uzar (yerden fiskiran), yaricap kalinlasir; dallar govde gectikce cikar."""
    def __init__(self, rnd, base, h, lean, r0, nb=3, ns=5, nr=6):
        self.base = base
        self.ns, self.nr = ns, nr
        up = (V(0, 0, 1) + lean).normalized()
        side = up.cross(V(0, 0, 1)); side = side.normalized() if side.length > 1e-4 else V(1, 0, 0)
        wob = [V(rnd.uniform(-1, 1), rnd.uniform(-1, 1), 0) * h * 0.06 for _ in range(4)]
        self.trunk = [base + up * (h * k / 3.0) + (wob[k] if k else V(0, 0, 0)) for k in range(4)]
        self.r0 = r0
        self.lump_t = [rnd.uniform(0.78, 1.25) for _ in range((ns + 1) * nr)]
        self.branches = []
        for b in range(nb):
            at = rnd.uniform(0.35, 0.85)
            ang = rnd.uniform(0, 6.28)
            d = (V(math.cos(ang), math.sin(ang), 0) * rnd.uniform(0.6, 1.1) + V(0, 0, rnd.uniform(0.5, 1.1))).normalized()
            bl = h * rnd.uniform(0.3, 0.55)
            p0 = curve(self.trunk, at)
            pts = [p0, p0 + d * bl * 0.5 + V(0, 0, bl * 0.12), p0 + d * bl + V(0, 0, bl * 0.35)]
            self.branches.append((at, pts, r0 * rnd.uniform(0.45, 0.65), [rnd.uniform(0.8, 1.2) for _ in range(5 * 5)]))
        self.knob_s = [rnd.uniform(0.9, 1.3) for _ in range(nb + 1)]

    def templates(self):
        out = [t_tube(self.ns, self.nr)]
        for _ in self.branches:
            out.append(t_tube(4, 5))
        for _ in range(len(self.branches) + 1):
            out.append(t_ico(1, 1, seed=len(out), jit=0.2))
        return out

    def pose(self, g, sink=0.0):
        """g: buyume 0..1, sink: yere gomulme metre. Her sablon icin kose listesi"""
        dz = V(0, 0, -sink)
        res = []
        tip = curve(self.trunk, max(g, 0.02))
        path = [curve(self.trunk, max(g, 0.02) * k / self.ns) + dz for k in range(self.ns + 1)]
        rad = [self.r0 * (0.35 + 0.65 * g) * (1 - 0.75 * k / self.ns) + 0.02 for k in range(self.ns + 1)]
        res.append(tube_pts(path, rad, self.nr, self.lump_t))
        tips = [(tip + dz, self.r0 * 0.55 * g)]
        for (at, pts, rb, lump) in self.branches:
            gb = max(0.0, min(1.0, (g - at) / max(0.05, 1 - at))) if g > at else 0.0
            p = [curve(pts, gb * k / 4) + dz for k in range(5)]
            rr = [rb * (0.3 + 0.7 * gb) * (1 - 0.7 * k / 4) + 0.01 for k in range(5)]
            res.append(tube_pts(p, rr, 5, lump))
            tips.append((p[-1], rb * 0.75 * gb))
        for (pp, r), ks, tmp in zip(tips, self.knob_s, range(len(tips))):
            ico = t_ico(1, 1, seed=tmp + 1, jit=0.2)
            res.append(xf(ico[0], pp, scale=max(0.01, r * ks)))
        return res


def add_coral(sq, c, gfn, sfn, m):
    """mercani diziye ekle: gfn(f) buyume, sfn(f) gomulme"""
    tms = c.templates()
    cache = {}

    def at(f):
        if f not in cache:
            cache[f] = c.pose(gfn(f), sfn(f))
        return cache[f]
    for i, tm in enumerate(tms):
        sq.add(tm, (lambda f, i=i: at(f)[i]), m)


def ground_ring(sq, m, z0, r0, r1, f0, f1, w0, segs=48):
    """yerde genisleyen duz halka (sok / su halkasi)"""
    tg = t_grid(segs, 1)

    def ring(f):
        k = 1 - (1 - win(f, f0, f1)) ** 2
        e = (1 - ss(win(f, f1 - 8, f1 + 2))) * (1 if f >= f0 else 0)
        rr = r0 + (r1 - r0) * k; w = w0 * e + 0.001
        out = []
        for j in range(2):
            for i in range(segs + 1):
                a = 2 * math.pi * i / segs
                q = rr + (j - 0.5) * w
                out.append(V(math.cos(a) * q, math.sin(a) * q, z0 + (j - 0.5) * w * 0.12))
        return out
    sq.add(tg, ring, m)


def clods(sq, rnd, m, n, center, sp_rng, t0_rng, sz_rng, cone=1.0, up=None, f_end=None, seed0=0):
    """firlayan toprak / kaya parcalari (balistik, yere inince kalir)"""
    up = up or V(0, 0, 1)
    for i in range(n):
        d = rnd_dir(rnd, cone, up); sp = rnd.uniform(*sp_rng); sz = rnd.uniform(*sz_rng); t0 = rnd.uniform(*t0_rng)
        tm = t_ico(1, 0, seed=seed0 + i, jit=0.35, stretch=(1, rnd.uniform(0.6, 1.3), rnd.uniform(0.5, 0.9)))
        ax = rnd_dir(rnd, 3.2); spin = rnd.uniform(4, 12)
        c0 = center + V(rnd.uniform(-1, 1), rnd.uniform(-1, 1), 0) * 3

        def fn(f, d=d, sp=sp, sz=sz, tm=tm, ax=ax, spin=spin, t0=t0, c0=c0):
            t = max(0.0, (f - t0) / FPS)
            p = c0 + d * sp * t + V(0, 0, -9.8 * 0.5 * t * t) + V(0, 0, 1)
            if p.z < sz * 0.4:
                p.z = sz * 0.4; t = min(t, 0.6)
            vis = 1.0 if f >= t0 else 0.001
            fe = (1 - ss(win(f, f_end - 12, f_end))) if f_end else 1.0
            return xf(tm[0], p, Quaternion(ax, spin * t), sz * vis * fe + 0.001)
        sq.add(tm, fn, m)


# ====================================================================== efekt tanimlari
FX = {}


def fx(name, **info):
    def deco(fn):
        FX[name] = (fn, info)
        return fn
    return deco


def load_probe():
    if os.path.exists(PROBE):
        return json.load(open(PROBE, encoding="utf8"))
    return {}


# ---------------------------------------------------------------- BIJUDAMA (Isobu's_Tailed_Beast_Ball, Bijudama, Bijudama_1)
BEAD_R = ((0.62, 0.07, 0.10), (1.0, 0.62, 0.55))
BEAD_B = ((0.18, 0.46, 0.95), (0.80, 0.94, 1.0))
RIM_ISOBU = (0.92, 0.42, 0.95)


@fx("bijudama_charge", skill="bijudama", anchor="mouth", start="bijudama aksiyonu kare 0", loop=False,
    notes="Isobu's_Tailed_Beast_Ball: agzin onunde mor-siyah girdap topu (r 6 m, kare 6-60), etrafa dagilmis kucuk kirmizi / mavi "
          "chakra boncuklari agiza dogru sarmal ceker; acik mor chakra kivrimlari; 64-72 sikisir (r 2.4), 72-80 yutulur")
def fx_bijudama_charge(col):
    n = 96
    sq = SF.Seq("isobu_bijudama_charge", n)
    rnd = random.Random(301)
    m_r = mat("M_isobd_red", tex_bead("isobd_red", *BEAD_R), emit=1.4)
    m_b = mat("M_isobd_blue", tex_bead("isobd_blue", *BEAD_B), emit=1.6)
    m_c = mat_rim("M_isobd_core", tex_vortex("isobd_core"), rim=RIM_ISOBU, emit=1.0)
    m_w = mat("M_isobd_wisp", tex_streak("isobd_wisp", (0.58, 0.34, 0.92), seed=7, lines=3), emit=1.5, alpha=True)
    # refte boncuklar kucuk ve seyrek, topun cevresine serpili (top yaricapinin ~1/10'u); mavi daha cok
    for i in range(44):
        r0 = rnd.uniform(9, 22); d = rnd_dir(rnd, 2.6, V(0, 1, 0.3).normalized())
        t0 = rnd.uniform(0, 50); dur = rnd.uniform(14, 24)
        spin = rnd.uniform(1.2, 2.4) * rnd.choice((-1, 1)); sz = rnd.uniform(0.35, 0.7)
        tm = t_ico(1, 1, seed=i, jit=0.02)
        ax = d.cross(V(0, 0, 1)).normalized() if abs(d.z) < 0.95 else V(1, 0, 0)

        def fn(f, d=d, r0=r0, t0=t0, dur=dur, spin=spin, sz=sz, tm=tm, ax=ax):
            k = win(f, t0, t0 + dur)
            if f < t0 - 5 or k >= 1 or f > 66:
                return xf(tm[0], V(0, 6, 0), scale=0.001)
            r = r0 * (1 - k ** 1.4) + 6.5 * k
            p = Quaternion(ax, spin * k * math.pi) @ (d * r) + V(0, 6, 0)
            return xf(tm[0], p, scale=sz * win(f, t0 - 5, t0) * (1 - 0.7 * k))
        sq.add(tm, fn, m_b if i % 3 else m_r)
    tm = t_sphere(1.0, 32, 16)

    def core(f):
        g = ss(win(f, 6, 60)) * 6.0
        g = g * (1 - 0.6 * ss(win(f, 64, 72))) * (1 - ss(win(f, 72, 80)))
        c = V(0, 6.0 * (1 - ss(win(f, 72, 80))) + 1.0, 0)
        q = Quaternion(V(0.2, 0.3, 1).normalized(), f * 0.11)
        out = []
        for v in tm[0]:
            w = 1 + 0.05 * math.sin(v.x * 4 + f * 0.6) * math.sin(v.z * 3 - f * 0.4)
            out.append(c + q @ (v * g * w))
        return out
    sq.add(tm, core, m_c)
    for i in range(14):
        a0 = rnd.uniform(0, 6.28); el = rnd.uniform(-0.5, 0.9); r0 = rnd.uniform(10, 16); t0 = rnd.uniform(4, 46)
        tmr = ribbon_topo(10)

        def fn(f, a0=a0, el=el, r0=r0, t0=t0):
            k = win(f, t0, t0 + 18)
            path = []; ws = []
            for j in range(10):
                u = j / 9
                kk = max(0.0, k - 0.3 * u)
                r = r0 * (1 - kk) + 5.5 * kk
                a = a0 + 3.0 * kk
                path.append(V(math.cos(a) * math.cos(el) * r, 6.0 + math.sin(a) * math.cos(el) * r * 0.7, math.sin(el) * r))
                ws.append(0.35 * math.sin(math.pi * u) * math.sin(math.pi * k) + 0.001)
            return ribbon_pts(path, ws)
        sq.add(tmr, fn, m_w)
    return sq.build(col)


@fx("bijudama_shot", skill="bijudama", anchor="mouth -> hedef", start="bijudama aksiyonu kare 95", loop=True,
    notes="ucan top: r 6 m mor-siyah girdap cekirdek (doner) + yorungede 10 kirmizi / mavi boncuk + arkada 6 mor sarmal iz. Oneri hiz 110 m/s")
def fx_bijudama_shot(col):
    n = 20
    sq = SF.Seq("isobu_bijudama_shot", n, step=2)
    rnd = random.Random(303)
    m_c = mat_rim("M_isobds_core", tex_vortex("isobds_core", seed=9), rim=RIM_ISOBU, emit=1.0)
    m_r = mat("M_isobds_red", tex_bead("isobds_red", *BEAD_R), emit=1.4)
    m_b = mat("M_isobds_blue", tex_bead("isobds_blue", *BEAD_B), emit=1.6)
    m_w = mat("M_isobds_trail", tex_streak("isobds_trail", (0.52, 0.28, 0.88), seed=12, lines=4), emit=1.5, alpha=True)
    tm = t_sphere(1.0, 32, 16)

    def core(f):
        ph = 2 * math.pi * f / n
        q = Quaternion(V(0, 1, 0), ph)
        return [q @ (v * 6.0 * (1 + 0.04 * math.sin(v.x * 4 + ph) * math.sin(v.z * 3 + 2 * ph))) for v in tm[0]]
    sq.add(tm, core, m_c)
    for i in range(10):
        tmi = t_ico(1, 1, seed=60 + i, jit=0.02)
        ax = rnd_dir(rnd, 3.2); r = rnd.uniform(7.0, 8.6); ph0 = rnd.uniform(0, 6.28); sz = rnd.uniform(0.4, 0.75)
        b1 = ax.cross(V(0, 0, 1)).normalized() if abs(ax.z) < 0.9 else V(1, 0, 0); b2 = ax.cross(b1)

        def fn(f, r=r, ph0=ph0, sz=sz, b1=b1, b2=b2, tmi=tmi):
            a = ph0 + 2 * math.pi * f / n
            return xf(tmi[0], (b1 * math.cos(a) + b2 * math.sin(a)) * r, scale=sz)
        sq.add(tmi, fn, m_r if i % 3 == 0 else m_b)
    for i in range(6):
        a0 = 2 * math.pi * i / 6; tmr = ribbon_topo(10)

        def fn(f, a0=a0):
            path = []; ws = []
            for j in range(10):
                u = j / 9
                a = a0 + 2 * math.pi * f / n - u * 2.0
                r = 5.2 * (1 - 0.6 * u)
                path.append(V(math.cos(a) * r, -u * 26 - 2, math.sin(a) * r))
                ws.append(1.4 * (1 - u) + 0.04)
            return ribbon_pts(path, ws, up=V(0, 1, 0), cross=True)
        sq.add(tmr, fn, m_w)
    return sq.build(col, loop=True)


@fx("bijudama_blast", skill="bijudama", anchor="carpma noktasi (yer)", start="top hedefe carptiginda", loop=False,
    notes="0-3 mor dort kollu parlama; 2-22 mor kubbe (ic acik eflatun isik yumrulari 40'ta soner, orta pembe-mor, dis koyu mor; R 30 m); "
          "yerde 70 m sok halkasi; su sicramasi (koyu camgobegi) + kahverengi toprak kabarmalari; koyu toprak sutunu; 90 kaya; 24 m krater. "
          "BEYAZ / GRI kalici toz YOK (toz koyu kahve ve su tonunda, 90'da biter). Hasar yaricapi oneri 28 m")
def fx_bijudama_blast(col):
    n = 90
    sq = SF.Seq("isobu_bijudama_blast", n)
    rnd = random.Random(331)
    m_core = mat("M_isobdb_glow", tex_band2("isobdb_glow", (0.86, 0.62, 0.98), (0.74, 0.48, 0.94), seed=12), emit=2.0)
    m_mid = mat("M_isobdb_mid", tex_band2("isobdb_mid", (0.78, 0.36, 0.86), (0.56, 0.22, 0.74), seed=13, alpha=(0.35, 0.65)), emit=1.5, alpha=True)
    m_rim = mat("M_isobdb_rim", tex_band2("isobdb_rim", (0.34, 0.12, 0.50), (0.20, 0.06, 0.32), seed=14, alpha=(0.2, 0.55)), emit=0.9, alpha=True)
    m_fl = mat("M_isobdb_flash", tex_streak("isobdb_flash", (0.90, 0.70, 1.0), seed=15, lines=1), emit=3.0, alpha=True)
    m_sh = mat("M_isobdb_shock", tex_streak("isobdb_shock", (0.66, 0.42, 0.86), seed=16, lines=3), emit=1.3, alpha=True)
    m_sp = mat("M_isobdb_spray", tex_water("isobdb_spray", (0.10, 0.26, 0.32), (0.16, 0.38, 0.44), (0.40, 0.62, 0.66), seed=17))
    m_d = mat("M_isobdb_earth", tex_earth("isobdb_earth", (0.40, 0.31, 0.23), (0.27, 0.20, 0.15), (0.50, 0.40, 0.29), seed=18))
    m_col = mat("M_isobdb_column", tex_earth("isobdb_column", (0.30, 0.24, 0.22), (0.20, 0.16, 0.15), (0.38, 0.31, 0.27), seed=19))
    m_rk = mat("M_isobdb_rock", tex_earth("isobdb_rock", (0.36, 0.33, 0.31), (0.22, 0.20, 0.19), (0.46, 0.42, 0.38), seed=20))
    m_cr = mat("M_isobdb_crater", tex_earth("isobdb_crater", (0.22, 0.18, 0.16), (0.14, 0.11, 0.10), (0.30, 0.25, 0.21), seed=21))
    R = 30.0

    def grow(f):
        return 1 - (1 - win(f, 2, 22)) ** 2.4

    def fade(f):
        return 1 - ss(win(f, 42, 68))
    for k in range(4):
        tmr = ribbon_topo(9)
        a = k * math.pi / 2 + math.pi / 4

        def fn(f, a=a, k=k):
            e = (1 - win(f, 0, 4)) if f <= 4 else 0.0
            Ln = (38 if k % 2 == 0 else 26) * (0.6 + 0.4 * win(f, 0, 2))
            d = V(math.cos(a), 0, math.sin(a))
            path = [V(0, 0, 9) + d * (Ln * (j / 8 - 0.5) * 2) for j in range(9)]
            return ribbon_pts(path, [2.0 * e * (1 - abs(j / 4 - 1)) ** 2.5 + 0.001 for j in range(9)], up=V(0, 1, 0))
        sq.add(tmr, fn, m_fl)
    tiers = ((14, 0.40, (9, 13), m_core, 0.0), (16, 0.80, (6, 9), m_mid, 0.05), (22, 1.0, (4.5, 7), m_rim, 0.12))
    for ti, (cnt, rf, rr_, m, lag) in enumerate(tiers):
        for i in range(cnt):
            d = rnd_dir(rnd, 1.5, V(0, 0, 1)); d.z = abs(d.z) * 0.85 + 0.1; d.normalize()
            rr = rnd.uniform(*rr_); ph = rnd.uniform(0, 6.28)
            tm = t_ico(1, 2, seed=100 + ti * 50 + i, jit=0.06)

            def fn(f, d=d, rr=rr, ph=ph, tm=tm, rf=rf, lag=lag, ti=ti):
                g = grow(f - lag * 20)
                fd = fade(f - ti * 4) if ti else (1 - ss(win(f, 26, 42)))
                s_ = rr * (0.12 + 0.88 * g) * (1 + 0.08 * math.sin(f * 0.4 + ph)) * fd + 0.001
                c = d * (R * rf * g * (0.85 + 0.15 * fd)) + V(0, 0, -4 * (1 - fd))
                return xf(tm[0], c, Quaternion(V(0, 0, 1), f * 0.012 + ph), s_)
            sq.add(tm, fn, m)
    ground_ring(sq, m_sh, 0.5, 6, 72, 3, 28, 6.0)
    # su sicramasi: kubbe tabanindan disa-yukari koyu camgobegi yumrular (Isobu suyu), 70'te cokup biter
    for i in range(36):
        a = 2 * math.pi * i / 36 + rnd.uniform(-0.05, 0.05); rmax = rnd.uniform(44, 62); sz = rnd.uniform(3.0, 5.5)
        hmax = rnd.uniform(10, 22)
        tm = t_ico(1, 2, seed=400 + i, jit=0.25)

        def fn(f, a=a, rmax=rmax, sz=sz, tm=tm, hmax=hmax):
            k = 1 - (1 - win(f, 6, 46)) ** 2.0
            r = 14 + (rmax - 14) * k
            h = hmax * math.sin(math.pi * min(1.0, win(f, 6, 52)))
            s_ = sz * (0.3 + 0.8 * ss(win(f, 6, 20))) * (1 - ss(win(f, 50, 70))) + 0.001
            return xf(tm[0], V(math.cos(a) * r, math.sin(a) * r, s_ * 0.4 + h), scale=(s_ * 0.8, s_ * 0.8, s_ * 1.4))
        sq.add(tm, fn, m_sp)
    # toprak kabarmalari (yer halkasi, koyu kahve)
    for i in range(40):
        a = 2 * math.pi * i / 40 + rnd.uniform(-0.05, 0.05); rmax = rnd.uniform(40, 58); sz = rnd.uniform(3.5, 6.5)
        tm = t_ico(1, 2, seed=500 + i, jit=0.22)

        def fn(f, a=a, rmax=rmax, sz=sz, tm=tm):
            k = 1 - (1 - win(f, 8, 70)) ** 2.0
            r = 12 + (rmax - 12) * k
            s_ = sz * (0.3 + 0.9 * ss(win(f, 8, 24))) * (1 - ss(win(f, 64, 88))) + 0.001
            return xf(tm[0], V(math.cos(a) * r, math.sin(a) * r, s_ * 0.5 + 5 * k), scale=(s_ * 1.3, s_ * 1.3, s_ * 0.8))
        sq.add(tm, fn, m_d)
    for i in range(18):
        u = i / 17; a = rnd.uniform(0, 6.28); off = rnd.uniform(0, 6); sz = rnd.uniform(6, 9) * (1.3 if u > 0.75 else 1.0)
        tm = t_ico(1, 2, seed=600 + i, jit=0.2)

        def fn(f, u=u, a=a, off=off, sz=sz, tm=tm):
            k = ss(win(f, 26 + 10 * u, 66))
            h = 10 + 46 * u * k
            spread = off + (18 * k if u > 0.75 else 0)
            s_ = sz * k * (1 - ss(win(f, 70, 88))) + 0.001
            return xf(tm[0], V(math.cos(a) * spread, math.sin(a) * spread, h), scale=s_)
        sq.add(tm, fn, m_col)
    clods(sq, rnd, m_rk, 90, V(0, 0, 0), (16, 46), (4, 10), (0.4, 1.8), cone=1.2, f_end=90, seed0=200)
    tg = t_grid(40, 8)

    def crater(f):
        k = ss(win(f, 28, 46))
        out = []
        for j in range(9):
            v = j / 8
            for i in range(41):
                a = 2 * math.pi * i / 40
                r = 24 * v * (0.3 + 0.7 * k) + 0.01
                z = 0.12 + (1.1 * math.exp(-((v - 0.92) / 0.07) ** 2)) * k
                out.append(V(math.cos(a) * r * (1 + 0.05 * math.sin(a * 6)), math.sin(a) * r, z if k > 0.01 else -0.5))
        return out
    sq.add(tg, crater, m_cr)
    return sq.build(col)


# ---------------------------------------------------------------- SANGOSHO (Sangosho, Sangosho_2): yerden fiskiran mercan, hedefi kapan
@fx("sango", skill="sango", anchor="root (canavar konumu, +Y ileri, yerde)", start="sk_sango kare 24", loop=False,
    notes="Sangosho_2: kemik-beyazi yumrulu dallanan mercan. On ayaklarin onunden (y 46) hedefe (y ~120) dogru 13 mercan kumesi sirayla "
          "fiskirir (0-30); uc noktada 9 mercan ice egik kafes olarak kapanir (hedef tuzagi, 22-40). 40-200 mercan duvari olarak kalir, 200-230 "
          "yere gomulur. Oyun: tuzak yaricapi ~12 m (kafes merkezi y 120), duvar engel; kafes merkezi uzakligi = hedef uzakligi (fx_k ile)")
def fx_sango(col):
    n = 230
    sq = SeqT("isobu_sango", n, dense((0, 44, 2), (60, 200, 35), (204, 230, 3)))
    rnd = random.Random(401)
    m = mat("M_isosg_coral", tex_coral("isosg_coral", seed=3))
    m_e = mat("M_isosg_earth", tex_earth("isosg_earth", (0.42, 0.34, 0.26), (0.29, 0.22, 0.17), (0.52, 0.42, 0.31), seed=4))
    sink = lambda f: 26.0 * ss(win(f, 200, 230))
    for k in range(13):
        u = k / 12; y = 46 + 70 * u; t0 = 2 * k
        for j in range(rnd.randint(2, 3)):
            x = rnd.uniform(-6, 6) * (0.5 + u)
            h = rnd.uniform(9, 16) * (0.8 + 0.4 * u)
            lean = V(rnd.uniform(-0.3, 0.3), rnd.uniform(0.1, 0.45), 0)
            c = Coral(rnd, V(x, y + rnd.uniform(-2, 2), -0.5), h, lean, rnd.uniform(1.2, 1.9), nb=rnd.randint(2, 3))
            add_coral(sq, c, (lambda f, t0=t0 + j: 1 - (1 - win(f, t0, t0 + 9)) ** 2.2), sink, m)
    # kafes: hedef cevresinde ice egik dokuz mercan
    for k in range(9):
        a = 2 * math.pi * k / 9 + rnd.uniform(-0.1, 0.1)
        b = V(math.cos(a) * 12, 120 + math.sin(a) * 12, -0.5)
        inward = (V(0, 120, 0) - V(b.x, b.y, 0)).normalized() * 0.75
        c = Coral(rnd, b, rnd.uniform(18, 24), inward, 1.8, nb=2)
        t0 = 22 + rnd.uniform(0, 6)
        add_coral(sq, c, (lambda f, t0=t0: 1 - (1 - win(f, t0, t0 + 12)) ** 2.5), sink, m)
    clods(sq, rnd, m_e, 40, V(0, 80, 0), (6, 16), (0, 30), (0.6, 1.6), cone=0.7, f_end=200, seed0=40)
    return sq.build(col)


# ---------------------------------------------------------------- SHELL ROLL (Storm Revolution: kabukla yuvarlanma)
@fx("shell_roll_spin", skill="shell_roll", anchor="hips (govdeyle doner degil: govde merkezinde, dunya yonunde)", start="sk_shell_roll kare 14-84 arasi dongu", loop=True,
    notes="kabugun cevresinde iki yanda su-girdap serit cemberleri (donus yonunde), altinda geriye sacilan toprak parcalari ve "
          "yerde kazinan iki koyu iz seridi. Kok yerinde; oyun govdeyi ileri iter (~45 m/s), toprak geriye sacilir.")
def fx_shell_roll(col):
    n = 16
    sq = SF.Seq("isobu_shell_roll_spin", n, step=1)
    rnd = random.Random(501)
    m_w = mat("M_isosr_whorl", tex_streak("isosr_whorl", (0.42, 0.66, 0.78), seed=5, lines=3), emit=0.8, alpha=True)
    m_e = mat("M_isosr_earth", tex_earth("isosr_earth", (0.42, 0.33, 0.25), (0.28, 0.21, 0.16), (0.52, 0.42, 0.31), seed=6))
    m_g = mat("M_isosr_gouge", tex_earth("isosr_gouge", (0.26, 0.20, 0.16), (0.18, 0.14, 0.11), (0.34, 0.27, 0.21), seed=7))
    # donme yonu: one takla = X ekseni etrafinda (ust one, alt geriye)
    for i in range(10):
        side = -1 if i % 2 else 1
        x = side * rnd.uniform(26, 31); r = rnd.uniform(0.6, 0.8) * ROLL_R; a0 = rnd.uniform(0, 6.28); span = rnd.uniform(1.4, 2.4)
        tmr = ribbon_topo(14)

        def fn(f, x=x, r=r, a0=a0, span=span):
            ph = a0 - 2 * math.pi * f / n
            path = []; ws = []
            for j in range(14):
                u = j / 13
                a = ph + span * u
                path.append(V(x, math.cos(a) * r, math.sin(a) * r))
                ws.append(1.6 * math.sin(math.pi * u) + 0.02)
            return ribbon_pts(path, ws, up=V(1, 0, 0))
        sq.add(tmr, fn, m_w)
    for i in range(28):
        x = rnd.uniform(-16, 16); t0 = rnd.uniform(0, n); sz = rnd.uniform(0.6, 1.6)
        vy = rnd.uniform(-60, -35); vz = rnd.uniform(12, 24)
        tm = t_ico(1, 0, seed=700 + i, jit=0.35)

        def fn(f, x=x, t0=t0, sz=sz, vy=vy, vz=vz, tm=tm):
            t = ((f - t0) % n) / FPS
            p = V(x, -4 + vy * t, -HIPS_Z + 1.0 + vz * t - 4.9 * t * t)
            return xf(tm[0], p, Quaternion(V(1, 0, 0), t * 9), sz * (1 - (t * FPS / n) ** 2) + 0.001)
        sq.add(tm, fn, m_e)
    for side in (-1, 1):
        tg = t_grid(12, 1)

        def gouge(f, side=side):
            out = []
            off = (f / n) * 12.0
            for j in range(2):
                for i in range(13):
                    y = -i * 6.0 + off % 6.0
                    out.append(V(side * (8 + j * 3.2) + 0.4 * math.sin(i + f * 0.3), y, -HIPS_Z + 0.15))
            return out
        sq.add(tg, gouge, m_g)
    return sq.build(col, loop=True)


# ---------------------------------------------------------------- KIRIGAKURE / GENJUTSU SISI (Hiding_in_Mist_Technique, Mei_obscures_the_Rinnegan)
@fx("kiri_genjutsu", skill="kiri_genjutsu", anchor="root (yerde)", start="sk_kiri_genjutsu kare 20", loop=False,
    notes="agizdan ve kabuk kenarindan cikan sis: 46 yassi saydam sis tutami agizdan one, kabuktan cevreye yayilir (0-80), r 90 m'ye "
          "acilir; kirli lavanta-gri (anime ref: soluk gri sis). Sonra kiri_genjutsu_loop. Oyun: sis icinde hedef isaretlenemez / genjutsu")
def fx_kiri(col):
    n = 90
    sq = SF.Seq("isobu_kiri_genjutsu", n, step=3)
    rnd = random.Random(601)
    m1 = mat("M_isokg_mist", tex_mist("isokg_mist", (0.78, 0.78, 0.84), seed=3), emit=0.4, alpha=True)
    m2 = mat("M_isokg_mist2", tex_mist("isokg_mist2", (0.66, 0.66, 0.76), seed=4), emit=0.3, alpha=True)
    for i in range(46):
        from_mouth = i < 14
        a = rnd.uniform(-0.6, 0.6) + math.pi / 2 if from_mouth else rnd.uniform(0, 6.28)
        rmax = rnd.uniform(40, 90); t0 = rnd.uniform(0, 30) if from_mouth else rnd.uniform(8, 40)
        sz = rnd.uniform(14, 24); hz = rnd.uniform(5, 16)
        src = V(*MGEO.get("mouth_front", (0, 44, 12))) if from_mouth else V(math.cos(a) * 24, -6 + math.sin(a) * 30, float(MGEO.get("rim_z", 10.0)) - 2.0)
        tm = t_ico(1, 2, seed=800 + i, jit=0.3)
        rot0 = rnd.uniform(0, 6.28)

        def fn(f, a=a, rmax=rmax, t0=t0, sz=sz, hz=hz, src=src, tm=tm, rot0=rot0):
            k = 1 - (1 - win(f, t0, t0 + 50)) ** 2
            p = src.lerp(V(math.cos(a) * rmax, math.sin(a) * rmax, hz), k)
            s_ = sz * (0.15 + 0.85 * k) * (1 if f >= t0 else 0.01) + 0.01
            return xf(tm[0], p, Quaternion(V(0, 0, 1), rot0 + f * 0.01), (s_, s_, s_ * 0.38))
        sq.add(tm, fn, m1 if i % 3 else m2)
    return sq.build(col)


@fx("kiri_genjutsu_loop", skill="kiri_genjutsu", anchor="root (yerde)", start="kiri_genjutsu bitince surekli (oyun suresince)", loop=True,
    notes="sis halkasi dongusu: 30 tutam canavar cevresinde yavasca doner ve kabarir (r 40-90 m)")
def fx_kiri_loop(col):
    n = 60
    sq = SF.Seq("isobu_kiri_genjutsu_loop", n, step=3)
    rnd = random.Random(603)
    m1 = mat("M_isokgl_mist", tex_mist("isokgl_mist", (0.78, 0.78, 0.84), seed=5), emit=0.4, alpha=True)
    for i in range(30):
        a0 = rnd.uniform(0, 6.28); r = rnd.uniform(40, 90); sz = rnd.uniform(16, 26); hz = rnd.uniform(5, 16); ph = rnd.uniform(0, 6.28)
        tm = t_ico(1, 2, seed=900 + i, jit=0.3)

        def fn(f, a0=a0, r=r, sz=sz, hz=hz, ph=ph, tm=tm):
            t = 2 * math.pi * f / n
            a = a0 + 0.12 * math.sin(t + ph)
            s_ = sz * (1 + 0.12 * math.sin(t + ph))
            return xf(tm[0], V(math.cos(a) * r, math.sin(a) * r, hz + 2 * math.sin(t + ph)), Quaternion(V(0, 0, 1), a), (s_, s_, s_ * 0.38))
        sq.add(tm, fn, m1)
    return sq.build(col, loop=True)


# ---------------------------------------------------------------- SANGO MORI (kaynak yok: isobu_sango_mori_story.md)
@fx("sango_mori", skill="sango_mori", anchor="hedef (yerde)", start="sk_sango_mori kare 30", loop=False,
    notes="hedef merkezli altin oran sarmali uzerinde 34 mercan agaci iceriden disa sirayla fiskirir (0-80, r 6-62 m, boy 10-34 m, "
          "iceridekiler daha uzun); zeminde sarmal catlak; 80-210 orman olarak kalir, 210-240 gomulur. Oyun: icindekiler yavaslar / sikisir")
def fx_sango_mori(col):
    n = 240
    sq = SeqT("isobu_sango_mori", n, dense((0, 84, 3), (100, 210, 55), (214, 240, 4)))
    rnd = random.Random(701)
    m = mat("M_isosm_coral", tex_coral("isosm_coral", seed=11))
    m_c = mat("M_isosm_crack", tex_earth("isosm_crack", (0.20, 0.15, 0.13), (0.12, 0.09, 0.08), (0.28, 0.22, 0.18), seed=12))
    sink = lambda f: 40.0 * ss(win(f, 210, 240))
    N = 34
    for k in range(N):
        u = k / (N - 1)
        a = k * 2.39996
        r = 6 + 56 * math.sqrt(u)
        b = V(math.cos(a) * r, math.sin(a) * r, -0.5)
        h = 34 - 22 * u + rnd.uniform(-3, 3)
        lean = (V(b.x, b.y, 0).normalized() * 0.25 + V(-math.sin(a), math.cos(a), 0) * 0.2)
        c = Coral(rnd, b, h, lean, 1.6 + 1.4 * (1 - u), nb=3 if k % 2 else 2)
        t0 = 70 * u
        add_coral(sq, c, (lambda f, t0=t0: 1 - (1 - win(f, t0, t0 + 14)) ** 2.4), sink, m)
    tg = t_grid(90, 1)

    def crack(f):
        k = win(f, 0, 76)
        out = []
        for j in range(2):
            for i in range(91):
                u = i / 90 * k
                a = u * 4 * math.pi; r = 4 + 58 * u
                w = (1.4 * (1 - u) + 0.2) * (j - 0.5)
                d = V(math.cos(a), math.sin(a), 0)
                out.append(d * (r + w) + V(0, 0, 0.12 if k > 0.01 else -0.4))
        return out
    sq.add(tg, crack, m_c)
    return sq.build(col)


# ---------------------------------------------------------------- SUIRO KYUDAN (kaynak yok: isobu_suiro_kyudan_story.md)
@fx("suiro_kyudan_shot", skill="suiro_kyudan", anchor="mouth -> hedef", start="sk_suiro_kyudan kare 18", loop=True,
    notes="ucan su kuresi r 4.5 m: dalgali saydam yuzey + icinde donen kopuk bandi + arkada su damlasi izi. Oneri hiz 90 m/s")
def fx_suiro_shot(col):
    n = 16
    sq = SF.Seq("isobu_suiro_kyudan_shot", n, step=2)
    rnd = random.Random(801)
    m_s = mat("M_isosk_water", tex_water("isosk_water", (0.10, 0.36, 0.52), (0.20, 0.52, 0.68), (0.62, 0.84, 0.90), seed=3, alpha=(0.55, 0.8)), emit=0.5, alpha=True)
    m_d = mat("M_isosk_drop", tex_water("isosk_drop", (0.16, 0.44, 0.60), (0.26, 0.58, 0.72), (0.60, 0.84, 0.92), seed=4))
    tm = t_sphere(1.0, 24, 12)

    def sph(f):
        t = 2 * math.pi * f / n
        return [v * 4.5 * (1 + 0.07 * math.sin(v.x * 5 + t) * math.sin(v.y * 4 - t)) for v in tm[0]]
    sq.add(tm, sph, m_s)
    for i in range(14):
        t0 = rnd.uniform(0, n); off = V(rnd.uniform(-2, 2), 0, rnd.uniform(-2, 2)); sz = rnd.uniform(0.35, 0.8)
        tmi = t_ico(1, 1, seed=30 + i, jit=0.1)

        def fn(f, t0=t0, off=off, sz=sz, tmi=tmi):
            k = ((f - t0) % n) / n
            return xf(tmi[0], off * (1 + k) + V(0, -5 - 18 * k, -3 * k * k), scale=(sz * (1 - k) + 0.01, sz * 1.8 * (1 - k) + 0.01, sz * (1 - k) + 0.01))
        sq.add(tmi, fn, m_d)
    return sq.build(col, loop=True)


@fx("suiro_kyudan_prison", skill="suiro_kyudan", anchor="hedef (hedefin gogus yuksekligi)", start="kure hedefe vardiginda (sk_suiro_kyudan ~kare 24)", loop=False,
    notes="0-8 su hedefi sarar (r 3 -> 12 m), 8-28 hapis: kure icinde donen akintilar + yukselen kabarciklar (hedef havada tutulur, nefessiz hasar), "
          "28 Isobu cenesini kapatir -> 28-34 kure siser, 34-64 patlar: 70 su parcasi disa sacilir, yerde 50 m su halkasi. Patlama hasari 28-34")
def fx_suiro_prison(col):
    n = 64
    sq = SF.Seq("isobu_suiro_kyudan_prison", n, step=2)
    rnd = random.Random(803)
    m_s = mat("M_isoskp_water", tex_water("isoskp_water", (0.08, 0.32, 0.48), (0.18, 0.48, 0.64), (0.60, 0.82, 0.90), seed=5, alpha=(0.45, 0.72)), emit=0.5, alpha=True)
    m_c = mat("M_isoskp_current", tex_streak("isoskp_current", (0.55, 0.80, 0.90), seed=6, lines=4), emit=0.8, alpha=True)
    m_d = mat("M_isoskp_drop", tex_water("isoskp_drop", (0.14, 0.42, 0.58), (0.24, 0.56, 0.72), (0.60, 0.84, 0.92), seed=7))
    m_r = mat("M_isoskp_ring", tex_streak("isoskp_ring", (0.40, 0.66, 0.80), seed=8, lines=3), emit=0.6, alpha=True)
    tm = t_sphere(1.0, 32, 16)

    def sph(f):
        r = 3 + 9 * ss(win(f, 0, 8)) + 2.5 * ss(win(f, 28, 34))
        on = 1.0 - ss(win(f, 34, 38))
        t = f * 0.4
        return [v * (r * on + 0.01) * (1 + 0.05 * math.sin(v.x * 4 + t) * math.sin(v.z * 3 - t) + 0.08 * win(f, 28, 34) * math.sin(v.y * 9 + t * 3)) for v in tm[0]]
    sq.add(tm, sph, m_s)
    for i in range(8):
        ax = rnd_dir(rnd, 3.2); r = rnd.uniform(6, 10); a0 = rnd.uniform(0, 6.28)
        b1 = ax.cross(V(0, 0, 1)).normalized() if abs(ax.z) < 0.9 else V(1, 0, 0); b2 = ax.cross(b1)
        tmr = ribbon_topo(12)

        def fn(f, r=r, a0=a0, b1=b1, b2=b2, ax=ax):
            on = ss(win(f, 4, 10)) * (1 - ss(win(f, 30, 35)))
            path = []; ws = []
            for j in range(12):
                u = j / 11
                a = a0 + f * 0.35 + u * 2.2
                path.append((b1 * math.cos(a) + b2 * math.sin(a)) * r)
                ws.append(0.9 * math.sin(math.pi * u) * on + 0.005)
            return ribbon_pts(path, ws, up=ax)
        sq.add(tmr, fn, m_c)
    for i in range(16):
        x = V(rnd.uniform(-7, 7), rnd.uniform(-7, 7), 0); t0 = rnd.uniform(6, 22); sz = rnd.uniform(0.3, 0.7)
        tmi = t_ico(1, 1, seed=50 + i, jit=0.05)

        def fn(f, x=x, t0=t0, sz=sz, tmi=tmi):
            k = win(f, t0, t0 + 10)
            vis = 1 if (t0 <= f < t0 + 10 and f < 30) else 0.001
            return xf(tmi[0], x * (1 - 0.3 * k) + V(0, 0, -8 + 16 * k), scale=sz * vis)
        sq.add(tmi, fn, m_s)
    for i in range(70):
        d = rnd_dir(rnd, 3.2); sp = rnd.uniform(18, 40); sz = rnd.uniform(0.8, 2.2)
        tmi = t_ico(1, 1, seed=100 + i, jit=0.25)

        def fn(f, d=d, sp=sp, sz=sz, tmi=tmi):
            if f < 34:
                return xf(tmi[0], d * 10, scale=0.001)
            t = (f - 34) / FPS
            p = d * (11 + sp * t) + V(0, 0, -9.8 * 0.5 * t * t * 2)
            s_ = sz * (1 - ss(win(f, 48, 64))) + 0.001
            dv = (d * sp + V(0, 0, -19.6 * t)).normalized()
            q = V(0, 0, 1).rotation_difference(dv)
            return xf(tmi[0], p, q, (s_ * 0.7, s_ * 0.7, s_ * 1.8))
        sq.add(tmi, fn, m_d)
    tg = t_grid(48, 1)

    def ring(f):
        k = 1 - (1 - win(f, 34, 60)) ** 2
        e = (1 - ss(win(f, 54, 64))) * (1 if f >= 34 else 0)
        rr = 6 + 44 * k; w = 5 * e + 0.001
        out = []
        for j in range(2):
            for i in range(49):
                a = 2 * math.pi * i / 48
                out.append(V(math.cos(a) * (rr + (j - 0.5) * w), math.sin(a) * (rr + (j - 0.5) * w), -11.5 + j * w * 0.3))
        return out
    sq.add(tg, ring, m_r)
    return sq.build(col)


# ---------------------------------------------------------------- CHODAN KORO (kaynak yok: isobu_chodan_koro_story.md)
@fx("chodan_koro_impact", skill="chodan_koro", anchor="root (canavar konumu, yerde)", start="sk_chodan_koro kare 42 (kabuk yere carpar)", loop=False,
    notes="kabuk sirti yere vurdugunda: 0-6 yerde 80 m sok halkasi + catlak yildizi; 2-14 kabugun cevresinde iki halka halinde 22 mercan "
          "dikeni disa egik patlar (r 26-46 m, boy 14-26 m); 70 toprak parcasi; 14-60 dikenler durur, 60-90 gomulur. Hasar yaricapi oneri 46 m")
def fx_chodan(col):
    n = 90
    sq = SeqT("isobu_chodan_koro_impact", n, dense((0, 20, 1), (22, 60, 4), (62, 90, 3)))
    rnd = random.Random(901)
    m = mat("M_isock_coral", tex_coral("isock_coral", seed=21))
    m_sh = mat("M_isock_shock", tex_streak("isock_shock", (0.82, 0.70, 0.56), seed=22, lines=2), emit=0.9, alpha=True)
    m_e = mat("M_isock_earth", tex_earth("isock_earth", (0.42, 0.33, 0.25), (0.28, 0.21, 0.16), (0.52, 0.42, 0.31), seed=23))
    m_cr = mat("M_isock_crack", tex_earth("isock_crack", (0.20, 0.15, 0.13), (0.12, 0.09, 0.08), (0.28, 0.22, 0.18), seed=24))
    ground_ring(sq, m_sh, 0.6, 20, 82, 0, 18, 7.0)
    sink = lambda f: 30.0 * ss(win(f, 60, 90))
    for k in range(22):
        ring_ = k % 2
        a = 2 * math.pi * k / 22 + rnd.uniform(-0.06, 0.06)
        r = (26 if ring_ == 0 else 38) + rnd.uniform(-2, 4)
        b = V(math.cos(a) * r, -6 + math.sin(a) * r * 1.15, -0.5)
        out = V(math.cos(a), math.sin(a), 0) * 0.55
        c = Coral(rnd, b, rnd.uniform(14, 20) + 6 * ring_, out, 1.7 + 0.4 * ring_, nb=2)
        t0 = 2 + 4 * ring_ + rnd.uniform(0, 3)
        add_coral(sq, c, (lambda f, t0=t0: 1 - (1 - win(f, t0, t0 + 7)) ** 3), sink, m)
    for k in range(8):
        a = 2 * math.pi * k / 8 + rnd.uniform(-0.2, 0.2); tg = t_grid(10, 1)
        L = rnd.uniform(40, 60)

        def crack(f, a=a, L=L):
            kk = ss(win(f, 0, 8)) * (1 - ss(win(f, 70, 90)))
            out = []
            for j in range(2):
                for i in range(11):
                    u = i / 10
                    r = 18 + L * u * kk
                    aa = a + 0.08 * math.sin(i * 1.7)
                    w = (1.2 * (1 - u) + 0.1) * (j - 0.5)
                    out.append(V(math.cos(aa) * r - math.sin(aa) * w, -6 + math.sin(aa) * r + math.cos(aa) * w, 0.14 if kk > 0.01 else -0.4))
            return out
        sq.add(tg, crack, m_cr)
    clods(sq, rnd, m_e, 70, V(0, -6, 0), (18, 40), (0, 6), (0.6, 2.0), cone=1.0, f_end=90, seed0=300)
    return sq.build(col)


# ---------------------------------------------------------------- DAIKAISUIDAN (kaynak yok: isobu_daikaisuidan_story.md)
@fx("daikaisuidan_shot", skill="daikaisuidan", anchor="mouth -> hedef", start="sk_daikaisuidan kare 28", loop=True,
    notes="agizdan cikan dev su kutlesi: one sivri, arkaya uzayan damla bicimli dalgali kutle (on yaricap 8 m, boy 30 m) + iki yanda "
          "akan su seritleri + geriye kopan damlalar. Oneri hiz 80 m/s; hedefte daikaisuidan_wave")
def fx_daikai_shot(col):
    n = 20
    sq = SF.Seq("isobu_daikaisuidan_shot", n, step=2)
    rnd = random.Random(1001)
    m_s = mat("M_isodk_mass", tex_water("isodk_mass", (0.06, 0.26, 0.42), (0.14, 0.42, 0.60), (0.58, 0.82, 0.90), seed=3, streak=6), emit=0.3)
    m_f = mat("M_isodk_flow", tex_streak("isodk_flow", (0.50, 0.76, 0.88), seed=4, lines=5), emit=0.6, alpha=True)
    m_d = mat("M_isodk_drop", tex_water("isodk_drop", (0.12, 0.38, 0.56), (0.22, 0.52, 0.70), (0.60, 0.84, 0.92), seed=5))
    tm = t_sphere(1.0, 28, 14)

    def mass(f):
        t = 2 * math.pi * f / n
        out = []
        for v in tm[0]:
            ylen = 9.0 if v.y > 0 else 26.0 * (1 + 0.06 * math.sin(t + v.x * 3))
            sc = 1 - 0.55 * max(0.0, -v.y) ** 1.5
            w = 1 + 0.08 * math.sin(v.x * 5 + t * 2) * math.sin(v.z * 4 - t) + 0.05 * math.sin(v.y * 8 + t * 3)
            out.append(V(v.x * 8 * sc * w, v.y * ylen, v.z * 7 * sc * w))
        return out
    sq.add(tm, mass, m_s)
    for i in range(8):
        a0 = 2 * math.pi * i / 8; tmr = ribbon_topo(12)

        def fn(f, a0=a0):
            path = []; ws = []
            for j in range(12):
                u = j / 11
                a = a0 + 2 * math.pi * f / n + u * 1.4
                r = 8.4 * (1 - 0.55 * u)
                path.append(V(math.cos(a) * r, 4 - u * 34, math.sin(a) * r * 0.9))
                ws.append(1.2 * (1 - u) + 0.04)
            return ribbon_pts(path, ws, up=V(0, 1, 0), cross=True)
        sq.add(tmr, fn, m_f)
    for i in range(18):
        t0 = rnd.uniform(0, n); a = rnd.uniform(0, 6.28); sz = rnd.uniform(0.6, 1.4); vr = rnd.uniform(4, 10)
        tmi = t_ico(1, 1, seed=40 + i, jit=0.15)

        def fn(f, t0=t0, a=a, sz=sz, vr=vr, tmi=tmi):
            k = ((f - t0) % n) / n
            r = 6 + vr * k
            return xf(tmi[0], V(math.cos(a) * r, -14 - 30 * k, math.sin(a) * r - 6 * k * k), scale=sz * (1 - k) + 0.01)
        sq.add(tmi, fn, m_d)
    return sq.build(col, loop=True)


@fx("daikaisuidan_wave", skill="daikaisuidan", anchor="carpma noktasi (yer), +Y = atis yonu", start="su kutlesi hedefe vardiginda", loop=False,
    notes="carpmada su kutlesi yere yayilip 70 m genis hilal dalgaya doner: 0-10 kubbe sicrama, 6-60 dalga duvari (boy 16 m, kopuklu tepe) "
          "ileri 70 m yuruyup kivrilarak coker, yerde islak iz. Dalga oyuncuyu geri iter")
def fx_daikai_wave(col):
    n = 72
    sq = SF.Seq("isobu_daikaisuidan_wave", n, step=2)
    rnd = random.Random(1003)
    m_w = mat("M_isodkw_wave", tex_water("isodkw_wave", (0.06, 0.26, 0.42), (0.14, 0.42, 0.60), (0.58, 0.82, 0.90), seed=6, streak=10), emit=0.3)
    m_c = mat("M_isodkw_crest", tex_water("isodkw_crest", (0.40, 0.66, 0.78), (0.56, 0.80, 0.88), (0.76, 0.90, 0.94), seed=7, alpha=(0.6, 0.9)), emit=0.5, alpha=True)
    m_wet = mat("M_isodkw_wet", tex_water("isodkw_wet", (0.08, 0.20, 0.26), (0.12, 0.26, 0.32), (0.20, 0.36, 0.42), seed=8, alpha=(0.35, 0.6)), alpha=True)
    m_d = mat("M_isodkw_drop", tex_water("isodkw_drop", (0.12, 0.38, 0.56), (0.22, 0.52, 0.70), (0.60, 0.84, 0.92), seed=9))
    NU, NV = 30, 10
    tg = t_grid(NU, NV)

    def wave(f):
        k = win(f, 4, 60)
        front = 6 + 70 * (1 - (1 - k) ** 1.6)
        hmax = 16 * math.sin(math.pi * min(1.0, win(f, 2, 64))) + 0.1
        curl = ss(win(f, 30, 60))
        out = []
        for j in range(NV + 1):
            v = j / NV
            for i in range(NU + 1):
                u = i / NU
                a = (u - 0.5) * 1.6
                prof_h = hmax * (1 - abs(u - 0.5) * 1.1) * math.sin(math.pi * 0.5 * v) ** 0.8
                fwd = front - 10 * (1 - v) + curl * 9 * v ** 2
                r = fwd
                z = prof_h * (1 - 0.35 * curl * v ** 3) + 0.4 * math.sin(u * 20 + f * 0.5)
                out.append(V(math.sin(a) * r, math.cos(a) * r, max(0.1, z)))
        return out
    sq.add(tg, wave, m_w)
    tgc = t_grid(NU, 2)

    def crest(f):
        k = win(f, 4, 60)
        front = 6 + 70 * (1 - (1 - k) ** 1.6)
        hmax = 16 * math.sin(math.pi * min(1.0, win(f, 2, 64))) + 0.1
        curl = ss(win(f, 30, 60))
        out = []
        for j in range(3):
            for i in range(NU + 1):
                u = i / NU
                a = (u - 0.5) * 1.6
                h = hmax * (1 - abs(u - 0.5) * 1.1)
                r = front + curl * 9 + j * (2.5 + 3 * curl)
                z = h * (1 - 0.35 * curl) + 1.2 - j * (1.0 + 4 * curl) + 0.6 * math.sin(u * 30 + f)
                out.append(V(math.sin(a) * r, math.cos(a) * r, max(0.1, z)))
        return out
    sq.add(tgc, crest, m_c)
    tm = t_sphere(1.0, 20, 10)

    def dome(f):
        k = ss(win(f, 0, 6)); e = 1 - ss(win(f, 6, 14))
        return [V(v.x * 14 * k, v.y * 14 * k, max(0, v.z) * 12 * k * e + 0.01) for v in tm[0]]
    sq.add(tm, dome, m_w)
    tgw = t_grid(30, 4)

    def wet(f):
        k = win(f, 4, 60)
        front = 6 + 70 * (1 - (1 - k) ** 1.6) - 6
        out = []
        for j in range(5):
            v = j / 4
            for i in range(31):
                a = (i / 30 - 0.5) * 1.7
                r = front * v
                out.append(V(math.sin(a) * r, math.cos(a) * r, 0.1 if k > 0.01 else -0.5))
        return out
    sq.add(tgw, wet, m_wet)
    for i in range(50):
        u = rnd.uniform(0.1, 0.9); t0 = rnd.uniform(6, 50); sz = rnd.uniform(0.6, 1.6)
        tmi = t_ico(1, 1, seed=70 + i, jit=0.2)

        def fn(f, u=u, t0=t0, sz=sz, tmi=tmi):
            if f < t0:
                return xf(tmi[0], V(0, 0, -3), scale=0.001)
            k0 = win(t0, 4, 60); front = 6 + 70 * (1 - (1 - k0) ** 1.6)
            a = (u - 0.5) * 1.6
            t = (f - t0) / FPS
            h0 = 16 * math.sin(math.pi * min(1.0, win(t0, 2, 64)))
            p = V(math.sin(a) * front, math.cos(a) * front, h0) + V(math.sin(a), math.cos(a), 0) * 14 * t + V(0, 0, 10 * t - 9.8 * t * t)
            return xf(tmi[0], p, scale=sz * (1 - win(f, t0 + 10, t0 + 22)) + 0.001)
        sq.add(tmi, fn, m_d)
    return sq.build(col)


# ---------------------------------------------------------------- KAGENADE (Shadow_Stroke): kuyruklar yerde yarim daire supurur
@fx("kagenade", skill="kagenade", anchor="root (canavar konumu); sk_kagenade ile ayni anda baslar", start="sk_kagenade kare 0", loop=False,
    notes="Shadow_Stroke: supurmenin izinde koyu hiz cizgisi yay + kopan su-toprak sicramasi. Uc kuyrugun olculen uc yolu (isobu.blend probe) "
          "boyunca kare 14-36 yerde yarim daire iz (koyu kazinti + camgobegi sicrama perdesi), 60 kare. Vurus kare 20-30, yay yaricapi ~kuyruk boyu")
def fx_kagenade(col):
    n = 60
    sq = SF.Seq("isobu_kagenade", n, step=2)
    rnd = random.Random(1101)
    pr = load_probe().get("kagenade", {})
    tips = {int(k): [V(*p) for p in v] for k, v in pr.get("tips", {}).items()}
    if not tips:
        raise RuntimeError("probe yok: once -- probe")
    m_g = mat("M_isokn_gouge", tex_earth("isokn_gouge", (0.24, 0.19, 0.15), (0.16, 0.12, 0.10), (0.32, 0.26, 0.20), seed=3))
    m_s = mat("M_isokn_speed", tex_streak("isokn_speed", (0.12, 0.20, 0.24), seed=4, lines=5), emit=0.0, alpha=True)
    m_sp = mat("M_isokn_spray", tex_water("isokn_spray", (0.14, 0.34, 0.42), (0.24, 0.48, 0.56), (0.56, 0.76, 0.80), seed=5, alpha=(0.5, 0.85)), emit=0.3, alpha=True)
    m_e = mat("M_isokn_earth", tex_earth("isokn_earth", (0.42, 0.33, 0.25), (0.28, 0.21, 0.16), (0.52, 0.42, 0.31), seed=6))
    F0, F1 = 12, 38

    def tip_at(t, f):
        f = max(0, min(n, f))
        a = tips[t][int(f)]; b = tips[t][min(n, int(f) + 1)]
        return a.lerp(b, f - int(f))
    for t in range(3):
        NS = 24
        tg = t_grid(NS, 1)

        def gouge(f, t=t):
            out = []
            k = win(f, F0, F1); e = 1 - ss(win(f, 44, 60))
            for j in range(2):
                for i in range(NS + 1):
                    ff = F0 + (F1 - F0) * k * i / NS
                    p = tip_at(t, ff); p.z = 0.14 if k > 0.01 else -0.4
                    c = V(0, -14, 0); d = (p - c); d.z = 0; d = d.normalized() if d.length > 1e-4 else V(0, -1, 0)
                    w = (2.6 * e + 0.05) * (j - 0.5)
                    out.append(p + d * w)
            return out
        sq.add(tg, gouge, m_g)
        tgs = t_grid(NS, 1)

        def curtain(f, t=t):
            out = []
            for j in range(2):
                for i in range(NS + 1):
                    u = i / NS
                    ff = f - 10 * (1 - u)          # perde kuyruk ucunun arkasinda 10 kare uzanir
                    on = 1.0 if F0 <= ff <= F1 + 2 else 0.0
                    p = tip_at(t, ff); p.z = 0
                    age = (f - ff) / 10.0
                    h = (7 * math.sin(math.pi * min(1.0, age)) * on * (1 - ss(win(f, 40, 50))) + 0.01) * j
                    out.append(p + V(0, 0, h))
            return out
        sq.add(tgs, curtain, m_sp)
    # hiz cizgileri (Shadow_Stroke'taki yay cizgileri): uc yolunun biraz ustunde, kisa omurlu
    for i in range(10):
        t = i % 3; hz = rnd.uniform(1.5, 7); lag = rnd.uniform(0, 6)
        tmr = ribbon_topo(10)

        def fn(f, t=t, hz=hz, lag=lag):
            path = []; ws = []
            for j in range(10):
                ff = f - lag - 8 * j / 9
                p = tip_at(t, ff); p.z = hz
                path.append(p)
                on = 1.0 if (F0 + 2 <= f - lag <= F1) else 0.0
                ws.append(0.5 * math.sin(math.pi * j / 9) * on + 0.003)
            return ribbon_pts(path, ws)
        sq.add(tmr, fn, m_s)
    cs = tip_at(1, 24)
    clods(sq, rnd, m_e, 30, V(cs.x, cs.y, 0), (12, 26), (16, 32), (0.5, 1.4), cone=1.0, f_end=60, seed0=500)
    return sq.build(col)


# ---------------------------------------------------------------- DAIBAKUFU (kaynak yok: isobu_daibakufu_story.md)
@fx("daibakufu", skill="daibakufu", anchor="root (canavar konumu, +Y ileri)", start="sk_daibakufu kare 34", loop=False,
    notes="on ayaklar yere vurunca onde yerden 46 m yuksek, 110 m genis su duvari yukselir (0-24), tepesinden one dogru selale gibi "
          "dokulur ve duvar 200 m ileri yurur (20-100); tepe kopuklu kivrim, dibinde sicrama yumrulari; arkada islak iz. 100-120 coker. "
          "Hasar: duvar onunde 12 m derinlik, iter")
def fx_daibakufu(col):
    n = 120
    sq = SF.Seq("isobu_daibakufu", n, step=2)
    rnd = random.Random(1201)
    m_w = mat("M_isodb_wall", tex_water("isodb_wall", (0.05, 0.22, 0.38), (0.12, 0.38, 0.56), (0.54, 0.80, 0.88), seed=3, streak=14), emit=0.3)
    m_f = mat("M_isodb_fall", tex_streak("isodb_fall", (0.46, 0.72, 0.86), seed=4, lines=8), emit=0.6, alpha=True)
    m_c = mat("M_isodb_crest", tex_water("isodb_crest", (0.40, 0.66, 0.78), (0.56, 0.80, 0.88), (0.76, 0.90, 0.94), seed=5, alpha=(0.6, 0.9)), emit=0.5, alpha=True)
    m_sp = mat("M_isodb_splash", tex_water("isodb_splash", (0.12, 0.36, 0.50), (0.22, 0.50, 0.64), (0.60, 0.82, 0.90), seed=6))
    m_wet = mat("M_isodb_wet", tex_water("isodb_wet", (0.08, 0.20, 0.26), (0.12, 0.26, 0.32), (0.20, 0.36, 0.42), seed=7, alpha=(0.35, 0.6)), alpha=True)
    W = 55.0; Y0 = 48.0
    NU, NV = 28, 12

    def state(f):
        rise = ss(win(f, 0, 24)); go = win(f, 20, 100)
        yf = Y0 + 200 * (go ** 1.25)
        h = 46 * rise * (1 - 0.6 * ss(win(f, 96, 120)))
        lean = 14 * ss(win(f, 16, 40))
        return yf, h, lean
    tg = t_grid(NU, NV)

    def wall(f):
        yf, h, lean = state(f)
        out = []
        for j in range(NV + 1):
            v = j / NV
            for i in range(NU + 1):
                u = i / NU
                x = (u - 0.5) * 2 * W * (1 + 0.15 * v)
                edge = 1 - (abs(u - 0.5) * 2) ** 4
                z = h * v * edge + 0.1
                y = yf - 14 * (1 - v) * (h / 46.0) + lean * v ** 2 + 1.2 * math.sin(u * 17 + f * 0.4 + v * 3)
                out.append(V(x, y, z))
        return out
    sq.add(tg, wall, m_w)
    tgc = t_grid(NU, 3)

    def crest(f):
        yf, h, lean = state(f)
        out = []
        for j in range(4):
            for i in range(NU + 1):
                u = i / NU
                x = (u - 0.5) * 2 * W * 1.15
                edge = 1 - (abs(u - 0.5) * 2) ** 4
                ang = j * 0.7
                r = 4 + 2 * math.sin(u * 23 + f * 0.6)
                out.append(V(x, yf + lean + math.sin(ang) * r + 2, h * edge + math.cos(ang) * r - 2 + 0.1))
        return out
    sq.add(tgc, crest, m_c)
    # tepeden one dokulen selale seritleri
    for i in range(22):
        u = (i + rnd.uniform(-0.3, 0.3)) / 21; ph = rnd.uniform(0, 6.28)
        tmr = ribbon_topo(10)

        def fn(f, u=u, ph=ph):
            yf, h, lean = state(f)
            x = (u - 0.5) * 2 * W
            edge = 1 - (abs(u - 0.5) * 2) ** 4
            top = V(x, yf + lean + 5, h * edge + 2)
            path = []; ws = []
            for j in range(10):
                s = j / 9
                path.append(top + V(0, 6 * s + 1.5 * math.sin(f * 0.3 + ph), -h * edge * 0.9 * s ** 1.4))
                ws.append((1.5 + 1.0 * math.sin(ph + s * 3)) * (1 if h > 1 else 0.01) + 0.02)
            return ribbon_pts(path, ws, up=V(0, 1, 0))
        sq.add(tmr, fn, m_f)
    for i in range(40):
        u = rnd.uniform(0, 1); ph = rnd.uniform(0, 6.28); sz = rnd.uniform(3, 6)
        tm = t_ico(1, 2, seed=90 + i, jit=0.25)

        def fn(f, u=u, ph=ph, sz=sz, tm=tm):
            yf, h, lean = state(f)
            x = (u - 0.5) * 2 * W * 1.1
            bob = 0.5 + 0.5 * math.sin(f * 0.35 + ph)
            s_ = sz * (0.6 + 0.6 * bob) * min(1.0, h / 20) + 0.01
            return xf(tm[0], V(x, yf + 8 + 3 * bob, s_ * 0.6), scale=(s_, s_ * 0.8, s_ * 0.9))
        sq.add(tm, fn, m_sp)
    tgw = t_grid(20, 4)

    def wet(f):
        yf, h, lean = state(f)
        out = []
        for j in range(5):
            v = j / 4
            for i in range(21):
                u = i / 20
                out.append(V((u - 0.5) * 2 * W, Y0 - 10 + (yf - Y0) * v, 0.1 if f > 22 else -0.5))
        return out
    sq.add(tgw, wet, m_wet)
    return sq.build(col)


# ---------------------------------------------------------------- KO BUNSHIN (kaynak yok: isobu_ko_bunshin_story.md)
@fx("ko_bunshin", skill="ko_bunshin", anchor="root (canavar konumu, +Y ileri)", start="sk_ko_bunshin kare 22", loop=False,
    notes="yaka altindan dort mini dikenli Isobu (kabuk 5 m) cikar (0-10), ayri yollardan one kosar (10-70, y 30 -> 115, x +-8..34, "
          "zipzip yuruyus), hedefe atlayip isirir (70-84, cene acilip kapanir), 86-100 su sicramasina donusup kaybolur. "
          "Oyun: her kopya isirma karesinde (78) kendi noktasinda kucuk hasar")
def fx_ko_bunshin(col):
    n = 100
    sq = SF.Seq("isobu_ko_bunshin", n, step=2)
    rnd = random.Random(1301)
    m_t = mat("M_isokb_turtle", tex_turtle("isokb_turtle"))
    m_sp = mat("M_isokb_spike", tex_coral("isokb_spike", seed=31))
    m_r = mat("M_isokb_red", tex_earth("isokb_red", (0.70, 0.24, 0.27), (0.48, 0.14, 0.17), (0.80, 0.36, 0.36), seed=32))
    m_d = mat("M_isokb_drop", tex_water("isokb_drop", (0.12, 0.38, 0.56), (0.22, 0.52, 0.70), (0.60, 0.84, 0.92), seed=33))
    S_ = 1.0
    ends = ((-34, 108), (-12, 118), (12, 116), (32, 106))
    for c in range(4):
        x0 = (-1 if c < 2 else 1) * (3 + 4 * (c % 2 if c < 2 else 1 - c % 2)); y0 = 30
        ex, ey = ends[c]
        t_out = 2 * c; ph0 = rnd.uniform(0, 6.28)

        def st(f, x0=x0, y0=y0, ex=ex, ey=ey, t_out=t_out, ph0=ph0):
            """kopya durumu: konum, yon, boy, cene, bacak fazi"""
            emerge = ss(win(f, t_out, t_out + 10))
            k = win(f, 10 + t_out, 70)
            kk = k * k * (3 - 2 * k) * 0.7 + k * 0.3
            mid = V((x0 + ex) * 0.5 + (ex - x0) * 0.25, (y0 + ey) * 0.5, 0)
            p0 = V(x0, y0, 0); p2 = V(ex, ey - 8, 0)
            p = p0 * (1 - kk) ** 2 + mid * 2 * kk * (1 - kk) + p2 * kk * kk
            dp = (mid - p0) * 2 * (1 - kk) + (p2 - mid) * 2 * kk
            yaw = math.atan2(-dp.x, dp.y) if dp.length > 1e-3 else 0.0
            leg = math.sin(f * 1.3 + ph0) if 10 + t_out < f < 70 else 0.0
            hop = abs(math.sin(f * 0.65 + ph0)) * 1.2 if 10 + t_out < f < 70 else 0.0
            lunge = ss(win(f, 70, 76)) * (1 - ss(win(f, 80, 86)))
            p = p + V(-math.sin(yaw), math.cos(yaw), 0) * 6 * lunge + V(0, 0, hop + 3 * math.sin(math.pi * win(f, 70, 78)))
            jaw = (math.sin(math.pi * win(f, 72, 78)) * 0.9) + 0.1
            gone = 1 - ss(win(f, 86, 92))
            return p, yaw, emerge * gone * S_, jaw, leg
        q_of = lambda yaw: Quaternion(V(0, 0, 1), yaw)
        sh = t_ico(1, 2, seed=c, jit=0.03)

        def shell(f, st=st, sh=sh):
            p, yaw, s, jaw, leg = st(f)
            return [p + q_of(yaw) @ V(v.x * 5 * s, v.y * 5.6 * s, (max(v.z, -0.35) + 0.35) * 3.6 * s + 0.4 * s) for v in sh[0]]
        sq.add(sh, shell, m_t)
        fr = t_grid(8, 1)

        def frill(f, st=st):
            p, yaw, s, jaw, leg = st(f)
            out = []
            for j in range(2):
                for i in range(9):
                    a = math.pi * i / 8
                    r = (3.6 + 0.6 * (i % 2)) * s * (0.55 + 0.45 * j)
                    out.append(p + q_of(yaw) @ V(math.cos(a) * r, 4.6 * s + 0.3 * j * s, 0.6 * s + math.sin(a) * r * 0.9))
            return out
        sq.add(fr, frill, m_r)
        hd = t_ico(1, 1, seed=10 + c, jit=0.05)
        jw = t_ico(1, 1, seed=20 + c, jit=0.05)

        def head(f, st=st, hd=hd):
            p, yaw, s, jaw, leg = st(f)
            return [p + q_of(yaw) @ (V(0, 6.2 * s, 1.9 * s) + Quaternion(V(1, 0, 0), jaw * 0.5) @ V(v.x * 1.7 * s, v.y * 2.0 * s, max(v.z, -0.2) * 1.2 * s)) for v in hd[0]]

        def jawf(f, st=st, jw=jw):
            p, yaw, s, jaw, leg = st(f)
            return [p + q_of(yaw) @ (V(0, 6.0 * s, 1.6 * s) + Quaternion(V(1, 0, 0), -jaw * 0.6) @ V(v.x * 1.5 * s, v.y * 1.9 * s + 0.8 * s, min(v.z, 0.2) * 0.8 * s)) for v in jw[0]]
        sq.add(hd, head, m_t); sq.add(jw, jawf, m_t)
        for li, (lx, ly) in enumerate(((1, 1), (-1, 1), (1, -1), (-1, -1))):
            lg = t_ico(1, 1, seed=30 + li, jit=0.05)

            def legf(f, st=st, lx=lx, ly=ly, lg=lg, li=li):
                p, yaw, s, jaw, leg = st(f)
                sw = leg * (1 if (li in (0, 3)) else -1)
                c0 = V(lx * 3.6 * s, ly * 3.2 * s + sw * 1.2 * s, 0.9 * s + max(0, sw) * 0.8 * s)
                return [p + q_of(yaw) @ (c0 + V(v.x * 1.0 * s, v.y * 1.2 * s, v.z * 0.9 * s)) for v in lg[0]]
            sq.add(lg, legf, m_t)
        for si in range(7):
            a = 2 * math.pi * si / 7; rr = 0.62 if si % 2 else 0.35
            tt = t_tube(2, 4)

            def spk(f, st=st, a=a, rr=rr, tt=tt):
                p, yaw, s, jaw, leg = st(f)
                q = q_of(yaw)
                b = V(math.cos(a) * 5 * s * rr, math.sin(a) * 5.6 * s * rr, 0)
                b.z = (math.sqrt(max(0.0, 1 - rr * rr)) * 0.65 + 0.35) * 3.6 * s + 0.4 * s - 0.3 * s
                d = (V(b.x * 0.4, b.y * 0.4, 0) + V(0, 0, 1.5 * s)).normalized()
                path = [p + q @ b, p + q @ (b + d * 1.4 * s), p + q @ (b + d * 2.6 * s)]
                return tube_pts(path, [0.7 * s + 0.005, 0.4 * s + 0.005, 0.1 * s + 0.005], 4)
            sq.add(tt, spk, m_sp)
        for di in range(10):
            d = rnd_dir(rnd, 1.4, V(0, 0, 1)); sp = rnd.uniform(8, 16); sz = rnd.uniform(0.5, 1.1)
            tmi = t_ico(1, 1, seed=60 + c * 10 + di, jit=0.2)

            def drop(f, st=st, d=d, sp=sp, sz=sz, tmi=tmi):
                if f < 86:
                    return xf(tmi[0], V(0, 0, -5), scale=0.001)
                p, yaw, s, jaw, leg = st(85)
                t = (f - 86) / FPS
                q = p + V(0, 0, 2) + d * sp * t + V(0, 0, -4.9 * t * t)
                return xf(tmi[0], q, scale=sz * (1 - win(f, 92, 100)) + 0.001)
            sq.add(tmi, drop, m_d)
    return sq.build(col)


# ====================================================================== kaynaksiz teknikler icin sahne anlatimlari (efektten ONCE yazildi)
STORIES = {
    "sango_mori": "# Sango Mori (Mercan Ormani) - sahne anlatimi\n\nIsobu dort ayagini birden yere gomer; kabugunun dikenleri titrer, "
                  "yaka yelpazesi kabarir ve agzini acip kukrer. Chakra yerin altinda sarmal bir catlak cizerek hedefin altinda toplanir. "
                  "Once tam ortada en uzun mercan agaci fiskirir (30 m'yi asan kemik-beyaz govde, yumrulu dallar), ardindan sarmalin "
                  "kollarinda iceriden disa dogru dizi dizi yeni agaclar patlar; her biri bir oncekinden biraz kisa, sarmal yonune egik. "
                  "Birkac saniye icinde hedef dev bir mercan ormaninin ortasinda kalir: dallar ust uste biner, kacis yolu kapanir. "
                  "Orman bir sure durur, sonra yerin icine geri cekilir.\n",
    "suiro_kyudan": "# Suiro Kyudan (Su Hapishane Kuresi) - sahne anlatimi\n\nIsobu karnini sisirir, basini geri atip agzindan parlak "
                    "mavi bir su kuresi tukurur. Kure dalgalanarak ucar ve hedefe carpinca acilip onu tamamen yutar: hedef kurenin "
                    "ortasinda havada asili kalir, icinde donen akintilar onu cevirir, kabarciklar yukari kacar. Isobu cenesini sertce "
                    "kapattiginda kure bir an siser ve patlar: su parcalari her yone sacilir, yerde genis bir su halkasi kosar.\n",
    "chodan_koro": "# Chodan Koro (Agir Top Darbesi) - sahne anlatimi\n\nIsobu comelir, bacaklarini ve basini kabuga ceker, kuyruklarini "
                   "kivirir ve havaya firlar. Tepe noktasinda tum govdesiyle ters doner; dikenli kabugun sirti asagi bakar. Yere sirt ustu "
                   "carptiginda zemin catlar, yerde bir sok halkasi kosar ve kabugun cevresinde iki halka halinde mercan dikenleri "
                   "disa egik olarak patlar. Toprak parcalari havaya savrulur. Isobu yuvarlanip ayaga kalkar, dikenler yere geri cekilir.\n",
    "daikaisuidan": "# Daikaisuidan (Buyuk Su Kutlesi Mermisi) - sahne anlatimi\n\nIsobu derin bir nefesle karnini sisirir, govdesi geri "
                    "cekilir, sonra agzindan kendi bas boyutunda koyu mavi bir su kutlesi firlatir; geri tepme govdesini sarsar. Kutle "
                    "onu sivri, arkasi uzun bir damla gibi ucar, yanlarindan su seritleri akar, arkasindan damlalar kopar. Hedefe carpinca "
                    "yere yayilir ve kopuklu tepeli bir hilal dalgaya donusup ileri yuruyerek kivrilir ve coker; arkasinda islak iz kalir.\n",
    "daibakufu": "# Daibakufu (Buyuk Selale) - sahne anlatimi\n\nIsobu on govdesini kaldirip on ayaklarini havaya dikerek kukrer; "
                 "ayaklarini yere vurdugu anda onundeki yerden dev bir su duvari yukselir, kendisinden yuksek ve cok genis. Duvarin "
                 "tepesi kopuklu bir kivrim olarak one egilir ve selale gibi asagi dokulur; duvar ileri dogru yuruyerek onundeki her "
                 "seyi suruklenir, dibinde su sicramalari kaynar. Sonunda duvar coker, arkasinda islak bir yol kalir.\n",
    "ko_bunshin": "# Ko Bunshin (Kucuk Kaplumbaga Kopyalari) - sahne anlatimi\n\nIsobu'nun kabugu titrer, kirmizi yakanin altindan "
                  "dort kucuk dikenli Isobu kopyasi cikar - her biri kendi kucuk kabugu, kirmizi yakasi ve dikenleriyle. Dorduu ayri "
                  "yollara dagilip zipzip kosarak hedefe gider, son anda atlayip isirir. Isirdiktan sonra her kopya bir su sicramasina "
                  "donusup dagilir.\n",
}


# ====================================================================== probe (kuyruk ucu yollari)
def probe():
    bpy.ops.wm.open_mainfile(filepath=BLEND)
    sys.argv = [sys.argv[0]]
    import isobu as I
    arm = bpy.data.objects["Isobu_rig"]
    out = {}
    act = "sk_kagenade"
    n = int(bpy.data.actions[act].frame_range[1])
    tips = {}
    for t, ch in enumerate(("a", "b", "c")):
        tips[t] = []
    for f in range(n + 1):
        I.set_action(arm, act, f)
        for t, ch in enumerate(("a", "b", "c")):
            p = arm.matrix_world @ arm.pose.bones["tail_%s_10" % ch].tail
            tips[t].append([round(p.x, 3), round(p.y, 3), round(p.z, 3)])
    out["kagenade"] = {"tips": tips}
    hs = []
    act = "sk_shell_roll"
    for f in range(0, int(bpy.data.actions[act].frame_range[1]) + 1, 6):
        I.set_action(arm, act, f)
        p = arm.matrix_world @ arm.pose.bones["hips"].head
        hs.append([f, round(p.x, 2), round(p.y, 2), round(p.z, 2)])
    out["shell_roll_hips"] = hs
    os.makedirs(TMP, exist_ok=True)
    json.dump(out, open(PROBE, "w", encoding="utf8"))
    print("PROBE_OK", PROBE)


# ====================================================================== disa aktarma + bilgi
def build(only=None):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for d in (FXDIR, TMP, os.path.join(TMP, "tex")):
        os.makedirs(d, exist_ok=True)
    for sk, txt in STORIES.items():
        with open(os.path.join(FXDIR, "isobu_%s_story.md" % sk), "w", encoding="utf8") as fh:
            fh.write(txt)
    sc = bpy.context.scene; sc.render.fps = FPS
    col = bpy.data.collections.new("fx"); sc.collection.children.link(col)
    info_path = os.path.join(FXDIR, "isobu_fx.json")
    allinfo = json.load(open(info_path, encoding="utf8")) if os.path.exists(info_path) else {}
    for name, (fn, info) in FX.items():
        if only and name not in only.split(","):
            continue
        ob = fn(col)
        p = os.path.join(FXDIR, "isobu_%s.glb" % name)
        SF.export_obj(ob, p)
        nv = len(ob.data.vertices); nt = sum(len(pp.vertices) - 2 for pp in ob.data.polygons)
        nk = len(ob.data.shape_keys.key_blocks) - 1
        d = dict(info); d.update({"glb": "fx/isobu_%s.glb" % name, "frames": ob["fx_frames"], "sec": round(ob["fx_frames"] / FPS, 3),
                                  "verts": nv, "tris": nt, "morph_keys": nk, "materials": [m.name for m in ob.data.materials],
                                  "size_unit": "Isobu model metresi (bas tepesi %.2f m); oyunda fx_k = s*D/%.2f" % (HEAD_TOP, HEAD_TOP),
                                  "glb_mb": round(os.path.getsize(p) / 1e6, 2),
                                  "rim_color": ([[round(float(c), 3) for c in m["rim_color"]] for m in ob.data.materials if "rim_color" in m][:1] or [None])[0]})
        allinfo[name] = d
        print("FX_OK", name, nv, nt, nk, d["glb_mb"])
    with open(info_path, "w", encoding="utf8") as fh:
        json.dump(allinfo, fh, indent=1, ensure_ascii=False)


# ====================================================================== goruntu
# (aksiyon, efekt basi karesi [aksiyon icinde], yer, efekt kareleri, kamera)
SHOW = {
    "bijudama_charge": ("bijudama", 0, "mouth", (10, 30, 50, 66, 76), "q34"),
    "bijudama_shot": ("bijudama", 95, ("mouth_fly", 22), (0, 6, 12), "q34"),
    "bijudama_blast": (None, 0, ("target", 100), (2, 8, 16, 30, 50, 80), "far"),
    "sango": ("sk_sango", 24, ("ground", 0), (6, 14, 26, 40, 120, 215), "wide"),
    "shell_roll_spin": ("sk_shell_roll", 30, "hips", (0, 5, 10), "side"),
    "kiri_genjutsu": ("sk_kiri_genjutsu", 20, ("ground", 0), (10, 30, 50, 80), "high"),
    "kiri_genjutsu_loop": ("idle", 0, ("ground", 0), (0, 30), "high"),
    "sango_mori": (None, 0, ("target", 110), (10, 30, 50, 80, 150, 225), "far_high"),
    "suiro_kyudan_shot": ("sk_suiro_kyudan", 18, ("mouth_fly", 18), (0, 8), "q34"),
    "suiro_kyudan_prison": (None, 0, ("target_air", 90), (4, 14, 26, 32, 40, 52), "far"),
    "chodan_koro_impact": ("sk_chodan_koro", 42, ("ground", 0), (2, 8, 16, 40, 75), "chodan"),
    "daikaisuidan_shot": ("sk_daikaisuidan", 28, ("mouth_fly", 26), (0, 10), "q34"),
    "daikaisuidan_wave": (None, 0, ("target", 100), (4, 14, 28, 44, 60), "far"),
    "kagenade": ("sk_kagenade", 0, ("ground", 0), (14, 20, 26, 32, 40), "top_back"),
    "daibakufu": ("sk_daibakufu", 34, ("ground", 0), (8, 20, 40, 60, 90), "wide_front"),
    "ko_bunshin": ("sk_ko_bunshin", 22, ("ground", 0), (6, 24, 48, 76, 90), "wide"),
}


def render(only=None):
    bpy.ops.wm.open_mainfile(filepath=BLEND)
    sys.argv = [sys.argv[0]]
    import isobu as I
    import shukaku as S
    arm = bpy.data.objects["Isobu_rig"]
    for t in arm.animation_data.nla_tracks:
        t.mute = True
    I.toonify()
    sc, co = G.render_setup()
    sc.render.resolution_x, sc.render.resolution_y = 800, 600
    sc.eevee.taa_render_samples = 8
    S.matte_ground()
    col = bpy.data.collections.new("fx"); sc.collection.children.link(col)
    os.makedirs(os.path.join(TMP, "tex"), exist_ok=True)
    os.makedirs(os.path.join(TMP, "render"), exist_ok=True)
    objs = {}
    for name, (fn, info) in FX.items():
        if only and name not in only.split(","):
            continue
        objs[name] = fn(col)
        objs[name].hide_render = True
    fxm = set(m for o in objs.values() for m in o.data.materials)
    for m in fxm:        # opak, isiksiz malzemeler: 2 ton toon isik
        if m.blend_method == 'BLEND' or not m.use_nodes:
            continue
        b = m.node_tree.nodes.get("Principled BSDF")
        if b is None or b.inputs["Emission Strength"].default_value > 0:
            continue
        nt = m.node_tree; N = nt.nodes; L = nt.links
        src = [l.from_socket for l in nt.links if l.to_socket == b.inputs["Base Color"]]
        if not src:
            continue
        src = src[0]
        dif = N.new("ShaderNodeBsdfDiffuse"); s2r = N.new("ShaderNodeShaderToRGB"); L.new(dif.outputs[0], s2r.inputs[0])
        ramp = N.new("ShaderNodeValToRGB"); ramp.color_ramp.interpolation = 'CONSTANT'
        ramp.color_ramp.elements[0].color = (0.62, 0.60, 0.66, 1); ramp.color_ramp.elements[1].position = 0.2
        L.new(s2r.outputs[0], ramp.inputs[0])
        mx = N.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1
        L.new(src, mx.inputs[6]); L.new(ramp.outputs[0], mx.inputs[7])
        em = N.new("ShaderNodeEmission"); L.new(mx.outputs[2], em.inputs[0]); L.new(em.outputs[0], N["Material Output"].inputs[0])
    camp = {"q34": ((-80, 118, 42), (0, 50, 23)), "wide": ((-105, 25, 52), (0, 78, 8)), "side": ((-140, 10, 28), (0, -6, 22)),
            "high": ((-120, -60, 120), (0, 10, 0)), "top_back": ((-60, -110, 120), (0, -20, 0)), "wide_front": ((-170, 330, 70), (0, 120, 18)), "chodan": ((-120, -90, 75), (0, -6, 6))}
    for name, ob in objs.items():
        act, f0, where, frames, cam = SHOW[name]
        ob.hide_render = False
        for fe in frames:
            if act:
                n_act = int(bpy.data.actions[act].frame_range[1])
                I.set_action(arm, act, min(f0 + fe, n_act) if act != "idle" else fe % n_act)
            else:
                I.set_action(arm, "idle", 0)
            pose = {pb.name: (pb.rotation_quaternion.copy(), pb.location.copy(), pb.scale.copy()) for pb in arm.pose.bones}
            arm.animation_data.action = None          # model donmus pozda kalsin, efekt kendi karesinde
            for pb in arm.pose.bones:
                q_, l_, s_ = pose[pb.name]; pb.rotation_quaternion = q_; pb.location = l_; pb.scale = s_
            sc.frame_set(fe)
            mw = arm.matrix_world
            mouth = mw @ arm.pose.bones["mouth"].tail
            hips = mw @ arm.pose.bones["hips"].head
            if where == "mouth":
                ob.location = mouth
            elif where == "hips":
                ob.location = V(0, hips.y, hips.z)
            elif where[0] == "mouth_fly":
                ob.location = mouth + V(0, 1, 0) * (where[1] + 60.0 * fe / FPS)
            elif where[0] == "target_air":
                ob.location = V(0, where[1], 12)
            else:
                ob.location = V(0, where[1], 0)
            bpy.context.view_layer.update()
            cl, ct = camp.get(cam, ((0, 0, 0), (0, 0, 0)))
            if cam in ("far", "far_high"):
                ty = where[1]
                cl, ct = ((-80, ty - 70, 45), (0, ty, 10)) if cam == "far" else ((-120, ty - 120, 120), (0, ty, 0))
            G.shoot(sc, co, os.path.join(TMP, "render", "%s_%03d.png" % (name, fe)), cl, ct, 30)
        ob.hide_render = True
    print("FX_RENDER_OK")


def compose():
    from PIL import Image, ImageDraw
    os.makedirs(SHOTS, exist_ok=True)
    info = json.load(open(os.path.join(FXDIR, "isobu_fx.json"), encoding="utf8"))
    REF = {"bijudama": ["Isobu's_Tailed_Beast_Ball.png", "Bijudama_1.png", "Bijudama.png"],
           "sango": ["Sangoshō_2.png", "Sangoshō.png"], "shell_roll": ["vid/hi/rev_53.png", "vid/hi/rev_57.png"],
           "kiri_genjutsu": ["Hiding_in_Mist_Technique.png", "Mei_obscures_the_Rinnegan.png"], "kagenade": ["Shadow_Stroke.png"]}
    TMP_R = os.path.join(TMP, "render")

    def fit(p, w, h):
        im = Image.open(p).convert("RGB"); im.thumbnail((w, h))
        bg = Image.new("RGB", (w, h), (30, 30, 30)); bg.paste(im, ((w - im.width) // 2, (h - im.height) // 2))
        return bg
    skills = {}
    for name, d in info.items():
        skills.setdefault(d["skill"], []).append(name)
    for sk, parts in skills.items():
        refs = [os.path.join(REFS, r) for r in REF.get(sk, []) if os.path.exists(os.path.join(REFS, r))]
        story = os.path.join(FXDIR, "isobu_%s_story.md" % sk)
        rows = [[(os.path.join(TMP_R, "%s_%03d.png" % (nm, f)), "%s kare %d" % (nm, f)) for f in SHOW[nm][3]] for nm in parts]
        W, H = 400, 300
        cols = max([len(r) for r in rows] + [max(1, len(refs))])
        sh = Image.new("RGB", (W * cols, (H + 22) * (len(rows) + 1)), (16, 16, 16)); d_ = ImageDraw.Draw(sh)
        for i, p in enumerate(refs[:cols]):
            d_.text((i * W + 4, 4), "KAYNAK: " + os.path.basename(p), fill=(255, 255, 0)); sh.paste(fit(p, W, H), (i * W, 22))
        if not refs:
            txt = open(story, encoding="utf8").read() if os.path.exists(story) else "kaynak yok"
            lines = []
            for para in txt.replace("# ", "").split("\n"):
                while len(para) > 150:
                    cut = para.rfind(" ", 0, 150); lines.append(para[:cut]); para = para[cut + 1:]
                lines.append(para)
            d_.text((6, 6), "KAYNAK YOK - kendi sahne anlatimindan (isobu_%s_story.md):\n" % sk + "\n".join(lines[:16]), fill=(255, 255, 0))
        for r_, row in enumerate(rows):
            for i, (p, lab) in enumerate(row):
                x = i * W; y = (r_ + 1) * (H + 22)
                d_.text((x + 4, y + 4), "MODEL: " + lab, fill=(255, 255, 255))
                if os.path.exists(p):
                    sh.paste(fit(p, W, H), (x, y + 22))
        out = os.path.join(SHOTS, "isobu_teknik_%s.png" % sk)
        sh.save(out); print("SHEET", out)


if __name__ == "__main__":
    if not HAVE_BPY:
        compose()
    else:
        argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["build"]
        if argv[0] == "build":
            build(argv[1] if len(argv) > 1 else None)
        elif argv[0] == "render":
            render(argv[1] if len(argv) > 1 else None)
        elif argv[0] == "probe":
            probe()
