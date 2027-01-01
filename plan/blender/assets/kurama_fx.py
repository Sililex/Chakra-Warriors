"""Kurama (Kyubi) teknik efektleri - her teknik kendi Blender agi + kendi boyali dokusu (hazir efekt yok).

Altyapi shukaku_fx'ten (Seq sekil anahtari dizisi, ag sablonlari, malzeme kurucu, glb cikisi); her efektin sekli, hareketi ve dokusu
burada sifirdan. Kaynaklar refs/bijuu/kurama (Kurama_forming_Bijuudama, Kurama_Accumulating_Energy, Kurama's_power, Kurama_Vs_Golem,
Hashirama_vs_Madara, Naruto_vs._Madara's_dragon + Storm 4 kareleri); kaynagi olmayanlar icin once kurama_<teknik>_story.md (STORIES).
Renk dili: Kurama chakrasi = turuncu-kirmizi alev dilimli (3 ton cel), koyu kirmizi kenar, siyah-mor Bijudama; BEYAZ / GRI toz yok.

Calistir:  blender -b --python plan/blender/assets/kurama_fx.py -- build [ad,ad]
           blender -b --python plan/blender/assets/kurama_fx.py -- render [ad,ad]
           python plan/blender/assets/kurama_fx.py compose
Eksen: Blender Z yukari, +Y ileri (agiz / atis yonu). Birim: Kurama modelinin metresi. Kare hizi 30.
"""
import math, os, sys, random, json

ROOT_DIR = r"D:\Naruto 3D Game"
GLBDIR = os.path.join(ROOT_DIR, "_tmp", "assets", "glb", "kurama")
FXDIR = os.path.join(GLBDIR, "fx")
TMP = os.path.join(ROOT_DIR, "_tmp", "kurama", "fx")
REFS = os.path.join(ROOT_DIR, "refs", "bijuu", "kurama")
SHOTS = os.path.join(ROOT_DIR, "Ekran görüntüleri", "2026-12-17", "kurama")
BLEND = os.path.join(GLBDIR, "kurama.blend")
FPS = 30
HEAD_TOP = 40.0
try:
    HEAD_TOP = float(json.load(open(os.path.join(GLBDIR, "kurama_info.json"), encoding="utf8"))["height_head_top_m"])
except Exception:
    pass

try:
    import bpy, bmesh
    from mathutils import Vector, Quaternion
    HAVE_BPY = True
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import gedo_mazo as G
    import shukaku_fx as SF          # yalniz altyapi; efektleri kullanilmaz
except ImportError:
    HAVE_BPY = False

if HAVE_BPY:
    V = SF.V; ss = SF.ss; win = SF.win
    t_ico, t_grid, t_sphere, xf = SF.t_ico, SF.t_grid, SF.t_sphere, SF.xf
    ribbon_pts, ribbon_topo, rnd_dir = SF.ribbon_pts, SF.ribbon_topo, SF.rnd_dir
    mat, mat_rim, _noise2, save_png = SF.mat, SF.mat_rim, SF._noise2, SF.save_png

RIM_KURAMA = (1.0, 0.42, 0.10)
OR_HI = (1.0, 0.78, 0.30)
OR = (1.0, 0.48, 0.10)
RED = (0.82, 0.12, 0.05)
RED_D = (0.38, 0.03, 0.03)


def T(name):
    return os.path.join(TMP, "tex", name + ".png")


def _grid(T_):
    import numpy as np
    return np.meshgrid(np.arange(T_) / T_, np.arange(T_) / T_, indexing='ij')


# ====================================================================== Kurama'nin kendi dokulari
def tex_swirl(name, seed=3, T_=256):
    """Kurama_forming_Bijuudama: siyah-mor top, yuzeyinde kutuplardan akan koyu eflatun spiral kollar + ince kirmizi damar"""
    import numpy as np
    y, x = _grid(T_)
    w = _noise2(x, y, 5, seed) * 0.6
    arm = np.sin((x * 6 + y * 5 + w) * 2 * math.pi)
    col = np.ones((T_, T_, 3)) * np.array((0.07, 0.03, 0.10))
    col = np.where((arm > 0.35)[..., None], np.array((0.22, 0.08, 0.30)), col)
    col = np.where((arm > 0.82)[..., None], np.array((0.40, 0.16, 0.48)), col)
    vein = np.abs(np.sin((x * 3 - y * 7 + w * 1.4) * 2 * math.pi)) < 0.05
    col = np.where(vein[..., None], np.array((0.62, 0.10, 0.12)), col)
    img = np.ones((T_, T_, 4), dtype=np.float32); img[..., :3] = col
    return save_png(T(name), img)


def tex_flame(name, seed=5, T_=256, alpha=True, dark_edge=True):
    """Kurama chakrasi: v boyunca kok (v=0) sari-turuncu -> uc (v=1) kirmizi, alev dilli kenar, 3 cel tonu; alfa 2 basamak"""
    import numpy as np
    y, x = _grid(T_)      # y = u (genislik), x = v (boy)
    n = _noise2(y, x, 6, seed) * 0.6 + _noise2(y, x, 14, seed + 1) * 0.4
    edge = np.abs(y - 0.5) * 2
    tongue = 0.92 - 0.55 * x + 0.28 * (n - 0.5) + 0.12 * np.sin(y * 18 + x * 6)
    inside = edge < tongue
    lvl = edge / np.maximum(tongue, 1e-3)
    col = np.ones((T_, T_, 3)) * np.array(OR)
    col = np.where((lvl < 0.45 - 0.2 * x)[..., None], np.array(OR_HI), col)
    col = np.where((lvl > 0.78)[..., None], np.array(RED), col)
    if dark_edge:
        col = np.where((lvl > 0.93)[..., None], np.array(RED_D), col)
    a = np.where(inside, 0.92, 0.0) if alpha else np.ones_like(x)
    a = np.where(inside & (x > 0.8), 0.5, a) if alpha else a
    img = np.ones((T_, T_, 4), dtype=np.float32); img[..., :3] = col; img[..., 3] = a
    return save_png(T(name), img)


def tex_cloak(name, seed=7, T_=256, a=0.72):
    """chakra kolu / pence (Kurama's_power, Kurama_Vs_Golem): yari saydam kirmizi-turuncu, icinde kabarcikli koyu kirmizi hucreler"""
    import numpy as np
    y, x = _grid(T_)
    n = _noise2(x, y, 9, seed) * 0.7 + _noise2(x, y, 22, seed + 1) * 0.3
    col = np.ones((T_, T_, 3)) * np.array(OR)
    col = np.where((n > 0.6)[..., None], np.array(OR_HI), col)
    col = np.where((n < 0.36)[..., None], np.array(RED), col)
    al = np.where(n < 0.36, min(1.0, a + 0.15), a)
    img = np.ones((T_, T_, 4), dtype=np.float32); img[..., :3] = col; img[..., 3] = al
    return save_png(T(name), img)


def tex_streak(name, tint, seed=3, T_=256, lines=5, a_hi=0.9, core=None):
    """sok / hiz seridi: u boyunca ince alev cizgileri, uclari saydam; core verilirse cizgi ortasi acik ton"""
    import numpy as np
    y, x = _grid(T_)
    w = _noise2(x, y, 4, seed)
    s_ = np.abs(np.sin((y * lines + w * 0.8) * math.pi))
    c = np.clip(1 - s_ / 0.5, 0, 1)
    fade = np.sin(np.clip(x, 0, 1) * math.pi) ** 0.6 * np.sin(np.clip(y, 0, 1) * math.pi) ** 0.4
    a = np.where(c * fade > 0.25, a_hi, np.where(c * fade > 0.08, a_hi * 0.45, 0.0))
    col = np.ones((T_, T_, 3)) * np.array(tint)
    if core is not None:
        col = np.where((c * fade > 0.6)[..., None], np.array(core), col)
    img = np.ones((T_, T_, 4), dtype=np.float32); img[..., :3] = col; img[..., 3] = a
    return save_png(T(name), img)


def tex_solid2(name, base, hi, T_=32):
    import numpy as np
    y, x = _grid(T_)
    col = np.where((y > 0.55)[..., None], np.array(hi), np.array(base)) * np.ones((T_, T_, 3))
    img = np.ones((T_, T_, 4), dtype=np.float32); img[..., :3] = col
    return save_png(T(name), img)


def tex_earth(name, base, dark, light, seed=1, T_=128):
    import numpy as np
    y, x = _grid(T_)
    n = _noise2(x, y, 8, seed) * 0.6 + _noise2(x, y, 20, seed + 1) * 0.4
    col = np.where((n > 0.64)[..., None], np.array(light), np.where((n < 0.36)[..., None], np.array(dark), np.array(base)))
    img = np.ones((T_, T_, 4), dtype=np.float32); img[..., :3] = col
    return save_png(T(name), img)


def tex_blade(name, T_=256):
    """Bijuu Rasenshuriken kanadi: ic kenar beyaz-sari cekirdek cizgisi, dis tarafa turuncu, ucta kirmizi; ruzgar cizgileri"""
    import numpy as np
    y, x = _grid(T_)      # y: kanat enine (0 ic, 1 dis kenar), x: boy
    w = _noise2(x, y, 6, 11)
    lines = np.abs(np.sin((y * 7 + x * 2 + w) * math.pi)) < 0.25
    col = np.ones((T_, T_, 3)) * np.array(OR)
    col = np.where((y < 0.18)[..., None], np.array((1.0, 0.95, 0.70)), col)
    col = np.where(lines[..., None], np.array(OR_HI), col)
    col = np.where((x > 0.8)[..., None], np.array(RED), col)
    a = np.where(y < 0.9 - 0.4 * x ** 2, 0.85, 0.0)
    img = np.ones((T_, T_, 4), dtype=np.float32); img[..., :3] = col; img[..., 3] = a
    return save_png(T(name), img)


def tex_crack(name, T_=128):
    """yer catlagi seridi: ortada parlak turuncu-sari kor, kenarda koyu kirmizi, dis kenar kahve toprak"""
    import numpy as np
    y, x = _grid(T_)
    d = np.abs(y - 0.5) * 2
    col = np.ones((T_, T_, 3)) * np.array((0.26, 0.17, 0.12))
    col = np.where((d < 0.6)[..., None], np.array(RED_D), col)
    col = np.where((d < 0.35)[..., None], np.array(OR), col)
    col = np.where((d < 0.14)[..., None], np.array(OR_HI), col)
    img = np.ones((T_, T_, 4), dtype=np.float32); img[..., :3] = col
    return save_png(T(name), img)


# ====================================================================== yardimcilar
def frame_of(fwd, up=None):
    f = fwd.normalized()
    u = up or V(0, 0, 1)
    r = f.cross(u)
    if r.length < 1e-4:
        r = f.cross(V(1, 0, 0))
    r.normalize()
    return r, f, r.cross(f).normalized()


def t_tube(nu, nv):
    """halka x boy izgarasi (kapali tup): (nv+1) halka, her halka nu+1 kose (dikis)"""
    return t_grid(nu, nv)


def tube_pts(path, radii, nu):
    out = []
    n = len(path)
    for j in range(n):
        a = path[max(0, j - 1)]; b = path[min(n - 1, j + 1)]
        Tg = (b - a); Tg = Tg.normalized() if Tg.length > 1e-6 else V(0, 1, 0)
        r, f, u = frame_of(Tg, V(0, 0, 1) if abs(Tg.z) < 0.95 else V(1, 0, 0))
        for i in range(nu + 1):
            a_ = 2 * math.pi * i / nu
            out.append(path[j] + (r * math.cos(a_) + u * math.sin(a_)) * radii[j])
    return out


def flame_tongue(c, d, ln, wd, side):
    """alev dili karti: c kok, d yon, uzunluk, genislik (ribbon 6)"""
    path = [c + d * (ln * j / 5) for j in range(6)]
    return ribbon_pts(path, [wd * (1 - (j / 5) ** 1.4) + 0.001 for j in range(6)], up=side)


FX = {}


def fx(name, **info):
    def deco(fn):
        FX[name] = (fn, info)
        return fn
    return deco


# ---------------------------------------------------------------- BIJUDAMA (Kurama_forming_Bijuudama, Kurama_Accumulating_Energy)
@fx("bijudama_charge", skill="bijudama", anchor="mouth", start="bijudama aksiyonu kare 0", loop=False, radius_m=8.0,
    notes="Kurama_forming_Bijuudama: agzin 9 m onunde siyah-mor SPIRAL kollu top (r 8 m, kare 6-60); her yonden kirmizi ve mavi chakra "
          "taneleri (kanonik pozitif / negatif) donerek degil kirik zikzaklarla topa atlar; topun cevresinde 7 turuncu alev dili yalar "
          "(chakra kaynamasi). 64-72 sikisir (r 3), 72-80 agza yutulur. Cekirdek malzemesi M_kuramabd_core (rim_color turuncu)")
