"""Gyuki (Hachibi) teknik efektleri - her teknik kendi Blender agi + kendi boyali dokusu (hazir / ortak efekt yok).

Yalniz tesisat (sekil anahtari sirali agi 'Seq', ag sablonlari, glb cikisi) son_goku_fx'ten alinir; her efektin sekli, hareketi ve
dokusu burada Gyuki icin sifirdan uretilir.
MUREKKEP KURALI (kaynak refs/bijuu/gyuki/tech/Ink_Creation.png, Ink_Clone_Technique.png): murekkep su / camur / balcik degildir:
koyu kombur-siyah, kalin, yapiskan akan sivi; govdesi opak, ustunde soguk mavi-mor parlak serit + beyaz damla parlamasi (cel);
bulut olunca gri duman DEGIL, yuvarlanan koyu murekkep yumrulari, kenarindan damlar ve yere birikir.
Raiton (Gyuki doga turu) yalniz boynuz darbesinde: sari-beyaz zikzak.
Bijudama: koyu mor-siyah cekirdek (malzeme adi *_core), cevresinde siyah + soluk lila chakra taneleri.

Calistir:  blender -b --python plan/blender/assets/gyuki_fx.py -- build [ad,ad]
           blender -b --python plan/blender/assets/gyuki_fx.py -- render [ad,ad]
           python plan/blender/assets/gyuki_fx.py compose
Eksen: Blender Z yukari, +Y ileri. Birim metre. 30 fps. Olcek: bas tepesi 46.6 m (gyuki_info.json), agiz ~ (0, 12.2, 37.2).
Seffaf efektler golge DUSURMEZ (json 'cast_shadow': false; oyunda GeometryInstance cast_shadow off).
"""
import math, os, sys, random, json

ROOT_DIR = r"D:\Naruto 3D Game"
FXDIR = os.path.join(ROOT_DIR, "_tmp", "assets", "glb", "gyuki", "fx")
TMP = os.path.join(ROOT_DIR, "_tmp", "gyuki", "fx")
REFS = os.path.join(ROOT_DIR, "refs", "bijuu", "gyuki", "tech")
SHOTS = os.path.join(ROOT_DIR, "Ekran görüntüleri", "2026-12-17", "gyuki")
BLEND = os.path.join(ROOT_DIR, "_tmp", "assets", "glb", "gyuki", "gyuki.blend")
FPS = 30
GR = 24.0
HEAD_TOP = 46.6

try:
    import bpy, bmesh
    from mathutils import Vector, Matrix, Quaternion
    HAVE_BPY = True
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import gedo_mazo as G
    import son_goku_fx as P          # yalniz tesisat: Seq, sablonlar, cikis
    P.TMP = TMP
except ImportError:
    HAVE_BPY = False

if HAVE_BPY:
    V, ss, win = P.V, P.ss, P.win
    Seq, t_ico, t_grid, t_sphere, t_tube, tube_pts, t_disk, disk_pts = P.Seq, P.t_ico, P.t_grid, P.t_sphere, P.t_tube, P.tube_pts, P.t_disk, P.disk_pts
    xf, ribbon_pts, ribbon_topo, hidden, align_q, rnd_dir, HIDE = P.xf, P.ribbon_pts, P.ribbon_topo, P.hidden, P.align_q, P.rnd_dir, P.HIDE
    grid, out_img, _noise2, _voronoi2, lin = P.grid, P.out_img, P._noise2, P._voronoi2, P.lin
else:
    def ss(t):
        t = max(0.0, min(1.0, t))
        return t * t * (3 - 2 * t)

INK = (0.035, 0.03, 0.05)
INK_SHEEN = (0.26, 0.30, 0.48)
INK_GLINT = (0.86, 0.88, 0.96)


# ====================================================================== Gyuki dokulari (numpy)
def tex_ink(name, seed=1, T=512, sheen=0.35, glints=0.012, alpha_edge=False):
    """kalin murekkep: neredeyse siyah govde, akis yonunde (v) uzayan soguk mavi-mor parlak seritler, kucuk beyaz damla parlamalari"""
    import numpy as np
    x, y = grid(T)
    w = _noise2(x, y, 4, seed) * 0.6 + _noise2(x, y, 9, seed + 3) * 0.4
    band = np.abs(np.sin((x * 3 + w * 1.6) * math.pi))
    sh = np.clip((band - (1 - sheen)) / sheen, 0, 1) ** 1.5
    col = np.array(INK)[None, None, :] * (0.9 + 0.2 * w[..., None])
    col = col + (np.array(INK_SHEEN) - np.array(INK))[None, None, :] * np.where(sh > 0.45, 1.0, np.where(sh > 0.15, 0.45, 0.0))[..., None]
    g = _noise2(x, y, 48, seed + 9)
    gl = g > (1 - glints)
    col = np.where(gl[..., None], np.array(INK_GLINT), col)
    a = None
    if alpha_edge:
        e = np.minimum(np.minimum(x, 1 - x), np.minimum(y, 1 - y))
        a = np.clip((e - 0.03 - 0.10 * _noise2(x, y, 10, seed + 5)) / 0.08, 0, 1)
    return out_img(name, col, a)


def tex_ink_splat(name, seed=2, T=512):
    """yere yayilan murekkep birikintisi: dairesel UV (merkez 0.5,0.5), kenarda dalgali tirtik, ic parlak halka, birkac damla adacigi"""
    import numpy as np
    x, y = grid(T)
    dx, dy = x - 0.5, y - 0.5
    r = np.hypot(dx, dy) * 2
    a_ = np.arctan2(dy, dx)
    edge = 0.86 + 0.07 * np.sin(a_ * 7 + seed) + 0.05 * np.sin(a_ * 17 + seed * 2) + 0.05 * (_noise2(x, y, 12, seed) - 0.5)
    al = np.clip((edge - r) / 0.03, 0, 1)
    for k in range(9):
        rnd = random.Random(seed * 31 + k)
        cx, cy, rr = rnd.uniform(0.1, 0.9), rnd.uniform(0.1, 0.9), rnd.uniform(0.015, 0.035)
        al = np.maximum(al, np.clip((rr - np.hypot(x - cx, y - cy)) / 0.005, 0, 1))
    col = np.zeros((T, T, 3)) + np.array(INK)
    ring = np.exp(-((r - edge * 0.55) / 0.06) ** 2) * (0.5 + 0.5 * np.sin(a_ * 3 + seed))
    col = col + (np.array(INK_SHEEN) - np.array(INK)) * np.where(ring > 0.45, 1.0, np.where(ring > 0.2, 0.4, 0.0))[..., None]
    rim = np.clip(1 - np.abs(r - edge + 0.035) / 0.012, 0, 1)
    col = col + 0.12 * rim[..., None]
    gl = _noise2(x, y, 40, seed + 4) > 0.985
    col = np.where((gl & (al > 0.5))[..., None], np.array(INK_GLINT), col)
    return out_img(name, col, al)


def tex_glyph(name, seed=3, T=512, rows=6):
    """fuin murekkep yazisi seridi: siyah kalin firca vuruslari (kanji benzeri, kendi rastgele vuruslarimiz), saydam zemin, kenar kalin"""
    import numpy as np
    x, y = grid(T)
    a = np.zeros((T, T))
    rnd = random.Random(seed)
    cell = 1.0 / rows
    for i in range(rows):
        cx0 = (i + 0.5) * cell
        for s in range(rnd.randint(4, 7)):
            # tek firca vurusu: kisa egri cizgi, kalinligi bastan sona incelir
            px = cx0 + rnd.uniform(-0.32, 0.32) * cell; py = 0.5 + rnd.uniform(-0.28, 0.28)
            ang = rnd.choice((0.0, math.pi / 2, rnd.uniform(0, math.pi)))
            ln = rnd.uniform(0.25, 0.6) * cell * (3.0 if abs(math.sin(ang)) > 0.7 else 1.0)
            th = rnd.uniform(0.012, 0.022)
            for k in range(14):
                u = k / 13
                qx = px + math.cos(ang) * ln * (u - 0.5); qy = py + math.sin(ang) * ln * (u - 0.5) * 1.0 + 0.02 * math.sin(u * 3)
                d = np.hypot(x - qx, (y - qy) * 1.0)
                a = np.maximum(a, np.clip((th * (1.15 - 0.6 * u) - d) / 0.004, 0, 1))
    band = (np.abs(y - 0.5) > 0.40) & (np.abs(y - 0.5) < 0.46)
    a = np.maximum(a, band.astype(float))
    col = np.zeros((T, T, 3)) + np.array(INK)
    return out_img(name, col, a)


def tex_core_swirl(name, seed=5, T=256):
    """bijudama cekirdegi: mor-siyah girdap kollari, ic koyu, kollarin kenarinda soluk lila"""
    import numpy as np
    x, y = grid(T)
    a_ = x * 2 * math.pi; v = y
    sw = np.sin(a_ * 3 + v * 9 + _noise2(x, y, 6, seed) * 3)
    base = np.array((0.05, 0.015, 0.08))
    mid = np.array((0.24, 0.07, 0.34))
    hi = np.array((0.62, 0.48, 0.82))
    col = np.where((sw > 0.55)[..., None], mid, base)
    col = np.where((np.abs(sw - 0.55) < 0.07)[..., None], hi, col)
    return out_img(name, col)


