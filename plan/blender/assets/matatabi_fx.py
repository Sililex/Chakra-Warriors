"""Matatabi teknik efektleri - her teknik kendi Blender agi + kendi boyali dokusu (hazir efekt yok). Sablon: shukaku_fx.py
(Seq = sekil anahtari dizisi -> glTF morph hedefi + agirlik animasyonu; yardimci sablonlar oradan).

Matatabi'nin atesi: kivrik alev DILLERI (kendi agi: matatabi.tongue_pts), kokte orta mavi, ucta buz mavisi, ortada siyah kivrik cizgi.
Kaynaklar refs/matatabi/skills (Narutopedia) + kaynak bulunamayanlar icin fx/<teknik>_story.md.

Calistir:  blender -b --python plan/blender/assets/matatabi_fx.py -- build [ad]   (efektler + glb + json)
           blender -b --python plan/blender/assets/matatabi_fx.py -- render [ad]  (model + efekt kare seritleri)
           python plan/blender/assets/matatabi_fx.py compose                       (kaynak | model sayfalari)
Eksen: Blender Z yukari, +Y ileri (agiz / atis yonu); glTF'te +Y yukari, -Z ileri. Birim metre. Kare hizi 30.
"""
import math, os, sys, random, json

ROOT_DIR = r"D:\Naruto 3D Game"
GLBDIR = os.path.join(ROOT_DIR, "_tmp", "assets", "glb", "matatabi")
FXDIR = os.path.join(GLBDIR, "fx")
TMP = os.path.join(ROOT_DIR, "_tmp", "matatabi", "fx")
REFS = os.path.join(ROOT_DIR, "refs", "matatabi", "skills")
REFS0 = os.path.join(ROOT_DIR, "refs", "matatabi")
SHOTS = os.path.join(ROOT_DIR, "Ekran görüntüleri", "2026-12-17", "matatabi")
BLEND = os.path.join(GLBDIR, "matatabi.blend")
FPS = 30

try:
    import bpy, bmesh
    from mathutils import Vector, Matrix, Quaternion
    HAVE_BPY = True
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import gedo_mazo as G
    import shukaku_fx as SF
    import matatabi as MT
    SF.TMP = TMP
    Seq, mat, mat_rim, t_ico, t_sphere, t_grid = SF.Seq, SF.mat, SF.mat_rim, SF.t_ico, SF.t_sphere, SF.t_grid
    ribbon_pts, ribbon_topo, xf, win, rnd_dir, ss = SF.ribbon_pts, SF.ribbon_topo, SF.xf, SF.win, SF.rnd_dir, SF.ss
except ImportError:
    HAVE_BPY = False


def V(*a):
    return Vector(a)


# ====================================================================== dokular
def tex_flame(name, base, mid, tip, ink, edge, seed=1, T=256, ink_on=True):
    """alev dili dokusu (v kok->uc): 3 ton bant + kenar tonu + ortada kivrik murekkep cizgisi"""
    import numpy as np
    v, u = np.meshgrid((np.arange(T) + 0.5) / T, (np.arange(T) + 0.5) / T, indexing='ij')
    w = SF._noise2(u, v, 4, seed) * 0.12
    col = np.ones((T, T, 3)) * np.array(base)
    col = np.where((v + w > 0.36)[..., None], np.array(mid), col)
    col = np.where((v + w > 0.70)[..., None], np.array(tip), col)
    col = np.where((np.abs(u - 0.5) * 2 > 0.84)[..., None], np.array(edge), col)
    if ink_on:
        cx = 0.5 + 0.16 * np.sin(v * 7.0 + seed)
        line = (np.abs(u - cx) < 0.07 * (1 - v) + 0.01) & (v < 0.6) & (v > 0.08)
        col = np.where(line[..., None], np.array(ink), col)
    img = np.ones((T, T, 4), dtype=np.float32); img[..., :3] = col
    return SF.save_png(os.path.join(TMP, "tex", name + ".png"), img)


BLUE = dict(base=(0.16, 0.40, 0.88), mid=(0.42, 0.68, 0.98), tip=(0.78, 0.92, 1.0), ink=(0.02, 0.025, 0.07), edge=(0.07, 0.17, 0.55))
ORANGE = dict(base=(0.86, 0.22, 0.04), mid=(1.0, 0.56, 0.10), tip=(1.0, 0.90, 0.52), ink=(0.45, 0.07, 0.02), edge=(0.62, 0.10, 0.03))


def m_blue(name, seed=1, emit=1.3, ink=True):
    return mat(name, tex_flame(name, seed=seed, ink_on=ink, **BLUE), emit=emit)


def m_orange(name, seed=1, emit=1.6):
    return mat(name, tex_flame(name, seed=seed, ink_on=False, **ORANGE), emit=emit)


def m_char(name, seed=3):
    """kavrulmus zemin: koyu kul + lacivert kor benekleri"""
    return mat(name, SF.tex_sand(name, (0.16, 0.15, 0.18), (0.08, 0.08, 0.11), (0.24, 0.26, 0.36), seed=seed, streak=0.6, streak_sc=10))


# ====================================================================== alev dili sablonu (kendi agi)
NRING, NSEG = 6, 9
_TOPO = None


def tongue_tmpl():
    global _TOPO
    if _TOPO is None:
        _TOPO = MT.tongue_topo(NRING, NSEG)
    fs, uvs = _TOPO
    return ([V(0, 0, 0)] * (NRING * NSEG + 1), fs, uvs)


def tp(base, d, side, L, W, bend=0.25, wav=1.0, ph=0.0):
    """alev dili kose listesi; L ~ 0 ise koke cokmus (gorunmez)"""
    if L < 0.02 or W < 0.005:
        return [base.copy() for _ in range(NRING * NSEG + 1)]
    if abs(d.normalized().dot(side.normalized())) > 0.97:
        side = side + V(0.31, 0.17, 0.05)
    return MT.tongue_pts(base, d, side, L, W, bend, wav, ph, NRING, NSEG)


def add_tongue(sq, m, fn):
    sq.add(tongue_tmpl(), fn, m)


def ground_strip(cx, cy, ang, L, W, z=0.08):
    """zeminde uclari sivri serit (pence yarigi / yanik iz): t_grid(16,2) kose sirasi"""
    out = []
    ca, sa = math.cos(ang), math.sin(ang)
    for j in range(3):
        for i in range(17):
            u = i / 16
            w = W * math.sin(math.pi * u) ** 0.7 * (j - 1)
            ly = (u - 0.5) * L
            out.append(V(cx + ca * w - sa * ly, cy + sa * w + ca * ly, z))
    return out


def disc_pts(R0, R1, nu, nv, z=0.06, wob=0.06, seed=0):
    out = []
    r_ = random.Random(seed)
    jit = [1 + r_.uniform(-wob, wob) for _ in range(nu + 1)]
    jit[-1] = jit[0]
    for j in range(nv + 1):
        for i in range(nu + 1):
            a = 2 * math.pi * i / nu
            r = (R0 + (R1 - R0) * j / nv) * jit[i]
            out.append(V(math.cos(a) * r, math.sin(a) * r, z))
    return out


# ====================================================================== efekt tanimlari
FX = {}


def fx(name, **info):
    def deco(fn):
        FX[name] = (fn, info)
        return fn
    return deco


RIM_MATATABI = (0.55, 0.70, 1.0)


# ---------------------------------------------------------------- BIJUDAMA (Matatabi_using_Tailed_Beast_Ball, Bijudama_1, Tailed_Beast_Balls)
@fx("bijudama_charge", skill="bijudama", anchor="mouth", start="bijudama aksiyonu kare 8", loop=False,
    notes="kaynak Matatabi_using_Tailed_Beast_Ball: agzin onunde mor-lacivert top; cevrede cok sayida acik mavi + az koyu kirmizi chakra topu. "
          "0-64 toplar sarmalla toplanir, 8-60 top buyur (r 8 m) ve cevresinde Matatabi'nin kendi mavi alev dilleri yalar, 64-72 sikisir (r 3.4), 72-80 yutulur")