def fx_bijudama_charge(col):
    n = 96
    sq = SF.Seq("kurama_bijudama_charge", n)
    rnd = random.Random(901)
    m_c = mat_rim("M_kuramabd_core", tex_swirl("kuramabd_core"), rim=RIM_KURAMA, emit=1.0, rim_strength=1.8)
    m_r = mat("M_kuramabd_red", tex_solid2("kuramabd_red", (0.85, 0.10, 0.08), (1.0, 0.45, 0.35)), emit=1.6)
    m_b = mat("M_kuramabd_blue", tex_solid2("kuramabd_blue", (0.18, 0.30, 0.95), (0.55, 0.75, 1.0)), emit=1.6)
    m_f = mat("M_kuramabd_lick", tex_flame("kuramabd_lick", seed=21), emit=2.0, alpha=True)
    C = V(0, 9, 0)
    tm = t_ico(1, 3, seed=1, jit=0.0)

    def gsz(f):
        g = ss(win(f, 6, 60)) * 8.0
        return g * (1 - 0.62 * ss(win(f, 64, 72))) * (1 - ss(win(f, 72, 80))) + 0.001

    def cen(f):
        return C * (1 - ss(win(f, 72, 80))) + V(0, 0.8, 0)

    def core(f):
        q = Quaternion(V(0.2, 0.3, 1).normalized(), f * 0.11)
        return [cen(f) + q @ (v * gsz(f)) for v in tm[0]]
    sq.add(tm, core, m_c)
    for i in range(48):
        d = rnd_dir(rnd, 3.0); r0 = rnd.uniform(14, 28); t0 = rnd.uniform(0, 50); dur = rnd.uniform(12, 20)
        sz = rnd.uniform(0.5, 1.1); zz = rnd_dir(rnd, 3.2)
        tmb = t_ico(1, 0, seed=40 + i, jit=0.2)

        def fn(f, d=d, r0=r0, t0=t0, dur=dur, sz=sz, zz=zz, tmb=tmb):
            k = win(f, t0, t0 + dur)
            if f < t0 or k >= 1 or f > 66:
                return xf(tmb[0], C, scale=0.001)
            kk = math.floor(k * 4) / 4 + ss((k * 4) % 1) / 4       # kirik zikzak: 4 atlayis
            r = r0 * (1 - kk) + 7.4 * kk
            p = C + d * r + zz * 2.0 * math.sin(kk * 4 * math.pi)
            return xf(tmb[0], p, scale=sz)
        sq.add(tmb, fn, m_r if i % 2 else m_b)
    for i in range(7):
        a0 = 2 * math.pi * i / 7; tmr = ribbon_topo(6)

        def fn(f, a0=a0, i=i):
            g = gsz(f); c = cen(f)
            a = a0 + f * 0.09
            d = V(math.cos(a), 0.25 * math.sin(f * 0.3 + i), math.sin(a)).normalized()
            base = c + d * g * 0.9
            tip = (d + V(0, 0, 0.6)).normalized()
            return flame_tongue(base, tip, g * (0.9 + 0.3 * math.sin(f * 0.5 + i)), g * 0.35, V(0, 1, 0))
        sq.add(tmr, fn, m_f)
    return sq.build(col)


@fx("bijudama_shot", skill="bijudama", anchor="mouth -> hedef", start="bijudama aksiyonu kare 95", loop=True, radius_m=8.0, speed_mps=130,
    notes="ucan top (dongu): spiral kollu siyah-mor cekirdek (r 8 m, doner) + cevresinde iki ters donen ince kirmizi chakra halkasi + "
          "arkada 8 uzun turuncu alev dili (kuyruklu yildiz). Oneri hiz 130 m/s")
def fx_bijudama_shot(col):
    n = 20
    sq = SF.Seq("kurama_bijudama_shot", n, step=2)
    m_c = mat_rim("M_kuramabds_core", tex_swirl("kuramabds_core", seed=9), rim=RIM_KURAMA, emit=1.0, rim_strength=1.8)
    m_ring = mat("M_kuramabds_ring", tex_streak("kuramabds_ring", RED, seed=3, lines=2, core=OR_HI), emit=2.0, alpha=True)
    m_t = mat("M_kuramabds_trail", tex_flame("kuramabds_trail", seed=31), emit=2.0, alpha=True)
    tm = t_ico(1, 3, seed=2, jit=0.0)
    sq.add(tm, lambda f: [Quaternion(V(0, 1, 0), 2 * math.pi * f / n) @ (v * 8.0) for v in tm[0]], m_c)
    for k, (ax, sp) in enumerate(((V(1, 0.2, 0.3), 1), (V(-0.3, 0.2, 1), -1))):
        tg = t_grid(40, 1)
        ax = ax.normalized()
        b1 = ax.cross(V(0, 1, 0)).normalized(); b2 = ax.cross(b1)

        def fn(f, b1=b1, b2=b2, sp=sp, ax=ax):
            out = []
            for j in range(2):
                for i in range(41):
                    a = 2 * math.pi * i / 40 + sp * 2 * math.pi * f / n
                    r = 10.5 + (j - 0.5) * 1.6
                    out.append((b1 * math.cos(a) + b2 * math.sin(a)) * r)
            return out
        sq.add(tg, fn, m_ring)
    for i in range(8):
        a0 = 2 * math.pi * i / 8; tmr = ribbon_topo(10)

        def fn(f, a0=a0, i=i):
            ph = 2 * math.pi * f / n
            path = []; ws = []
            for j in range(10):
                u = j / 9
                a = a0 + 0.4 * u + 0.15 * math.sin(ph * 2 + u * 5 + i)
                r = 6.0 * (1 - u) + 2.0
                path.append(V(math.cos(a) * r, -u * 40 - 2, math.sin(a) * r))
                ws.append(3.0 * (1 - u) ** 0.8 + 0.05)
            return ribbon_pts(path, ws, up=V(math.cos(a0 + 1.57), 0, math.sin(a0 + 1.57)))
        sq.add(tmr, fn, m_t)
    return sq.build(col, loop=True)


@fx("bijudama_blast", skill="bijudama", anchor="carpma noktasi (yer)", start="top hedefe carptiginda", loop=False, radius_m=40.0,
    notes="0-4 kisa turuncu-sari parlama (dort kollu alev yildizi); 2-26 kubbe: ici siyah-mor, orta katman kirmizi, dis katman turuncu alev "
          "topaklari (R 40 m), 40-70 kubbe yere coker; 3-30 yerde kirmizi-turuncu ates halkasi (r 85 m); kor parlayan 14 yer catlagi "
          "(dis yone, 20-80 soner); koyu kahve toprak kabarmalari + 70 kaya; 30 m krater. BEYAZ / GRI toz YOK. Hasar yaricapi oneri 36 m")
def fx_bijudama_blast(col):
    n = 90
    sq = SF.Seq("kurama_bijudama_blast", n)
    rnd = random.Random(931)
    m_in = mat("M_kuramabdb_in", tex_swirl("kuramabdb_in", seed=12), emit=1.4)
    m_mid = mat("M_kuramabdb_mid", tex_cloak("kuramabdb_mid", seed=13, a=0.8), emit=1.8, alpha=True)
    m_out = mat("M_kuramabdb_out", tex_flame("kuramabdb_out", seed=14), emit=2.0, alpha=True)
    m_fl = mat("M_kuramabdb_flash", tex_flame("kuramabdb_flash", seed=15), emit=3.0, alpha=True)
    m_sh = mat("M_kuramabdb_ring", tex_streak("kuramabdb_ring", OR, seed=16, lines=3, core=OR_HI), emit=1.8, alpha=True)
    m_ck = mat("M_kuramabdb_crack", tex_crack("kuramabdb_crack"), emit=1.4)
    m_d = mat("M_kuramabdb_earth", tex_earth("kuramabdb_earth", (0.36, 0.26, 0.18), (0.22, 0.15, 0.10), (0.46, 0.34, 0.24), seed=18))
    m_rk = mat("M_kuramabdb_rock", tex_earth("kuramabdb_rock", (0.30, 0.25, 0.22), (0.18, 0.14, 0.12), (0.40, 0.33, 0.28), seed=20))
    m_cr = mat("M_kuramabdb_crater", tex_earth("kuramabdb_crater", (0.20, 0.13, 0.10), (0.12, 0.08, 0.06), (0.30, 0.20, 0.14), seed=21))
    R = 40.0

    def grow(f):
        return 1 - (1 - win(f, 2, 26)) ** 2.4
    for k in range(4):
        tmr = ribbon_topo(6); a = k * math.pi / 2 + math.pi / 4

        def fn(f, a=a):
            e = (1 - win(f, 0, 5)) if f <= 5 else 0.0
            d = V(math.cos(a), 0, math.sin(a))
            return flame_tongue(V(0, 0, 12), d, 50 * (0.5 + 0.5 * win(f, 0, 2)), 6 * e + 0.001, V(0, 1, 0))
        sq.add(tmr, fn, m_fl)
    tiers = ((12, 0.35, (10, 14), m_in, 0.0), (18, 0.75, (7, 10), m_mid, 0.05), (24, 1.0, (5, 8), m_out, 0.12))
    for ti, (cnt, rf, rr_, m, lag) in enumerate(tiers):
        for i in range(cnt):
            d = rnd_dir(rnd, 1.5, V(0, 0, 1)); d.z = abs(d.z) * 0.85 + 0.1; d.normalize()
            rr = rnd.uniform(*rr_); ph = rnd.uniform(0, 6.28)
            tm = t_ico(1, 2, seed=100 + ti * 50 + i, jit=0.1)

            def fn(f, d=d, rr=rr, ph=ph, tm=tm, rf=rf, lag=lag, ti=ti):
                g = grow(f - lag * 20)
                fd = (1 - ss(win(f, 40 + ti * 4, 68 + ti * 2))) if ti else (1 - ss(win(f, 28, 46)))
                s_ = rr * (0.12 + 0.88 * g) * (1 + 0.1 * math.sin(f * 0.45 + ph)) * fd + 0.001
                c = d * (R * rf * g * (0.85 + 0.15 * fd)) + V(0, 0, -6 * (1 - fd))
                return xf(tm[0], c, Quaternion(V(0, 0, 1), f * 0.02 + ph), s_)
            sq.add(tm, fn, m)
    tg = t_grid(56, 1)

    def ring(f):
        k = 1 - (1 - win(f, 3, 30)) ** 2
        e = (1 - ss(win(f, 22, 36))) * (1 if f >= 3 else 0)
        rr = 10 + 75 * k; w = 9.0 * e + 0.001
        return [V(math.cos(2 * math.pi * i / 56) * (rr + (j - 0.5) * w), math.sin(2 * math.pi * i / 56) * (rr + (j - 0.5) * w), 0.6)
                for j in range(2) for i in range(57)]
    sq.add(tg, ring, m_sh)
    for i in range(14):
        a0 = 2 * math.pi * i / 14 + rnd.uniform(-0.15, 0.15); ln = rnd.uniform(40, 70); tmr = ribbon_topo(9)
        wig = [rnd.uniform(-0.12, 0.12) for _ in range(9)]

        def fn(f, a0=a0, ln=ln, wig=wig):
            k = ss(win(f, 4, 20)); e = 1 - ss(win(f, 50, 80))
            path = []
            for j in range(9):
                u = j / 8
                a = a0 + wig[j]
                r = 22 + ln * u * k
                path.append(V(math.cos(a) * r, math.sin(a) * r, 0.25))
            return ribbon_pts(path, [(1.6 * (1 - 0.8 * (j / 8)) * e * k) + 0.001 for j in range(9)], up=V(0, 0, 1), cross=True)
        sq.add(tmr, fn, m_ck)
    for i in range(36):
        a = 2 * math.pi * i / 36 + rnd.uniform(-0.05, 0.05); rmax = rnd.uniform(46, 62); sz = rnd.uniform(4, 7)
        tm = t_ico(1, 2, seed=500 + i, jit=0.22)

        def fn(f, a=a, rmax=rmax, sz=sz, tm=tm):
            k = 1 - (1 - win(f, 8, 70)) ** 2.0
            r = 14 + (rmax - 14) * k
            s_ = sz * (0.3 + 0.9 * ss(win(f, 8, 24))) * (1 - ss(win(f, 64, 88))) + 0.001
            return xf(tm[0], V(math.cos(a) * r, math.sin(a) * r, s_ * 0.5 + 5 * k), scale=(s_ * 1.3, s_ * 1.3, s_ * 0.8))
        sq.add(tm, fn, m_d)
    for i in range(70):
        d = rnd_dir(rnd, 1.2, V(0, 0, 1)); sp = rnd.uniform(18, 48); sz = rnd.uniform(0.5, 2.0); t0 = rnd.uniform(4, 10)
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
                r = 30 * v * (0.3 + 0.7 * k) + 0.01
                z = 0.12 + (1.3 * math.exp(-((v - 0.92) / 0.07) ** 2)) * k
                out.append(V(math.cos(a) * r * (1 + 0.05 * math.sin(a * 6)), math.sin(a) * r, z if k > 0.01 else -0.5))
        return out
    sq.add(tgc, crater, m_cr)
    return sq.build(col)


