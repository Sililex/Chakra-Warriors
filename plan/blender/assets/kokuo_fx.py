"""Kokuo teknik efektleri - her teknik kendi Blender agi + kendi boyali dokusu (hazir efekt yok). Tesisat: shukaku_fx.py
(Seq = sekil anahtari dizisi -> glTF morph hedefi + agirlik animasyonu; mat / mat_rim / export_obj yalniz tesisat). Bicim, hareket, doku
burada sifirdan: Kokuo'nun Futton buhari = (1) karnabahar gibi lopli kaynar buhar yumrulari (t_billow), (2) Han'in bedeninden yukselen
halat gibi kivrik buhar seritleri (rope), (3) basincli jet cizgileri; renk sicak krem / seftali (kaynar), toon 3 ton + kivrik anime cizgisi.
Kaynaklar refs/bijuu/kokuo (Kokuos_Tailed_Beast_Ball, Tsunoori, Fungokyaku, Steam_Armour_Anime, Skilled_Mist, storm/) + fx/<teknik>_story.md.

Calistir:  blender -b --python plan/blender/assets/kokuo_fx.py -- build [ad]   (efektler + glb + json)
           blender -b --python plan/blender/assets/kokuo_fx.py -- render [ad]  (model + efekt kare seritleri)
           python plan/blender/assets/kokuo_fx.py compose                       (kaynak | model sayfalari)
Eksen: Blender Z yukari, +Y ileri (agiz / atis yonu); glTF'te +Y yukari, -Z ileri. Birim metre (Kokuo modeli: omuz ~31 m). Kare hizi 30.
"""
import math, os, sys, random, json

ROOT_DIR = r"D:\Naruto 3D Game"
GLBDIR = os.path.join(ROOT_DIR, "_tmp", "assets", "glb", "kokuo")
FXDIR = os.path.join(GLBDIR, "fx")
TMP = os.path.join(ROOT_DIR, "_tmp", "kokuo", "fx")
REFS = os.path.join(ROOT_DIR, "refs", "bijuu", "kokuo")
SHOTS = os.path.join(ROOT_DIR, "Ekran görüntüleri", "2026-12-17", "kokuo")
BLEND = os.path.join(GLBDIR, "kokuo.blend")
FPS = 30

try:
    import bpy, bmesh
    from mathutils import Vector, Matrix, Quaternion
    HAVE_BPY = True
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import gedo_mazo as G
    import shukaku_fx as SF
    import kokuo as KK
    SF.TMP = TMP
    Seq, mat, mat_rim, t_grid, xf = SF.Seq, SF.mat, SF.mat_rim, SF.t_grid, SF.xf
except ImportError:
    HAVE_BPY = False


def V(*a):
    return Vector(a)


def ss(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def win(f, a, b):
    return max(0.0, min(1.0, (f - a) / max(1e-6, b - a)))


def bell(f, a, b, c, d):
    """a-b yukselir, b-c tam, c-d soner"""
    return ss(win(f, a, b)) * (1 - ss(win(f, c, d)))


# ====================================================================== dokular (Kokuo'ya ozgu)
def _n2(x, y, sc, seed):
    return SF._noise2(x, y, sc, seed)


def _save(name, img):
    return SF.save_png(os.path.join(TMP, "tex", name + ".png"), img)


STEAM = dict(hi=(0.99, 0.975, 0.95), mid=(0.93, 0.89, 0.85), lo=(0.82, 0.74, 0.72), line=(0.62, 0.52, 0.52))
SCALD = dict(hi=(1.0, 0.95, 0.88), mid=(0.98, 0.84, 0.74), lo=(0.90, 0.66, 0.58), line=(0.70, 0.40, 0.36))


def tex_steam(name, pal=STEAM, seed=1, T=256, alpha=0.92, curls=True):
    """kaynar buhar yumrusu: 3 ton toon (ust acik, orta krem, alt sicak golge) + kivrik anime cizgileri (buharin icindeki kivrimlar);
    alfa kenarda toon kesik (yumusak sis degil)"""
    import numpy as np
    y, x = np.meshgrid((np.arange(T) + 0.5) / T, (np.arange(T) + 0.5) / T, indexing='ij')
    w = _n2(x, y, 4, seed) * 0.18 + _n2(x, y, 12, seed + 1) * 0.06
    lat = y + w
    col = np.ones((T, T, 3)) * np.array(pal["mid"])
    col = np.where((lat > 0.58)[..., None], np.array(pal["hi"]), col)
    col = np.where((lat < 0.30)[..., None], np.array(pal["lo"]), col)
    if curls:
        # kivrik cizgiler: virgul / sarmal yaylari (Skilled_Mist + Storm buhari)
        for k in range(7):
            cx = (k * 0.37 + seed * 0.13) % 1.0; cy = 0.25 + 0.5 * ((k * 0.61 + seed * 0.29) % 1.0); r0 = 0.06 + 0.03 * (k % 3)
            ang = np.arctan2(y - cy, x - cx); rr = np.hypot(x - cx, y - cy)
            spiral = np.abs(rr - r0 * (1 + 0.55 * ((ang + math.pi) / (2 * math.pi)))) < 0.007
            arc = (ang > -0.2) & (ang < 2.6)
            col = np.where((spiral & arc)[..., None], np.array(pal["line"]), col)
    img = np.ones((T, T, 4), dtype=np.float32); img[..., :3] = col
    edge = _n2(x, y, 8, seed + 3)
    img[..., 3] = np.where(edge > 0.18, alpha, alpha * 0.55)
    return _save(name, img)


def tex_jet(name, tint=(0.98, 0.95, 0.90), core=(1.0, 1.0, 0.98), seed=2, T=256):
    """basincli buhar jeti: u boyunca akan sik cizgiler, ortada parlak cekirdek, kenarda saydam"""
    import numpy as np
    y, x = np.meshgrid((np.arange(T) + 0.5) / T, (np.arange(T) + 0.5) / T, indexing='ij')
    w = _n2(x * 0.3, y, 6, seed)
    s_ = np.abs(np.sin((y * 14 + w * 1.6) * math.pi))
    streak = np.clip(1 - s_ / 0.45, 0, 1)
    cen = 1 - np.abs(y - 0.5) * 2
    col = np.array(tint)[None, None, :] * (0.88 + 0.12 * streak[..., None])
    col = np.where((cen > 0.62)[..., None], np.array(core), col)
    img = np.ones((T, T, 4), dtype=np.float32); img[..., :3] = col
    img[..., 3] = np.clip((0.35 + 0.65 * streak) * np.clip(cen * 1.6, 0, 1) * np.clip(np.sin(x * math.pi) * 1.8, 0, 1), 0, 1)
    return _save(name, img)


def tex_boil(name, seed=3, T=512, ring=(0.98, 0.86, 0.76), dot=(0.92, 0.74, 0.62)):
    """kaynayan zemin: islak koyu toprak + seftali-krem kabarcik halkalari + ince buhar lekesi"""
    import numpy as np
    y, x = np.meshgrid((np.arange(T) + 0.5) / T, (np.arange(T) + 0.5) / T, indexing='ij')
    n = _n2(x, y, 10, seed) * 0.6 + _n2(x, y, 30, seed + 1) * 0.4
    col = np.where((n > 0.55)[..., None], np.array((0.46, 0.38, 0.33)), np.array((0.36, 0.29, 0.26)))
    rnd = random.Random(seed)
    for _ in range(90):
        cx, cy, r = rnd.random(), rnd.random(), rnd.uniform(0.008, 0.03)
        d = np.hypot(x - cx, y - cy)
        col = np.where((np.abs(d - r) < 0.0035)[..., None], np.array(ring), col)
        col = np.where((d < r * 0.45)[..., None], np.array(dot), col)
    img = np.ones((T, T, 4), dtype=np.float32); img[..., :3] = col
    return _save(name, img)


def tex_earth(name, base=(0.50, 0.40, 0.29), dark=(0.36, 0.28, 0.20), light=(0.62, 0.51, 0.37), seed=4, T=256):
    """toprak / kaya: 3 ton toprak rengi (gri-beyaz toz yok)"""
    import numpy as np
    y, x = np.meshgrid((np.arange(T) + 0.5) / T, (np.arange(T) + 0.5) / T, indexing='ij')
    n = _n2(x, y, 6, seed) * 0.6 + _n2(x, y, 18, seed + 1) * 0.4
    col = np.where((n > 0.62)[..., None], np.array(light), np.where((n < 0.36)[..., None], np.array(dark), np.array(base)))
    sp = _n2(x, y, 64, seed + 2)
    col = np.where((sp > 0.82)[..., None], col * 0.8, col)
    img = np.ones((T, T, 4), dtype=np.float32); img[..., :3] = col
    return _save(name, img)


def tex_kk_core(name, seed=5, T=256):
    """Kokuo bijudama cekirdegi: koyu mor-siyah, ortadan disa acilan girdap kollari + mor-lacivert bulut lekeleri (Kokuos_Tailed_Beast_Ball)"""
    import numpy as np
    y, x = np.meshgrid((np.arange(T) + 0.5) / T, (np.arange(T) + 0.5) / T, indexing='ij')
    ang = x * 2 * math.pi; lat = (y - 0.5) * math.pi
    w = _n2(x, y, 5, seed) * 1.4
    arms = np.abs(np.sin(ang * 3 + lat * 5 + w * 2.2))
    blot = _n2(x, y, 9, seed + 1)
    col = np.ones((T, T, 3)) * np.array((0.07, 0.03, 0.12))
    col = np.where((blot > 0.58)[..., None], np.array((0.17, 0.08, 0.28)), col)
    col = np.where((arms < 0.14)[..., None], np.array((0.36, 0.20, 0.58)), col)
    col = np.where((blot < 0.22)[..., None], np.array((0.03, 0.01, 0.06)), col)
    img = np.ones((T, T, 4), dtype=np.float32); img[..., :3] = col
    return _save(name, img)


def tex_ring_orb(name, rim=(0.40, 0.72, 1.0), inner=(0.12, 0.30, 0.70), T=128):
    """mavi chakra halkasi (Kokuos_Tailed_Beast_Ball): parlak kenar, koyu ic"""
    import numpy as np
    y, x = np.meshgrid((np.arange(T) + 0.5) / T, (np.arange(T) + 0.5) / T, indexing='ij')
    lat = np.abs(y - 0.5) * 2
    col = np.where((lat < 0.55)[..., None], np.array(rim), np.array(inner))
    col = np.where((lat < 0.25)[..., None], np.array((0.85, 0.95, 1.0)), col)
    img = np.ones((T, T, 4), dtype=np.float32); img[..., :3] = col
    return _save(name, img)


def tex_mottle(name, base=(0.50, 0.08, 0.06), dark=(0.28, 0.03, 0.03), hi=(0.85, 0.30, 0.18), seed=6, T=128):
    """kirmizi chakra topu: benekli koyu kirmizi"""
    import numpy as np
    y, x = np.meshgrid((np.arange(T) + 0.5) / T, (np.arange(T) + 0.5) / T, indexing='ij')
    n = _n2(x, y, 8, seed)
    col = np.where((n > 0.6)[..., None], np.array(hi), np.where((n < 0.4)[..., None], np.array(dark), np.array(base)))
    img = np.ones((T, T, 4), dtype=np.float32); img[..., :3] = col
    return _save(name, img)


def tex_flash(name, tint=(1.0, 0.94, 0.86), T=256, core=(1, 1, 1), core_at=0.6):
    import numpy as np
    y, x = np.meshgrid((np.arange(T) + 0.5) / T, (np.arange(T) + 0.5) / T, indexing='ij')
    cen = 1 - np.abs(y - 0.5) * 2
    img = np.ones((T, T, 4), dtype=np.float32); img[..., :3] = np.array(tint)
    img[..., :3] = np.where((cen > core_at)[..., None], np.array(core), img[..., :3])
    img[..., 3] = np.clip(cen * 1.5, 0, 1)
    return _save(name, img)


def m_steam(name, pal=STEAM, seed=1, emit=0.9, alpha=0.92):
    return mat(name, tex_steam(name, pal, seed, alpha=alpha), emit=emit, alpha=True)


# ====================================================================== ag sablonlari (Kokuo'ya ozgu)
def t_billow(seed=0, nu=18, nv=9, lobes=7, amp=0.38):
    """karnabahar buhar yumrusu: kure + 6-8 lop (kosinus tepeleri); alt taraf hafif basik"""
    rnd = random.Random(seed)
    cs = []
    for _ in range(lobes):
        while True:
            d = V(rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-0.3, 1))
            if 0.1 < d.length <= 1:
                cs.append((d.normalized(), rnd.uniform(0.6, 1.0) * amp, rnd.uniform(3.0, 6.0)))
                break
    vs = []; fs = []; uvs = []
    for j in range(nv + 1):
        th = math.pi * j / nv
        for i in range(nu + 1):
            ph = 2 * math.pi * i / nu
            d = V(math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph), math.cos(th))
            r = 1.0
            for c, a, p in cs:
                r += a * max(0.0, d.dot(c)) ** p
            if d.z < 0:
                r *= 1 - 0.25 * (-d.z) ** 2
            vs.append(d * r)
    for j in range(nv):
        for i in range(nu):
            a = j * (nu + 1) + i
            fs.append((a, a + nu + 1, a + nu + 2, a + 1))
            uvs.append([(i / nu, 1 - j / nv), (i / nu, 1 - (j + 1) / nv), ((i + 1) / nu, 1 - (j + 1) / nv), ((i + 1) / nu, 1 - j / nv)])
    return vs, fs, uvs