def fx_bijudama_charge(col):
    n = 96
    sq = Seq("matatabi_bijudama_charge", n)
    rnd = random.Random(21)
    m_b = mat("M_mtbj_blue", SF.tex_orb("mtbj_blue", (0.36, 0.66, 1.0), (0.90, 0.97, 1.0)), emit=1.6)
    m_r = mat("M_mtbj_red", SF.tex_orb("mtbj_red", (0.55, 0.04, 0.10), (1.0, 0.5, 0.55)), emit=1.3)
    m_c = mat_rim("M_mtbj_core", SF.tex_chakra("mtbj_core", dark=(0.06, 0.03, 0.16), hi=(0.40, 0.35, 0.95)), rim=RIM_MATATABI)
    m_f = m_blue("M_mtbj_flame", seed=2)

    def ctr(f):
        g = ss(win(f, 8, 60)) * (1 - 0.58 * ss(win(f, 64, 72))) * (1 - ss(win(f, 72, 80)))
        return g, V(0, 3.0 + 6.0 * g, 2.0 * g) * (1 - ss(win(f, 72, 80)))
    for i in range(64):
        r0 = rnd.uniform(16, 36); d = rnd_dir(rnd, 2.2, V(0, 1, 0.3).normalized())
        t0 = rnd.uniform(2, 48); dur = rnd.uniform(12, 20)
        spin = rnd.uniform(1.0, 2.2) * rnd.choice((-1, 1))
        sz = rnd.uniform(1.2, 2.2) if i % 4 else rnd.uniform(0.9, 1.5)
        tm = t_ico(1.0, 2, seed=i, jit=0.02)
        ax = d.cross(V(0, 0, 1)).normalized() if abs(d.z) < 0.95 else V(1, 0, 0)

        def fn(f, d=d, r0=r0, t0=t0, dur=dur, spin=spin, sz=sz, tm=tm, ax=ax):
            k = win(f, t0, t0 + dur)
            if f < t0 - 6 or k >= 1:
                return xf(tm[0], V(0, 3, 0), scale=0.001)
            appear = win(f, t0 - 6, t0)
            r = r0 * (1 - k ** 1.6)
            q = Quaternion(ax, spin * k * math.pi)
            return xf(tm[0], q @ (d * r) + ctr(f)[1], scale=sz * appear * (1 - 0.6 * k))
        sq.add(tm, fn, m_b if i % 4 else m_r)
    tm = t_sphere(1.0, 32, 16)

    def core(f):
        g, c = ctr(f)
        R = 8.0 * g
        out = []
        for v in tm[0]:
            w = 1 + 0.07 * math.sin(v.x * 3 + f * 0.5) * math.sin(v.z * 4 + f * 0.35) + 0.05 * math.sin(v.y * 5 - f * 0.6)
            out.append(Quaternion(V(0.3, 0.2, 1).normalized(), f * 0.09) @ (v * R * w) + c)
        return out
    sq.add(tm, core, m_c)
    for i in range(16):
        d = rnd_dir(rnd, 3.2); ph = rnd.uniform(0, 6.28); Lm = rnd.uniform(4, 7)

        def fn(f, d=d, ph=ph, Lm=Lm):
            g, c = ctr(f)
            R = 8.0 * g
            dd = Quaternion(V(0, 0, 1), f * 0.05) @ d
            L = Lm * g * (0.8 + 0.2 * math.sin(f * 0.6 + ph))
            return tp(c + dd * R * 0.85, dd + V(0, -0.3, 0.4), V(0, 0, 1) if abs(dd.z) < 0.9 else V(1, 0, 0), L, L * 0.34, 0.3, 1.0, ph + f * 0.4)
        add_tongue(sq, m_f, fn)
    return sq.build(col)


@fx("bijudama_shot", skill="bijudama", anchor="mouth -> hedef", start="bijudama aksiyonu kare 95 (atis)", loop=True,
    notes="ucan top dongusu: r 8 m mor-lacivert cekirdek + yorungede mavi / kirmizi toplar + arkada savrulan mavi alev dilleri. Oneri hiz 120 m/s, carpma yaricapi 45 m")
def fx_bijudama_shot(col):
    n = 20
    sq = Seq("matatabi_bijudama_shot", n, step=2)
    rnd = random.Random(23)
    m_c = mat_rim("M_mtbjs_core", SF.tex_chakra("mtbjs_core", dark=(0.06, 0.03, 0.16), hi=(0.40, 0.35, 0.95), seed=9), rim=RIM_MATATABI, emit=1.4)
    m_b = mat("M_mtbjs_blue", SF.tex_orb("mtbjs_blue", (0.36, 0.66, 1.0), (0.90, 0.97, 1.0)), emit=1.6)
    m_r = mat("M_mtbjs_red", SF.tex_orb("mtbjs_red", (0.55, 0.04, 0.10), (1.0, 0.5, 0.55)), emit=1.3)
    m_f = m_blue("M_mtbjs_flame", seed=4)
    tm = t_sphere(1.0, 32, 16)

    def core(f):
        ph = 2 * math.pi * f / n
        return [Quaternion(V(0, 1, 0), ph) @ (v * 8.0 * (1 + 0.06 * math.sin(v.x * 3 + ph) * math.sin(v.z * 4 + 2 * ph))) for v in tm[0]]
    sq.add(tm, core, m_c)
    for i in range(14):
        tmi = t_ico(1, 2, seed=50 + i, jit=0.02)
        ax = rnd_dir(rnd, 3.2); r = rnd.uniform(9.5, 12.5); ph0 = rnd.uniform(0, 6.28); sz = rnd.uniform(0.8, 1.5)
        b1 = ax.cross(V(0, 0, 1)).normalized() if abs(ax.z) < 0.9 else V(1, 0, 0); b2 = ax.cross(b1)

        def fn(f, r=r, ph0=ph0, sz=sz, b1=b1, b2=b2, tmi=tmi):
            a = ph0 + 2 * math.pi * f / n
            return xf(tmi[0], (b1 * math.cos(a) + b2 * math.sin(a)) * r, scale=sz)
        sq.add(tmi, fn, m_r if i % 4 == 0 else m_b)
    for i in range(12):
        a0 = 2 * math.pi * i / 12; Lm = rnd.uniform(14, 24)

        def fn(f, a0=a0, Lm=Lm):
            ph = 2 * math.pi * f / n
            rd = V(math.cos(a0), 0, math.sin(a0))
            return tp(rd * 6.5 + V(0, -3, 0), V(0, -1, 0) + rd * 0.25, rd, Lm * (0.85 + 0.15 * math.sin(ph + a0)), 4.0, 0.15, 1.2, ph * 2 + a0)
        add_tongue(sq, m_f, fn)
    return sq.build(col, loop=True)


@fx("bijudama_blast", skill="bijudama", anchor="carpma noktasi (yer)", start="top hedefe carptiginda", loop=False,
    notes="onayli Shukaku patlama duzeni, Matatabi renginde: 0-3 dort kollu parlama yildizi; 2-24 kubbe (ic krem-beyaz isik yumrulari, orta "
          "yari saydam buz mavisi, dis yari saydam mor-lacivert; R 48 m), 24-45 kaynar, 45-70 soner; yerde 115 m'ye acilan sok halkasi + Saturn halkasi; "
          "kubbe eteginde 36 mavi alev dili (Matatabi atesi) 10-60; toz kabarmalari, mantar sutunu, 140 kaya, 40'tan sonra kenari yanan 38 m krater. Opak duz beyaz yok")