# ---------------------------------------------------------------- CHAKRA KAINA (Kurama's_power / Kurama_Vs_Golem: chakra kollari)
@fx("chakra_kaina", skill="chakra_kaina", anchor="hand.R (yon = hand.R -> hedef, +Y; hedef 60 m onde)", start="sk_chakra_kaina kare 4", loop=False,
    radius_m=12.0, notes="sag elden one uzanan dev yari saydam turuncu-kirmizi chakra kolu (tup r 5 -> 3.5 m, kabarcikli koyu kirmizi hucreler, "
          "kenarinda alev dilleri): 0-14 hedefe (60 m) uzanir, ucta bes parmakli pence acik; 14 yakalar (parmaklar kapanir); 26-40 kol "
          "kisalip hedefi 20 m'ye ceker; 46 sikma: pence etrafinda 12 kirmizi kivilcim kiymigi + halka; 52-62 kol geri cekilip soner")
def fx_chakra_kaina(col):
    n = 62
    sq = SF.Seq("kurama_chakra_kaina", n)
    rnd = random.Random(911)
    m_arm = mat("M_kuramack_arm", tex_cloak("kuramack_arm", seed=41, a=0.62), emit=1.8, alpha=True)
    m_f = mat("M_kuramack_lick", tex_flame("kuramack_lick", seed=42), emit=2.0, alpha=True)
    m_sp = mat("M_kuramack_spark", tex_solid2("kuramack_spark", RED, OR_HI), emit=2.4)
    m_rg = mat("M_kuramack_ring", tex_streak("kuramack_ring", OR, seed=43, lines=2, core=OR_HI), emit=2.0, alpha=True)

    def reach(f):
        L = 60 * ss(win(f, 0, 14))
        L = L - 40 * ss(win(f, 26, 40))
        L = L * (1 - ss(win(f, 52, 62)))
        return L + 0.01

    def arc(f, u):
        L = reach(f)
        return V(1.5 * math.sin(u * math.pi) * math.sin(f * 0.2), L * u, 6 * math.sin(u * math.pi) + 2.0 * u)
    NU, NV = 14, 16
    tg = t_grid(NU, NV)

    def arm(f):
        path = [arc(f, j / NV) for j in range(NV + 1)]
        fade = 1 - ss(win(f, 54, 62))
        rad = [(5.0 - 1.5 * (j / NV) + 0.4 * math.sin(f * 0.5 + j)) * fade + 0.01 for j in range(NV + 1)]
        return tube_pts(path, rad, NU)
    sq.add(tg, arm, m_arm)
    # pence: 5 parmak (4 one + basparmak), acik -> kapali
    for i in range(5):
        tmf = t_grid(8, 6)
        ox = (-1.5 + i) * 2.4 if i < 4 else 0.0

        def fn(f, i=i, ox=ox):
            tip = arc(f, 1.0)
            close = ss(win(f, 10, 16)) + 0.3 * ss(win(f, 42, 47))
            fade = 1 - ss(win(f, 54, 62))
            if i < 4:
                base = tip + V(ox, 0, 2.0)
                d0 = V(ox * 0.15, 1, 0.5).normalized()
                ang = -1.9 * close
            else:
                base = tip + V(-4.0, -1.0, -1.0)
                d0 = V(-0.6, 1, -0.4).normalized()
                ang = 1.6 * close
            path = []
            p = base.copy(); d = d0.copy()
            for j in range(7):
                path.append(p.copy())
                d = Quaternion(V(1, 0, 0) if i < 4 else V(0, 0, 1), ang / 6) @ d
                p = p + d * 2.2
            rad = [(1.6 * (1 - j / 6) ** 0.7 + 0.1) * fade for j in range(7)]
            return tube_pts(path, rad, 8)
        sq.add(tmf, fn, m_arm)
    for i in range(10):
        tmr = ribbon_topo(6); u0 = (i + 0.5) / 10; side = 1 if i % 2 else -1

        def fn(f, u0=u0, side=side, i=i):
            p = arc(f, u0)
            d = V(side * 0.8, 0.2, 0.7).normalized()
            fade = 1 - ss(win(f, 52, 60))
            return flame_tongue(p + d * 4.0, d, (5 + 2 * math.sin(f * 0.6 + i)) * fade + 0.01, 2.0 * fade + 0.01, V(0, 1, 0))
        sq.add(tmr, fn, m_f)
    for i in range(12):
        d = rnd_dir(rnd, 3.2); sp = rnd.uniform(25, 45); tm = t_ico(1, 0, seed=60 + i, jit=0.3, stretch=(0.4, 1.6, 0.4))

        def fn(f, d=d, sp=sp, tm=tm):
            t = max(0.0, (f - 46) / FPS)
            vis = (1 if f >= 46 else 0) * (1 - ss(win(f, 52, 58)))
            return xf(tm[0], arc(f, 1.0) + V(0, 2, 1) + d * sp * t, Quaternion(V(0, 1, 0).cross(d).normalized() if abs(d.y) < 0.99 else V(1, 0, 0),
                                                                              math.acos(max(-1, min(1, d.y)))), 1.4 * vis + 0.001)
        sq.add(tm, fn, m_sp)
    tgr = t_grid(32, 1)

    def ring(f):
        k = win(f, 46, 54); e = (1 - k) * (1 if f >= 46 else 0)
        c = arc(f, 1.0) + V(0, 2, 1)
        rr = 3 + 14 * k; w = 3.0 * e + 0.001
        return [c + V(math.cos(2 * math.pi * i / 32) * (rr + (j - 0.5) * w), 0, math.sin(2 * math.pi * i / 32) * (rr + (j - 0.5) * w))
                for j in range(2) for i in range(33)]
    sq.add(tgr, ring, m_rg)
    return sq.build(col)


# ---------------------------------------------------------------- BIJU HOKO (kukreme sok dalgasi, koni)
@fx("biju_hoko", skill="biju_hoko", anchor="mouth (+Y koni ekseni, yere paralel tut)", start="sk_biju_hoko kare 16", loop=False, radius_m=70.0,
    notes="ses dalgasi koni (aci 70 derece, menzil 90 m): agizdan art arda 6 kirmizi-turuncu YAY seridi (kapali kabuk degil, ince "
          "kesik yaylar) one kosar ve buyur; aralarinda 30 duz hiz cizgisi; yerde koni icinde 24 koyu toprak sacilma izi one suruklenir, "
          "16 cimen / tas parcasi one savrulur. 0-24 kosar, 24-36 soner")
def fx_biju_hoko(col):
    n = 36
    sq = SF.Seq("kurama_biju_hoko", n)
    rnd = random.Random(921)
    m_w = mat("M_kuramahk_wave", tex_streak("kuramahk_wave", RED, seed=51, lines=3, core=OR), emit=2.0, alpha=True)
    m_l = mat("M_kuramahk_line", tex_streak("kuramahk_line", OR, seed=52, lines=1, core=OR_HI), emit=1.8, alpha=True)
    m_d = mat("M_kuramahk_dirt", tex_earth("kuramahk_dirt", (0.34, 0.25, 0.17), (0.22, 0.15, 0.10), (0.44, 0.33, 0.22), seed=53))
    HALF = math.radians(35)
    for w in range(6):
        t0 = w * 3; tg = t_grid(20, 1)

        def fn(f, t0=t0, w=w):
            k = win(f, t0, t0 + 22)
            e = (1 if f >= t0 else 0) * (1 - ss(win(f, t0 + 14, t0 + 24)))
            r = 4 + 86 * (1 - (1 - k) ** 1.6)
            wd = (1.2 + 3.5 * k) * e + 0.001
            out = []
            for j in range(2):
                for i in range(21):
                    a = -HALF + 2 * HALF * i / 20
                    rr = r + (j - 0.5) * wd
                    z = (1.0 - 0.6 * k) * math.sin(math.pi * i / 20) * r * 0.15 - k * 6
                    out.append(V(math.sin(a) * rr, math.cos(a) * rr, z))
            return out
        sq.add(tg, fn, m_w)
    for i in range(30):
        a = rnd.uniform(-HALF, HALF); z0 = rnd.uniform(-10, 6); t0 = rnd.uniform(0, 12); ln = rnd.uniform(10, 22); tmr = ribbon_topo(4)

        def fn(f, a=a, z0=z0, t0=t0, ln=ln):
            k = win(f, t0, t0 + 16)
            e = (1 if f >= t0 else 0) * (1 - k)
            d = V(math.sin(a), math.cos(a), 0)
            s0 = 6 + 80 * k
            path = [d * (s0 + ln * j / 3) + V(0, 0, z0) for j in range(4)]
            return ribbon_pts(path, [0.5 * e + 0.001] * 4, up=V(0, 0, 1))
        sq.add(tmr, fn, m_l)
    for i in range(24):
        a = rnd.uniform(-HALF, HALF); r0 = rnd.uniform(16, 60); tmr = ribbon_topo(5)

        def fn(f, a=a, r0=r0):
            k = ss(win(f, r0 / 90 * 18, r0 / 90 * 18 + 10)); e = 1 - ss(win(f, 26, 36))
            d = V(math.sin(a), math.cos(a), 0)
            path = [d * (r0 + 14 * k * j / 4) + V(0, 0, -HEAD_TOP * 0.8 + 0.3) for j in range(5)]
            return ribbon_pts(path, [1.4 * e * k + 0.001] * 5, up=V(0, 0, 1), cross=True)
        sq.add(tmr, fn, m_d)
    for i in range(16):
        a = rnd.uniform(-HALF, HALF); r0 = rnd.uniform(14, 50); sz = rnd.uniform(0.8, 2.0)
        tm = t_ico(1, 0, seed=80 + i, jit=0.3)

        def fn(f, a=a, r0=r0, sz=sz, tm=tm):
            t0 = r0 / 90 * 18
            t = max(0.0, (f - t0) / FPS)
            d = V(math.sin(a), math.cos(a), 0.5).normalized()
            p = V(math.sin(a), math.cos(a), 0) * r0 + d * 40 * t + V(0, 0, -HEAD_TOP * 0.8 + 1 - 4.9 * t * t)
            return xf(tm[0], p, Quaternion(V(1, 0, 0), t * 8), sz * (1 if f >= t0 else 0.001) * (1 - ss(win(f, 28, 36))) + 0.001)
        sq.add(tm, fn, m_d)
    return sq.build(col)


# ---------------------------------------------------------------- BIJUDAMA RASENGAN (Kurama + Naruto: elde donen top, kubbe patlama)
@fx("bijudama_rasengan_hand", skill="bijudama_rasengan", anchor="hand.R (avuc onunde)", start="sk_bijudama_rasengan kare 12", loop=False,
    radius_m=7.0, notes="elde top: siyah-mor spiral cekirdek (r 6 m) + cevresinde uc eksende yaris hizla donen ince turuncu Rasengan seritleri "
          "(top degil, dolanan halkalar) + disa savrulan kucuk alev dilleri; 0-10 buyur, 10-34 doner (yere bastirma kare 34)")
def fx_bijudama_rasengan_hand(col):
    n = 36
    sq = SF.Seq("kurama_bijudama_rasengan_hand", n, step=1)
    m_c = mat_rim("M_kuramarg_core", tex_swirl("kuramarg_core", seed=33), rim=RIM_KURAMA, emit=1.0, rim_strength=1.8)
    m_s = mat("M_kuramarg_spin", tex_streak("kuramarg_spin", OR, seed=61, lines=2, core=OR_HI), emit=2.2, alpha=True)
    m_f = mat("M_kuramarg_lick", tex_flame("kuramarg_lick", seed=62), emit=2.0, alpha=True)
    tm = t_ico(1, 3, seed=3, jit=0.0)

    def g(f):
        return 6.0 * ss(win(f, 0, 10)) + 0.001
    sq.add(tm, lambda f: [Quaternion(V(0.3, 1, 0.2).normalized(), f * 0.5) @ (v * g(f)) for v in tm[0]], m_c)
    for k in range(9):
        ax = V(math.cos(k * 1.1), math.sin(k * 1.7), math.cos(k * 0.6 + 1)).normalized()
        b1 = ax.cross(V(0, 0, 1)).normalized() if abs(ax.z) < 0.9 else V(1, 0, 0); b2 = ax.cross(b1)
        tmr = ribbon_topo(16); sp = 0.9 + 0.1 * k

        def fn(f, b1=b1, b2=b2, sp=sp, k=k):
            r = g(f) * 1.25
            a0 = f * sp + k
            path = [(b1 * math.cos(a0 + 4.0 * j / 15) + b2 * math.sin(a0 + 4.0 * j / 15)) * r for j in range(16)]
            return ribbon_pts(path, [0.6 * r / 7 * math.sin(math.pi * j / 15) + 0.01 for j in range(16)], up=b1.cross(b2))
        sq.add(tmr, fn, m_s)
    for i in range(8):
        tmr = ribbon_topo(6); a0 = 2 * math.pi * i / 8

        def fn(f, a0=a0, i=i):
            a = a0 + f * 0.6
            d = V(math.cos(a), math.sin(a) * 0.4, math.sin(a)).normalized()
            return flame_tongue(d * g(f) * 1.1, (d + V(0, 0, 0.3)).normalized(), g(f) * 0.7, g(f) * 0.22, V(0, 1, 0))
        sq.add(tmr, fn, m_f)
    return sq.build(col)