def t_rope(nseg, ring=8):
    """halat buhar seridi topolojisi (konumu rope_pts verir)"""
    vs = [V(0, 0, 0)] * ((nseg + 1) * ring)
    fs = []; uvs = []
    for i in range(nseg):
        for j in range(ring):
            j2 = (j + 1) % ring
            a = i * ring + j; b = i * ring + j2; c = (i + 1) * ring + j2; d = (i + 1) * ring + j
            fs.append((a, b, c, d))
            uvs.append([(j / ring, i / nseg), ((j + 1) / ring, i / nseg), ((j + 1) / ring, (i + 1) / nseg), (j / ring, (i + 1) / nseg)])
    return vs, fs, uvs


def rope_pts(path, radii, ring=8, up=None, flat=1.0):
    """yol + yaricaplar -> halka koseleri. Yaricap 0 = ucta sivri (gorunmez)"""
    out = []
    n = len(path)
    upv = up if up is not None else V(0, 0, 1)
    for i in range(n):
        a = path[max(0, i - 1)]; b = path[min(n - 1, i + 1)]
        T = b - a
        if T.length < 1e-6:
            T = V(0, 1, 0)
        T.normalize()
        N = upv - T * upv.dot(T)
        if N.length < 1e-4:
            N = V(1, 0, 0) - T * T.x
        N.normalize(); B = T.cross(N)
        r = max(radii[i], 0.0005)
        for j in range(ring):
            a_ = 2 * math.pi * j / ring
            out.append(path[i] + N * (r * math.cos(a_)) + B * (r * flat * math.sin(a_)))
    return out


def t_disc(nu, nv):
    return t_grid(nu, nv)


def disc_pts(c, R0, R1, nu, nv, z=0.08, wob=0.0, seed=0, f=0.0):
    out = []
    r_ = random.Random(seed)
    jit = [r_.uniform(-1, 1) for _ in range(nu + 1)]
    jit[-1] = jit[0]
    for j in range(nv + 1):
        for i in range(nu + 1):
            a = 2 * math.pi * i / nu
            r = (R0 + (R1 - R0) * j / nv) * (1 + wob * jit[i] * math.sin(f * 0.2 + i))
            out.append(c + V(math.cos(a) * r, math.sin(a) * r, z))
    return out


def t_star6():
    """6 kollu parlama yildizi (iki duzlem): Kokuo patlama parlamasi (Shukaku'nun 4 kollusu degil)"""
    vs = []; fs = []; uvs = []
    for k in range(6):
        a = k * math.pi / 3
        base = len(vs)
        vs += [V(0, 0, 0)] * 4
        fs.append((base, base + 1, base + 2, base + 3))
        uvs.append([(0, 0.5), (0.5, 0), (1, 0.5), (0.5, 1)])
    return vs, fs, uvs


def star6_pts(c, L, W, f, spin=0.0, axis=None):
    axis = V(0, 1, 0) if axis is None else axis
    out = []
    q = Quaternion(axis, spin)
    for k in range(6):
        a = k * math.pi / 3 + 0.26
        Lk = L * (1.0 if k % 2 == 0 else 0.62)
        d = q @ V(math.cos(a), 0, math.sin(a))
        s = q @ V(-math.sin(a), 0, math.cos(a))
        out += [c, c + d * (Lk * 0.35) + s * W, c + d * Lk, c + d * (Lk * 0.35) - s * W]
    return out


# ====================================================================== efekt tanimlari
FX = {}


def fx(name, **info):
    def deco(fn):
        FX[name] = (fn, info)
        return fn
    return deco


RIM_KOKUO = (0.78, 0.55, 1.0)


def billow_at(tm, c, s, rot=None):
    if s < 0.002:
        return xf(tm[0], c, scale=0.001)
    return xf(tm[0], c, rot, s)


# ---------------------------------------------------------------- BIJUDAMA (Kokuos_Tailed_Beast_Ball: mor-siyah top, mavi halka + kirmizi benekli toplar)
@fx("bijudama_charge", skill="bijudama", anchor="mouth (kemik ucu)", start="bijudama aksiyonu kare 8", loop=False,
    notes="Kokuos_Tailed_Beast_Ball: agzin onunde mor-siyah top (girdap kollu), cevrede mavi halka ve kirmizi benekli chakra toplari sarmalla "
          "toplanir (2-60); Kokuo'ya ozgu: topun etrafina kaynar buhar halatlari emilir (10-60) ve top yuzeyinde basinc kabarciklari patlar. "
          "8-60 top buyur (r 8.5 m), 64-72 sikisir (r 3.6), 72-80 yutulur. Cekirdek malzemesi M_kkbj_core")
def fx_bijudama_charge(col):
    n = 96
    sq = Seq("kokuo_bijudama_charge", n)
    rnd = random.Random(21)
    m_b = mat("M_kkbj_ring", tex_ring_orb("kkbj_ring"), emit=1.6)
    m_r = mat("M_kkbj_red", tex_mottle("kkbj_red"), emit=1.1)
    m_c = mat_rim("M_kkbj_core", tex_kk_core("kkbj_core"), rim=RIM_KOKUO, emit=1.2)
    m_s = m_steam("M_kkbj_steam", SCALD, seed=3, emit=1.1)

    def ctr(f):
        g = ss(win(f, 8, 60)) * (1 - 0.58 * ss(win(f, 64, 72))) * (1 - ss(win(f, 72, 80)))
        return g, V(0, 3.2 + 6.5 * g, 1.5 * g) * (1 - ss(win(f, 72, 80)))
    for i in range(56):
        d = SF.rnd_dir(rnd, 2.3, V(0, 1, 0.2).normalized())
        r0 = rnd.uniform(18, 38); t0 = rnd.uniform(2, 50); dur = rnd.uniform(12, 20)
        spin = rnd.uniform(1.2, 2.4) * rnd.choice((-1, 1)); sz = rnd.uniform(1.0, 2.0)
        ax = d.cross(V(0, 0, 1)).normalized() if abs(d.z) < 0.95 else V(1, 0, 0)
        red = i % 3 == 0
        tm = t_billow(seed=900 + i, nu=12, nv=6, lobes=0 if not red else 3, amp=0.12)

        def fn(f, d=d, r0=r0, t0=t0, dur=dur, spin=spin, sz=sz, tm=tm, ax=ax, red=red):
            k = win(f, t0, t0 + dur)
            if f < t0 - 6 or k >= 1:
                return xf(tm[0], V(0, 3, 0), scale=0.001)
            appear = win(f, t0 - 6, t0)
            r = r0 * (1 - k ** 1.5)
            q = Quaternion(ax, spin * k * math.pi)
            sc = sz * appear * (1 - 0.6 * k)
            return xf(tm[0], q @ (d * r) + ctr(f)[1], scale=(sc, sc, sc * (0.35 if not red else 1.0)) if not red else sc,
                      rot=Quaternion(ax, 1.2) if not red else None)
        sq.add(tm, fn, m_r if red else m_b)
    tm = SF.t_sphere(1.0, 32, 16)

    def core(f, tm=tm):
        g, c = ctr(f)
        R = 8.5 * g
        out = []
        for v in tm[0]:
            w = 1 + 0.06 * math.sin(v.x * 4 + f * 0.6) * math.sin(v.z * 3 + f * 0.4) + 0.04 * math.sin(v.y * 6 - f * 0.7)
            out.append(Quaternion(V(0.2, 0.1, 1).normalized(), -f * 0.08) @ (v * R * w) + c)
        return out
    sq.add(tm, core, m_c)
    # emilen buhar halatlari: uzaktan topa kivrilarak akar
    for i in range(10):
        a0 = 2 * math.pi * i / 10 + rnd.uniform(-0.2, 0.2); el = rnd.uniform(-0.4, 0.7); t0 = rnd.uniform(10, 34); L0 = rnd.uniform(16, 26)
        tr = t_rope(14, 8)

        def fn(f, a0=a0, el=el, t0=t0, L0=L0):
            g, c = ctr(f)
            k = win(f, t0, t0 + 26)
            vis = bell(f, t0, t0 + 6, t0 + 20, t0 + 26)
            path = []; rad = []
            for j in range(15):
                u = j / 14
                rr = (8.5 * g + 1.0) + L0 * (1 - k) * (1 - u) + 4.0 * (1 - u)
                a = a0 + 1.6 * (1 - u) * (1 - k) + 0.6 * u
                path.append(c + V(math.cos(a) * math.cos(el), math.sin(a) * math.cos(el) * 0.7, math.sin(el)) * rr)
                rad.append(vis * (0.4 + 1.3 * math.sin(math.pi * u) ** 0.8))
            return rope_pts(path, rad, 8)
        sq.add(tr, fn, m_s)
    # yuzeyde basinc kabarciklari
    for i in range(14):
        d = SF.rnd_dir(rnd, 3.2); t0 = rnd.uniform(16, 56); tm = t_billow(seed=1100 + i, nu=10, nv=5, lobes=4, amp=0.3)

        def fn(f, d=d, t0=t0, tm=tm):
            g, c = ctr(f)
            k = win(f, t0, t0 + 8)
            s_ = (1.8 * math.sin(math.pi * k)) if 0 < k < 1 else 0.0
            return billow_at(tm, c + d * (8.5 * g + s_ * 0.4), s_)
        sq.add(tm, fn, m_s)
    return sq.build(col)