def tex_flat(name, c, c2=None, seed=7, T=128, split=0.55):
    """2 tonlu duz cel dokusu (tanecik / parca icin)"""
    import numpy as np
    x, y = grid(T)
    n = _noise2(x, y, 5, seed)
    col = np.where((n > split)[..., None], np.array(c2 if c2 else c), np.array(c))
    return out_img(name, col)


def tex_raiton(name, seed=11, T=256):
    """boynuz darbesi yildirimi: sari-beyaz cekirdek cizgi, kenari limon sarisi, saydam"""
    import numpy as np
    x, y = grid(T)
    d = np.abs(y - 0.5 - 0.06 * (_noise2(x, y, 10, seed) - 0.5))
    core = np.clip(1 - d / 0.06, 0, 1)
    halo = np.clip(1 - d / 0.22, 0, 1) ** 2
    col = np.array((1.0, 0.93, 0.45))[None, None, :] * (1 - core[..., None]) + np.array((1.0, 1.0, 0.92))[None, None, :] * core[..., None]
    return out_img(name, col, np.maximum(core, halo * 0.6))


def tex_crack_rock(name, seed=13, T=512):
    """carpma yarigi: koyu toprak plakalari, yariklarin dibi murekkep karasi (lav / kizgin DEGIL)"""
    import numpy as np
    x, y = grid(T)
    F1, F2 = _voronoi2(x, y, 7, seed)
    seam = np.clip(1 - (F2 - F1) / 0.07, 0, 1)
    col = np.where((_noise2(x, y, 6, seed) > 0.5)[..., None], np.array((0.33, 0.27, 0.22)), np.array((0.27, 0.22, 0.18)))
    col = np.where((seam > 0.5)[..., None], np.array((0.05, 0.04, 0.05)), col)
    col = np.where(((seam > 0.25) & (seam <= 0.5))[..., None], np.array((0.17, 0.13, 0.11)), col)
    r = np.hypot(x - 0.5, y - 0.5) * 2
    a = np.clip((0.95 - r - 0.1 * _noise2(x, y, 9, seed + 1)) / 0.06, 0, 1)
    return out_img(name, col, a)


def mat(name, tex, emit=0.0, alpha=False, rough=0.9):
    m = P.mat(name, tex, emit=emit, alpha=alpha, rough=rough)
    if alpha:
        try:
            m.shadow_method = 'NONE'
        except Exception:
            pass
    m["cast_shadow"] = False if alpha else True
    return m


def mat_core(name, tex, rim=(0.70, 0.52, 0.95)):
    m = P.mat_rim(name, tex, rim=rim, emit=1.1, rim_strength=2.6)
    return m


# ====================================================================== sablon yardimcilari
FX = {}


def fx(name, **info):
    def deco(fn):
        FX[name] = (fn, info)
        return fn
    return deco


def blob(tm, c, s, q=None):
    return xf(tm[0], c, q, s)


def drop_arc(tm, p0, v0, t0, sz, f, life=30, floor=0.0, flat=(1.9, 0.22)):
    """kalin murekkep damlasi: yay cizer, hiz yonunde uzar; yere degince yassi leke olur ve life kare sonra incelip kaybolur"""
    t = (f - t0) / FPS
    if t < 0:
        return hidden(tm, p0)
    disc = v0.z * v0.z + 2 * GR * (p0.z - floor)
    tl = (v0.z + math.sqrt(max(disc, 0))) / GR
    if t < tl:
        p = p0 + v0 * t + V(0, 0, -0.5 * GR * t * t)
        vel = v0 + V(0, 0, -GR * t)
        k = 1 + 0.035 * vel.length
        return xf(tm[0], p, align_q(vel), (sz / math.sqrt(k), sz / math.sqrt(k), sz * k))
    p = p0 + v0 * tl + V(0, 0, -0.5 * GR * tl * tl); p.z = floor
    age = (t - tl) * FPS
    sp = 1 - (1 - min(1.0, age / 5)) ** 2
    lf = 1 - ss(win(age, life * 0.6, life)) if life else 1.0
    s = sz * lf + HIDE
    return xf(tm[0], p + V(0, 0, sz * flat[1] * 0.3), None, (s * (1 + (flat[0] - 1) * sp), s * (1 + (flat[0] - 1) * sp), s * (1 - (1 - flat[1]) * sp)))


def wob_sphere(tm, c, r, f, ph, amp=0.10, q=None):
    out = []
    for v in tm[0]:
        w = 1 + amp * math.sin(v.x * 2.7 + f * 0.31 + ph) * math.sin(v.y * 3.1 - f * 0.23) + amp * 0.6 * math.sin(v.z * 4.3 + f * 0.4 + ph)
        p = v * r * w
        out.append(c + (q @ p if q is not None else p))
    return out


# ====================================================================== BIJUDAMA
@fx("bijudama_charge", skill="bijudama", anchor="mouth (kemik basi)", start="bijudama aksiyonu kare 0", loop=False,
    notes="siyah + soluk lila chakra taneleri agiz onunde iki ters girdapla toplanir (2-58); mor-siyah girdap cekirdek (r 8.5 m) 8-60 buyur, 64-72 sikisir "
          "(r 3.2), 72-80 yutulur. Cevresinde murekkep gibi koyu chakra seritleri helezon cizer. Topun merkezi agiz kemiginden +Y 5.5 m, +Z 1.5 m")
def fx_bijudama_charge(col):
    n = 96
    sq = Seq("gyuki_bijudama_charge", n)
    rnd = random.Random(81)
    m_dk = mat("M_gybc_dark", tex_flat("gybc_dark", (0.05, 0.03, 0.07), (0.16, 0.10, 0.22), seed=3), emit=0.6)
    m_li = mat("M_gybc_lilac", tex_flat("gybc_lilac", (0.80, 0.70, 0.95), (0.95, 0.92, 1.0), seed=4), emit=1.6)
    m_c = mat_core("M_gybc_core", tex_core_swirl("gybc_core", seed=21))
    m_rb = mat("M_gybc_ribbon", tex_ink("gybc_ribbon", seed=8, T=256, sheen=0.5, glints=0.0, alpha_edge=True), emit=0.5, alpha=True)
    C0 = V(0, 5.5, 1.5)
    for i in range(52):
        sgn = 1 if i % 2 else -1
        r0 = rnd.uniform(12, 26); a0 = rnd.uniform(0, 2 * math.pi); el = rnd.uniform(-0.6, 0.8)
        t0 = rnd.uniform(2, 46); dur = rnd.uniform(12, 18); sz = rnd.uniform(0.7, 1.5)
        tm = t_ico(1.0, 1, seed=200 + i, jit=0.18)

        def fn(f, sgn=sgn, r0=r0, a0=a0, el=el, t0=t0, dur=dur, sz=sz, tm=tm):
            k = win(f, t0, t0 + dur)
            if f < t0 - 4 or k >= 1:
                return hidden(tm, C0)
            ap = win(f, t0 - 4, t0)
            r = r0 * (1 - k ** 1.4)
            a = a0 + sgn * 3.4 * k
            p = C0 + V(math.cos(a) * math.cos(el) * r, math.sin(a) * math.cos(el) * r * 0.7, math.sin(el) * r)
            return xf(tm[0], p, None, sz * ap * (1 - 0.6 * k) + HIDE)
        sq.add(tm, fn, m_li if i % 2 else m_dk)
    tm = t_sphere(1.0, 32, 16)

    def core(f):
        g = ss(win(f, 8, 60)) * 8.5 * (1 - 0.62 * ss(win(f, 64, 72))) * (1 - ss(win(f, 72, 80))) + HIDE
        back = 1 - ss(win(f, 72, 80))
        return wob_sphere(tm, C0 * back + V(0, -1.5, 0) * (1 - back), g, f, 0.0, amp=0.05, q=Quaternion(V(0.3, 0.2, 1).normalized(), f * 0.12))
    sq.add(tm, core, m_c)
    for i in range(10):
        a0 = rnd.uniform(0, 6.28); t0 = rnd.uniform(6, 44); r0 = rnd.uniform(16, 24); sgn = 1 if i % 2 else -1; el = rnd.uniform(-0.4, 0.6)
        tmr = ribbon_topo(14)

        def fn(f, a0=a0, t0=t0, r0=r0, sgn=sgn, el=el):
            k = win(f, t0, t0 + 20)
            path = []; ws = []
            for j in range(14):
                u = j / 13
                kk = max(0.0, min(1.0, k - 0.3 * u))
                r = r0 * (1 - kk) + 0.4
                a = a0 + sgn * (3.0 * kk + 1.2 * u)
                path.append(C0 + V(math.cos(a) * r, math.sin(a) * r * 0.6, math.sin(el) * r + 1.5 * math.sin(u * 5)))
                ws.append(0.9 * math.sin(math.pi * u) * math.sin(math.pi * k) + 0.001)
            return ribbon_pts(path, ws)
        sq.add(tmr, fn, m_rb)
    return sq.build(col)


@fx("bijudama_shot", skill="bijudama", anchor="mouth -> hedef", start="bijudama aksiyonu kare 95", loop=True,
    notes="ucan top dongusu: r 8.5 m mor-siyah girdap cekirdek, cevresinde 3 egik yorungede siyah / lila taneler, arkasinda helezon koyu chakra izi (36 m). "
          "Oneri hiz 110 m/s, carpma yaricapi 45 m. Yerel +Y = ucus yonu")