@fx("bijudama_rasengan_dome", skill="bijudama_rasengan", anchor="yer, hand.R izdusumu (top yere bastirildigi yer)", start="sk_bijudama_rasengan kare 46",
    loop=False, radius_m=48.0, notes="yer temasindan dev donen kubbe: ince turuncu-kirmizi spiral seritlerden kafes gibi doner (yuzey kabugu degil; "
          "aralar acik), 3 kez nabiz atar (kare 8, 20, 32 = coklu vurus), ortada siyah-mor yumak; tabanda disa sacilan kor catlak ve kaya; "
          "0-12 buyur (R 48), 40-60 soner. Gri toz yok")
def fx_bijudama_rasengan_dome(col):
    n = 60
    sq = SF.Seq("kurama_bijudama_rasengan_dome", n)
    rnd = random.Random(941)
    m_s = mat("M_kuramargd_spin", tex_streak("kuramargd_spin", OR, seed=71, lines=2, core=OR_HI), emit=2.2, alpha=True)
    m_r = mat("M_kuramargd_red", tex_streak("kuramargd_red", RED, seed=72, lines=3, core=OR), emit=2.0, alpha=True)
    m_c = mat("M_kuramargd_core", tex_swirl("kuramargd_core", seed=73), emit=1.4)
    m_ck = mat("M_kuramargd_crack", tex_crack("kuramargd_crack"), emit=1.4)
    m_rk = mat("M_kuramargd_rock", tex_earth("kuramargd_rock", (0.30, 0.24, 0.20), (0.18, 0.14, 0.12), (0.40, 0.32, 0.26), seed=74))
    R = 48.0

    def rad(f):
        pulse = sum(0.08 * math.exp(-((f - p) / 2.5) ** 2) for p in (8, 20, 32))
        return R * (1 - (1 - win(f, 0, 12)) ** 2.2) * (1 + pulse) * (1 - 0.3 * ss(win(f, 40, 60)))

    def fade(f):
        return 1 - ss(win(f, 42, 60))
    for k in range(18):
        tmr = ribbon_topo(18); a0 = 2 * math.pi * k / 18; m = m_s if k % 2 else m_r; sp = 0.22 if k % 2 else -0.16

        def fn(f, a0=a0, sp=sp):
            r = rad(f)
            path = []
            for j in range(18):
                el = math.pi / 2 * j / 17
                a = a0 + sp * f + 1.6 * j / 17
                path.append(V(math.cos(a) * math.cos(el) * r, math.sin(a) * math.cos(el) * r, math.sin(el) * r * 0.85))
            return ribbon_pts(path, [(2.4 * math.cos(math.pi / 2 * j / 17) + 0.3) * fade(f) + 0.001 for j in range(18)], up=V(0, 0, 1), cross=True)
        sq.add(tmr, fn, m)
    tm = t_ico(1, 2, seed=5, jit=0.1)
    sq.add(tm, lambda f, tm=tm: [Quaternion(V(0, 0, 1), f * 0.3) @ (v * (14 * (1 - (1 - win(f, 0, 10)) ** 2) * fade(f) + 0.001)) + V(0, 0, 6) for v in tm[0]], m_c)
    for i in range(16):
        a0 = 2 * math.pi * i / 16 + rnd.uniform(-0.1, 0.1); tmr = ribbon_topo(7); wig = [rnd.uniform(-0.1, 0.1) for _ in range(7)]

        def fn(f, a0=a0, wig=wig):
            k = ss(win(f, 2, 14)); e = 1 - ss(win(f, 40, 60))
            path = [V(math.cos(a0 + wig[j]) * (20 + 50 * k * j / 6), math.sin(a0 + wig[j]) * (20 + 50 * k * j / 6), 0.25) for j in range(7)]
            return ribbon_pts(path, [1.4 * (1 - 0.7 * j / 6) * e * k + 0.001 for j in range(7)], up=V(0, 0, 1), cross=True)
        sq.add(tmr, fn, m_ck)
    for i in range(40):
        d = rnd_dir(rnd, 1.0, V(0, 0, 1)); sp = rnd.uniform(14, 36); sz = rnd.uniform(0.6, 2.2)
        tm = t_ico(1, 0, seed=300 + i, jit=0.35)

        def fn(f, d=d, sp=sp, sz=sz, tm=tm):
            t = f / FPS
            a = t * 3.0
            p = V(d.x * math.cos(a) - d.y * math.sin(a), d.x * math.sin(a) + d.y * math.cos(a), d.z) * sp * t * 1.5 + V(0, 0, -4.9 * t * t + 1)
            if p.z < sz * 0.4:
                p.z = sz * 0.4
            return xf(tm[0], p, Quaternion(V(1, 0, 0), t * 6), sz * (1 - ss(win(f, 50, 60))) + 0.001)
        sq.add(tm, fn, m_rk)
    return sq.build(col)


# ---------------------------------------------------------------- KYUBI BISO (dokuz kuyruk sirayla yere)
@fx("kyubi_biso_impact", skill="kyubi_biso", anchor="tail_<x>_12 ucunun yer izdusumu (+Y = kuyruk savrulma yonu)",
    start="sk_kyubi_biso her vurus karesi (16, 20 ... 48; 9 kez)", loop=False, radius_m=14.0,
    notes="tek kuyruk darbesi (oyun 9 kez dogurur): yere uzun oval kor catlak yildizi (7 kol, +Y yonunde uzun), kuyruk izi boyunca "
          "yukari sicrayan 6 turuncu chakra dili, 14 toprak topagi + 10 kaya one-yukari; 0-6 darbe, 20-30 soner")
def fx_kyubi_biso_impact(col):
    n = 30
    sq = SF.Seq("kurama_kyubi_biso_impact", n, step=1)
    rnd = random.Random(951)
    m_ck = mat("M_kuramakb_crack", tex_crack("kuramakb_crack"), emit=1.4)
    m_f = mat("M_kuramakb_lick", tex_flame("kuramakb_lick", seed=81), emit=2.2, alpha=True)
    m_d = mat("M_kuramakb_dirt", tex_earth("kuramakb_dirt", (0.36, 0.26, 0.18), (0.22, 0.15, 0.10), (0.46, 0.34, 0.24), seed=82))
    m_rk = mat("M_kuramakb_rock", tex_earth("kuramakb_rock", (0.30, 0.25, 0.22), (0.18, 0.14, 0.12), (0.40, 0.33, 0.28), seed=83))
    for i in range(7):
        a = 2 * math.pi * i / 7 + rnd.uniform(-0.2, 0.2); ln = rnd.uniform(6, 12) * (1.8 if abs(math.cos(a)) < 0.4 and math.sin(a) > 0 else 1.0)
        tmr = ribbon_topo(6); wig = [rnd.uniform(-0.15, 0.15) for _ in range(6)]

        def fn(f, a=a, ln=ln, wig=wig):
            k = ss(win(f, 0, 4)); e = 1 - ss(win(f, 20, 30))
            path = [V(math.cos(a + wig[j]) * (1 + ln * k * j / 5) * 0.7, math.sin(a + wig[j]) * (1 + ln * k * j / 5) * 1.3, 0.2) for j in range(6)]
            return ribbon_pts(path, [0.9 * (1 - 0.7 * j / 5) * e + 0.001 for j in range(6)], up=V(0, 0, 1), cross=True)
        sq.add(tmr, fn, m_ck)
    for i in range(6):
        tmr = ribbon_topo(6); y0 = -6 + 2.4 * i; xs = rnd.uniform(-1.5, 1.5)

        def fn(f, y0=y0, xs=xs, i=i):
            k = win(f, 1 + i * 0.5, 8 + i * 0.5); e = (1 - ss(win(f, 10, 22))) * (1 if k > 0 else 0)
            return flame_tongue(V(xs, y0, 0), V(xs * 0.2, 0.3, 1).normalized(), 9 * math.sin(math.pi * min(1, k * 1.2)) * e + 0.01, 1.6 * e + 0.01, V(0, 1, 0))
        sq.add(tmr, fn, m_f)
    for i in range(24):
        d = rnd_dir(rnd, 1.0, V(0, 0.5, 1).normalized()); sp = rnd.uniform(10, 24); sz = rnd.uniform(0.5, 1.4)
        tm = t_ico(1, 0 if i >= 14 else 1, seed=400 + i, jit=0.3)

        def fn(f, d=d, sp=sp, sz=sz, tm=tm):
            t = f / FPS
            p = d * sp * t + V(0, 0, 0.5 - 4.9 * t * t)
            if p.z < sz * 0.4:
                p.z = sz * 0.4
            return xf(tm[0], p, Quaternion(V(1, 0, 0), t * 9), sz * (1 - ss(win(f, 22, 30))) + 0.001)
        sq.add(tm, fn, m_d if i < 14 else m_rk)
    return sq.build(col)


# ---------------------------------------------------------------- BIJUDAMA RENDAN (uc top ardarda)
@fx("bijudama_rendan_shot", skill="bijudama_rendan", anchor="mouth -> hedef", start="sk_bijudama_rendan kare 40, 70, 100", loop=True, radius_m=6.0,
    speed_mps=150, notes="seri atis topu (tek Bijudama'dan farkli): daha kucuk (r 6 m) siyah-mor cekirdek, etrafinda one dogru sivrilen 3 "
          "katmanli kirmizi chakra MIZRAK ucu (koni seritleri), arkada spiral burgulu tek kalin turuncu iz. Oneri hiz 150 m/s")
def fx_bijudama_rendan_shot(col):
    n = 16
    sq = SF.Seq("kurama_bijudama_rendan_shot", n, step=2)
    m_c = mat_rim("M_kuramarn_core", tex_swirl("kuramarn_core", seed=19), rim=RIM_KURAMA, emit=1.0, rim_strength=1.8)
    m_sp = mat("M_kuramarn_tip", tex_flame("kuramarn_tip", seed=91), emit=2.2, alpha=True)
    m_t = mat("M_kuramarn_trail", tex_streak("kuramarn_trail", OR, seed=92, lines=2, core=OR_HI), emit=2.0, alpha=True)
    tm = t_ico(1, 3, seed=4, jit=0.0)
    sq.add(tm, lambda f: [Quaternion(V(0, 1, 0), -2 * math.pi * f / n) @ (v * 6.0) for v in tm[0]], m_c)
    for k in range(6):
        a0 = 2 * math.pi * k / 6; tmr = ribbon_topo(6)

        def fn(f, a0=a0, k=k):
            a = a0 + 2 * math.pi * f / n
            side = V(math.cos(a), 0, math.sin(a))
            base = side * 6.5 + V(0, -2, 0)
            return flame_tongue(base, (V(0, 1, 0) - side * 0.5).normalized(), 14 + 2 * (k % 2), 3.0, side.cross(V(0, 1, 0)))
        sq.add(tmr, fn, m_sp)
    for k in range(2):
        tmr = ribbon_topo(16)

        def fn(f, k=k):
            ph = 2 * math.pi * f / n + k * math.pi
            path = [V(math.cos(ph + j * 0.7) * 4 * (1 - j / 15), -6 - j * 3.0, math.sin(ph + j * 0.7) * 4 * (1 - j / 15)) for j in range(16)]
            return ribbon_pts(path, [2.6 * (1 - j / 15) + 0.05 for j in range(16)], up=V(0, 0, 1))
        sq.add(tmr, fn, m_t)
    return sq.build(col, loop=True)


@fx("bijudama_rendan_blast", skill="bijudama_rendan", anchor="carpma noktasi (yer)", start="her top carpinca (3 kez)", loop=False, radius_m=28.0,
    notes="seri atis patlamasi (tek Bijudama kubbesinden farkli): dikey alev SUTUNU (yukari firlayan 10 kalin turuncu-kirmizi alev dili, "
          "60 m) + tabanda yayvan siyah-mor yumak (R 22) + disa kosan kirmizi halka (r 60); 14-40 soner; kor catlaklar + kaya. Gri toz yok")