def fx_bijudama_blast(col):
    n = 90
    sq = Seq("matatabi_bijudama_blast", n)
    rnd = random.Random(31)
    m_core = mat("M_mtbb_core", SF.tex_band("mtbb_core", (0.66, 0.74, 1.0), (0.48, 0.52, 0.96), seed=12), emit=2.0)
    m_mid = mat("M_mtbb_mid", SF.tex_band("mtbb_mid", (0.60, 0.82, 1.0), (0.38, 0.58, 0.96), seed=13, alpha=(0.3, 0.6)), emit=1.6, alpha=True)
    m_rim = mat("M_mtbb_rim", SF.tex_band("mtbb_rim", (0.34, 0.22, 0.66), (0.18, 0.10, 0.42), seed=14, alpha=(0.15, 0.5)), emit=1.0, alpha=True)
    m_fl = mat("M_mtbb_flash", SF.tex_wind("mtbb_flash", tint=(0.92, 0.97, 1.0), seed=15, lines=1), emit=3.0, alpha=True)
    m_sh = mat("M_mtbb_shock", SF.tex_wind("mtbb_shock", tint=(0.80, 0.90, 1.0), seed=16, lines=3), emit=1.5, alpha=True)
    m_d = mat("M_mtbb_dust", SF.tex_sand("mtbb_dust", (0.52, 0.45, 0.36), (0.36, 0.30, 0.24), (0.62, 0.55, 0.44), seed=17))
    m_col = mat("M_mtbb_column", SF.tex_sand("mtbb_column", (0.44, 0.44, 0.54), (0.30, 0.30, 0.40), (0.58, 0.58, 0.68), seed=18))
    m_rk = mat("M_mtbb_rock", SF.tex_sand("mtbb_rock", (0.42, 0.39, 0.36), (0.26, 0.24, 0.23), (0.56, 0.52, 0.47), seed=19))
    m_cr = m_char("M_mtbb_crater", seed=20)
    m_f = m_blue("M_mtbb_flame", seed=6)
    R = 48.0

    def grow(f):
        return 1 - (1 - win(f, 2, 24)) ** 2.4

    def fade(f):
        return 1 - ss(win(f, 45, 72))
    for k in range(4):
        tmr = ribbon_topo(9)
        a = k * math.pi / 2

        def fn(f, a=a, k=k):
            e = (1 - win(f, 0, 4)) if f <= 4 else 0.0
            Ln = (60 if k % 2 == 0 else 38) * (0.6 + 0.4 * win(f, 0, 2))
            d = V(math.cos(a), 0, math.sin(a))
            return ribbon_pts([V(0, 0, 14) + d * (Ln * (j / 8 - 0.5) * 2) for j in range(9)],
                              [3.0 * e * (1 - abs(j / 4 - 1)) ** 2.5 + 0.001 for j in range(9)], up=V(0, 1, 0))
        sq.add(tmr, fn, m_fl)
    tiers = ((18, 0.42, (15, 21), m_core, 0.0), (18, 0.82, (9, 13), m_mid, 0.05), (26, 1.0, (7, 11), m_rim, 0.12))
    for ti, (cnt, rf, rr_, m, lag) in enumerate(tiers):
        for i in range(cnt):
            d = rnd_dir(rnd, 1.5, V(0, 0, 1)); d.z = abs(d.z) * 0.85 + 0.1; d.normalize()
            rr = rnd.uniform(*rr_); ph = rnd.uniform(0, 6.28)
            tm = t_ico(1, 2, seed=100 + ti * 50 + i, jit=0.05)

            def fn(f, d=d, rr=rr, ph=ph, tm=tm, rf=rf, lag=lag, ti=ti):
                g = grow(f - lag * 20)
                fd = fade(f - ti * 4) if ti else (1 - ss(win(f, 34, 56)))
                s_ = rr * (0.12 + 0.88 * g) * (1 + 0.08 * math.sin(f * 0.35 + ph)) * fd + 0.001
                c = d * (R * rf * g * (0.85 + 0.15 * fd)) + V(0, 0, -6 * (1 - fd))
                return xf(tm[0], c, Quaternion(V(0, 0, 1), f * 0.01 + ph), s_)
            sq.add(tm, fn, m)
    for (z0, r0, r1, f0, f1, w0) in ((0.6, 10, 115, 3, 30, 9.0), (18.0, 30, 80, 6, 26, 4.0)):
        tg = t_grid(48, 1)

        def ring(f, z0=z0, r0=r0, r1=r1, f0=f0, f1=f1, w0=w0):
            k = 1 - (1 - win(f, f0, f1)) ** 2
            e = (1 - ss(win(f, f1 - 8, f1 + 4))) * (1 if f >= f0 else 0)
            rr = r0 + (r1 - r0) * k; w = w0 * e + 0.001
            return [V(math.cos(2 * math.pi * i / 48) * (rr + (j - 0.5) * w), math.sin(2 * math.pi * i / 48) * (rr + (j - 0.5) * w), z0 + (j - 0.5) * w * 0.15)
                    for j in range(2) for i in range(49)]
        sq.add(tg, ring, m_sh)
    # kubbe eteginde Matatabi'nin mavi alev dilleri
    for i in range(36):
        a = 2 * math.pi * i / 36 + rnd.uniform(-0.05, 0.05); ph = rnd.uniform(0, 6.28); Lm = rnd.uniform(14, 24); t0 = rnd.uniform(8, 16)

        def fn(f, a=a, ph=ph, Lm=Lm, t0=t0):
            rd = V(math.cos(a), math.sin(a), 0)
            k = ss(win(f, t0, t0 + 12)) * (1 - ss(win(f, 50, 66)))
            r = R * (0.75 + 0.35 * win(f, t0, 50))
            return tp(rd * r, V(0, 0, 1) + rd * 0.35, rd, Lm * k * (0.85 + 0.15 * math.sin(f * 0.5 + ph)), Lm * 0.3 * k, 0.3, 1.0, ph + f * 0.35)
        add_tongue(sq, m_f, fn)
    for i in range(60):
        a = 2 * math.pi * i / 60 + rnd.uniform(-0.04, 0.04); rmax = rnd.uniform(70, 95); sz = rnd.uniform(5, 9)
        tm = t_ico(1, 2, seed=400 + i, jit=0.22)

        def fn(f, a=a, rmax=rmax, sz=sz, tm=tm):
            k = 1 - (1 - win(f, 8, 70)) ** 2.0
            r = 20 + (rmax - 20) * k
            s_ = sz * (0.3 + 0.9 * ss(win(f, 8, 26))) * (1 - ss(win(f, 66, 90))) + 0.001
            return xf(tm[0], V(math.cos(a) * r, math.sin(a) * r, s_ * 0.5 + 9 * k), scale=(s_ * 1.3, s_ * 1.3, s_ * 0.85))
        sq.add(tm, fn, m_d)
    for i in range(26):
        u = i / 25; a = rnd.uniform(0, 6.28); off = rnd.uniform(0, 10); sz = rnd.uniform(9, 14) * (1.3 if u > 0.75 else 1.0)
        tm = t_ico(1, 2, seed=600 + i, jit=0.2)

        def fn(f, u=u, a=a, off=off, sz=sz, tm=tm):
            k = ss(win(f, 28 + 10 * u, 70))
            spread = off + (28 * k if u > 0.75 else 0)
            return xf(tm[0], V(math.cos(a) * spread, math.sin(a) * spread, 15 + 70 * u * k), scale=sz * k * (1 - ss(win(f, 74, 90))) + 0.001)
        sq.add(tm, fn, m_col)
    for i in range(140):
        d = rnd_dir(rnd, 1.2, V(0, 0, 1)); sp = rnd.uniform(25, 70); sz = rnd.uniform(0.6, 2.8)
        tm = t_ico(1, 0, seed=200 + i, jit=0.35, stretch=(1, rnd.uniform(0.6, 1.3), rnd.uniform(0.5, 0.9)))
        ax = rnd_dir(rnd, 3.2); spin = rnd.uniform(4, 12); t0 = rnd.uniform(4, 10)

        def fn(f, d=d, sp=sp, sz=sz, tm=tm, ax=ax, spin=spin, t0=t0):
            t = max(0.0, (f - t0) / FPS)
            p = d * sp * t + V(0, 0, -9.8 * 0.5 * t * t) + V(0, 0, 2)
            if p.z < sz * 0.5:
                p.z = sz * 0.5
            return xf(tm[0], p, Quaternion(ax, spin * t), sz * (1.0 if f >= t0 else 0.001) * (1 - ss(win(f, 74, 90))) + 0.001)
        sq.add(tm, fn, m_rk)
    tg = t_grid(40, 8)

    def crater(f):
        k = ss(win(f, 30, 50))
        out = []
        for j in range(9):
            v = j / 8
            for i in range(41):
                a = 2 * math.pi * i / 40
                r = 38 * v * (0.3 + 0.7 * k) + 0.01
                z = 0.12 + (1.6 * math.exp(-((v - 0.92) / 0.07) ** 2)) * k
                out.append(V(math.cos(a) * r * (1 + 0.04 * math.sin(a * 7)), math.sin(a) * r, z if k > 0.01 else -0.5))
        return out
    sq.add(tg, crater, m_cr)
    return sq.build(col)


