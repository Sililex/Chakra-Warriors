"""Jubi (On Kuyruk) teknik efektleri - her teknik kendi Blender agi + kendi boyali dokusu (hazir / ortak efekt yok).

Yalniz tesisat (sekil anahtari sirali ag 'Seq', ag sablonlari, glb cikisi) son_goku_fx'ten alinir; her efektin sekli, hareketi ve
dokusu burada Jubi icin sifirdan uretilir.
Kaynaklar (refs/bijuu/jubi/wiki):
- Ten-Tails__Shinju_Bijudama.png: On Kuyruk'un topu koyu KIZIL-mor, ustunde pembe-magenta lekeler (Kurama'nin mor-siyahi degil).
  vid/anime/hi_bijudama_dark.jpg: sarjda koyu, cevresi magenta gok. -> cekirdek kan kizili-siyah + magenta leke, kenar isigi kizil.
- Ten-Tails__Ten-Tails_cages_the_Alliance.png: Shinju kokleri soluk bej, kalin, kemer gibi kavisli, uzerinde ENINE ince koyu cizgiler
  (hus kabugu gibi), topraga girdigi yerde kirmizi-turuncu kizgin zemin.
- Tenpenchii__Tenpenchii_Anime_1/2.png: mor-lacivert firtina gogu, mavi-beyaz dallanan yildirim, gri-mor hortum, havada siyah tas parcalari.
- Gowan / Hoko / Rendan icin gorsel yok -> fx/<ad>_story.md sahne anlatimi, ona gore.
Bijudama patlamasi: BEYAZ / GRI KALICI TOZ YOK; kisa mor parlama, siyah kubbe + kizil kenar, iceri cokme, koyu mor yer halkasi, kaya.

Calistir:  blender -b --python plan/blender/assets/jubi_fx.py -- build [ad,ad]
           blender -b --python plan/blender/assets/jubi_fx.py -- render [ad,ad]
           python plan/blender/assets/jubi_fx.py compose
Eksen: Blender Z yukari, +Y ileri. Birim metre (Jubi model metresi). 30 fps.
Seffaf efektler golge DUSURMEZ (json 'cast_shadow': false).
"""
import math, os, sys, random, json

ROOT_DIR = r"D:\Naruto 3D Game"
FXDIR = os.path.join(ROOT_DIR, "_tmp", "assets", "glb", "jubi", "fx")
TMP = os.path.join(ROOT_DIR, "_tmp", "jubi", "fx")
REFS = os.path.join(ROOT_DIR, "refs", "bijuu", "jubi", "wiki")
SHOTS = os.path.join(ROOT_DIR, "Ekran görüntüleri", "2026-12-17", "jubi")
BLEND = os.path.join(ROOT_DIR, "_tmp", "assets", "glb", "jubi", "jubi.blend")
FPS = 30
GR = 30.0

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
    xf, ribbon_pts, ribbon_topo, hidden, align_q, HIDE = P.xf, P.ribbon_pts, P.ribbon_topo, P.hidden, P.align_q, P.HIDE
    grid, out_img, _noise2, _voronoi2, lin = P.grid, P.out_img, P._noise2, P._voronoi2, P.lin
else:
    def ss(t):
        t = max(0.0, min(1.0, t))
        return t * t * (3 - 2 * t)

INFO = {}
try:
    INFO = json.load(open(os.path.join(ROOT_DIR, "_tmp", "assets", "glb", "jubi", "jubi_info.json"), encoding="utf8"))
except Exception:
    pass
HEAD_TOP = INFO.get("height_head_top_m", 70.0)
MOUTH = (0.0, 38.5, 48.2)

# Jubi efekt renkleri (sRGB)
BLOOD = (0.34, 0.02, 0.07)          # top: kan kizili-siyah
BLOOD_D = (0.10, 0.0, 0.03)
MAGENTA = (0.92, 0.30, 0.58)        # top lekeleri (Shinju_Bijudama)
CRIM = (0.86, 0.10, 0.24)
VOID = (0.03, 0.012, 0.035)
VIO = (0.30, 0.10, 0.46)
VIO_L = (0.62, 0.42, 0.86)
BARK = (0.80, 0.75, 0.64)           # Shinju koku (cages_the_Alliance)
BARK_D = (0.58, 0.53, 0.47)
BARK_LINE = (0.30, 0.25, 0.23)
SKIN = (0.71, 0.66, 0.57)
SKIN_D = (0.49, 0.44, 0.45)
SKY = (0.16, 0.10, 0.28)
BOLT_C = (0.92, 0.97, 1.0)
BOLT_G = (0.48, 0.70, 1.0)
ROCK = (0.25, 0.21, 0.23)
ROCK_D = (0.13, 0.11, 0.13)
ROCK_L = (0.38, 0.33, 0.34)


# ====================================================================== Jubi dokulari (numpy, hepsi burada)
def tex_blood_orb(name, seed=1, T=512):
    """Shinju_Bijudama: koyu kizil-siyah zemin, uzerinde duzensiz pembe-magenta lekeler, aralarda siyah damar; 3 ton (cel)."""
    import numpy as np
    x, y = grid(T)
    n = _noise2(x, y, 5, seed) * 0.55 + _noise2(x, y, 13, seed + 2) * 0.3 + _noise2(x, y, 29, seed + 4) * 0.15
    F1, F2 = _voronoi2(x, y, 7, seed + 9)
    col = np.ones((T, T, 3)) * np.array(BLOOD)
    col = np.where((n < 0.42)[..., None], np.array(BLOOD_D), col)
    col = np.where((n > 0.62)[..., None], np.array(CRIM) * 0.8, col)
    col = np.where((n > 0.72)[..., None], np.array(MAGENTA), col)
    col = np.where(((F2 - F1) < 0.05)[..., None], np.array(VOID), col)
    return out_img(name, col)


def tex_stream(name, seed=2, T=256, c_in=VOID, c_mid=BLOOD, c_edge=CRIM):
    """chakra akisi seridi (u boyuna, v enine): ortada koyu, kenarda ince kizil cizgi, boyuna kopuk kopuk (akis hissi)"""
    import numpy as np
    x, y = grid(T)
    d = np.abs(y - 0.5) * 2
    br = _noise2(x * 3, y * 0.5, 8, seed)
    col = np.where((d < 0.45)[..., None], np.array(c_in), np.array(c_mid))
    col = np.where(((d > 0.70) & (d < 0.86))[..., None], np.array(c_edge), col)
    a = np.clip((0.95 - d) / 0.1, 0, 1) * np.where(br > 0.28, 1.0, 0.0)
    return out_img(name, col, a)


def tex_bark(name, seed=3, T=512):
    """Shinju koku: soluk bej, golge tarafi gri-bej, ENINE (cevresel) kisa ince koyu cizgiler (hus gibi) + seyrek boyuna catlak. u = cevre, v = boy"""
    import numpy as np
    x, y = grid(T)
    n = _noise2(x, y * 4, 6, seed)
    col = np.ones((T, T, 3)) * np.array(BARK)
    col = np.where(((x > 0.55) & (x < 0.95))[..., None], np.array(BARK_D), col)
    col = np.where(((n > 0.66) & ((x < 0.55) | (x > 0.95)))[..., None], np.array(BARK) * 0.92 + 0.06, col)
    rows = 36
    yy = y * rows + _noise2(x, y, 4, seed + 1) * 0.8
    row = np.floor(yy); fr = yy - row
    h = np.sin(row * 91.7 + seed) * 43758.5; h = h - np.floor(h)
    seg_c = (h + 0.0) % 1.0; seg_w = 0.08 + 0.22 * ((h * 7.1) % 1.0)
    du = np.abs(((x - seg_c + 0.5) % 1.0) - 0.5)
    line = (np.abs(fr - 0.5) < 0.05) & (du < seg_w)
    col = np.where(line[..., None], np.array(BARK_LINE), col)
    crack = np.abs(((x * 5 + _noise2(x, y, 3, seed + 5) * 0.6) % 1.0) - 0.5) < 0.008
    col = np.where((crack & (n > 0.5))[..., None], np.array(BARK_LINE), col)
    return out_img(name, col)


def tex_bark_dark(name, seed=31, T=512):
    """Shinju agaci kok kabugu (agac bicimiyle ayni renk): koyu kahve-gri, boyuna burgulu lif oluklari, seyrek acik damar. u = cevre, v = boy"""
    import numpy as np
    x, y = grid(T)
    n = _noise2(x, y * 3, 6, seed)
    col = np.ones((T, T, 3)) * np.array((0.40, 0.32, 0.26))
    col = np.where(((x > 0.55) & (x < 0.95))[..., None], np.array((0.25, 0.19, 0.17)), col)
    gro = np.abs(((x * 7 + y * 1.6 + n * 0.5) % 1.0) - 0.5) < 0.06
    col = np.where(gro[..., None], np.array((0.13, 0.09, 0.08)), col)
    hi = (np.abs(((x * 7 + y * 1.6 + n * 0.5) % 1.0) - 0.25) < 0.025) & (n > 0.55)
    col = np.where(hi[..., None], np.array((0.56, 0.47, 0.38)), col)
    return out_img(name, col)


def tex_jskin(name, seed=4, T=512):
    """Gowan kolu: Jubi teninin kendisi (bej-gri, golge mor-gri) + boyuna dallanan koyu lif cizgileri. u = cevre, v = boy"""
    import numpy as np
    x, y = grid(T)
    n = _noise2(x, y, 7, seed)
    col = np.ones((T, T, 3)) * np.array(SKIN)
    col = np.where(((x > 0.52) & (x < 0.98))[..., None], np.array(SKIN_D), col)
    col = np.where((n > 0.7)[..., None], col * 0.6 + np.array((0.80, 0.76, 0.67)) * 0.4, col)
    for k in range(7):
        c = (k + 0.5) / 7 + 0.03 * math.sin(k * 2.1)
        cx = c + 0.02 * np.sin(y * (8 + k) * math.pi + k)
        dd = np.abs(((x - cx + 0.5) % 1.0) - 0.5)
        col = np.where((dd < 0.0045)[..., None], np.array((0.21, 0.16, 0.17)), col)
    return out_img(name, col)


def tex_ring_band(name, seed=5, T=256, c_body=VIO, c_edge=VIO_L, a_body=0.42):
    """sok halkasi seridi: govde yari saydam koyu mor, on kenarda acik lila ince cizgi; enine kirik kirik"""
    import numpy as np
    x, y = grid(T)
    br = _noise2(x, y, 10, seed)
    col = np.ones((T, T, 3)) * np.array(c_body)
    a = np.ones((T, T)) * a_body * np.clip(y / 0.25, 0, 1)
    edge = y > 0.82
    col = np.where(edge[..., None], np.array(c_edge), col)
    a = np.where(edge, 0.9, a) * np.clip((1.0 - y) / 0.05, 0, 1) * np.where(br > 0.22, 1.0, 0.3)
    return out_img(name, col, a)


