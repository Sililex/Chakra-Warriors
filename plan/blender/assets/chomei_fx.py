"""Chomei (Nanabi) teknik efektleri - her teknik kendi Blender agi + kendi boyali dokusu (hazir efekt yok).

Altyapi shukaku_fx'ten (Seq: sekil anahtari dizisi, ag sablonlari, malzeme kurucu, glb cikisi); her efektin sekli, hareketi ve dokusu burada sifirdan.
Kaynaklar refs/bijuu/chomei (Narutopedia: Chomei's_Bijudama, Fu's_Cocoon, Rinpungakure_no_Jutsu1 + Storm 4 video kareleri);
kaynagi olmayanlar icin once chomei_<teknik>_story.md yazilir (STORIES).

Calistir:  blender -b --python plan/blender/assets/chomei_fx.py -- build [ad]     (efektler + glb + json)
           blender -b --python plan/blender/assets/chomei_fx.py -- render [ad]    (model + efekt kare seritleri)
           python plan/blender/assets/chomei_fx.py compose                         (kaynak | model sayfalari)
Eksen: Blender Z yukari, +Y ileri (agiz / atis yonu). Birim: Chomei modelinin metresi (bas tepesi ~44 m). Kare hizi 30.
"""
import math, os, sys, random, json

ROOT_DIR = r"D:\Naruto 3D Game"
FXDIR = os.path.join(ROOT_DIR, "_tmp", "assets", "glb", "chomei", "fx")
TMP = os.path.join(ROOT_DIR, "_tmp", "chomei", "fx")
REFS = os.path.join(ROOT_DIR, "refs", "bijuu", "chomei")
SHOTS = os.path.join(ROOT_DIR, "Ekran görüntüleri", "2026-12-17", "chomei")
BLEND = os.path.join(ROOT_DIR, "_tmp", "assets", "glb", "chomei", "chomei.blend")
FPS = 30
HEAD_TOP = 44.44
try:
    HEAD_TOP = float(json.load(open(os.path.join(ROOT_DIR, "_tmp", "assets", "glb", "chomei", "chomei_info.json"), encoding="utf8"))["height_head_top_m"])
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
    V = SF.V; ss = SF.ss; win = SF.win; lin = SF.lin
    t_ico, t_grid, t_sphere, xf = SF.t_ico, SF.t_grid, SF.t_sphere, SF.xf
    ribbon_pts, ribbon_topo, rnd_dir = SF.ribbon_pts, SF.ribbon_topo, SF.rnd_dir
    mat, mat_rim, _noise2, save_png = SF.mat, SF.mat_rim, SF._noise2, SF.save_png


def T(name):
    return os.path.join(TMP, "tex", name + ".png")


# ====================================================================== Chomei'nin kendi dokulari
def _grid(T_):
    import numpy as np
    return np.meshgrid(np.arange(T_) / T_, np.arange(T_) / T_, indexing='ij')


def tex_mottle(name, seed=3, T_=256):
    """Chomei's_Bijudama: yumrulu, lekeli mor-siyah top (girdap kolu yok: benekli kumes lekeleri), 3 ton"""
    import numpy as np
    y, x = _grid(T_)
    n = _noise2(x, y, 6, seed) * 0.55 + _noise2(x, y, 14, seed + 1) * 0.30 + _noise2(x, y, 30, seed + 2) * 0.15
    col = np.ones((T_, T_, 3)) * np.array((0.10, 0.05, 0.16))
    col = np.where((n > 0.50)[..., None], np.array((0.26, 0.13, 0.38)), col)
    col = np.where((n > 0.64)[..., None], np.array((0.44, 0.28, 0.60)), col)
    col = np.where((n < 0.32)[..., None], np.array((0.04, 0.02, 0.07)), col)
    img = np.ones((T_, T_, 4), dtype=np.float32); img[..., :3] = col
    return save_png(T(name), img)


def tex_bubble(name, T_=64):
    """refteki saydam mavi kabarcik: ortasi saydam acik mavi, kenar halkasi koyu mavi, ust tarafta beyaz hilal"""
    import numpy as np
    y, x = _grid(T_)
    col = np.ones((T_, T_, 3)) * np.array((0.38, 0.66, 0.98))
    a = np.full((T_, T_), 0.45)
    rim = (y < 0.18) | (y > 0.86)
    col = np.where(rim[..., None], np.array((0.16, 0.36, 0.86)), col); a = np.where(rim, 0.85, a)
    hl = (np.abs(y - 0.72) < 0.05) & (np.abs(x - 0.3) < 0.12)
    col = np.where(hl[..., None], np.array((0.92, 0.97, 1.0)), col); a = np.where(hl, 0.95, a)
    img = np.ones((T_, T_, 4), dtype=np.float32); img[..., :3] = col; img[..., 3] = a
    return save_png(T(name), img)


def tex_solid2(name, base, hi, T_=32):
    import numpy as np
    y, x = _grid(T_)
    col = np.where((y > 0.55)[..., None], np.array(hi), np.array(base)) * np.ones((T_, T_, 3))
    img = np.ones((T_, T_, 4), dtype=np.float32); img[..., :3] = col
    return save_png(T(name), img)


def tex_glint(name, tint=(1.0, 0.98, 0.78), T_=64):
    """pul tozu parlamasi (Rinpungakure): dort uclu yildiz, merkez beyaz-sari, kenari saydam"""
    import numpy as np
    y, x = _grid(T_)
    dx = np.abs(x - 0.5); dy = np.abs(y - 0.5)
    star = (dx * dy * 60 + (dx + dy) * 0.9) < 0.22
    core = (dx ** 2 + dy ** 2) < 0.012
    col = np.ones((T_, T_, 3)) * np.array(tint)
    col = np.where(core[..., None], np.array((1.0, 1.0, 1.0)), col)
    img = np.ones((T_, T_, 4), dtype=np.float32); img[..., :3] = col; img[..., 3] = np.where(star, 1.0, 0.0)
    return save_png(T(name), img)


def tex_streak(name, tint, seed=3, T_=256, lines=6, a_hi=0.85):
    """ruzgar / iz seridi: u boyunca ince cizgiler, uclari saydam (toon: 2 alfa basamagi)"""
    import numpy as np
    y, x = _grid(T_)
    w = _noise2(x, y, 4, seed)
    s_ = np.abs(np.sin((y * lines + w * 0.8) * math.pi))
    core = np.clip(1 - s_ / 0.45, 0, 1)
    fade = np.sin(np.clip(x, 0, 1) * math.pi) ** 0.6 * np.sin(np.clip(y, 0, 1) * math.pi) ** 0.4
    a = np.where(core * fade > 0.25, a_hi, np.where(core * fade > 0.08, a_hi * 0.45, 0.0))
    img = np.ones((T_, T_, 4), dtype=np.float32); img[..., :3] = np.array(tint); img[..., 3] = a
    return save_png(T(name), img)


def tex_band(name, c_a, c_b, seed=1, T_=256, alpha=(1.0, 1.0), sc=5):
    import numpy as np
    y, x = _grid(T_)
    n = _noise2(x, y, sc, seed) * 0.65 + _noise2(x, y, sc * 3, seed + 1) * 0.35
    t = (n > 0.5).astype(np.float32)[..., None]
    img = np.ones((T_, T_, 4), dtype=np.float32); img[..., :3] = np.array(c_a) * (1 - t) + np.array(c_b) * t
    img[..., 3] = np.where(n > 0.42, alpha[1], alpha[0])
    return save_png(T(name), img)


def tex_earth(name, base, dark, light, seed=1, T_=128):
    import numpy as np
    y, x = _grid(T_)
    n = _noise2(x, y, 8, seed) * 0.6 + _noise2(x, y, 20, seed + 1) * 0.4
    col = np.where((n > 0.64)[..., None], np.array(light), np.where((n < 0.36)[..., None], np.array(dark), np.array(base)))
    img = np.ones((T_, T_, 4), dtype=np.float32); img[..., :3] = col
    return save_png(T(name), img)


def tex_silk(name, seed=5, T_=512):
    """Fu's_Cocoon: yesil koza; koyu yesil hucre agi (catlak damar), acik yesil benekler, 3 ton"""
    import numpy as np
    rnd = np.random.RandomState(seed)
    y, x = _grid(T_)
    y = (y * 3) % 1.0; x = (x * 5) % 1.0            # hucreler kozada kucuk (UV tum kozayi bir kez sarar)
    pts = rnd.rand(40, 2)
    d = []
    for ox in (-1, 0, 1):
        for oy in (-1, 0, 1):
            d.append((x[..., None] - pts[None, None, :, 0] - ox) ** 2 + (y[..., None] - pts[None, None, :, 1] - oy) ** 2)
    d = np.sort(np.concatenate(d, axis=2), axis=2)
    edge = np.sqrt(d[..., 1]) - np.sqrt(d[..., 0])
    n = _noise2(x, y, 10, seed + 1)
    col = np.ones((T_, T_, 3)) * np.array((0.55, 0.72, 0.24))
    col = np.where((n > 0.6)[..., None], np.array((0.66, 0.82, 0.32)), col)
    col = np.where((n < 0.3)[..., None], np.array((0.45, 0.60, 0.18)), col)
    col = np.where((edge < 0.02)[..., None], np.array((0.30, 0.42, 0.12)), col)
    img = np.ones((T_, T_, 4), dtype=np.float32); img[..., :3] = col
    return save_png(T(name), img)


def tex_thread(name, T_=128):
    """koza ipligi (refte soluk camgobegi, yassi bant, ortada acik cizgi)"""
    import numpy as np
    y, x = _grid(T_)
    col = np.ones((T_, T_, 3)) * np.array((0.66, 0.86, 0.90))
    col = np.where((np.abs(y - 0.5) < 0.12)[..., None], np.array((0.88, 0.97, 0.98)), col)
    col = np.where(((y < 0.12) | (y > 0.88))[..., None], np.array((0.44, 0.66, 0.74)), col)
    img = np.ones((T_, T_, 4), dtype=np.float32); img[..., :3] = col; img[..., 3] = 0.92
    return save_png(T(name), img)


def tex_bugwing(name, T_=64):
    """bocek kanadi: saydam soluk yesil zar, koyu damar cizgileri"""
    import numpy as np
    y, x = _grid(T_)
    col = np.ones((T_, T_, 3)) * np.array((0.74, 0.90, 0.62)); a = np.full((T_, T_), 0.5)
    vein = (np.abs(np.sin(y * 3 * math.pi + x * 2)) < 0.12) | (x < 0.08)
    col = np.where(vein[..., None], np.array((0.30, 0.40, 0.24)), col); a = np.where(vein, 0.9, a)
    img = np.ones((T_, T_, 4), dtype=np.float32); img[..., :3] = col; img[..., 3] = a
    return save_png(T(name), img)


def tex_leaf(name, T_=64):
    import numpy as np
    y, x = _grid(T_)
    col = np.ones((T_, T_, 3)) * np.array((0.36, 0.56, 0.20))
    col = np.where((y > 0.55)[..., None], np.array((0.46, 0.66, 0.26)), col)
    col = np.where((np.abs(y - 0.5) < 0.04)[..., None], np.array((0.62, 0.76, 0.36)), col)
    img = np.ones((T_, T_, 4), dtype=np.float32); img[..., :3] = col
    return save_png(T(name), img)


# ====================================================================== sablonlar (Chomei'ye ozgu)
def frame_of(fwd, up=None):
    f = fwd.normalized()
    u = up or V(0, 0, 1)
    r = f.cross(u)
    if r.length < 1e-4:
        r = f.cross(V(1, 0, 0))
    r.normalize()
    return r, f, r.cross(f).normalized()


def t_quads(k):
    """k adet bagimsiz dortgen (kanat / yaprak / pul kartlari)"""
    vs = [V(0, 0, 0)] * (4 * k); fs = []; uvs = []
    for i in range(k):
        a = 4 * i
        fs.append((a, a + 1, a + 2, a + 3)); uvs.append([(0, 0), (1, 0), (1, 1), (0, 1)])
    return vs, fs, uvs