# ---------------------------------------------------------------- BAKENEKO SICRAYISI (neko_pounce_story.md, Storm 4 sicrama kareleri)
def claw_gouges(sq, m_c, m_f, rnd, cx, cy, L, t_in, t_out, n_f=5, fan=0.12, gap=3.0, ang0=0.0):
    for k in (-1, 0, 1):
        ang = ang0 + k * fan
        tg = t_grid(16, 2)
        x0 = cx + k * gap * math.cos(ang0); y0 = cy - k * gap * math.sin(ang0)

        def fn(f, x0=x0, y0=y0, ang=ang):
            g = ss(win(f, t_in, t_in + 4)) * (1 - ss(win(f, t_out - 6, t_out)))
            return ground_strip(x0 - math.sin(ang) * L * 0.5 * (1 - g), y0 + math.cos(ang) * L * 0.5 * (1 - g), ang, L * g + 0.01, 0.9 * g + 0.001)
        sq.add(tg, fn, m_c)
        for j in range(n_f):
            u = (j + 0.5) / n_f; ph = rnd.uniform(0, 6.28); Lm = rnd.uniform(3, 6)

            def fl(f, x0=x0, y0=y0, ang=ang, u=u, ph=ph, Lm=Lm):
                k_ = ss(win(f, t_in + 2 + 4 * u, t_in + 8 + 4 * u)) * (1 - ss(win(f, t_out - 10, t_out - 2)))
                ly = (u - 0.5) * L
                b = V(x0 - math.sin(ang) * ly, y0 + math.cos(ang) * ly, 0.1)
                return tp(b, V(0, 0, 1) + V(-math.sin(ang), math.cos(ang), 0) * 0.3, V(math.cos(ang), math.sin(ang), 0), Lm * k_, Lm * 0.36 * k_, 0.3, 1, ph + f * 0.5)
            add_tongue(sq, m_f, fl)


def land_ring(sq, m_f, rnd, cnt, r0, r1, Lm, t_in, t_out, c=None):
    c = V(0, 0, 0) if c is None else c
    for i in range(cnt):
        a = 2 * math.pi * i / cnt + rnd.uniform(-0.08, 0.08); ph = rnd.uniform(0, 6.28); L0 = Lm * rnd.uniform(0.7, 1.2)

        def fn(f, a=a, ph=ph, L0=L0):
            rd = V(math.cos(a), math.sin(a), 0)
            k = win(f, t_in, t_in + 8)
            e = math.sin(math.pi * min(1.0, k * 1.4)) if k < 0.72 else 1.0
            e = e * (1 - ss(win(f, t_out - 10, t_out)))
            return tp(c + rd * (r0 + (r1 - r0) * ss(k)), rd + V(0, 0, 0.55), V(0, 0, 1), L0 * e, L0 * 0.36 * e, 0.35, 1, ph + f * 0.5)
        add_tongue(sq, m_f, fn)


@fx("neko_pounce", skill="neko_pounce", anchor="on patilerin ortasi (yer)", start="sk_neko_pounce kare 26 / pounce kare 30", loop=False,
    notes="kendi anlatim (neko_pounce_story.md): 3 paralel pence yarigi (22 m) yerde acilir, icinden mavi alev dilleri; konus noktasindan 24 dilli konma halkasi")
def fx_neko_pounce(col):
    n = 30
    sq = Seq("matatabi_neko_pounce", n)
    rnd = random.Random(41)
    m_c = m_char("M_mtnp_gouge", seed=21); m_f = m_blue("M_mtnp_flame", seed=7)
    claw_gouges(sq, m_c, m_f, rnd, 0, 13, 22, 0, 30)
    land_ring(sq, m_f, rnd, 24, 3, 14, 6.0, 0, 26)
    return sq.build(col)


# ---------------------------------------------------------------- AO-BI DAMA (aobi_dama_story.md, Storm 4 g_A_46.7 carpma)
@fx("aobi_dama_ball", skill="aobi_dama", anchor="mouth -> hedef", start="sk_aobi_dama kare 14 / charge kare 24", loop=True,
    notes="ucan mavi alev topu dongusu: r 2.6 m buz mavisi cekirdek + geriye savrulan donen 14 alev dili. Oneri hiz 70 m/s")
def fx_aobi_dama_ball(col):
    n = 20
    sq = Seq("matatabi_aobi_dama_ball", n, step=2)
    rnd = random.Random(51)
    m_core = mat("M_mtad_core", SF.tex_band("mtad_core", (0.86, 0.95, 1.0), (0.62, 0.84, 1.0), seed=22, sc=4), emit=2.0)
    m_f = m_blue("M_mtad_flame", seed=8)
    tm = t_ico(1, 2, seed=5, jit=0.08)
    sq.add(tm, lambda f: xf(tm[0], V(0, 0, 0), Quaternion(V(0, 1, 0), 2 * math.pi * f / n), 2.6 * (1 + 0.05 * math.sin(4 * math.pi * f / n))), m_core)
    for i in range(14):
        d0 = rnd_dir(rnd, 2.0, V(0, -1, 0)); ph = rnd.uniform(0, 6.28); Lm = rnd.uniform(4.5, 8.0)

        def fn(f, d0=d0, ph=ph, Lm=Lm):
            a = 2 * math.pi * f / n
            d = Quaternion(V(0, 1, 0), a) @ d0
            b = d * 2.2
            dir_ = (d * 0.4 + V(0, -1, 0)).normalized()
            return tp(b, dir_, d, Lm * (0.85 + 0.15 * math.sin(2 * a + ph)), Lm * 0.36, 0.3, 1.2, ph + 2 * a)
        add_tongue(sq, m_f, fn)
    return sq.build(col, loop=True)


@fx("aobi_dama_burn", skill="aobi_dama", anchor="carpma noktasi (yer)", start="top carptiginda; oyun yanik suresince dongu", loop=True,
    notes="6 m kavrulmus daire + uzerinde 18 kisa mavi alev dili (her biri kendi fazinda titrer), 60 karelik dikissiz dongu")
def fx_aobi_dama_burn(col):
    n = 60
    sq = Seq("matatabi_aobi_dama_burn", n, step=3)
    rnd = random.Random(53)
    m_c = m_char("M_mtab_char", seed=23); m_f = m_blue("M_mtab_flame", seed=9)
    tg = t_grid(24, 3)
    pts0 = disc_pts(0.0, 7.0, 24, 3, seed=1)
    sq.add(tg, lambda f: pts0, m_c)
    for i in range(18):
        a = rnd.uniform(0, 6.28); r = 6.0 * math.sqrt(rnd.random()); ph = rnd.uniform(0, 6.28); kq = rnd.choice((1, 2, 3)); Lm = rnd.uniform(2.6, 5.5)

        def fn(f, a=a, r=r, ph=ph, kq=kq, Lm=Lm):
            w = 2 * math.pi * f / n * kq
            b = V(math.cos(a) * r, math.sin(a) * r, 0.1)
            return tp(b, V(0.15 * math.sin(w + ph), 0.15 * math.cos(w + ph), 1), V(math.cos(a), math.sin(a), 0), Lm * (0.75 + 0.25 * math.sin(w + ph)),
                      Lm * 0.38, 0.3, 1, ph + w)
        add_tongue(sq, m_f, fn)
    return sq.build(col, loop=True)