def tex_bolt(name, seed=6, T=128):
    """yildirim: beyaz-mavi cekirdek, mavi parilti, en dista mor; enine kesin sinirli (cel)"""
    import numpy as np
    x, y = grid(T)
    d = np.abs(y - 0.5) * 2
    col = np.where((d < 0.22)[..., None], np.array(BOLT_C), np.where((d < 0.6)[..., None], np.array(BOLT_G), np.array(VIO_L)))
    a = np.where(d < 0.6, 1.0, np.where(d < 0.9, 0.55, 0.0))
    return out_img(name, col, a)


def tex_vortex(name, arms=3, seed=7, T=1024, c_arm=(0.30, 0.20, 0.46), c_dark=(0.07, 0.05, 0.12), c_hi=(0.55, 0.45, 0.78)):
    """gok girdabi (duz disk UV): koyu mor kollar merkeze kivrilir, aralar daha koyu, kol kenarinda acik lila; kenara dogru saydam"""
    import numpy as np
    x, y = grid(T)
    dx, dy = x - 0.5, y - 0.5
    r = np.hypot(dx, dy) * 2
    ang = np.arctan2(dy, dx)
    n = _noise2(x, y, 6, seed) * 0.8 + _noise2(x, y, 17, seed + 1) * 0.4
    s = np.sin(ang * arms + np.log(r + 0.05) * 5.5 + n * 1.6)
    col = np.where((s > 0.15)[..., None], np.array(c_arm), np.array(c_dark))
    col = np.where(((s > 0.15) & (s < 0.32))[..., None], np.array(c_hi), col)
    a = np.clip((1.0 - r) / 0.25, 0, 1) * np.where(s > 0.15, 0.92, 0.7)
    return out_img(name, col, a)


def tex_wind(name, seed=8, T=256, c=(0.62, 0.56, 0.74), c2=(0.40, 0.34, 0.52)):
    """hortum seridi: boyuna (u) cekilmis gri-mor cizgiler, kopuk kenar"""
    import numpy as np
    x, y = grid(T)
    w = _noise2(x * 0.3, y, 6, seed)
    s = np.abs(np.sin((y * 4 + w * 0.8) * math.pi))
    core = s < 0.45
    col = np.where(core[..., None], np.array(c), np.array(c2))
    fade = np.sin(np.clip(x, 0, 1) * math.pi) ** 0.6
    a = np.where(core, 0.8, 0.35) * fade * np.where(_noise2(x, y, 12, seed + 3) > 0.25, 1.0, 0.0)
    return out_img(name, col, a)


def tex_rock(name, seed=9, T=256):
    """koyu mor-gri kaya, 3 ton (cel) + catlak"""
    import numpy as np
    x, y = grid(T)
    F1, F2 = _voronoi2(x, y, 5, seed)
    n = _noise2(x, y, 6, seed + 2)
    col = np.where((n > 0.5)[..., None], np.array(ROCK), np.array(ROCK_D))
    col = np.where((n > 0.75)[..., None], np.array(ROCK_L), col)
    col = np.where(((F2 - F1) < 0.04)[..., None], np.array((0.06, 0.05, 0.06)), col)
    return out_img(name, col)


def tex_crack(name, seed=10, T=256, glow=(0.55, 0.18, 0.80), hot=(0.95, 0.55, 1.0)):
    """yer yarigi seridi: ortada parlayan mor-lila cizgi, iki yaninda kara yarik, kenarda koyu kaya, disi saydam"""
    import numpy as np
    x, y = grid(T)
    d = np.abs(y - 0.5) * 2 + 0.12 * _noise2(x, y, 9, seed)
    col = np.where((d < 0.14)[..., None], np.array(hot), np.where((d < 0.3)[..., None], np.array(glow), np.where((d < 0.7)[..., None], np.array(VOID), np.array(ROCK_D))))
    a = np.clip((1.0 - d) / 0.1, 0, 1)
    return out_img(name, col, a)


def tex_crater(name, seed=11, T=512):
    """krater (duz disk UV): koyu kaya zemin, merkezden isinsal mor parlak yariklar, kenarda acik tasan kaya halkasi"""
    import numpy as np
    x, y = grid(T)
    dx, dy = x - 0.5, y - 0.5
    r = np.hypot(dx, dy) * 2
    ang = np.arctan2(dy, dx)
    n = _noise2(x, y, 8, seed)
    col = np.where((n > 0.5)[..., None], np.array(ROCK_D), np.array((0.09, 0.07, 0.09)))
    col = np.where((r > 0.84)[..., None], np.where((n > 0.45)[..., None], np.array(ROCK_L), np.array(ROCK)), col)
    rays = np.abs(np.sin(ang * 7 + n * 2.2 + r * 3)) < 0.05 + 0.03 * (1 - r)
    col = np.where((rays & (r < 0.84))[..., None], np.array((0.60, 0.22, 0.86)), col)
    col = np.where((rays & (r < 0.35))[..., None], np.array((0.95, 0.60, 1.0)), col)
    return out_img(name, col)


def tex_shadow(name, seed=12, T=256):
    """Gowan golgesi: koyu yari saydam disk, kenarinda ince kizil halka"""
    import numpy as np
    x, y = grid(T)
    r = np.hypot(x - 0.5, y - 0.5) * 2
    col = np.ones((T, T, 3)) * np.array((0.04, 0.02, 0.05))
    ring = (r > 0.90) & (r < 0.97)
    col = np.where(ring[..., None], np.array(CRIM), col)
    a = np.where(r < 0.90, 0.55 + 0.1 * _noise2(x, y, 9, seed), np.where(ring, 0.95, 0.0))
    return out_img(name, col, a)


def tex_flat(name, c, c2=None, T=64):
    import numpy as np
    x, y = grid(T)
    col = np.ones((T, T, 3)) * np.array(c)
    if c2 is not None:
        col = np.where((y < 0.35)[..., None], np.array(c2), col)
    return out_img(name, col)


def tex_glow(name, c, a=0.8, T=64):
    import numpy as np
    x, y = grid(T)
    col = np.ones((T, T, 3)) * np.array(c)
    return out_img(name, col, np.ones((T, T)) * a)


def mat(name, tex, emit=0.0, alpha=False, rough=0.9):
    m = P.mat(name, tex, emit=emit, alpha=alpha, rough=rough)
    if alpha:
        try:
            m.shadow_method = 'NONE'
        except Exception:
            pass
    m["cast_shadow"] = False if alpha else True
    return m


def mat_core(name, tex, rim=(0.95, 0.16, 0.36)):
    return P.mat_rim(name, tex, rim=rim, emit=0.9, rim_strength=2.4)


# ====================================================================== yardimcilar
FX = {}


def fx(name, **info):
    def deco(fn):
        FX[name] = (fn, info)
        return fn
    return deco


def wob(tm, c, r, f, ph, amp=0.06, q=None, sq=(1, 1, 1)):
    out = []
    for v in tm[0]:
        w = 1 + amp * math.sin(v.x * 2.9 + f * 0.33 + ph) * math.sin(v.y * 3.3 - f * 0.21) + amp * 0.6 * math.sin(v.z * 4.1 + f * 0.37 + ph)
        p = V(v.x * sq[0], v.y * sq[1], v.z * sq[2]) * r * w
        out.append(c + (q @ p if q is not None else p))
    return out


def rock_arc(tm, p0, v0, t0, sz, f, spin, life=36, floor=0.0, sink=12):
    """kaya parcasi: yay cizip doner, yere dusunce yatar, life kare sonra topraga gomulup kaybolur (toz yok)"""
    t = (f - t0) / FPS
    if t < 0:
        return hidden(tm, p0)
    disc = v0.z * v0.z + 2 * GR * (p0.z - floor)
    tl = (v0.z + math.sqrt(max(disc, 0))) / GR
    if t < tl:
        p = p0 + v0 * t + V(0, 0, -0.5 * GR * t * t)
        q = Quaternion(spin.normalized(), spin.length * t)
        return xf(tm[0], p, q, sz)
    p = p0 + v0 * tl + V(0, 0, -0.5 * GR * tl * tl); p.z = floor
    age = (t - tl) * FPS
    q = Quaternion(spin.normalized(), spin.length * tl)
    k = win(age, life, life + sink)
    return xf(tm[0], p + V(0, 0, sz * 0.3 - sz * 1.4 * k), q, sz * (1 - 0.9 * k) + HIDE)


def ring_path(c, r, n, axis="z", z=0.0, jit=None):
    out = []
    for i in range(n):
        a = 2 * math.pi * i / (n - 1)
        rr = r * (jit(a) if jit else 1.0)
        if axis == "z":
            out.append(c + V(math.cos(a) * rr, math.sin(a) * rr, z))
        else:              # halka Y ekseni etrafinda (XZ duzlemi)
            out.append(c + V(math.cos(a) * rr, z, math.sin(a) * rr))
    return out


def jag(rnd, a, b, n, amp):
    pts = []
    for i in range(n):
        u = i / (n - 1)
        p = a.lerp(b, u)
        if 0 < i < n - 1:
            p = p + V(rnd.uniform(-amp, amp), rnd.uniform(-amp, amp), rnd.uniform(-amp, amp) * 0.4)
        pts.append(p)
    return pts


def grow_path(path, g):
    """yolun ilk g kesri gorunur: geri kalan koseler buyume onune toplanir"""
    n = len(path)
    L = [0.0]
    for i in range(1, n):
        L.append(L[-1] + (path[i] - path[i - 1]).length)
    tot = L[-1] * max(0.0, min(1.0, g))
    out = []
    front = path[0]
    for i in range(n):
        if L[i] <= tot:
            out.append(path[i]); front = path[i]
        else:
            j = i
            a = path[j - 1]; b = path[j]
            seg = max(L[j] - L[j - 1], 1e-6)
            front = a.lerp(b, max(0.0, (tot - L[j - 1]) / seg)) if L[j - 1] <= tot else front
            out.append(front.copy())
    return out


TAIL_TIPS = None


def tail_tips():
    """sk_jubi_bijudama sarj karesinde (kare 34) on kuyruk ucunun agiz kemigine gore yeri (jubi.blend'den olculur)"""
    global TAIL_TIPS
    if TAIL_TIPS is not None:
        return TAIL_TIPS
    p = os.path.join(TMP, "tail_tips.json")
    if os.path.exists(p):
        TAIL_TIPS = [V(*q) for q in json.load(open(p))]
        return TAIL_TIPS
    TAIL_TIPS = [V(math.sin(math.radians(a)) * 50, -40, 40) for a in range(-78, 79, 17)]
    return TAIL_TIPS