def fx_bijudama_shot(col):
    n = 20
    sq = Seq("gyuki_bijudama_shot", n, step=2)
    rnd = random.Random(83)
    m_c = mat_core("M_gybs_core", tex_core_swirl("gybs_core", seed=23))
    m_dk = mat("M_gybs_dark", tex_flat("gybs_dark", (0.05, 0.03, 0.07), (0.16, 0.10, 0.22), seed=5), emit=0.6)
    m_li = mat("M_gybs_lilac", tex_flat("gybs_lilac", (0.80, 0.70, 0.95), (0.95, 0.92, 1.0), seed=6), emit=1.6)
    m_tr = mat("M_gybs_trail", tex_ink("gybs_trail", seed=9, T=256, sheen=0.6, glints=0.0, alpha_edge=True), emit=0.5, alpha=True)
    tm = t_sphere(1.0, 32, 16)
    sq.add(tm, lambda f: wob_sphere(tm, V(0, 0, 0), 8.5, f * 3, 0.0, amp=0.04, q=Quaternion(V(0, 1, 0), 2 * math.pi * f / n)), m_c)
    for o_ in range(3):
        ax = Quaternion(V(0, 1, 0), o_ * 2.1) @ Quaternion(V(1, 0, 0), 0.5)
        for i in range(6):
            tmi = t_ico(1, 1, seed=300 + o_ * 10 + i, jit=0.15); ph0 = 2 * math.pi * i / 6; r = 10.5 + o_ * 0.8; sz = rnd.uniform(0.6, 1.2)

            def fn(f, ax=ax, ph0=ph0, r=r, sz=sz, tmi=tmi, o_=o_):
                a = ph0 + (2 * math.pi * f / n) * (1 if o_ % 2 else -1)
                return xf(tmi[0], ax @ V(math.cos(a) * r, 0, math.sin(a) * r), None, sz)
            sq.add(tmi, fn, m_li if (i + o_) % 2 else m_dk)
    for i in range(4):
        a0 = 2 * math.pi * i / 4; tmr = ribbon_topo(12)

        def fn(f, a0=a0):
            path = []; ws = []
            for j in range(12):
                u = j / 11
                a = a0 + 2 * math.pi * f / n + u * 2.6
                r = 6.0 * (1 - 0.5 * u)
                path.append(V(math.cos(a) * r, -u * 36 - 2, math.sin(a) * r))
                ws.append(2.0 * (1 - u) ** 0.8 + 0.05)
            return ribbon_pts(path, ws, up=V(0, 1, 0), cross=True)
        sq.add(tmr, fn, m_tr)
    return sq.build(col, loop=True)


@fx("bijudama_blast", skill="bijudama", anchor="carpma noktasi (yer)", start="top hedefe carptiginda", loop=False,
    notes="0-3 lila-beyaz kisa parlama (4 kollu yildiz), 2-22 kubbe: ic soluk lila, orta koyu mor, dis murekkep karasi yari saydam (R 45 m); "
          "22-44 kaynar, 44-70 coker. Yerde 110 m'ye acilan mor sok halkasi; 100 koyu toprak / kaya parcasi yay cizer; 26'dan sonra yari "
          "murekkep karasi yarikli krater. BEYAZ / GRI TOZ YOK. Hasar yaricapi oneri 44 m")
def fx_bijudama_blast(col):
    n = 90
    sq = Seq("gyuki_bijudama_blast", n)
    rnd = random.Random(85)
    m_in = mat("M_gybb_inner", tex_flat("gybb_inner", (0.84, 0.74, 0.98), (0.96, 0.92, 1.0), seed=8), emit=2.2)
    m_mid = mat("M_gybb_mid", tex_flat("gybb_mid", (0.30, 0.10, 0.42), (0.44, 0.18, 0.58), seed=9), emit=1.0)
    m_out = mat("M_gybb_out", tex_flat("gybb_out", (0.10, 0.04, 0.15), (0.18, 0.07, 0.26), seed=10), emit=0.5)
    m_fl = mat("M_gybb_flash", tex_raiton("gybb_flash", seed=12), emit=3.0, alpha=True)
    m_sh = mat("M_gybb_shock", tex_ink("gybb_shock", seed=14, T=256, sheen=0.7, glints=0.0, alpha_edge=True), emit=0.8, alpha=True)
    m_rk = mat("M_gybb_rock", tex_flat("gybb_rock", (0.20, 0.16, 0.14), (0.30, 0.24, 0.20), seed=15))
    m_cr = mat("M_gybb_crater", tex_crack_rock("gybb_crater", seed=16), alpha=True)
    R = 45.0
    grow = lambda f: 1 - (1 - win(f, 2, 22)) ** 2.4
    for k in range(4):
        tmr = ribbon_topo(9); a = k * math.pi / 2 + 0.4

        def fn(f, a=a, k=k):
            e = (1 - win(f, 0, 4)) if f <= 4 else 0.0
            Ln = (58 if k % 2 == 0 else 34)
            d = V(math.cos(a), 0, math.sin(a))
            path = [V(0, 0, 14) + d * (Ln * (j / 8 - 0.5) * 2) for j in range(9)]
            return ribbon_pts(path, [3.0 * e * (1 - abs(j / 4 - 1)) ** 2.5 + 0.001 for j in range(9)], up=V(0, 1, 0))
        sq.add(tmr, fn, m_fl)
    tiers = ((12, 0.30, (18, 24), m_in, 0.0, (30, 52)), (16, 0.62, (15, 20), m_mid, 0.05, (40, 66)), (22, 0.85, (13, 18), m_out, 0.12, (46, 74)))
    for ti, (cnt, rf, rr_, m, lag, fd_) in enumerate(tiers):
        for i in range(cnt):
            d = rnd_dir(rnd, 1.5, V(0, 0, 1)); d.z = abs(d.z) * 0.85 + 0.1; d.normalize()
            rr = rnd.uniform(*rr_); ph = rnd.uniform(0, 6.28)
            tm = t_ico(1, 3, seed=400 + ti * 50 + i, jit=0.03)

            def fn(f, d=d, rr=rr, ph=ph, tm=tm, rf=rf, lag=lag, fd_=fd_):
                g = grow(f - lag * 20)
                fd = 1 - ss(win(f, *fd_))
                s_ = rr * (0.12 + 0.88 * g) * (1 + 0.08 * math.sin(f * 0.3 + ph)) * fd + HIDE
                c = d * (R * rf * g) + V(0, 0, -8 * (1 - fd))
                return xf(tm[0], c, Quaternion(V(0, 0, 1), f * 0.012 + ph), s_)
            sq.add(tm, fn, m)
    tg = t_grid(48, 1)

    def ring(f):
        k = 1 - (1 - win(f, 3, 30)) ** 2
        e = (1 - ss(win(f, 22, 34))) * (1 if f >= 3 else 0)
        rr = 10 + 100 * k; w = 9.0 * e + 0.001
        out = []
        for j in range(2):
            for i in range(49):
                a = 2 * math.pi * i / 48; q = rr + (j - 0.5) * w
                out.append(V(math.cos(a) * q, math.sin(a) * q, 0.5 + 2.5 * j * e))
        return out
    sq.add(tg, ring, m_sh)
    for i in range(100):
        d = rnd_dir(rnd, 1.2, V(0, 0, 1)); sp = rnd.uniform(24, 64); sz = rnd.uniform(0.6, 2.6)
        tm = t_ico(1, 0, seed=600 + i, jit=0.35, stretch=(1, rnd.uniform(0.6, 1.3), rnd.uniform(0.5, 0.9)))
        ax = rnd_dir(rnd, 3.2); spin = rnd.uniform(4, 12); t0 = rnd.uniform(4, 10)

        def fn(f, d=d, sp=sp, sz=sz, tm=tm, ax=ax, spin=spin, t0=t0):
            t = max(0.0, (f - t0) / FPS)
            p = d * sp * t + V(0, 0, -0.5 * GR * t * t) + V(0, 0, 2)
            if p.z < sz * 0.5:
                p.z = sz * 0.5
            vis = 1.0 if f >= t0 else HIDE
            return xf(tm[0], p, Quaternion(ax, spin * t), sz * vis * (1 - ss(win(f, 76, 90))) + HIDE)
        sq.add(tm, fn, m_rk)
    td = t_disk(40, 8)

    def crater(f):
        k = ss(win(f, 26, 46))
        return disk_pts(V(0, 0, 0), 40, 8, lambda u, a: 38 * u * (0.3 + 0.7 * k) * (1 + 0.05 * math.sin(a * 7 + 1.3)) + 0.01,
                        lambda u, a: (0.2 + 1.6 * math.exp(-((u - 0.9) / 0.08) ** 2) * k) if k > 0.01 else -0.5)
    sq.add(td, crater, m_cr)
    return sq.build(col)


# ====================================================================== SUMI (Sumi Fuin: Murekkep Puskurtme)
@fx("sumi_jet", skill="sumi", anchor="mouth (kemik basi), yerel +Y bakis yonu", start="sk_sumi kare 14 (genel 'breath' kare 10)", loop=False,
    notes="agizdan kalin murekkep huzmesi: agizda r 2.2 m, 60 m ilerde r 5 m, yerdeki hedef noktasina (0, 60, -37 gore) egilerek iner; "
          "govde dalgalanir, uctan kalin damlalar kopar; 30 kare akar, 30-40 kuyrugu kopup duser. Agzin onunde kalin dudak taşmasi")