# ---------------------------------------------------------------- KAEN (kaen_breath_story.md)
@fx("kaen_breath", skill="kaen_breath", anchor="mouth (agiz yonu +Y)", start="sk_kaen_breath kare 14-60 / breath kare 12-46", loop=True,
    notes="kendi anlatim: agizdan 60 m'lik koni akis; birbirini kovalayan 44 kivrik alev dili (kokte 3 m, uzakta 16 m genislik) + cekirdekte "
          "buz mavisi alev yumrulari. 30 karelik dikissiz dongu; hasar konisi oneri 60 m / 15 derece")
def fx_kaen_breath(col):
    n = 30
    sq = Seq("matatabi_kaen_breath", n, step=2)
    rnd = random.Random(61)
    m_f = m_blue("M_mtkb_flame", seed=10)
    m_core = mat("M_mtkb_core", SF.tex_band("mtkb_core", (0.86, 0.95, 1.0), (0.60, 0.82, 1.0), seed=24, sc=4), emit=2.0)
    for i in range(44):
        u0 = i / 44 + rnd.uniform(-0.01, 0.01); a = rnd.uniform(0, 6.28); rj = rnd.uniform(0.3, 1.0); ph = rnd.uniform(0, 6.28)

        def fn(f, u0=u0, a=a, rj=rj, ph=ph):
            u = (u0 + f / n) % 1.0
            r = (1.0 + 7.5 * u) * rj
            rd = V(math.cos(a + u * 2.0), 0, math.sin(a + u * 2.0))
            b = V(0, 2 + 58 * u, 0) + rd * r + V(0, 0, 3.0 * u * u)
            sz = math.sin(math.pi * u) ** 0.6
            L = (5 + 9 * u) * sz
            return tp(b, (V(0, 1, 0.12) + rd * 0.35).normalized(), rd if abs(rd.z) > 0.2 else V(0, 0, 1), L, L * 0.4, 0.35, 1.2, ph + u * 9)
        add_tongue(sq, m_f, fn)
    for i in range(10):
        u0 = i / 10

        def fn(f, u0=u0, tm=t_ico(1, 1, seed=70 + i, jit=0.15)):
            u = (u0 + f / n) % 1.0
            return xf(tm[0], V(0, 3 + 50 * u, 1.5 * u * u), Quaternion(V(0, 1, 0), u * 6), (1.5 + 4.0 * u) * math.sin(math.pi * u) ** 0.5 + 0.001)
        tmi = t_ico(1, 1, seed=70 + i, jit=0.15)
        sq.add(tmi, lambda f, fn=fn: fn(f), m_core)
    return sq.build(col, loop=True)


# ---------------------------------------------------------------- AO-BI RINKAKU (aobi_rinkaku_story.md)
@fx("aobi_rinkaku", skill="aobi_rinkaku", anchor="hedef zemini (halka merkezi)", start="sk_aobi_rinkaku kare 34", loop=False,
    notes="kendi anlatim: 28 m yaricapta 36 dev alev dili sirayla fiskirir (0-18), cit 18-40 titrer, kare 40 ortada patlama (buz mavisi cekirdek "
          "R 12 + 30 disa acilan dil), 60-72 soner; yanik halka kalir. Hasar: halka disina cikan yanar, merkez patlama kare 40")
def fx_aobi_rinkaku(col):
    n = 72
    sq = Seq("matatabi_aobi_rinkaku", n)
    rnd = random.Random(71)
    m_f = m_blue("M_mtar_flame", seed=11)
    m_c = m_char("M_mtar_char", seed=25)
    m_core = mat("M_mtar_core", SF.tex_band("mtar_core", (0.92, 0.97, 1.0), (0.62, 0.84, 1.0), seed=26, sc=4), emit=2.2)
    tg = t_grid(48, 2)

    def ringc(f):
        k = ss(win(f, 0, 18))
        out = []
        for j in range(3):
            for i in range(49):
                a = 2 * math.pi * i / 48
                if a > 2 * math.pi * k + 0.01:
                    a = 2 * math.pi * k
                r = 28 + (j - 1) * 4.0
                out.append(V(math.cos(a) * r, math.sin(a) * r, 0.07))
        return out
    sq.add(tg, ringc, m_c)
    for i in range(36):
        a = 2 * math.pi * i / 36; t0 = 18.0 * i / 36; ph = rnd.uniform(0, 6.28); Lm = rnd.uniform(14, 22)

        def fn(f, a=a, t0=t0, ph=ph, Lm=Lm):
            rd = V(math.cos(a), math.sin(a), 0)
            k = ss(win(f, t0, t0 + 8)) * (1 - ss(win(f, 58, 72)))
            lean = 0.25 + 0.3 * ss(win(f, 40, 56))
            return tp(rd * 28, V(0, 0, 1) - rd * lean, -rd, Lm * k * (0.88 + 0.12 * math.sin(f * 0.45 + ph)), Lm * 0.3 * k, 0.3, 1.0, ph + f * 0.4)
        add_tongue(sq, m_f, fn)
    tm = t_ico(1, 2, seed=9, jit=0.1)
    sq.add(tm, lambda f: xf(tm[0], V(0, 0, 4 * ss(win(f, 40, 50))), Quaternion(V(0, 0, 1), f * 0.05),
                            12 * ss(win(f, 40, 50)) * (1 - ss(win(f, 50, 64))) + 0.001), m_core)
    for i in range(30):
        d = rnd_dir(rnd, 1.3, V(0, 0, 1)); ph = rnd.uniform(0, 6.28); Lm = rnd.uniform(10, 16)

        def fn(f, d=d, ph=ph, Lm=Lm):
            k = ss(win(f, 40, 48)) * (1 - ss(win(f, 56, 68)))
            g = ss(win(f, 40, 56))
            return tp(d * (3 + 12 * g), d, V(0, 0, 1) if abs(d.z) < 0.9 else V(1, 0, 0), Lm * k, Lm * 0.34 * k, 0.3, 1, ph + f * 0.4)
        add_tongue(sq, m_f, fn)
    return sq.build(col)


# ---------------------------------------------------------------- BAKENEKO RENGEKI (bakeneko_rengeki_story.md, Storm 4 g_A_51.7 alev izi)
@fx("bakeneko_rengeki", skill="bakeneko_rengeki", anchor="her sicrayisin konus noktasi (yer), yon +Y", start="sk_bakeneko_rengeki kare 20 / 44 / 68", loop=False,
    notes="kendi anlatim: -30 m geriden konusa uzanan yay boyunca asili kalan 18 alev dili (sonuyor), konusta 3 pence yarigi + 16 dilli kisa halka; 24 kare, her sicrayista bir kez")
def fx_bakeneko_rengeki(col):
    n = 24
    sq = Seq("matatabi_bakeneko_rengeki", n)
    rnd = random.Random(81)
    m_f = m_blue("M_mtbr_flame", seed=12); m_c = m_char("M_mtbr_gouge", seed=27)
    for i in range(18):
        s_ = i / 17; ph = rnd.uniform(0, 6.28); Lm = rnd.uniform(5, 9)

        def fn(f, s_=s_, ph=ph, Lm=Lm):
            b = V(rnd_off[0] * 0, -30 + 30 * s_, 18 * math.sin(math.pi * s_) + 2)
            k = (1 - ss(win(f, 2 + 10 * s_, 10 + 12 * s_)))
            return tp(b, V(0, -1, 0.5), V(0, 0, 1), Lm * k, Lm * 0.36 * k, 0.35, 1, ph + f * 0.5)
        rnd_off = (0,)
        add_tongue(sq, m_f, fn)
    claw_gouges(sq, m_c, m_f, rnd, 0, 8, 16, 0, 24, n_f=3, gap=2.4)
    land_ring(sq, m_f, rnd, 16, 2, 10, 4.5, 0, 20)
    return sq.build(col)