def measure_tail_tips():
    bpy.ops.wm.open_mainfile(filepath=BLEND)
    arm = bpy.data.objects["Jubi_rig"]
    if arm.animation_data:
        for t in arm.animation_data.nla_tracks:
            t.mute = True
    else:
        arm.animation_data_create()
    arm.animation_data.action = bpy.data.actions["sk_jubi_bijudama"]
    bpy.context.scene.frame_set(34)
    bpy.context.view_layer.update()
    mw = arm.matrix_world
    m = mw @ arm.pose.bones["mouth"].head
    tips = []
    for t in "abcdefghij":
        w = mw @ arm.pose.bones["tail_%s_12" % t].tail
        tips.append([round(c, 3) for c in (w - m)])
    os.makedirs(TMP, exist_ok=True)
    json.dump(tips, open(os.path.join(TMP, "tail_tips.json"), "w"))
    print("TAIL_TIPS", tips)


# ====================================================================== BIJUDAMA
C0 = V(0, 10.0, 1.0) if HAVE_BPY else (0, 10.0, 1.0)      # top merkezi: agiz kemiginden


@fx("bijudama_charge", skill="jubi_bijudama", anchor="mouth (kemik basi), yerel +Y = bas onu", start="sk_jubi_bijudama kare 0 (temel 'bijudama' aksiyonunda da kare 0)",
    loop=False, radius_m=7.0,
    notes="On kuyrugun ucundan agza on kizil-siyah chakra seridi akar (kare 6-56; ustunde kara boncuklar agza dogru kayar). Top merkezi agiz kemiginden "
          "(0, +10, +1) m: koyu kizil-siyah, magenta lekeli cekirdek (malzeme *_core, kenar isigi kizil) kare 4-54 r 0->7 m buyur, 54-62 r 4.2'ye sikisir, "
          "kare 64'te gizlenir (atis = bijudama_shot). Etrafta yassi bir halkada siyah kiymiklar doner ve 54-62 arasi ice cekilir. Gecis gorunur kabuk yok.")
def fx_bijudama_charge(col):
    n = 66
    sq = Seq("jubi_bijudama_charge", n)
    rnd = random.Random(101)
    m_c = mat_core("M_jbc_core", tex_blood_orb("jbc_core", seed=21))
    m_st = mat("M_jbc_stream", tex_stream("jbc_stream", seed=3), emit=0.7, alpha=True)
    m_bd = mat("M_jbc_bead", tex_flat("jbc_bead", VOID, BLOOD_D), emit=0.2)
    m_sh = mat("M_jbc_shard", tex_flat("jbc_shard", VOID, CRIM), emit=0.4)
    tips = tail_tips()
    NP = 16
    for i, tip in enumerate(tips):
        t0 = 6 + (i % 5) * 2.0
        mid = tip.lerp(C0, 0.5) + V(0, 0, 14 + 4 * math.sin(i))
        path0 = []
        for j in range(NP):
            u = j / (NP - 1)
            a = tip.lerp(mid, u); b = mid.lerp(C0, u)
            path0.append(a.lerp(b, u))
        for cross in (False, True):
            tmr = ribbon_topo(NP)

            def fn(f, path0=path0, t0=t0, cross=cross, i=i):
                g = ss(win(f, t0, t0 + 12))
                fade = 1 - ss(win(f, 54, 62))
                pts = grow_path(path0, g)
                ws = []
                for j in range(NP):
                    u = j / (NP - 1)
                    pulse = 0.65 + 0.35 * math.sin(u * 14 - f * 0.7 + i)
                    ws.append((2.2 - 1.4 * u) * pulse * fade * g + 0.002)
                return ribbon_pts(pts, ws, cross=cross)
            sq.add(tmr, fn, m_st)
        for b in range(3):
            tm = t_ico(1.0, 1, seed=300 + i * 3 + b, jit=0.2)

            def fnb(f, path0=path0, t0=t0, b=b, tm=tm):
                if f < t0 + 10 or f > 56:
                    return hidden(tm, C0)
                u = ((f - t0 - 10) / 16.0 + b / 3.0) % 1.0
                k = u * (NP - 1); j = min(NP - 2, int(k))
                p = path0[j].lerp(path0[j + 1], k - j)
                return xf(tm[0], p, None, 1.1 * (1 - 0.5 * u) + HIDE)
            sq.add(tm, fnb, m_bd)
    tm = t_sphere(1.0, 32, 16)

    def core(f, tm=tm):
        r = ss(win(f, 4, 54)) * 7.0 * (1 - 0.4 * ss(win(f, 54, 62)))
        if f >= 64:
            r = 0.0
        return wob(tm, C0, r + HIDE, f, 0.0, amp=0.05, q=Quaternion(V(0.2, 0.3, 1).normalized(), f * 0.11))
    sq.add(tm, core, m_c)
    for i in range(14):
        a0 = rnd.uniform(0, 6.28); r0 = rnd.uniform(11, 15); el = rnd.uniform(-0.15, 0.15); t0 = rnd.uniform(18, 30)
        tm = t_ico(1.0, 0, seed=400 + i, jit=0.1, stretch=(0.35, 0.35, 1.6))

        def fns(f, a0=a0, r0=r0, el=el, t0=t0, tm=tm):
            if f < t0 or f > 62:
                return hidden(tm, C0)
            k = ss(win(f, 54, 62))
            r = r0 * (1 - 0.85 * k)
            a = a0 + (f - t0) * 0.09 * (1 + 2 * k)
            p = C0 + V(math.cos(a) * r, math.sin(a) * r * 0.35 + math.sin(el) * r, math.sin(a) * r * 0.75)
            tang = V(-math.sin(a), math.cos(a) * 0.35, math.cos(a) * 0.75)
            return xf(tm[0], p, align_q(tang), ss(win(f, t0, t0 + 4)) * 1.2 + HIDE)
        sq.add(tm, fns, m_sh)
    return sq.build(col)


@fx("bijudama_shot", skill="jubi_bijudama", anchor="mouth -> hedef (yerel +Y = ucus yonu)", start="sk_jubi_bijudama kare 64 (temel 'bijudama' kare 95)", loop=True,
    radius_m=7.0, speed_mps=120,
    notes="Ucan top dongusu (20 kare): r 7 m kizil-siyah magenta lekeli cekirdek doner; arkasinda uc kara-kizil helezon serit (42 m), cevresinde 9 kara "
          "kiymik egik yorungede. Oneri hiz 120 m/s; carpinca bijudama_blast. Oyundaki 3.4*s boyutuna gore olcekle (cekirdek r 7 = 1.0).")
def fx_bijudama_shot(col):
    n = 20
    sq = Seq("jubi_bijudama_shot", n, step=2)
    m_c = mat_core("M_jbs_core", tex_blood_orb("jbs_core", seed=23))
    m_tr = mat("M_jbs_trail", tex_stream("jbs_trail", seed=5), emit=0.7, alpha=True)
    m_sh = mat("M_jbs_shard", tex_flat("jbs_shard", VOID, CRIM), emit=0.4)
    tm = t_sphere(1.0, 32, 16)
    sq.add(tm, lambda f, tm=tm: wob(tm, V(0, 0, 0), 7.0, f * 3.0, 0.0, amp=0.04, q=Quaternion(V(0, 1, 0), 2 * math.pi * f / n)), m_c)
    NP = 18
    for h in range(3):
        for cross in (False, True):
            tmr = ribbon_topo(NP)

            def fn(f, h=h, cross=cross):
                ph = 2 * math.pi * (f / n + h / 3.0)
                path = []; ws = []
                for j in range(NP):
                    u = j / (NP - 1)
                    a = ph + u * 4.5
                    r = 6.0 * (1 - 0.55 * u)
                    path.append(V(math.cos(a) * r, -u * 42.0, math.sin(a) * r))
                    ws.append(2.2 * (1 - u) ** 0.8 + 0.002)
                return ribbon_pts(path, ws, up=V(0, 1, 0), cross=cross)
            sq.add(tmr, fn, m_tr)
    for i in range(9):
        tm = t_ico(1.0, 0, seed=500 + i, jit=0.1, stretch=(0.35, 0.35, 1.6))
        tilt = Quaternion(V(1, 0, 0), 0.5 + i * 0.3) @ Quaternion(V(0, 1, 0), i * 0.7)

        def fns(f, i=i, tilt=tilt, tm=tm):
            a = 2 * math.pi * (f / n * (1 + i % 2) + i / 9.0)
            p = tilt @ V(math.cos(a) * 10.5, math.sin(a) * 10.5, 0)
            tg = tilt @ V(-math.sin(a), math.cos(a), 0)
            return xf(tm[0], p, align_q(tg), 1.3)
        sq.add(tm, fns, m_sh)
    return sq.build(col, loop=True)


@fx("bijudama_blast", skill="jubi_bijudama", anchor="carpma noktasi (yer)", start="top yere degdigi an", loop=False, radius_m=50.0,
    notes="Kare 0-5 kisa mor-lila parlama (r 26); 2-14 kara kubbe (kizil damarli) r 48'e buyur, kenarinda yerde kizil parlak serit; 26-40 kubbe iceri cokup "
          "kaybolur. 4-42 yerde koyu mor sok halkasi r 20 -> 150 m. 6-20 koyu kaya parcalari firlar, duser, 36 kare sonra topraga gomulur. Kare 30'dan "
          "itibaren mor isinsal yarikli krater (r 42) kalir, 84-96 arasi gomulur. BEYAZ / GRI TOZ YOK. Oyundaki 17*s yaricapa gore olcekle (kubbe r 48 = 1.0).")