def fx_sumi_jet(col):
    n = 44
    sq = Seq("gyuki_sumi_jet", n)
    rnd = random.Random(91)
    m_ink = mat("M_gysj_ink", tex_ink("gysj_ink", seed=31), emit=0.15)
    NS, NR = 28, 14
    tm = t_tube(NR, NS - 1)
    END = V(0, 60, -36.0)

    def path_at(u, f):
        p = V(0, END.y * u, 4.0 * math.sin(math.pi * u) + END.z * u ** 1.7)
        p.x += 1.4 * math.sin(u * 7 - f * 0.6) * u
        p.z += 0.9 * math.sin(u * 9 - f * 0.7) * u
        return p

    def jet(f):
        head = ss(win(f, 0, 7))           # akisin onu
        tail = ss(win(f, 30, 40))         # kuyruk kopar
        pts = []; rad = []
        for j in range(NS):
            u = j / (NS - 1)
            uu = tail + (head - tail) * u
            pts.append(path_at(uu, f) + V(0, 0, -GR * 0.5 * ((f - 30) / FPS) ** 2 * uu if f > 30 else 0))
            r = (2.2 + 2.8 * uu) * (1 + 0.12 * math.sin(uu * 20 - f * 0.9)) * (0.4 + 0.6 * math.sin(math.pi * min(1, u * 1.1 + 0.05)))
            rad.append(r * (1 - 0.95 * ss(win(f, 38, 44))) + HIDE)
        return tube_pts(pts, rad, NR)
    sq.add(tm, jet, m_ink)
    tmL = t_ico(1, 2, seed=5, jit=0.08)
    sq.add(tmL, lambda f: xf(tmL[0], V(0, 1.0, -0.4), None, (2.6 * ss(win(f, 0, 4)) * (1 - ss(win(f, 32, 40))) + HIDE, 1.6, 1.4)), m_ink)
    for i in range(34):
        u0 = rnd.uniform(0.25, 1.0); t0 = rnd.uniform(4, 34); sz = rnd.uniform(0.7, 1.8)
        tmd = t_ico(1, 1, seed=50 + i, jit=0.2)
        dv = V(rnd.uniform(-8, 8), rnd.uniform(6, 22), rnd.uniform(-4, 8))

        def fn(f, u0=u0, t0=t0, sz=sz, tmd=tmd, dv=dv):
            p0 = path_at(u0, t0)
            return drop_arc(tmd, p0, dv, t0, sz, f, life=12, floor=-37.0)
        sq.add(tmd, fn, m_ink)
    return sq.build(col)


@fx("sumi_pool", skill="sumi", anchor="hedef yer noktasi", start="sk_sumi kare 20 (huzme yere degince), sumi_nami kare 40 icin de kullanilabilir", loop=False,
    notes="yere yayilan parlak siyah murekkep birikintisi: 0-20 r 0 -> 18 m acilir, 20-150 yerde durur (oyunda yavaslatma bolgesi), 150-180 incelip kaybolur; "
          "ustunde tek tuk kabarcik / damla adaciklari. Oneri yavaslatma yaricapi 16 m")
def fx_sumi_pool(col):
    n = 180
    sq = Seq("gyuki_sumi_pool", n, step=4)
    rnd = random.Random(93)
    m_p = mat("M_gysp_pool", tex_ink_splat("gysp_pool", seed=33), emit=0.1, alpha=True)
    m_b = mat("M_gysp_bead", tex_ink("gysp_bead", seed=34, T=128), emit=0.1)
    td = t_disk(36, 5)

    def pool(f):
        g = 1 - (1 - win(f, 0, 20)) ** 2.5
        fade = 1 - ss(win(f, 150, 180))
        return disk_pts(V(0, 0, 0), 36, 5, lambda u, a: 18.0 * u * g + 0.01, lambda u, a: (0.25 + 0.25 * (1 - u)) * fade - 0.3 * (1 - fade) + 0.05)
    sq.add(td, pool, m_p)
    for i in range(14):
        r = rnd.uniform(2, 14); a = rnd.uniform(0, 6.28); t0 = rnd.uniform(18, 120); sz = rnd.uniform(0.4, 1.0)
        tm = t_ico(1, 1, seed=70 + i, jit=0.05)

        def fn(f, r=r, a=a, t0=t0, sz=sz, tm=tm):
            k = win(f, t0, t0 + 16)
            if k <= 0 or k >= 1:
                return hidden(tm)
            s = sz * math.sin(math.pi * k) + HIDE
            return xf(tm[0], V(math.cos(a) * r, math.sin(a) * r, 0.4), None, (s, s, s * 0.6))
        sq.add(tm, fn, m_b)
    return sq.build(col)


# ====================================================================== TAKO BUNSHIN (murekkep bulutu ile kacis)
@fx("tako_bunshin_cloud", skill="tako_bunshin", anchor="kok (Gyuki'nin kok konumu)", start="sk_tako_bunshin kare 14", loop=False,
    notes="govdeden patlayan koyu murekkep yumrulari (gri duman DEGIL): 0-10 r 0 -> 30 m kubbe halinde dışa yuvarlanir, 10-60 yerinde kaynar (gorus "
          "kapatir), 60-96 yumrular cokup damlar ve yerde 34 m murekkep lekesi kalir. Kaynak Ink_Creation.png. Klonlar: oyun ayni modeli 2-3 kez "
          "bulutun icinde birakir (efekt klon modeli icermez)")
def fx_tako_bunshin_cloud(col):
    n = 110
    sq = Seq("gyuki_tako_bunshin_cloud", n)
    rnd = random.Random(95)
    m_ink = mat("M_gytb_ink", tex_ink("gytb_ink", seed=41, sheen=0.3), emit=0.1)
    m_ink2 = mat("M_gytb_ink2", tex_ink("gytb_ink2", seed=42, sheen=0.5, glints=0.02), emit=0.15)
    m_p = mat("M_gytb_pool", tex_ink_splat("gytb_pool", seed=43), emit=0.1, alpha=True)
    for i in range(46):
        d = rnd_dir(rnd, 1.7, V(0, 0, 1)); d.z = abs(d.z) * 0.8 + 0.08; d.normalize()
        R_ = rnd.uniform(14, 30); rr = rnd.uniform(6, 12); ph = rnd.uniform(0, 6.28); t0 = rnd.uniform(0, 5)
        tm = t_ico(1, 2, seed=900 + i, jit=0.10)

        def fn(f, d=d, R_=R_, rr=rr, ph=ph, t0=t0, tm=tm, i=i):
            g = 1 - (1 - win(f, t0, t0 + 10)) ** 2.2
            col_ = ss(win(f, 60 + (i % 7) * 3, 92 + (i % 5) * 3))
            c = d * R_ * g * (1 - 0.35 * col_) + V(0, 0, 18) * (1 - col_) * g
            c.z = max(c.z * (1 - col_), rr * 0.3 * (1 - col_))
            s = rr * (0.2 + 0.8 * g) * (1 + 0.1 * math.sin(f * 0.21 + ph)) * (1 - col_ * 0.9) + HIDE
            return wob_sphere(tm, c, s, f, ph, amp=0.09)
        sq.add(tm, fn, m_ink if i % 3 else m_ink2)
    for i in range(40):
        a = rnd.uniform(0, 6.28); el = rnd.uniform(0.3, 1.1); sp = rnd.uniform(20, 38)
        v0 = V(math.cos(a) * math.cos(el), math.sin(a) * math.cos(el), math.sin(el)) * sp
        tm = t_ico(1, 1, seed=990 + i, jit=0.2); t0 = rnd.uniform(1, 8); sz = rnd.uniform(1.0, 2.2)
        sq.add(tm, lambda f, tm=tm, v0=v0, t0=t0, sz=sz: drop_arc(tm, V(0, 0, 14), v0, t0, sz, f, life=60), m_ink2)
    td = t_disk(40, 5)
    sq.add(td, lambda f: disk_pts(V(0, 0, 0), 40, 5, lambda u, a: 34 * u * ss(win(f, 50, 90)) + 0.01,
                                  lambda u, a: 0.3 * (1 - ss(win(f, 100, 110))) + 0.05 if f >= 50 else -0.5), m_p)
    return sq.build(col)


# ====================================================================== SUMI NAMI (murekkep tsunamisi)
@fx("sumi_nami", skill="sumi_nami", anchor="kok, yerel +Y ileri", start="sk_sumi_nami kare 28", loop=False,
    notes="onde 22 m'de 70 m genis murekkep duvari kalkar (0-14, tepe 34 m, ust kenari one kivrilan ibik + kopan damlalar), 14-70 boyunca 22 -> 150 m "
          "ileri kosar (oneri hiz 70 m/s), 50-90 cokup yerde 150 m uzun, 80 m genis murekkep ortusu birakir (oyunda kor + yavas zemini 6 sn). "
          "Gyuki kollarini yere vurunca dogar")