def fx_bijudama_rendan_blast(col):
    n = 50
    sq = SF.Seq("kurama_bijudama_rendan_blast", n)
    rnd = random.Random(961)
    m_f = mat("M_kuramarnb_pillar", tex_flame("kuramarnb_pillar", seed=101), emit=2.4, alpha=True)
    m_in = mat("M_kuramarnb_in", tex_swirl("kuramarnb_in", seed=102), emit=1.4)
    m_rg = mat("M_kuramarnb_ring", tex_streak("kuramarnb_ring", RED, seed=103, lines=2, core=OR), emit=2.0, alpha=True)
    m_ck = mat("M_kuramarnb_crack", tex_crack("kuramarnb_crack"), emit=1.4)
    m_rk = mat("M_kuramarnb_rock", tex_earth("kuramarnb_rock", (0.30, 0.25, 0.22), (0.18, 0.14, 0.12), (0.40, 0.33, 0.28), seed=104))
    for i in range(10):
        a = 2 * math.pi * i / 10; tmr = ribbon_topo(6); lean = rnd.uniform(0.05, 0.25); ln = rnd.uniform(44, 64)

        def fn(f, a=a, lean=lean, ln=ln, i=i):
            k = 1 - (1 - win(f, 0, 10)) ** 2; e = 1 - ss(win(f, 18, 40))
            d = V(math.cos(a) * lean, math.sin(a) * lean, 1).normalized()
            side = V(-math.sin(a), math.cos(a), 0)
            return flame_tongue(V(math.cos(a) * 4, math.sin(a) * 4, 0), d, ln * k * (0.6 + 0.4 * e) + 0.01, 8 * e * k + 0.01, side)
        sq.add(tmr, fn, m_f)
    for i in range(10):
        d = rnd_dir(rnd, 1.4, V(0, 0, 1)); d.z = abs(d.z) * 0.5; d.normalize(); tm = t_ico(1, 2, seed=600 + i, jit=0.12)

        def fn(f, d=d, tm=tm):
            g = 1 - (1 - win(f, 0, 10)) ** 2; e = 1 - ss(win(f, 14, 36))
            return xf(tm[0], d * 14 * g, Quaternion(V(0, 0, 1), f * 0.05), 10 * g * e + 0.001)
        sq.add(tm, fn, m_in)
    tg = t_grid(48, 1)

    def ring(f):
        k = 1 - (1 - win(f, 2, 24)) ** 2; e = (1 - ss(win(f, 18, 30)))
        rr = 8 + 52 * k; w = 6 * e + 0.001
        return [V(math.cos(2 * math.pi * i / 48) * (rr + (j - 0.5) * w), math.sin(2 * math.pi * i / 48) * (rr + (j - 0.5) * w), 0.5)
                for j in range(2) for i in range(49)]
    sq.add(tg, ring, m_rg)
    for i in range(10):
        a0 = 2 * math.pi * i / 10 + rnd.uniform(-0.2, 0.2); tmr = ribbon_topo(6); ln = rnd.uniform(26, 42)

        def fn(f, a0=a0, ln=ln):
            k = ss(win(f, 2, 12)); e = 1 - ss(win(f, 30, 50))
            path = [V(math.cos(a0 + 0.08 * math.sin(j * 2)) * (12 + ln * k * j / 5), math.sin(a0 + 0.08 * math.sin(j * 2)) * (12 + ln * k * j / 5), 0.25)
                    for j in range(6)]
            return ribbon_pts(path, [1.2 * (1 - 0.7 * j / 5) * e * k + 0.001 for j in range(6)], up=V(0, 0, 1), cross=True)
        sq.add(tmr, fn, m_ck)
    for i in range(30):
        d = rnd_dir(rnd, 1.0, V(0, 0, 1)); sp = rnd.uniform(16, 40); sz = rnd.uniform(0.5, 1.8); tm = t_ico(1, 0, seed=650 + i, jit=0.35)

        def fn(f, d=d, sp=sp, sz=sz, tm=tm):
            t = f / FPS
            p = d * sp * t + V(0, 0, 1 - 4.9 * t * t)
            if p.z < sz * 0.4:
                p.z = sz * 0.4
            return xf(tm[0], p, Quaternion(V(1, 0, 0), t * 7), sz * (1 - ss(win(f, 40, 50))) + 0.001)
        sq.add(tm, fn, m_rk)
    return sq.build(col)


# ---------------------------------------------------------------- KOKUHO (sikistirilmis chakra mermisi)
@fx("kokuho_muzzle", skill="kokuho", anchor="mouth", start="sk_kokuho kare 12, 20, 28", loop=False, radius_m=6.0,
    notes="agiz onunde her atista: 6 kollu kisa kirmizi-turuncu alev yildizi (0-5) + one dogru kisalan 3 halka seridi (namlu halkasi)")
def fx_kokuho_muzzle(col):
    n = 10
    sq = SF.Seq("kurama_kokuho_muzzle", n, step=1)
    m_f = mat("M_kuramakh_star", tex_flame("kuramakh_star", seed=111), emit=2.6, alpha=True)
    m_rg = mat("M_kuramakh_ring", tex_streak("kuramakh_ring", OR, seed=112, lines=1, core=OR_HI), emit=2.2, alpha=True)
    for k in range(6):
        tmr = ribbon_topo(6); a = 2 * math.pi * k / 6

        def fn(f, a=a):
            e = 1 - win(f, 1, 6)
            d = V(math.cos(a) * 0.8, 0.6, math.sin(a) * 0.8).normalized()
            return flame_tongue(V(0, 2, 0), d, 9 * ss(win(f, 0, 2)) * e + 0.01, 2.4 * e + 0.01, V(0, 1, 0))
        sq.add(tmr, fn, m_f)
    for k in range(3):
        tg = t_grid(24, 1)

        def fn(f, k=k):
            e = (1 - win(f, k, k + 7)) * (1 if f >= k else 0)
            y = 2 + 5 * k + 6 * win(f, k, k + 7); r = (3.6 - 0.8 * k) * (1 + 0.5 * win(f, k, k + 7)); w = 1.2 * e + 0.001
            return [V(math.cos(2 * math.pi * i / 24) * (r + (j - 0.5) * w), y, math.sin(2 * math.pi * i / 24) * (r + (j - 0.5) * w))
                    for j in range(2) for i in range(25)]
        sq.add(tg, fn, m_rg)
    return sq.build(col)


@fx("kokuho_bullet", skill="kokuho", anchor="mouth -> hedef", start="sk_kokuho kare 12, 20, 28 (3 mermi)", loop=True, radius_m=2.5, speed_mps=220,
    notes="sikistirilmis mermi (dongu): koyu kirmizi-siyah iğne-yumurta cekirdek (2.5 x 6 m, ucu sivri) + etrafinda hizla donen 4 ince "
          "turuncu burgu seridi + arkada kisa sari-turuncu hiz cizgileri. Oneri hiz 220 m/s")
def fx_kokuho_bullet(col):
    n = 8
    sq = SF.Seq("kurama_kokuho_bullet", n, step=1)
    m_c = mat_rim("M_kuramakhb_core", tex_solid2("kuramakhb_core", (0.30, 0.03, 0.04), (0.65, 0.10, 0.06)), rim=RIM_KURAMA, emit=1.2, rim_strength=2.0)
    m_s = mat("M_kuramakhb_spin", tex_streak("kuramakhb_spin", OR, seed=121, lines=1, core=OR_HI), emit=2.4, alpha=True)
    tm = t_ico(1, 2, seed=9, jit=0.0)

    def core(f):
        out = []
        for v in tm[0]:
            y = v.y * (6 if v.y > 0 else 3.5)
            s = 2.5 * (1 - max(0.0, v.y) ** 1.5 * 0.85)
            out.append(Quaternion(V(0, 1, 0), 2 * math.pi * f / n) @ V(v.x * s, y, v.z * s))
        return out
    sq.add(tm, core, m_c)
    for k in range(4):
        tmr = ribbon_topo(14)

        def fn(f, k=k):
            ph = 2 * math.pi * f / n + k * math.pi / 2
            path = [V(math.cos(ph + j * 0.6) * 3.2, 4 - j * 1.8, math.sin(ph + j * 0.6) * 3.2) for j in range(14)]
            return ribbon_pts(path, [0.5 * math.sin(math.pi * j / 13) + 0.02 for j in range(14)], up=V(0, 1, 0), cross=True)
        sq.add(tmr, fn, m_s)
    for k in range(6):
        tmr = ribbon_topo(4); a = 2 * math.pi * k / 6

        def fn(f, a=a, k=k):
            o = V(math.cos(a) * 1.8, 0, math.sin(a) * 1.8)
            s0 = -4 - 3 * ((f / n + k / 6) % 1.0)
            return ribbon_pts([o + V(0, s0 - 6 * j / 3, 0) for j in range(4)], [0.3] * 4, up=V(0, 1, 0).cross(o).normalized() if o.length > 0 else None)
        sq.add(tmr, fn, m_s)
    return sq.build(col, loop=True)


@fx("kokuho_impact", skill="kokuho", anchor="carpma noktasi (+Y = mermi yonu)", start="mermi carpinca", loop=False, radius_m=10.0,
    notes="delici carpma: one dogru uzanan 8 sivri kirmizi-turuncu alev kiymigi (mermi yonunde koni), carpma noktasinda kisa koyu kirmizi "
          "girdap halkasi (deliyor hissi), 12 kucuk kor parca; 0-4 vurus, 12-20 soner")
def fx_kokuho_impact(col):
    n = 20
    sq = SF.Seq("kurama_kokuho_impact", n, step=1)
    rnd = random.Random(971)
    m_f = mat("M_kuramakhi_spike", tex_flame("kuramakhi_spike", seed=131), emit=2.4, alpha=True)
    m_rg = mat("M_kuramakhi_ring", tex_streak("kuramakhi_ring", RED, seed=132, lines=2, core=OR), emit=2.0, alpha=True)
    m_e = mat("M_kuramakhi_ember", tex_solid2("kuramakhi_ember", RED, OR_HI), emit=2.4)
    for k in range(8):
        d = rnd_dir(rnd, 0.6, V(0, 1, 0)); tmr = ribbon_topo(6)

        def fn(f, d=d):
            k_ = ss(win(f, 0, 3)); e = 1 - ss(win(f, 8, 18))
            return flame_tongue(V(0, 0, 0), d, 12 * k_ * e + 0.01, 1.6 * e + 0.01, V(0, 0, 1) if abs(d.z) < 0.9 else V(1, 0, 0))
        sq.add(tmr, fn, m_f)
    tg = t_grid(24, 1)

    def ring(f):
        k = win(f, 0, 14); e = 1 - k
        out = []
        for j in range(2):
            for i in range(25):
                a = 2 * math.pi * i / 24 + f * 0.5
                r = 2 + 7 * k + (j - 0.5) * 1.6 * e
                out.append(V(math.cos(a) * r, -0.5 + 0.8 * math.sin(a * 3 + f), math.sin(a) * r))
        return out
    sq.add(tg, ring, m_rg)
    for i in range(12):
        d = rnd_dir(rnd, 1.6, V(0, 1, 0)); sp = rnd.uniform(10, 26); tm = t_ico(1, 0, seed=700 + i, jit=0.3)

        def fn(f, d=d, sp=sp, tm=tm):
            t = f / FPS
            return xf(tm[0], d * sp * t + V(0, 0, -4.9 * t * t), scale=0.6 * (1 - ss(win(f, 12, 20))) + 0.001)
        sq.add(tm, fn, m_e)
    return sq.build(col)


# ---------------------------------------------------------------- KYUBI TATSUMAKI (hedefte chakra hortumu)
@fx("kyubi_tatsumaki", skill="kyubi_tatsumaki", anchor="hedef (yerde)", start="sk_kyubi_tatsumaki kare 20", loop=False, radius_m=26.0,
    notes="hedefte yukselen chakra hortumu (H 80 m, taban r 10, tepe r 30): 14 burgulu turuncu-kirmizi alev seridi yukari dolanir "
          "(kabuk yok, aralar acik); 0-50 cevreden 40 toprak / kaya parcasi ICERI cekilip sarmal yukselir, 50-62 hepsi DISARI savrulur "
          "(kanonik: ceker sonra firlatir); tabanda disa kayan kahve toz halkasi seritleri; 56-70 soner")