def fx_bijudama_blast(col):
    n = 96
    sq = Seq("jubi_bijudama_blast", n, step=2)
    rnd = random.Random(103)
    m_fl = mat("M_jbb_flash", tex_glow("jbb_flash", (0.80, 0.62, 1.0), 0.75), emit=2.5, alpha=True)
    m_dm = mat("M_jbb_dome", tex_blood_orb("jbb_dome", seed=31), emit=0.5)
    m_rim = mat("M_jbb_rim", tex_stream("jbb_rim", seed=7, c_in=MAGENTA, c_mid=CRIM, c_edge=(1.0, 0.7, 0.85)), emit=1.8, alpha=True)
    m_rg = mat("M_jbb_ring", tex_ring_band("jbb_ring", seed=8), emit=0.6, alpha=True)
    m_rk = mat("M_jbb_rock", tex_rock("jbb_rock", seed=9))
    m_cr = mat("M_jbb_crater", tex_crater("jbb_crater", seed=10), emit=0.25)
    tm = t_sphere(1.0, 24, 12)

    def flash(f, tm=tm):
        r = 26 * ss(win(f, 0, 3)) * (1 - ss(win(f, 3, 6)))
        return xf(tm[0], V(0, 0, 6), None, r + HIDE)
    sq.add(tm, flash, m_fl)
    tmd = t_sphere(1.0, 40, 20)

    def dome(f):
        r = 48 * (1 - (1 - ss(win(f, 2, 14))) ** 2) * (1 - ss(win(f, 26, 40)) ** 1.5)
        return wob(tmd, V(0, 0, -r * 0.12), r + HIDE, f, 0.0, amp=0.03, q=Quaternion(V(0, 0, 1), f * 0.05), sq=(1, 1, 0.86))
    sq.add(tmd, dome, m_dm)
    NP = 49
    for cross in (False, True):
        tmr = ribbon_topo(NP)

        def rim(f, cross=cross):
            r = 48 * (1 - (1 - ss(win(f, 2, 14))) ** 2) * (1 - ss(win(f, 26, 40)) ** 1.5) * 1.02
            w = 3.5 * ss(win(f, 2, 6)) * (1 - ss(win(f, 34, 40))) + 0.002
            path = ring_path(V(0, 0, 1.5), r + 0.5, NP)
            return ribbon_pts(path, [w] * NP, up=V(0, 0, 1), cross=not cross)
        sq.add(tmr, rim, m_rim)
    tmr = ribbon_topo(NP)

    def ring(f):
        k = win(f, 4, 42)
        r = 20 + 130 * (1 - (1 - k) ** 2)
        w = (9 * (1 - k) + 2) * (1 - ss(win(f, 34, 42))) + 0.002
        path = ring_path(V(0, 0, 0.6), r, NP, jit=lambda a: 1 + 0.04 * math.sin(a * 7 + 1.3))
        # serit yatay: ic kenar (v=0) merkeze, dis kenar (v=1) disa
        out = [None] * (2 * NP)
        for i, p in enumerate(path):
            d = V(p.x, p.y, 0).normalized()
            out[i] = p - d * w
            out[i + NP] = p + d * w * 0.4 + V(0, 0, 0.8)
        return out
    sq.add(tmr, ring, m_rg)
    for i in range(40):
        a = rnd.uniform(0, 6.28); r0 = rnd.uniform(14, 40)
        p0 = V(math.cos(a) * r0, math.sin(a) * r0, 1.0)
        sp = rnd.uniform(18, 46)
        v0 = V(math.cos(a) * sp, math.sin(a) * sp, rnd.uniform(18, 42))
        tm = t_ico(1.0, 1, seed=600 + i, jit=0.35, stretch=(1.0, 0.8, 0.6))
        sz = rnd.uniform(1.2, 3.6); t0 = rnd.uniform(6, 20)
        spin = V(rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1)) * rnd.uniform(4, 9)
        sq.add(tm, lambda f, tm=tm, p0=p0, v0=v0, t0=t0, sz=sz, spin=spin: rock_arc(tm, p0, v0, t0, sz, f, spin, life=36), m_rk)
    tmc = t_disk(40, 8)

    def crater(f):
        g = ss(win(f, 28, 40))
        sink = ss(win(f, 84, 96))
        R = 42 * (0.4 + 0.6 * g)

        def zf(u, a):
            bowl = 0.0          # krater yer ustunde boyali disk (yerin altina inen kase arazide gorunmez)
            lip = 3.0 * math.exp(-((u - 0.9) / 0.08) ** 2) * g
            return bowl + lip + 0.25 - 8.0 * sink
        return disk_pts(V(0, 0, 0), 40, 8, lambda u, a: R * u * (1 + 0.04 * math.sin(a * 5 + 0.7) + 0.03 * math.sin(a * 11 + 2.1)) if g > 0 else HIDE, zf)
    sq.add(tmc, crater, m_cr)
    return sq.build(col)


@fx("rendan_muzzle", skill="bijudama_rendan", anchor="mouth (kemik basi), yerel +Y = bas onu", start="sk_bijudama_rendan kare 30, 52, 74 (her atista bir kez)",
    loop=False, radius_m=14.0,
    notes="Her atista agiz onunde: sekiz kizil-kara diken seridi yildiz gibi acilir (0-4) ve geri cekilir (4-12); kara bir halka r 12 -> 2 ice cokup topu firlatir; "
          "6 kara damla one sacilir. Top = bijudama_shot (0.6 olcek), carpma = bijudama_blast (0.6 olcek). Kaynak yok: rendan_story.md.")
def fx_rendan_muzzle(col):
    n = 14
    sq = Seq("jubi_rendan_muzzle", n, step=1)
    rnd = random.Random(105)
    m_sp = mat("M_jrm_spike", tex_stream("jrm_spike", seed=11), emit=1.0, alpha=True)
    m_rg = mat("M_jrm_ring", tex_stream("jrm_ring", seed=12, c_in=VOID, c_mid=VOID, c_edge=CRIM), emit=0.6, alpha=True)
    m_dp = mat("M_jrm_drop", tex_flat("jrm_drop", VOID, BLOOD), emit=0.3)
    c = C0 + V(0, 2, 0)
    for i in range(8):
        a = 2 * math.pi * i / 8 + 0.2
        d = V(math.cos(a), 0.25, math.sin(a)).normalized()
        for cross in (False, True):
            tmr = ribbon_topo(6)

            def fn(f, d=d, cross=cross):
                L = 14 * ss(win(f, 0, 4)) * (1 - ss(win(f, 5, 12))) + 0.01
                path = [c + d * (L * j / 5) for j in range(6)]
                ws = [1.6 * (1 - j / 5) + 0.002 for j in range(6)]
                return ribbon_pts(path, ws, up=V(0, 1, 0), cross=cross)
            sq.add(tmr, fn, m_sp)
    NP = 33
    tmr = ribbon_topo(NP)

    def ring(f):
        r = 12 * (1 - ss(win(f, 1, 9))) + 1.5
        w = 1.4 * ss(win(f, 0, 2)) * (1 - ss(win(f, 8, 11))) + 0.002
        return ribbon_pts(ring_path(c, r, NP, axis="y"), [w] * NP, up=V(0, 1, 0))
    sq.add(tmr, ring, m_rg)
    for i in range(6):
        tm = t_ico(1.0, 1, seed=700 + i, jit=0.2)
        v = V(rnd.uniform(-0.4, 0.4), 1, rnd.uniform(-0.2, 0.4)).normalized() * rnd.uniform(60, 90)

        def fnd(f, v=v, tm=tm):
            t = f / FPS
            p = c + v * t
            s = 1.0 * (1 - ss(win(f, 6, 14))) + HIDE
            return xf(tm[0], p, align_q(v), (s * 0.7, s * 0.7, s * 1.8))
        sq.add(tm, fnd, m_dp)
    return sq.build(col)


# ====================================================================== BIJU HOKO (koni sok dalgasi)
@fx("hoko_wave", skill="biju_hoko", anchor="mouth (kemik basi), yerel +Y = bas onu", start="sk_biju_hoko kare 16", loop=False, radius_m=55.0, speed_mps=150,
    notes="Agizdan one 30 derece yari acili koni: 6 ardisik sok halkasi (yari saydam koyu mor govde, on kenari lila cizgi) 150 m/s ile ilerler, ilerledikce "
          "genisler (r 6 -> 60) ve 110 m'de soner; koni yuzeyinde 18 hiz cizgisi; konin altindan yerden kaya kumeleri firlar (yer agizdan 48 m asagida). "
          "Menzil ~110 m. Kaynak yok: biju_hoko_story.md.")
def fx_hoko_wave(col):
    n = 40
    sq = Seq("jubi_hoko_wave", n, step=2)
    rnd = random.Random(107)
    m_rg = mat("M_jhw_ring", tex_ring_band("jhw_ring", seed=13), emit=0.8, alpha=True)
    m_ln = mat("M_jhw_line", tex_stream("jhw_line", seed=14, c_in=VIO_L, c_mid=VIO, c_edge=VIO_L), emit=1.0, alpha=True)
    m_rk = mat("M_jhw_rock", tex_rock("jhw_rock", seed=15))
    TAN = math.tan(math.radians(30))
    NP = 33
    for k in range(6):
        t0 = k * 3.5
        tmr = ribbon_topo(NP)

        def ring(f, t0=t0, tmr=tmr):
            age = (f - t0) / FPS
            if age < 0:
                return hidden(tmr, V(0, 0, 0))
            y = 8 + 150 * age
            if y > 120:
                return hidden(tmr, V(0, 0, 0))
            r = 6 + TAN * y
            w = 2.0 + 0.06 * y
            fade = 1 - ss(win(y, 80, 115))
            out = [None] * (2 * NP)
            for i, p in enumerate(ring_path(V(0, y, 0), r, NP, axis="y", jit=lambda a: 1 + 0.05 * math.sin(a * 5 + t0))):
                rad = V(p.x, 0, p.z).normalized()
                out[i] = p - V(0, w * fade, 0) - rad * 0.8
                out[i + NP] = p + rad * 0.6 * fade
            return out
        sq.add(tmr, ring, m_rg)
    for i in range(18):
        a = 2 * math.pi * i / 18 + rnd.uniform(-0.1, 0.1); t0 = rnd.uniform(0, 14)
        tmr = ribbon_topo(6)

        def ln(f, a=a, t0=t0, tmr=tmr):
            age = (f - t0) / FPS
            if age < 0:
                return hidden(tmr, V(0, 0, 0))
            y1 = 10 + 190 * age; y0 = max(4.0, y1 - 30)
            if y0 > 115:
                return hidden(tmr, V(0, 0, 0))
            path = []
            for j in range(6):
                y = y0 + (y1 - y0) * j / 5
                r = 6 + TAN * y
                path.append(V(math.cos(a) * r, y, math.sin(a) * r))
            return ribbon_pts(path, [0.5 * math.sin(math.pi * j / 5) + 0.002 for j in range(6)], up=V(math.cos(a), 0, math.sin(a)), cross=True)
        sq.add(tmr, ln, m_ln)
    for i in range(36):
        y = rnd.uniform(25, 105); x = rnd.uniform(-1, 1) * (6 + TAN * y) * 0.8
        p0 = V(x, y, -48.2 + 0.5)
        t0 = (y - 8) / 150 * FPS
        v0 = V(x * 0.2, rnd.uniform(14, 30), rnd.uniform(16, 32))
        tm = t_ico(1.0, 1, seed=800 + i, jit=0.35, stretch=(1, 0.8, 0.6))
        sz = rnd.uniform(1.0, 2.8)
        spin = V(rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1)) * 7
        sq.add(tm, lambda f, tm=tm, p0=p0, v0=v0, t0=t0, sz=sz, spin=spin: rock_arc(tm, p0, v0, t0, sz, f, spin, life=10, floor=-48.2, sink=8), m_rk)
    return sq.build(col)


# ====================================================================== SHINJU NO NE (kokler)
def root_tube(sq, m, path_fn, rad_fn, NR=12, NS=30):
    tm = t_tube(NR, NS)

    def fn(f, tm=tm):
        path, g, rr = path_fn(f)
        pts = grow_path(path, g)
        radii = [rad_fn(j / NS) * rr for j in range(NS + 1)]
        return tube_pts(pts, radii, NR)
    sq.add(tm, fn, m)


