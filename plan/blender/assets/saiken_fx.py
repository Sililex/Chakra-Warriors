"""Saiken (Rokubi) teknik efektleri - her teknik kendi Blender agi + kendi boyali dokusu (hazir efekt yok).

Altyapi shukaku_fx'ten (Seq: sekil anahtari dizisi, ag sablonlari, malzeme kurucu, glb cikisi); her efektin sekli, hareketi ve dokusu burada sifirdan.
Kaynaklar refs/bijuu/saiken (Narutopedia: Acid_Spray, Acid_Scattering, Soap_Bubble_Ninjutsu, Bubble_Drift, Water_Release_Syrup_Capture_Field,
Leech_Gap; Storm Connections video kareleri vid/fr_a, vid/fr_b). Kaynagi olmayanlar icin once saiken_<teknik>_story.md yazilir (STORIES).

Calistir:  blender -b --python plan/blender/assets/saiken_fx.py -- probe          (saiken.blend'den agiz yollari)
           blender -b --python plan/blender/assets/saiken_fx.py -- build [ad]     (efektler + glb + json)
           blender -b --python plan/blender/assets/saiken_fx.py -- render [ad]    (model + efekt kare seritleri)
           python plan/blender/assets/saiken_fx.py compose                         (kaynak | model sayfalari)
Eksen: Blender Z yukari, +Y ileri (agiz / atis yonu). Birim: Saiken modelinin metresi. Kare hizi 30.
"""
import math, os, sys, random, json

ROOT_DIR = r"D:\Naruto 3D Game"
FXDIR = os.path.join(ROOT_DIR, "_tmp", "assets", "glb", "saiken", "fx")
TMP = os.path.join(ROOT_DIR, "_tmp", "saiken", "fx")
REFS = os.path.join(ROOT_DIR, "refs", "bijuu", "saiken")
SHOTS = os.path.join(ROOT_DIR, "Ekran görüntüleri", "2026-12-17", "saiken")
BLEND = os.path.join(ROOT_DIR, "_tmp", "assets", "glb", "saiken", "saiken.blend")
PROBE = os.path.join(TMP, "probe.json")
FPS = 30
HEAD_TOP = 43.4
try:
    HEAD_TOP = float(json.load(open(os.path.join(ROOT_DIR, "_tmp", "assets", "glb", "saiken", "saiken_info.json"), encoding="utf8"))["height_head_top_m"])
except Exception:
    pass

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
    V = SF.V; ss = SF.ss; win = SF.win
    t_ico, t_grid, t_sphere, xf = SF.t_ico, SF.t_grid, SF.t_sphere, SF.xf
    ribbon_pts, ribbon_topo, rnd_dir = SF.ribbon_pts, SF.ribbon_topo, SF.rnd_dir
    mat, mat_rim, _noise2, save_png = SF.mat, SF.mat_rim, SF._noise2, SF.save_png

GRAV = 20.0        # dev olcek: dusus 20 m/s2 (9.8'de 40 m'lik canavarin damlalari agir cekimde gibi duruyor)


def T(name):
    return os.path.join(TMP, "tex", name + ".png")


# ====================================================================== Saiken'in kendi dokulari
def _grid(T_):
    import numpy as np
    return np.meshgrid((np.arange(T_) + 0.5) / T_, (np.arange(T_) + 0.5) / T_, indexing='ij')


def tex_bubble(name, seed=1, T_=256, tint=1.0):
    """sabun kopugu (Soap_Bubble_Ninjutsu, Bubble_Drift): neredeyse saydam zar; enlem boyunca kivrilan ince-film renk bantlari
    (pembe / limon / nane / gok / lila), ust-solda beyaz parlama lekesi + kucuk ikinci leke. Saydamlik bantta artar."""
    import numpy as np
    y, x = _grid(T_)
    w = _noise2(x, y, 4, seed) * 1.6 + _noise2(x, y, 9, seed + 1) * 0.6
    ph = (y * 3.2 + w) % 1.0
    pal = np.array([(1.0, 0.52, 0.80), (1.0, 0.90, 0.40), (0.48, 1.0, 0.66), (0.42, 0.80, 1.0), (0.72, 0.52, 1.0), (1.0, 0.52, 0.80)])
    k = ph * 5; i0 = np.floor(k).astype(int); fr = (k - i0)[..., None]
    col = pal[i0] * (1 - fr) + pal[np.minimum(i0 + 1, 5)] * fr
    band = np.abs(np.sin((y * 7 + w * 1.3) * math.pi))
    a = 0.14 + 0.40 * (band > 0.80) + 0.14 * (band > 0.50)
    a = a * (0.6 + 0.4 * np.abs(y - 0.5) * 2)            # kutuplara (gorunen kenara) dogru daha belirgin
    spot = ((x - 0.62) ** 2 * 6 + (y - 0.74) ** 2 * 14) < 0.05
    spot2 = ((x - 0.70) ** 2 * 20 + (y - 0.62) ** 2 * 40) < 0.05
    col = np.where((spot | spot2)[..., None], np.array((1.0, 1.0, 1.0)), col * tint)
    a = np.where(spot | spot2, 0.95, a)
    img = np.ones((T_, T_, 4), dtype=np.float32); img[..., :3] = np.clip(col, 0, 1); img[..., 3] = np.clip(a, 0, 1)
    return save_png(T(name), img)


def tex_slime(name, base, shade, hi, seed=1, T_=256, alpha=1.0, streaks=7):
    """sumuk: 3 ton (golge / govde / parlak), u boyunca akan beyaz parlak cizgiler + damla uclari (Saiken govdesindeki sumuk izleri)"""
    import numpy as np
    y, x = _grid(T_)
    n = _noise2(x, y, 6, seed) * 0.6 + _noise2(x, y, 14, seed + 1) * 0.4
    col = np.where((n < 0.38)[..., None], np.array(shade), np.array(base))
    w = _noise2(x, y, 3, seed + 2)
    s_ = np.abs(np.sin((x * streaks + w * 2.0) * math.pi))
    line = (s_ < 0.06) & (_noise2(x * 0.5, y, 5, seed + 3) > 0.42)
    col = np.where(line[..., None], np.array(hi), col)
    drop = (_noise2(x, y, 40, seed + 4) > 0.86)
    col = np.where(drop[..., None], np.array(hi), col)
    img = np.ones((T_, T_, 4), dtype=np.float32); img[..., :3] = col
    img[..., 3] = np.where(line | drop, min(1.0, alpha + 0.25), alpha)
    return save_png(T(name), img)


def tex_puff(name, base, shade, light, seed=1, T_=256):
    """gaz yumrusu (Acid_Spray bulutu): opak toon 3 ton; ust yarim (v>0.55) acik, alt koyu, noise sinirli; kucuk acik benekler"""
    import numpy as np
    y, x = _grid(T_)
    n = _noise2(x, y, 5, seed) * 0.7 + _noise2(x, y, 12, seed + 1) * 0.3
    col = np.where((y + (n - 0.5) * 0.35 > 0.58)[..., None], np.array(light), np.array(base))
    col = np.where((y + (n - 0.5) * 0.35 < 0.30)[..., None], np.array(shade), col)
    dots = _noise2(x, y, 48, seed + 2) > 0.84
    col = np.where(dots[..., None], np.array(light) * 0.6 + np.array((1, 1, 1)) * 0.4, col)
    img = np.ones((T_, T_, 4), dtype=np.float32); img[..., :3] = np.clip(col, 0, 1)
    return save_png(T(name), img)


def tex_mist(name, base, light, seed=1, T_=256, alpha=0.62):
    """asit sisi tutami: yari saydam 2 ton yesil, delikli (toon kenar), uclara dogru saydam"""
    import numpy as np
    y, x = _grid(T_)
    n = _noise2(x, y, 6, seed) * 0.6 + _noise2(x, y, 15, seed + 1) * 0.4
    col = np.where((n > 0.55)[..., None], np.array(light), np.array(base))
    a = np.where(n > 0.30, alpha, alpha * 0.35) * (0.4 + 0.6 * np.sin(np.clip(y, 0, 1) * math.pi) ** 0.5)
    img = np.ones((T_, T_, 4), dtype=np.float32); img[..., :3] = col; img[..., 3] = a
    return save_png(T(name), img)


def tex_streak(name, tint, seed=3, T_=256, lines=6, alpha=0.9):
    """akan cizgi (gaz jeti / sumuk ipi): u boyunca ince seritler, uclar saydam"""
    import numpy as np
    y, x = _grid(T_)
    w = _noise2(x, y, 4, seed)
    s_ = np.abs(np.sin((y * lines + w * 0.8) * math.pi))
    core = np.clip(1 - s_ / 0.45, 0, 1) ** 1.2
    fade = np.sin(np.clip(x, 0, 1) * math.pi) ** 0.6 * np.sin(np.clip(y, 0, 1) * math.pi) ** 0.4
    a = core * fade * (0.6 + 0.4 * _noise2(x, y, 8, seed + 1))
    col = np.array(tint)[None, None, :] * (0.8 + 0.25 * core[..., None])
    img = np.ones((T_, T_, 4), dtype=np.float32); img[..., :3] = np.clip(col, 0, 1); img[..., 3] = np.clip(a * 1.3 * alpha, 0, 1)
    return save_png(T(name), img)


def tex_puddle(name, base, dark, rim, seed=1, T_=256, alpha=1.0):
    """yer lekesi (kutupsal izgara: u aci, v yaricap): orta koyu, kenara dogru govde rengi, en dista parlak islak kenar; kabarcik benekleri"""
    import numpy as np
    y, x = _grid(T_)            # y = v (yaricap), x = u (aci)
    n = _noise2(x, y, 8, seed)
    col = np.where((y + (n - 0.5) * 0.3 < 0.45)[..., None], np.array(dark), np.array(base))
    col = np.where((y > 0.86)[..., None], np.array(rim), col)
    dots = (_noise2(x, y, 36, seed + 1) > 0.82) & (y < 0.85)
    col = np.where(dots[..., None], np.array(rim), col)
    img = np.ones((T_, T_, 4), dtype=np.float32); img[..., :3] = col
    img[..., 3] = alpha * np.clip((1.0 - y) / 0.06, 0, 1) ** 0.5
    return save_png(T(name), img)


def tex_leech(name, seed=1, T_=256):
    """hiruma ipi (Leech_Gap'teki koyu mor sulugumsu canli): koyu civit-mor, boyuna (v) halka bogumlari acik lila, u boyunca parlak serit"""
    import numpy as np
    y, x = _grid(T_)
    col = np.ones((T_, T_, 3)) * np.array((0.24, 0.15, 0.40))
    col = np.where((_noise2(x, y, 6, seed) < 0.40)[..., None], np.array((0.14, 0.08, 0.26)), col)
    ring = np.abs(np.sin(y * 34 * math.pi))
    col = np.where((ring < 0.16)[..., None], np.array((0.50, 0.38, 0.70)), col)
    col = np.where((np.abs(x - 0.25) < 0.035)[..., None], np.array((0.78, 0.70, 0.95)), col)
    img = np.ones((T_, T_, 4), dtype=np.float32); img[..., :3] = col
    return save_png(T(name), img)


def tex_vortex(name, seed=3, T_=256):
    """Saiken bijudama cekirdegi: mor-siyah, kivrilan koyu mor kollar + kollarin icinde ince soluk asit-yesili damarlar"""
    import numpy as np
    y, x = _grid(T_)
    w = _noise2(x, y, 4, seed) * 2.2 + _noise2(x, y, 9, seed + 1)
    s_ = np.abs(np.sin((x * 5 + y * 2.5 + w) * math.pi))
    arm = np.clip(1 - s_ / 0.22, 0, 1)
    col = np.array((0.06, 0.02, 0.10)) * (1 - arm[..., None]) + np.array((0.42, 0.20, 0.60)) * arm[..., None]
    vein = np.abs(np.sin((x * 5 + y * 2.5 + w) * math.pi * 2 + 0.6)) < 0.05
    col = np.where((vein & (arm > 0.3))[..., None], np.array((0.50, 0.78, 0.55)), col)
    img = np.ones((T_, T_, 4), dtype=np.float32); img[..., :3] = col
    return save_png(T(name), img)