def fx_kyubi_tatsumaki(col):
    n = 70
    sq = SF.Seq("kurama_kyubi_tatsumaki", n)
    rnd = random.Random(981)
    m_a = mat("M_kuramatt_swirl", tex_flame("kuramatt_swirl", seed=141), emit=2.2, alpha=True)
    m_b = mat("M_kuramatt_swirl2", tex_streak("kuramatt_swirl2", RED, seed=142, lines=2, core=OR), emit=2.0, alpha=True)
    m_d = mat("M_kuramatt_dirt", tex_earth("kuramatt_dirt", (0.36, 0.26, 0.18), (0.22, 0.15, 0.10), (0.46, 0.34, 0.24), seed=143))
    m_g = mat("M_kuramatt_ground", tex_streak("kuramatt_ground", (0.40, 0.28, 0.18), seed=144, lines=3, a_hi=0.8), emit=0.4, alpha=True)
    H = 80.0

    def life(f):
        return ss(win(f, 0, 12)) * (1 - ss(win(f, 56, 70)))
    for k in range(14):
        tmr = ribbon_topo(20); a0 = 2 * math.pi * k / 14; m = m_a if k % 2 else m_b

        def fn(f, a0=a0, k=k):
            L = life(f)
            path = []
            for j in range(20):
                u = j / 19
                a = a0 + f * 0.35 + u * 5.0
                r = (10 + 20 * u ** 1.4) * (0.6 + 0.4 * L)
                path.append(V(math.cos(a) * r, math.sin(a) * r, H * u * L))
            return ribbon_pts(path, [(1.2 + 2.6 * u) * L + 0.01 for u in [j / 19 for j in range(20)]], up=V(0, 0, 1))
        sq.add(tmr, fn, m)
    for i in range(40):
        a0 = rnd.uniform(0, 6.28); r0 = rnd.uniform(30, 60); h1 = rnd.uniform(10, 70); sz = rnd.uniform(0.6, 2.2)
        tm = t_ico(1, 0, seed=800 + i, jit=0.35); m = m_d

        def fn(f, a0=a0, r0=r0, h1=h1, sz=sz, tm=tm):
            k = ss(win(f, 4, 50))
            a = a0 + k * 9.0
            r = r0 * (1 - k) + (8 + h1 * 0.3) * k
            p = V(math.cos(a) * r, math.sin(a) * r, h1 * k + sz)
            if f > 50:
                t = (f - 50) / FPS
                d = V(math.cos(a), math.sin(a), 0.4)
                p = p + d * 70 * t + V(0, 0, -4.9 * t * t)
            return xf(tm[0], p, Quaternion(V(0, 0, 1), f * 0.4), sz * (1 - ss(win(f, 60, 70))) + 0.001)
        sq.add(tm, fn, m)
    for k in range(10):
        tmr = ribbon_topo(8); a0 = 2 * math.pi * k / 10

        def fn(f, a0=a0):
            L = life(f)
            path = [V(math.cos(a0 + f * 0.2 + j * 0.12) * (14 + 3 * j + 10 * L), math.sin(a0 + f * 0.2 + j * 0.12) * (14 + 3 * j + 10 * L), 0.4) for j in range(8)]
            return ribbon_pts(path, [2.0 * L + 0.01] * 8, up=V(0, 0, 1), cross=True)
        sq.add(tmr, fn, m_g)
    return sq.build(col)


# ---------------------------------------------------------------- FU KANCHI (kotu niyet algisi)
@fx("fu_kanchi", skill="fu_kanchi", anchor="head (yayilma merkezi; yer halkasi root'ta)", start="sk_fu_kanchi kare 18", loop=False, radius_m=150.0,
    notes="kanon: Kurama kotu niyeti 'hisseder' - gorunur sihir yok; bu yuzden ince: bastan yerde disa yayilan 3 ince koyu kirmizi "
          "titrek dalga cizgisi (r 150 m, 0-40), dalga gectigi 12 yerde yerden kisa kirmizi dikey 'nabiz' cizgileri titreyip soner "
          "(oyun gizli dusmanin yerine ayrica isaret koyar). Kubbe / kabuk yok")
def fx_fu_kanchi(col):
    n = 50
    sq = SF.Seq("kurama_fu_kanchi", n)
    rnd = random.Random(991)
    m_w = mat("M_kuramafk_wave", tex_streak("kuramafk_wave", RED, seed=151, lines=1, core=(0.95, 0.30, 0.15), a_hi=0.8), emit=2.0, alpha=True)
    m_p = mat("M_kuramafk_pulse", tex_streak("kuramafk_pulse", (0.95, 0.25, 0.12), seed=152, lines=1, a_hi=0.85), emit=2.4, alpha=True)
    for w in range(3):
        tg = t_grid(96, 1)

        def fn(f, w=w):
            k = win(f, w * 4, w * 4 + 36); e = (1 if f >= w * 4 else 0) * (1 - ss(win(f, w * 4 + 26, w * 4 + 40)))
            r = 8 + 142 * (1 - (1 - k) ** 1.5); wd = 1.2 * e + 0.001
            return [V(math.cos(2 * math.pi * i / 96) * (r + (j - 0.5) * wd + 1.2 * math.sin(i * 0.9 + f * 0.8 + w)),
                      math.sin(2 * math.pi * i / 96) * (r + (j - 0.5) * wd + 1.2 * math.sin(i * 0.9 + f * 0.8 + w)), 0.4) for j in range(2) for i in range(97)]
        sq.add(tg, fn, m_w)
    for i in range(12):
        a = rnd.uniform(0, 6.28); r = rnd.uniform(30, 140); t0 = (r - 8) / 142 * 30; tmr = ribbon_topo(6)

        def fn(f, a=a, r=r, t0=t0, i=i):
            k = win(f, t0, t0 + 14); e = math.sin(math.pi * k) * (1 if f >= t0 else 0)
            c = V(math.cos(a) * r, math.sin(a) * r, 0)
            path = [c + V(0.6 * math.sin(j * 2 + f * 1.3), 0, 14 * j / 5) for j in range(6)]
            return ribbon_pts(path, [0.9 * e * (1 - j / 6) + 0.001 for j in range(6)], up=V(math.cos(a), math.sin(a), 0))
        sq.add(tmr, fn, m_p)
    return sq.build(col)


# ---------------------------------------------------------------- KYUBI SOGA (iki pence + yere yarik)
@fx("kyubi_soga_slash", skill="kyubi_soga", anchor="root (canavar onu, +Y ileri)", start="sk_kyubi_soga kare 6 (sag) ve kare 16 (sol: X ayna)",
    loop=False, radius_m=30.0, notes="tek pence savurmasi: bes parmak ucundan dort paralel kavisli turuncu-kirmizi alev seridi (pence izi), "
          "disaridan iceri 50 m'lik yay cizer (0-6), uclar sivri, 6-14 soner. Sol pence icin X eksenini ayna yap")
def fx_kyubi_soga_slash(col):
    n = 14
    sq = SF.Seq("kurama_kyubi_soga_slash", n, step=1)
    m_s = mat("M_kuramasg_slash", tex_flame("kuramasg_slash", seed=161), emit=2.4, alpha=True)
    for k in range(4):
        tmr = ribbon_topo(16)

        def fn(f, k=k):
            sweep = ss(win(f, 0, 6)); e = 1 - ss(win(f, 6, 14))
            path = []
            for j in range(16):
                u = j / 15
                if u > sweep:
                    u = sweep
                a = math.radians(70 - 140 * u)
                r = 30 + 2.2 * k
                path.append(V(math.sin(a) * r, math.cos(a) * r * 0.6 + 14, 26 - 18 * u - 1.4 * k))
            ws = [2.0 * math.sin(math.pi * (j / 15)) ** 0.6 * e + 0.001 for j in range(16)]
            return ribbon_pts(path, ws, up=V(0, 0, 1), cross=False)
        sq.add(tmr, fn, m_s)
    return sq.build(col)


@fx("kyubi_soga_crack", skill="kyubi_soga", anchor="root (canavar onu, +Y ileri)", start="sk_kyubi_soga kare 36", loop=False, radius_m=40.0,
    notes="iki yumruk yere: onde (0, 24) iki yumruk noktasindan +Y yonunde kosan 2 uzun ve 8 dal kor catlak (60 m), catlaktan yukari "
          "fiskiran 10 kisa turuncu chakra dili, 20 kaya + 16 toprak topagi; 0-10 kosar, 30-48 soner")
def fx_kyubi_soga_crack(col):
    n = 48
    sq = SF.Seq("kurama_kyubi_soga_crack", n)
    rnd = random.Random(1001)
    m_ck = mat("M_kuramasgc_crack", tex_crack("kuramasgc_crack"), emit=1.4)
    m_f = mat("M_kuramasgc_lick", tex_flame("kuramasgc_lick", seed=171), emit=2.2, alpha=True)
    m_d = mat("M_kuramasgc_dirt", tex_earth("kuramasgc_dirt", (0.36, 0.26, 0.18), (0.22, 0.15, 0.10), (0.46, 0.34, 0.24), seed=172))
    m_rk = mat("M_kuramasgc_rock", tex_earth("kuramasgc_rock", (0.30, 0.25, 0.22), (0.18, 0.14, 0.12), (0.40, 0.33, 0.28), seed=173))
    lines = []
    for sx in (-1, 1):
        lines.append((V(sx * 9, 24, 0), 0.0, 60, 2.2))
        for b in range(4):
            lines.append((V(sx * 9, 24 + 8 + 11 * b, 0), sx * rnd.uniform(0.5, 1.0), rnd.uniform(10, 22), 1.0))
    for (o, ang, ln, wd) in lines:
        tmr = ribbon_topo(9); wig = [rnd.uniform(-1.2, 1.2) for _ in range(9)]

        def fn(f, o=o, ang=ang, ln=ln, wd=wd, wig=wig):
            k = ss(win(f, (o.y - 24) / 50 * 8, (o.y - 24) / 50 * 8 + 10)); e = 1 - ss(win(f, 30, 48))
            d = V(math.sin(ang), math.cos(ang), 0)
            side = V(d.y, -d.x, 0)
            path = [o + d * (ln * k * j / 8) + side * wig[j] for j in range(9)]
            return ribbon_pts(path, [wd * (1 - 0.6 * j / 8) * e * min(1, k * 3) + 0.001 for j in range(9)], up=V(0, 0, 1), cross=True)
        sq.add(tmr, fn, m_ck)
    for i in range(10):
        p0 = V(rnd.choice((-9, 9)) + rnd.uniform(-1, 1), rnd.uniform(28, 80), 0); tmr = ribbon_topo(6)

        def fn(f, p0=p0):
            t0 = (p0.y - 24) / 50 * 8
            k = win(f, t0, t0 + 10); e = math.sin(math.pi * k)
            return flame_tongue(p0, V(0, 0.2, 1).normalized(), 12 * e + 0.01, 2.4 * e + 0.01, V(0, 1, 0))
        sq.add(tmr, fn, m_f)
    for i in range(36):
        p0 = V(rnd.choice((-9, 9)) + rnd.uniform(-3, 3), rnd.uniform(24, 84), 0); d = rnd_dir(rnd, 0.8, V(0, 0.3, 1).normalized())
        sp = rnd.uniform(10, 26); sz = rnd.uniform(0.5, 1.8); tm = t_ico(1, 0, seed=900 + i, jit=0.35)

        def fn(f, p0=p0, d=d, sp=sp, sz=sz, tm=tm):
            t0 = (p0.y - 24) / 50 * 8
            t = max(0.0, (f - t0) / FPS)
            p = p0 + d * sp * t + V(0, 0, 0.5 - 4.9 * t * t)
            if p.z < sz * 0.4:
                p.z = sz * 0.4
            return xf(tm[0], p, Quaternion(V(1, 0, 0), t * 8), sz * (1 if f >= t0 else 0.001) * (1 - ss(win(f, 38, 48))) + 0.001)
        sq.add(tm, fn, m_d if i < 16 else m_rk)
    return sq.build(col)


# ---------------------------------------------------------------- BIJU RASENSHURIKEN
# Kaynak: refs/fx/biju_rasenshuriken (Tailed_Beast_Ball_Rasenshuriken, Multiple_..., Naruto Shippuden 426): ortada kirmizi ince kenarli
# koyu mor Bijudama cekirdegi; cevresinde SUT BEYAZI, kalin, bulut gibi yumusak kenarli dort ruzgar kanadi + ince beyaz disk; patlamasi
# normal Bijudama'yi cuce birakir (wiki). Eski turuncu ince kanatli surum kanondan uzakti (2026-12-18 kullanici: "bok gibi").
WH = (0.97, 0.98, 1.0)
WH_L = (0.84, 0.82, 0.95)      # acik eflatun golge tonu (beyaz kanadin 2. cel tonu)
WH_D = (0.66, 0.62, 0.84)


def tex_wind_blade(name, seed=21, T_=256, a_core=0.9):
    """ruzgar kanadi: beyaz govde, kenara dogru eflatun-beyaz 2. ton, ruzgar cizgileri, bulut gibi tirtikli yumusak kenar (3 basamak alfa)"""
    import numpy as np
    y, x = _grid(T_)
    n = _noise2(x, y, 7, seed) * 0.6 + _noise2(x, y, 19, seed + 1) * 0.4
    d = np.maximum(np.abs(2 * y - 1), np.abs(2 * x - 1) ** 3)
    th = 0.86 + 0.16 * (n - 0.5)
    lvl = d / th
    streak = np.abs(np.sin((x * 9 + n * 1.3) * math.pi)) < 0.18
    col = np.ones((T_, T_, 3)) * np.array(WH)
    col = np.where((lvl > 0.62)[..., None], np.array(WH_L), col)
    col = np.where((streak & (lvl > 0.25))[..., None], np.array(WH_L), col)
    a = np.where(lvl < 0.62, a_core, np.where(lvl < 0.86, a_core * 0.62, np.where(lvl < 1.0, a_core * 0.28, 0.0)))
    img = np.ones((T_, T_, 4), dtype=np.float32); img[..., :3] = col; img[..., 3] = a
    return save_png(T(name), img)


def tex_wind_shell(name, seed=31, T_=256, a_hi=0.5):
    """ruzgar kuresi kabugu: enlem boyunca kosan beyaz ruzgar seritleri (aralari seffaf), eflatun ince ic cizgi"""
    import numpy as np
    y, x = _grid(T_)
    w = _noise2(x, y, 5, seed)
    s_ = np.abs(np.sin((y * 11 + w * 1.6 + x * 0.7) * math.pi))
    a = np.where(s_ < 0.22, a_hi, np.where(s_ < 0.45, a_hi * 0.45, np.where(s_ < 0.6, a_hi * 0.15, 0.0)))
    col = np.where((s_ < 0.1)[..., None], np.array(WH), np.array(WH_L)) * np.ones((T_, T_, 3))
    img = np.ones((T_, T_, 4), dtype=np.float32); img[..., :3] = col; img[..., 3] = a
    return save_png(T(name), img)