# ---------------------------------------------------------------- BYOEN HOKA (Cat_Flame_Roaring_Fire: turuncu-sari dev ates topu)
@fx("byoen_hoka_ball", skill="byoen_hoka", anchor="mouth -> hedef", start="sk_byoen_hoka kare 30", loop=True,
    notes="kaynak Cat_Flame_Roaring_Fire: dev turuncu-sari ates topu (r 9 m), sari-beyaz cekirdek, cevresinde 20 turuncu dil + Matatabi'nin "
          "8 mavi alev tutami. Oneri hiz 60 m/s")
def fx_byoen_hoka_ball(col):
    n = 20
    sq = Seq("matatabi_byoen_hoka_ball", n, step=2)
    rnd = random.Random(91)
    m_o = mat("M_mtbh_body", SF.tex_band("mtbh_body", (1.0, 0.58, 0.10), (0.96, 0.40, 0.06), seed=28, sc=5), emit=2.0)
    m_y = mat("M_mtbh_core", SF.tex_band("mtbh_core", (1.0, 0.95, 0.70), (1.0, 0.84, 0.40), seed=29, sc=4), emit=2.6)
    m_fo = m_orange("M_mtbh_flame", seed=13); m_fb = m_blue("M_mtbh_wisp", seed=14)
    tm = t_ico(1, 3, seed=3, jit=0.04)
    sq.add(tm, lambda f: xf(tm[0], V(0, 0, 0), Quaternion(V(0.2, 1, 0.1).normalized(), 2 * math.pi * f / n), 9.0), m_o)
    tm2 = t_ico(1, 2, seed=4, jit=0.06)
    sq.add(tm2, lambda f: xf(tm2[0], V(0, 2.5, 0.5), Quaternion(V(0, 1, 0), -2 * math.pi * f / n), 6.2), m_y)
    for i in range(20):
        d0 = rnd_dir(rnd, 3.0); ph = rnd.uniform(0, 6.28); Lm = rnd.uniform(5, 9)

        def fn(f, d0=d0, ph=ph, Lm=Lm):
            a = 2 * math.pi * f / n
            d = Quaternion(V(0, 1, 0), a) @ d0
            return tp(d * 8.2, (d + V(0, -0.8, 0.3)).normalized(), d, Lm * (0.85 + 0.15 * math.sin(2 * a + ph)), Lm * 0.4, 0.3, 1.1, ph + 2 * a)
        add_tongue(sq, m_fo, fn)
    for i in range(8):
        a0 = 2 * math.pi * i / 8; Lm = rnd.uniform(8, 12)

        def fn(f, a0=a0, Lm=Lm):
            a = a0 + 2 * math.pi * f / n
            rd = V(math.cos(a), 0, math.sin(a))
            return tp(rd * 9.0 + V(0, -4, 0), V(0, -1, 0) + rd * 0.3, rd, Lm, Lm * 0.3, 0.3, 1.2, a * 2)
        add_tongue(sq, m_fb, fn)
    return sq.build(col, loop=True)


@fx("byoen_hoka_impact", skill="byoen_hoka", anchor="carpma noktasi (yer)", start="top carptiginda", loop=False,
    notes="binayi yikip betonu eriten patlama: 0-3 parlama, 2-20 turuncu kubbe (R 26: sari-beyaz cekirdek, turuncu orta, koyu kizil dis), "
          "etekte 28 turuncu dil, 20'den sonra erimis zemin (turuncu kor) kalici; duman yok")
def fx_byoen_hoka_impact(col):
    n = 60
    sq = Seq("matatabi_byoen_hoka_impact", n)
    rnd = random.Random(93)
    m_core = mat("M_mtbi_core", SF.tex_band("mtbi_core", (1.0, 0.96, 0.78), (1.0, 0.86, 0.46), seed=30), emit=2.6)
    m_mid = mat("M_mtbi_mid", SF.tex_band("mtbi_mid", (1.0, 0.56, 0.10), (0.94, 0.38, 0.05), seed=31), emit=2.0)
    m_rim = mat("M_mtbi_rim", SF.tex_band("mtbi_rim", (0.62, 0.12, 0.04), (0.40, 0.06, 0.03), seed=32, alpha=(0.3, 0.7)), emit=1.2, alpha=True)
    m_fo = m_orange("M_mtbi_flame", seed=15)
    m_mo = mat("M_mtbi_molten", SF.tex_sand("mtbi_molten", (0.95, 0.42, 0.08), (0.30, 0.08, 0.04), (1.0, 0.78, 0.30), seed=33, streak=1.0, streak_sc=12), emit=1.4)
    m_fl = mat("M_mtbi_flash", SF.tex_wind("mtbi_flash", tint=(1.0, 0.95, 0.80), seed=34, lines=1), emit=3.0, alpha=True)
    R = 26.0
    for k in range(4):
        tmr = ribbon_topo(9); a = k * math.pi / 2

        def fn(f, a=a, k=k):
            e = (1 - win(f, 0, 4)) if f <= 4 else 0.0
            d = V(math.cos(a), 0, math.sin(a)); Ln = 34 if k % 2 == 0 else 22
            return ribbon_pts([V(0, 0, 8) + d * (Ln * (j / 8 - 0.5) * 2) for j in range(9)], [2.0 * e * (1 - abs(j / 4 - 1)) ** 2.5 + 0.001 for j in range(9)], up=V(0, 1, 0))
        sq.add(tmr, fn, m_fl)
    for ti, (cnt, rf, rr_, m) in enumerate(((12, 0.4, (8, 11), m_core), (16, 0.8, (5, 7), m_mid), (22, 1.0, (4, 6), m_rim))):
        for i in range(cnt):
            d = rnd_dir(rnd, 1.5, V(0, 0, 1)); d.z = abs(d.z) * 0.85 + 0.1; d.normalize()
            rr = rnd.uniform(*rr_); ph = rnd.uniform(0, 6.28); tm = t_ico(1, 2, seed=300 + ti * 40 + i, jit=0.06)

            def fn(f, d=d, rr=rr, ph=ph, tm=tm, rf=rf, ti=ti):
                g = 1 - (1 - win(f, 2 + ti * 2, 20)) ** 2.4
                fd = 1 - ss(win(f, 26 + ti * 4, 48 + ti * 3))
                return xf(tm[0], d * (R * rf * g) + V(0, 0, -4 * (1 - fd)), Quaternion(V(0, 0, 1), ph + f * 0.02),
                          rr * (0.15 + 0.85 * g) * fd * (1 + 0.08 * math.sin(f * 0.4 + ph)) + 0.001)
            sq.add(tm, fn, m)
    for i in range(28):
        a = 2 * math.pi * i / 28; ph = rnd.uniform(0, 6.28); Lm = rnd.uniform(9, 15)

        def fn(f, a=a, ph=ph, Lm=Lm):
            rd = V(math.cos(a), math.sin(a), 0)
            k = ss(win(f, 6, 16)) * (1 - ss(win(f, 40, 56)))
            return tp(rd * R * 0.9, V(0, 0, 1) + rd * 0.4, rd, Lm * k, Lm * 0.36 * k, 0.3, 1, ph + f * 0.4)
        add_tongue(sq, m_fo, fn)
    tg = t_grid(32, 4)
    pts_m = disc_pts(0.0, 22.0, 32, 4, z=0.09, wob=0.12, seed=3)
    sq.add(tg, lambda f: [p * (0.05 + 0.95 * ss(win(f, 14, 30))) + V(0, 0, 0.09) for p in pts_m], m_mo)
    return sq.build(col)