def tex_band(name, c_a, c_b, seed=1, T_=256, alpha=(1.0, 1.0), sc=5):
    """patlama yumrusu: iki ton benekli; alfa a0..a1 araliginda noise'la"""
    import numpy as np
    y, x = _grid(T_)
    n = _noise2(x, y, sc, seed)
    col = np.where((n > 0.5)[..., None], np.array(c_a), np.array(c_b))
    img = np.ones((T_, T_, 4), dtype=np.float32); img[..., :3] = col
    img[..., 3] = alpha[0] + (alpha[1] - alpha[0]) * n
    return save_png(T(name), img)


# ====================================================================== renk takimlari
SLIME = ((0.88, 0.88, 0.97), (0.70, 0.69, 0.87), (1.0, 1.0, 1.0))           # Saiken sumugu: lavanta-beyaz
ACID = ((0.66, 0.86, 0.36), (0.44, 0.64, 0.24), (0.86, 0.98, 0.58))          # asit: limon-yesil (suiton rengi 0.7,0.95,0.8 ile ayni aile)
ACID_PUD = ((0.52, 0.72, 0.30), (0.34, 0.46, 0.20), (0.82, 0.96, 0.56))
PINK = ((0.93, 0.62, 0.55), (0.76, 0.44, 0.42), (1.0, 0.80, 0.70))           # Acid_Spray: somon-pembe gaz
SYRUP = ((0.80, 0.62, 0.38), (0.60, 0.44, 0.24), (0.96, 0.86, 0.62))         # Syrup Capture Field: amber-bej
RIM_SAIKEN = (0.78, 0.62, 1.0)


# ====================================================================== sablonlar
class SeqT(SF.Seq if HAVE_BPY else object):
    """ornek kareleri elle verilen dizi (yogun hareket, bekleme seyrek)"""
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
    """acik uclu boru topolojisi: (ns+1) halka x nr; v boru boyunca"""
    fs = []; uvs = []
    for s in range(ns):
        for i in range(nr):
            a = s * nr + i; b = s * nr + (i + 1) % nr
            fs.append((a, b, b + nr, a + nr))
            uvs.append([(i / nr, s / ns), ((i + 1) / nr, s / ns), ((i + 1) / nr, (s + 1) / ns), (i / nr, (s + 1) / ns)])
    return [V(0, 0, 0)] * ((ns + 1) * nr), fs, uvs


def tube_pts(path, radii, nr):
    out = []
    n = len(path); prev = None
    for k in range(n):
        a = path[max(0, k - 1)]; b = path[min(n - 1, k + 1)]
        Tg = b - a
        Tg = Tg.normalized() if Tg.length > 1e-6 else V(0, 0, 1)
        up = V(0, 0, 1) if abs(Tg.z) < 0.9 else V(1, 0, 0)
        s1 = Tg.cross(up).normalized() if prev is None else (prev - Tg * prev.dot(Tg))
        if s1.length < 1e-6:
            s1 = Tg.cross(up)
        s1.normalize(); prev = s1
        s2 = Tg.cross(s1)
        for i in range(nr):
            th = 2 * math.pi * i / nr
            out.append(path[k] + (s1 * math.cos(th) + s2 * math.sin(th)) * radii[k])
    return out


def polar(sq, m, nu, nv, pt):
    """kutupsal yer tabakasi: pt(a, v, f) -> Vector (v 0 merkez .. 1 kenar)"""
    tg = t_grid(nu, nv)

    def fn(f):
        out = []
        for j in range(nv + 1):
            for i in range(nu + 1):
                out.append(pt(2 * math.pi * i / nu, j / nv, f))
        return out
    sq.add(tg, fn, m)


def lobe(a, seed, k=1.0):
    """duzensiz sumuk kenari: aciya gore yaricap carpani"""
    return 1 + k * (0.10 * math.sin(3 * a + seed) + 0.07 * math.sin(5 * a + seed * 1.7) + 0.05 * math.sin(9 * a + seed * 2.3))


def bubble(sq, m, pos_fn, size_fn, seed=0, res=(12, 6), wob=0.06):
    """kopuk: kure + yumusak titresim (jole degil zar: dusuk genlik, hizli)"""
    tm = t_sphere(1.0, res[0], res[1])

    def fn(f, tm=tm):
        r = size_fn(f)
        c = pos_fn(f)
        if r < 0.02:
            return [c + v * 0.001 for v in tm[0]]
        return [c + v * r * (1 + wob * math.sin(v.x * 3 + f * 0.7 + seed) * math.sin(v.z * 2 - f * 0.5 + seed)) for v in tm[0]]
    sq.add(tm, fn, m)


def globs(sq, rnd, m, n, c0_fn, sp_rng, t0_rng, sz_rng, cone=1.0, up=None, f_end=None, seed0=0, ground=0.0, flat=True):
    """firlayan sumuk / asit pelteleri: balistik, hiz yonunde uzar; yere inince yayvan leke olur ve f_end'e dek kalir"""
    up = up or V(0, 0, 1)
    for i in range(n):
        d = rnd_dir(rnd, cone, up); sp = rnd.uniform(*sp_rng); sz = rnd.uniform(*sz_rng); t0 = rnd.uniform(*t0_rng)
        tm = t_ico(1, 1, seed=seed0 + i, jit=0.18)
        c0 = c0_fn(t0) + V(rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-0.5, 0.5)) * sz

        def fn(f, d=d, sp=sp, sz=sz, tm=tm, t0=t0, c0=c0):
            if f < t0:
                return xf(tm[0], c0, scale=0.001)
            t = (f - t0) / FPS
            vel = d * sp + V(0, 0, -GRAV * t)
            p = c0 + d * sp * t + V(0, 0, -0.5 * GRAV * t * t)
            fe = (1 - ss(win(f, f_end - 14, f_end))) if f_end else 1.0
            if p.z <= ground + sz * 0.2:
                # inis: inis anini bul, oraya yapis, yayvanlas
                tl = (d.z * sp + math.sqrt(max(0.0, (d.z * sp) ** 2 + 2 * GRAV * (c0.z - ground)))) / GRAV
                pl = c0 + d * sp * tl + V(0, 0, -0.5 * GRAV * tl * tl); pl.z = ground + 0.05
                k = ss(win(t, tl, tl + 0.15))
                s_ = sz * fe + 0.001
                return xf(tm[0], pl, scale=(s_ * (1 + 0.9 * k), s_ * (1 + 0.9 * k), s_ * (1 - 0.8 * k) if flat else s_))
            ln = 1 + min(1.2, vel.length / 40)
            q = V(0, 0, 1).rotation_difference(vel.normalized()) if vel.length > 1e-3 else Quaternion()
            return xf(tm[0], p, q, (sz * fe / math.sqrt(ln), sz * fe / math.sqrt(ln), sz * fe * ln))
        sq.add(tm, fn, m)


# ====================================================================== efekt tanimlari
FX = {}


def fx(name, **info):
    def deco(fn):
        FX[name] = (fn, info)
        return fn
    return deco


_PRB = {}


def prb():
    global _PRB
    if not _PRB and os.path.exists(PROBE):
        _PRB = json.load(open(PROBE, encoding="utf8"))
    return _PRB


def mouth_at(act, f):
    """aksiyonun f karesinde agiz cikisi (dunya, root uzayi); probe yoksa dinlenme degeri"""
    p = prb().get("mouth", {}).get(act)
    if not p:
        return V(0, 16.5, 30.1)
    f = int(max(0, min(len(p) - 1, round(f))))
    return V(*p[f])


# ---------------------------------------------------------------- BIJUDAMA
@fx("bijudama_charge", skill="bijudama", anchor="mouth", start="bijudama aksiyonu kare 0", loop=False,
    notes="agzin 7 m onunde mor-siyah girdap topu (r 6 m, kare 6-60; ic damarlar soluk asit yesili). Saiken'e ozgu: cevreden 36 lavanta sumuk "
          "pelteleri sarmal cekilir, 10 sabun kopugu topa dogru suzulup icinde kaybolur, agizla top arasinda 7 sarkik sumuk ipi gerilir (6-64). "
          "64-72 sikisir (r 2.4), 72-80 yutulur. Cekirdek malzemesi M_saibd_core (rim_color json'da)")
def fx_bijudama_charge(col):
    n = 96
    sq = SF.Seq("saiken_bijudama_charge", n)
    rnd = random.Random(601)
    m_c = mat_rim("M_saibd_core", tex_vortex("saibd_core"), rim=RIM_SAIKEN, emit=1.0)
    m_s = mat("M_saibd_slime", tex_slime("saibd_slime", *SLIME, seed=3), emit=0.5)
    m_b = mat("M_saibd_bubble", tex_bubble("saibd_bubble", seed=4), emit=0.9, alpha=True)
    m_r = mat("M_saibd_rope", tex_slime("saibd_rope", *SLIME, seed=5, alpha=0.7, streaks=3), emit=0.5, alpha=True)
    C = V(0, 7.0, 0.5)

    def g(f):
        return ss(win(f, 6, 60)) * 6.0 * (1 - 0.6 * ss(win(f, 64, 72))) * (1 - ss(win(f, 72, 80)))

    def cen(f):
        return C * (1 - ss(win(f, 72, 80)))
    for i in range(36):
        r0 = rnd.uniform(12, 24); d = rnd_dir(rnd, 2.4, V(0, 1, 0.2).normalized())
        t0 = rnd.uniform(0, 46); dur = rnd.uniform(14, 22); spin = rnd.uniform(1.0, 2.2) * rnd.choice((-1, 1)); sz = rnd.uniform(0.6, 1.3)
        tm = t_ico(1, 1, seed=i, jit=0.25)
        ax = d.cross(V(0, 0, 1)).normalized() if abs(d.z) < 0.95 else V(1, 0, 0)

        def fn(f, d=d, r0=r0, t0=t0, dur=dur, spin=spin, sz=sz, tm=tm, ax=ax):
            k = win(f, t0, t0 + dur)
            if f < t0 - 4 or k >= 1 or f > 64:
                return xf(tm[0], C, scale=0.001)
            r = r0 * (1 - k ** 1.3) + max(1.0, g(f)) * k
            p = Quaternion(ax, spin * k * math.pi) @ (d * r) + C
            tang = (Quaternion(ax, spin * (k + 0.05) * math.pi) @ (d * r) + C - p)
            q = V(0, 0, 1).rotation_difference(tang.normalized()) if tang.length > 1e-4 else Quaternion()
            s_ = sz * win(f, t0 - 4, t0) * (1 - 0.6 * k)
            return xf(tm[0], p, q, (s_, s_, s_ * (1 + 1.4 * k)))
        sq.add(tm, fn, m_s)
    for i in range(10):
        r0 = rnd.uniform(14, 22); d = rnd_dir(rnd, 2.0, V(0, 0.6, 0.8).normalized()); t0 = rnd.uniform(4, 40); sz = rnd.uniform(1.0, 2.0)

        def pos(f, d=d, r0=r0, t0=t0):
            k = win(f, t0, t0 + 20)
            return C + d * (r0 * (1 - k) + g(f) * 0.6 * k) + V(0, 0, 2 * math.sin(f * 0.2 + r0))

        def size(f, t0=t0, sz=sz):
            k = win(f, t0, t0 + 20)
            return 0.0 if (f < t0 - 3 or k >= 1) else sz * win(f, t0 - 3, t0) * (1 - k * 0.7)
        bubble(sq, m_b, pos, size, seed=i)
    tm = t_sphere(1.0, 32, 16)

    def core(f):
        r = g(f); c = cen(f)
        q = Quaternion(V(0.2, 0.3, 1).normalized(), f * 0.11)
        return [c + q @ (v * r * (1 + 0.05 * math.sin(v.x * 4 + f * 0.6) * math.sin(v.z * 3 - f * 0.4))) for v in tm[0]]
    sq.add(tm, core, m_c)
    # agiz -> top sumuk ipleri: uclar agiz kenarinda ve top yuzeyinde, ortasi sarkar, kalinlik nefesle degisir; 64'te koparak dusur
    for i in range(7):
        xm = (i - 3) * 2.2; ph = rnd.uniform(0, 6.28); tmr = ribbon_topo(10)

        def fn(f, xm=xm, ph=ph):
            e = ss(win(f, 6, 18)) * (1 - ss(win(f, 60, 68)))
            r = g(f); c = cen(f)
            a = V(xm, 0.2, -0.6 + 0.4 * math.sin(ph))
            b = c + (V(xm * 0.5, -1, 0.3 * math.sin(ph)).normalized()) * max(0.5, r * 0.95)
            path = []; ws = []
            for j in range(10):
                u = j / 9
                p = a.lerp(b, u) + V(0, 0, -(1.6 + 0.8 * math.sin(f * 0.15 + ph)) * math.sin(math.pi * u) - 4 * (1 - e) * u)
                path.append(p); ws.append((0.28 + 0.18 * math.sin(math.pi * u * 2) ** 2) * e + 0.001)
            return ribbon_pts(path, ws, up=V(0, 1, 0), cross=True)
        sq.add(tmr, fn, m_r)
    return sq.build(col)