@fx("bijudama_shot", skill="bijudama", anchor="mouth -> hedef", start="bijudama aksiyonu kare 95 (atis)", loop=True,
    notes="ucan top dongusu: r 8.5 m mor-siyah girdap cekirdek + yorungede mavi halka / kirmizi benekli toplar + arkasinda kaynayan havanin "
          "buhar halatlari (Kokuo). Oneri hiz 120 m/s, carpma yaricapi 45 m")
def fx_bijudama_shot(col):
    n = 20
    sq = Seq("kokuo_bijudama_shot", n, step=2)
    rnd = random.Random(23)
    m_c = mat_rim("M_kkbjs_core", tex_kk_core("kkbjs_core", seed=9), rim=RIM_KOKUO, emit=1.3)
    m_b = mat("M_kkbjs_ring", tex_ring_orb("kkbjs_ring"), emit=1.6)
    m_r = mat("M_kkbjs_red", tex_mottle("kkbjs_red", seed=7), emit=1.1)
    m_s = m_steam("M_kkbjs_steam", SCALD, seed=5, emit=1.0)
    tm = SF.t_sphere(1.0, 32, 16)

    def core(f, tm=tm):
        ph = 2 * math.pi * f / n
        return [Quaternion(V(0, 1, 0), -ph) @ (v * 8.5 * (1 + 0.05 * math.sin(v.x * 3 + ph) * math.sin(v.z * 4 + 2 * ph))) for v in tm[0]]
    sq.add(tm, core, m_c)
    for i in range(14):
        red = i % 3 == 0
        tmi = t_billow(seed=60 + i, nu=12, nv=6, lobes=3 if red else 0, amp=0.12)
        ax = SF.rnd_dir(rnd, 3.2); r = rnd.uniform(10, 13); ph0 = rnd.uniform(0, 6.28); sz = rnd.uniform(0.9, 1.6)
        b1 = ax.cross(V(0, 0, 1)).normalized() if abs(ax.z) < 0.9 else V(1, 0, 0); b2 = ax.cross(b1)

        def fn(f, r=r, ph0=ph0, sz=sz, b1=b1, b2=b2, tmi=tmi, red=red):
            a = ph0 + 2 * math.pi * f / n
            p = (b1 * math.cos(a) + b2 * math.sin(a)) * r
            return xf(tmi[0], p, scale=sz if red else (sz, sz, sz * 0.35))
        sq.add(tmi, fn, m_r if red else m_b)
    for i in range(8):
        a0 = 2 * math.pi * i / 8
        tr = t_rope(10, 8)

        def fn(f, a0=a0):
            ph = 2 * math.pi * f / n
            path = []; rad = []
            for j in range(11):
                u = j / 10
                a = a0 + 0.9 * u + ph * 0.5
                rr = 7.0 + 2.5 * u
                path.append(V(math.cos(a) * rr, -2 - 26 * u, math.sin(a) * rr))
                rad.append((1.6 + 0.6 * math.sin(ph * 2 + u * 6 + a0)) * math.sin(math.pi * min(1.0, 0.15 + u)) * (1 - u) ** 0.4)
            return rope_pts(path, rad, 8, up=V(0, 1, 0))
        sq.add(tr, fn, m_s)
    return sq.build(col, loop=True)


@fx("bijudama_blast", skill="bijudama", anchor="carpma noktasi (yer)", start="top hedefe carptiginda", loop=False,
    notes="0-3 alti kollu lavanta-magenta parlama (incecik parlak cekirdek); 2-24 mor-lavanta lopli kubbe yumrulari (R 46 m, ic acik lavanta), 24-44 kaynar, 44-66 coker; "
          "8-40 kubbe eteginden seftali-turuncu ince kaynar buhar halkasi disa yuvarlanir ve 40'ta tamamen kaybolur; yerde 110 m pembe sok halkasi; "
          "toprak rengi (kahve-oker) toz kabarmalari 70'te biter; 120 kaya; 34'ten sonra kenari islak-kaynamis krater. "
          "BEYAZ / GRI KALICI TOZ YOK (son karelerde yalniz krater). Hasar yaricapi oneri 45 m")
def fx_bijudama_blast(col):
    n = 90
    sq = Seq("kokuo_bijudama_blast", n)
    rnd = random.Random(31)
    m_in = mat("M_kkbb_in", tex_steam("kkbb_in", dict(hi=(0.88, 0.58, 0.96), mid=(0.76, 0.44, 0.92), lo=(0.58, 0.30, 0.80), line=(0.40, 0.18, 0.60)), seed=11), emit=1.2)
    m_mid = mat("M_kkbb_mid", tex_steam("kkbb_mid", dict(hi=(0.78, 0.62, 0.96), mid=(0.62, 0.44, 0.86), lo=(0.44, 0.28, 0.70), line=(0.30, 0.16, 0.50)), seed=12, alpha=0.8), emit=1.4, alpha=True)
    m_out = mat("M_kkbb_out", tex_steam("kkbb_out", dict(hi=(0.46, 0.30, 0.66), mid=(0.32, 0.18, 0.52), lo=(0.20, 0.10, 0.36), line=(0.12, 0.05, 0.24)), seed=13, alpha=0.7), emit=0.9, alpha=True)
    # beyaz yok (kullanici: bijudama patlamasinda beyaz istemiyor): parlama sicak lavanta-magenta, yalniz incecik parlak cekirdek
    m_fl = mat("M_kkbb_flash", tex_flash("kkbb_flash", tint=(0.84, 0.30, 0.90), core=(1.0, 0.72, 0.98), core_at=0.9), emit=1.8, alpha=True)
    m_sh = mat("M_kkbb_shock", tex_jet("kkbb_shock", tint=(0.94, 0.48, 0.72), core=(1.0, 0.62, 0.82), seed=14), emit=1.2, alpha=True)
    PEACH = dict(hi=(1.0, 0.66, 0.50), mid=(0.95, 0.52, 0.42), lo=(0.82, 0.38, 0.36), line=(0.58, 0.24, 0.24))
    m_st = m_steam("M_kkbb_steam", PEACH, seed=15, emit=0.8)
    m_d = mat("M_kkbb_dust", tex_earth("kkbb_dust", base=(0.55, 0.42, 0.28), dark=(0.40, 0.30, 0.20), light=(0.66, 0.52, 0.36), seed=16))
    m_rk = mat("M_kkbb_rock", tex_earth("kkbb_rock", base=(0.42, 0.36, 0.30), dark=(0.28, 0.24, 0.20), light=(0.54, 0.47, 0.40), seed=17))
    m_cr = mat("M_kkbb_crater", tex_boil("kkbb_crater", seed=18, ring=(0.92, 0.56, 0.46), dot=(0.80, 0.44, 0.40)))
    R = 46.0
    tg = t_star6()
    sq.add(tg, lambda f: star6_pts(V(0, 0, 14), 60 * (0.6 + 0.4 * win(f, 0, 2)), 3.2 * (1 - win(f, 0, 3)) + 0.001, f), m_fl)

    def grow(f):
        return 1 - (1 - win(f, 2, 24)) ** 2.4
    tiers = ((14, 0.40, (16, 22), m_in, 0), (18, 0.80, (10, 14), m_mid, 1), (24, 1.0, (8, 12), m_out, 2))
    for cnt, rf, rr_, m, ti in tiers:
        for i in range(cnt):
            d = SF.rnd_dir(rnd, 1.5, V(0, 0, 1)); d.z = abs(d.z) * 0.85 + 0.1; d.normalize()
            rr = rnd.uniform(*rr_); ph = rnd.uniform(0, 6.28)
            tm = t_billow(seed=100 + ti * 50 + i, nu=16, nv=8, lobes=6, amp=0.34)

            def fn(f, d=d, rr=rr, ph=ph, tm=tm, rf=rf, ti=ti):
                g = grow(f - ti * 2)
                fd = 1 - ss(win(f, 40 + ti * 4, 64 + ti * 2))
                s_ = rr * (0.12 + 0.88 * g) * (1 + 0.08 * math.sin(f * 0.35 + ph)) * fd
                c = d * (R * rf * g * (0.85 + 0.15 * fd)) + V(0, 0, -8 * (1 - fd))
                return billow_at(tm, c, s_, Quaternion(V(0, 0, 1), f * 0.012 + ph))
            sq.add(tm, fn, m)
    for (z0, r0, r1, f0, f1, w0) in ((0.6, 10, 110, 3, 30, 8.0), (16.0, 28, 76, 6, 26, 3.5)):
        tgr = t_grid(48, 1)

        def ring(f, z0=z0, r0=r0, r1=r1, f0=f0, f1=f1, w0=w0):
            k = 1 - (1 - win(f, f0, f1)) ** 2
            e = (1 - ss(win(f, f1 - 8, f1 + 4))) * (1 if f >= f0 else 0)
            rr = r0 + (r1 - r0) * k; w = w0 * e + 0.001
            return [V(math.cos(2 * math.pi * i / 48) * (rr + (j - 0.5) * w), math.sin(2 * math.pi * i / 48) * (rr + (j - 0.5) * w), z0 + (j - 0.5) * w * 0.15)
                    for j in range(2) for i in range(49)]
        sq.add(tgr, ring, m_sh)
    # kaynar buhar halkasi: etekten disa yuvarlanan seftali yumrular (60'ta biter)
    for i in range(30):
        a = 2 * math.pi * i / 30 + rnd.uniform(-0.05, 0.05); sz = rnd.uniform(4, 6.5); ph = rnd.uniform(0, 6.28)
        tm = t_billow(seed=300 + i, nu=14, nv=7, lobes=6, amp=0.36)

        def fn(f, a=a, sz=sz, ph=ph, tm=tm):
            k = 1 - (1 - win(f, 8, 40)) ** 2
            r = R * 0.8 + 34 * k
            s_ = sz * bell(f, 8, 14, 26, 40)
            return billow_at(tm, V(math.cos(a) * r, math.sin(a) * r, s_ * 0.6 + 4 * k), s_, Quaternion(V(-math.sin(a), math.cos(a), 0), k * 3 + ph))
        sq.add(tm, fn, m_st)
    # toprak kabarmalari (kahve-oker)
    for i in range(40):
        a = 2 * math.pi * i / 40 + rnd.uniform(-0.05, 0.05); rmax = rnd.uniform(64, 90); sz = rnd.uniform(4, 8)
        tm = t_billow(seed=400 + i, nu=12, nv=6, lobes=5, amp=0.42)

        def fn(f, a=a, rmax=rmax, sz=sz, tm=tm):
            k = 1 - (1 - win(f, 8, 60)) ** 2.0
            r = 22 + (rmax - 22) * k
            s_ = sz * (0.3 + 0.9 * ss(win(f, 8, 24))) * (1 - ss(win(f, 50, 70)))
            return billow_at(tm, V(math.cos(a) * r, math.sin(a) * r, s_ * 0.45 + 5 * k), s_)
        sq.add(tm, fn, m_d)
    for i in range(120):
        d = SF.rnd_dir(rnd, 1.2, V(0, 0, 1)); sp = rnd.uniform(25, 70); sz = rnd.uniform(0.6, 2.6)
        tm = t_billow(seed=200 + i, nu=6, nv=3, lobes=3, amp=0.5)
        ax = SF.rnd_dir(rnd, 3.2); spin = rnd.uniform(4, 12); t0 = rnd.uniform(4, 10)

        def fn(f, d=d, sp=sp, sz=sz, tm=tm, ax=ax, spin=spin, t0=t0):
            t = max(0.0, (f - t0) / FPS)
            p = d * sp * t + V(0, 0, -9.8 * 0.5 * t * t) + V(0, 0, 2)
            if p.z < sz * 0.5:
                p.z = sz * 0.5
            return xf(tm[0], p, Quaternion(ax, spin * t), sz * (1.0 if f >= t0 else 0.001) * (1 - ss(win(f, 74, 90))) + 0.001)
        sq.add(tm, fn, m_rk)
    tgc = t_grid(40, 8)

    def crater(f):
        k = ss(win(f, 28, 46))
        out = []
        for j in range(9):
            v = j / 8
            for i in range(41):
                a = 2 * math.pi * i / 40
                r = 38 * v * (0.3 + 0.7 * k) + 0.01
                z = 0.12 + (1.8 * math.exp(-((v - 0.9) / 0.08) ** 2) - 0.8 * (1 - v)) * k
                out.append(V(math.cos(a) * r * (1 + 0.05 * math.sin(a * 6)), math.sin(a) * r, z if k > 0.01 else -0.5))
        return out
    sq.add(tgc, crater, m_cr)
    return sq.build(col)