def quad_pts(c, ax_u, ax_v, lu, lv, off_u=0.0):
    """c merkezli (u ekseni boyunca off_u kaydirilmis) dortgen koseleri"""
    a = c + ax_u * (off_u - lu * 0.5); b = c + ax_u * (off_u + lu * 0.5)
    return [a - ax_v * lv * 0.5, b - ax_v * lv * 0.5, b + ax_v * lv * 0.5, a + ax_v * lv * 0.5]


BUG_BODY = None


def bug_parts():
    """bocek: govde (uzun yumurta) + bas; kanat: 2 cift dortgen"""
    return t_ico(1, 2, seed=7, jit=0.04, stretch=(0.5, 1.0, 0.42)), t_quads(4)


def bug_pose(tb, tw, p, fwd, sz, flap):
    r, f, u = frame_of(fwd)
    body = [p + r * v.x * sz + f * v.y * sz + u * v.z * sz for v in tb[0]]
    wings = []
    for side in (1, -1):
        for j, (back, ln) in enumerate(((0.15, 1.25), (-0.35, 1.05))):
            a = flap * (1 if j == 0 else 0.8)
            ax_u = (r * side * math.cos(a) + u * math.sin(a)).normalized()
            ax_u = (ax_u - f * 0.25).normalized()
            root = p + f * back * sz + u * 0.25 * sz + ax_u * 0.15 * sz
            wings += quad_pts(root, ax_u, f, ln * sz, 0.42 * sz, off_u=ln * sz * 0.5)
    return body, wings


# ====================================================================== efekt tanimlari
FX = {}


def fx(name, **info):
    def deco(fn):
        FX[name] = (fn, info)
        return fn
    return deco


RIM_CHOMEI = (0.56, 0.95, 0.50)
BEAD_RED = ((0.62, 0.08, 0.12), (0.96, 0.42, 0.40))


# ---------------------------------------------------------------- BIJUDAMA (Chomei's_Bijudama)
@fx("bijudama_charge", skill="bijudama", anchor="mouth", start="bijudama aksiyonu kare 0", loop=False, radius_m=7.0,
    notes="Chomei's_Bijudama: agzin 8 m onunde yumrulu, lekeli mor-siyah top (r 7 m, kare 6-60); refteki saydam MAVI kabarciklar ve "
          "kucuk KIRMIZI boncuklar her yonden duz cizgide topa suzulur (sarmal degil, titrek); topun yuzeyi kaynar gibi yumrulanir. "
          "64-72 sikisir (r 2.8), 72-80 agza yutulur. Cekirdek malzemesi M_chomeibd_core (rim_color yesil)")
def fx_bijudama_charge(col):
    n = 96
    sq = SF.Seq("chomei_bijudama_charge", n)
    rnd = random.Random(701)
    m_c = mat_rim("M_chomeibd_core", tex_mottle("chomeibd_core"), rim=RIM_CHOMEI, emit=1.0, rim_strength=1.6)
    m_bb = mat("M_chomeibd_bubble", tex_bubble("chomeibd_bubble"), emit=1.2, alpha=True)
    m_r = mat("M_chomeibd_red", tex_solid2("chomeibd_red", *BEAD_RED), emit=1.3)
    C = V(0, 8, 0)
    tm = t_ico(1, 3, seed=1, jit=0.0)
    lumps = [(rnd_dir(rnd, 3.2), rnd.uniform(0.08, 0.16), rnd.uniform(0.15, 0.35)) for _ in range(9)]

    def core(f):
        g = ss(win(f, 6, 60)) * 7.0
        g = g * (1 - 0.6 * ss(win(f, 64, 72))) * (1 - ss(win(f, 72, 80))) + 0.001
        c = C * (1 - ss(win(f, 72, 80))) + V(0, 0.8, 0)
        q = Quaternion(V(0.3, 0.2, 1).normalized(), f * 0.07)
        out = []
        for v in tm[0]:
            w = 1.0
            for d, a, fr in lumps:
                w += a * max(0.0, v.dot(q @ d)) ** 6 * (0.7 + 0.3 * math.sin(f * fr))
            out.append(c + q @ (v * g * w))
        return out
    sq.add(tm, core, m_c)
    for i in range(46):
        d = rnd_dir(rnd, 3.0); r0 = rnd.uniform(13, 26); t0 = rnd.uniform(0, 48); dur = rnd.uniform(16, 26)
        sz = rnd.uniform(0.7, 1.5) if i % 4 else rnd.uniform(0.3, 0.55)
        wob = rnd_dir(rnd, 3.2); ph = rnd.uniform(0, 6.28)
        tmb = t_sphere(1.0, 10, 6)

        def fn(f, d=d, r0=r0, t0=t0, dur=dur, sz=sz, wob=wob, ph=ph, tmb=tmb):
            k = win(f, t0, t0 + dur)
            if f < t0 - 4 or k >= 1 or f > 66:
                return xf(tmb[0], C, scale=0.001)
            r = r0 * (1 - k ** 1.6) + 6.6 * k
            p = C + d * r + wob * 0.8 * math.sin(f * 0.5 + ph)
            return xf(tmb[0], p, scale=sz * win(f, t0 - 4, t0) * (1 - 0.6 * k) + 0.001)
        sq.add(tmb, fn, m_bb if i % 4 else m_r)
    return sq.build(col)


@fx("bijudama_shot", skill="bijudama", anchor="mouth -> hedef", start="bijudama aksiyonu kare 95", loop=True, radius_m=7.0, speed_mps=120,
    notes="ucan top (dongu): yumrulu mor-siyah cekirdek (r 7 m, kaynar) + etrafinda donen 8 mavi kabarcik / 3 kirmizi boncuk + arkada "
          "3 cift ince yesil kanat-kini izi (Chomei'nin alti kanadi). Oneri hiz 120 m/s")
def fx_bijudama_shot(col):
    n = 20
    sq = SF.Seq("chomei_bijudama_shot", n, step=2)
    rnd = random.Random(703)
    m_c = mat_rim("M_chomeibds_core", tex_mottle("chomeibds_core", seed=9), rim=RIM_CHOMEI, emit=1.0, rim_strength=1.6)
    m_bb = mat("M_chomeibds_bubble", tex_bubble("chomeibds_bubble"), emit=1.2, alpha=True)
    m_r = mat("M_chomeibds_red", tex_solid2("chomeibds_red", *BEAD_RED), emit=1.3)
    m_w = mat("M_chomeibds_trail", tex_streak("chomeibds_trail", (0.56, 0.92, 0.48), seed=12, lines=2), emit=1.6, alpha=True)
    tm = t_ico(1, 3, seed=2, jit=0.0)
    lumps = [(rnd_dir(rnd, 3.2), rnd.uniform(0.08, 0.15)) for _ in range(9)]

    def core(f):
        ph = 2 * math.pi * f / n
        q = Quaternion(V(0, 1, 0), ph)
        out = []
        for v in tm[0]:
            w = 1.0
            for j, (d, a) in enumerate(lumps):
                w += a * max(0.0, v.dot(d)) ** 6 * (0.75 + 0.25 * math.sin(ph * (1 + j % 2) + j))
            out.append(q @ (v * 7.0 * w))
        return out
    sq.add(tm, core, m_c)
    for i in range(11):
        tmi = t_sphere(1.0, 10, 6)
        ax = rnd_dir(rnd, 3.2); r = rnd.uniform(8.2, 10.0); ph0 = rnd.uniform(0, 6.28)
        sz = rnd.uniform(0.8, 1.4) if i < 8 else rnd.uniform(0.35, 0.5)
        b1 = ax.cross(V(0, 0, 1)).normalized() if abs(ax.z) < 0.9 else V(1, 0, 0); b2 = ax.cross(b1)

        def fn(f, r=r, ph0=ph0, sz=sz, b1=b1, b2=b2, tmi=tmi):
            a = ph0 + 2 * math.pi * f / n
            return xf(tmi[0], (b1 * math.cos(a) + b2 * math.sin(a)) * r, scale=sz)
        sq.add(tmi, fn, m_bb if i < 8 else m_r)
    for i in range(6):
        a0 = 2 * math.pi * i / 6 + 0.5; tmr = ribbon_topo(10)

        def fn(f, a0=a0, i=i):
            path = []; ws = []
            ph = 2 * math.pi * f / n
            for j in range(10):
                u = j / 9
                a = a0 + 0.25 * math.sin(ph * 2 + u * 4 + i)
                r = 6.0 + 9.0 * u
                path.append(V(math.cos(a) * r, -u * 34 - 3, math.sin(a) * r))
                ws.append(1.8 * math.sin(math.pi * min(1.0, u * 1.2 + 0.1)) + 0.05)
            return ribbon_pts(path, ws, up=V(math.cos(a0 + 1.57), 0, math.sin(a0 + 1.57)))
        sq.add(tmr, fn, m_w)
    return sq.build(col, loop=True)


@fx("bijudama_blast", skill="bijudama", anchor="carpma noktasi (yer)", start="top hedefe carptiginda", loop=False, radius_m=32.0,
    notes="0-4 alti kollu sari-yesil kisa parlama (Chomei'nin 6 kanadi); 2-24 mor-eflatun cekirdek kubbe, ortasi camgobegi-yesil, dis katman "
          "koyu mavi (R 32 m), 40-66 soner; 40 parlak yesil pul kiymigi sarmal yukari savrulur (30-70 soner); yerde yesil sok halkasi (75 m); "
          "koyu kahve toprak kabarmalari + 70 kaya; 26 m krater. BEYAZ / GRI kalici toz YOK. Hasar yaricapi oneri 30 m")