@fx("bijudama_shot", skill="bijudama", anchor="mouth -> hedef", start="bijudama aksiyonu kare 95", loop=True,
    notes="ucan top: r 6 m mor-siyah girdap cekirdek (doner) + arkasinda kopup sallanan 8 lavanta sumuk damlasi + yorungede 6 kucuk kopuk. Oneri hiz 100 m/s")
def fx_bijudama_shot(col):
    n = 20
    sq = SF.Seq("saiken_bijudama_shot", n, step=2)
    rnd = random.Random(603)
    m_c = mat_rim("M_saibds_core", tex_vortex("saibds_core", seed=9), rim=RIM_SAIKEN, emit=1.0)
    m_s = mat("M_saibds_slime", tex_slime("saibds_slime", *SLIME, seed=8), emit=0.5)
    m_b = mat("M_saibds_bubble", tex_bubble("saibds_bubble", seed=10), emit=0.9, alpha=True)
    tm = t_sphere(1.0, 32, 16)

    def core(f):
        ph = 2 * math.pi * f / n
        q = Quaternion(V(0, 1, 0), ph)
        return [q @ (v * 6.0 * (1 + 0.04 * math.sin(v.x * 4 + ph) * math.sin(v.z * 3 + 2 * ph))) for v in tm[0]]
    sq.add(tm, core, m_c)
    for i in range(8):
        a = 2 * math.pi * i / 8 + rnd.uniform(-0.2, 0.2); ph0 = i / 8; sz = rnd.uniform(0.7, 1.3); tmi = t_ico(1, 1, seed=70 + i, jit=0.2)

        def fn(f, a=a, ph0=ph0, sz=sz, tmi=tmi):
            k = (f / n + ph0) % 1.0                    # kopar, geri kalir, kuculur (dongu)
            p = V(math.cos(a) * 4.5 * (1 - 0.3 * k), -5 - 30 * k, math.sin(a) * 4.5 * (1 - 0.3 * k) - 3 * k * k)
            s_ = sz * (1 - k) ** 0.7 + 0.001
            return xf(tmi[0], p, None, (s_, s_ * (1 + 1.5 * (1 - k)), s_))
        sq.add(tmi, fn, m_s)
    for i in range(6):
        ax = rnd_dir(rnd, 3.2); r = rnd.uniform(7.5, 9.0); ph0 = rnd.uniform(0, 6.28); sz = rnd.uniform(0.8, 1.3)
        b1 = ax.cross(V(0, 0, 1)).normalized() if abs(ax.z) < 0.9 else V(1, 0, 0); b2 = ax.cross(b1)
        bubble(sq, m_b, (lambda f, r=r, ph0=ph0, b1=b1, b2=b2: (b1 * math.cos(ph0 + 2 * math.pi * f / n) + b2 * math.sin(ph0 + 2 * math.pi * f / n)) * r),
               (lambda f, sz=sz: sz), seed=i, res=(10, 5))
    return sq.build(col, loop=True)


@fx("bijudama_blast", skill="bijudama", anchor="carpma noktasi (yer)", start="top hedefe carptiginda", loop=False,
    notes="0-4 lila dort kollu kisa parlama; 2-24 mor -> lila -> soluk asit-yesili kat kat kubbe (R 30 m, 30-62'de soner); yerde 70 m asit-yesil "
          "sok halkasi; 60 lavanta sumuk pelte havaya sacilir, yere inip yayvan leke olur; 34 m asit golu (kenari parlak, ortasi koyu, "
          "kabarcik benekli) + golde patlayan 24 kopuk; hepsi 90'da biter. BEYAZ / GRI kalici toz YOK. Hasar yaricapi oneri 28 m")
def fx_bijudama_blast(col):
    n = 90
    sq = SF.Seq("saiken_bijudama_blast", n)
    rnd = random.Random(631)
    m_core = mat("M_saibdb_glow", tex_band("saibdb_glow", (0.84, 0.66, 0.98), (0.72, 0.52, 0.94), seed=12), emit=2.0)
    m_mid = mat("M_saibdb_mid", tex_band("saibdb_mid", (0.62, 0.36, 0.84), (0.46, 0.24, 0.70), seed=13, alpha=(0.4, 0.7)), emit=1.4, alpha=True)
    m_rim = mat("M_saibdb_rim", tex_band("saibdb_rim", (0.66, 0.90, 0.56), (0.48, 0.74, 0.44), seed=14, alpha=(0.25, 0.6)), emit=1.0, alpha=True)
    m_fl = mat("M_saibdb_flash", tex_streak("saibdb_flash", (0.88, 0.74, 1.0), seed=15, lines=1), emit=3.0, alpha=True)
    m_sh = mat("M_saibdb_shock", tex_streak("saibdb_shock", (0.66, 0.92, 0.50), seed=16, lines=3), emit=1.3, alpha=True)
    m_s = mat("M_saibdb_slime", tex_slime("saibdb_slime", *SLIME, seed=17))
    m_p = mat("M_saibdb_pool", tex_puddle("saibdb_pool", *ACID_PUD, seed=18), emit=0.3, alpha=True)
    m_b = mat("M_saibdb_bubble", tex_bubble("saibdb_bubble", seed=19, tint=0.9), emit=0.9, alpha=True)
    R = 30.0

    def grow(f):
        return 1 - (1 - win(f, 2, 24)) ** 2.4
    for k in range(4):
        tmr = ribbon_topo(9); a = k * math.pi / 2 + math.pi / 4

        def fn(f, a=a, k=k):
            e = (1 - win(f, 0, 4)) if f <= 4 else 0.0
            Ln = (36 if k % 2 == 0 else 24) * (0.6 + 0.4 * win(f, 0, 2))
            d = V(math.cos(a), 0, math.sin(a))
            path = [V(0, 0, 9) + d * (Ln * (j / 8 - 0.5) * 2) for j in range(9)]
            return ribbon_pts(path, [2.0 * e * (1 - abs(j / 4 - 1)) ** 2.5 + 0.001 for j in range(9)], up=V(0, 1, 0))
        sq.add(tmr, fn, m_fl)
    tiers = ((14, 0.40, (9, 13), m_core, 0.0, (22, 36)), (16, 0.80, (6, 9), m_mid, 0.05, (30, 52)), (22, 1.0, (4.5, 7), m_rim, 0.12, (36, 62)))
    for ti, (cnt, rf, rr_, m, lag, fo) in enumerate(tiers):
        for i in range(cnt):
            d = rnd_dir(rnd, 1.5, V(0, 0, 1)); d.z = abs(d.z) * 0.85 + 0.1; d.normalize()
            rr = rnd.uniform(*rr_); ph = rnd.uniform(0, 6.28)
            tm = t_ico(1, 2, seed=100 + ti * 50 + i, jit=0.06)

            def fn(f, d=d, rr=rr, ph=ph, tm=tm, rf=rf, lag=lag, fo=fo):
                gg = grow(f - lag * 20)
                fd = 1 - ss(win(f, *fo))
                s_ = rr * (0.12 + 0.88 * gg) * (1 + 0.08 * math.sin(f * 0.4 + ph)) * fd + 0.001
                c = d * (R * rf * gg * (0.85 + 0.15 * fd)) + V(0, 0, -6 * (1 - fd))
                return xf(tm[0], c, Quaternion(V(0, 0, 1), f * 0.012 + ph), s_)
            sq.add(tm, fn, m)
    tg = t_grid(48, 1)

    def ring(f):
        kk = 1 - (1 - win(f, 3, 28)) ** 2
        e = (1 - ss(win(f, 20, 30))) * (1 if f >= 3 else 0)
        rr = 6 + 64 * kk; w = 6.0 * e + 0.001
        return [V(math.cos(2 * math.pi * i / 48) * (rr + (j - 0.5) * w), math.sin(2 * math.pi * i / 48) * (rr + (j - 0.5) * w), 0.5) for j in range(2) for i in range(49)]
    sq.add(tg, ring, m_sh)
    globs(sq, rnd, m_s, 60, (lambda t: V(0, 0, 6)), (18, 42), (3, 12), (0.8, 2.2), cone=1.1, f_end=88, seed0=300, ground=0.0)

    def pool(a, v, f):
        k = ss(win(f, 10, 40)); e = 1 - ss(win(f, 70, 90))
        r = 34 * v * lobe(a, 3.0) * (0.15 + 0.85 * k)
        z = 0.15 + 0.5 * math.exp(-((v - 0.95) / 0.06) ** 2) * k - 0.6 * (1 - e)
        return V(math.cos(a) * r, math.sin(a) * r, z if k > 0.01 else -1.0)
    polar(sq, m_p, 48, 6, pool)
    for i in range(24):
        a = rnd.uniform(0, 6.28); r = rnd.uniform(4, 30); t0 = rnd.uniform(24, 70); sz = rnd.uniform(0.8, 2.2)
        p0 = V(math.cos(a) * r, math.sin(a) * r, 0.2)
        bubble(sq, m_b, (lambda f, p0=p0, sz=sz: p0 + V(0, 0, sz * 0.6)),
               (lambda f, t0=t0, sz=sz: 0.0 if (f < t0 or f > t0 + 12) else sz * ss(win(f, t0, t0 + 9)) * (1.25 if f > t0 + 10 else 1.0)), seed=i, res=(10, 5))
    return sq.build(col)


# ---------------------------------------------------------------- FUKUSO (Acid_Scattering + Storm b_015-021): asit baloncuk dizisi
@fx("fukuso", skill="fukuso", anchor="root (canavar konumu, +Y ileri, yerde)", start="sk_fukuso kare 14", loop=False,
    notes="Acid_Scattering / Storm: agizdan 14 sabun kopugu (r 3.0-5.8 m) ufurulur, yalpalayip suzulerek 30-75 m one dagilir ve yere yakin "
          "patlar: patlayan her kopuk 6 asit damlasi + yerde 5-6 m limon-yesil yakici leke birakir (zirh eriten alan). Patlamalar kare 34-76; "
          "lekeler 110'da soner. Oneri: kopuk basina hasar yaricapi 6 m")