def fx_sumi_nami(col):
    n = 110
    sq = Seq("gyuki_sumi_nami", n)
    rnd = random.Random(97)
    m_w = mat("M_gysn_wave", tex_ink("gysn_wave", seed=51, sheen=0.45, glints=0.02), emit=0.12)
    m_cr = mat("M_gysn_crest", tex_ink("gysn_crest", seed=52, sheen=0.7, glints=0.04, alpha_edge=True), emit=0.2, alpha=True)
    m_fl = mat("M_gysn_flood", tex_ink_splat("gysn_flood", seed=53), emit=0.05, alpha=True)
    NU, NV = 30, 12
    tm = t_grid(NU, NV)

    def front_y(f):
        return 22 + 128 * (1 - (1 - win(f, 6, 70)) ** 1.3)

    def wave(f):
        rise = 1 - (1 - win(f, 0, 14)) ** 2
        fall = ss(win(f, 50, 90))
        H = 34 * rise * (1 - fall) + 0.3
        y0 = front_y(f)
        out = []
        for j in range(NV + 1):
            v = j / NV                    # 0 = taban arka, 1 = ibik ucu
            for i in range(NU + 1):
                u = i / NU
                x = (u - 0.5) * 70 * (1 + 0.25 * win(f, 6, 70))
                prof = math.sin(math.pi * u) ** 0.4
                h = H * prof
                # kesit: arkadan egimli yukselis, tepede one kivrilan ibik
                ang = math.pi * 0.95 * v
                ry = -12 * (1 - v) + 10 * math.sin(ang) * (v > 0.6)
                z = h * math.sin(min(math.pi / 2, ang * 1.05)) + h * 0.25 * math.sin(max(0.0, ang - math.pi / 2)) * (v > 0.6)
                y = y0 + ry * (0.5 + 0.5 * prof) + 3 * math.sin(u * 9 + f * 0.25) * v
                out.append(V(x, y, max(0.0, z + 1.2 * math.sin(u * 13 - f * 0.4) * v)))
        return out
    sq.add(tm, wave, m_w)
    tmc = ribbon_topo(24)

    def crest(f):
        rise = 1 - (1 - win(f, 0, 14)) ** 2; fall = ss(win(f, 46, 80))
        H = 34 * rise * (1 - fall)
        y0 = front_y(f)
        path = []; ws = []
        for i in range(24):
            u = i / 23; x = (u - 0.5) * 66 * (1 + 0.25 * win(f, 6, 70))
            prof = math.sin(math.pi * u) ** 0.4
            path.append(V(x, y0 + 7 * prof, H * prof * 0.92 + 2 * math.sin(u * 11 + f * 0.5)))
            ws.append((3.5 + 1.5 * math.sin(u * 17 + f * 0.3)) * prof * rise * (1 - fall) + 0.01)
        return ribbon_pts(path, ws, up=V(0, 1, 0))
    sq.add(tmc, crest, m_cr)
    for i in range(70):
        u = rnd.uniform(0.08, 0.92); t0 = rnd.uniform(8, 60); sz = rnd.uniform(1.2, 2.8)
        tmd = t_ico(1, 1, seed=1100 + i, jit=0.2)
        v0 = V(rnd.uniform(-4, 4), rnd.uniform(26, 48), rnd.uniform(4, 16))

        def fn(f, u=u, t0=t0, sz=sz, tmd=tmd, v0=v0):
            prof = math.sin(math.pi * u) ** 0.4
            H = 34 * (1 - ss(win(t0, 46, 80))) * prof
            p0 = V((u - 0.5) * 70 * (1 + 0.25 * win(t0, 6, 70)), front_y(t0) + 6, H)
            return drop_arc(tmd, p0, v0, t0, sz, f, life=30)
        sq.add(tmd, fn, m_w)
    tg = t_grid(10, 16)

    def flood(f):
        k = win(f, 4, 70); fade = 1 - ss(win(f, 96, 110))
        y1 = front_y(f) - 6
        out = []
        for j in range(17):
            v = j / 16
            for i in range(11):
                u = i / 10
                w = 40 * (0.55 + 0.45 * v) * (1 + 0.06 * math.sin(v * 13 + u * 5))
                out.append(V((u - 0.5) * 2 * w * (0.4 + 0.6 * min(1, k * 3)), 8 + (y1 - 8) * v, (0.35 * fade - 0.4 * (1 - fade)) if f >= 4 else -0.5))
        return out
    sq.add(tg, flood, m_fl)
    return sq.build(col)


# ====================================================================== HACHI UDE RENGEKI (sekiz kol sirali carpma)
@fx("hachi_ude_crack", skill="hachi_ude", anchor="hedef yer noktasi (aksiyondaki (0,40,0) = bu efektin merkezi)", start="sk_hachi_ude kare 10", loop=False,
    notes="8 carpma, efekt kareleri 6,12,18,24,30,36,42,48 (= aksiyon 16..58): her biri 13 m halkada kendi yerinde 7 m yarik plaka + 12 toprak parcasi "
          "+ kisa murekkep sicramasi (kol murekkep chakrasi). Sonra yariklar 120. kareye kadar durur, 120-140 batar")
def fx_hachi_ude_crack(col):
    n = 140
    sq = Seq("gyuki_hachi_ude_crack", n)
    rnd = random.Random(99)
    m_cr = mat("M_gyhu_crack", tex_crack_rock("gyhu_crack", seed=61), alpha=True)
    m_rk = mat("M_gyhu_rock", tex_flat("gyhu_rock", (0.30, 0.24, 0.19), (0.42, 0.34, 0.27), seed=62))
    m_ink = mat("M_gyhu_ink", tex_ink("gyhu_ink", seed=63, T=128), emit=0.1)
    ANG = (-30, 30, -80, 80, -130, 130, -170, 170)
    for h, a in enumerate(ANG):
        fh = 6 + 6 * h
        c = V(13 * math.sin(math.radians(a)), 13 * math.cos(math.radians(a)), 0)
        td = t_disk(20, 4)
        sq.add(td, lambda f, c=c, fh=fh, h=h: disk_pts(c, 20, 4, lambda u, aa: 7.5 * u * (0.4 + 0.6 * ss(win(f, fh, fh + 3))) * (1 + 0.1 * math.sin(aa * 5 + h)) + 0.01,
                                                     lambda u, aa: (0.15 + 0.6 * u * (1 - u) * 4 * 0.4) * (1 - ss(win(f, 120, 140))) - 0.4 * ss(win(f, 120, 140)) if f >= fh else -0.6), m_cr)
        for k in range(12):
            d = rnd_dir(rnd, 1.0, V(0, 0, 1)); sp = rnd.uniform(14, 30); sz = rnd.uniform(0.5, 1.5)
            tm = t_ico(1, 0, seed=1300 + h * 20 + k, jit=0.35, stretch=(1, 0.8, 0.6)); ax = rnd_dir(rnd, 3.2)

            def fn(f, d=d, sp=sp, sz=sz, tm=tm, ax=ax, c=c, fh=fh):
                t = (f - fh) / FPS
                if t < 0:
                    return hidden(tm, c)
                p = c + d * sp * t + V(0, 0, -0.5 * GR * t * t + 1)
                if p.z < sz * 0.4:
                    p.z = sz * 0.4
                return xf(tm[0], p, Quaternion(ax, 8 * t), sz * (1 - ss(win(f, 110, 130))) + HIDE)
            sq.add(tm, fn, m_rk)
        for k in range(6):
            a2 = rnd.uniform(0, 6.28); v0 = V(math.cos(a2) * 10, math.sin(a2) * 10, rnd.uniform(10, 18))
            tm = t_ico(1, 1, seed=1500 + h * 10 + k, jit=0.2)
            sq.add(tm, lambda f, tm=tm, v0=v0, c=c, fh=fh: drop_arc(tm, c + V(0, 0, 2), v0, fh, 1.0, f, life=24), m_ink)
    return sq.build(col)


# ====================================================================== MANJIGATAME (murekkep muhru)
@fx("manjigatame_seal", skill="manjigatame", anchor="hedef (ayak noktasi); oyun hedefin boyuna olcekler: efekt 2 m'lik ninja icin, dev hedefte scale = boy/2",
    start="sk_manjigatame kare 16 (murekkep tukurugu hedefe varinca)", loop=False,
    notes="hedefin cevresinde 3 kat murekkep fuin yazisi seridi helezonla doner ve daralir (0-20 r 3.5 -> 1.1 m), 20-90 sarili kalir (3 sn: chakra kilidi), "
          "yerde 4.5 m murekkep muhur dairesi (kendi firca yazili halkasi); 90-104 serit kopar, yazi lekesi soner. Oyunda chakra emme + jutsu kilidi")
def fx_manjigatame_seal(col):
    n = 104
    sq = Seq("gyuki_manjigatame_seal", n)
    m_g = mat("M_gymg_glyph", tex_glyph("gymg_glyph", seed=71), alpha=True)
    m_c = mat("M_gymg_circle", tex_glyph("gymg_circle", seed=72, rows=10), alpha=True)
    m_ink = mat("M_gymg_ink", tex_ink("gymg_ink", seed=73, T=128), emit=0.1)
    for lv in range(3):
        tmr = ribbon_topo(40)

        def fn(f, lv=lv):
            k = 1 - (1 - win(f, lv * 3, 20 + lv * 3)) ** 2
            br = ss(win(f, 90, 104))
            r = 3.5 - 2.4 * k + 2.0 * br
            path = []; ws = []
            for i in range(40):
                u = i / 39
                a = u * 2 * math.pi * 1.1 + f * 0.05 * (1 if lv % 2 else -1) * (1.6 - k) + lv * 2.1
                z = 0.35 + 0.55 * lv + u * 0.45 + 0.08 * math.sin(f * 0.2 + u * 6)
                path.append(V(math.cos(a) * r, math.sin(a) * r, z))
                ws.append(0.22 * (1 - br) * min(1.0, (f - lv * 3) / 4.0 if f > lv * 3 else 0.0) + 0.001)
            return ribbon_pts(path, ws, cross=True)
        sq.add(tmr, fn, m_g)
    tc = ribbon_topo(48)

    def circle(f):
        k = ss(win(f, 2, 14)); br = ss(win(f, 92, 104))
        path = [V(math.cos(2 * math.pi * i / 47) * 4.5, math.sin(2 * math.pi * i / 47) * 4.5, 0.06) for i in range(48)]
        return ribbon_pts(path, [0.55 * k * (1 - br) + 0.001] * 48)
    sq.add(tc, circle, m_c)
    rnd = random.Random(101)
    for i in range(10):
        a = rnd.uniform(0, 6.28); v0 = V(math.cos(a) * 3, math.sin(a) * 3, rnd.uniform(3, 6)); t0 = 90 + rnd.uniform(0, 4)
        tm = t_ico(1, 1, seed=1700 + i, jit=0.2)
        sq.add(tm, lambda f, tm=tm, v0=v0, t0=t0: drop_arc(tm, V(0, 0, 1.0), v0, t0, 0.18, f, life=10), m_ink)
    return sq.build(col)