# ---------------------------------------------------------------- DAIBYO SOGEKI (Matatabi.png acik mavi hilal pence tirnaklari)
@fx("daibyo_sogeki", skill="daibyo_sogeki", anchor="govde onunde zemin ~(0, 26, 0)", start="sk_daibyo_sogeki kare 10 (temas kare 20)", loop=False,
    notes="kaynak Matatabi.png (acik mavi hilal tirnaklar) + Claw_Creation: iki pati, her biri 4 hilal bicak izi yukaridan capraz iner (X, 2-12), "
          "yerde X yarik + icinden mavi diller (10-26), 30'da soner")
def fx_daibyo_sogeki(col):
    n = 30
    sq = Seq("matatabi_daibyo_sogeki", n)
    rnd = random.Random(101)
    import numpy as np
    T_ = 128
    v, u = np.meshgrid((np.arange(T_) + 0.5) / T_, (np.arange(T_) + 0.5) / T_, indexing='ij')
    colr = np.ones((T_, T_, 3)) * np.array((0.55, 0.82, 1.0))
    colr = np.where((np.abs(v - 0.5) < 0.22)[..., None], np.array((0.86, 0.96, 1.0)), colr)
    colr = np.where((np.abs(v - 0.5) > 0.42)[..., None], np.array((0.22, 0.48, 0.92)), colr)
    img = np.ones((T_, T_, 4), dtype=np.float32); img[..., :3] = colr
    m_b = mat("M_mtds_blade", SF.save_png(os.path.join(TMP, "tex", "mtds_blade.png"), img), emit=2.0)
    m_c = m_char("M_mtds_gouge", seed=35); m_f = m_blue("M_mtds_flame", seed=16)
    for sx in (1, -1):
        for k in range(4):
            off = (k - 1.5) * 2.6

            def fn(f, sx=sx, off=off):
                h = ss(win(f, 2, 12))
                path = []; ws = []
                for j in range(14):
                    s_ = h - 0.45 * (1 - j / 13)
                    s_ = max(0.0, min(1.0, s_))
                    a = math.radians(-60 + 120 * s_)
                    p = V(sx * (16 * math.sin(a) * -1) + off * 0.4, off * 0.8 + 4 * math.cos(a), 32 * (1 - s_) + 1)
                    path.append(p)
                    ws.append(1.1 * math.sin(math.pi * j / 13) * (1 - ss(win(f, 12, 20))) + 0.001)
                return ribbon_pts(path, ws, up=V(0, 1, 0), cross=False)
            sq.add(ribbon_topo(14), fn, m_b)
    for sx in (1, -1):
        ang = sx * math.radians(38)
        tg = t_grid(16, 2)

        def gfn(f, ang=ang):
            g = ss(win(f, 10, 14)) * (1 - ss(win(f, 26, 30)))
            return ground_strip(0, 0, ang, 30 * g + 0.01, 1.4 * g + 0.001)
        sq.add(tg, gfn, m_c)
        for j in range(7):
            uu = (j + 0.5) / 7; ph = rnd.uniform(0, 6.28); Lm = rnd.uniform(4, 8)

            def fl(f, ang=ang, uu=uu, ph=ph, Lm=Lm):
                k = ss(win(f, 12 + 4 * uu, 18 + 4 * uu)) * (1 - ss(win(f, 24, 30)))
                ly = (uu - 0.5) * 30
                b = V(-math.sin(ang) * ly, math.cos(ang) * ly, 0.1)
                return tp(b, V(0, 0, 1), V(math.cos(ang), math.sin(ang), 0), Lm * k, Lm * 0.36 * k, 0.3, 1, ph + f * 0.5)
            add_tongue(sq, m_f, fl)
    return sq.build(col)


# ---------------------------------------------------------------- NIBI RENGOKUEN (nibi_rengokuen_story.md)
@fx("nibi_rengokuen", skill="nibi_rengokuen", anchor="hedef zemini", start="sk_nibi_rengokuen kare 38", loop=False,
    notes="kendi anlatim: 16 m yanik daire; 3 sarmal kol halinde 66 alev dili donerek 70 m'ye yukselir (0-20), hortum 20-70 doner ve ice ceker "
          "(cekirdekte buz mavisi sutun), kare 70 tepeden disa patlar, 75-90 soner")
def fx_nibi_rengokuen(col):
    n = 90
    sq = Seq("matatabi_nibi_rengokuen", n)
    rnd = random.Random(111)
    m_f = m_blue("M_mtnr_flame", seed=17); m_c = m_char("M_mtnr_char", seed=36)
    m_core = mat("M_mtnr_core", SF.tex_band("mtnr_core", (0.88, 0.96, 1.0), (0.60, 0.82, 1.0), seed=37, sc=4), emit=2.0)
    tg = t_grid(32, 3)
    pts_d = disc_pts(0.0, 16.0, 32, 3, seed=4)
    sq.add(tg, lambda f: [p * (0.05 + 0.95 * ss(win(f, 0, 10))) + V(0, 0, 0.07) for p in pts_d], m_c)
    for arm_ in range(3):
        for j in range(22):
            hu = j / 21; ph = rnd.uniform(0, 6.28); Lm = rnd.uniform(7, 11)

            def fn(f, arm_=arm_, hu=hu, ph=ph, Lm=Lm):
                grow = ss(win(f, 0 + 14 * hu, 8 + 14 * hu))
                h = 70 * hu
                r = (14 - 8 * hu) * (1 - 0.15 * ss(win(f, 20, 70)))
                a = 2 * math.pi * arm_ / 3 + hu * 5.5 + f * 0.22
                rd = V(math.cos(a), math.sin(a), 0); tg_ = V(-math.sin(a), math.cos(a), 0)
                b = rd * r + V(0, 0, h)
                k = grow * (1 - ss(win(f, 76, 88)))
                if f > 70:
                    b = b + rd * (f - 70) * 2.2 + V(0, 0, -(f - 70) * 0.4)
                    d = (rd + V(0, 0, 0.3)).normalized()
                else:
                    d = (V(0, 0, 1) + tg_ * 0.8 - rd * 0.2).normalized()
                return tp(b, d, rd, Lm * k, Lm * 0.36 * k, 0.3, 1.1, ph + f * 0.5)
            add_tongue(sq, m_f, fn)
    for i in range(8):
        hu = (i + 0.5) / 8; tm = t_ico(1, 1, seed=120 + i, jit=0.15)

        def fn(f, hu=hu, tm=tm):
            k = ss(win(f, 10 + 10 * hu, 24 + 10 * hu)) * (1 - ss(win(f, 68, 78)))
            return xf(tm[0], V(0, 0, 70 * hu), Quaternion(V(0, 0, 1), f * 0.3 + hu * 3), (5.0 - 2.0 * hu) * k + 0.001)
        sq.add(tm, fn, m_core)
    return sq.build(col)


# ====================================================================== cikti
def build(only=None):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for d in (FXDIR, TMP, os.path.join(TMP, "tex")):
        os.makedirs(d, exist_ok=True)
    sc = bpy.context.scene; sc.render.fps = FPS
    col = bpy.data.collections.new("fx"); sc.collection.children.link(col)
    info_path = os.path.join(FXDIR, "matatabi_fx.json")
    allinfo = json.load(open(info_path, encoding="utf8")) if os.path.exists(info_path) else {}
    for name, (fn, info) in FX.items():
        if only and name not in only.split(","):
            continue
        ob = fn(col)
        p = os.path.join(FXDIR, "matatabi_%s.glb" % name)
        SF.export_obj(ob, p)
        nv = len(ob.data.vertices); nt = sum(len(pp.vertices) - 2 for pp in ob.data.polygons)
        nk = len(ob.data.shape_keys.key_blocks) - 1
        d = dict(info); d.update({"glb": os.path.relpath(p, GLBDIR).replace("\\", "/"),
                                  "frames": ob["fx_frames"], "sec": round(ob["fx_frames"] / FPS, 3), "verts": nv, "tris": nt, "morph_keys": nk,
                                  "materials": [m.name for m in ob.data.materials],
                                  "rim_color": ([[round(float(c), 3) for c in m["rim_color"]] for m in ob.data.materials if "rim_color" in m][:1] or [None])[0]})
        allinfo[name] = d
        print("FX_OK", name, nv, nt, nk)
    with open(info_path, "w", encoding="utf8") as fh:
        json.dump(allinfo, fh, indent=1, ensure_ascii=False)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(TMP, "fx.blend"))