# ---------------------------------------------------------------- FUTTON KAISHIN: kaynar buhar bulutu (futton_boil_story.md)
@fx("futton_boil", skill="futton_boil", anchor="hedef zemini (bulut merkezi)", start="sk_futton_boil kare 22; oyun 7 sn boyunca dongu", loop=True,
    notes="kendi anlatim (futton_boil_story.md): yerde kaynayan disk (R 16 m, kabarcik halkalari) + uzerinde halka gibi donen 14 lopli kaynar "
          "buhar yumrusu (yukselir-coker, kaynayan tencere gibi) + ortadan yukari kivrilan 6 buhar halati; dongu 60 kare. Model olcusu R 16 m: "
          "oyunda R_oyun / 16 ile olcekle")
def fx_futton_boil(col):
    n = 60
    sq = Seq("kokuo_futton_boil", n)
    rnd = random.Random(41)
    m_g = mat("M_kkfb_ground", tex_boil("kkfb_ground", seed=41))
    m_s = m_steam("M_kkfb_steam", SCALD, seed=42, emit=1.0)
    m_s2 = m_steam("M_kkfb_steam2", STEAM, seed=43, emit=0.9, alpha=0.85)
    R = 16.0
    tg = t_disc(32, 3)
    sq.add(tg, lambda f: disc_pts(V(0, 0, 0), 0.5, R * 1.05, 32, 3, z=0.1, wob=0.03, seed=4, f=f * 2 * math.pi / 3), m_g)
    for i in range(14):
        a0 = 2 * math.pi * i / 14; ph = rnd.uniform(0, 1); sz = rnd.uniform(4.2, 6.0); rr = R * rnd.uniform(0.45, 0.8)
        tm = t_billow(seed=500 + i, nu=14, nv=7, lobes=6, amp=0.38)

        def fn(f, a0=a0, ph=ph, sz=sz, rr=rr, tm=tm):
            t = (f / n + ph) % 1.0
            a = a0 + 2 * math.pi * f / n * 0.25
            z = 1.0 + 9.0 * math.sin(math.pi * t)
            s_ = sz * (0.55 + 0.45 * math.sin(math.pi * t))
            return billow_at(tm, V(math.cos(a) * rr, math.sin(a) * rr, z), s_, Quaternion(V(0, 0, 1), a + t * 2))
        sq.add(tm, fn, m_s if i % 2 else m_s2)
    for i in range(6):
        a0 = 2 * math.pi * i / 6 + 0.4; ph = i / 6.0
        tr = t_rope(12, 8)

        def fn(f, a0=a0, ph=ph):
            t = (f / n + ph) % 1.0
            path = []; rad = []
            for j in range(13):
                u = j / 12
                a = a0 + 2.4 * u + 2 * math.pi * t
                rr = 3.0 + 3.0 * u
                path.append(V(math.cos(a) * rr, math.sin(a) * rr, 2 + 22 * u * (0.6 + 0.4 * t)))
                rad.append(math.sin(math.pi * u) ** 0.7 * (1.6 + 0.6 * math.sin(u * 7 + t * 6.28)) * math.sin(math.pi * t) ** 0.5)
            return rope_pts(path, rad, 8)
        sq.add(tr, fn, m_s2)
    # kabarcik: zeminde sisip patlayan yarim kureler
    for i in range(18):
        a = rnd.uniform(0, 6.28); r = R * math.sqrt(rnd.random()) * 0.9; ph = rnd.uniform(0, 1); sz = rnd.uniform(0.8, 1.6)
        tm = SF.t_sphere(1.0, 10, 5)

        def fn(f, a=a, r=r, ph=ph, sz=sz, tm=tm):
            t = (f / n * 3 + ph) % 1.0
            s_ = sz * math.sin(math.pi * t) ** 0.5 if t < 0.85 else 0.001
            return xf(tm[0], V(math.cos(a) * r, math.sin(a) * r, 0.1), scale=(s_, s_, s_ * 0.6))
        sq.add(tm, fn, m_s)
    return sq.build(col, loop=True)


# ---------------------------------------------------------------- BOYNUZ HUCUMU (Tsunoori / Storm "Horn Hit"): buhar itisi + temas
@fx("horn_ram_jet", skill="horn_ram", anchor="hips (kalca kemigi), -Y (geri) yonde; kokle birlikte tasinir", start="sk_horn_ram kare 10-30 (dongu)", loop=True,
    notes="Storm 'Horn Hit': at kalcasinin iki yanindan ve arka toynaklardan geriye fiskiran basincli buhar jetleri (2 ana jet + 4 halat) ve "
          "arkada birakilan donup buyuyen yumrular; dongu 16 kare. Jet boyu ~30 m")
def fx_horn_ram_jet(col):
    n = 16
    sq = Seq("kokuo_horn_ram_jet", n, step=1)
    rnd = random.Random(51)
    m_j = mat("M_kkhj_jet", tex_jet("kkhj_jet", seed=51), emit=1.6, alpha=True)
    m_s = m_steam("M_kkhj_steam", STEAM, seed=52, emit=1.0)
    for sx in (1, -1):
        for k, (ox, oz) in enumerate(((5.5, 2.0), (4.0, -8.0))):
            tr = t_rope(10, 10)

            def fn(f, sx=sx, ox=ox, oz=oz, k=k):
                ph = 2 * math.pi * f / n
                path = []; rad = []
                for j in range(11):
                    u = j / 10
                    path.append(V(sx * (ox + 3.0 * u), -2 - 30 * u * (0.9 + 0.1 * math.sin(ph + k)), oz + 2.0 * u))
                    rad.append((0.8 + 3.6 * u ** 0.8) * (1 - u ** 3) + 0.3)
                return rope_pts(path, rad, 10, up=V(0, 0, 1))
            sq.add(tr, fn, m_j)
    for i in range(12):
        sx = 1 if i % 2 else -1; ph = i / 12.0; sz = rnd.uniform(3.0, 4.6)
        tm = t_billow(seed=520 + i, nu=12, nv=6, lobes=6, amp=0.38)

        def fn(f, sx=sx, ph=ph, sz=sz, tm=tm):
            t = (f / n + ph) % 1.0
            p = V(sx * (6 + 6 * t), -14 - 26 * t, -2 + 6 * t)
            return billow_at(tm, p, sz * (0.5 + 0.9 * t) * math.sin(math.pi * min(1.0, t * 1.3 + 0.05)), Quaternion(V(1, 0, 0), t * 4))
        sq.add(tm, fn, m_s)
    return sq.build(col, loop=True)


@fx("horn_ram_impact", skill="horn_ram", anchor="horn.R / horn.L ucu ortasi (boynuz ucu, temas)", start="sk_horn_ram kare 16 (temas)", loop=False,
    notes="boynuz temasi: alti kollu sicak parlama + one acilan koni gibi kaynar buhar patlamasi (dusmani savuran) + 3 sivri catlak isigi; 30 kare, R ~14 m")
def fx_horn_ram_impact(col):
    n = 30
    sq = Seq("kokuo_horn_ram_impact", n, step=1)
    rnd = random.Random(53)
    m_fl = mat("M_kkhi_flash", tex_flash("kkhi_flash", tint=(1.0, 0.92, 0.80)), emit=3.0, alpha=True)
    m_s = m_steam("M_kkhi_steam", SCALD, seed=54, emit=1.1)
    m_j = mat("M_kkhi_jet", tex_jet("kkhi_jet", tint=(1.0, 0.92, 0.84), seed=55), emit=1.8, alpha=True)
    sq.add(t_star6(), lambda f: star6_pts(V(0, 0, 0), 22 * (0.5 + 0.5 * win(f, 0, 3)), 2.4 * (1 - win(f, 0, 7)) + 0.001, f, spin=0.3), m_fl)
    for i in range(18):
        d = SF.rnd_dir(rnd, 0.75, V(0, 1, 0.1).normalized()); sz = rnd.uniform(2.2, 4.0); sp = rnd.uniform(14, 24)
        tm = t_billow(seed=540 + i, nu=12, nv=6, lobes=6, amp=0.36)

        def fn(f, d=d, sz=sz, sp=sp, tm=tm):
            k = 1 - (1 - win(f, 0, 22)) ** 2
            return billow_at(tm, d * sp * k, sz * bell(f, 0, 4, 16, 30) * (0.6 + 0.6 * k), Quaternion(d, k * 3))
        sq.add(tm, fn, m_s)
    for i in range(6):
        d = SF.rnd_dir(rnd, 0.6, V(0, 1, 0)); L = rnd.uniform(12, 20)
        tr = t_rope(6, 6)

        def fn(f, d=d, L=L):
            k = win(f, 0, 6); e = 1 - ss(win(f, 6, 14))
            path = [d * (L * k * j / 6) for j in range(7)]
            return rope_pts(path, [0.9 * e * math.sin(math.pi * min(1.0, 0.2 + j / 6)) for j in range(7)], 6)
        sq.add(tr, fn, m_j)
    return sq.build(col)