def fx_bijudama_blast(col):
    n = 90
    sq = SF.Seq("chomei_bijudama_blast", n)
    rnd = random.Random(731)
    m_core = mat("M_chomeibdb_glow", tex_band("chomeibdb_glow", (0.78, 0.50, 0.96), (0.62, 0.34, 0.88), seed=12), emit=2.0)
    m_mid = mat("M_chomeibdb_mid", tex_band("chomeibdb_mid", (0.30, 0.78, 0.70), (0.42, 0.88, 0.52), seed=13, alpha=(0.35, 0.7)), emit=1.6, alpha=True)
    m_rim = mat("M_chomeibdb_rim", tex_band("chomeibdb_rim", (0.12, 0.24, 0.52), (0.08, 0.16, 0.38), seed=14, alpha=(0.2, 0.55)), emit=0.9, alpha=True)
    m_fl = mat("M_chomeibdb_flash", tex_streak("chomeibdb_flash", (0.90, 1.0, 0.62), seed=15, lines=1), emit=3.0, alpha=True)
    m_sh = mat("M_chomeibdb_shock", tex_streak("chomeibdb_shock", (0.46, 0.90, 0.56), seed=16, lines=3), emit=1.4, alpha=True)
    m_sc = mat("M_chomeibdb_scale", tex_solid2("chomeibdb_scale", (0.40, 0.86, 0.36), (0.80, 1.0, 0.56)), emit=1.8)
    m_d = mat("M_chomeibdb_earth", tex_earth("chomeibdb_earth", (0.38, 0.30, 0.22), (0.25, 0.19, 0.14), (0.48, 0.38, 0.28), seed=18))
    m_rk = mat("M_chomeibdb_rock", tex_earth("chomeibdb_rock", (0.34, 0.31, 0.29), (0.21, 0.19, 0.18), (0.44, 0.40, 0.36), seed=20))
    m_cr = mat("M_chomeibdb_crater", tex_earth("chomeibdb_crater", (0.22, 0.18, 0.16), (0.14, 0.11, 0.10), (0.30, 0.25, 0.21), seed=21))
    R = 32.0

    def grow(f):
        return 1 - (1 - win(f, 2, 24)) ** 2.4
    for k in range(6):
        tmr = ribbon_topo(9); a = k * math.pi / 3 + math.pi / 6

        def fn(f, a=a, k=k):
            e = (1 - win(f, 0, 5)) if f <= 5 else 0.0
            Ln = (44 if k % 2 == 0 else 30) * (0.6 + 0.4 * win(f, 0, 2))
            d = V(math.cos(a), 0, math.sin(a))
            path = [V(0, 0, 10) + d * (Ln * j / 8) for j in range(9)]
            return ribbon_pts(path, [2.4 * e * (1 - j / 8) ** 1.5 + 0.001 for j in range(9)], up=V(0, 1, 0))
        sq.add(tmr, fn, m_fl)
    tiers = ((14, 0.40, (9, 13), m_core, 0.0), (18, 0.80, (6, 9), m_mid, 0.05), (22, 1.0, (4.5, 7), m_rim, 0.12))
    for ti, (cnt, rf, rr_, m, lag) in enumerate(tiers):
        for i in range(cnt):
            d = rnd_dir(rnd, 1.5, V(0, 0, 1)); d.z = abs(d.z) * 0.85 + 0.1; d.normalize()
            rr = rnd.uniform(*rr_); ph = rnd.uniform(0, 6.28)
            tm = t_ico(1, 2, seed=100 + ti * 50 + i, jit=0.08)

            def fn(f, d=d, rr=rr, ph=ph, tm=tm, rf=rf, lag=lag, ti=ti):
                g = grow(f - lag * 20)
                fd = (1 - ss(win(f, 40 + ti * 4, 66 + ti * 2))) if ti else (1 - ss(win(f, 26, 44)))
                s_ = rr * (0.12 + 0.88 * g) * (1 + 0.08 * math.sin(f * 0.4 + ph)) * fd + 0.001
                c = d * (R * rf * g * (0.85 + 0.15 * fd)) + V(0, 0, -4 * (1 - fd))
                return xf(tm[0], c, Quaternion(V(0, 0, 1), f * 0.012 + ph), s_)
            sq.add(tm, fn, m)
    # pul kiymiklari: ince uzun yaprak bicimli parlak yesil parcalar sarmal yukari
    for i in range(40):
        a0 = rnd.uniform(0, 6.28); r0 = rnd.uniform(6, 20); h1 = rnd.uniform(40, 80); sp = rnd.uniform(1.6, 3.2) * rnd.choice((-1, 1))
        ln = rnd.uniform(3, 6); t0 = rnd.uniform(4, 14)
        tmq = t_quads(2)

        def fn(f, a0=a0, r0=r0, h1=h1, sp=sp, ln=ln, t0=t0):
            k = win(f, t0, t0 + 50)
            vis = (1 if f >= t0 else 0) * (1 - ss(win(f, 50, 72)))
            a = a0 + sp * k * 3
            r = r0 + 30 * k
            c = V(math.cos(a) * r, math.sin(a) * r, 6 + h1 * (1 - (1 - k) ** 2))
            tg = V(-math.sin(a), math.cos(a), 0.6).normalized()
            nrm = V(math.cos(a), math.sin(a), 0)
            s_ = ln * vis + 0.001
            q1 = quad_pts(c, tg, tg.cross(nrm).normalized(), s_, s_ * 0.3)
            q2 = quad_pts(c, tg, nrm, s_, s_ * 0.3)
            return q1 + q2
        sq.add(tmq, fn, m_sc)
    tg = t_grid(48, 1)

    def ring(f):
        k = 1 - (1 - win(f, 3, 30)) ** 2
        e = (1 - ss(win(f, 22, 34))) * (1 if f >= 3 else 0)
        rr = 8 + 67 * k; w = 7.0 * e + 0.001
        return [V(math.cos(2 * math.pi * i / 48) * (rr + (j - 0.5) * w), math.sin(2 * math.pi * i / 48) * (rr + (j - 0.5) * w), 0.6)
                for j in range(2) for i in range(49)]
    sq.add(tg, ring, m_sh)
    for i in range(36):
        a = 2 * math.pi * i / 36 + rnd.uniform(-0.05, 0.05); rmax = rnd.uniform(40, 56); sz = rnd.uniform(3.5, 6.5)
        tm = t_ico(1, 2, seed=500 + i, jit=0.22)

        def fn(f, a=a, rmax=rmax, sz=sz, tm=tm):
            k = 1 - (1 - win(f, 8, 70)) ** 2.0
            r = 12 + (rmax - 12) * k
            s_ = sz * (0.3 + 0.9 * ss(win(f, 8, 24))) * (1 - ss(win(f, 64, 88))) + 0.001
            return xf(tm[0], V(math.cos(a) * r, math.sin(a) * r, s_ * 0.5 + 5 * k), scale=(s_ * 1.3, s_ * 1.3, s_ * 0.8))
        sq.add(tm, fn, m_d)
    for i in range(70):
        d = rnd_dir(rnd, 1.2, V(0, 0, 1)); sp = rnd.uniform(16, 44); sz = rnd.uniform(0.4, 1.8); t0 = rnd.uniform(4, 10)
        tm = t_ico(1, 0, seed=200 + i, jit=0.35, stretch=(1, rnd.uniform(0.6, 1.3), rnd.uniform(0.5, 0.9)))
        ax = rnd_dir(rnd, 3.2); spin = rnd.uniform(4, 12)

        def fn(f, d=d, sp=sp, sz=sz, tm=tm, ax=ax, spin=spin, t0=t0):
            t = max(0.0, (f - t0) / FPS)
            p = d * sp * t + V(0, 0, -9.8 * 0.5 * t * t) + V(0, 0, 1)
            if p.z < sz * 0.4:
                p.z = sz * 0.4
            vis = 1.0 if f >= t0 else 0.001
            return xf(tm[0], p, Quaternion(ax, spin * min(t, 1.2)), sz * vis * (1 - ss(win(f, 78, 90))) + 0.001)
        sq.add(tm, fn, m_rk)
    tgc = t_grid(40, 8)

    def crater(f):
        k = ss(win(f, 28, 46))
        out = []
        for j in range(9):
            v = j / 8
            for i in range(41):
                a = 2 * math.pi * i / 40
                r = 26 * v * (0.3 + 0.7 * k) + 0.01
                z = 0.12 + (1.1 * math.exp(-((v - 0.92) / 0.07) ** 2)) * k
                out.append(V(math.cos(a) * r * (1 + 0.05 * math.sin(a * 6)), math.sin(a) * r, z if k > 0.01 else -0.5))
        return out
    sq.add(tgc, crater, m_cr)
    return sq.build(col)


# ---------------------------------------------------------------- HANE (kanat ucusu): yere vuran kanat ruzgari
@fx("hane_flight", skill="hane_flight", anchor="root (yerde, canavarin altinda)", start="sk_hane_flight kare 8", loop=False, radius_m=60.0,
    notes="dev asagi cirpis (aksiyon kare 14 = efekt kare 6): 6 kanat ucunun asagi suputurme izleri (yesil saydam yay seritler, 2-10), "
          "yerde disa kosan 28 ruzgar cizgisi (yesilimsi, r 8 -> 64 m, 6-26) ve yerden kalkan koyu kahve toprak / cimen parcalari. Duman / kabuk yok")
def fx_hane_flight(col):
    n = 36
    sq = SF.Seq("chomei_hane_flight", n)
    rnd = random.Random(741)
    m_arc = mat("M_chomeihf_arc", tex_streak("chomeihf_arc", (0.62, 0.96, 0.56), seed=3, lines=3), emit=1.5, alpha=True)
    m_w = mat("M_chomeihf_wind", tex_streak("chomeihf_wind", (0.74, 0.92, 0.66), seed=4, lines=4, a_hi=0.7), emit=1.0, alpha=True)
    m_d = mat("M_chomeihf_earth", tex_earth("chomeihf_earth", (0.40, 0.33, 0.22), (0.27, 0.22, 0.15), (0.46, 0.52, 0.26), seed=5))
    for i in range(6):
        side = 1 if i < 3 else -1; el = (0.35, 0.8, 1.25)[i % 3]
        tmr = ribbon_topo(12)

        def fn(f, side=side, el=el):
            k = ss(win(f, 0, 9)); e = math.sin(math.pi * win(f, 0, 12))
            path = []; ws = []
            for j in range(12):
                u = j / 11
                a = el - (1.9 * k) * (1 - 0.6 * u) - 0.3
                r = 70
                path.append(V(side * math.cos(a) * r * 0.85, -24 - 10 * u, 12 + math.sin(a) * r * 0.75))
                ws.append(3.0 * e * math.sin(math.pi * u) + 0.001)
            return ribbon_pts(path, ws, up=V(0, 1, 0))
        sq.add(tmr, fn, m_arc)
    for i in range(28):
        a = 2 * math.pi * i / 28 + rnd.uniform(-0.08, 0.08); t0 = rnd.uniform(5, 9); ln = rnd.uniform(10, 18); rmax = rnd.uniform(50, 66)
        tmr = ribbon_topo(8)

        def fn(f, a=a, t0=t0, ln=ln, rmax=rmax):
            k = 1 - (1 - win(f, t0, t0 + 18)) ** 2
            e = math.sin(math.pi * win(f, t0, t0 + 20))
            r1 = 8 + (rmax - 8) * k
            path = []
            for j in range(8):
                u = j / 7
                rr = r1 - ln * (1 - u)
                aa = a + 0.08 * math.sin(u * 3)
                path.append(V(math.cos(aa) * rr, math.sin(aa) * rr - 4, 0.8 + 1.5 * u * e))
            return ribbon_pts(path, [1.4 * e * math.sin(math.pi * j / 7) + 0.001 for j in range(8)])
        sq.add(tmr, fn, m_w)
    for i in range(34):
        a = rnd.uniform(0, 6.28); r0 = rnd.uniform(12, 40); sz = rnd.uniform(0.4, 1.4); t0 = rnd.uniform(6, 14)
        up = rnd.uniform(6, 14); out_ = rnd.uniform(10, 22)
        tm = t_ico(1, 0, seed=900 + i, jit=0.3, stretch=(1, 0.8, 0.6)); ax = rnd_dir(rnd, 3.2)

        def fn(f, a=a, r0=r0, sz=sz, t0=t0, up=up, out_=out_, tm=tm, ax=ax):
            t = max(0.0, (f - t0) / FPS)
            r = r0 + out_ * t
            z = max(sz * 0.4, up * t - 4.9 * t * t)
            vis = (1.0 if f >= t0 else 0.001) * (1 - ss(win(f, 28, 36)))
            return xf(tm[0], V(math.cos(a) * r, math.sin(a) * r - 4, z), Quaternion(ax, 6 * t), sz * vis + 0.001)
        sq.add(tm, fn, m_d)
    return sq.build(col)


# ---------------------------------------------------------------- RINPUN HIKOMEI (Rinpungakure_no_Jutsu1): pul tozu + kor eden parlama
@fx("rinpun", skill="rinpun", anchor="root (canavar konumu, +Y ileri)", start="sk_rinpun kare 12", loop=False, radius_m=30.0,
    notes="Rinpungakure: kanatlarin carpmasiyla (efekt kare 4) 180 kucuk dort uclu parilti one, 30 m genisligine yayilarak savrulur ve "
          "goz kirpar gibi titrer (yesil-sari / beyaz). Efekt kare 14-19 kor eden parlama: parilti bulutu 3 kat buyur + bulut ortasinda "
          "(y ~70, z ~24) alti kollu kisa isik isinlari. Sonra toz 60'a kadar suzulup soner. Oneri kor etme yaricapi 30 m, merkez y 70")