def resample(pts, m):
    L = [0.0]
    for i in range(1, len(pts)):
        L.append(L[-1] + (pts[i] - pts[i - 1]).length)
    out = []
    for k in range(m):
        s = L[-1] * k / (m - 1)
        j = 1
        while j < len(L) - 1 and L[j] < s:
            j += 1
        t = (s - L[j - 1]) / max(L[j] - L[j - 1], 1e-6)
        out.append(pts[j - 1].lerp(pts[j], max(0.0, min(1.0, t))))
    return out


@fx("shinju_root", skill="shinju_ne", anchor="kullanicinin onunde yer (from), yerel +Y hedefe; hedef yerel (0, 30, 0)", start="sk_shinju_ne kare 18 (her hedef icin bir kopya)",
    loop=False, radius_m=4.5,
    notes="Tek Shinju koku: yerden fiskirip kemer cizer (0-22), hedefin cevresine 2.5 tur sarilir ve 22-34 arasi sikar (sarma yaricapi 4.5 -> 2.6 m, boy 0-10 m); "
          "34-96 kizil-mor chakra boncuklari hedeften koke dogru akar (chakra emme); 100-120 kok solup topraga cekilir. Soluk bej, enine ince koyu cizgili "
          "kabuk (cages_the_Alliance). Hedef uzakligi d ise yerel +Y'yi hedefe cevir ve d/30 ile olcekle. Oyundaki hold suresine gore 34-96 arasi uzatilabilir.")
def fx_shinju_root(col):
    n = 120
    sq = Seq("jubi_shinju_root", n, step=2)
    m_b = mat("M_jsr_bark", tex_bark("jsr_bark", seed=16))
    m_bd = mat("M_jsr_bead", tex_flat("jsr_bead", CRIM, MAGENTA), emit=1.4)
    T = V(0, 30, 0)

    def main_path(squeeze, sink):
        pts = []
        for j in range(18):
            u = j / 17
            p = V(0, -2, -3).lerp(T + V(-4.5, -3, 0), u) + V(0, 0, 13 * math.sin(math.pi * u) - 3 * sink)
            pts.append(p)
        r = 4.5 - 1.9 * squeeze
        for j in range(1, 30):
            a = math.pi + 2 * math.pi * 2.5 * j / 29
            pts.append(T + V(math.cos(a) * r, math.sin(a) * r * 0.9, 0.8 + 9.5 * j / 29 - 3 * sink))
        return resample(pts, 41)

    def pf(f):
        g = ss(win(f, 0, 22))
        sqz = ss(win(f, 22, 34))
        sink = ss(win(f, 100, 120))
        return main_path(sqz, sink * 4), g, (1 - 0.85 * sink) + 0.001
    root_tube(sq, m_b, pf, lambda u: 2.4 * (1 - 0.72 * u) + 0.25, NR=12, NS=40)
    for b, (u0, side, L) in enumerate(((0.25, 1, 10), (0.45, -1, 12), (0.62, 1, 8))):
        def pfb(f, u0=u0, side=side, L=L):
            base_path = main_path(ss(win(f, 22, 34)), ss(win(f, 100, 120)) * 4)
            k = u0 * (len(base_path) - 1); j = int(k)
            a = base_path[j].lerp(base_path[j + 1], k - j)
            pts = [a + V(side * L * s, L * 0.3 * s, -L * 0.9 * s * s + 2 * s) for s in [i / 8 for i in range(9)]]
            g = ss(win(f, 8 + 10 * u0, 24 + 10 * u0))
            return resample(pts, 13), g, (1 - 0.9 * ss(win(f, 96, 112))) + 0.001
        root_tube(sq, m_b, pfb, lambda u: 1.1 * (1 - 0.8 * u) + 0.1, NR=8, NS=12)
    for i in range(10):
        tm = t_ico(1.0, 1, seed=900 + i, jit=0.15)

        def bead(f, i=i, tm=tm):
            if f < 34 or f > 98:
                return hidden(tm, T)
            path = main_path(1.0, 0.0)
            u = 1 - (((f - 34) / 22.0 + i / 10.0) % 1.0)
            k = u * (len(path) - 1); j = min(len(path) - 2, int(k))
            p = path[j].lerp(path[j + 1], k - j) + V(0, 0, 2.6)
            return xf(tm[0], p, None, 0.9 * ss(win(f, 34, 40)) * (1 - ss(win(f, 92, 98))) + HIDE)
        sq.add(tm, bead, m_bd)
    return sq.build(col)


@fx("shinju_bloom", skill="shinju_ne", anchor="kullanicinin dibi (yer), yerel +Y = on", start="sk_shinju_ne kare 18", loop=False, radius_m=95.0,
    notes="Avuclar yere vurunca kullanicinin cevresinde (r 45-95 m, Jubi govdesinin disinda) 12 kalin Shinju koku (kalinlik 5-8 m, agac biciminin koyu burgulu kabugu, govdesi boyunca bogumlu) yerden fiskirip once disa sonra kullaniciya dogru pence gibi kivrilir (0-14, boy 40-85 m), "
          "dibinde yerde kizil-turuncu yanan yariklar (cages_the_Alliance'daki kizgin zemin) 4-60; kokler 60-80 arasi geri cekilir. Kaya parcalari firlar.")
def fx_shinju_bloom(col):
    n = 80
    sq = Seq("jubi_shinju_bloom", n, step=2)
    rnd = random.Random(109)
    K = 2.8          # Jubi govdesi ~124 m genis: kokler govdenin disinda (r 45-95 m) fiskirmali
    m_b = mat("M_jsb_bark", tex_bark_dark("jsb_bark", seed=17))
    m_cr = mat("M_jsb_crack", tex_crack("jsb_crack", seed=18, glow=(0.95, 0.30, 0.08), hot=(1.0, 0.75, 0.30)), emit=1.4, alpha=True)
    m_rk = mat("M_jsb_rock", tex_rock("jsb_rock", seed=19))
    for i in range(12):
        a = 2 * math.pi * i / 12 + rnd.uniform(-0.15, 0.15)
        r0 = rnd.uniform(16, 34) * K; H = rnd.uniform(14, 30) * K; t0 = rnd.uniform(0, 6)
        lean = rnd.uniform(-0.4, 0.4)
        d = V(math.cos(a), math.sin(a), 0)
        tg = V(-d.y, d.x, 0)

        def pf(f, d=d, tg=tg, r0=r0, H=H, t0=t0, lean=lean, i=i):
            # yerden fiskiran kanca: once disa-yukari, sonra kullaniciya dogru kivrilir (kafes pencesi), govde boyunca burgu + kuvvetli kivrim
            pts = []
            for j in range(14):
                u = j / 13
                rr = r0 + 10 * K * math.sin(math.pi * u * 0.6) - 0.55 * r0 * u ** 2.2
                tw = tg * (lean * H * u + 4.0 * K * math.sin(u * 5.0 + i))
                z = -3 * K + (H + 3 * K) * math.sin(math.pi * 0.72 * u) / math.sin(math.pi * 0.72)
                pts.append(d * rr + tw + V(0, 0, z))
            g = ss(win(f, t0, t0 + 14)) * (1 - ss(win(f, 60 + t0, 78)))
            return resample(pts, 21), g, 1.0
        root_tube(sq, m_b, pf, lambda u, s=rnd.uniform(1.8, 3.0) * K: s * (1 - 0.82 * u ** 0.9) * (1 + 0.12 * math.sin(u * 23)) + 0.2 * K, NR=12, NS=20)
    for i in range(9):
        a = 2 * math.pi * i / 9 + rnd.uniform(-0.2, 0.2)
        L = rnd.uniform(26, 44) * K
        pts = jag(rnd, V(math.cos(a) * 6 * K, math.sin(a) * 6 * K, 0.35), V(math.cos(a) * L, math.sin(a) * L, 0.35), 10, 2.5 * K)
        for p in pts:
            p.z = 0.35
        tmr = ribbon_topo(10)

        def cr(f, pts=pts):
            g = ss(win(f, 2, 12))
            fade = 1 - ss(win(f, 56, 72))
            return ribbon_pts(grow_path(pts, g), [1.8 * K * fade * (1 - 0.6 * j / 9) + 0.002 for j in range(10)], up=V(0, 0, 1), cross=True)
        sq.add(tmr, cr, m_cr)
    for i in range(24):
        a = rnd.uniform(0, 6.28); r0 = rnd.uniform(12, 36) * K
        p0 = V(math.cos(a) * r0, math.sin(a) * r0, 0.5)
        v0 = V(math.cos(a) * rnd.uniform(4, 14), math.sin(a) * rnd.uniform(4, 14), rnd.uniform(14, 28)) * 1.7
        tm = t_ico(1.0, 1, seed=1000 + i, jit=0.35, stretch=(1, 0.8, 0.6))
        sz = rnd.uniform(0.8, 2.0) * 1.8; t0 = rnd.uniform(1, 10)
        spin = V(rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1)) * 6
        sq.add(tm, lambda f, tm=tm, p0=p0, v0=v0, t0=t0, sz=sz, spin=spin: rock_arc(tm, p0, v0, t0, sz, f, spin, life=30), m_rk)
    return sq.build(col)


# ====================================================================== JUBI GOWAN (gokten dev kol)
@fx("gowan_mark", skill="jubi_gowan", anchor="hedef yer", start="teknik baslangici (oyundaki pre_strike, 0.55 sn uyari)", loop=False, radius_m=22.0,
    notes="Kolun inecegi yerde koyu yari saydam golge (r 0 -> 22 m, 0-14) ve kenarinda ince kizil halka; 16'da (yumruk degince) kaybolur.")
def fx_gowan_mark(col):
    n = 17
    sq = Seq("jubi_gowan_mark", n, step=1)
    m = mat("M_jgm_shadow", tex_shadow("jgm_shadow", seed=20), emit=0.4, alpha=True)
    tm = t_disk(40, 4)

    def fn(f, tm=tm):
        R = 22 * ss(win(f, 0, 14)) * (1 - win(f, 15.5, 16.5)) + HIDE
        return disk_pts(V(0, 0, 0.3), 40, 4, lambda u, a: R * u, lambda u, a: 0.3)
    sq.add(tm, fn, m)
    return sq.build(col)


@fx("gowan_arm", skill="jubi_gowan", anchor="hedef yer (vurus noktasi)", start="gowan_mark ile ayni an (kare 0); yumruk yere kare 16", loop=False, radius_m=24.0,
    notes="On Kuyruk'un kendi tenindeki (bej-gri, koyu lif cizgili) dev kol + yumruk gokten (yumruk z 150 m) inerek kare 16'da yere carpar; kol ekseni egik "
          "(arkadan-yukaridan). 16-34 koyu mor sok halkasi r 12 -> 80; kaya parcalari firlar; krater (r 24, mor yarikli) kalir. 30-50 kol goge geri cekilir, "
          "krater 84-96 gomulur. Oyundaki 6*s krater yaricapina gore olcekle (krater r 24 = 1.0). Kaynak yok: jubi_gowan_story.md.")