def fx_fukuso(col):
    n = 110
    sq = SF.Seq("saiken_fukuso", n, step=2)
    rnd = random.Random(651)
    m_b = mat("M_saifk_bubble", tex_bubble("saifk_bubble", seed=21, tint=0.95), emit=0.9, alpha=True)
    m_a = mat("M_saifk_acid", tex_slime("saifk_acid", *ACID, seed=22), emit=0.6)
    m_p = mat("M_saifk_stain", tex_puddle("saifk_stain", *ACID_PUD, seed=23, alpha=0.9), emit=0.3, alpha=True)
    for i in range(14):
        t0 = i * 0.9; tp = rnd.uniform(34, 76); sz = rnd.uniform(3.0, 5.8)
        tgt = V(rnd.uniform(-16, 16), rnd.uniform(30, 75), sz * 0.9 + rnd.uniform(0, 3))
        ph = rnd.uniform(0, 6.28)

        def pos(f, t0=t0, tp=tp, tgt=tgt, ph=ph):
            m0 = mouth_at("sk_fukuso", 14 + min(f, 12))
            k = ss(win(f, t0 + 2, tp))
            p = m0.lerp(tgt, k) + V(math.sin(f * 0.18 + ph) * 2.0, 0, 3.5 * math.sin(math.pi * k) + math.sin(f * 0.23 + ph) * 0.8)
            return p + V(0, 1.5, 0) * (1 - k)

        def size(f, t0=t0, tp=tp, sz=sz):
            if f < t0 or f > tp + 2:
                return 0.0
            return sz * ss(win(f, t0, t0 + 6)) * (1 + 0.3 * win(f, tp, tp + 2))
        bubble(sq, m_b, pos, size, seed=i)
        land = V(tgt.x, tgt.y, 0)
        for j in range(6):
            d = rnd_dir(rnd, 1.2, V(0, 0, 1)); sp = rnd.uniform(6, 14); dsz = rnd.uniform(0.3, 0.6); tmi = t_ico(1, 1, seed=400 + i * 6 + j, jit=0.2)

            def fn(f, d=d, sp=sp, dsz=dsz, tmi=tmi, tp=tp, tgt=tgt):
                if f < tp + 1:
                    return xf(tmi[0], tgt, scale=0.001)
                t = (f - tp - 1) / FPS
                p = tgt + d * sp * t + V(0, 0, -0.5 * GRAV * t * t)
                if p.z < 0.1:
                    return xf(tmi[0], V(p.x, p.y, 0.1), scale=0.001)
                return xf(tmi[0], p, scale=dsz)
            sq.add(tmi, fn, m_a)

        def stain(a, v, f, tp=tp, land=land, sz=sz, i=i):
            k = ss(win(f, tp + 3, tp + 12)); e = 1 - ss(win(f, 92, 110))
            r = (2.6 + sz * 0.9) * v * lobe(a, i * 1.3, 1.6) * k * e + 0.001
            return land + V(math.cos(a) * r, math.sin(a) * r, 0.12 + 0.01 * i)
        polar(sq, m_p, 16, 2, stain)
    return sq.build(col)


# ---------------------------------------------------------------- YAPISKAN SUMUK (kaynak yok -> saiken_slime_story.md)
@fx("slime", skill="slime", anchor="root (canavar konumu, +Y ileri, yerde)", start="sk_slime kare 16", loop=False,
    notes="agizdan yere kalin lavanta-beyaz sumuk akintisi (kare 0-26) + uzerinden kopan pelteler; onde (y 44) loblu kenarli, kenari kabarik, "
          "parlak cizgili sumuk golu 0 -> r 24 m (kare 4-40), 40-150 yavasca nefes alir gibi kabarir (yapisan alan), uzerinde kabarcik "
          "sisip patlar; 150-180 yere cokup soner. Oyun: yapisma / yavaslatma yaricapi 24 m, merkez y 44 (fx_k ile hedef uzakligina olcekle)")
def fx_slime(col):
    n = 180
    sq = SeqT("saiken_slime", n, dense((0, 48, 2), (52, 148, 8), (150, 180, 3)))
    rnd = random.Random(661)
    m_s = mat("M_saisl_slime", tex_slime("saisl_slime", *SLIME, seed=31), emit=0.25)
    m_p = mat("M_saisl_pool", tex_slime("saisl_pool", *SLIME, seed=32, streaks=11))
    m_b = mat("M_saisl_bubble", tex_bubble("saisl_bubble", seed=33), emit=0.9, alpha=True)
    P = V(0, 44, 0)
    tmt = t_tube(16, 10)

    def stream(f):
        m0 = mouth_at("sk_slime", 16 + f) + V(0, 0.5, -0.8)
        e = ss(win(f, 0, 4)) * (1 - ss(win(f, 22, 30)))
        land = V(0, 30 + 4 * math.sin(f * 0.2), 0)
        path = []; rr = []
        for j in range(17):
            u = j / 16
            uu = u if f < 22 else max(u, win(f, 22, 30))        # uc yukaridan kopar, govde yere iner
            p = m0.lerp(land, uu) + V(0, 9 * math.sin(math.pi * uu) * (1 - uu * 0.4), 0)
            p.z = m0.z * (1 - uu ** 1.7) + 0.5
            path.append(p + V(0.8 * math.sin(f * 0.4 + u * 7), 0, 0))
            rr.append((2.2 - 0.9 * u + 0.5 * math.sin(f * 0.6 - u * 9)) * e + 0.01)
        return tube_pts(path, rr, 10)
    sq.add(tmt, stream, m_s)
    globs(sq, rnd, m_s, 22, (lambda t: mouth_at("sk_slime", 16 + t) + V(0, 4, -6)), (4, 12), (2, 24), (0.6, 1.5), cone=0.8,
          up=V(0, 0.6, -0.8).normalized(), f_end=150, seed0=500, ground=0.0)

    def pool(a, v, f):
        k = 1 - (1 - win(f, 4, 40)) ** 2.2; e = 1 - ss(win(f, 150, 180))
        br = 1 + 0.04 * math.sin(f * 0.12) * (1 if f > 40 else 0)
        r = 24 * v * lobe(a, 1.3, 1.3) * (0.1 + 0.9 * k) * br * (0.7 + 0.3 * e)
        z = (0.9 * (1 - v * v) + 1.0 * math.exp(-((v - 0.93) / 0.07) ** 2)) * k * e + 0.08 + 0.25 * math.sin(a * 7 + v * 9 + f * 0.1) * v * k * e
        return P + V(math.cos(a) * r, math.sin(a) * r * 0.85, z if k > 0.01 else -1.0)
    polar(sq, m_p, 56, 8, pool)
    for i in range(14):
        a = rnd.uniform(0, 6.28); r = rnd.uniform(2, 18); t0 = rnd.uniform(40, 130); sz = rnd.uniform(0.7, 1.6)
        p0 = P + V(math.cos(a) * r, math.sin(a) * r * 0.85, 0.9)
        bubble(sq, m_b, (lambda f, p0=p0, sz=sz: p0 + V(0, 0, sz * 0.5)),
               (lambda f, t0=t0, sz=sz: 0.0 if (f < t0 or f > t0 + 18) else sz * ss(win(f, t0, t0 + 14))), seed=i, res=(10, 5))
    return sq.build(col)


# ---------------------------------------------------------------- ASIT SISI (kaynak yok -> saiken_acid_mist_story.md)
@fx("acid_mist", skill="acid_mist", anchor="root (canavar konumu, +Y ileri, yerde)", start="sk_acid_mist kare 18", loop=False,
    notes="agizdan limon-yesili yari saydam sis tutamlari ufurulur (0-30, bas saga-sola savrulur), one-asagi akip yerde 4-10 m yuksekliginde "
          "yuvarlanan, yavasca genisleyen alcak sis tabakasi olur (merkez y 50, yaricap ~36 m); icinden kucuk asit damlalari kaynar. "
          "160-200 seyrelip soner. Oyun: yanma alani r 34 m merkez y 50; gorus azaltma yok (Homatsu'dan ayri)")
def fx_acid_mist(col):
    n = 200
    sq = SeqT("saiken_acid_mist", n, dense((0, 60, 2), (63, 159, 4), (160, 200, 3)))
    rnd = random.Random(671)
    m_a = mat("M_saiam_mist", tex_mist("saiam_mist", (0.62, 0.84, 0.36), (0.82, 0.96, 0.56), seed=41), emit=0.7, alpha=True)
    m_b = mat("M_saiam_mist2", tex_mist("saiam_mist2", (0.50, 0.72, 0.30), (0.72, 0.90, 0.46), seed=42, alpha=0.5), emit=0.6, alpha=True)
    m_d = mat("M_saiam_drop", tex_slime("saiam_drop", *ACID, seed=43), emit=0.5)
    C = V(0, 50, 0)
    for i in range(64):
        t0 = rnd.uniform(0, 30); a = rnd.uniform(0, 6.28); rr = math.sqrt(rnd.random()) * 30
        dst = C + V(math.cos(a) * rr, math.sin(a) * rr * 0.8, 0)
        h = rnd.uniform(3, 8); sz = rnd.uniform(5, 9); drift = V(math.cos(a), math.sin(a), 0) * rnd.uniform(2, 7)
        tm = t_ico(1, 1, seed=700 + i, jit=0.3, stretch=(1.3, 1.3, 0.75))
        sw = rnd.uniform(-1, 1); ph = rnd.uniform(0, 6.28)

        def fn(f, t0=t0, dst=dst, h=h, sz=sz, drift=drift, tm=tm, sw=sw, ph=ph):
            if f < t0:
                return xf(tm[0], mouth_at("sk_acid_mist", 18), scale=0.001)
            m0 = mouth_at("sk_acid_mist", 18 + t0)
            k = 1 - (1 - win(f, t0, t0 + 34)) ** 2.0
            dd = dst + V(sw * 10, 0, 0) * (1 - k)
            p = m0.lerp(dd, k) + V(0, 0, h * k) + drift * win(f, t0 + 34, n) + V(math.sin(f * 0.05 + ph) * 1.5, 0, math.sin(f * 0.07 + ph) * 0.8)
            e = 1 - ss(win(f, 160, 200))
            s_ = sz * (0.25 + 0.75 * ss(win(f, t0, t0 + 20))) * (1 + 0.25 * win(f, 40, 160)) * (0.4 + 0.6 * e) + 0.001
            p.z -= (1 - e) * 3
            return xf(tm[0], p, Quaternion(V(0, 0, 1), f * 0.01 + ph), s_)
        sq.add(tm, fn, m_a if i % 3 else m_b)
    for i in range(30):
        a = rnd.uniform(0, 6.28); rr = math.sqrt(rnd.random()) * 28; t0 = rnd.uniform(36, 150); sz = rnd.uniform(0.3, 0.6)
        p0 = C + V(math.cos(a) * rr, math.sin(a) * rr * 0.8, 0.3); hz = rnd.uniform(6, 12); tmi = t_ico(1, 0, seed=800 + i, jit=0.15)

        def fn(f, p0=p0, t0=t0, sz=sz, hz=hz, tmi=tmi):
            k = win(f, t0, t0 + 12)
            if f < t0 or k >= 1:
                return xf(tmi[0], p0, scale=0.001)
            return xf(tmi[0], p0 + V(0, 0, hz * k), scale=sz * (1 - k * 0.6))
        sq.add(tmi, fn, m_d)
    return sq.build(col)