def fx_rinpun(col):
    n = 60
    sq = SF.Seq("chomei_rinpun", n)
    rnd = random.Random(751)
    m_g = mat("M_chomeirp_glint", tex_glint("chomeirp_glint"), emit=3.0, alpha=True)
    m_g2 = mat("M_chomeirp_glint2", tex_glint("chomeirp_glint2", tint=(0.78, 1.0, 0.60)), emit=2.6, alpha=True)
    m_fl = mat("M_chomeirp_flash", tex_streak("chomeirp_flash", (1.0, 1.0, 0.82), seed=6, lines=1), emit=3.5, alpha=True)
    tq = t_quads(1)
    for i in range(180):
        side = rnd.choice((-1, 1)); a = rnd.uniform(0.2, 1.4)
        p0 = V(side * math.cos(a) * rnd.uniform(25, 60), rnd.uniform(-30, -5), 10 + math.sin(a) * rnd.uniform(20, 60))
        tgt = V(rnd.uniform(-30, 30), rnd.uniform(50, 100), rnd.uniform(3, 45))
        t0 = rnd.uniform(2, 10); dur = rnd.uniform(14, 22); sz = rnd.uniform(0.6, 1.6); ph = rnd.uniform(0, 6.28)
        drift = V(rnd.uniform(-1, 1), rnd.uniform(0, 1), rnd.uniform(-0.6, 0.2)) * 6

        def fn(f, p0=p0, tgt=tgt, t0=t0, dur=dur, sz=sz, ph=ph, drift=drift):
            k = 1 - (1 - win(f, t0, t0 + dur)) ** 2
            p = p0.lerp(tgt, k) + drift * win(f, t0 + dur, n)
            tw = 0.55 + 0.45 * abs(math.sin(f * 0.9 + ph))
            flash = 1 + 2.2 * math.sin(math.pi * win(f, 14, 20)) if f >= 14 else 1
            vis = (1 if f >= t0 else 0) * (1 - ss(win(f, 40, 60)))
            s_ = sz * tw * flash * vis + 0.001
            return quad_pts(p, V(1, 0, 0), V(0, 0, 1), s_, s_)
        sq.add(tq, fn, m_g if i % 3 else m_g2)
    for k in range(6):
        tmr = ribbon_topo(9); a = k * math.pi / 3 + 0.3

        def fn(f, a=a, k=k):
            e = math.sin(math.pi * win(f, 14, 20)) if 14 <= f <= 20 else 0.0
            Ln = 34 if k % 2 == 0 else 22
            d = V(math.cos(a), 0, math.sin(a))
            path = [V(0, 70, 24) + d * (Ln * j / 8) for j in range(9)]
            return ribbon_pts(path, [2.6 * e * (1 - j / 8) ** 1.4 + 0.001 for j in range(9)], up=V(0, 1, 0))
        sq.add(tmr, fn, m_fl)
    return sq.build(col)


# ---------------------------------------------------------------- RINPUN KOSEN: alana pul tozu sisi + tekrar eden parlamalar
@fx("rinpun_kosen", skill="rinpun_kosen", anchor="hedef alani merkezi (yerde)", start="sk_rinpun_kosen kare 20", loop=False, radius_m=42.0,
    notes="Rinpungakure'nin alan hali: 0-24 yukaridan alana parilti tozu yagar ve 42 m yaricapta yerden 30 m'ye kadar asili, yavasca donen "
          "bir parilti sisi olur (300 parilti + 10 yumusak altin-yesil toz perdesi); efekt kare 8, 16, 24, 32, 40, 48'de (0.27 sn arayla) "
          "alanin farkli yerinde kor eden parlama (dort kollu isin + yakin parilti 3x). 70-100 toz yere cokup soner. Oyun R=18*s ile uyumlu: "
          "glb yaricapi 42 model metresi")
def fx_rinpun_kosen(col):
    n = 100
    sq = SF.Seq("chomei_rinpun_kosen", n)
    rnd = random.Random(761)
    m_g = mat("M_chomeirk_glint", tex_glint("chomeirk_glint"), emit=3.0, alpha=True)
    m_g2 = mat("M_chomeirk_glint2", tex_glint("chomeirk_glint2", tint=(0.80, 1.0, 0.62)), emit=2.6, alpha=True)
    m_v = mat("M_chomeirk_veil", tex_streak("chomeirk_veil", (0.86, 0.90, 0.52), seed=8, lines=5, a_hi=0.32), emit=0.9, alpha=True)
    m_fl = mat("M_chomeirk_flash", tex_streak("chomeirk_flash", (1.0, 1.0, 0.82), seed=9, lines=1), emit=3.5, alpha=True)
    R = 42.0
    flashes = [(8 + 8 * i, V(rnd.uniform(-0.6, 0.6) * R, rnd.uniform(-0.6, 0.6) * R, rnd.uniform(8, 22))) for i in range(6)]
    tq = t_quads(1)
    for i in range(300):
        r = R * math.sqrt(rnd.random()); a = rnd.uniform(0, 6.28); h = rnd.uniform(1, 30)
        t0 = rnd.uniform(0, 22); sz = rnd.uniform(0.6, 1.5); ph = rnd.uniform(0, 6.28); w = rnd.uniform(0.004, 0.012) * rnd.choice((-1, 1))

        def fn(f, r=r, a=a, h=h, t0=t0, sz=sz, ph=ph, w=w):
            fall = 1 - ss(win(f, t0, t0 + 18))
            aa = a + w * f
            hh = h + 30 * fall - 0.8 * h * ss(win(f, 70, 100))
            p = V(math.cos(aa) * r, math.sin(aa) * r, hh)
            tw = 0.5 + 0.5 * abs(math.sin(f * 0.7 + ph))
            boost = 1.0
            for fl, c in flashes:
                if fl <= f <= fl + 5 and (p - c).length < 18:
                    boost = 1 + 2.0 * math.sin(math.pi * (f - fl) / 5)
            vis = (1 if f >= t0 else 0) * (1 - ss(win(f, 82, 100)))
            s_ = sz * tw * boost * vis + 0.001
            return quad_pts(p, V(1, 0, 0), V(0, 0, 1), s_, s_)
        sq.add(tq, fn, m_g if i % 3 else m_g2)
    for i in range(10):
        a0 = rnd.uniform(0, 6.28); r0 = rnd.uniform(10, 34); h = rnd.uniform(4, 22); w = rnd.uniform(0.006, 0.012)
        tmr = ribbon_topo(10)

        def fn(f, a0=a0, r0=r0, h=h, w=w):
            e = ss(win(f, 6, 26)) * (1 - ss(win(f, 74, 100)))
            path = []
            for j in range(10):
                u = j / 9
                a = a0 + w * f + u * 1.4
                path.append(V(math.cos(a) * r0, math.sin(a) * r0, h + 2 * math.sin(u * 5 + f * 0.05)))
            return ribbon_pts(path, [7.0 * e * math.sin(math.pi * j / 9) + 0.001 for j in range(10)], up=V(0, 0, 1), cross=True)
        sq.add(tmr, fn, m_v)
    for fl, c in flashes:
        for k in range(4):
            tmr = ribbon_topo(7); a = k * math.pi / 2 + 0.785 * (fl % 2)

            def fn(f, a=a, fl=fl, c=c, k=k):
                e = math.sin(math.pi * (f - fl) / 5) if fl <= f <= fl + 5 else 0.0
                d = V(math.cos(a), 0.3 * math.sin(a), math.sin(a)).normalized()
                Ln = 22 if k % 2 == 0 else 15
                return ribbon_pts([c + d * (Ln * j / 6) for j in range(7)], [2.0 * e * (1 - j / 6) ** 1.4 + 0.001 for j in range(7)], up=V(0, 1, 0))
            sq.add(tmr, fn, m_fl)
    return sq.build(col)


# ---------------------------------------------------------------- MUSHI DAMA: tek bocek (dongu) + agizdan surunun cikisi + isirik
@fx("mushi_bug", skill="mushi_swarm", anchor="mermi (oyun BijuChomeiFX.bug() ile 14 kez dogurur, +Y ucus yonu)", start="-", loop=True,
    radius_m=1.6, speed_mps=60,
    notes="tek chakra bocegi (dongu, 6 kare): koyu camgobegi-yesil yumurta govde + 2 cift saydam soluk yesil damarli kanat hizli cirpar. "
          "Boy 2.6 model metresi (Chomei'nin ~1/17'si). Oyunda yon = ucus yonu")
def fx_mushi_bug(col):
    n = 6
    sq = SF.Seq("chomei_mushi_bug", n, step=1)
    m_b = mat("M_chomeimb_body", tex_solid2("chomeimb_body", (0.10, 0.28, 0.30), (0.30, 0.56, 0.44)), emit=0.6)
    m_w = mat("M_chomeimb_wing", tex_bugwing("chomeimb_wing"), emit=0.8, alpha=True)
    tb, tw = bug_parts()

    def pose(f):
        return bug_pose(tb, tw, V(0, 0, 0.12 * math.sin(2 * math.pi * f / n)), V(0, 1, 0), 1.3, 0.9 * math.sin(2 * math.pi * f / n))
    sq.add(tb, lambda f: pose(f)[0], m_b)
    sq.add(tw, lambda f: pose(f)[1], m_w)
    return sq.build(col, loop=True)


@fx("mushi_swarm_spew", skill="mushi_swarm", anchor="mouth", start="sk_mushi_swarm kare 12", loop=False, radius_m=10.0,
    notes="agizdan 40 kucuk bocek patlar gibi one dagilir (0-24) + 10 koyu yesil tukruk / chakra cizgisi. Oyundaki 14 mermi bocek "
          "(mushi_bug) bunun ardindan ucar; bu efekt yalniz cikis bulutu")
def fx_mushi_swarm_spew(col):
    n = 30
    sq = SF.Seq("chomei_mushi_swarm_spew", n)
    rnd = random.Random(771)
    m_b = mat("M_chomeims_body", tex_solid2("chomeims_body", (0.10, 0.28, 0.30), (0.30, 0.56, 0.44)), emit=0.6)
    m_w = mat("M_chomeims_wing", tex_bugwing("chomeims_wing"), emit=0.8, alpha=True)
    m_s = mat("M_chomeims_spit", tex_streak("chomeims_spit", (0.36, 0.70, 0.40), seed=11, lines=2), emit=1.2, alpha=True)
    tb, tw = bug_parts()
    for i in range(40):
        d = rnd_dir(rnd, 0.7, V(0, 1, -0.15).normalized()); sp = rnd.uniform(30, 60); t0 = rnd.uniform(0, 14); ph = rnd.uniform(0, 6.28)
        cur = rnd_dir(rnd, 3.2) * rnd.uniform(4, 10)

        def at(f, d=d, sp=sp, t0=t0, ph=ph, cur=cur):
            t = max(0.0, (f - t0) / FPS)
            p = d * sp * t + cur * t * t * 2 + V(0, 1.5, 0)
            vis = (1.0 if f >= t0 else 0.001) * (1 - ss(win(f, 22, 30)))
            fwd = (d * sp + cur * t * 4).normalized()
            return bug_pose(tb, tw, p, fwd, 1.3 * vis + 0.001, 0.9 * math.sin(f * 2.1 + ph))
        sq.add(tb, (lambda f, at=at: at(f)[0]), m_b)
        sq.add(tw, (lambda f, at=at: at(f)[1]), m_w)
    for i in range(10):
        d = rnd_dir(rnd, 0.5, V(0, 1, -0.1).normalized()); tmr = ribbon_topo(8)

        def fn(f, d=d):
            k = win(f, 0, 10); e = math.sin(math.pi * win(f, 0, 14))
            return ribbon_pts([d * (2 + 26 * k * (j / 7)) for j in range(8)], [0.7 * e * math.sin(math.pi * j / 7) + 0.001 for j in range(8)], up=V(0, 0, 1), cross=True)
        sq.add(tmr, fn, m_s)
    return sq.build(col)


@fx("mushi_bite", skill="mushi_swarm", anchor="hedef (bocek carptiginda; oyun bite())", start="bocek hedefe ulastiginda", loop=False, radius_m=3.0,
    notes="isirik + chakra emme: 4 cift kucuk yesil cene yayi hedefe kapanir (0-6), sonra 14 parlak yesil chakra zerresi hedeften disa / "
          "yukari (bocegin sahibine) kopar (6-20). Kan yok; kucuk olcek (hedef insan boyu)")
def fx_mushi_bite(col):
    n = 20
    sq = SF.Seq("chomei_mushi_bite", n, step=1)
    rnd = random.Random(781)
    m_j = mat("M_chomeimbi_jaw", tex_streak("chomeimbi_jaw", (0.56, 0.96, 0.46), seed=12, lines=1), emit=2.0, alpha=True)
    m_m = mat("M_chomeimbi_mote", tex_solid2("chomeimbi_mote", (0.46, 0.90, 0.46), (0.82, 1.0, 0.70)), emit=2.2)
    for i in range(4):
        a = i * math.pi / 2 + 0.4
        for side in (1, -1):
            tmr = ribbon_topo(7)

            def fn(f, a=a, side=side):
                k = ss(win(f, 0, 5)); e = math.sin(math.pi * win(f, 0, 8))
                c = V(math.cos(a), math.sin(a), 0.4).normalized() * 1.6
                t_ = V(-math.sin(a), math.cos(a), 0)
                path = []
                for j in range(7):
                    u = j / 6
                    ang = side * (1.2 - 1.0 * k) * (1 - u) * 0.9
                    path.append(c * (1 + u * 0.6) + t_ * side * math.sin(ang) * 1.2 + V(0, 0, 1.0))
                return ribbon_pts(path, [0.16 * e * (1 - u_ * 0.7) + 0.001 for u_ in [j / 6 for j in range(7)]])
            sq.add(tmr, fn, m_j)
    for i in range(14):
        d = rnd_dir(rnd, 1.2, V(0, 0, 1)); sp = rnd.uniform(3, 7); t0 = rnd.uniform(5, 9)
        tm = t_ico(1, 0, seed=40 + i, jit=0.1)

        def fn(f, d=d, sp=sp, t0=t0, tm=tm):
            t = max(0.0, (f - t0) / FPS)
            vis = (1.0 if f >= t0 else 0.001) * (1 - ss(win(f, 14, 20)))
            return xf(tm[0], V(0, 0, 1.0) + d * sp * t, scale=0.16 * vis + 0.001)
        sq.add(tm, fn, m_m)
    return sq.build(col)