# ---------------------------------------------------------------- JOKI BOI: bedenden her yone buhar patlamasi
@fx("steam_burst", skill="steam_burst", anchor="govde merkezi zemini (kok), ~(0,0,0)", start="sk_steam_burst kare 16", loop=False,
    notes="kendi anlatim (steam_burst_story.md): bedenin her yerinden 20 jet halati disa fiskirir (0-8), arkasindan 36 kaynar yumru kure gibi "
          "disa savrulur (R 8 -> 40 m), yerde 60 m'ye yuvarlanan buhar eteği; 45 karede tamamen dagilir. Oneri hasar R 30 m")
def fx_steam_burst(col):
    n = 45
    sq = Seq("kokuo_steam_burst", n)
    rnd = random.Random(61)
    m_j = mat("M_kksb_jet", tex_jet("kksb_jet", seed=61), emit=1.6, alpha=True)
    m_s = m_steam("M_kksb_steam", SCALD, seed=62, emit=1.1)
    m_s2 = m_steam("M_kksb_steam2", STEAM, seed=63, emit=0.9)
    C = V(0, 0, 24)
    for i in range(20):
        d = SF.rnd_dir(rnd, 1.9, V(0, 0, 1)); L = rnd.uniform(22, 34)
        tr = t_rope(8, 8)

        def fn(f, d=d, L=L):
            k = 1 - (1 - win(f, 0, 8)) ** 2; e = 1 - ss(win(f, 10, 22))
            path = [C + d * (6 + L * k * j / 8) for j in range(9)]
            return rope_pts(path, [(0.6 + 2.2 * (j / 8)) * e * math.sin(math.pi * min(1.0, 0.15 + j / 8)) for j in range(9)], 8)
        sq.add(tr, fn, m_j)
    for i in range(36):
        d = SF.rnd_dir(rnd, 1.9, V(0, 0, 1)); sz = rnd.uniform(4.5, 7.5); rmax = rnd.uniform(30, 42)
        tm = t_billow(seed=600 + i, nu=14, nv=7, lobes=6, amp=0.38)

        def fn(f, d=d, sz=sz, rmax=rmax, tm=tm):
            k = 1 - (1 - win(f, 2, 30)) ** 2
            return billow_at(tm, C + d * (8 + (rmax - 8) * k) + V(0, 0, 4 * k), sz * bell(f, 2, 8, 26, 45) * (0.6 + 0.6 * k), Quaternion(d, k * 2.5))
        sq.add(tm, fn, m_s if i % 3 else m_s2)
    for i in range(24):
        a = 2 * math.pi * i / 24; sz = rnd.uniform(4, 6)
        tm = t_billow(seed=650 + i, nu=12, nv=6, lobes=5, amp=0.36)

        def fn(f, a=a, sz=sz, tm=tm):
            k = 1 - (1 - win(f, 4, 36)) ** 2
            r = 12 + 48 * k
            return billow_at(tm, V(math.cos(a) * r, math.sin(a) * r, sz * 0.5), sz * bell(f, 4, 10, 28, 45), Quaternion(V(-math.sin(a), math.cos(a), 0), k * 4))
        sq.add(tm, fn, m_s2)
    return sq.build(col)


# ---------------------------------------------------------------- FUTTON MOJO: dev kaynar buhar firtinasi
@fx("futton_mojo", skill="futton_mojo", anchor="kok (beden merkezi zemini)", start="sk_futton_mojo kare 36 (on toynaklar yere)", loop=False,
    notes="kendi anlatim (futton_mojo_story.md): toynaklar yere vurunca bedenden 70 m yukselen burgu buhar sutunu (spiral yumrular + 8 halat), "
          "yerde 70 m'ye yayilan kaynar dalga (32 yumru), 60 m kaynayan zemin diski; 90 kare, sonra futton_mojo_field dongusu")
def fx_futton_mojo(col):
    n = 90
    sq = Seq("kokuo_futton_mojo", n)
    rnd = random.Random(71)
    m_s = m_steam("M_kkfm_steam", SCALD, seed=71, emit=1.1)
    m_s2 = m_steam("M_kkfm_steam2", STEAM, seed=72, emit=0.9)
    m_g = mat("M_kkfm_ground", tex_boil("kkfm_ground", seed=73))
    sq.add(t_disc(40, 3), lambda f: disc_pts(V(0, 0, 0), 2.0, 60 * ss(win(f, 0, 30)) + 0.1, 40, 3, z=0.12, wob=0.04, seed=7, f=f), m_g)
    for i in range(40):
        u = i / 39; a0 = rnd.uniform(0, 6.28); sz = rnd.uniform(6, 10) * (1.2 - 0.4 * u)
        tm = t_billow(seed=700 + i, nu=14, nv=7, lobes=6, amp=0.38)

        def fn(f, u=u, a0=a0, sz=sz, tm=tm):
            k = ss(win(f, 2 + 18 * u, 30 + 18 * u))
            a = a0 + f * 0.09 * (1.5 - u)
            rr = 6 + 14 * u + 4 * k
            p = V(math.cos(a) * rr, math.sin(a) * rr, 6 + 64 * u * k)
            return billow_at(tm, p, sz * k * (1 - ss(win(f, 70, 90))), Quaternion(V(0, 0, 1), a))
        sq.add(tm, fn, m_s if i % 2 else m_s2)
    for i in range(8):
        a0 = 2 * math.pi * i / 8
        tr = t_rope(16, 8)

        def fn(f, a0=a0):
            k = ss(win(f, 0, 26)); e = 1 - ss(win(f, 66, 90))
            path = []; rad = []
            for j in range(17):
                u = j / 16
                a = a0 + 4.0 * u + f * 0.08
                rr = 8 + 16 * u
                path.append(V(math.cos(a) * rr, math.sin(a) * rr, 4 + 70 * u * k))
                rad.append(e * k * (1.2 + 2.0 * u) * math.sin(math.pi * min(1.0, 0.1 + u)) ** 0.6)
            return rope_pts(path, rad, 8)
        sq.add(tr, fn, m_s2)
    for i in range(32):
        a = 2 * math.pi * i / 32; sz = rnd.uniform(6, 9)
        tm = t_billow(seed=760 + i, nu=12, nv=6, lobes=5, amp=0.36)

        def fn(f, a=a, sz=sz, tm=tm):
            k = 1 - (1 - win(f, 0, 40)) ** 2
            r = 14 + 56 * k
            return billow_at(tm, V(math.cos(a) * r, math.sin(a) * r, sz * 0.55), sz * bell(f, 0, 6, 46, 70), Quaternion(V(-math.sin(a), math.cos(a), 0), k * 5))
        sq.add(tm, fn, m_s)
    return sq.build(col)


@fx("futton_mojo_field", skill="futton_mojo", anchor="kok (alan merkezi)", start="futton_mojo bitince; oyun 7 sn dongu", loop=True,
    notes="kaynayan alan dongusu: R 60 m disk ustunde 20 yumru tencere gibi yukselir-coker, 4 buhar burgusu doner; 60 kare dongu")
def fx_futton_mojo_field(col):
    n = 60
    sq = Seq("kokuo_futton_mojo_field", n)
    rnd = random.Random(81)
    m_s = m_steam("M_kkff_steam", SCALD, seed=81, emit=1.0)
    m_g = mat("M_kkff_ground", tex_boil("kkff_ground", seed=82))
    sq.add(t_disc(40, 3), lambda f: disc_pts(V(0, 0, 0), 2.0, 60, 40, 3, z=0.12, wob=0.03, seed=8, f=f * 2 * math.pi / 3), m_g)
    for i in range(20):
        a = rnd.uniform(0, 6.28); r = 60 * math.sqrt(rnd.uniform(0.04, 0.9)); ph = rnd.uniform(0, 1); sz = rnd.uniform(4, 7)
        tm = t_billow(seed=820 + i, nu=12, nv=6, lobes=6, amp=0.38)

        def fn(f, a=a, r=r, ph=ph, sz=sz, tm=tm):
            t = (f / n + ph) % 1.0
            return billow_at(tm, V(math.cos(a) * r, math.sin(a) * r, 1 + 12 * t), sz * math.sin(math.pi * t) ** 0.8, Quaternion(V(0, 0, 1), t * 3))
        sq.add(tm, fn, m_s)
    for i in range(4):
        a0 = 2 * math.pi * i / 4; r0 = 30
        tr = t_rope(14, 8)

        def fn(f, a0=a0, r0=r0):
            ph = 2 * math.pi * f / n
            c = V(math.cos(a0 + ph * 0.25) * r0, math.sin(a0 + ph * 0.25) * r0, 0)
            path = []; rad = []
            for j in range(15):
                u = j / 14
                a = 5 * u + ph * 2
                path.append(c + V(math.cos(a) * (2 + 5 * u), math.sin(a) * (2 + 5 * u), 30 * u))
                rad.append((1.0 + 1.6 * u) * math.sin(math.pi * min(1.0, 0.1 + u)) ** 0.6)
            return rope_pts(path, rad, 8)
        sq.add(tr, fn, m_s)
    return sq.build(col, loop=True)


# ---------------------------------------------------------------- GOKAKU TOTSUGEKI: uc hucumun burgu izi + kayma oluklari
@fx("gokaku_wake", skill="gokaku_totsugeki", anchor="kok (her hucumda yeniden), +Y hucum yonu", start="sk_gokaku_totsugeki kare 4 / 30 / 55 (her hucum basinda)", loop=False,
    notes="kendi anlatim (gokaku_totsugeki_story.md): boynuz uclarindan geriye burgu cizen iki buhar spirali (boynuzlarin doner itisi), "
          "toynaklarin actigi iki paralel kayma olugu (32 m) ve oluklardan fiskiran buhar; 26 kare, her hucumda bir kez")