def fx_gowan_arm(col):
    n = 96
    sq = Seq("jubi_gowan_arm", n, step=2)
    rnd = random.Random(111)
    m_sk = mat("M_jga_skin", tex_jskin("jga_skin", seed=21))
    m_cl = mat("M_jga_claw", tex_flat("jga_claw", (0.86, 0.82, 0.70), (0.30, 0.27, 0.27)))
    m_rg = mat("M_jga_ring", tex_ring_band("jga_ring", seed=22), emit=0.6, alpha=True)
    m_rk = mat("M_jga_rock", tex_rock("jga_rock", seed=23))
    m_cr = mat("M_jga_crater", tex_crater("jga_crater", seed=24), emit=0.25)
    AX = V(-0.25, -0.55, 1.0).normalized()        # yumruktan omuza dogru
    FIST = V(0, 0, 9.0)

    def off(f):
        if f < 16:
            k = f / 16.0
            return AX * 150 * (1 - k * k)
        return AX * 150 * ss(win(f, 30, 50)) ** 1.6
    # kol: yumruktan yukari 170 m'lik tup, bilekte daralir, dirsege dogru kalinlasir
    NR, NS = 20, 16
    tm = t_tube(NR, NS)

    def arm(f, tm=tm):
        o = off(f)
        path = [FIST + o + AX * (6 + 170 * j / NS) for j in range(NS + 1)]
        rad = [(9.5 if j == 0 else 7.5 + 3.5 * min(1.0, j / NS * 2.5)) for j in range(NS + 1)]
        return tube_pts(path, rad, NR, wob=lambda j, i: 1 + 0.05 * math.sin(i * 1.7 + j))
    sq.add(tm, arm, m_sk)
    # yumruk: bogum (4 parmak), bas parmak, avuc kutlesi
    side = AX.cross(V(0, 1, 0)).normalized()
    fwd = side.cross(AX).normalized()
    parts = [(V(0, 0, 0), (12.0, 10.5, 9.5), m_sk)]
    for k in range(4):
        x = (k - 1.5) * 5.0
        parts.append((side * x + fwd * 7.5 - AX * 4.0, (3.2, 3.6, 3.0), m_sk))
        parts.append((side * x + fwd * 8.6 - AX * 7.2, (1.5, 1.6, 2.0), m_cl))
    parts.append((side * -11.0 + fwd * 3.0 - AX * 1.0, (3.5, 3.4, 5.0), m_sk))
    for c_, r_, m_ in parts:
        tmp = t_sphere(1.0, 16, 8)

        def fp(f, c_=c_, r_=r_, tmp=tmp):
            o = off(f)
            sq_ = 1 - 0.15 * ss(win(f, 15, 17)) * (1 - ss(win(f, 17, 22)))
            return xf(tmp[0], FIST + o + c_ * sq_, None, (r_[0], r_[1], r_[2] * sq_))
        sq.add(tmp, fp, m_)
    NP = 49
    tmr = ribbon_topo(NP)

    def ring(f, tmr=tmr):
        k = win(f, 16, 34)
        if f < 16:
            return hidden(tmr, V(0, 0, 0))
        r = 12 + 68 * (1 - (1 - k) ** 2)
        w = (6 * (1 - k) + 1.5) * (1 - ss(win(f, 28, 34))) + 0.002
        out = [None] * (2 * NP)
        for i, p in enumerate(ring_path(V(0, 0, 0.6), r, NP, jit=lambda a: 1 + 0.05 * math.sin(a * 6))):
            d = V(p.x, p.y, 0).normalized()
            out[i] = p - d * w; out[i + NP] = p + d * w * 0.4 + V(0, 0, 0.8)
        return out
    sq.add(tmr, ring, m_rg)
    for i in range(30):
        a = rnd.uniform(0, 6.28); r0 = rnd.uniform(8, 22)
        p0 = V(math.cos(a) * r0, math.sin(a) * r0, 1.0)
        sp = rnd.uniform(12, 34)
        v0 = V(math.cos(a) * sp, math.sin(a) * sp, rnd.uniform(16, 36))
        tm2 = t_ico(1.0, 1, seed=1100 + i, jit=0.35, stretch=(1, 0.8, 0.6))
        sz = rnd.uniform(1.0, 3.2)
        spin = V(rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1)) * 7
        sq.add(tm2, lambda f, tm2=tm2, p0=p0, v0=v0, sz=sz, spin=spin: rock_arc(tm2, p0, v0, 16, sz, f, spin, life=40), m_rk)
    tmc = t_disk(36, 6)

    def crater(f):
        g = ss(win(f, 16, 22)); sink = ss(win(f, 84, 96))
        R = 24 * (0.5 + 0.5 * g) if f >= 16 else HIDE

        def zf(u, a):
            return (2.2 * math.exp(-((u - 0.88) / 0.1) ** 2)) * g + 0.25 - 6 * sink          # yer ustu disk + kenar
        return disk_pts(V(0, 0, 0), 36, 6, lambda u, a: R * u * (1 + 0.04 * math.sin(a * 5) + 0.03 * math.sin(a * 13 + 1.3)), zf)
    sq.add(tmc, crater, m_cr)
    return sq.build(col)


# ====================================================================== TENPENCHII (dogal afet)
@fx("tenpenchii_sky", skill="tenpenchii", anchor="kullanicinin uzeri (yer merkezi), gok z 220-260 m", start="sk_tenpenchii kare 24", loop=True, radius_m=380.0,
    notes="Dongu (60 kare): gokte r 380 m iki katli koyu mor girdap (3 ve 5 kollu, ters doner), merkezi asagi sarkar (huni); teknik suresince (oyunda 9 sn) "
          "acik kalir, ac / kapa icin olcegi 0.2 sn'de 0 <-> 1 yap. Oyundaki gok karartmasiyla (tint) birlikte. Tenpenchii_Anime_1/2 gogu.")
def fx_tenpenchii_sky(col):
    n = 60
    sq = Seq("jubi_tenpenchii_sky", n, step=3)
    m1 = mat("M_jts_vortex1", tex_vortex("jts_vortex1", arms=3, seed=25), emit=0.6, alpha=True)
    m2 = mat("M_jts_vortex2", tex_vortex("jts_vortex2", arms=5, seed=26, c_arm=(0.20, 0.14, 0.34), c_dark=(0.05, 0.03, 0.09), c_hi=(0.42, 0.34, 0.66)), emit=0.5, alpha=True)
    for m, arms, z, R, dirn in ((m1, 3, 250.0, 380.0, 1), (m2, 5, 232.0, 300.0, -1)):
        tm = t_disk(48, 10)

        def fn(f, arms=arms, z=z, R=R, dirn=dirn, tm=tm):
            rot = dirn * (2 * math.pi / arms) * f / n
            pts = disk_pts(V(0, 0, z), 48, 10, lambda u, a: R * u, lambda u, a: -55 * (1 - u) ** 2)
            q = Quaternion(V(0, 0, 1), rot)
            c = V(0, 0, z)
            return [c + q @ (p - c) for p in pts]
        sq.add(tm, fn, m)
    return sq.build(col, loop=True)


@fx("tenpenchii_bolt", skill="tenpenchii", anchor="hedef yer (rastgele dusus noktasi)", start="her yildirim icin bir kopya (oyunda 0.45 sn on parlama)", loop=False,
    radius_m=12.0,
    notes="0-13 (0.45 sn) yerde mavi-mor titresen kivilcim cizgileri + soluk mor halka (uyari); 13-20 gokten (z 90 m) zikzak mavi-beyaz yildirim (2 kesit serit, "
          "3 dal), 16'da yol degistirir; yerde kara yanik yildiz 14-26. Tenpenchii_Anime_1/2: mavi-beyaz dallanan yildirim.")
def fx_tenpenchii_bolt(col):
    n = 26
    sq = Seq("jubi_tenpenchii_bolt", n, step=1)
    rnd = random.Random(113)
    m_b = mat("M_jtb_bolt", tex_bolt("jtb_bolt", seed=27), emit=3.0, alpha=True)
    m_sp = mat("M_jtb_spark", tex_bolt("jtb_spark", seed=28), emit=2.0, alpha=True)
    m_sc = mat("M_jtb_scorch", tex_crack("jtb_scorch", seed=29, glow=(0.30, 0.40, 0.85), hot=(0.80, 0.90, 1.0)), emit=0.8, alpha=True)
    m_wr = mat("M_jtb_warn", tex_shadow("jtb_warn", seed=30), emit=0.6, alpha=True)
    tm = t_disk(32, 3)
    sq.add(tm, lambda f: disk_pts(V(0, 0, 0.3), 32, 3, lambda u, a: (10 * ss(win(f, 0, 6)) * (1 - win(f, 13, 15)) + HIDE) * u, lambda u, a: 0.3), m_wr)
    for i in range(8):
        a = 2 * math.pi * i / 8 + rnd.uniform(-0.3, 0.3)
        seeds = [rnd.random() for _ in range(4)]
        tmr = ribbon_topo(6)

        def sp(f, a=a, seeds=seeds, i=i, tmr=tmr):
            if f > 13:
                return hidden(tmr, V(0, 0, 0))
            r2 = random.Random(int(f / 2) * 31 + i)
            L = 3 + 7 * ss(win(f, 0, 10))
            pts = jag(r2, V(math.cos(a) * 1.5, math.sin(a) * 1.5, 0.6), V(math.cos(a) * L, math.sin(a) * L, 0.6 + r2.uniform(0, 2)), 6, 1.2)
            return ribbon_pts(pts, [0.35] * 6, up=V(0, 0, 1), cross=True)
        sq.add(tmr, sp, m_sp)
    paths = []
    for v in range(2):
        r2 = random.Random(200 + v)
        top = V(r2.uniform(-18, 18), r2.uniform(-18, 18), 90)
        paths.append(jag(r2, top, V(0, 0, 0), 22, 5.0))
    branches = []
    for b in range(3):
        r2 = random.Random(300 + b)
        j = 6 + b * 4
        a = paths[0][j]
        branches.append(jag(r2, a, a + V(r2.uniform(-22, 22), r2.uniform(-22, 22), -r2.uniform(14, 30)), 8, 3.0))
    for cross in (False, True):
        tmr = ribbon_topo(22)

        def bolt(f, cross=cross, tmr=tmr):
            if f < 13 or f > 20:
                return hidden(tmr, V(0, 0, 0))
            path = paths[0] if f < 16 else paths[1]
            w = (2.4 if f in (13, 14, 16) else 1.4) * (1 - win(f, 18, 20.5)) + 0.002
            pts = grow_path(path, win(f, 12.5, 14))
            return ribbon_pts(pts, [w] * 22, up=V(1, 0.3, 0).normalized(), cross=cross)
        sq.add(tmr, bolt, m_b)
    for br in branches:
        tmr = ribbon_topo(8)

        def bf(f, br=br, tmr=tmr):
            if f < 14 or f > 18:
                return hidden(tmr, V(0, 0, 0))
            return ribbon_pts(br, [0.9 * (1 - j / 7) + 0.002 for j in range(8)], up=V(1, 0.3, 0).normalized(), cross=True)
        sq.add(tmr, bf, m_b)
    for i in range(7):
        a = 2 * math.pi * i / 7 + rnd.uniform(-0.3, 0.3)
        L = rnd.uniform(8, 16)
        pts = jag(rnd, V(0, 0, 0.4), V(math.cos(a) * L, math.sin(a) * L, 0.4), 7, 1.5)
        for p in pts:
            p.z = 0.4
        tmr = ribbon_topo(7)

        def sc(f, pts=pts, tmr=tmr):
            if f < 14:
                return hidden(tmr, V(0, 0, 0))
            w = 1.2 * ss(win(f, 14, 16)) * (1 - ss(win(f, 22, 26)))
            return ribbon_pts(grow_path(pts, ss(win(f, 14, 17))), [w * (1 - j / 6) + 0.002 for j in range(7)], up=V(0, 0, 1), cross=True)
        sq.add(tmr, sc, m_sc)
    return sq.build(col)