# her efekt: (aksiyon, efekt basi karesi, yer, efekt kareleri, kamera)
SHOW = {
    "bijudama_charge": ("bijudama", 8, "mouth", (6, 24, 44, 60, 70), "q34"),
    "bijudama_shot": ("bijudama", 95, ("mouth_fly", 40), (0, 6, 12), "q34"),
    "bijudama_blast": (None, 0, ("target", 150), (2, 10, 20, 36, 60), "far"),
    "neko_pounce": ("sk_neko_pounce", 26, ("ground", 14), (1, 4, 10, 18, 26), "q34_wide"),
    "aobi_dama_ball": ("sk_aobi_dama", 14, ("mouth_fly", 18), (0, 6, 12), "q34"),
    "aobi_dama_burn": (None, 0, ("target", 60), (0, 20, 40), "near"),
    "kaen_breath": ("sk_kaen_breath", 20, "mouth", (0, 10, 20), "wide"),
    "aobi_rinkaku": (None, 0, ("target", 90), (6, 14, 30, 44, 54, 66), "far"),
    "bakeneko_rengeki": ("sk_bakeneko_rengeki", 20, ("ground", 22), (0, 4, 10, 18), "q34_wide"),
    "byoen_hoka_ball": ("sk_byoen_hoka", 30, ("mouth_fly", 22), (0, 6, 12), "q34"),
    "byoen_hoka_impact": (None, 0, ("target", 110), (2, 8, 18, 34, 56), "far"),
    "daibyo_sogeki": ("sk_daibyo_sogeki", 10, ("ground", 26), (2, 6, 10, 16, 24), "q34_wide"),
    "nibi_rengokuen": (None, 0, ("target", 100), (6, 16, 34, 60, 74, 84), "far_high"),
}


def render(only=None):
    bpy.ops.wm.open_mainfile(filepath=BLEND)
    arm = bpy.data.objects["Matatabi_rig"]
    for t in arm.animation_data.nla_tracks:
        t.mute = True
    fl = bpy.data.objects.get("Matatabi_flames")
    if fl and fl.data.shape_keys and fl.data.shape_keys.animation_data:
        for t in fl.data.shape_keys.animation_data.nla_tracks:
            t.mute = True
    MT.toonify()
    sc, co = G.render_setup()
    sc.render.resolution_x, sc.render.resolution_y = 800, 600
    sc.eevee.taa_render_samples = 8
    sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0.30, 0.50, 0.78, 1)
    MT.S.matte_ground()
    col = bpy.data.collections.new("fx"); sc.collection.children.link(col)
    os.makedirs(os.path.join(TMP, "tex"), exist_ok=True)
    os.makedirs(os.path.join(TMP, "render"), exist_ok=True)
    objs = {}
    for name, (fn, info) in FX.items():
        if only and name not in only.split(","):
            continue
        objs[name] = fn(col)
        objs[name].hide_render = True
    camp = {"q34": ((-110, 130, 45), (0, 34, 26)), "wide": ((-150, 60, 55), (0, 50, 22)), "q34_wide": ((-120, 110, 50), (0, 14, 18))}
    for name, ob in objs.items():
        act, f0, where, frames, cam = SHOW[name]
        ob.hide_render = False
        for fe in frames:
            if act:
                n_act = int(bpy.data.actions[act].frame_range[1])
                MT.set_action(arm, act, min(f0 + fe, n_act))
            else:
                MT.set_action(arm, "idle", 0)
            pose = {pb.name: (pb.rotation_quaternion.copy(), pb.location.copy(), pb.scale.copy()) for pb in arm.pose.bones}
            arm.animation_data.action = None
            for pb in arm.pose.bones:
                q, l, s_ = pose[pb.name]; pb.rotation_quaternion = q; pb.location = l; pb.scale = s_
            sc.frame_set(fe)
            mw = arm.matrix_world
            mouth = mw @ arm.pose.bones["mouth"].tail
            fwd = V(0, 1, 0)
            if where == "mouth":
                ob.location = mouth
            elif where[0] == "mouth_fly":
                ob.location = mouth + fwd * (where[1] + 60.0 * fe / FPS)
            else:
                ob.location = V(0, where[1], 0)
            bpy.context.view_layer.update()
            cl, ct = camp.get(cam, ((0, 0, 0), (0, 0, 0)))
            if cam in ("far", "far_high", "near"):
                ty = where[1]
                cl, ct = {"far": ((-85, ty - 85, 50), (0, ty, 12)), "far_high": ((-120, ty - 120, 100), (0, ty, 30)),
                          "near": ((-22, ty - 22, 14), (0, ty, 1))}[cam]
            G.shoot(sc, co, os.path.join(TMP, "render", "%s_%03d.png" % (name, fe)), cl, ct, 30)
        ob.hide_render = True
    print("FX_RENDER_OK")


def compose():
    from PIL import Image, ImageDraw
    os.makedirs(SHOTS, exist_ok=True)
    info = json.load(open(os.path.join(FXDIR, "matatabi_fx.json"), encoding="utf8"))
    REF = {"bijudama": ["Matatabi_using_Tailed_Beast_Ball.png@0", "Bijudama.png", "bijudama_blast_flash_star.png", "bijudama_blast_dome_ring3.png", "bijudama_blast_dome_dust.png"],
           "byoen_hoka": ["Cat_Flame_Roaring_Fire.png"], "daibyo_sogeki": ["Matatabi.png@0", "Claw_Creation_Technique.png"],
           "neko_pounce": ["storm/g_A_18.4.png@0", "storm/g_B_20.png@0"], "bakeneko_rengeki": ["storm/g_A_51.7.png@0"], "aobi_dama": ["storm/g_A_46.7.png@0"]}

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
            p = os.path.join(REFS0 if r.endswith("@0") else REFS, r.replace("@0", ""))
            if os.path.exists(p):
                refs.append(p)
        story = os.path.join(FXDIR, "%s_story.md" % sk)
        rows = [[(os.path.join(TMP, "render", "%s_%03d.png" % (nm, f)), "%s kare %d" % (nm, f)) for f in SHOW[nm][3]] for nm in parts]
        W, H = 400, 300
        cols = max([len(r) for r in rows] + [max(1, len(refs))])
        sh = Image.new("RGB", (W * cols, (H + 22) * (len(rows) + 1)), (16, 16, 16)); d_ = ImageDraw.Draw(sh)
        x0 = 0
        for i, p in enumerate(refs[:cols]):
            d_.text((i * W + 4, 4), "KAYNAK: " + os.path.basename(p), fill=(255, 255, 0)); sh.paste(fit(p, W, H), (i * W, 22)); x0 = (i + 1) * W
        if os.path.exists(story) and x0 < W * cols:
            txt = open(story, encoding="utf8").read()
            lines = []
            for ln in txt.split("\n"):
                while len(ln) > 70:
                    lines.append(ln[:70]); ln = ln[70:]
                lines.append(ln)
            d_.text((x0 + 6, 6), "KENDI ANLATIM (%s_story.md):\n" % sk + "\n".join(lines[:22]), fill=(255, 255, 0))
        for r_, row in enumerate(rows):
            for i, (p, lab) in enumerate(row):
                x = i * W; y = (r_ + 1) * (H + 22)
                d_.text((x + 4, y + 4), "MODEL: " + lab, fill=(255, 255, 255))
                if os.path.exists(p):
                    sh.paste(fit(p, W, H), (x, y + 22))
        out = os.path.join(SHOTS, "matatabi_teknik_%s.png" % sk)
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