# ---------------------------------------------------------------- MUSHI ARASHI: bes ayri bocek surusu
@fx("mushi_arashi_swarm", skill="mushi_arashi", anchor="mermi (bes suru; +Y ucus yonu)", start="sk_mushi_arashi kare 18, 24, 30, 36, 42", loop=True,
    radius_m=8.0, speed_mps=45,
    notes="tek suru (dongu, 30 kare): 64 bocek uzun bir sarmal bulut icinde (r 3-8 m, boy 22 m) doner ve kendi ekseni boyunca akar; "
          "basinda daha yogun. Oyunda bes tane, her biri kendi hedefine doner (homing oyunda)")
def fx_mushi_arashi_swarm(col):
    n = 30
    sq = SF.Seq("chomei_mushi_arashi_swarm", n, step=2)
    rnd = random.Random(791)
    m_b = mat("M_chomeima_body", tex_solid2("chomeima_body", (0.08, 0.24, 0.28), (0.26, 0.50, 0.40)), emit=0.6)
    m_w = mat("M_chomeima_wing", tex_bugwing("chomeima_wing"), emit=0.8, alpha=True)
    tb = t_ico(1, 0, seed=8, jit=0.05, stretch=(0.5, 1.0, 0.42)); tw = t_quads(2)
    for i in range(64):
        y0 = rnd.uniform(0, 1) ** 1.6; r = 2.5 + 6 * y0 * rnd.uniform(0.6, 1.0); a0 = rnd.uniform(0, 6.28)
        turns = rnd.choice((1, 2)) * rnd.choice((-1, 1)); ph = rnd.uniform(0, 6.28); sz = rnd.uniform(0.9, 1.3)

        def at(f, y0=y0, r=r, a0=a0, turns=turns, ph=ph, sz=sz):
            u = (y0 + f / n) % 1.0
            a = a0 + turns * 2 * math.pi * f / n
            p = V(math.cos(a) * r, 4 - 22 * u, math.sin(a) * r)
            fwd = V(-math.sin(a) * turns, 0.6, math.cos(a) * turns).normalized()
            rr_, ff, uu = frame_of(fwd)
            body = [p + rr_ * v.x * sz + ff * v.y * sz + uu * v.z * sz for v in tb[0]]
            fl = 0.9 * math.sin(f * 2.3 + ph); wings = []
            for side in (1, -1):
                ax_u = (rr_ * side * math.cos(fl) + uu * math.sin(fl)).normalized()
                wings += quad_pts(p + uu * 0.2 * sz, ax_u, ff, 1.2 * sz, 0.45 * sz, off_u=0.6 * sz)
            return body, wings
        sq.add(tb, (lambda f, at=at: at(f)[0]), m_b)
        sq.add(tw, (lambda f, at=at: at(f)[1]), m_w)
    return sq.build(col, loop=True)


@fx("mushi_arashi_spew", skill="mushi_arashi", anchor="mouth", start="sk_mushi_arashi kare 18", loop=False, radius_m=12.0,
    notes="bes cikis nabzi (efekt kare 0, 6, 12, 18, 24): her nabizda agizdan 16 bocek halka gibi acilarak firlar + yesil chakra cizgisi "
          "halkasi. Oyundaki bes suru (mushi_arashi_swarm) bu nabizlardan cikar")
def fx_mushi_arashi_spew(col):
    n = 44
    sq = SF.Seq("chomei_mushi_arashi_spew", n)
    rnd = random.Random(797)
    m_b = mat("M_chomeimas_body", tex_solid2("chomeimas_body", (0.08, 0.24, 0.28), (0.26, 0.50, 0.40)), emit=0.6)
    m_w = mat("M_chomeimas_wing", tex_bugwing("chomeimas_wing"), emit=0.8, alpha=True)
    m_s = mat("M_chomeimas_line", tex_streak("chomeimas_line", (0.50, 0.92, 0.50), seed=13, lines=1), emit=1.8, alpha=True)
    tb, tw = bug_parts()
    for pz in range(5):
        f0 = 6 * pz; yaw = (pz - 2) * 0.35
        base = V(math.sin(yaw), math.cos(yaw), -0.1).normalized()
        for i in range(16):
            a = 2 * math.pi * i / 16; spread = rnd.uniform(0.25, 0.45); sp = rnd.uniform(36, 52); ph = rnd.uniform(0, 6.28)
            r_, f_, u_ = frame_of(base)
            d = (base + (r_ * math.cos(a) + u_ * math.sin(a)) * spread).normalized()

            def at(f, d=d, sp=sp, f0=f0, ph=ph):
                t = max(0.0, (f - f0) / FPS)
                vis = (1.0 if f >= f0 else 0.001) * (1 - ss(win(f, f0 + 14, f0 + 20)))
                return bug_pose(tb, tw, V(0, 1.5, 0) + d * sp * t, d, 1.1 * vis + 0.001, 0.9 * math.sin(f * 2.1 + ph))
            sq.add(tb, (lambda f, at=at: at(f)[0]), m_b)
            sq.add(tw, (lambda f, at=at: at(f)[1]), m_w)
        tmr = ribbon_topo(17)

        def ring(f, f0=f0, base=base):
            k = win(f, f0, f0 + 10); e = math.sin(math.pi * k) if f >= f0 else 0.0
            r_, f_, u_ = frame_of(base)
            c = base * (2 + 14 * k); rr = 1.5 + 7 * k
            path = [c + (r_ * math.cos(2 * math.pi * j / 16) + u_ * math.sin(2 * math.pi * j / 16)) * rr for j in range(17)]
            return ribbon_pts(path, [0.5 * e + 0.001] * 17, up=base)
        sq.add(tmr, ring, m_s)
    return sq.build(col)


# ---------------------------------------------------------------- MUSHIKUI: cene atilis isirigi
@fx("mushikui", skill="mushikui", anchor="mouth", start="sk_mushikui kare 6", loop=False, radius_m=9.0,
    notes="atilip isirma: agzin iki yaninda iki dev yesil chakra cene hayaleti (hilal seritler) acilir (0-7) ve efekt kare 10'da "
          "(aksiyon 16) sertce kapanir; kapanma aninda 10 kisa kirik cizgi disa sacilir; isirik yerinden 24 koyu kirmizi kan damlasi "
          "dusup yere iner (kanama). Isirik noktasi agzin 7 m onu")
def fx_mushikui(col):
    n = 34
    sq = SF.Seq("chomei_mushikui", n, step=1)
    rnd = random.Random(801)
    m_j = mat("M_chomeimk_jaw", tex_streak("chomeimk_jaw", (0.52, 0.96, 0.44), seed=14, lines=1), emit=2.2, alpha=True)
    m_sn = mat("M_chomeimk_snap", tex_streak("chomeimk_snap", (0.92, 1.0, 0.70), seed=15, lines=1), emit=3.0, alpha=True)
    m_bl = mat("M_chomeimk_blood", tex_solid2("chomeimk_blood", (0.36, 0.03, 0.05), (0.58, 0.08, 0.10)), emit=0.3)
    B = V(0, 7, -0.5)
    for side in (1, -1):
        for layer in range(2):
            tmr = ribbon_topo(14)

            def fn(f, side=side, layer=layer):
                op = ss(win(f, 0, 7)) * (1 - ss(win(f, 8, 10)))
                e = math.sin(math.pi * win(f, 0, 16)) * (0.7 if layer else 1.0)
                path = []
                for j in range(14):
                    u = j / 13
                    ang = (0.25 + 1.1 * op) * side
                    arc = math.sin(math.pi * u * 0.8)
                    p = V(side * (5.0 + 3.0 * arc) * math.cos(ang * u), 1 + 9 * u * math.cos(ang * 0.5), (layer * 1.5 - 0.7) + 2.5 * arc - 3 * u * u)
                    path.append(p)
                ws = [(0.9 * (1 - j / 13) + 0.15) * e + 0.001 for j in range(14)]
                return ribbon_pts(path, ws, up=V(0, 0, 1), cross=True)
            sq.add(tmr, fn, m_j)
    for i in range(10):
        d = rnd_dir(rnd, 1.6, V(0, 1, 0)); tmr = ribbon_topo(6); ln = rnd.uniform(4, 8)

        def fn(f, d=d, ln=ln):
            e = math.sin(math.pi * win(f, 10, 16)) if f >= 10 else 0.0
            k = win(f, 10, 16)
            return ribbon_pts([B + d * (2 + ln * k + ln * 0.8 * (j / 5)) for j in range(6)], [0.4 * e * (1 - j / 5) + 0.001 for j in range(6)], up=V(0, 0, 1), cross=True)
        sq.add(tmr, fn, m_sn)
    for i in range(24):
        d = rnd_dir(rnd, 1.3, V(0, 0.4, 0.6).normalized()); sp = rnd.uniform(5, 14); sz = rnd.uniform(0.25, 0.6); t0 = rnd.uniform(10, 14)
        tm = t_ico(1, 0, seed=60 + i, jit=0.15, stretch=(1, 1, 1.4))

        def fn(f, d=d, sp=sp, sz=sz, t0=t0, tm=tm):
            t = max(0.0, (f - t0) / FPS)
            p = B + d * sp * t + V(0, 0, -9.8 * 0.5 * t * t)
            vis = (1.0 if f >= t0 else 0.001) * (1 - ss(win(f, 26, 34)))
            return xf(tm[0], p, scale=sz * vis + 0.001)
        sq.add(tm, fn, m_bl)
    return sq.build(col)


# ---------------------------------------------------------------- GEKITO YOKAKU: parlayan boynuz + duz delici hucum
@fx("gekito_horn", skill="gekito_yokaku", anchor="horn_tip (dinlenme yonunde boynuz +Z; kemige bagla)", start="sk_gekito_yokaku kare 0", loop=False,
    radius_m=4.0,
    notes="boynuz dolumu: boynuz boyunca asagidan yukari akan 8 sari-yesil isik cizgisi (0-22), uca dogru cekilen 18 zerre, uc noktada "
          "nabiz atan parlak cekirdek (r 1.2 -> 3, 0-40). Kare 22-34 hucum boyunca tam parlak, 40'ta soner")