@fx("tenpenchii_tornado", skill="tenpenchii", anchor="hedef alanda yer; oyun hortumu gezdirir", start="sk_tenpenchii kare 24'ten itibaren (3 kopya)", loop=True,
    radius_m=32.0,
    notes="Dongu (40 kare): yerden 120 m yukselen gri-mor hortum; dipte r 8, tepede r 34 m; 16 serit helezon doner, 18 koyu tas parcasi farkli yukseklikte "
          "doner, dipte yerde kivrilan halka. Oyundaki 3.2*s yaricap / 16*s boy degerlerine gore olcekle (dip r 8 = 3.2*s). Tenpenchii_Anime_1/2 hortumu.")
def fx_tenpenchii_tornado(col):
    n = 40
    sq = Seq("jubi_tenpenchii_tornado", n, step=2)
    rnd = random.Random(115)
    m_w = mat("M_jtt_wind", tex_wind("jtt_wind", seed=31), emit=0.5, alpha=True)
    m_w2 = mat("M_jtt_wind2", tex_wind("jtt_wind2", seed=32, c=(0.48, 0.42, 0.62), c2=(0.26, 0.21, 0.36)), emit=0.4, alpha=True)
    m_rk = mat("M_jtt_rock", tex_rock("jtt_rock", seed=33))
    H = 120.0
    rad = lambda z: 8 + 26 * (z / H) ** 1.6
    NP = 20
    for i in range(16):
        z0 = rnd.uniform(0, H * 0.75); span = rnd.uniform(H * 0.25, H * 0.5); ph0 = rnd.uniform(0, 6.28); turns = rnd.uniform(0.6, 1.2)
        k_ = 1 + (i % 3)
        tmr = ribbon_topo(NP)

        def fn(f, z0=z0, span=span, ph0=ph0, turns=turns, k_=k_):
            ph = ph0 + 2 * math.pi * k_ * f / n
            path = []
            for j in range(NP):
                u = j / (NP - 1)
                z = min(H, z0 + span * u)
                a = ph + turns * 2 * math.pi * u
                r = rad(z) * (1.0 + 0.08 * math.sin(u * 9 + ph0))
                path.append(V(math.cos(a) * r, math.sin(a) * r, z))
            return ribbon_pts(path, [(1.2 + 0.05 * path[j].z) * math.sin(math.pi * j / (NP - 1)) + 0.002 for j in range(NP)], up=V(0, 0, 1))
        sq.add(tmr, fn, m_w if i % 2 else m_w2)
    for i in range(18):
        z = rnd.uniform(4, H * 0.9); ph0 = rnd.uniform(0, 6.28); k_ = 1 + (i % 2)
        tm = t_ico(1.0, 1, seed=1200 + i, jit=0.35, stretch=(1, 0.7, 0.5))
        sz = rnd.uniform(0.8, 2.6)

        def rk(f, z=z, ph0=ph0, k_=k_, sz=sz, tm=tm):
            a = ph0 + 2 * math.pi * k_ * f / n
            r = rad(z) * 1.15
            return xf(tm[0], V(math.cos(a) * r, math.sin(a) * r, z + 2 * math.sin(a * 2)), Quaternion(V(1, 1, 0).normalized(), a * 2), sz)
        sq.add(tm, rk, m_rk)
    NPr = 33
    tmr = ribbon_topo(NPr)

    def base(f):
        rot = 2 * math.pi * f / n
        path = [V(math.cos(rot + 2 * math.pi * i / (NPr - 1)) * (12 + 2 * math.sin(i * 0.9)), math.sin(rot + 2 * math.pi * i / (NPr - 1)) * (12 + 2 * math.sin(i * 0.9)), 1.0)
                for i in range(NPr)]
        return ribbon_pts(path, [2.5] * NPr, up=V(0, 0, 1), cross=True)
    sq.add(tmr, base, m_w2)
    return sq.build(col, loop=True)


@fx("tenpenchii_quake", skill="tenpenchii", anchor="hedef alanda yer", start="oyundaki her deprem vurusunda (1.5 sn'de bir)", loop=False, radius_m=60.0,
    notes="Yer yarilir: 6 zikzak yarik (icinde mor-lila parlak cizgi) merkezden 60 m'ye 0-12 kosar; yarik kenarlarinda 12 yassi kaya levhasi 8-20 egilip kalkar, "
          "34-45 geri batar; yariklar 34-45 kapanir. Toz yok.")
def fx_tenpenchii_quake(col):
    n = 45
    sq = Seq("jubi_tenpenchii_quake", n, step=1)
    rnd = random.Random(117)
    m_cr = mat("M_jtq_crack", tex_crack("jtq_crack", seed=34), emit=1.2, alpha=True)
    m_rk = mat("M_jtq_slab", tex_rock("jtq_slab", seed=35))
    cracks = []
    for i in range(6):
        a = 2 * math.pi * i / 6 + rnd.uniform(-0.25, 0.25)
        L = rnd.uniform(40, 60)
        pts = jag(rnd, V(0, 0, 0.3), V(math.cos(a) * L, math.sin(a) * L, 0.3), 14, 4.0)
        for p in pts:
            p.z = 0.3
        cracks.append(pts)
        tmr = ribbon_topo(14)

        def cr(f, pts=pts):
            g = ss(win(f, 0, 12))
            w = 2.6 * (1 - ss(win(f, 34, 45))) + 0.002
            return ribbon_pts(grow_path(pts, g), [w * (1 - 0.7 * j / 13) for j in range(14)], up=V(0, 0, 1), cross=True)
        sq.add(tmr, cr, m_cr)
    for i in range(12):
        c = cracks[i % 6]
        j = rnd.randint(2, 10)
        p = c[j]
        d = (c[j + 1] - c[j - 1]).normalized()
        side = V(-d.y, d.x, 0) * (1 if i % 2 else -1)
        pos = p + side * rnd.uniform(3.0, 5.0)
        tm = t_ico(1.0, 1, seed=1300 + i, jit=0.25, stretch=(4.5, 3.0, 0.9))
        yaw = math.atan2(d.y, d.x)
        tilt = rnd.uniform(0.35, 0.7)

        def slab(f, pos=pos, side=side, yaw=yaw, tilt=tilt, tm=tm, j=j):
            k = ss(win(f, 8 + j * 0.6, 18 + j * 0.6)) * (1 - ss(win(f, 34, 45)))
            q = Quaternion(V(-side.y, side.x, 0).normalized(), -tilt * k) @ Quaternion(V(0, 0, 1), yaw)
            return xf(tm[0], pos + V(0, 0, -0.9 + 2.2 * k), q, 1.0 if f >= 8 + j * 0.6 else HIDE)
        sq.add(tm, slab, m_rk)
    return sq.build(col)


# ====================================================================== YAKIN DOVUS
@fx("claw_shock", skill="melee", anchor="vurus noktasi (yer, pencenin degdigi yer), yerel +Y = supurme yonu", start="swipe_l/swipe_r kare 18, slam kare 16",
    loop=False, radius_m=30.0,
    notes="Dort kizil-kara pence izi (yay, r 30 m, 110 derece) 0-5 arasi soldan saga cizilir ve 5-14 incelir; yerde 4 kara-mor yarik; kucuk kaya kiymiklari. "
          "Oyundaki BijuJubiFX.shock yerine.")
def fx_claw_shock(col):
    n = 18
    sq = Seq("jubi_claw_shock", n, step=1)
    rnd = random.Random(119)
    m_sl = mat("M_jcs_slash", tex_stream("jcs_slash", seed=36, c_in=VOID, c_mid=BLOOD, c_edge=(1.0, 0.45, 0.55)), emit=1.4, alpha=True)
    m_cr = mat("M_jcs_crack", tex_crack("jcs_crack", seed=37, glow=(0.75, 0.10, 0.30), hot=(1.0, 0.55, 0.65)), emit=1.0, alpha=True)
    m_rk = mat("M_jcs_rock", tex_rock("jcs_rock", seed=38))
    NP = 20
    for k in range(4):
        z = 3 + 3.2 * k; R = 30 - 1.5 * k
        tmr = ribbon_topo(NP)

        def sl(f, z=z, R=R, k=k):
            g = ss(win(f, k * 0.6, 5 + k * 0.6))
            thin = 1 - ss(win(f, 5, 14))
            path = []
            for j in range(NP):
                u = j / (NP - 1)
                a = math.radians(-55 + 110 * u)
                path.append(V(-math.sin(a) * R, math.cos(a) * R - R + 12, z + 2.5 * math.sin(math.pi * u)))
            return ribbon_pts(grow_path(path, g), [1.3 * thin * math.sin(math.pi * j / (NP - 1)) ** 0.6 + 0.002 for j in range(NP)], up=V(0, 1, 0), cross=True)
        sq.add(tmr, sl, m_sl)
    for k in range(4):
        x = (k - 1.5) * 3.5
        pts = jag(rnd, V(x, 0, 0.3), V(x + rnd.uniform(-3, 3), 22, 0.3), 8, 1.2)
        for p in pts:
            p.z = 0.3
        tmr = ribbon_topo(8)

        def cr(f, pts=pts):
            return ribbon_pts(grow_path(pts, ss(win(f, 0, 6))), [1.2 * (1 - j / 7) * (1 - ss(win(f, 10, 18))) + 0.002 for j in range(8)], up=V(0, 0, 1), cross=True)
        sq.add(tmr, cr, m_cr)
    for i in range(14):
        p0 = V(rnd.uniform(-8, 8), rnd.uniform(2, 20), 0.5)
        v0 = V(rnd.uniform(-8, 8), rnd.uniform(6, 16), rnd.uniform(10, 20))
        tm = t_ico(1.0, 0, seed=1400 + i, jit=0.3)
        sz = rnd.uniform(0.5, 1.2)
        spin = V(rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1)) * 8
        sq.add(tm, lambda f, tm=tm, p0=p0, v0=v0, sz=sz, spin=spin: rock_arc(tm, p0, v0, 1, sz, f, spin, life=6, sink=6), m_rk)
    return sq.build(col)