# ====================================================================== BIJU HACHIMAKI (sarip sikma)
@fx("hachimaki_crush", skill="hachimaki", anchor="hedef merkezi (aksiyonda (0,34,9))", start="sk_hachimaki kare 24", loop=False,
    notes="kollar sarinca hedefin cevresinde sikma dalgalari: efekt kareleri 6, 18, 30 (= aksiyon 30, 42, 54) her nabizda 12 m'den 3 m'ye cokup "
          "kapanan koyu mor chakra halkasi + sikisan murekkep damlalari disa fiskirir; son nabizdan sonra (36-48) murekkep lekesi yere duser")
def fx_hachimaki_crush(col):
    n = 50
    sq = Seq("gyuki_hachimaki_crush", n)
    rnd = random.Random(103)
    m_r = mat("M_gyhm_ring", tex_ink("gyhm_ring", seed=81, T=256, sheen=0.8, glints=0.0, alpha_edge=True), emit=0.9, alpha=True)
    m_ink = mat("M_gyhm_ink", tex_ink("gyhm_ink", seed=82, T=128), emit=0.1)
    for p_, fp in enumerate((6, 18, 30)):
        for tilt in (0.0, 1.0, 2.1):
            tg = t_grid(36, 1)
            q = Quaternion(V(math.cos(tilt), math.sin(tilt), 0), 0.9 + 0.2 * p_)

            def fn(f, fp=fp, q=q):
                k = win(f, fp - 4, fp + 2)
                e = math.sin(math.pi * k) if 0 < k < 1 else 0.0
                r = 12 - 9 * ss(k); w = 1.6 * e + 0.001
                out = []
                for j in range(2):
                    for i in range(37):
                        a = 2 * math.pi * i / 36
                        qq = r + (j - 0.5) * w
                        out.append(q @ V(math.cos(a) * qq, math.sin(a) * qq, 0))
                return out
            sq.add(tg, fn, m_r)
        for k in range(14):
            d = rnd_dir(rnd, 3.0); sp = rnd.uniform(14, 26); sz = rnd.uniform(0.5, 1.2)
            tm = t_ico(1, 1, seed=1800 + p_ * 20 + k, jit=0.2)
            sq.add(tm, lambda f, tm=tm, d=d, sp=sp, sz=sz, fp=fp: drop_arc(tm, d * 3.0, d * sp, fp, sz, f, life=14, floor=-9.0), m_ink)
    return sq.build(col)


# ====================================================================== SUMI BUNSHIN (murekkep klonlari)
@fx("sumi_bunshin", skill="sumi_bunshin", anchor="mouth (kemik basi), yerel +Y bakis yonu; yer = agiz z'si eksi 37 m", start="sk_sumi_bunshin kare 12", loop=False,
    notes="agizdan 3 murekkep topu (efekt kareleri 0, 8, 16, aci -14/0/+14 derece) yay cizip 30-40 m one duser, yere carpinca yukari kabarip kaba "
          "insan-biçimli murekkep klonu olur (r 3.5 m govde, kafa, kollar; 6 m boy) ve hedefe kosar (oneri 30 m/s, 30 kare), sonra patlayip murekkep "
          "sicratir (kor etkisi). Kaynak Ink_Clone_Technique.png (klon murekkebe donusur)")
def fx_sumi_bunshin(col):
    n = 96
    sq = Seq("gyuki_sumi_bunshin", n)
    rnd = random.Random(105)
    m_ink = mat("M_gysb_ink", tex_ink("gysb_ink", seed=91, sheen=0.4, glints=0.02), emit=0.12)
    m_p = mat("M_gysb_pool", tex_ink_splat("gysb_pool", seed=92), emit=0.05, alpha=True)
    FLOOR = -37.0
    for ci, (t0, yaw) in enumerate(((0, -14), (8, 0), (16, 14))):
        qd = Quaternion(V(0, 0, 1), math.radians(yaw))
        v0 = qd @ V(0, 26, 6)
        t_land = (v0.z + math.sqrt(v0.z ** 2 + 2 * GR * 37.0)) / GR
        land = v0 * t_land + V(0, 0, -0.5 * GR * t_land ** 2); land.z = FLOOR
        fl = t0 + t_land * FPS
        run_d = qd @ V(0, 1, 0)
        parts = [("body", V(0, 0, 3.2), (1.7, 1.3, 2.4)), ("head", V(0, 0.2, 6.3), (1.1, 1.1, 1.1)),
                 ("armR", V(1.9, 0.3, 3.6), (0.6, 0.6, 1.8)), ("armL", V(-1.9, -0.3, 3.6), (0.6, 0.6, 1.8)),
                 ("legR", V(0.8, 0, 0.9), (0.7, 0.7, 1.2)), ("legL", V(-0.8, 0, 0.9), (0.7, 0.7, 1.2))]
        for pi_, (nm, off, sc) in enumerate(parts):
            tm = t_ico(1, 2, seed=2000 + ci * 10 + pi_, jit=0.06)

            def fn(f, tm=tm, off=off, sc=sc, t0=t0, v0=v0, fl=fl, land=land, qd=qd, run_d=run_d, nm=nm, ci=ci):
                if f < t0:
                    return hidden(tm)
                if f < fl:                         # ucan top (yalniz govde parcasi gorunur)
                    t = (f - t0) / FPS
                    p = v0 * t + V(0, 0, -0.5 * GR * t * t)
                    s = 1.8 if nm == "body" else HIDE
                    return xf(tm[0], p, align_q(v0 + V(0, 0, -GR * t)), (s, s, s * 1.3))
                rise = ss(win(f, fl, fl + 8))
                run = win(f, fl + 8, fl + 38)
                pop = ss(win(f, fl + 38, fl + 44))
                stride = math.sin((f - fl) * 0.7) if run > 0 else 0.0
                o2 = V(off.x, off.y, off.z)
                if nm in ("legR", "legL"):
                    o2.y += (1 if nm == "legR" else -1) * stride * 0.9
                if nm in ("armR", "armL"):
                    o2.y += (-1 if nm == "armR" else 1) * stride * 0.9
                base = land + run_d * 30.0 * run
                s3 = V(sc[0], sc[1], sc[2] * rise + 0.15) * (1 + 0.8 * pop) * (1 - pop) + V(HIDE, HIDE, HIDE)
                q = qd @ Quaternion(V(1, 0, 0), 0.25 * run * (1 - pop))
                return [base + q @ (V(v.x * s3.x, v.y * s3.y, v.z * s3.z) + V(o2.x, o2.y, o2.z * (0.3 + 0.7 * rise))) for v in tm[0]]
            sq.add(tm, fn, m_ink)
        for k in range(12):
            a = rnd.uniform(0, 6.28); v1 = V(math.cos(a) * 12, math.sin(a) * 12, rnd.uniform(6, 14)); sz = rnd.uniform(0.4, 0.9)
            tm = t_ico(1, 1, seed=2100 + ci * 20 + k, jit=0.2)
            sq.add(tm, lambda f, tm=tm, v1=v1, sz=sz, land=land, run_d=run_d, fl=fl: drop_arc(tm, land + run_d * 30.0 + V(0, 0, 3), v1, fl + 38, sz, f, life=16, floor=FLOOR), m_ink)
        td = t_disk(24, 3)
        sq.add(td, lambda f, land=land, run_d=run_d, fl=fl: disk_pts(land + run_d * 30.0, 24, 3, lambda u, a: 6.0 * u * ss(win(f, fl + 38, fl + 44)) + 0.01,
                                                                  lambda u, a: (0.2 * (1 - ss(win(f, fl + 46, n))) + 0.04) if f >= fl + 38 else -0.6), m_p)
    return sq.build(col)


# ====================================================================== TSUNO TSUKI (Tsunoori: boynuz toslamasi)
@fx("tsuno_impact", skill="tsuno_tsuki", anchor="head_top kemigi (boynuz ortasi), yerel +Y bakis", start="sk_tsuno_tsuki kare 14", loop=False,
    notes="boynuz temas aninda (0) iki boynuz ucundan one sicrayan sari-beyaz raiton zikzaklari (Gyuki doga turu raiton, 0-8), basin onunde "
          "egik yatay sok halkasi (0-10, 4 -> 26 m), kare 8'de (= aksiyon 22) yukari savurma izi: hedefin gidecegi yay boyunca kalin koyu mor "
          "chakra seridi (8-24). Kaynak wiki/Tsunoori.png")