# ---------------------------------------------------------------- FUKUSO ARASHI (kaynak yok -> story)
@fx("fukuso_arashi", skill="fukuso_arashi", anchor="hedef alan merkezi (yer)", start="sk_fukuso_arashi kare 30", loop=False,
    notes="gokyuzu kopuk firtinasi: 90 asit kopugu (r 1.2-4.5 m) 60-110 m yukseklikte belirip salinarak duser (kare 0-150), yere degince "
          "patlar: 3 asit damlasi + 4-7 m limon-yesil leke. Alan yaricapi 60 m; lekeler 210'da soner. Oyun: kopuk basina r 6 m hasar, "
          "toplam alan r 60 m")
def fx_fukuso_arashi(col):
    n = 210
    sq = SeqT("saiken_fukuso_arashi", n, dense((0, 210, 4)))
    rnd = random.Random(681)
    m_b = mat("M_saifa_bubble", tex_bubble("saifa_bubble", seed=51, tint=0.95), emit=0.9, alpha=True)
    m_b2 = mat("M_saifa_bubble2", tex_bubble("saifa_bubble2", seed=52, tint=0.85), emit=0.9, alpha=True)
    m_a = mat("M_saifa_acid", tex_slime("saifa_acid", *ACID, seed=53), emit=0.6)
    m_p = mat("M_saifa_stain", tex_puddle("saifa_stain", *ACID_PUD, seed=54, alpha=0.9), emit=0.3, alpha=True)
    for i in range(90):
        a = rnd.uniform(0, 6.28); rr = math.sqrt(rnd.random()) * 58
        x0 = V(math.cos(a) * rr, math.sin(a) * rr, 0)
        sz = rnd.uniform(1.2, 4.5); z0 = rnd.uniform(60, 110); t0 = rnd.uniform(0, 110)
        vz = rnd.uniform(9, 16) * (1.2 - sz / 9)
        tl = t0 + (z0 - sz) / vz * FPS                       # yere degme karesi
        ph = rnd.uniform(0, 6.28); sw = rnd.uniform(2, 6)

        def pos(f, x0=x0, z0=z0, t0=t0, vz=vz, ph=ph, sw=sw):
            t = max(0.0, (f - t0) / FPS)
            return x0 + V(math.sin(t * 1.3 + ph) * sw, math.cos(t * 1.1 + ph) * sw * 0.6, z0 - vz * t)

        def size(f, t0=t0, tl=tl, sz=sz):
            if f < t0 or f > tl + 1:
                return 0.0
            return sz * ss(win(f, t0, t0 + 8)) * (1 + 0.3 * win(f, tl - 1, tl + 1))
        bubble(sq, m_b if i % 2 else m_b2, pos, size, seed=i, res=(10, 5))
        for j in range(3):
            d = rnd_dir(rnd, 1.2, V(0, 0, 1)); sp = rnd.uniform(6, 12); tmi = t_ico(1, 0, seed=900 + i * 3 + j, jit=0.2)

            def fn(f, d=d, sp=sp, tmi=tmi, tl=tl, pos=pos):
                if f < tl:
                    return xf(tmi[0], V(0, 0, -2), scale=0.001)
                t = (f - tl) / FPS
                p = pos(tl) + d * sp * t + V(0, 0, -0.5 * GRAV * t * t)
                return xf(tmi[0], p, scale=0.001 if p.z < 0.1 else 0.45)
            sq.add(tmi, fn, m_a)

        def stain(av, v, f, tl=tl, pos=pos, sz=sz, i=i):
            k = ss(win(f, tl, tl + 8)); e = 1 - ss(win(f, 185, 210))
            c = pos(tl); c.z = 0.12 + 0.004 * (i % 25)
            r = (3 + sz * 0.8) * v * lobe(av, i * 0.7, 1.6) * k * e + 0.001
            return c + V(math.cos(av) * r, math.sin(av) * r, 0)
        polar(sq, m_p, 12, 1, stain)
    return sq.build(col)


# ---------------------------------------------------------------- NENKO SHINSHOKU (kaynak yok -> story)
@fx("nenko_shinshoku", skill="nenko_shinshoku", anchor="root (canavar konumu, +Y ileri, yerde)", start="sk_nenko_shinshoku kare 26", loop=False,
    notes="karin yere carpinca agiz ve karin altindan one kalin sumuk seli: govdeden (y 16) baslayip 110 m one akar (0-60), eni 16'dan 60 m'ye "
          "acilir, onunde kabarik yuvarlanan dalga sirti ve sicrayan pelteler; yuzeyde parlak akis cizgileri. 60-150 yapiskan yol olarak kalir "
          "(hafif dalgalanir), 150-180 cokup soner. Oyun: alan = y 16-110, yarim en x <= 8 + 0.24*(y-16); zirh eritme + yapisma")
def fx_nenko(col):
    n = 180
    sq = SeqT("saiken_nenko_shinshoku", n, dense((0, 66, 2), (70, 146, 8), (150, 180, 3)))
    rnd = random.Random(691)
    m_s = mat("M_sainn_flood", tex_slime("sainn_flood", *SLIME, seed=61, streaks=14))
    m_g = mat("M_sainn_glob", tex_slime("sainn_glob", *SLIME, seed=62), emit=0.25)
    m_b = mat("M_sainn_bubble", tex_bubble("sainn_bubble", seed=63), emit=0.9, alpha=True)
    NU, NV = 26, 34
    Y0 = 16.0

    def front(f):
        return Y0 + 94 * (1 - (1 - win(f, 0, 60)) ** 2.0)

    def half_w(y):
        return 8 + 0.24 * (y - Y0)
    tg = t_grid(NU, NV)

    def flood(f):
        yf = front(f); e = 1 - ss(win(f, 150, 180)); out = []
        for j in range(NV + 1):
            v = j / NV
            y = Y0 - 4 + (yf - Y0 + 4) * v
            hw = half_w(y) * (1 + 0.08 * math.sin(y * 0.21 + 1.3) + 0.05 * math.sin(y * 0.5)) * (0.55 + 0.45 * ss(win(f, 0, 14)))
            for i in range(NU + 1):
                u = i / NU * 2 - 1
                edge = 1 - abs(u) ** 2.5
                h = (2.6 * (1 - v) + 1.0) * edge
                h += 3.2 * math.exp(-((v - 0.96) / 0.05) ** 2) * edge * (1 if f < 70 else 1 - ss(win(f, 70, 110)) * 0.7)
                h += 0.35 * math.sin(y * 0.45 - f * 0.25 + u * 3) * edge
                h = h * e - (1 - e) * 1.0
                out.append(V(u * hw * (1 + 0.04 * math.sin(f * 0.1 + v * 6)), y, max(-1.0, h) + 0.08))
        return out
    sq.add(tg, flood, m_s)
    tmt = t_tube(12, 10)

    def tongue(f):                      # agizdan sele dusen kalin dil (ilk 30 kare)
        m0 = mouth_at("sk_nenko_shinshoku", 26 + f) + V(0, 0, -1)
        e = ss(win(f, 0, 4)) * (1 - ss(win(f, 26, 36)))
        land = V(0, Y0 + 6, 1)
        path = [m0.lerp(land, j / 12) + V(0, 4 * math.sin(math.pi * j / 12), 0) for j in range(13)]
        return tube_pts(path, [(2.4 - 0.8 * j / 12) * e + 0.01 for j in range(13)], 10)
    sq.add(tmt, tongue, m_g)

    def front_c(f):
        yf = front(f)
        return V(rnd.uniform(-1, 1) * half_w(yf) * 0.6, yf - 2, 3)
    for i in range(40):
        t0 = rnd.uniform(2, 56); xx = rnd.uniform(-0.8, 0.8)
        globs(sq, rnd, m_g, 1, (lambda t, xx=xx: V(xx * half_w(front(t)), front(t) - 1, 3.5)), (8, 18), (t0, t0 + 0.1), (0.8, 1.8), cone=0.7,
              up=V(0, 0.7, 0.7).normalized(), f_end=150, seed0=1000 + i, ground=0.3)
    for i in range(16):
        y = rnd.uniform(Y0 + 8, 104); t0 = rnd.uniform(60, 140); sz = rnd.uniform(0.8, 1.8); xx = rnd.uniform(-0.7, 0.7)
        p0 = V(xx * half_w(y), y, 1.6)
        bubble(sq, m_b, (lambda f, p0=p0, sz=sz: p0 + V(0, 0, sz * 0.4)),
               (lambda f, t0=t0, sz=sz, y=y: 0.0 if (f < t0 or f > t0 + 16 or front(f) < y) else sz * ss(win(f, t0, t0 + 12))), seed=i, res=(10, 5))
    return sq.build(col)


# ---------------------------------------------------------------- HIRUMA (Leech_Gap: koyu mor sulugumsu canli)
@fx("hiruma", skill="hiruma", anchor="root (canavar konumu, +Y ileri); hedef ornekte (0, 50, 4)", start="sk_hiruma kare 12", loop=False,
    notes="Leech_Gap: agizdan 5 koyu mor, halka bogumlu sulugumsu ip hedefe atilir (0-10), uclarinda vantuz agizlar hedefe yapisir; ipler sarkar "
          "ve hedeften agza dogru 4 nabiz (sisik bogum, icinde soluk yesil-lila parilti) akar: kare 10 / 22 / 34 / 46 (karin sisi ile ayni an). "
          "52'de ortadan kopar, uclar 52-63 geri cekilip duser. Oyun: hedef ornekte 50 m; ip uclarini hedef gogsune tasimak icin "
          "y ekseninde fx_k = D/50 olcekle (kalinlik korunur sayilir)")
def fx_hiruma(col):
    n = 64
    sq = SF.Seq("saiken_hiruma", n, step=2)
    rnd = random.Random(701)
    m_l = mat("M_saihr_leech", tex_leech("saihr_leech", seed=71), rough=0.4)
    m_p = mat("M_saihr_pulse", tex_slime("saihr_pulse", (0.70, 0.88, 0.62), (0.56, 0.50, 0.80), (0.92, 1.0, 0.86), seed=72), emit=1.2)
    TG = V(0, 50, 4)
    NS, NR = 28, 8
    pulses = (10, 22, 34, 46)
    for i in range(5):
        off = V((i - 2) * 1.6, 0, (1 - abs(i - 2)) * 0.8 - 0.4)
        tgo = TG + V((i - 2) * 1.4, 0, rnd.uniform(-1.5, 1.5))
        ph = rnd.uniform(0, 6.28); sag = rnd.uniform(5, 9)
        tmt = t_tube(NS, NR)

        def path_at(f, off=off, tgo=tgo, ph=ph, sag=sag, i_=i):
            m0 = mouth_at("sk_hiruma", 12 + f) + off * 0.6
            L = ss(win(f, 0, 10))
            pts = []
            for j in range(NS + 1):
                u = j / NS * L
                p = m0.lerp(tgo, u)
                p.z -= sag * math.sin(math.pi * u) * (0.3 + 0.7 * L)
                p.x += (i_ - 2) * 5.0 * math.sin(math.pi * u) + 1.4 * math.sin(u * 9 + f * 0.3 + ph) * (1 - u)
                pts.append(p)
            return pts

        def tube(f, path_at=path_at, i=i):
            pts = path_at(f)
            br = 26 if f < 52 else int(26 - 26 * 0)       # kopma noktasi
            rr = []
            for j in range(NS + 1):
                u = j / NS
                r = 0.55 + 0.1 * math.sin(u * 30 + f * 0.8)
                for p0 in pulses:                      # nabiz: hedeften (u=1) agiza (u=0) 10 karede akar
                    k = win(f, p0, p0 + 10)
                    if 0 < k < 1:
                        r += 1.5 * math.exp(-((u - (1 - k)) / 0.05) ** 2)
                if f >= 52:                            # kopma: orta (u ~0.55) incelir, iki yarim geri cekilir
                    kk = ss(win(f, 52, 62))
                    r *= (1 - math.exp(-((u - 0.55) / 0.12) ** 2) * min(1.0, kk * 4)) * (1 - kk)
                rr.append(r + 0.005)
            if f >= 52:
                kk = ss(win(f, 52, 62)); m0 = pts[0]; t0 = pts[-1]
                pts = [(m0.lerp(p, 1 - 0.6 * kk) if j < NS * 0.55 else t0.lerp(p, 1 - 0.6 * kk)) + V(0, 0, -6 * kk * kk) for j, p in enumerate(pts)]
            return tube_pts(pts, rr, NR)
        sq.add(tmt, tube, m_l)
        tmc = t_ico(1, 1, seed=1100 + i, jit=0.1, stretch=(1, 1, 0.6))

        def cup(f, path_at=path_at, tmc=tmc):
            pts = path_at(f)
            e = ss(win(f, 7, 10)) * (1 - ss(win(f, 52, 60)))
            d = (pts[-1] - pts[-2]); q = V(0, 0, 1).rotation_difference(d.normalized()) if d.length > 1e-4 else Quaternion()
            return xf(tmc[0], pts[-1], q, (1.2 * e + 0.001, 1.2 * e + 0.001, 0.8 * e + 0.001))
        sq.add(tmc, cup, m_l)
        for p0 in pulses:
            tmg = t_ico(1, 1, seed=1200 + i * 4 + p0, jit=0.1)

            def glow(f, path_at=path_at, tmg=tmg, p0=p0):
                k = win(f, p0, p0 + 10)
                if not (0 < k < 1):
                    return xf(tmg[0], V(0, 0, -5), scale=0.001)
                pts = path_at(f); u = (1 - k) * NS
                j = int(min(NS - 1, u)); p = pts[j].lerp(pts[j + 1], u - j)
                return xf(tmg[0], p, scale=1.35 * math.sin(math.pi * k) ** 0.5 + 0.05)
            sq.add(tmg, glow, m_p)
    return sq.build(col)