def fx_gekito_horn(col):
    n = 44
    sq = SF.Seq("chomei_gekito_horn", n)
    rnd = random.Random(811)
    m_l = mat("M_chomeigh_line", tex_streak("chomeigh_line", (0.86, 1.0, 0.42), seed=16, lines=1), emit=2.6, alpha=True)
    m_c = mat("M_chomeigh_core", tex_solid2("chomeigh_core", (0.80, 1.0, 0.44), (1.0, 1.0, 0.86)), emit=3.0)
    m_m = mat("M_chomeigh_mote", tex_solid2("chomeigh_mote", (0.60, 0.96, 0.40), (0.90, 1.0, 0.70)), emit=2.4)
    for i in range(8):
        a = 2 * math.pi * i / 8; tmr = ribbon_topo(10); sp = rnd.uniform(0.8, 1.3)

        def fn(f, a=a, sp=sp):
            e = ss(win(f, 0, 8)) * (1 - ss(win(f, 36, 44)))
            head = (f * 0.06 * sp) % 1.0
            path = []; ws = []
            for j in range(10):
                u = j / 9
                z = -13 + 14.5 * u
                rr = 1.9 * (1 - u * 0.75) + 0.25
                path.append(V(math.cos(a + u * 0.6) * rr, math.sin(a + u * 0.6) * rr, z))
                lit = max(0.0, 1 - abs(u - head) * 4)
                ws.append((0.08 + 0.32 * lit) * e + 0.001)
            return ribbon_pts(path, ws, up=V(math.cos(a), math.sin(a), 0))
        sq.add(tmr, fn, m_l)
    for i in range(18):
        d = rnd_dir(rnd, 3.2); r0 = rnd.uniform(6, 12); t0 = rnd.uniform(0, 16)
        tm = t_ico(1, 0, seed=70 + i, jit=0.1)

        def fn(f, d=d, r0=r0, t0=t0, tm=tm):
            k = win(f, t0, t0 + 8)
            vis = 1.0 if t0 <= f <= t0 + 8 else 0.001
            return xf(tm[0], d * r0 * (1 - k) + V(0, 0, 1.5), scale=0.35 * vis + 0.001)
        sq.add(tm, fn, m_m)
    tm = t_ico(1, 2, seed=3, jit=0.12)

    def core(f):
        g = (1.2 + 1.8 * ss(win(f, 4, 22))) * (1 + 0.18 * math.sin(f * 1.3)) * ss(win(f, 0, 4)) * (1 - ss(win(f, 36, 44))) + 0.001
        return xf(tm[0], V(0, 0, 1.6), Quaternion(V(0, 0, 1), f * 0.3), (g, g, g * 1.5))
    sq.add(tm, core, m_c)
    return sq.build(col)


@fx("gekito_pierce", skill="gekito_yokaku", anchor="root (hucum basladigi yer, +Y hucum yonu)", start="sk_gekito_yokaku kare 22", loop=False,
    radius_m=12.0, speed_mps=220,
    notes="duz delici hucum izi: boynuz yuksekliginde (z 30-62) 22 paralel sari-yesil hiz cizgisi 0-12 arasinda y 0 -> 96 m uzar "
          "(oneri hucum hizi ~220 m/s, 0.4 sn), 12-26 soner; ucta (y 96) efekt kare 12'de 14 disa kirik delis cizgisi + 10 yesil kivilcim. "
          "Hasar seridi oneri: 12 m genislik, 96 m boy")
def fx_gekito_pierce(col):
    n = 28
    sq = SF.Seq("chomei_gekito_pierce", n, step=1)
    rnd = random.Random(821)
    m_s = mat("M_chomeigp_speed", tex_streak("chomeigp_speed", (0.84, 1.0, 0.50), seed=17, lines=1), emit=2.4, alpha=True)
    m_p = mat("M_chomeigp_pierce", tex_streak("chomeigp_pierce", (1.0, 1.0, 0.80), seed=18, lines=1), emit=3.2, alpha=True)
    m_k = mat("M_chomeigp_spark", tex_solid2("chomeigp_spark", (0.60, 0.96, 0.40), (0.92, 1.0, 0.72)), emit=2.4)
    L = 96.0
    for i in range(22):
        x = rnd.gauss(0, 4.0); z = rnd.uniform(30, 62) if i > 3 else 56 + rnd.uniform(-2, 2); lag = rnd.uniform(0, 3); w = rnd.uniform(0.3, 0.8)
        tmr = ribbon_topo(8)

        def fn(f, x=x, z=z, lag=lag, w=w):
            k = ss(win(f, lag, 12)); e = 1 - ss(win(f, 12 + lag, 26))
            y1 = L * k; y0 = y1 * (0.25 * ss(win(f, 8, 26)))
            return ribbon_pts([V(x, y0 + (y1 - y0) * j / 7, z) for j in range(8)], [w * e * (0.4 + 0.6 * j / 7) + 0.001 for j in range(8)], up=V(0, 0, 1), cross=(i % 2 == 0))
        sq.add(tmr, fn, m_s)
    for i in range(14):
        d = rnd_dir(rnd, 1.2, V(0, 1, 0)); tmr = ribbon_topo(6); ln = rnd.uniform(8, 16)

        def fn(f, d=d, ln=ln):
            e = math.sin(math.pi * win(f, 12, 20)) if f >= 12 else 0.0
            k = win(f, 12, 20)
            c = V(0, L, 56)
            return ribbon_pts([c + d * (ln * k + ln * (j / 5)) for j in range(6)], [0.9 * e * (1 - j / 5) + 0.001 for j in range(6)], up=V(0, 0, 1), cross=True)
        sq.add(tmr, fn, m_p)
    for i in range(10):
        d = rnd_dir(rnd, 1.4, V(0, 1, 0.2).normalized()); sp = rnd.uniform(20, 40)
        tm = t_ico(1, 0, seed=90 + i, jit=0.1)

        def fn(f, d=d, sp=sp, tm=tm):
            t = max(0.0, (f - 12) / FPS)
            vis = (1.0 if f >= 12 else 0.001) * (1 - ss(win(f, 20, 28)))
            return xf(tm[0], V(0, L, 56) + d * sp * t + V(0, 0, -4.9 * t * t), scale=0.6 * vis + 0.001)
        sq.add(tm, fn, m_k)
    return sq.build(col)


# ---------------------------------------------------------------- KOKUN (Fu's_Cocoon): ipek koza
COC_R1, COC_Z1, COC_R2, COC_Z2 = 33.0, 31.0, 23.0, 67.0
COC_TOP = COC_Z2 + COC_R2


def coc_r(z):
    a = COC_R1 ** 2 - (z - COC_Z1) ** 2
    b = COC_R2 ** 2 - (z - COC_Z2) ** 2
    return math.sqrt(max(a, b, 0.0))


@fx("kokun", skill="kokun", anchor="root (yerde, canavarin altinda)", start="sk_kokun kare 0", loop=False, radius_m=34.0,
    notes="Fu's_Cocoon: 0-14 govdeden yere 36 soluk camgobegi ipek bant firlar ve yere capalanir; 8-30 yesil, koyu hucre damarli kabak "
          "bicimli koza (alt lob r 33, ust lob r 23, boy 90 m, 10 derece egik) asagidan yukari orulerek kapanir; 30-74 hafifce nefes alir "
          "(canavar icerde; oyun hasarsizlik bu aralikta). 74-80 koza 64 yesil kabuk parcasina catlayip disa sacilir, bantlar yere duser, 96'da biter")