def fx_tsuno_impact(col):
    n = 30
    sq = Seq("gyuki_tsuno_impact", n, step=1)
    rnd = random.Random(107)
    m_z = mat("M_gyti_bolt", tex_raiton("gyti_bolt", seed=111), emit=3.0, alpha=True)
    m_r = mat("M_gyti_ring", tex_ink("gyti_ring", seed=112, T=256, sheen=0.8, glints=0.0, alpha_edge=True), emit=1.0, alpha=True)
    for side in (-1, 1):
        for b in range(4):
            tmr = ribbon_topo(10)
            seeds = [rnd.uniform(-1, 1) for _ in range(30)]

            def fn(f, side=side, b=b, seeds=seeds):
                e = math.sin(math.pi * win(f, b, b + 7))
                tip = V(side * 6.4, -0.4, 12.0)
                d = V(side * 0.35, 1.0, 0.15 * (b - 1.5)).normalized()
                jitter = int(f) % 3
                path = [tip + d * (j * 2.4) + V(seeds[(j + jitter * 7) % 30] * 1.4, 0, seeds[(j * 3 + jitter) % 30] * 1.4) * (j > 0) for j in range(10)]
                return ribbon_pts(path, [0.6 * e * (1 - j / 10) + 0.001 for j in range(10)], up=V(0, 1, 0))
            sq.add(tmr, fn, m_z)
    tg = t_grid(40, 1)

    def ring(f):
        k = 1 - (1 - win(f, 0, 10)) ** 2; e = 1 - ss(win(f, 5, 12))
        rr = 4 + 22 * k; w = 2.5 * e + 0.001
        q = Quaternion(V(1, 0, 0), math.radians(80))
        out = []
        for j in range(2):
            for i in range(41):
                a = 2 * math.pi * i / 40; qq = rr + (j - 0.5) * w
                out.append(V(0, 8, 4) + q @ V(math.cos(a) * qq, math.sin(a) * qq, 0))
        return out
    sq.add(tg, ring, m_r)
    tmr = ribbon_topo(16)

    def arc(f):
        k = win(f, 8, 16); e = 1 - ss(win(f, 16, 26))
        path = []; ws = []
        for j in range(16):
            u = j / 15 * k
            path.append(V(0, 10 + 18 * u, 2 + 40 * u - 22 * u * u))
            ws.append(2.4 * e * math.sin(math.pi * j / 15) + 0.001)
        return ribbon_pts(path, ws)
    sq.add(tmr, arc, m_r)
    return sq.build(col)


# ====================================================================== HACHIBI KAITEN (sekiz kolla donus)
@fx("kaiten_wake", skill="hachibi_kaiten", anchor="kok (yer)", start="sk_hachibi_kaiten kare 8", loop=False,
    notes="donus boyunca (0-22) sekiz kolun ucundan savrulan murekkep izi: 8 egri serit 44 m yaricapta kol uclarini izler, ucuyla birlikte "
          "teget damlalar firlar; yerde 50 m'ye acilan sarmal murekkep sicrama halkasi (14-40). Oneri geri itme yaricapi 46 m")
def fx_kaiten_wake(col):
    n = 50
    sq = Seq("gyuki_kaiten_wake", n)
    rnd = random.Random(109)
    m_t = mat("M_gykw_trail", tex_ink("gykw_trail", seed=121, T=256, sheen=0.6, glints=0.03, alpha_edge=True), emit=0.2, alpha=True)
    m_ink = mat("M_gykw_ink", tex_ink("gykw_ink", seed=122, T=128), emit=0.1)
    m_p = mat("M_gykw_ring", tex_ink_splat("gykw_ring", seed=123), emit=0.05, alpha=True)
    spin = lambda f: 2 * math.pi * ss(win(f, 0, 22))
    for t in range(8):
        a0 = math.radians((156, 112, 70, 27, -27, -70, -112, -156)[t])
        tmr = ribbon_topo(18)

        def fn(f, a0=a0):
            e = math.sin(math.pi * win(f, 0, 28))
            path = []; ws = []
            for j in range(18):
                u = j / 17
                a = (math.pi / 2 - a0) + spin(f) - u * 1.1 * min(1.0, f / 4.0)
                path.append(V(math.cos(a) * 44, math.sin(a) * 44, 6 + 4 * math.sin(a * 2)))
                ws.append(2.2 * e * (1 - u) + 0.001)
            return ribbon_pts(path, ws, up=V(0, 0, 1), cross=True)
        sq.add(tmr, fn, m_t)
        for k in range(5):
            t0 = rnd.uniform(4, 20); sz = rnd.uniform(0.6, 1.4)
            tm = t_ico(1, 1, seed=2300 + t * 10 + k, jit=0.2)

            def fn2(f, a0=a0, t0=t0, sz=sz, tm=tm):
                a = (math.pi / 2 - a0) + spin(t0)
                p0 = V(math.cos(a) * 44, math.sin(a) * 44, 6)
                tang = V(-math.sin(a), math.cos(a), 0) * 30 + V(math.cos(a), math.sin(a), 0) * 10 + V(0, 0, 8)
                return drop_arc(tm, p0, tang, t0, sz, f, life=18)
            sq.add(tm, fn2, m_ink)
    td = t_disk(48, 6)
    sq.add(td, lambda f: disk_pts(V(0, 0, 0), 48, 6, lambda u, a: 50 * u * (1 - (1 - win(f, 14, 32)) ** 2) * (1 + 0.08 * math.sin(a * 8 + 6 * u)) + 0.01,
                                  lambda u, a: (0.2 * (1 - ss(win(f, 36, 50))) + 0.03) if f >= 14 else -0.6), m_p)
    return sq.build(col)


# ====================================================================== TAKO UDE: LARIAT (kolla yakala, kaldir, carp)
@fx("tako_ude_slam", skill="tako_ude", anchor="carpma yer noktasi (aksiyonda sag-on (18,34,0))", start="sk_tako_ude kare 40 (kol inerken)", loop=False,
    notes="kol yere inerken (0-6) kolun geldigi yonde (sagdan) yere cizilen kalin murekkep sürtme izi 30 m, kare 6'da (= aksiyon 46) carpma: "
          "14 m yarik + 30 toprak parcasi kolun yonune egik savrulur + kol ustunden murekkep chakra damlalari sicrar. Kaynak Lariat.PNG (kolla supurme)")
def fx_tako_ude_slam(col):
    n = 70
    sq = Seq("gyuki_tako_ude_slam", n)
    rnd = random.Random(113)
    m_cr = mat("M_gytu_crack", tex_crack_rock("gytu_crack", seed=131), alpha=True)
    m_rk = mat("M_gytu_rock", tex_flat("gytu_rock", (0.30, 0.24, 0.19), (0.42, 0.34, 0.27), seed=132))
    m_ink = mat("M_gytu_ink", tex_ink("gytu_ink", seed=133, T=128), emit=0.1)
    m_sm = mat("M_gytu_smear", tex_ink("gytu_smear", seed=134, T=256, sheen=0.5, glints=0.02, alpha_edge=True), emit=0.1, alpha=True)
    tmr = ribbon_topo(16)

    def smear(f):
        k = ss(win(f, 0, 6)); fade = 1 - ss(win(f, 50, 70))
        path = [V(-26 + 26 * (j / 15) * k, -10 + 10 * (j / 15) * k, 0.12) for j in range(16)]
        return ribbon_pts(path, [(1.5 + 3.5 * j / 15) * fade * (1 if f > 0 else 0) + 0.001 for j in range(16)])
    sq.add(tmr, smear, m_sm)
    td = t_disk(24, 4)
    sq.add(td, lambda f: disk_pts(V(0, 0, 0), 24, 4, lambda u, a: 14 * u * (0.4 + 0.6 * ss(win(f, 6, 10))) * (1 + 0.1 * math.sin(a * 6)) + 0.01,
                                  lambda u, a: (0.2 + 0.5 * u * (1 - u)) * (1 - ss(win(f, 56, 70))) if f >= 6 else -0.6), m_cr)
    sweep = V(0.8, 0.5, 0).normalized()
    for k in range(30):
        d = rnd_dir(rnd, 0.9, (sweep + V(0, 0, 1)).normalized()); sp = rnd.uniform(16, 34); sz = rnd.uniform(0.6, 2.0)
        tm = t_ico(1, 0, seed=2500 + k, jit=0.35, stretch=(1, 0.8, 0.6)); ax = rnd_dir(rnd, 3.2)

        def fn(f, d=d, sp=sp, sz=sz, tm=tm, ax=ax):
            t = (f - 6) / FPS
            if t < 0:
                return hidden(tm)
            p = d * sp * t + V(0, 0, -0.5 * GR * t * t + 1)
            if p.z < sz * 0.4:
                p.z = sz * 0.4
            return xf(tm[0], p, Quaternion(ax, 8 * t), sz * (1 - ss(win(f, 54, 68))) + HIDE)
        sq.add(tm, fn, m_rk)
    for k in range(16):
        a = rnd.uniform(0, 6.28); v0 = V(math.cos(a) * 9, math.sin(a) * 9, rnd.uniform(10, 20)); sz = rnd.uniform(0.6, 1.3)
        tm = t_ico(1, 1, seed=2600 + k, jit=0.2)
        sq.add(tm, lambda f, tm=tm, v0=v0, sz=sz: drop_arc(tm, V(0, 0, 4), v0, 6, sz, f, life=30), m_ink)
    return sq.build(col)