# ---------------------------------------------------------------- CHIROKYU (Acid_Spray: agizdan somon-pembe asit gazi)
@fx("chirokyu", skill="chirokyu", anchor="root (canavar konumu, +Y ileri, yerde)", start="sk_chirokyu kare 12", loop=False,
    notes="Acid_Spray: agiz yarigindan one-asagi acilan koni bicimli yogun somon-pembe gaz (18 akis cizgisi seridi, kare 0-30 surekli); "
          "yere vurdugu yerde (y 30-70) toon 3 tonlu pembe bulut yumrulari kabarir ve disa yuvarlanir (kare 4-60), 60-84 cokup soner. "
          "Oyun: koni agizdan 70 m, yer alani r 30 m merkez y 50, bulut yigini 25 m yukseklige kadar; curutme hasari. (Asit Sisi'nden ayri: o yesil, alcak, uzun sureli)")
def fx_chirokyu(col):
    n = 84
    sq = SF.Seq("saiken_chirokyu", n, step=2)
    rnd = random.Random(711)
    m_j = mat("M_saick_jet", tex_streak("saick_jet", (0.98, 0.62, 0.54), seed=81, lines=5, alpha=1.6), emit=1.0, alpha=True)
    m_j2 = mat("M_saick_jet2", tex_streak("saick_jet2", (0.86, 0.46, 0.44), seed=82, lines=3, alpha=1.6), emit=0.9, alpha=True)
    m_c = mat("M_saick_cloud", tex_puff("saick_cloud", *PINK, seed=83))
    for i in range(26):
        x0 = (i / 25 - 0.5) * 12; spread = (i / 25 - 0.5) * 40 + rnd.uniform(-3, 3)
        yl = rnd.uniform(34, 62); ph = rnd.uniform(0, 6.28); tmr = ribbon_topo(12)

        def fn(f, x0=x0, spread=spread, yl=yl, ph=ph):
            m0 = mouth_at("sk_chirokyu", 12 + min(f, 30)) + V(x0 * 0.5, 0.5, 0)
            e = ss(win(f, 0, 4)) * (1 - ss(win(f, 28, 38)))
            grow = ss(win(f, 0, 8))
            land = V(spread, yl, 0.5)
            path = []; ws = []
            for j in range(12):
                u = j / 11 * grow
                p = m0.lerp(land, u); p.z = m0.z * (1 - u) ** 1.3 + 0.5
                p.x += 0.8 * math.sin(f * 0.5 + j * 0.9 + ph)
                path.append(p); ws.append((1.0 + 4.0 * u) * e + 0.001)
            return ribbon_pts(path, ws, up=V(0, 0, 1), cross=(i % 2 == 0))
        sq.add(tmr, fn, m_j if i % 3 else m_j2)
    for i in range(80):
        a = rnd.uniform(-1.4, 1.4) + math.pi / 2; rr = rnd.uniform(0, 38); t0 = rnd.uniform(4, 30)
        c0 = V(0, 50, 0) + V(math.cos(a) * rr, (math.sin(a) - 1) * rr * 0.9 + 4, 0)
        out = V(c0.x, c0.y - 50, 0); out = out.normalized() if out.length > 1e-3 else V(0, 1, 0)
        sz = rnd.uniform(9, 16) * (1.25 - rr / 70); roll = rnd.uniform(5, 14); hz = rnd.uniform(0, 1) ** 2 * 10
        tm = t_ico(1, 2, seed=1300 + i, jit=0.18)

        def fn(f, c0=c0, out=out, sz=sz, roll=roll, t0=t0, tm=tm, hz=hz):
            if f < t0:
                return xf(tm[0], c0, scale=0.001)
            k = 1 - (1 - win(f, t0, t0 + 40)) ** 2
            e = 1 - ss(win(f, 58, 84))
            s_ = sz * (0.2 + 0.8 * k) * (0.3 + 0.7 * e) + 0.001
            p = c0 + out * roll * k + V(0, 0, s_ * 0.6 + hz * k - (1 - e) * 3)
            return xf(tm[0], p, Quaternion(V(0, 0, 1), f * 0.02 + t0), (s_ * 1.15, s_ * 1.15, s_ * 0.95))
        sq.add(tm, fn, m_c)
    return sq.build(col)


# ---------------------------------------------------------------- MIZUAME NABARA (Water_Release_Syrup_Capture_Field)
@fx("mizuame_nabara", skill="mizuame_nabara", anchor="root (canavar konumu, +Y ileri, yerde)", start="sk_mizuame_nabara kare 16", loop=False,
    notes="Syrup_Capture_Field: agizdan amber-bej kalin surup akintisi soldan saga suruklenir (kare 0-24, bas savrulmasiyla ayni), yerde "
          "govdenin onunde 20-68 m, +-46 derece yelpaze bicimli dalgali surup tarlasi soldan saga dogru yayilir; yuzeyde kabarik iplik sirtlari ve parlak akis cizgileri, "
          "6 yapiskan halat sirti. 24-170 yapiskan alan olarak kalir (yavas dalga), 170-200 cokup soner. Oyun: yelpaze alan r 20-68 m, aci +-46 derece (+Y ekseninden); yapisma")
def fx_mizuame(col):
    n = 200
    sq = SeqT("saiken_mizuame_nabara", n, dense((0, 50, 2), (54, 166, 8), (170, 200, 3)))
    rnd = random.Random(721)
    m_s = mat("M_saimz_syrup", tex_slime("saimz_syrup", *SYRUP, seed=91, streaks=12, alpha=0.88), rough=0.3, alpha=True)
    m_r = mat("M_saimz_rope", tex_slime("saimz_rope", *SYRUP, seed=92, streaks=4), rough=0.3)
    R0, R1, TH = 20.0, 68.0, 0.80          # yelpaze: govdenin onunde 20-68 m, +-46 derece
    NU, NV = 44, 14

    def sweep(f):            # akintinin yere degdigi aci (soldan saga)
        return -TH + 2 * TH * ss(win(f, 0, 24))

    def rev_at(f, th):
        return ss((sweep(f) - th) / 0.16 + 1.0) if f < 30 else 1.0
    tg = t_grid(NU, NV)

    def field(f):
        e = 1 - ss(win(f, 170, 200)); out = []
        for j in range(NV + 1):
            v = j / NV
            for i in range(NU + 1):
                u = i / NU
                th = -TH + 2 * TH * u
                rev = rev_at(f, th)
                r_out = R1 * lobe(th * 4, 2.1, 1.4)
                r_in = R0 * lobe(th * 5, 0.7, 0.8)
                r = r_in + (r_out - r_in) * v
                r = r_in + (r - r_in) * (0.25 + 0.75 * rev)
                edge = (1 - abs(2 * v - 1) ** 3) * (1 - abs(2 * u - 1) ** 5)
                h = (0.6 + 1.1 * math.sin(r * 0.22 - f * 0.07 + th * 1.5) ** 2) * edge
                th2 = th + 0.03 * math.sin(r * 0.2 + f * 0.05)
                z = (h * rev * e if rev > 0.02 else -1.0) + 0.06 - (1 - e) * 0.8
                out.append(V(math.sin(th2) * r, math.cos(th2) * r, z))
        return out
    sq.add(tg, field, m_s)
    tmt = t_tube(14, 10)

    def pour(f):
        m0 = mouth_at("sk_mizuame_nabara", 16 + f) + V(0, 0.5, -0.6)
        e = ss(win(f, 0, 3)) * (1 - ss(win(f, 22, 30)))
        th = sweep(f); rl = (R0 + R1) * 0.42
        land = V(math.sin(th) * rl, math.cos(th) * rl, 0.5)
        path = []
        for j in range(15):
            u = j / 14
            p = m0.lerp(land, u); p.z = m0.z * (1 - u ** 1.5) + 0.5
            p.x = m0.x + (land.x - m0.x) * u ** 0.7
            path.append(p)
        return tube_pts(path, [(2.0 - 0.6 * j / 14 + 0.3 * math.sin(f * 0.7 - j)) * e + 0.01 for j in range(15)], 10)
    sq.add(tmt, pour, m_r)
    for k in range(6):
        rk = R0 + 5 + k * (R1 - R0 - 12) / 5; ph = rnd.uniform(0, 6.28); tmt2 = t_tube(30, 6)

        def rope(f, rk=rk, ph=ph):
            e = 1 - ss(win(f, 170, 200))
            pts = []; rr = []
            for j in range(31):
                u = j / 30; th = (-TH + 0.08) + (2 * TH - 0.16) * u
                rev = rev_at(f, th)
                r = rk + 2.5 * math.sin(th * 9 + ph)
                pts.append(V(math.sin(th) * r, math.cos(th) * r, 1.4 + 0.5 * math.sin(th * 12 + ph - f * 0.06)))
                rr.append(0.75 * rev * e * (1 - abs(2 * u - 1) ** 4) + 0.005)
            return tube_pts(pts, rr, 6)
        sq.add(tmt2, rope, m_r)
    return sq.build(col)


# ---------------------------------------------------------------- SHABONDAMA (Bubble_Drift, Bubble_barrier_technique)
@fx("shabondama_blow", skill="shabondama", anchor="mouth (+Y ileri)", start="sk_shabondama kare 14", loop=False,
    notes="Bubble_Drift: agizda dev sabun kopugu sisirilir (r 0.5 -> 6.5 m, kare 0-16, agiz ile zar arasinda ince sumuk boynu), kare 16'da "
          "kopar ve one suzulur (16-30, 14 m). Oyun 30'dan sonra kopugu hedefe tasir ve hedefte shabondama_trap'i oynatir")