@fx("biju_rasenshuriken", skill="biju_rasenshuriken", anchor="hand.R ustunde (+Z yukari) -> firlatinca hedefe ucar",
    start="sk_biju_rasenshuriken kare 16 (buyume), kare 60 atis", loop=True, radius_m=22.0, speed_mps=90,
    notes="kanon Bijudama Rasenshuriken (dongu 24 kare, 2 tam tur): kirmizi ince kenarli koyu mor spiral Bijudama cekirdegi (r 6) + beyaz "
          "ruzgar diski (r 6.5-14) + dort dev SUT BEYAZI kalin kanat (ust/alt iki yuz, kok genis uc sivri, donusun tersine kivrik, R 26) + "
          "her kanadin arkasinda iki yari saydam hiz izi kopyasi + kanat uclarinda beyaz ruzgar seritleri. Turuncu yok (kanonda beyaz)")
def fx_biju_rasenshuriken(col):
    n = 24
    sq = SF.Seq("kurama_biju_rasenshuriken", n, step=2)
    m_c = mat_rim("M_kuramars_core", tex_swirl("kuramars_core", seed=44), rim=(0.95, 0.12, 0.10), emit=1.0, rim_strength=2.2)
    m_bl = mat("M_kuramars_blade", tex_wind_blade("kuramars_blade", seed=21), emit=1.6, alpha=True)
    m_gh = mat("M_kuramars_ghost", tex_wind_blade("kuramars_ghost", seed=22, a_core=0.42), emit=1.4, alpha=True)
    m_gh2 = mat("M_kuramars_ghost2", tex_wind_blade("kuramars_ghost2", seed=23, a_core=0.2), emit=1.2, alpha=True)
    m_dk = mat("M_kuramars_disc", tex_streak("kuramars_disc", WH_L, seed=181, lines=3, core=WH, a_hi=0.75), emit=1.8, alpha=True)
    m_st = mat("M_kuramars_streak", tex_streak("kuramars_streak", WH, seed=182, lines=1, core=WH, a_hi=0.85), emit=2.0, alpha=True)
    spin = lambda f: 2 * math.pi * f / n * 2
    tm = t_ico(1, 3, seed=8, jit=0.0)
    sq.add(tm, lambda f: [Quaternion(V(0, 0, 1), -spin(f) * 0.5) @ (v * 6.0) for v in tm[0]], m_c)
    # ruzgar diski: iki kat, farkli hizla
    for L, (r0, r1, sp, zz) in enumerate(((6.5, 11.0, 1.0, 0.0), (9.0, 14.5, 1.35, 0.25))):
        tg = t_grid(48, 2)

        def fn(f, r0=r0, r1=r1, sp=sp, zz=zz):
            out = []
            for j in range(3):
                r = r0 + (r1 - r0) * j / 2
                for i in range(49):
                    a = 2 * math.pi * i / 48 + spin(f) * sp
                    out.append(V(math.cos(a) * r, math.sin(a) * r, zz * (1 - j / 2) * (1 if i % 2 else -1)))
            return out
        sq.add(tg, fn, m_dk)

    def blade(f, k, lag, side, thick):
        a0 = 2 * math.pi * k / 4 + spin(f) - lag
        out = []
        NV = 4
        for j in range(NV + 1):
            v = j / NV
            for i in range(17):
                u = i / 16
                r = 5.5 + 21.0 * u
                wid = 1.15 * (1 - u) ** 0.8 + 0.04          # kok genis (radyan), uc sivri
                a = a0 - 0.75 * u ** 1.3 + (v - 0.5) * wid   # donusun tersine kivrik
                bul = thick * math.sin(math.pi * v) * (1 - u) ** 0.6 * (1.0 - 0.3 * math.sin(math.pi * u))
                out.append(V(math.cos(a) * r, math.sin(a) * r, side * (bul + 0.15)))
        return out
    for k in range(4):
        for side in (1, -1):
            sq.add(t_grid(16, 4), lambda f, k=k, side=side: blade(f, k, 0.0, side, 2.6), m_bl)
        sq.add(t_grid(16, 4), lambda f, k=k: blade(f, k, 0.32, 1, 1.2), m_gh)
        sq.add(t_grid(16, 4), lambda f, k=k: blade(f, k, 0.62, -1, 0.6), m_gh2)
    for k in range(10):
        tmr = ribbon_topo(12)

        def fn(f, k=k):
            a0 = 2 * math.pi * k / 10 + spin(f) * 1.1
            rr = 20 + 6 * ((k * 7) % 5) / 4
            path = [V(math.cos(a0 - 0.1 * j) * (rr + 0.3 * j), math.sin(a0 - 0.1 * j) * (rr + 0.3 * j), 0.8 * math.sin(j * 0.7 + k)) for j in range(12)]
            return ribbon_pts(path, [0.55 * math.sin(math.pi * j / 11) + 0.02 for j in range(12)], up=V(0, 0, 1), cross=True)
        sq.add(tmr, fn, m_st)
    return sq.build(col, loop=True)


@fx("biju_rasenshuriken_storm", skill="biju_rasenshuriken", anchor="hedef (yerde)", start="shuriken hedefe ulasinca", loop=False, radius_m=55.0,
    notes="kanon patlama (normal Bijudama'yi cuce birakir): 0-8 mor cekirdek parlar ve buyur; 4-30 hedefte basik BEYAZ ruzgar kuresi (iki ters "
          "donen kabuk, R 55) buyur, ICINDE 110 ince beyaz-eflatun ruzgar ignesi kendi eksenlerinde savrulur (coklu kesis); yerde disa "
          "kosan 2 beyaz sok halkasi + 18 isinsal ruzgar kesigi; 50-72 kure disa sacilir, igneler disari firlar ve soner. Turuncu / gri toz yok")
def fx_biju_rasenshuriken_storm(col):
    n = 72
    sq = SF.Seq("kurama_biju_rasenshuriken_storm", n, step=2)
    rnd = random.Random(1011)
    m_n1 = mat("M_kuramarss_needle", tex_streak("kuramarss_needle", WH_L, seed=191, lines=1, core=WH, a_hi=0.9), emit=2.2, alpha=True)
    m_n2 = mat("M_kuramarss_needle2", tex_streak("kuramarss_needle2", WH_D, seed=192, lines=1, core=WH_L, a_hi=0.8), emit=1.8, alpha=True)
    m_sh = mat("M_kuramarss_shell", tex_wind_shell("kuramarss_shell", seed=31, a_hi=0.55), emit=1.6, alpha=True)
    m_sh2 = mat("M_kuramarss_shell2", tex_wind_shell("kuramarss_shell2", seed=32, a_hi=0.35), emit=1.4, alpha=True)
    m_c = mat_rim("M_kuramarss_core", tex_swirl("kuramarss_core", seed=193), rim=(0.95, 0.12, 0.10), emit=1.2, rim_strength=2.4)
    m_rg = mat("M_kuramarss_ring", tex_streak("kuramarss_ring", WH_L, seed=194, lines=2, core=WH, a_hi=0.8), emit=1.8, alpha=True)
    m_cut = mat("M_kuramarss_cut", tex_streak("kuramarss_cut", WH_D, seed=195, lines=1, core=WH, a_hi=0.85), emit=1.2, alpha=True)
    R = 55.0

    def grow(f):
        return 1 - (1 - win(f, 3, 22)) ** 3

    def burst(f):
        return ss(win(f, 50, 72))
    # kabuklar
    for L, (mm, sp, rk) in enumerate(((m_sh, 0.05, 1.0), (m_sh2, -0.08, 0.8))):
        tm = t_sphere(1.0, 32, 16)

        def fn(f, sp=sp, rk=rk, L=L, tm=tm):
            r = R * rk * grow(f) * (1 + 0.25 * burst(f)) * (1 - 0.95 * ss(win(f, 60 + L * 4, 72))) + 0.001
            q = Quaternion(V(0, 0, 1), sp * f)
            return [q @ V(v.x * r, v.y * r, max(-0.05 * r, v.z * r * 0.78)) + V(0, 0, r * 0.32) for v in tm[0]]
        sq.add(tm, fn, mm)
    # cekirdek
    tm = t_ico(1, 3, seed=11, jit=0.0)
    sq.add(tm, lambda f: [Quaternion(V(0, 0, 1), f * 0.5) @ (v * (16 * (1 - (1 - win(f, 0, 6)) ** 2) * (1 - ss(win(f, 22, 40))) + 0.001)) + V(0, 0, R * 0.3) for v in tm[0]], m_c)
    # ruzgar igneleri
    for i in range(110):
        ax = rnd_dir(rnd, 3.2); ax.z *= 0.6; ax.normalize()
        b1 = ax.cross(V(0, 0, 1)).normalized() if abs(ax.z) < 0.9 else V(1, 0, 0); b2 = ax.cross(b1)
        rr = rnd.uniform(0.2, 0.95); sp = rnd.uniform(0.25, 0.6) * rnd.choice((-1, 1)); ln = rnd.uniform(0.5, 1.1); ph = rnd.uniform(0, 6.28)
        cz = rnd.uniform(0.1, 0.7); wd = rnd.uniform(0.5, 1.1); t0 = rnd.uniform(2, 14); tmr = ribbon_topo(7)

        def fn(f, b1=b1, b2=b2, rr=rr, sp=sp, ln=ln, ph=ph, cz=cz, wd=wd, t0=t0):
            g = grow(f) * (1 if f >= t0 else 0.0); out_ = 1 + 1.1 * burst(f); e = 1 - ss(win(f, 56, 72))
            c = V(0, 0, R * 0.32 + R * 0.25 * (cz - 0.4) * g)
            r = R * rr * g * out_ + 0.01
            a0 = ph + sp * f
            path = [c + (b1 * math.cos(a0 + ln * j / 6) + b2 * math.sin(a0 + ln * j / 6)) * r for j in range(7)]
            for p in path:
                if p.z < 0.4:
                    p.z = 0.4
            return ribbon_pts(path, [wd * math.sin(math.pi * j / 6) * e * g + 0.005 for j in range(7)], up=b1.cross(b2))
        sq.add(tmr, fn, m_n1 if i % 3 else m_n2)
    # yerde sok halkalari
    for w in range(2):
        tg = t_grid(64, 1)

        def fn(f, w=w):
            t0 = 4 + w * 14
            k = 1 - (1 - win(f, t0, t0 + 30)) ** 2; e = (1 if f >= t0 else 0) * (1 - ss(win(f, t0 + 18, t0 + 34)))
            rr = 12 + 110 * k; wd = 7 * e + 0.001
            return [V(math.cos(2 * math.pi * i / 64) * (rr + (j - 0.5) * wd), math.sin(2 * math.pi * i / 64) * (rr + (j - 0.5) * wd), 0.6)
                    for j in range(2) for i in range(65)]
        sq.add(tg, fn, m_rg)
    # yerde isinsal ruzgar kesikleri
    for i in range(18):
        a0 = 2 * math.pi * i / 18 + rnd.uniform(-0.12, 0.12); tmr = ribbon_topo(7); ln = rnd.uniform(35, 70)

        def fn(f, a0=a0, ln=ln):
            k = ss(win(f, 6, 24)); e = 1 - ss(win(f, 54, 72))
            path = [V(math.cos(a0 + 0.06 * math.sin(j * 1.9)) * (R * 0.5 + ln * k * j / 6), math.sin(a0 + 0.06 * math.sin(j * 1.9)) * (R * 0.5 + ln * k * j / 6), 0.3)
                    for j in range(7)]
            return ribbon_pts(path, [1.1 * (1 - 0.8 * j / 6) * e * k + 0.001 for j in range(7)], up=V(0, 0, 1), cross=True)
        sq.add(tmr, fn, m_cut)
    return sq.build(col)