def fx_gokaku_wake(col):
    n = 26
    sq = Seq("kokuo_gokaku_wake", n, step=1)
    rnd = random.Random(91)
    m_j = mat("M_kkgw_jet", tex_jet("kkgw_jet", tint=(0.99, 0.93, 0.86), seed=91), emit=1.6, alpha=True)
    m_s = m_steam("M_kkgw_steam", STEAM, seed=92, emit=0.95)
    m_e = mat("M_kkgw_earth", tex_earth("kkgw_earth", seed=93))
    for sx in (1, -1):
        tr = t_rope(24, 8)

        def fn(f, sx=sx):
            k = win(f, 0, 14); e = 1 - ss(win(f, 14, 26))
            path = []; rad = []
            for j in range(25):
                u = j / 24
                a = sx * 9 * u + f * 0.5 * sx
                y = 32 * k - 34 * u
                path.append(V(sx * 2.5 + math.cos(a) * 3.0 * u, y + 18, 46 + math.sin(a) * 3.0 * u - 6 * u))
                rad.append(e * (0.3 + 1.6 * u) * (1 - u ** 4) * (1 if y + 18 > -20 else 0.2))
            return rope_pts(path, rad, 8)
        sq.add(tr, fn, m_j)
        tg = t_grid(16, 2)

        def furrow(f, sx=sx):
            k = win(f, 0, 14); e = 1 - ss(win(f, 18, 26))
            L = 32 * k + 0.1
            out = []
            for j in range(3):
                for i in range(17):
                    u = i / 16
                    w = (j - 1) * 1.6 * math.sin(math.pi * u) ** 0.5 * e
                    out.append(V(sx * 4.7 + w, -12 + L * u, 0.1 + 0.6 * abs(j - 1) * e))
            return out
        sq.add(tg, furrow, m_e)
        for i in range(8):
            u0 = (i + 0.5) / 8; sz = rnd.uniform(2.2, 3.4)
            tm = t_billow(seed=930 + i + (10 if sx > 0 else 0), nu=10, nv=5, lobes=5, amp=0.36)

            def fn(f, sx=sx, u0=u0, sz=sz, tm=tm):
                k = win(f, 0, 14)
                t0 = u0 * 14
                s_ = sz * bell(f, t0, t0 + 3, t0 + 8, t0 + 14)
                return billow_at(tm, V(sx * 5.5, -12 + 32 * u0, s_ * 0.6 + 1.5 * win(f, t0, t0 + 12)), s_)
            sq.add(tm, fn, m_s)
    return sq.build(col)


# ---------------------------------------------------------------- TSUNOORI: asagidan yukari boynuz savurusu (Tsunoori.png)
@fx("tsunoori", skill="tsunoori", anchor="kok, hedef onde ~(0, 34, 0)", start="sk_tsunoori kare 8 (temas kare 18)", loop=False,
    notes="Tsunoori.png (Kokuo boynuzlarla Gyuki'yi savurur): boynuz yolunu izleyen yukari kalkan hilal buhar seridi (yerden 40 m'ye), "
          "hedef altinda yelpaze gibi acilan 5 toprak catlagi + yukari firlayan 24 toprak parcasi + savrulma yonunde buhar sutunu; 36 kare")
def fx_tsunoori(col):
    n = 36
    sq = Seq("kokuo_tsunoori", n, step=1)
    rnd = random.Random(101)
    m_j = mat("M_kkts_arc", tex_jet("kkts_arc", tint=(1.0, 0.94, 0.86), seed=101), emit=1.8, alpha=True)
    m_s = m_steam("M_kkts_steam", SCALD, seed=102, emit=1.0)
    m_e = mat("M_kkts_earth", tex_earth("kkts_earth", seed=103))
    T0 = 34.0
    for sx in (1, -1):
        tr = t_rope(20, 8)

        def fn(f, sx=sx):
            k = win(f, 8, 20); e = 1 - ss(win(f, 22, 34))
            path = []; rad = []
            for j in range(21):
                u = j / 20
                th = -0.3 + 2.2 * u * k
                path.append(V(sx * 3.0, T0 - 6 + 14 * math.sin(th) * 0.6, 4 + 18 * (1 - math.cos(th)) + 22 * u * k))
                rad.append(e * k * 1.6 * math.sin(math.pi * u) ** 0.6)
            return rope_pts(path, rad, 8, up=V(1, 0, 0), flat=0.4)
        sq.add(tr, fn, m_j)
    for i in range(5):
        ang = -0.8 + 1.6 * i / 4; L = rnd.uniform(16, 24)
        tg = t_grid(16, 2)

        def crack(f, ang=ang, L=L):
            k = ss(win(f, 14, 20)); e = 1 - ss(win(f, 28, 36))
            out = []
            for j in range(3):
                for i2 in range(17):
                    u = i2 / 16
                    w = (j - 1) * 0.9 * math.sin(math.pi * u) ** 0.6 * e
                    ly = L * k * u
                    out.append(V(math.sin(ang) * ly + math.cos(ang) * w, T0 - 4 + math.cos(ang) * ly - math.sin(ang) * w, 0.12 + 0.3 * abs(j - 1) * e))
            return out
        sq.add(tg, crack, m_e)
    for i in range(24):
        d = SF.rnd_dir(rnd, 0.6, V(0, 0.3, 1).normalized()); sp = rnd.uniform(20, 40); sz = rnd.uniform(0.8, 2.4)
        tm = t_billow(seed=1040 + i, nu=6, nv=3, lobes=3, amp=0.5)
        ax = SF.rnd_dir(rnd, 3.2)

        def fn(f, d=d, sp=sp, sz=sz, tm=tm, ax=ax):
            t = max(0.0, (f - 17) / FPS)
            p = V(0, T0, 1) + d * sp * t + V(0, 0, -9.8 * 0.5 * t * t)
            return xf(tm[0], p, Quaternion(ax, 8 * t), sz * (1 if f >= 17 else 0.001) * (1 - ss(win(f, 30, 36))) + 0.001)
        sq.add(tm, fn, m_e)
    for i in range(10):
        u = i / 9; sz = rnd.uniform(3, 5)
        tm = t_billow(seed=1070 + i, nu=12, nv=6, lobes=6, amp=0.36)

        def fn(f, u=u, sz=sz, tm=tm):
            k = win(f, 17, 32)
            return billow_at(tm, V(2 * math.sin(u * 9), T0 + 4 * u, 4 + 40 * u * ss(k)), sz * bell(f, 17, 21, 28, 36))
        sq.add(tm, fn, m_s)
    return sq.build(col)


# ---------------------------------------------------------------- KAIRIKI MUSO: bedenden yukselen kaynar buhar halatlari (Han, Steam_Armour_Anime)
@fx("kairiki_muso", skill="kairiki_muso", anchor="hips (kalca kemigi) - beden boyunca; kemige iliştir", start="sk_kairiki_muso kare 30; oyun 10 sn dongu", loop=True,
    notes="Steam_Armour_Anime (Han'in sirtindan yukselen kalin, kivrik buhar halatlari): sirt cizgisi boyunca 9 halat (boyun-sagri) + 4 bacak "
          "halati yukari kivrilarak yukselir, uclarinda kopan yumrular; dongu 30 kare. Model olcusu: govde orta ekseni hips + (0, 0..+28, 0)")
def fx_kairiki_muso(col):
    n = 30
    sq = Seq("kokuo_kairiki_muso", n, step=1)
    rnd = random.Random(111)
    m_s = m_steam("M_kkkm_steam", SCALD, seed=111, emit=1.15)
    m_s2 = m_steam("M_kkkm_steam2", STEAM, seed=112, emit=0.95)
    roots = [V(0, y, 4.5 + 1.2 * math.sin(y * 0.12)) for y in (-6, -2, 2, 6, 10, 14, 18, 22, 26)]
    roots += [V(5.5 * sx, y, -12) for sx in (1, -1) for y in (-2, 24)]
    for i, r0 in enumerate(roots):
        ph = rnd.uniform(0, 1); H = rnd.uniform(14, 22) * (1.0 if i < 9 else 0.7); sw = rnd.uniform(2.0, 3.5)
        tr = t_rope(12, 8)

        def fn(f, r0=r0, ph=ph, H=H, sw=sw):
            t = (f / n + ph) % 1.0
            path = []; rad = []
            for j in range(13):
                u = j / 12
                a = 2 * math.pi * (t + 0.8 * u)
                path.append(r0 + V(sw * u * math.sin(a), -3.0 * u + sw * u * math.cos(a) * 0.5, H * u))
                rad.append((0.6 + 1.5 * math.sin(math.pi * u) ** 0.7) * (1 - 0.6 * u ** 2) * (0.75 + 0.25 * math.sin(2 * math.pi * (t * 2 + u))))
            return rope_pts(path, rad, 8)
        sq.add(tr, fn, m_s if i % 2 else m_s2)
        tm = t_billow(seed=1120 + i, nu=10, nv=5, lobes=5, amp=0.36)

        def fb(f, r0=r0, ph=ph, H=H, tm=tm):
            t = (f / n + ph + 0.5) % 1.0
            return billow_at(tm, r0 + V(0, -3, H * (0.9 + 0.5 * t)), 2.2 * math.sin(math.pi * t), Quaternion(V(0, 0, 1), t * 3))
        sq.add(tm, fb, m_s2)
    return sq.build(col, loop=True)


# ---------------------------------------------------------------- JOKI NO YOROI: bedeni saran donen buhar akintilari (kabuk yok)
@fx("joki_no_yoroi", skill="joki_no_yoroi", anchor="hips (kalca kemigi); kemige iliştir", start="sk_joki_no_yoroi kare 24; oyun 20 sn dongu", loop=True,
    notes="Steam_Armour_Anime: zirh gorunur kabuk DEGIL - bedenin cevresinde yatay donen 6 buhar akintisi (govde boyunca elips yorunge, "
          "farkli yukseklik ve hiz) + omuz / sagri / gogusten fiskiran 8 buhar menfezi; dongu 40 kare. Saldirana carpinca joki_no_yoroi_burst")
def fx_joki_no_yoroi(col):
    n = 40
    sq = Seq("kokuo_joki_no_yoroi", n, step=2)
    rnd = random.Random(121)
    m_s = m_steam("M_kkjy_steam", SCALD, seed=121, emit=1.1, alpha=0.85)
    m_s2 = m_steam("M_kkjy_steam2", STEAM, seed=122, emit=0.95, alpha=0.85)
    for i in range(6):
        zc = -10 + 4.0 * i; rx = 9.5 + rnd.uniform(-0.5, 1.5); ry = 22 + rnd.uniform(0, 4); sp = (1 if i % 2 else -1); ph0 = rnd.uniform(0, 6.28)
        tr = t_rope(18, 8)

        def fn(f, zc=zc, rx=rx, ry=ry, sp=sp, ph0=ph0):
            ph = ph0 + sp * 2 * math.pi * f / n
            path = []; rad = []
            for j in range(19):
                u = j / 18
                a = ph + 2.2 * u * sp
                path.append(V(math.cos(a) * rx, 8 + math.sin(a) * ry, zc + 1.5 * math.sin(a * 2 + u * 3)))
                rad.append(1.4 * math.sin(math.pi * u) ** 0.8 * (0.8 + 0.2 * math.sin(u * 9 + ph)))
            return rope_pts(path, rad, 8)
        sq.add(tr, fn, m_s if i % 2 else m_s2)
    vents = [V(v.x * sx, v.y, v.z) for sx in (1,) for v in [V(5.5, 13, 2), V(5.0, -13, 2), V(3.5, 22, -4), V(4.6, 4, 4)]] + \
            [V(-v.x, v.y, v.z) for v in [V(5.5, 13, 2), V(5.0, -13, 2), V(3.5, 22, -4), V(4.6, 4, 4)]]
    for i, v0 in enumerate(vents):
        ph = i / 8.0; dirv = V(math.copysign(0.6, v0.x), 0, 1).normalized()
        tm = t_billow(seed=1220 + i, nu=10, nv=5, lobes=5, amp=0.36)

        def fn(f, v0=v0, ph=ph, dirv=dirv, tm=tm):
            t = (f / n * 2 + ph) % 1.0
            return billow_at(tm, v0 + dirv * (2 + 10 * t), 2.6 * math.sin(math.pi * t) ** 0.7, Quaternion(dirv, t * 4))
        sq.add(tm, fn, m_s2)
    return sq.build(col, loop=True)