def fx_shabondama_blow(col):
    n = 30
    sq = SF.Seq("saiken_shabondama_blow", n, step=1)
    m_b = mat("M_saisb_bubble", tex_bubble("saisb_bubble", seed=101), emit=0.9, alpha=True)
    m_n = mat("M_saisb_neck", tex_slime("saisb_neck", *SLIME, seed=102, alpha=0.6, streaks=3), emit=0.4, alpha=True)

    def size(f):
        return 0.5 + 6.0 * ss(win(f, 0, 16)) + 0.25 * math.sin(f * 0.9) * (1 - win(f, 16, 30))

    def pos(f):
        return V(0, 1.0 + size(f) * 0.95 + 14 * ss(win(f, 16, 30)), 0.6 * math.sin(f * 0.3))
    bubble(sq, m_b, pos, size, seed=3, res=(28, 14), wob=0.05)
    tmt = t_tube(8, 10)

    def neck(f):
        c = pos(f); r = size(f)
        e = 1 - ss(win(f, 14, 19))
        b = c - V(0, r * 0.98, 0)
        a = V(0, 0.2, 0)
        b = a.lerp(b, 1 + 0.3 * win(f, 14, 19))
        pts = [a.lerp(b, j / 8) for j in range(9)]
        return tube_pts(pts, [(1.0 - 0.6 * math.sin(math.pi * j / 8)) * e + 0.005 for j in range(9)], 10)
    sq.add(tmt, neck, m_n)
    return sq.build(col)


@fx("shabondama_trap", skill="shabondama", anchor="hedef (yer, hedefin ayak noktasi)", start="kopuk hedefe vardiginda", loop=False,
    notes="Bubble_Drift / Bubble_barrier: kopuk (r 6.5) -Y'den suzulup gelir (0-10), hedefi icine alir ve bir an yassilip toparlanir (10-18), "
          "yukari suzulur (merkez z 6 -> 26, kare 18-96, hafif salinim), kare 100'de patlar: 26 zar parcasi (kivrik, gokkusagi) + 30 su damlasi "
          "duser, 130'da biter. Oyun: hedef kopuk merkezine kilitli (z merkez-1.5), 100'de serbest + yere carpma hasari")
def fx_shabondama_trap(col):
    n = 130
    sq = SF.Seq("saiken_shabondama_trap", n, step=2)
    rnd = random.Random(741)
    m_b = mat("M_saist_bubble", tex_bubble("saist_bubble", seed=111), emit=0.9, alpha=True)
    m_f = mat("M_saist_film", tex_bubble("saist_film", seed=112, tint=1.0), emit=1.0, alpha=True)
    m_d = mat("M_saist_drop", tex_slime("saist_drop", (0.80, 0.92, 1.0), (0.62, 0.76, 0.92), (1.0, 1.0, 1.0), seed=113, alpha=0.7), emit=0.6, alpha=True)

    def cen(f):
        z = 6.5 + 19.5 * ss(win(f, 18, 96))
        return V(1.2 * math.sin(f * 0.07) * win(f, 18, 40), -22 * (1 - ss(win(f, 0, 10))) + 0.8 * math.sin(f * 0.05) * win(f, 18, 40), z)
    tm = t_sphere(1.0, 28, 14)

    def skin(f):
        c = cen(f)
        if f > 100:
            return [c + v * 0.001 for v in tm[0]]
        sq_ = 0.18 * math.sin(math.pi * win(f, 10, 18)) * (1 - win(f, 10, 18))
        pre = 1 + 0.12 * win(f, 96, 100)
        out = []
        for v in tm[0]:
            w = 1 + 0.03 * math.sin(v.x * 3 + f * 0.5) * math.sin(v.z * 2 - f * 0.4)
            out.append(c + V(v.x * (1 + sq_), v.y * (1 + sq_), v.z * (1 - sq_)) * 6.5 * w * pre)
        return out
    sq.add(tm, skin, m_b)
    for i in range(26):
        d = rnd_dir(rnd, 3.14); sp = rnd.uniform(8, 18); sz = rnd.uniform(1.2, 2.6); ax = rnd_dir(rnd, 3.14); spin = rnd.uniform(4, 10)
        tmr = t_grid(4, 2)
        b1 = d.cross(V(0, 0, 1)).normalized() if abs(d.z) < 0.95 else V(1, 0, 0); b2 = d.cross(b1)

        def frag(f, d=d, sp=sp, sz=sz, ax=ax, spin=spin, b1=b1, b2=b2):
            if f < 100:
                return [cen(f) for _ in range(15)]
            t = (f - 100) / FPS
            c = cen(100) + d * (6.5 + sp * t) + V(0, 0, -0.5 * GRAV * 0.5 * t * t)
            e = 1 - ss(win(f, 112, 128))
            q = Quaternion(ax, spin * t)
            out = []
            for j in range(3):
                for i in range(5):
                    u = (i / 4 - 0.5) * sz; v = (j / 2 - 0.5) * sz * 0.6
                    curl = d * (-(u * u) * 0.35)                 # kivrik zar
                    out.append(c + q @ ((b1 * u + b2 * v + curl) * e) + V(0, 0, 0))
            return out
        sq.add(tmr, frag, m_f)
    globs(sq, rnd, m_d, 30, (lambda t: cen(100)), (6, 16), (100, 103), (0.3, 0.7), cone=3.14, f_end=130, seed0=1400, ground=0.0)
    return sq.build(col)


# ---------------------------------------------------------------- HOMATSU (Soap_Bubble_Ninjutsu, Bubble_Clone)
@fx("homatsu", skill="homatsu", anchor="root (canavar konumu, yerde)", start="sk_homatsu kare 10", loop=False,
    notes="Soap_Bubble_Ninjutsu: titreyen kuyruk uclarindan ve agizdan yuzlerce (260) kucuk sabun kopugu (r 0.9-3.4 m) fiskirir (0-42), "
          "canavarin cevresinde ve onunde r ~60 m, 2-40 m yukseklikte yogun, salinan bir kopuk bulutu olur (gorus kapatir); 42-170 suzulur, "
          "150-200 tek tek patlar. Oyun: gorus engeli + yavaslatma alani r 60 m (merkez y 20)")
def fx_homatsu(col):
    n = 200
    sq = SeqT("saiken_homatsu", n, dense((0, 60, 3), (66, 146, 8), (150, 200, 3)))
    rnd = random.Random(751)
    mats = [mat("M_saihm_bubble%d" % k, tex_bubble("saihm_bubble%d" % k, seed=121 + k, tint=1.0 - 0.06 * k), emit=0.9, alpha=True) for k in range(3)]
    tips = prb().get("tail_tips_rest", [[-28, -14, 24], [28, -14, 24], [-8, -20, 46], [8, -20, 46], [-34, -8, 12], [34, -8, 12]])
    srcs = [V(*p) for p in tips]
    for i in range(260):
        if i % 4 == 0:
            s0 = (lambda f: mouth_at("sk_homatsu", 10 + f))
        else:
            sp = srcs[i % len(srcs)]
            s0 = (lambda f, sp=sp: sp)
        t0 = rnd.uniform(0, 42); a = rnd.uniform(0, 6.28); rr = 10 + math.sqrt(rnd.random()) * 52
        dst = V(math.cos(a) * rr, math.sin(a) * rr * 0.9 + 20, rnd.uniform(2, 40))
        sz = rnd.uniform(0.9, 3.4) * (0.6 + 0.4 * rnd.random()); tp = rnd.uniform(150, 196); ph = rnd.uniform(0, 6.28)

        def pos(f, s0=s0, t0=t0, dst=dst, ph=ph):
            k = 1 - (1 - win(f, t0, t0 + 50)) ** 2.0
            p0 = s0(t0)
            return p0.lerp(dst, k) + V(math.sin(f * 0.04 + ph) * 3, math.cos(f * 0.03 + ph) * 2, math.sin(f * 0.05 + ph * 2) * 2.5) * k

        def size(f, t0=t0, tp=tp, sz=sz):
            if f < t0 or f > tp + 1:
                return 0.0
            return sz * ss(win(f, t0, t0 + 6)) * (1 + 0.3 * win(f, tp - 1, tp + 1))
        bubble(sq, mats[i % 3], pos, size, seed=i, res=(8, 4), wob=0.04)
    return sq.build(col)


# ====================================================================== kaynaksiz teknikler icin sahne anlatimlari (efektten ONCE yazildi)
STORIES = {
    "slime": "# Yapiskan Sumuk (slime) - sahne anlatimi\n\nKaynak: Narutopedia'da Saiken'in sumuk kusmasi yalniz yazi olarak var (govdesi sumukla "
             "kapli, agizdan yapiskan madde salgilar); ayri gorsel yok. Saiken basini geri atar, karni sisip toplanir; sonra basini one-asagi "
             "egerek agiz yarigindan kalin, lavanta-beyaz, parlak cizgili bir sumuk akintisi kusar. Akinti one dogru kavis cizerek yere iner, "
             "ucundan pelteler kopup sacilir. Yere degen sumuk loblu kenarli, kenari kabarik bir gol olarak hizla yayilir; yuzeyi Saiken'in "
             "govdesindeki gibi beyaz akis cizgili. Gol birkac saniye agir agir nefes alir gibi kabarip iner, icinde kabarciklar sisip patlar. "
             "Icine basan yapisir ve yavaslar. Sonunda gol yere cekilip kaybolur.\n",
    "acid_mist": "# Asit Sisi (acid_mist) - sahne anlatimi\n\nKaynak: Saiken'in asit gazi (Acid Spray) pembe-somon bir koni; oyundaki Asit Sisi "
                 "bundan ayri, alcak ve uzun sureli yesil bir sis olarak tarif edilmis (bijuu_arts: yakici yesil sis bulutu). Saiken derin nefes "
                 "alir, govdesi kabarir; agiz yarigini acip basini saga-sola savurarak limon-yesili, yari saydam sis tutamlari ufler. Tutamlar "
                 "one ve asagi akar, yere yaklasinca yayilip 4-10 m yuksekliginde yuvarlanan alcak bir sis tabakasi olur. Sisin icinden kucuk "
                 "asit damlalari kaynar gibi sicrar. Sis yavasca genisler, sonra seyrelip kaybolur. Duman degil: yesil, yakici, yere yakin.\n",
    "fukuso_arashi": "# Fukuso Arashi (Asit Kopugu Firtinasi) - sahne anlatimi\n\nKaynak: Fukuso (asit kopukleri) Acid_Scattering ve Storm karelerinde "
                     "tek tek kopuk olarak var; firtina hali yok. Saiken arka ayaklari uzerinde dikilir, basini goge kaldirir, alti kuyrugunu "
                     "yukari yelpaze gibi acip titretir. Agzindan goge kopuk seli fiskirir. Birkac saniye sonra hedef bolgenin ustunde gokyuzu "
                     "kucuk-buyuk gokkusagi renkli asit kopukleriyle dolar; kopukler salinarak, rüzgarda yalpalayarak yagar. Yere degen her kopuk "
                     "patlar, cevreye asit damlalari sacar ve yerde limon-yesili yakici bir leke birakir. Alan kopuk yagmuru bitene kadar tehlikeli.\n",
    "nenko_shinshoku": "# Nenko Shinshoku (Yapiskan Asindirma) - sahne anlatimi\n\nKaynak yok (oyuna ozgu destansi teknik; Saiken'in sumuk + asit "
                       "yeteneklerinin birlesimi). Saiken sahlanip karnini sisirir, sonra tum agirligiyla one carpar. Carpismayla agzindan ve "
                       "karninin altindan kalin bir sumuk seli one bosalir: govdeden baslayan sel 100 m'yi asan bir dil gibi ileri akar, ilerledikce "
                       "genisler; onunde kabarik, yuvarlanan bir dalga sirti ve sicrayan pelteler. Sel durunca yol boyunca yapiskan, parlak bir "
                       "sumuk serit kalir; icindekiler yapisir, zirhlar erir, yuzeyde kabarciklar patlar. Sonra sumuk yere cekilir.\n",
}