STORIES = {
    "chakra_kaina": "# Chakra Kaina (Chakra Kolu) - sahne anlatimi\n\nKaynak: Kurama's_power / Kurama_Vs_Golem (Kurama chakrasindan kollar "
                    "uzatir) ama tek teknik olarak animede ayri sahne yok. Kurama sag elini one savurur; elinin ustunden yari saydam, "
                    "kabarcikli turuncu-kirmizi chakradan dev bir kol firlar, kenarlarindan alev dilleri yalar. Kol hedefe ulasinca bes "
                    "parmakli pence kapanir ve hedefi kavrar; kol kisalarak hedefi Kurama'nin onune surukler, sonra pence bir kez "
                    "sikar - kirmizi kivilcimlar ve halka sacilir - ve kol geri cekilip soner.\n",
    "biju_hoko": "# Biju Hoko (Canavar Kukremesi) - sahne anlatimi\n\nKurama govdesini toplar, gogsunu sisirip basini one firlatir ve "
                 "kukrer. Agzindan koni seklinde, art arda kirmizi-turuncu ses yaylari kosar; aralarinda hiz cizgileri. Koni icindeki "
                 "toprak one suruklenir, otlar ve taslar havalanip geriye savrulur, agaclar yatar. Yakalanan herkes geri itilip bir an "
                 "sersemler.\n",
    "kyubi_biso": "# Kyubi Biso (Dokuz Kuyruk Darbesi) - sahne anlatimi\n\nKurama alcalip agzini acar; dokuz kuyrugunu ortadan disa dogru "
                  "sirayla yukari kaldirip yere carpar. Her darbe yerde uzun bir kor catlak yildizi birakir, kuyrugun izi boyunca "
                  "turuncu chakra dilleri fiskirir, toprak ve kayalar savrulur. Dokuz darbe hizli bir davul ritmi gibi ardarda gelir.\n",
    "bijudama_rendan": "# Bijudama Rendan (Seri Canavar Topu) - sahne anlatimi\n\nKurama Bijudama'yi tek dev top yerine uc kucuk ve hizli "
                       "topa boler: her birini agzinin onunde kisa surede toplar, yutar ve mizrak uclu bir alev kini ile tukurur. Topların "
                       "her biri yere carptiginda kubbe yerine gokyuzune dogru bir alev sutunu fiskirir; uc sutun ardarda yukselir.\n",
    "kokuho": "# Kokuho (Sikistirilmis Chakra Mermisi) - sahne anlatimi\n\nKurama agzini yalnizca bir an aralar; her aralayista agzinin "
              "onunde kucuk bir alev yildizi ve namlu halkalari parlar ve iğne uclu, koyu kirmizi, burgulu bir chakra mermisi cok yuksek "
              "hizla firlar. Uc mermi ardarda gider; carptiklari yerde sivri alev kiymiklari ileri dogru delip gecer.\n",
    "kyubi_tatsumaki": "# Kyubi Tatsumaki (Dokuz Kuyruk Hortumu) - sahne anlatimi\n\nKurama dokuz kuyrugunu bas ustunde hizla dondurur ve "
                       "yumruklarini yere vurur. Hedefin oldugu yerde yerden burgulu turuncu-kirmizi chakra seritleri yukari dolanarak bir "
                       "hortum kurar; cevredeki toprak ve kayalar once iceri cekilip sarmal yukselir, sonunda hortum patlar gibi acilir ve "
                       "her seyi disari firlatir.\n",
    "fu_kanchi": "# Fu Kanchi (Kotu Niyet Algisi) - sahne anlatimi\n\nKanonda Kurama kotu niyeti hisseder (Naruto'ya da kazandirdigi duyu); "
                 "gorunur bir isik yoktur. Bu yuzden sahne sade: Kurama basini egip kulaklarini diker, sonra basini kaldirir; ayaklarinin "
                 "altindan yerde ince, titrek koyu kirmizi dalgalar cok uzaga yayilir. Dalga gizlenen birinin uzerinden gecince o yerde "
                 "yerden kisa kirmizi nabiz cizgileri titrer.\n",
    "kyubi_soga": "# Kyubi Soga (Dokuz Kuyruk Ikiz Pencesi) - sahne anlatimi\n\nKurama once sag, sonra sol elini disaridan iceri savurur; "
                  "her savurusta dort parmak ucundan havada kavisli alev pence izleri kalir. Ucuncu harekette iki yumrugunu birden yere "
                  "indirir: yumruklarin onunden kor yarıklar ileri kosar, yariklardan chakra dilleri fiskirir, kayalar havalanir.\n",
    "biju_rasenshuriken": "# Biju Rasenshuriken - sahne anlatimi\n\nKaynak: Naruto Kurama modunda Biju Rasenshuriken; Kurama'nin kendisi "
                          "icin sahne yok. Kurama arka ayaklari ustune yari dik kalkar, sag elini bas ustune kaldirir; avucunun ustunde "
                          "siyah-mor bir cekirdek dogar, cevresinde turuncu halka ve dort dev kavisli ruzgar kanadi buyuyerek doner. Kurama "
                          "onu firlatir; hedefe ulasinca kanatlar acilip yuzlerce ince ruzgar bicagindan bir firtina kuresi olur, icindeki "
                          "her seyi tekrar tekrar keser, sonra bicaklar disa sacilip soner.\n",
}


# ====================================================================== disa aktarma + bilgi
def build(only=None):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for d in (FXDIR, TMP, os.path.join(TMP, "tex")):
        os.makedirs(d, exist_ok=True)
    for sk, txt in STORIES.items():
        with open(os.path.join(FXDIR, "kurama_%s_story.md" % sk), "w", encoding="utf8") as fh:
            fh.write(txt)
    sc = bpy.context.scene; sc.render.fps = FPS
    col = bpy.data.collections.new("fx"); sc.collection.children.link(col)
    info_path = os.path.join(GLBDIR, "kurama_fx.json")
    allinfo = json.load(open(info_path, encoding="utf8")) if os.path.exists(info_path) else {}
    for name, (fn, info) in FX.items():
        if only and name not in only.split(","):
            continue
        ob = fn(col)
        p = os.path.join(FXDIR, "kurama_%s.glb" % name)
        SF.export_obj(ob, p)
        nv = len(ob.data.vertices); nt = sum(len(pp.vertices) - 2 for pp in ob.data.polygons)
        nk = len(ob.data.shape_keys.key_blocks) - 1
        d = dict(info); d.update({"glb": "fx/kurama_%s.glb" % name, "frames": ob["fx_frames"], "sec": round(ob["fx_frames"] / FPS, 3),
                                  "verts": nv, "tris": nt, "morph_keys": nk, "materials": [m.name for m in ob.data.materials],
                                  "size_unit": "Kurama model metresi (bas tepesi %.2f m); oyunda fx_k = s*D/%.2f" % (HEAD_TOP, HEAD_TOP),
                                  "glb_mb": round(os.path.getsize(p) / 1e6, 2), "cast_shadow": False,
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
    "bijudama_shot": ("bijudama", 95, ("mouth_fly", 30), (0, 6, 12), "q34"),
    "bijudama_blast": (None, 0, ("target", 170), (2, 8, 16, 30, 50, 80), "far"),
    "chakra_kaina": ("sk_chakra_kaina", 4, "hand", (6, 14, 30, 44, 50), "wide"),
    "biju_hoko": ("sk_biju_hoko", 16, "mouth", (2, 8, 14, 22, 30), "wide"),
    "bijudama_rasengan_hand": ("sk_bijudama_rasengan", 12, "hand", (2, 10, 22, 32), "q34"),
    "bijudama_rasengan_dome": ("sk_bijudama_rasengan", 46, ("ground", 40), (4, 10, 20, 32, 50), "wide"),
    "kyubi_biso_impact": ("sk_kyubi_biso", 16, ("ground", -50), (1, 4, 8, 16, 26), "back"),
    "bijudama_rendan_shot": ("sk_bijudama_rendan", 40, ("mouth_fly", 24), (0, 4, 8), "q34"),
    "bijudama_rendan_blast": (None, 0, ("target", 150), (2, 6, 12, 24, 40), "far"),
    "kokuho_muzzle": ("sk_kokuho", 12, "mouth", (1, 3, 5, 8), "q34_near"),
    "kokuho_bullet": ("sk_kokuho", 12, ("mouth_fly", 12), (0, 2, 4), "q34_near"),
    "kokuho_impact": (None, 0, ("bite", 0), (1, 3, 6, 10, 16), "bite"),
    "kyubi_tatsumaki": ("sk_kyubi_tatsumaki", 20, ("target", 120), (6, 20, 40, 52, 60), "far"),
    "fu_kanchi": ("sk_fu_kanchi", 18, ("ground", 0), (6, 16, 26, 36), "wide_high"),
    "kyubi_soga_slash": ("sk_kyubi_soga", 6, ("ground", 0), (2, 4, 6, 10), "q34"),
    "kyubi_soga_crack": ("sk_kyubi_soga", 36, ("ground", 0), (2, 6, 12, 24, 40), "wide"),
    "biju_rasenshuriken": ("sk_biju_rasenshuriken", 30, "hand_up", (0, 6, 12, 18), "q34_high"),
    "biju_rasenshuriken_storm": (None, 0, ("target", 150), (4, 12, 26, 44, 60), "far"),
}


def render(only=None):
    bpy.ops.wm.open_mainfile(filepath=BLEND)
    sys.argv = [sys.argv[0]]
    import kurama as KU
    import shukaku as S
    arm = bpy.data.objects["Kurama_rig"]
    for t in arm.animation_data.nla_tracks:
        t.mute = True
    KU.toonify()
    sc, co = G.render_setup()
    sc.render.resolution_x, sc.render.resolution_y = 640, 480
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
    for m in fxm:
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
    camp = {"q34": ((-130, 150, 70), (0, 40, 28)), "q34_near": ((-70, 90, 50), (0, 34, 30)), "wide": ((-230, 140, 110), (0, 60, 16)),
            "wide_high": ((-250, -60, 260), (0, 0, 0)), "q34_high": ((-110, 120, 150), (0, 10, 40)), "back": ((-150, -170, 90), (0, -40, 20)), "bite": ((-16, -14, 8), (0, 2, 1))}
    model_objs = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith("Kurama")]
    for name, ob in objs.items():
        act, f0, where, frames, cam = SHOW[name]
        ob.hide_render = False
        solo = cam in ("bite",)
        for o in model_objs:
            o.hide_render = solo
        for fe in frames:
            if act:
                n_act = int(bpy.data.actions[act].frame_range[1])
                KU.set_action(arm, act, min(f0 + fe, n_act))
            else:
                KU.set_action(arm, "idle", 0)
            pose = {pb.name: (pb.rotation_quaternion.copy(), pb.location.copy(), pb.scale.copy()) for pb in arm.pose.bones}
            arm.animation_data.action = None
            for pb in arm.pose.bones:
                q_, l_, s_ = pose[pb.name]; pb.rotation_quaternion = q_; pb.location = l_; pb.scale = s_
            sc.frame_set(fe)
            bpy.context.view_layer.update()
            mw = arm.matrix_world
            mouth = mw @ arm.pose.bones["mouth"].head
            hand = mw @ arm.pose.bones["hand.R"].tail
            ob.rotation_mode = 'QUATERNION'; ob.rotation_quaternion = Quaternion()
            if where == "mouth":
                ob.location = mouth
            elif where == "hand":
                ob.location = hand + V(0, 4, 3)
            elif where == "hand_up":
                ob.location = hand + V(0, 0, 18)
            elif where[0] == "mouth_fly":
                ob.location = mouth + V(0, 1, -0.15).normalized() * (where[1] + 130.0 * fe / FPS)
            elif where[0] == "bite":
                ob.location = V(0, 0, 4)
            else:
                ob.location = V(0, where[1], 0)
            bpy.context.view_layer.update()
            cl, ct = camp.get(cam, ((0, 0, 0), (0, 0, 0)))
            if cam == "far":
                ty = where[1]
                cl, ct = ((-150, ty - 150, 80), (0, ty, 20))
            G.shoot(sc, co, os.path.join(TMP, "render", "%s_%03d.png" % (name, fe)), cl, ct, 30)
        ob.hide_render = True
    print("FX_RENDER_OK")


def compose():
    from PIL import Image, ImageDraw
    os.makedirs(SHOTS, exist_ok=True)
    info = json.load(open(os.path.join(GLBDIR, "kurama_fx.json"), encoding="utf8"))
    REF = {"bijudama": ["Kurama_forming_Bijuudama.png", "Kurama_Accumulating_Energy.png"], "chakra_kaina": ["Kurama's_power.png", "Kurama_Vs_Golem.png"],
           "biju_hoko": ["Kyuubi_attack_on_Konoha.png"], "bijudama_rasengan": ["Kurama_Revived.png"]}
    TMP_R = os.path.join(TMP, "render")

    def fit(p, w, h):
        im = Image.open(p).convert("RGB"); im.thumbnail((w, h))
        bg = Image.new("RGB", (w, h), (30, 30, 30)); bg.paste(im, ((w - im.width) // 2, (h - im.height) // 2))
        return bg
    skills = {}
    for name, d in info.items():
        skills.setdefault(d["skill"], []).append(name)
    for sk, parts in skills.items():
        refs = []
        for r in REF.get(sk, []):
            for ext in ("", ".png", ".jpg"):
                pp = os.path.join(REFS, os.path.splitext(r)[0] + ext) if ext else os.path.join(REFS, r)
                if os.path.exists(pp):
                    refs.append(pp); break
        story = os.path.join(FXDIR, "kurama_%s_story.md" % sk)
        rows = [[(os.path.join(TMP_R, "%s_%03d.png" % (nm, f)), "%s kare %d" % (nm, f)) for f in SHOW[nm][3]] for nm in parts if nm in SHOW]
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
        out = os.path.join(SHOTS, "kurama_teknik_%s.png" % sk)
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