# ====================================================================== cikis
def build(only=None):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for d in (FXDIR, TMP, os.path.join(TMP, "tex")):
        os.makedirs(d, exist_ok=True)
    sc = bpy.context.scene; sc.render.fps = FPS
    col = bpy.data.collections.new("fx"); sc.collection.children.link(col)
    info_path = os.path.join(FXDIR, "gyuki_fx.json")
    allinfo = json.load(open(info_path, encoding="utf8")) if os.path.exists(info_path) else {}
    for name, (fn, info) in FX.items():
        if only and name not in only.split(","):
            continue
        ob = fn(col)
        p = os.path.join(FXDIR, "gyuki_%s.glb" % name)
        P.export_obj(ob, p)
        nv = len(ob.data.vertices); nt = sum(len(pp.vertices) - 2 for pp in ob.data.polygons)
        nk = len(ob.data.shape_keys.key_blocks) - 1
        mats = list(ob.data.materials)
        d = dict(info); d.update({"glb": "fx/gyuki_%s.glb" % name, "frames": ob["fx_frames"], "sec": round(ob["fx_frames"] / FPS, 3),
                                  "verts": nv, "tris": nt, "morph_keys": nk, "materials": [m.name for m in mats],
                                  "transparent_materials": [m.name for m in mats if m.blend_method == 'BLEND'],
                                  "cast_shadow": False, "scale_ref_head_top_m": HEAD_TOP,
                                  "rim_color": ([[round(float(c), 3) for c in m["rim_color"]] for m in mats if "rim_color" in m][:1] or [None])[0]})
        allinfo[name] = d
        print("FX_OK", name, nv, nt, nk, round(os.path.getsize(p) / 1e6, 2), "MB")
    with open(info_path, "w", encoding="utf8") as fh:
        json.dump(allinfo, fh, indent=1, ensure_ascii=False)


# (aksiyon, efekt basi karesi (aksiyon karesi), yer, efekt kareleri, kamera)
SHOW = {
    "bijudama_charge": ("bijudama", 0, "mouth", (10, 30, 50, 66, 76), "q34"),
    "bijudama_shot": ("bijudama", 95, ("mouth_fly", 40), (0, 6, 12), "q34"),
    "bijudama_blast": (None, 0, ("target", 150), (2, 10, 20, 36, 60, 88), "far"),
    "sumi_jet": ("sk_sumi", 14, "mouth", (3, 10, 20, 34), "side"),
    "sumi_pool": ("sk_sumi", 20, ("target", 60), (6, 20, 90, 165), "near"),
    "tako_bunshin_cloud": ("sk_tako_bunshin", 14, ("ground", 0), (4, 12, 40, 80, 104), "q34_wide"),
    "sumi_nami": ("sk_sumi_nami", 28, ("ground", 0), (6, 14, 30, 56, 90), "wide"),
    "hachi_ude_crack": ("sk_hachi_ude", 10, ("target", 40), (7, 19, 31, 49, 100), "q34_wide"),
    "manjigatame_seal": (None, 0, ("target", 40), (4, 14, 50, 96), "tiny"),
    "hachimaki_crush": ("sk_hachimaki", 24, ("target_air", (34, 9)), (5, 18, 30, 44), "q34"),
    "sumi_bunshin": ("sk_sumi_bunshin", 12, "mouth", (6, 24, 44, 64, 80), "wide"),
    "tako_ude_slam": ("sk_tako_ude", 40, ("target_xy", (18, 34)), (2, 8, 16, 40), "q34"),
    "tsuno_impact": ("sk_tsuno_tsuki", 14, "head_top", (0, 3, 6, 10, 16), "q34"),
    "kaiten_wake": ("sk_hachibi_kaiten", 8, ("ground", 0), (4, 10, 16, 24, 34), "top_wide"),
}


def render(only=None):
    bpy.ops.wm.open_mainfile(filepath=BLEND)
    sys.argv = [sys.argv[0]]
    import gyuki as S
    arm = bpy.data.objects["Gyuki_rig"]
    if arm.animation_data:
        for t in arm.animation_data.nla_tracks:
            t.mute = True
    S.toonify()
    sc, co = G.render_setup()
    sc.render.resolution_x, sc.render.resolution_y = 800, 600
    sc.eevee.taa_render_samples = 8
    sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0.42, 0.52, 0.66, 1)
    S.SG.matte_ground()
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
    camp = {"q34": ((-95, 110, 60), (0, 26, 26)), "wide": ((-200, 40, 90), (0, 70, 12)), "q34_wide": ((-120, 110, 65), (0, 15, 18)),
            "top_wide": ((-150, 120, 170), (0, 0, 5)), "side": ((-120, 40, 40), (0, 35, 18))}
    for name, ob in objs.items():
        act, f0, where, frames, cam = SHOW[name]
        ob.hide_render = False
        for fe in frames:
            S.set_action(arm, act if act else "idle", min(f0 + fe, int(bpy.data.actions[act].frame_range[1])) if act else 0)
            sc.frame_set(min(f0 + fe, 400) if act else 0)
            pose = {pb.name: (pb.rotation_quaternion.copy(), pb.location.copy(), pb.scale.copy()) for pb in arm.pose.bones}
            arm.animation_data.action = None
            for pb in arm.pose.bones:
                q, l, s_ = pose[pb.name]; pb.rotation_quaternion = q; pb.location = l; pb.scale = s_
            sc.frame_set(fe)
            bpy.context.view_layer.update()
            mw = arm.matrix_world
            mouth = mw @ arm.pose.bones["mouth"].head
            ob.rotation_euler = (0, 0, 0)
            if where == "mouth":
                ob.location = mouth
            elif where == "head_top":
                ob.location = mw @ arm.pose.bones["head_top"].head
            elif where[0] == "mouth_fly":
                ob.location = mouth + V(0, 1, -0.3).normalized() * (where[1] + 110.0 * fe / FPS)
            elif where[0] == "target_xy":
                ob.location = V(where[1][0], where[1][1], 0)
            elif where[0] == "target_air":
                ob.location = V(0, where[1][0], where[1][1])
            else:
                ob.location = V(0, where[1], 0)
            bpy.context.view_layer.update()
            cl, ct = camp.get(cam, ((0, 0, 0), (0, 0, 0)))
            if cam in ("far", "near", "tiny"):
                ty = where[1]
                cl, ct = {"far": ((-100, ty - 100, 60), (0, ty, 14)), "near": ((-40, ty - 40, 26), (0, ty, 3)),
                          "tiny": ((-7, ty - 7, 4.5), (0, ty, 1.2))}[cam]
            G.shoot(sc, co, os.path.join(TMP, "render", "%s_%03d.png" % (name, fe)), cl, ct, 30)
        ob.hide_render = True
    print("FX_RENDER_OK")


def compose():
    from PIL import Image, ImageDraw
    os.makedirs(SHOTS, exist_ok=True)
    info = json.load(open(os.path.join(FXDIR, "gyuki_fx.json"), encoding="utf8"))
    REF = {"bijudama": ["Gyuki's_Bijudama.png", "Tailed_Beast_Balls.png"], "sumi": ["Ink_Creation.png"], "tako_bunshin": ["Ink_Creation.png"],
           "sumi_bunshin": ["Ink_Clone_Technique.png"], "tsuno_tsuki": ["../wiki/Tsunoori.png"], "tako_ude": ["Lariat.PNG"],
           "sumi_nami": [], "hachi_ude": [], "manjigatame": [], "hachimaki": [], "hachibi_kaiten": []}

    def fit(p, w, h):
        im = Image.open(p).convert("RGB"); im.thumbnail((w, h))
        bg = Image.new("RGB", (w, h), (30, 30, 30)); bg.paste(im, ((w - im.width) // 2, (h - im.height) // 2))
        return bg
    skills = {}
    for name, d in info.items():
        skills.setdefault(d["skill"], []).append(name)
    for sk, parts in skills.items():
        refs = [os.path.join(REFS, r) for r in REF.get(sk, []) if os.path.exists(os.path.join(REFS, r))]
        story = os.path.join(FXDIR, "%s_story.md" % sk)
        rows = []
        for nm in parts:
            if nm in SHOW:
                rows.append([(os.path.join(TMP, "render", "%s_%03d.png" % (nm, f)), "%s kare %d" % (nm, f)) for f in SHOW[nm][3]])
        W, H = 400, 300
        cols = max([len(r) for r in rows] + [len(refs) + (1 if os.path.exists(story) else 0), 2])
        sh = Image.new("RGB", (W * cols, (H + 22) * (len(rows) + 1)), (16, 16, 16)); d_ = ImageDraw.Draw(sh)
        for i, p in enumerate(refs[:cols]):
            d_.text((i * W + 4, 4), "KAYNAK: " + os.path.basename(p), fill=(255, 255, 0)); sh.paste(fit(p, W, H), (i * W, 22))
        if os.path.exists(story):
            x0 = len(refs) * W
            txt = open(story, encoding="utf8").read()[:900].replace("**", "").replace("#", "")
            lines = []
            for para in txt.split("\n"):
                while len(para) > 60:
                    lines.append(para[:60]); para = para[60:]
                lines.append(para)
            d_.text((x0 + 6, 6), ("KAYNAK YOK - sahne anlatimi (%s_story.md):\n" % sk if not refs else "sahne anlatimi:\n") + "\n".join(lines[:20]), fill=(255, 255, 0))
        for r_, row in enumerate(rows):
            for i, (p, lab) in enumerate(row):
                x = i * W; y = (r_ + 1) * (H + 22)
                d_.text((x + 4, y + 4), "MODEL: " + lab, fill=(255, 255, 255))
                if os.path.exists(p):
                    sh.paste(fit(p, W, H), (x, y + 22))
        out = os.path.join(SHOTS, "gyuki_teknik_%s.png" % sk)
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