# ====================================================================== sahne anlatimlari (kaynak olmayan teknikler)
STORIES = {
    "jubi_gowan": """# Jubi Gowan - sahne anlatimi (kaynak gorsel yok)
On Kuyruk sag kolunu goge kaldirir, govdesi kalkar, tek gozu yukari bakar. Hedefin uzerinde
gok kararir; yerde koyu bir golge belirir ve kenarinda kizil bir cizgi titrer (0.55 sn uyari).
Bulutlarin arasindan On Kuyruk'un KENDI kolunun dev bir kopyasi - ayni bej-gri ten, ayni koyu
lif catlaklari, ayni fildisi tirnaklar - yumruk halinde asagi iner. Hiz giderek artar; yumruk
yere degdigi an yer coker: koyu mor bir sok halkasi disa kosar, kaya parcalari havaya savrulur,
mor isinsal yarikli bir krater acilir. Kol bir an orada kalir, sonra goge geri cekilir.
Toz bulutu yok; agirlik kolun kendisinden ve yerin cokmesinden okunur.""",
    "biju_hoko": """# Biju Hoko - sahne anlatimi (kaynak gorsel yok)
On Kuyruk derin nefes alir: gogsu ve gogus loblari siser, basi yukari kalkar. Sonra basini one
indirip dev agzini dikey oval acar ve kukrer. Ses, gorunur bir koni halinde one firlar: ust uste
binen yari saydam koyu mor halkalar, on kenarlari lila cizgiyle, agizdan uzaklastikca genisler.
Koni yuzeyinde ince hiz cizgileri akar. Dalganin altindaki yer patlar: kaya kumeleri sirayla
havaya firlar, sanki gorunmez bir sabanla surulmus gibi. 110 m'de dalga soner.
Duman / toz yok; sok halkalari ve firlayan kaya.""",
    "bijudama_rendan": """# Bijudama Rendan - sahne anlatimi (kaynak gorsel yok)
On kuyruk basin uzerinde kavislenir, agiz onunde kucuk bir kizil-siyah top hizla toplanir.
Bas once sola, one vurur: agiz onunde sekiz kizil-kara diken yildiz gibi acilir, kara bir halka
ice cokerek topu firlatir. Govde geri teper. Iki kez daha - ortaya, saga - her atista ayni
patlama. Uc top art arda farkli noktalara duser; her biri kisa mor parlama, kara kubbe ve kizil
kenar seritle cokup krater birakir (bijudama_blast, 0.6 olcek).""",
}


# ====================================================================== cikis
def build(only=None):
    if os.path.exists(BLEND):
        measure_tail_tips()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for d in (FXDIR, TMP, os.path.join(TMP, "tex")):
        os.makedirs(d, exist_ok=True)
    for k, txt in STORIES.items():
        with open(os.path.join(FXDIR, "%s_story.md" % k), "w", encoding="utf8") as fh:
            fh.write(txt)
    sc = bpy.context.scene; sc.render.fps = FPS
    col = bpy.data.collections.new("fx"); sc.collection.children.link(col)
    info_path = os.path.join(FXDIR, "jubi_fx.json")
    allinfo = json.load(open(info_path, encoding="utf8")) if os.path.exists(info_path) else {}
    for name, (fn, info) in FX.items():
        if only and name not in only.split(","):
            continue
        ob = fn(col)
        p = os.path.join(FXDIR, "jubi_%s.glb" % name)
        P.export_obj(ob, p)
        nv = len(ob.data.vertices); nt = sum(len(pp.vertices) - 2 for pp in ob.data.polygons)
        nk = len(ob.data.shape_keys.key_blocks) - 1
        mats = list(ob.data.materials)
        d = dict(info); d.update({"glb": "fx/jubi_%s.glb" % name, "frames": ob["fx_frames"], "sec": round(ob["fx_frames"] / FPS, 3), "loop": bool(ob["fx_loop"]),
                                  "verts": nv, "tris": nt, "morph_keys": nk, "materials": [m.name for m in mats],
                                  "transparent_materials": [m.name for m in mats if m.blend_method == 'BLEND'],
                                  "cast_shadow": False, "scale_ref_head_top_m": HEAD_TOP, "mouth_bone_rest_m": list(MOUTH),
                                  "rim_color": ([[round(float(c), 3) for c in m["rim_color"]] for m in mats if "rim_color" in m][:1] or [None])[0],
                                  "size_mb": round(os.path.getsize(p) / 1e6, 2)})
        allinfo[name] = d
        print("FX_OK", name, nv, nt, nk, d["size_mb"], "MB")
    with open(info_path, "w", encoding="utf8") as fh:
        json.dump(allinfo, fh, indent=1, ensure_ascii=False)


# (aksiyon, efekt basi karesi (aksiyon karesi), yer, efekt kareleri, kamera)
SHOW = {
    "bijudama_charge": ("sk_jubi_bijudama", 0, "mouth", (12, 30, 50, 60), "q34"),
    "bijudama_shot": ("sk_jubi_bijudama", 64, ("mouth_fly", 30), (0, 6, 12), "q34"),
    "bijudama_blast": (None, 0, ("target", 230), (2, 8, 16, 30, 44, 80), "far"),
    "rendan_muzzle": ("sk_bijudama_rendan", 30, "mouth", (1, 3, 6, 10), "q34"),
    "hoko_wave": ("sk_biju_hoko", 16, "mouth", (4, 10, 18, 28), "side_wide"),
    "shinju_root": ("sk_shinju_ne", 18, ("ground", 56), (6, 16, 34, 60, 110), "q34_wide"),
    "shinju_bloom": ("sk_shinju_ne", 18, ("ground", 0), (4, 12, 30, 70), "q34_wide"),
    "gowan_mark": ("sk_jubi_gowan", 6, ("target", 120), (4, 10, 15), "far"),
    "gowan_arm": ("sk_jubi_gowan", 6, ("target", 120), (4, 10, 16, 24, 44, 70), "far_high"),
    "tenpenchii_sky": ("sk_tenpenchii", 24, ("ground", 0), (0, 20, 40), "sky"),
    "tenpenchii_bolt": ("sk_tenpenchii", 30, ("target", 120), (6, 13, 14, 17, 22), "far"),
    "tenpenchii_tornado": ("sk_tenpenchii", 30, ("target", 150), (0, 10, 20, 30), "far_high"),
    "tenpenchii_quake": ("sk_tenpenchii", 30, ("target", 110), (4, 12, 22, 40), "far"),
    "claw_shock": ("swipe_r", 18, ("target_xy", (-30, 52)), (1, 4, 8, 14), "q34_wide"),
}


def render(only=None):
    bpy.ops.wm.open_mainfile(filepath=BLEND)
    sys.argv = [sys.argv[0]]
    import jubi as S
    arm = bpy.data.objects["Jubi_rig"]
    if arm.animation_data:
        for t in arm.animation_data.nla_tracks:
            t.mute = True
    S.toonify()
    sc, co = G.render_setup()
    sc.render.resolution_x, sc.render.resolution_y = 800, 600
    sc.eevee.taa_render_samples = 8
    sc.camera.data.clip_end = 4000
    sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0.42, 0.52, 0.66, 1)
    S.SG.matte_ground()
    g = bpy.data.objects.get("_ground")
    if g:
        g.scale = (20, 20, 1)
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
    camp = {"q34": ((-150, 175, 85), (0, 40, 44)), "q34_wide": ((-190, 190, 110), (0, 30, 20)), "side_wide": ((-260, 80, 80), (0, 90, 30)),
            "sky": ((-260, -260, 40), (0, 0, 120))}
    for name, ob in objs.items():
        act, f0, where, frames, cam = SHOW[name]
        ob.hide_render = False
        for fe in frames:
            if act and act in bpy.data.actions:
                S.set_action(arm, act, min(f0 + fe, int(bpy.data.actions[act].frame_range[1])))
            else:
                S.set_action(arm, "idle", 0)
            pose = {pb.name: (pb.rotation_quaternion.copy(), pb.location.copy(), pb.scale.copy()) for pb in arm.pose.bones}
            arm.animation_data.action = None
            for pb in arm.pose.bones:
                q, l, s_ = pose[pb.name]; pb.rotation_quaternion = q; pb.location = l; pb.scale = s_
            sc.frame_set(fe)
            bpy.context.view_layer.update()
            mw = arm.matrix_world
            mouth = mw @ arm.pose.bones["mouth"].head
            mq = (mw.to_quaternion() @ arm.pose.bones["head"].matrix.to_quaternion() @ arm.data.bones["head"].matrix_local.to_quaternion().inverted())
            ob.rotation_mode = 'QUATERNION'
            ob.rotation_quaternion = Quaternion()
            if where == "mouth":
                ob.location = mouth
                ob.rotation_quaternion = mq
            elif where[0] == "mouth_fly":
                d = V(0, 1, -0.32).normalized()
                ob.location = mouth + d * (where[1] + 120.0 * fe / FPS)
                ob.rotation_quaternion = V(0, 1, 0).rotation_difference(d)
            elif where[0] == "target_xy":
                ob.location = V(where[1][0], where[1][1], 0)
            else:
                ob.location = V(0, where[1], 0)
            bpy.context.view_layer.update()
            cl, ct = camp.get(cam, ((0, 0, 0), (0, 0, 0)))
            if cam in ("far", "far_high"):
                ty = where[1]
                cl, ct = {"far": ((-170, ty + 60, 70), (0, ty - 20, 18)), "far_high": ((-230, ty + 40, 120), (0, ty - 30, 50))}[cam]
            G.shoot(sc, co, os.path.join(TMP, "render", "%s_%03d.png" % (name, fe)), cl, ct, 30)
        ob.hide_render = True
    print("FX_RENDER_OK")


def compose():
    from PIL import Image, ImageDraw
    os.makedirs(SHOTS, exist_ok=True)
    info = json.load(open(os.path.join(FXDIR, "jubi_fx.json"), encoding="utf8"))
    REF = {"jubi_bijudama": ["Ten-Tails__Shinju_Bijudama.png", "Ten-Tails__Bijudama_flick.png"], "shinju_ne": ["Ten-Tails__Ten-Tails_cages_the_Alliance.png"],
           "tenpenchii": ["Tenpenchii__Tenpenchii_Anime_1.png", "Tenpenchii__Tenpenchii_Anime_2.png"], "jubi_gowan": [], "biju_hoko": [],
           "bijudama_rendan": ["Ten-Tails__Shinju_Bijudama.png"], "melee": ["../vid/storm/hi_13.jpg"]}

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
        out = os.path.join(SHOTS, "jubi_teknik_%s.png" % sk)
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