def fx_kokun(col):
    n = 96
    sq = SF.Seq("chomei_kokun", n)
    rnd = random.Random(831)
    m_s = mat("M_chomeiko_silk", tex_silk("chomeiko_silk"), emit=0.25)
    m_t = mat("M_chomeiko_thread", tex_thread("chomeiko_thread"), emit=0.6, alpha=True)
    tilt = Quaternion(V(1, 0, 0), math.radians(-10))
    NU, NV = 40, 30
    tg = t_grid(NU, NV)
    bumps = [(rnd.uniform(0, 6.28), rnd.uniform(0.1, 0.9), rnd.uniform(0.02, 0.05)) for _ in range(14)]

    def surf(u, v, f):
        z = COC_TOP * v
        r = coc_r(z)
        a = 2 * math.pi * u
        w = 1.0 + 0.02 * math.sin(f * 0.18 + v * 6) * (1 if 30 <= f <= 74 else 0)
        for ba, bv, bh in bumps:
            w += bh * math.exp(-((math.atan2(math.sin(a - ba), math.cos(a - ba))) ** 2 / 0.08 + (v - bv) ** 2 / 0.006))
        return tilt @ V(math.cos(a) * r * w, math.sin(a) * r * w, z) + V(0, -3, 0)

    def shell(f):
        k = ss(win(f, 8, 30)); gone = f >= 75
        out = []
        for j in range(NV + 1):
            v = j / NV
            vv = min(v, k)
            for i in range(NU + 1):
                u = i / NU
                p = surf(u, vv, f)
                if gone:
                    p = V(0, -3, COC_TOP * 0.4)
                elif k < 0.01:
                    p = V(0, -3, 0.0)
                out.append(p)
        return out
    sq.add(tg, shell, m_s)
    for i in range(36):
        u = rnd.uniform(0, 1); v = rnd.uniform(0.12, 0.42); a = 2 * math.pi * u
        rg = rnd.uniform(44, 62); t0 = rnd.uniform(0, 8); w = rnd.uniform(0.7, 1.3); bend = rnd.uniform(-4, 4)
        tmr = ribbon_topo(8)

        def fn(f, u=u, v=v, a=a, rg=rg, t0=t0, w=w, bend=bend):
            k = ss(win(f, t0, t0 + 8))
            s0 = surf(u, v, 30)
            g = V(math.cos(a) * rg, math.sin(a) * rg - 3, 0.2)
            drop = ss(win(f, 76, 92))
            path = []
            for j in range(8):
                t = j / 7 * k
                p = s0.lerp(g, t) + V(0, 0, bend * math.sin(math.pi * t))
                if f < 30:
                    p = V(0, -3, 30).lerp(p, ss(win(f, t0, t0 + 6)))
                p.z = p.z * (1 - drop) + 0.2 * drop
                path.append(p)
            vis = (1 if f >= t0 else 0) * (1 - ss(win(f, 86, 96)))
            return ribbon_pts(path, [w * vis * (1 - 0.5 * j / 7) + 0.001 for j in range(8)], up=(g - s0).normalized().cross(V(0, 0, 1)) if (g - s0).length > 1 else None)
        sq.add(tmr, fn, m_t)
    for i in range(64):
        u = (i % 8) / 8 + rnd.uniform(0, 0.1); v = (i // 8) / 8 + rnd.uniform(0.02, 0.1)
        sp = rnd.uniform(25, 50); sz = rnd.uniform(9, 13); ax = rnd_dir(rnd, 3.2)
        tq = t_grid(2, 2)

        def fn(f, u=u, v=v, sp=sp, sz=sz, ax=ax):
            if f < 74:
                return [V(0, -3, COC_TOP * 0.4)] * 9
            t = (f - 74) / FPS
            c = surf(u, v, 74)
            out_ = (c - V(0, -3, COC_TOP * 0.45)).normalized()
            c = c + out_ * sp * t + V(0, 0, -9.8 * t * t)
            if c.z < 0.3:
                c.z = 0.3
            r_, f_, u_ = frame_of(out_)
            q = Quaternion(ax, 3 * t)
            s_ = sz * (1 - ss(win(f, 84, 96))) + 0.001
            pts = []
            for jj in range(3):
                for ii in range(3):
                    lp = (r_ * (ii - 1) + u_ * (jj - 1)) * s_ * 0.5 - out_ * (0.6 * s_ * ((ii - 1) ** 2 + (jj - 1) ** 2) * 0.15)
                    pts.append(c + q @ lp)
            return pts
        sq.add(tq, fn, m_s)
    return sq.build(col)


# ---------------------------------------------------------------- CHAKRA KYUSHU: cevreden chakra zerreleri gogse akar
@fx("chakra_kyushu", skill="chakra_kyushu", anchor="chest", start="sk_chakra_kyushu kare 14", loop=False, radius_m=80.0,
    notes="70-85 m cevreden (agirlikla onde ve asagida: dusmanlarin bulundugu yer) 110 isik zerresi ikiser saniyelik sarmal yollarla "
          "goguse akar; her zerrenin arkasinda kisa mavi-yesil kuyruk; gogus cevresinde 3 ince isik halkasi zerreler ulastikca nabiz "
          "atar (0-46 akis, 46-58 soner). Oyun: zerreler dusmanin gercek yerinden cikmali ise glb yalniz gorsel; yaricap 80")
def fx_chakra_kyushu(col):
    n = 58
    sq = SF.Seq("chomei_chakra_kyushu", n)
    rnd = random.Random(841)
    m_m = mat("M_chomeick_mote", tex_solid2("chomeick_mote", (0.50, 0.86, 1.0), (0.88, 1.0, 0.92)), emit=2.6)
    m_t = mat("M_chomeick_tail", tex_streak("chomeick_tail", (0.46, 0.92, 0.80), seed=19, lines=1), emit=1.8, alpha=True)
    m_r = mat("M_chomeick_ring", tex_streak("chomeick_ring", (0.62, 1.0, 0.70), seed=20, lines=2), emit=2.0, alpha=True)
    for i in range(110):
        d = rnd_dir(rnd, 1.5, V(0, 0.8, -0.6).normalized()); r0 = rnd.uniform(55, 85); t0 = rnd.uniform(0, 30); dur = rnd.uniform(14, 22)
        sw = rnd.uniform(0.8, 1.6) * rnd.choice((-1, 1))
        tm = t_ico(1, 0, seed=100 + i, jit=0.05); tmr = ribbon_topo(6)
        ax = d.cross(V(0, 0, 1)).normalized() if abs(d.z) < 0.95 else V(1, 0, 0)

        def pos(f, d=d, r0=r0, t0=t0, dur=dur, sw=sw, ax=ax):
            k = min(1.0, max(0.0, (f - t0) / dur)) ** 1.4
            r = r0 * (1 - k) + 1.0
            return Quaternion(ax, sw * k) @ (d * r)

        def fn(f, pos=pos, t0=t0, dur=dur, tm=tm):
            vis = 1.0 if t0 <= f <= t0 + dur else 0.001
            return xf(tm[0], pos(f), scale=0.7 * vis + 0.001)

        def tail(f, pos=pos, t0=t0, dur=dur):
            vis = 1.0 if t0 + 1 <= f <= t0 + dur else 0.0
            path = [pos(f - j * 0.8) for j in range(6)]
            return ribbon_pts(path, [0.35 * vis * (1 - j / 6) + 0.001 for j in range(6)], up=V(0, 0, 1), cross=True)
        sq.add(tm, fn, m_m)
        sq.add(tmr, tail, m_t)
    for k in range(3):
        tmr = ribbon_topo(25); q = Quaternion(V(1, 0.3 * k, 0.2).normalized(), k * 1.05)

        def ring(f, q=q, k=k):
            e = ss(win(f, 6, 14)) * (1 - ss(win(f, 46, 58)))
            pul = 1 + 0.25 * math.sin(f * 0.8 + k * 2)
            rr = 9 * pul
            path = [q @ V(math.cos(2 * math.pi * j / 24 + f * 0.05) * rr, math.sin(2 * math.pi * j / 24 + f * 0.05) * rr, 0) for j in range(25)]
            return ribbon_pts(path, [0.6 * e + 0.001] * 25, up=q @ V(0, 0, 1))
        sq.add(tmr, ring, m_r)
    return sq.build(col)


# ---------------------------------------------------------------- HANE ARASHI: alti kanadin tek cirpisi, onundeki her seyi savurur
@fx("hane_arashi", skill="hane_arashi", anchor="root (canavar konumu, +Y ileri)", start="sk_hane_arashi kare 20", loop=False, radius_m=60.0,
    notes="tek dev cirpis (efekt kare 2-6): kanatlarin cevresinden one 46 uzun ruzgar cizgisi akar (y -10 -> 190 m, hafif sarmal, yesilimsi "
          "saydam), yerde one dogru 30 alcak toz cizgisi (koyu toprak tonunda), y 30-150 arasinda yerden 50 toprak / kaya parcasi ve 40 yaprak "
          "one-yukari savrulur. 60'ta biter. Kubbe / koni kabuk yok. Itme koridoru oneri: 80 m genislik, 180 m boy")
def fx_hane_arashi(col):
    n = 60
    sq = SF.Seq("chomei_hane_arashi", n)
    rnd = random.Random(851)
    m_w = mat("M_chomeiha_wind", tex_streak("chomeiha_wind", (0.78, 0.96, 0.72), seed=21, lines=3, a_hi=0.75), emit=1.2, alpha=True)
    m_g = mat("M_chomeiha_dust", tex_streak("chomeiha_dust", (0.46, 0.38, 0.26), seed=22, lines=4, a_hi=0.6), emit=0.2, alpha=True)
    m_d = mat("M_chomeiha_earth", tex_earth("chomeiha_earth", (0.40, 0.32, 0.22), (0.26, 0.20, 0.14), (0.48, 0.40, 0.28), seed=23))
    m_l = mat("M_chomeiha_leaf", tex_leaf("chomeiha_leaf"))
    for i in range(46):
        x0 = rnd.uniform(-60, 60); z0 = rnd.uniform(4, 70); t0 = rnd.uniform(0, 8); sp = rnd.uniform(5.5, 8.0); ln = rnd.uniform(26, 48)
        sw = rnd.uniform(0.6, 1.4) * rnd.choice((-1, 1)); w = rnd.uniform(1.0, 2.2)
        tmr = ribbon_topo(10)

        def fn(f, x0=x0, z0=z0, t0=t0, sp=sp, ln=ln, sw=sw, w=w):
            head = -10 + sp * max(0.0, f - t0)
            e = math.sin(math.pi * win(f, t0, t0 + 34)) if f >= t0 else 0.0
            path = []
            for j in range(10):
                u = j / 9
                y = head - ln * (1 - u)
                pr = max(0.0, y) / 190
                a = sw * y / 60
                x = x0 * (1 + 0.25 * pr) + 3 * math.sin(a)
                z = max(1.0, z0 * (1 - 0.35 * pr) + 3 * math.cos(a))
                path.append(V(x, y, z))
            return ribbon_pts(path, [w * e * math.sin(math.pi * j / 9) + 0.001 for j in range(10)], up=V(0, 0, 1), cross=(z0 > 30))
        sq.add(tmr, fn, m_w)
    for i in range(30):
        x0 = rnd.uniform(-50, 50); t0 = rnd.uniform(4, 14); sp = rnd.uniform(5, 7); ln = rnd.uniform(20, 36)
        tmr = ribbon_topo(8)

        def fn(f, x0=x0, t0=t0, sp=sp, ln=ln):
            head = 10 + sp * max(0.0, f - t0)
            e = math.sin(math.pi * win(f, t0, t0 + 36)) if f >= t0 else 0.0
            path = [V(x0 + 2 * math.sin(j), head - ln * (1 - j / 7), 0.8 + 2.5 * (j / 7) * e) for j in range(8)]
            return ribbon_pts(path, [2.5 * e * math.sin(math.pi * j / 7) + 0.001 for j in range(8)])
        sq.add(tmr, fn, m_g)
    for i in range(50):
        p0 = V(rnd.uniform(-40, 40), rnd.uniform(30, 150), 0.5); sz = rnd.uniform(0.6, 2.4)
        t0 = 6 + (p0.y - 30) / 7.0 + rnd.uniform(0, 3)
        v = V(rnd.uniform(-4, 4), rnd.uniform(28, 48), rnd.uniform(8, 18))
        tm = t_ico(1, 0, seed=300 + i, jit=0.35, stretch=(1, 0.8, 0.6)); ax = rnd_dir(rnd, 3.2)

        def fn(f, p0=p0, sz=sz, t0=t0, v=v, tm=tm, ax=ax):
            t = max(0.0, (f - t0) / FPS)
            p = p0 + v * t + V(0, 0, -9.8 * 0.5 * t * t)
            if p.z < sz * 0.4:
                p.z = sz * 0.4
            vis = (1.0 if f >= t0 else 0.001) * (1 - ss(win(f, 52, 60)))
            return xf(tm[0], p, Quaternion(ax, 8 * t), sz * vis + 0.001)
        sq.add(tm, fn, m_d)
    tq = t_quads(1)
    for i in range(40):
        p0 = V(rnd.uniform(-50, 50), rnd.uniform(10, 140), rnd.uniform(0.5, 8)); t0 = 4 + max(0.0, p0.y - 10) / 7.0
        v = V(rnd.uniform(-6, 6), rnd.uniform(30, 55), rnd.uniform(6, 16)); ax = rnd_dir(rnd, 3.2); spin = rnd.uniform(8, 16)

        def fn(f, p0=p0, t0=t0, v=v, ax=ax, spin=spin):
            t = max(0.0, (f - t0) / FPS)
            p = p0 + v * t + V(0, 0, -3.0 * t * t)
            q = Quaternion(ax, spin * t)
            vis = (1.0 if f >= t0 else 0.001) * (1 - ss(win(f, 50, 60)))
            return quad_pts(p, q @ V(1, 0, 0), q @ V(0, 1, 0), 1.6 * vis + 0.001, 0.8 * vis + 0.001)
        sq.add(tq, fn, m_l)
    return sq.build(col)


# ====================================================================== sahne anlatimlari (kaynagi olmayan teknikler)
STORIES = {
    "hane_flight": "# Hane (Bocek Kanatlari ile Ucus) - sahne anlatimi\n\nKaynak: Storm 4'te Chomei hep havada; animede Fu kanatlariyla "
                   "havalanir (Fu_Flying). Chomei alti kanadini once yukari kaldirir, sonra hepsini birden asagi vurur: kanat uclari asagi "
                   "dogru yesil isikli yaylar cizer, altindaki yerde ruzgar disa dogru halka halinde kosar, toprak ve cimen parcalari "
                   "havalanir. Bu itisle govde birden yukselir ve kanatlar hizli, kisa vuruslarla havada tutar.\n",
    "mushi_swarm": "# Mushi Dama (Bocek Surusu) - sahne anlatimi\n\nChomei basini geri atip karnini sikar ve agzini acar; agzindan "
                   "patlar gibi bir bocek bulutu cikar: her biri kendi kanatlariyla vizildayan kucuk koyu yesil bocekler. Ilk bulut "
                   "dagilinca bocekler tek tek hedeflerine yonelir, ulasan her bocek bir anda iki kucuk cene ile isirip hedefin "
                   "chakrasindan parlak yesil bir parca koparir ve sahibine tasir.\n",
    "rinpun_kosen": "# Rinpun Kosen (Pul Tozu Isin Sisi) - sahne anlatimi\n\nKaynak Rinpungakure'nin (Fu'nun pul tozu) alana yayilmis "
                    "hali. Chomei yukselir ve alti kanadini sonuna kadar acip hizla cirpar; kanatlardan dokulen parlak pul tozu hedef "
                    "alanin ustune yagar ve yerden bir agac boyu yukseklige kadar asili, yavasca donen bir parilti sisi olur. Sisin "
                    "icinde arka arkaya alti kez, her seferinde baska bir yerde, toz bir anda parlayip goz alan bir isik patlamasi yapar. "
                    "Sonunda toz yere coker ve soner.\n",
    "mushi_arashi": "# Mushi Arashi (Bocek Firtinasi) - sahne anlatimi\n\nChomei basini kaldirir, karni ritimle sisip iner; her "
                    "nefeste agzindan bir bocek dalgasi halka gibi acilarak firlar - bes dalga, bes ayri yone. Her dalga kendi icinde "
                    "donen, uzun bir sarmal bulut olur ve ayri bir hedefi kovalar; bulutun basi yogun, kuyrugu seyrektir.\n",
    "mushikui": "# Mushikui (Bocek Isirigi) - sahne anlatimi\n\nRefteki Mushikui gorseli Chomei'ye ait degil (Naruto); bu yuzden "
                "kendi sahnem: Chomei kanatlarini geriye atip govdesini one firlatir, on pencelerini acar. Agzinin iki yaninda iki dev "
                "yesil chakra cene hayaleti (bocek mandibulasi) acilir ve hedefe kapanir; kapanma aninda kirik isik cizgileri sacilir, "
                "isirilan yerden kan damlalari dokulur, penceler hedefi kavrar.\n",
    "gekito_yokaku": "# Gekito Yokaku (Parlayan Boynuz Hucumu) - sahne anlatimi\n\nChomei basini egip boynuzunu one dogrultur; "
                     "boynuzun dibinden ucuna sari-yesil isik cizgileri akar, havadaki zerreler boynuz ucuna toplanir ve uc nabiz "
                     "gibi parlar. Kanatlar geriye yatar, govde dumduz bir cizgide one atilir: arkasinda boynuz yuksekliginde paralel "
                     "hiz cizgileri birakir. Boynuz hedefi deldiginde uc noktadan disa kirik isik cizgileri ve kivilcimlar sacilir.\n",
    "chakra_kyushu": "# Chakra Kyushu (Chakra Emme) - sahne anlatimi\n\nChomei kanatlarini ve alti bacagini sonuna kadar acip havada "
                     "asili durur, cenesi acik. Cevresindeki dusmanlardan (onunde ve asagisinda) kucuk mavi-beyaz isik zerreleri kopar "
                     "ve kivrilan yollarla gogsune akar; gogsunun cevresinde ince isik halkalari zerreler ulastikca nabiz atar, karni "
                     "her dalgada hafifce sisirir.\n",
    "hane_arashi": "# Hane Arashi (Kanat Firtinasi) - sahne anlatimi\n\nChomei alti kanadini birden geriye, sonuna kadar kaldirir ve bir "
                   "an bekler; sonra hepsini tek ve dev bir vurusla one carpar. Kanatlarin cevresinden one dogru uzun ruzgar cizgileri "
                   "kosar, yerde toz cizgileri ilerler; onundeki toprak, kaya ve yapraklar sirayla - yakindan uzaga - yerden koparak "
                   "one ve yukari savrulur. Koridordaki her sey geriye itilir.\n",
}


# ====================================================================== disa aktarma + bilgi
def build(only=None):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for d in (FXDIR, TMP, os.path.join(TMP, "tex")):
        os.makedirs(d, exist_ok=True)
    for sk, txt in STORIES.items():
        with open(os.path.join(FXDIR, "chomei_%s_story.md" % sk), "w", encoding="utf8") as fh:
            fh.write(txt)
    sc = bpy.context.scene; sc.render.fps = FPS
    col = bpy.data.collections.new("fx"); sc.collection.children.link(col)
    info_path = os.path.join(FXDIR, "chomei_fx.json")
    allinfo = json.load(open(info_path, encoding="utf8")) if os.path.exists(info_path) else {}
    for name, (fn, info) in FX.items():
        if only and name not in only.split(","):
            continue
        ob = fn(col)
        p = os.path.join(FXDIR, "chomei_%s.glb" % name)
        SF.export_obj(ob, p)
        nv = len(ob.data.vertices); nt = sum(len(pp.vertices) - 2 for pp in ob.data.polygons)
        nk = len(ob.data.shape_keys.key_blocks) - 1
        d = dict(info); d.update({"glb": "fx/chomei_%s.glb" % name, "frames": ob["fx_frames"], "sec": round(ob["fx_frames"] / FPS, 3),
                                  "verts": nv, "tris": nt, "morph_keys": nk, "materials": [m.name for m in ob.data.materials],
                                  "size_unit": "Chomei model metresi (bas tepesi %.2f m); oyunda fx_k = s*D/%.2f" % (HEAD_TOP, HEAD_TOP),
                                  "glb_mb": round(os.path.getsize(p) / 1e6, 2), "cast_shadow": False,
                                  "rim_color": ([[round(float(c), 3) for c in m["rim_color"]] for m in ob.data.materials if "rim_color" in m][:1] or [None])[0]})
        allinfo[name] = d
        print("FX_OK", name, nv, nt, nk, d["glb_mb"])
    with open(info_path, "w", encoding="utf8") as fh:
        json.dump(allinfo, fh, indent=1, ensure_ascii=False)


# ====================================================================== goruntu
# (aksiyon, efekt basi karesi [aksiyon icinde], yer, efekt kareleri, kamera)
SHOW = {
    "bijudama_charge": ("bijudama", 0, "mouth", (10, 30, 50, 66, 76), "q34"),
    "bijudama_shot": ("bijudama", 95, ("mouth_fly", 30), (0, 6, 12), "q34"),
    "bijudama_blast": (None, 0, ("target", 150), (2, 8, 16, 30, 50, 80), "far"),
    "hane_flight": ("sk_hane_flight", 8, ("ground", 0), (2, 6, 12, 20, 30), "wide_low"),
    "rinpun": ("sk_rinpun", 12, ("ground", 0), (4, 10, 16, 18, 30, 50), "wide"),
    "rinpun_kosen": ("sk_rinpun_kosen", 20, ("target", 120), (4, 16, 34, 50, 90), "far_high"),
    "mushi_bug": (None, 0, ("bug", 0), (0, 2, 4), "bug"),
    "mushi_swarm_spew": ("sk_mushi_swarm", 12, "mouth", (2, 8, 14, 22), "q34"),
    "mushi_bite": (None, 0, ("bite", 0), (2, 5, 9, 15), "bite"),
    "mushi_arashi_swarm": (None, 0, ("swarm", 0), (0, 10, 20), "swarm"),
    "mushi_arashi_spew": ("sk_mushi_arashi", 18, "mouth", (2, 8, 14, 26, 36), "q34"),
    "mushikui": ("sk_mushikui", 6, "mouth", (3, 7, 10, 12, 20), "q34_near"),
    "gekito_horn": ("sk_gekito_yokaku", 0, "horn", (4, 14, 22, 30), "horn"),
    "gekito_pierce": ("sk_gekito_yokaku", 22, ("ground", 0), (4, 10, 13, 18, 24), "wide"),
    "kokun": ("sk_kokun", 0, ("ground", 0), (6, 16, 24, 40, 77, 84), "wide_low"),
    "chakra_kyushu": ("sk_chakra_kyushu", 14, "chest", (6, 16, 28, 44), "wide"),
    "hane_arashi": ("sk_hane_arashi", 20, ("ground", 0), (4, 12, 22, 34, 48), "wide"),
}


def render(only=None):
    bpy.ops.wm.open_mainfile(filepath=BLEND)
    sys.argv = [sys.argv[0]]
    import chomei as C
    import shukaku as S
    arm = bpy.data.objects["Chomei_rig"]
    for t in arm.animation_data.nla_tracks:
        t.mute = True
    C.toonify()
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
        objs[name].visible_shadow = False
    fxm = set(m for o in objs.values() for m in o.data.materials)
    for m in fxm:        # opak, isiksiz malzemeler: 2 ton toon isik
        if m.blend_method == 'BLEND' or not m.use_nodes:
            continue
        b = m.node_tree.nodes.get("Principled BSDF")
        if b is None or b.inputs["Emission Strength"].default_value > 0.5:
            continue
        nt = m.node_tree; N = nt.nodes; L = nt.links
        src = [l.from_socket for l in nt.links if l.to_socket == b.inputs["Base Color"]]
        if not src:
            continue
        src = src[0]
        dif = N.new("ShaderNodeBsdfDiffuse"); s2r = N.new("ShaderNodeShaderToRGB"); L.new(dif.outputs[0], s2r.inputs[0])
        ramp = N.new("ShaderNodeValToRGB"); ramp.color_ramp.interpolation = 'CONSTANT'
        ramp.color_ramp.elements[0].color = (0.62, 0.62, 0.66, 1); ramp.color_ramp.elements[1].position = 0.2
        L.new(s2r.outputs[0], ramp.inputs[0])
        mx = N.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1
        L.new(src, mx.inputs[6]); L.new(ramp.outputs[0], mx.inputs[7])
        em = N.new("ShaderNodeEmission"); L.new(mx.outputs[2], em.inputs[0]); L.new(em.outputs[0], N["Material Output"].inputs[0])
    camp = {"q34": ((-120, 150, 60), (0, 40, 32)), "q34_near": ((-60, 70, 44), (0, 18, 32)), "wide": ((-220, 120, 100), (0, 70, 20)),
            "wide_low": ((-190, 80, 50), (0, 0, 30)), "horn": ((-40, 40, 66), (0, 6, 54)), "bug": ((-6, 6, 22), (0, 0, 20)),
            "bite": ((-6, -6, 3), (0, 0, 1)), "swarm": ((-34, 0, 24), (0, -7, 20))}
    model_objs = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith("Chomei")]
    for name, ob in objs.items():
        act, f0, where, frames, cam = SHOW[name]
        ob.hide_render = False
        solo = cam in ("bug", "bite", "swarm")
        for o in model_objs:
            o.hide_render = solo
        for fe in frames:
            if act:
                n_act = int(bpy.data.actions[act].frame_range[1])
                C.set_action(arm, act, min(f0 + fe, n_act))
            else:
                C.set_action(arm, "idle", 0)
            pose = {pb.name: (pb.rotation_quaternion.copy(), pb.location.copy(), pb.scale.copy()) for pb in arm.pose.bones}
            arm.animation_data.action = None
            for pb in arm.pose.bones:
                q_, l_, s_ = pose[pb.name]; pb.rotation_quaternion = q_; pb.location = l_; pb.scale = s_
            sc.frame_set(fe)
            mw = arm.matrix_world
            mouth = mw @ arm.pose.bones["mouth"].tail
            chest = mw @ arm.pose.bones["chest"].head
            horn = mw @ arm.pose.bones["horn_tip"].head
            ob.rotation_mode = 'QUATERNION'; ob.rotation_quaternion = Quaternion()
            if where == "mouth":
                ob.location = mouth
            elif where == "chest":
                ob.location = chest
            elif where == "horn":
                ob.location = horn
                ob.rotation_quaternion = (mw.to_quaternion() @ arm.pose.bones["horn_tip"].matrix.to_quaternion()) @ \
                    arm.data.bones["horn_tip"].matrix_local.to_quaternion().inverted()
            elif where[0] == "mouth_fly":
                ob.location = mouth + V(0, 1, -0.2).normalized() * (where[1] + 120.0 * fe / FPS)
            elif where[0] in ("bug", "swarm"):
                ob.location = V(0, 0, 20)
            elif where[0] == "bite":
                ob.location = V(0, 0, 0)
            else:
                ob.location = V(0, where[1], 0)
            bpy.context.view_layer.update()
            cl, ct = camp.get(cam, ((0, 0, 0), (0, 0, 0)))
            if cam == "horn":
                cl, ct = tuple(horn + V(-30, 26, 6)), tuple(horn + V(0, 0, -6))
            if cam in ("far", "far_high"):
                ty = where[1]
                cl, ct = ((-120, ty - 110, 60), (0, ty, 14)) if cam == "far" else ((-140, ty - 130, 130), (0, ty, 0))
            G.shoot(sc, co, os.path.join(TMP, "render", "%s_%03d.png" % (name, fe)), cl, ct, 30)
        ob.hide_render = True
    print("FX_RENDER_OK")