# ====================================================================== probe (agiz yollari, kuyruk uclari)
def probe():
    bpy.ops.wm.open_mainfile(filepath=BLEND)
    sys.argv = [sys.argv[0]]
    import saiken as M
    arm = bpy.data.objects["Saiken_rig"]
    for t in arm.animation_data.nla_tracks:
        t.mute = True
    out = {"mouth": {}}
    for act in [a for a in bpy.data.actions.keys() if a.startswith("sk_") or a in ("bijudama", "ball", "cast", "breath")]:
        n = int(bpy.data.actions[act].frame_range[1])
        ps = []
        for f in range(n + 1):
            M.set_action(arm, act, f)
            p = arm.matrix_world @ arm.pose.bones["mouth"].tail
            ps.append([round(p.x, 3), round(p.y, 3), round(p.z, 3)])
        out["mouth"][act] = ps
    M.set_action(arm, "sk_homatsu", 20)
    out["tail_tips_rest"] = [[round(c, 2) for c in (arm.matrix_world @ arm.pose.bones["tail_%s_12" % t].tail)] for t in "abcdef"]
    M.set_action(arm, "idle", 0)
    out["mouth_rest"] = [round(c, 3) for c in (arm.matrix_world @ arm.pose.bones["mouth"].tail)]
    os.makedirs(TMP, exist_ok=True)
    json.dump(out, open(PROBE, "w", encoding="utf8"))
    print("PROBE_OK", PROBE, out["mouth_rest"], out["tail_tips_rest"])


# ====================================================================== disa aktarma + bilgi
def build(only=None):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for d in (FXDIR, TMP, os.path.join(TMP, "tex")):
        os.makedirs(d, exist_ok=True)
    for sk, txt in STORIES.items():
        with open(os.path.join(FXDIR, "saiken_%s_story.md" % sk), "w", encoding="utf8") as fh:
            fh.write(txt)
    sc = bpy.context.scene; sc.render.fps = FPS
    col = bpy.data.collections.new("fx"); sc.collection.children.link(col)
    info_path = os.path.join(FXDIR, "saiken_fx.json")
    allinfo = json.load(open(info_path, encoding="utf8")) if os.path.exists(info_path) else {}
    for name, (fn, info) in FX.items():
        if only and name not in only.split(","):
            continue
        ob = fn(col)
        p = os.path.join(FXDIR, "saiken_%s.glb" % name)
        SF.export_obj(ob, p)
        nv = len(ob.data.vertices); nt = sum(len(pp.vertices) - 2 for pp in ob.data.polygons)
        nk = len(ob.data.shape_keys.key_blocks) - 1
        d = dict(info); d.update({"glb": "fx/saiken_%s.glb" % name, "frames": ob["fx_frames"], "sec": round(ob["fx_frames"] / FPS, 3),
                                  "verts": nv, "tris": nt, "morph_keys": nk, "materials": [m.name for m in ob.data.materials],
                                  "transparent_materials": [m.name for m in ob.data.materials if m.blend_method == 'BLEND'],
                                  "cast_shadow": False,
                                  "size_unit": "Saiken model metresi (bas tepesi %.2f m); oyunda fx_k = s*D/%.2f" % (HEAD_TOP, HEAD_TOP),
                                  "glb_mb": round(os.path.getsize(p) / 1e6, 2),
                                  "rim_color": ([[round(float(c), 3) for c in m["rim_color"]] for m in ob.data.materials if "rim_color" in m][:1] or [None])[0]})
        allinfo[name] = d
        print("FX_OK", name, nv, nt, nk, d["glb_mb"])
        bpy.data.objects.remove(ob)
    with open(info_path, "w", encoding="utf8") as fh:
        json.dump(allinfo, fh, indent=1, ensure_ascii=False)


# ====================================================================== goruntu
# (aksiyon, efekt basi karesi [aksiyon icinde], yer, efekt kareleri, kamera)
SHOW = {
    "bijudama_charge": ("bijudama", 0, "mouth", (10, 30, 50, 66, 76), "q34"),
    "bijudama_shot": ("bijudama", 95, ("mouth_fly", 22), (0, 6, 12), "q34"),
    "bijudama_blast": (None, 0, ("target", 100), (2, 8, 16, 30, 50, 80), "far"),
    "fukuso": ("sk_fukuso", 14, ("ground", 0), (4, 16, 34, 50, 66, 90), "wide"),
    "slime": ("sk_slime", 16, ("ground", 0), (6, 16, 30, 60, 120, 170), "wide"),
    "acid_mist": ("sk_acid_mist", 18, ("ground", 0), (8, 24, 50, 100, 150, 185), "wide"),
    "fukuso_arashi": (None, 0, ("target", 110), (10, 50, 90, 130, 170, 200), "far_high"),
    "nenko_shinshoku": ("sk_nenko_shinshoku", 26, ("ground", 0), (6, 20, 40, 60, 120, 170), "wide_front"),
    "hiruma": ("sk_hiruma", 12, ("ground", 0), (4, 12, 24, 40, 54, 60), "side_wide"),
    "chirokyu": ("sk_chirokyu", 12, ("ground", 0), (4, 12, 24, 40, 60, 78), "wide"),
    "mizuame_nabara": ("sk_mizuame_nabara", 16, ("ground", 0), (6, 14, 24, 60, 140, 190), "wide_front"),
    "shabondama_blow": ("sk_shabondama", 14, "mouth", (4, 10, 16, 22, 30), "q34"),
    "shabondama_trap": (None, 0, ("target", 90), (4, 14, 40, 90, 100, 112), "far"),
    "homatsu": ("sk_homatsu", 10, ("ground", 0), (10, 30, 60, 120, 170, 196), "wide"),
}


def render(only=None):
    bpy.ops.wm.open_mainfile(filepath=BLEND)
    sys.argv = [sys.argv[0]]
    import saiken as M
    import shukaku as S
    arm = bpy.data.objects["Saiken_rig"]
    for t in arm.animation_data.nla_tracks:
        t.mute = True
    M.toonify()
    sc, co = G.render_setup()
    sc.render.resolution_x, sc.render.resolution_y = 800, 600
    sc.eevee.taa_render_samples = 8
    S.matte_ground(); M.render_bg()
    col = bpy.data.collections.new("fx"); sc.collection.children.link(col)
    os.makedirs(os.path.join(TMP, "tex"), exist_ok=True)
    os.makedirs(os.path.join(TMP, "render"), exist_ok=True)
    objs = {}
    for name, (fn, info) in FX.items():
        if only and name not in only.split(","):
            continue
        objs[name] = fn(col)
        objs[name].hide_render = True
        objs[name].visible_shadow = False         # saydam / efekt agi golge atmaz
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
        ramp.color_ramp.elements[0].color = (0.66, 0.64, 0.72, 1); ramp.color_ramp.elements[1].position = 0.2
        L.new(s2r.outputs[0], ramp.inputs[0])
        mx = N.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1
        L.new(src, mx.inputs[6]); L.new(ramp.outputs[0], mx.inputs[7])
        em = N.new("ShaderNodeEmission"); L.new(mx.outputs[2], em.inputs[0]); L.new(em.outputs[0], N["Material Output"].inputs[0])
    camp = {"q34": ((-95, 120, 46), (0, 22, 26)), "wide": ((-175, 35, 78), (0, 36, 12)), "side_wide": ((-100, 34, 30), (0, 33, 14)),
            "wide_front": ((-190, 210, 90), (0, 55, 6))}
    for name, ob in objs.items():
        act, f0, where, frames, cam = SHOW[name]
        ob.hide_render = False
        for fe in frames:
            if act:
                n_act = int(bpy.data.actions[act].frame_range[1])
                M.set_action(arm, act, min(f0 + fe, n_act))
            else:
                M.set_action(arm, "idle", 0)
            pose = {pb.name: (pb.rotation_quaternion.copy(), pb.location.copy(), pb.scale.copy()) for pb in arm.pose.bones}
            arm.animation_data.action = None          # model donmus pozda kalsin, efekt kendi karesinde
            for pb in arm.pose.bones:
                q_, l_, s_ = pose[pb.name]; pb.rotation_quaternion = q_; pb.location = l_; pb.scale = s_
            sc.frame_set(fe)
            mw = arm.matrix_world
            mouth = mw @ arm.pose.bones["mouth"].tail
            if where == "mouth":
                ob.location = mouth
            elif where[0] == "mouth_fly":
                ob.location = mouth + V(0, 1, 0) * (where[1] + 60.0 * fe / FPS)
            else:
                ob.location = V(0, where[1], 0)
            bpy.context.view_layer.update()
            cl, ct = camp.get(cam, ((0, 0, 0), (0, 0, 0)))
            if cam in ("far", "far_high"):
                ty = where[1]
                cl, ct = ((-80, ty - 75, 45), (0, ty, 12)) if cam == "far" else ((-230, ty - 120, 120), (0, ty, 26))
            G.shoot(sc, co, os.path.join(TMP, "render", "%s_%03d.png" % (name, fe)), cl, ct, 30)
        ob.hide_render = True
    print("FX_RENDER_OK")


def compose():
    from PIL import Image, ImageDraw
    os.makedirs(SHOTS, exist_ok=True)
    info = json.load(open(os.path.join(FXDIR, "saiken_fx.json"), encoding="utf8"))
    REF = {"bijudama": ["vid/fr_a/a_103.jpg", "vid/fr_a/a_105.jpg"],
           "fukuso": ["tech/Acid_Scattering.png", "vid/fr_b/b_017.jpg", "vid/fr_b/b_019.jpg"],
           "chirokyu": ["tech/Acid_Spray.png", "Acid_Spray.png"],
           "hiruma": ["tech/Leech_Gap.png"],
           "mizuame_nabara": ["tech/Water_Release_Syrup_Capture_Field.png", "Water_Release_Starch_Syrup_Capturing_Field.png"],
           "shabondama": ["tech/Bubble_Drift.png", "tech/Bubble_barrier_technique.PNG"],
           "homatsu": ["tech/Soap_Bubble_Ninjutsu.PNG", "tech/Bubble_Clone.PNG"]}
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
        story = os.path.join(FXDIR, "saiken_%s_story.md" % sk)
        rows = [[(os.path.join(TMP_R, "%s_%03d.png" % (nm, f)), "%s kare %d" % (nm, f)) for f in SHOW[nm][3]] for nm in parts]
        W, H = 400, 300
        cols = max([len(r) for r in rows] + [max(1, len(refs))])
        sh = Image.new("RGB", (W * cols, (H + 22) * (len(rows) + 1)), (16, 16, 16)); d_ = ImageDraw.Draw(sh)
        for i, p in enumerate(refs[:cols]):
            d_.text((i * W + 4, 4), "KAYNAK: " + os.path.relpath(p, REFS), fill=(255, 255, 0)); sh.paste(fit(p, W, H), (i * W, 22))
        if not refs:
            txt = open(story, encoding="utf8").read() if os.path.exists(story) else "kaynak yok"
            lines = []
            for para in txt.replace("# ", "").split("\n"):
                while len(para) > 150:
                    cut = para.rfind(" ", 0, 150); lines.append(para[:cut]); para = para[cut + 1:]
                lines.append(para)
            d_.text((6, 6), "KAYNAK YOK - kendi sahne anlatimindan (saiken_%s_story.md):\n" % sk + "\n".join(lines[:16]), fill=(255, 255, 0))
        for r_, row in enumerate(rows):
            for i, (p, lab) in enumerate(row):
                x = i * W; y = (r_ + 1) * (H + 22)
                d_.text((x + 4, y + 4), "MODEL: " + lab, fill=(255, 255, 255))
                if os.path.exists(p):
                    sh.paste(fit(p, W, H), (x, y + 22))
        out = os.path.join(SHOTS, "saiken_teknik_%s.png" % sk)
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