@fx("joki_no_yoroi_burst", skill="joki_no_yoroi", anchor="saldiranin degdigi nokta (beden yuzeyi), +Y = disa", start="zirh acikken saldiran yaklasinca", loop=False,
    notes="zirhin karsi vurusu: temas noktasindan disa bir kaynar jet + 8 yumru, 20 kare, R ~10 m")
def fx_joki_no_yoroi_burst(col):
    n = 20
    sq = Seq("kokuo_joki_no_yoroi_burst", n, step=1)
    rnd = random.Random(131)
    m_j = mat("M_kkjb_jet", tex_jet("kkjb_jet", tint=(1.0, 0.90, 0.80), seed=131), emit=1.8, alpha=True)
    m_s = m_steam("M_kkjb_steam", SCALD, seed=132, emit=1.1)
    tr = t_rope(8, 10)
    sq.add(tr, lambda f: rope_pts([V(0, 12 * win(f, 0, 5) * j / 8, 0) for j in range(9)],
                                  [(0.8 + 2.2 * j / 8) * (1 - ss(win(f, 6, 14))) * math.sin(math.pi * min(1.0, 0.15 + j / 8)) for j in range(9)], 10, up=V(0, 0, 1)), m_j)
    for i in range(8):
        d = SF.rnd_dir(rnd, 0.9, V(0, 1, 0)); sz = rnd.uniform(1.8, 3.0)
        tm = t_billow(seed=1310 + i, nu=10, nv=5, lobes=5, amp=0.36)

        def fn(f, d=d, sz=sz, tm=tm):
            k = 1 - (1 - win(f, 0, 16)) ** 2
            return billow_at(tm, d * (2 + 9 * k), sz * bell(f, 0, 3, 12, 20))
        sq.add(tm, fn, m_s)
    return sq.build(col)


# ---------------------------------------------------------------- FUNGOKYAKU: buharla atilma + iki on toynak tekmesi (Fungokyaku.png)
@fx("fungokyaku_thrust", skill="fungokyaku", anchor="arka toynaklar ortasi (toe.R / toe.L ortalamasi), zemin", start="sk_fungokyaku kare 10", loop=False,
    notes="Fungokyaku.png (Han buhar itisiyle havada tekme): arka toynaklarin altindan geriye-asagi fiskiran iki buhar patlamasi (jet + 14 yumru) "
          "ve zeminde yuvarlanan halka; 24 kare")
def fx_fungokyaku_thrust(col):
    n = 24
    sq = Seq("kokuo_fungokyaku_thrust", n, step=1)
    rnd = random.Random(141)
    m_j = mat("M_kkft_jet", tex_jet("kkft_jet", seed=141), emit=1.8, alpha=True)
    m_s = m_steam("M_kkft_steam", STEAM, seed=142, emit=1.0)
    for sx in (1, -1):
        tr = t_rope(8, 10)

        def fn(f, sx=sx):
            k = 1 - (1 - win(f, 0, 6)) ** 2; e = 1 - ss(win(f, 8, 18))
            path = [V(sx * 4.8, -2 - 18 * k * j / 8, 1 + 1.5 * k * j / 8) for j in range(9)]
            return rope_pts(path, [(0.8 + 3.0 * j / 8) * e * math.sin(math.pi * min(1.0, 0.15 + j / 8)) for j in range(9)], 10)
        sq.add(tr, fn, m_j)
    for i in range(14):
        d = SF.rnd_dir(rnd, 1.0, V(0, -1, 0.25).normalized()); sz = rnd.uniform(2.5, 4.2); sx = 1 if i % 2 else -1
        tm = t_billow(seed=1410 + i, nu=12, nv=6, lobes=6, amp=0.36)

        def fn(f, d=d, sz=sz, sx=sx, tm=tm):
            k = 1 - (1 - win(f, 0, 20)) ** 2
            return billow_at(tm, V(sx * 4.8, 0, 1.5) + d * 18 * k, sz * bell(f, 0, 4, 14, 24) * (0.6 + 0.6 * k))
        sq.add(tm, fn, m_s)
    for i in range(16):
        a = 2 * math.pi * i / 16; sz = rnd.uniform(2, 3)
        tm = t_billow(seed=1440 + i, nu=10, nv=5, lobes=5, amp=0.36)

        def fn(f, a=a, sz=sz, tm=tm):
            k = 1 - (1 - win(f, 2, 22)) ** 2
            r = 4 + 18 * k
            return billow_at(tm, V(math.cos(a) * r, -2 + math.sin(a) * r, sz * 0.5), sz * bell(f, 2, 6, 16, 24))
        sq.add(tm, fn, m_s)
    return sq.build(col)


@fx("fungokyaku_impact", skill="fungokyaku", anchor="on toynaklarin temas noktasi (toe_f.R / toe_f.L ortasi), +Y = savurma yonu", start="sk_fungokyaku kare 22", loop=False,
    notes="iki toynak izi seklinde iki sicak parlama + savurma yonunde 30 m'lik koni buhar patlamasi (hedefi uzaga ucurur) + 2 sok halkasi; 30 kare")
def fx_fungokyaku_impact(col):
    n = 30
    sq = Seq("kokuo_fungokyaku_impact", n, step=1)
    rnd = random.Random(151)
    m_fl = mat("M_kkfi_flash", tex_flash("kkfi_flash", tint=(1.0, 0.90, 0.78)), emit=3.0, alpha=True)
    m_s = m_steam("M_kkfi_steam", SCALD, seed=152, emit=1.1)
    m_sh = mat("M_kkfi_shock", tex_jet("kkfi_shock", tint=(1.0, 0.92, 0.84), seed=153), emit=1.5, alpha=True)
    for sx in (1, -1):
        sq.add(t_star6(), lambda f, sx=sx: star6_pts(V(sx * 4.6, 0, 0), 16 * (0.5 + 0.5 * win(f, 0, 3)), 1.8 * (1 - win(f, 0, 6)) + 0.001, f, spin=0.2 * sx), m_fl)
        tg = t_grid(32, 1)

        def ring(f, sx=sx):
            k = 1 - (1 - win(f, 0, 14)) ** 2; e = 1 - ss(win(f, 8, 16)); rr = 1 + 13 * k; w = 2.2 * e + 0.001
            q = Quaternion(V(1, 0, 0), math.pi / 2)
            return [V(sx * 4.6, 0, 0) + q @ V(math.cos(2 * math.pi * i / 32) * (rr + (j - 0.5) * w), math.sin(2 * math.pi * i / 32) * (rr + (j - 0.5) * w), 0)
                    for j in range(2) for i in range(33)]
        sq.add(tg, ring, m_sh)
    for i in range(22):
        d = SF.rnd_dir(rnd, 0.45, V(0, 1, 0.1).normalized()); sz = rnd.uniform(2.5, 4.5); sp = rnd.uniform(20, 32)
        tm = t_billow(seed=1510 + i, nu=12, nv=6, lobes=6, amp=0.36)

        def fn(f, d=d, sz=sz, sp=sp, tm=tm):
            k = 1 - (1 - win(f, 0, 24)) ** 2
            return billow_at(tm, d * sp * k, sz * bell(f, 0, 4, 18, 30) * (0.5 + 0.7 * k), Quaternion(d, k * 3))
        sq.add(tm, fn, m_s)
    return sq.build(col)


# ---------------------------------------------------------------- FUTTON JOKI HO: agizdan basincli buhar topu
@fx("joki_ho_ball", skill="joki_ho", anchor="mouth -> hedef", start="sk_joki_ho kare 18", loop=True,
    notes="kendi anlatim (joki_ho_story.md): r 5 m sikistirilmis buhar topu - ice dogru donen 10 yumru (basinc), cevresinde 2 basinc halkasi "
          "(dik ve yatay, nabiz atar), arkada 4 halat iz; dongu 20 kare. Oneri hiz 80 m/s")
def fx_joki_ho_ball(col):
    n = 20
    sq = Seq("kokuo_joki_ho_ball", n, step=1)
    rnd = random.Random(161)
    m_s = m_steam("M_kkjh_steam", SCALD, seed=161, emit=1.3)
    m_s2 = m_steam("M_kkjh_steam2", STEAM, seed=162, emit=1.1)
    m_r = mat("M_kkjh_ring", tex_jet("kkjh_ring", tint=(1.0, 0.93, 0.86), seed=163), emit=1.8, alpha=True)
    for i in range(10):
        d = SF.rnd_dir(rnd, 3.2); ax = SF.rnd_dir(rnd, 3.2); sz = rnd.uniform(2.4, 3.2)
        tm = t_billow(seed=1610 + i, nu=12, nv=6, lobes=6, amp=0.36)

        def fn(f, d=d, ax=ax, sz=sz, tm=tm):
            ph = 2 * math.pi * f / n
            p = Quaternion(ax, ph) @ d * 2.6
            return billow_at(tm, p, sz * (0.9 + 0.1 * math.sin(ph * 2 + d.x * 3)), Quaternion(ax, ph * 2))
        sq.add(tm, fn, m_s if i % 2 else m_s2)
    for k, axis in enumerate((V(0, 1, 0), V(0, 0, 1))):
        tg = t_grid(32, 1)

        def ring(f, axis=axis, k=k):
            ph = 2 * math.pi * f / n
            rr = 6.2 + 0.8 * math.sin(ph * 2 + k * 1.5); w = 0.9
            q = axis.to_track_quat('Z', 'X')
            return [q @ V(math.cos(2 * math.pi * i / 32) * (rr + (j - 0.5) * w), math.sin(2 * math.pi * i / 32) * (rr + (j - 0.5) * w), 0) for j in range(2) for i in range(33)]
        sq.add(tg, ring, m_r)
    for i in range(4):
        a0 = 2 * math.pi * i / 4
        tr = t_rope(8, 8)

        def fn(f, a0=a0):
            ph = 2 * math.pi * f / n
            path = []; rad = []
            for j in range(9):
                u = j / 8
                a = a0 + ph + 2 * u
                path.append(V(math.cos(a) * 3.0, -3 - 18 * u, math.sin(a) * 3.0))
                rad.append(1.2 * (1 - u) ** 0.6 * math.sin(math.pi * min(1.0, 0.2 + u)))
            return rope_pts(path, rad, 8, up=V(0, 1, 0))
        sq.add(tr, fn, m_s2)
    return sq.build(col, loop=True)


@fx("joki_ho_burst", skill="joki_ho", anchor="carpma noktasi (yer)", start="top carptiginda", loop=False,
    notes="basincli top patlar: 0-4 basinc halkasi disa, 2-20 kaynar yumrular yarim kure gibi acilir (R 14 m) ve 20-60 haslayan alcak bulut olarak "
          "yere coker, 60'ta biter; 60 kare. Oneri hasar R 12 m")