def compose():
    from PIL import Image, ImageDraw
    os.makedirs(SHOTS, exist_ok=True)
    info = json.load(open(os.path.join(FXDIR, "chomei_fx.json"), encoding="utf8"))
    REF = {"bijudama": ["Chōmei's_Bijūdama.png", "vid/hi/s4_55.5.png"], "rinpun": ["Rinpungakure_no_Jutsu1.png"],
           "kokun": ["Fū's_Cocoon.png"], "hane_flight": ["Fū_Flying.png"], "rinpun_kosen": ["Rinpungakure_no_Jutsu1.png"]}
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
        story = os.path.join(FXDIR, "chomei_%s_story.md" % sk)
        rows = [[(os.path.join(TMP_R, "%s_%03d.png" % (nm, f)), "%s kare %d" % (nm, f)) for f in SHOW[nm][3]] for nm in parts]
        W, H = 400, 300
        cols = max([len(r) for r in rows] + [max(1, len(refs)) + (1 if os.path.exists(story) else 0)])
        sh = Image.new("RGB", (W * cols, (H + 22) * (len(rows) + 1)), (16, 16, 16)); d_ = ImageDraw.Draw(sh)
        for i, p in enumerate(refs[:cols]):
            d_.text((i * W + 4, 4), "KAYNAK: " + os.path.basename(p).encode("ascii", "replace").decode(), fill=(255, 255, 0)); sh.paste(fit(p, W, H), (i * W, 22))
        if os.path.exists(story):
            txt = open(story, encoding="utf8").read()
            lines = []
            for para in txt.replace("# ", "").split("\n"):
                while len(para) > 60:
                    cut = para.rfind(" ", 0, 60); lines.append(para[:cut]); para = para[cut + 1:]
                lines.append(para)
            x0 = len(refs) * W
            d_.text((x0 + 6, 6), ("KAYNAK YOK - kendi sahne anlatimi:\n" if not refs else "sahne anlatimi:\n") + "\n".join(lines[:22]), fill=(255, 255, 0))
        for r_, row in enumerate(rows):
            for i, (p, lab) in enumerate(row):
                x = i * W; y = (r_ + 1) * (H + 22)
                d_.text((x + 4, y + 4), "MODEL: " + lab, fill=(255, 255, 255))
                if os.path.exists(p):
                    sh.paste(fit(p, W, H), (x, y + 22))
        out = os.path.join(SHOTS, "chomei_teknik_%s.png" % sk)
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