def fx_joki_ho_burst(col):
    n = 60
    sq = Seq("kokuo_joki_ho_burst", n)
    rnd = random.Random(171)
    m_s = m_steam("M_kkjhb_steam", SCALD, seed=171, emit=1.1)
    m_s2 = m_steam("M_kkjhb_steam2", STEAM, seed=172, emit=0.95)
    m_sh = mat("M_kkjhb_shock", tex_jet("kkjhb_shock", tint=(1.0, 0.92, 0.84), seed=173), emit=1.6, alpha=True)
    tg = t_grid(40, 1)

    def ring(f):
        k = 1 - (1 - win(f, 0, 12)) ** 2; e = 1 - ss(win(f, 6, 14)); rr = 2 + 24 * k; w = 3.0 * e + 0.001
        return [V(math.cos(2 * math.pi * i / 40) * (rr + (j - 0.5) * w), math.sin(2 * math.pi * i / 40) * (rr + (j - 0.5) * w), 1.0) for j in range(2) for i in range(41)]
    sq.add(tg, ring, m_sh)
    for i in range(26):
        d = SF.rnd_dir(rnd, 1.5, V(0, 0, 1)); d.z = abs(d.z) * 0.8 + 0.1; d.normalize(); sz = rnd.uniform(3.5, 5.5)
        tm = t_billow(seed=1710 + i, nu=12, nv=6, lobes=6, amp=0.38)

        def fn(f, d=d, sz=sz, tm=tm):
            k = 1 - (1 - win(f, 2, 20)) ** 2
            sink = ss(win(f, 20, 50))
            p = d * (4 + 10 * k) * (1 + 0.3 * sink)
            p.z = p.z * (1 - 0.75 * sink) + sz * 0.4
            return billow_at(tm, p, sz * bell(f, 2, 8, 44, 60) * (0.7 + 0.5 * k), Quaternion(V(0, 0, 1), k * 2 + sink))
        sq.add(tm, fn, m_s if i % 2 else m_s2)
    return sq.build(col)


# ====================================================================== build / render / compose
def build(only=None):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for d in (FXDIR, TMP, os.path.join(TMP, "tex")):
        os.makedirs(d, exist_ok=True)
    sc = bpy.context.scene; sc.render.fps = FPS
    col = bpy.data.collections.new("fx"); sc.collection.children.link(col)
    info_path = os.path.join(FXDIR, "kokuo_fx.json")
    allinfo = json.load(open(info_path, encoding="utf8")) if os.path.exists(info_path) else {}
    for name, (fn, info) in FX.items():
        if only and name not in only.split(","):
            continue
        ob = fn(col)
        p = os.path.join(FXDIR, "kokuo_%s.glb" % name)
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
    "bijudama_blast": (None, 0, ("target", 150), (1, 3, 6, 10, 20, 30, 40, 60, 86), "far"),
    "futton_boil": ("sk_futton_boil", 22, ("target", 70), (0, 15, 30, 45), "near_big"),
    "horn_ram_jet": ("sk_horn_ram", 10, "hips", (0, 5, 10), "side_wide"),
    "horn_ram_impact": ("sk_horn_ram", 16, "horn", (0, 3, 8, 16, 26), "q34"),
    "steam_burst": ("sk_steam_burst", 16, "root", (0, 4, 10, 20, 34), "wide"),
    "futton_mojo": ("sk_futton_mojo", 36, "root", (4, 16, 30, 50, 80), "far_root"),
    "futton_mojo_field": ("sk_futton_mojo", 90, "root", (0, 20, 40), "far_root"),
    "gokaku_wake": ("sk_gokaku_totsugeki", 4, "root", (2, 8, 14, 20), "side_wide"),
    "tsunoori": ("sk_tsunoori", 8, "root", (6, 10, 14, 20, 28), "q34_wide"),
    "kairiki_muso": ("sk_kairiki_muso", 30, "hips", (0, 10, 20), "q34_wide"),
    "joki_no_yoroi": ("sk_joki_no_yoroi", 24, "hips", (0, 14, 28), "q34_wide"),
    "joki_no_yoroi_burst": ("idle", 0, "flank", (0, 4, 10, 16), "q34_wide"),
    "fungokyaku_thrust": ("sk_fungokyaku", 10, "hind", (0, 4, 8, 14), "side_wide"),
    "fungokyaku_impact": ("sk_fungokyaku", 22, "fronthoof", (0, 4, 10, 20), "q34_wide"),
    "joki_ho_ball": ("sk_joki_ho", 18, ("mouth_fly", 16), (0, 6, 12), "q34"),
    "joki_ho_burst": (None, 0, ("target", 70), (2, 8, 20, 40, 56), "near_big"),
}


def render(only=None):
    bpy.ops.wm.open_mainfile(filepath=BLEND)
    arm = bpy.data.objects["Kokuo_rig"]
    for t in arm.animation_data.nla_tracks:
        t.mute = True
    KK.toonify()
    sc, co = G.render_setup()
    sc.render.resolution_x, sc.render.resolution_y = 800, 600
    sc.eevee.taa_render_samples = 8
    sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0.30, 0.50, 0.78, 1)
    KK.S.matte_ground()
    col = bpy.data.collections.new("fx"); sc.collection.children.link(col)
    os.makedirs(os.path.join(TMP, "tex"), exist_ok=True)
    os.makedirs(os.path.join(TMP, "render"), exist_ok=True)
    objs = {}
    for name, (fn, info) in FX.items():
        if only and name not in only.split(","):
            continue
        objs[name] = fn(col)
        objs[name].hide_render = True
    camp = {"q34": ((-120, 140, 55), (0, 34, 30)), "wide": ((-170, 90, 70), (0, 10, 22)), "q34_wide": ((-140, 120, 60), (0, 14, 22)),
            "side_wide": ((170, 10, 40), (0, -6, 22)), "far_root": ((-190, 170, 110), (0, 0, 30))}
    for name, ob in objs.items():
        act, f0, where, frames, cam = SHOW[name]
        ob.hide_render = False
        for fe in frames:
            if act:
                n_act = int(bpy.data.actions[act].frame_range[1])
                KK.set_action(arm, act, min(f0 + fe, n_act))
            else:
                KK.set_action(arm, "idle", 0)
            pose = {pb.name: (pb.rotation_quaternion.copy(), pb.location.copy(), pb.scale.copy()) for pb in arm.pose.bones}
            arm.animation_data.action = None
            for pb in arm.pose.bones:
                q, l, s_ = pose[pb.name]; pb.rotation_quaternion = q; pb.location = l; pb.scale = s_
            sc.frame_set(fe)
            bpy.context.view_layer.update()
            mw = arm.matrix_world
            B = lambda b, tail=False: mw @ (arm.pose.bones[b].tail if tail else arm.pose.bones[b].head)
            mouth = B("mouth", True)
            ob.rotation_euler = (0, 0, 0)
            if where == "mouth":
                ob.location = mouth
            elif where == "hips":
                ob.location = B("hips")
            elif where == "horn":
                ob.location = (B("horn.R", True) + B("horn.L", True)) * 0.5
            elif where == "root":
                ob.location = V(0, 0, 0)
            elif where == "flank":
                ob.location = V(6.5, 4, 24); ob.rotation_euler = (0, 0, -math.pi / 2)
            elif where == "hind":
                ob.location = V(0, (B("toe.R", True).y + B("toe.L", True).y) * 0.5, 0)
            elif where == "fronthoof":
                ob.location = V(0, (B("toe_f.R", True).y + B("toe_f.L", True).y) * 0.5 + 2, max(0.0, B("toe_f.R", True).z))
            elif where[0] == "mouth_fly":
                ob.location = mouth + V(0, 1, 0) * (where[1] + 60.0 * fe / FPS)
            else:
                ob.location = V(0, where[1], 0)
            bpy.context.view_layer.update()
            cl, ct = camp.get(cam, ((0, 0, 0), (0, 0, 0)))
            if cam in ("far", "near_big"):
                ty = where[1]
                cl, ct = {"far": ((-95, ty - 95, 55), (0, ty, 14)), "near_big": ((-50, ty - 40, 30), (0, ty, 6))}[cam]
            G.shoot(sc, co, os.path.join(TMP, "render", "%s_%03d.png" % (name, fe)), cl, ct, 30)
        ob.hide_render = True
    print("FX_RENDER_OK")


def compose():
    from PIL import Image, ImageDraw
    os.makedirs(SHOTS, exist_ok=True)
    info = json.load(open(os.path.join(FXDIR, "kokuo_fx.json"), encoding="utf8"))
    REF = {"bijudama": ["Kokuōs_Tailed_Beast_Ball.png", "storm/c_052.png", "storm/c_053.png"],
           "horn_ram": ["Tsunoori.png", "storm/c_058.png", "storm/c_064.png"], "tsunoori": ["Tsunoori.png", "storm/c_036.png"],
           "fungokyaku": ["Fungōkyaku.png"], "kairiki_muso": ["Steam_Armour_Anime.png", "storm/a_013.png"],
           "joki_no_yoroi": ["Steam_Armour_Anime.png"], "joki_ho": ["Skilled_Mist.png"], "futton_boil": ["Skilled_Mist.png"],
           "steam_burst": ["storm/c_053.png"], "futton_mojo": ["Steam_Armour_Anime.png"], "gokaku_totsugeki": ["storm/c_064.png", "storm/c_060.png"]}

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
        rows = [[(os.path.join(TMP, "render", "%s_%03d.png" % (nm, f)), "%s kare %d" % (nm, f)) for f in SHOW[nm][3]] for nm in parts if nm in SHOW]
        W, H = 400, 300
        cols = max([len(r) for r in rows] + [max(1, len(refs)) + (2 if os.path.exists(story) else 0)])
        sh = Image.new("RGB", (W * cols, (H + 22) * (len(rows) + 1)), (16, 16, 16)); d_ = ImageDraw.Draw(sh)
        x0 = 0
        for i, p in enumerate(refs[:cols]):
            d_.text((i * W + 4, 4), "KAYNAK: " + os.path.basename(p).encode("ascii", "replace").decode(), fill=(255, 255, 0)); sh.paste(fit(p, W, H), (i * W, 22)); x0 = (i + 1) * W
        if os.path.exists(story) and x0 < W * cols:
            txt = open(story, encoding="utf8").read()
            lines = []
            for ln in txt.split("\n"):
                while len(ln) > 90:
                    lines.append(ln[:90]); ln = ln[90:]
                lines.append(ln)
            d_.text((x0 + 6, 6), ("KENDI ANLATIM (%s_story.md):\n" % sk + "\n".join(lines[:22])).encode("latin-1", "replace").decode("latin-1"), fill=(255, 255, 0))
        for r_, row in enumerate(rows):
            for i, (p, lab) in enumerate(row):
                x = i * W; y = (r_ + 1) * (H + 22)
                d_.text((x + 4, y + 4), "MODEL: " + lab, fill=(255, 255, 255))
                if os.path.exists(p):
                    sh.paste(fit(p, W, H), (x, y + 22))
        out = os.path.join(SHOTS, "kokuo_teknik_%s.png" % sk)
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
