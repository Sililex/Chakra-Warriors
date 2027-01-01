"""Saiken (Rokubi, Alti Kuyruk) - kaynaktan, sifirdan Blender modeli + iskelet + aksiyonlar. Sablon: shukaku.py (yardimcilar oradan).

Kaynaklar refs/bijuu/saiken/ (Narutopedia: Saiken, Young_Saiken, Acid_Spray, Water_Release_Starch_Syrup_Capturing_Field,
Biju_Conference, Seishin_Sekai, Biju_released, Tailed_Beasts_vs_Madara) + tech/ (Utakata teknikleri) + vid/ (Storm Connections
Utakata/Saiken hareket seti kareleri fr_b, yuz kirpimlari face_crops.jpg).
Ortak tasarim (piksel olcumu, govde boyu H = bas tepesi):
- dik oturan dev sumuklu bocek: kardan adam gibi uc kat yumru (alt karin en genis ~0.70H, orta gogus ~0.52H, bas ~0.43H),
  katlar arasinda sig boyun / bel kirisigi; bas one tasan kubbe
- bas tepesinden yukari-disa iki kisa goz sapi (~0.15H), uclari topuz + koyu bebek, cevresinde halka
- yuz: alt yarida yay gibi dizili 11 dikey oval delik (kaynakta 'deliksi agiz' = Storm'da sirıtan izgara), altinda genis
  lavanta dudakli agiz yarigi (Seishin_Sekai), koseler yukari
- cok kucuk ince kollar (gogus yanindan, eller gobek ustunde, 3 kisa parmak), cok kisa ayaklar (karin altindan one cikan
  yassi pati, 4 kisa parmak)
- alti yassi kurek kuyruk: bel arkasindan yelpaze (2 dik, 2 capraz, 2 yerde yana), uclari kanca gibi disa kivrik
- renk: acik lavanta-beyaz (hafif mavi), lavanta golge, beyaz sumuk damla cizgileri; boyali 2-3 ton + hafif kir
Calistir:  blender -b --python plan/blender/assets/saiken.py -- build      (model + aksiyon + glb + .blend)
           blender -b --python plan/blender/assets/saiken.py -- prev       (yalniz sekil, gri, 4 aci)
           blender -b --python plan/blender/assets/saiken.py -- render [views|anims]
           python plan/blender/assets/saiken.py compose                    (kaynak | model sayfalari, PIL)
Eksenler: Blender Z yukari, on +Y, sag +X -> glTF/Godot +Y yukari, on -Z. 1 birim = 1 m.
"""
import math, os, sys, random, json

ROOT_DIR = r"D:\Naruto 3D Game"
TMP = os.path.join(ROOT_DIR, "_tmp", "saiken")
OUT_GLB = os.path.join(ROOT_DIR, "_tmp", "assets", "glb", "saiken")
SHOTS = os.path.join(ROOT_DIR, "Ekran görüntüleri", "2026-12-17", "saiken")
REFS = os.path.join(ROOT_DIR, "refs", "bijuu", "saiken")
REN = os.path.join(TMP, "render")
BLEND = os.path.join(OUT_GLB, "saiken.blend")
GLB = os.path.join(OUT_GLB, "saiken.glb")
TEX = 2048
FPS = 30
N_TAIL = 12
VER = os.environ.get("SAI_VER", "v1")

# renkler (sRGB) - Seishin_Sekai / Biju_Conference / Storm kareleri goz damlasi
C_BASE = (0.84, 0.85, 0.94)
C_SHADE = (0.66, 0.66, 0.83)
C_LINE = (0.36, 0.34, 0.50)
C_DRIP = (0.97, 0.98, 1.00)
C_DIRT = (0.60, 0.58, 0.62)
C_LIP = (0.64, 0.56, 0.82)
C_LIP_D = (0.47, 0.39, 0.66)
C_HOLE = (0.20, 0.16, 0.27)
C_MOUTH = (0.28, 0.17, 0.30)
C_RING = (0.55, 0.53, 0.72)

# govde profili (x = 0 duzleminde orta cizgi; her z icin elips yari eksenleri)
PROF_Z = [0.45, 0.8, 2.5, 6.0, 10.0, 14.0, 17.5, 20.0, 22.5, 25.5, 27.5, 29.5, 32.0, 35.0, 38.0, 40.8, 42.6, 43.4]
PROF_RX = [7.5, 11.0, 16.5, 18.8, 19.2, 18.4, 15.4, 12.2, 11.8, 10.8, 8.6, 9.2, 9.6, 9.4, 8.2, 5.6, 2.4, 0.5]
PROF_RY = [6.8, 10.0, 14.2, 15.8, 16.2, 15.4, 12.8, 10.4, 10.6, 10.2, 8.8, 9.8, 10.4, 10.2, 8.8, 6.0, 2.6, 0.5]
PROF_YC = [0.6, 0.6, 0.8, 1.0, 1.1, 1.2, 1.4, 1.8, 2.4, 2.9, 3.4, 4.6, 5.6, 5.8, 5.0, 4.0, 3.4, 3.2]
HEAD_TOP = 43.4

# yuz
HOLE_N = 11
HOLE_X = 7.0               # en dis delik x
HOLE_Z0 = 32.6             # orta delik merkezi
HOLE_LIFT = 1.7            # koselerde yukari (sirıtma yayi)
SLIT_W = 8.2               # agiz yarigi yari eni
SLIT_Z0 = 30.1
SLIT_LIFT = 2.1

# kuyruklar: R tarafi (L aynalanir). a = yerde yana, b = capraz, c = dik
# v4: alti kuyruk radyal yelpaze (her biri ayri sayilabilir): yerdeki cift yana-one (yukaridan gorunur, ucu kalkik),
#     capraz cift 50 derece disa ve orta yukseklikte, dik cift dik ama birbirinden ayrik (uclar x +-15, arada 30 m bosluk)
TAIL_R = {"low": [(7.0, -6.5, 7.0), (13.0, -9.5, 4.6), (20.0, -10.5, 3.8), (27.0, -8.5, 4.2), (33.0, -4.0, 6.5), (36.5, 1.5, 10.5), (37.0, 6.5, 15.0)],
          "mid": [(6.0, -9.0, 11.0), (12.0, -14.0, 14.0), (19.0, -18.0, 18.5), (26.0, -20.0, 24.0), (32.0, -19.0, 29.5), (36.5, -16.5, 33.5), (38.5, -13.0, 36.0)],
          "high": [(3.0, -9.0, 14.0), (5.0, -14.0, 21.0), (7.2, -17.5, 29.0), (9.4, -19.0, 37.0), (11.6, -18.5, 44.5), (13.8, -16.0, 50.0), (15.0, -12.5, 52.0)]}
TAIL_HINT = {"low": (0, 0, 1), "mid": (0, -1, 0.1), "high": (0, -1, 0.05)}
# ad -> (tur, isaret): a/b/c sag, d/e/f sol
TAILS = {"a": ("low", 1), "b": ("mid", 1), "c": ("high", 1), "d": ("high", -1), "e": ("mid", -1), "f": ("low", -1)}

try:
    import bpy, bmesh
    from mathutils import Vector, Matrix, Quaternion
    from mathutils.bvhtree import BVHTree
    HAVE_BPY = True
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import gedo_mazo as G
    import shukaku as S
except ImportError:
    HAVE_BPY = False


def V(*a):
    return Vector(a)


def hole_z(x):
    return HOLE_Z0 + HOLE_LIFT * (x / HOLE_X) ** 2


def slit_z(x):
    return SLIT_Z0 + SLIT_LIFT * (x / SLIT_W) ** 2


def prof_at(z):
    """z yuksekliginde (yc, rx, ry)"""
    import bisect
    if z <= PROF_Z[0]:
        return PROF_YC[0], PROF_RX[0], PROF_RY[0]
    if z >= PROF_Z[-1]:
        return PROF_YC[-1], PROF_RX[-1], PROF_RY[-1]
    i = bisect.bisect_right(PROF_Z, z) - 1
    t = (z - PROF_Z[i]) / (PROF_Z[i + 1] - PROF_Z[i])
    f = lambda L: L[i] + (L[i + 1] - L[i]) * t
    return f(PROF_YC), f(PROF_RX), f(PROF_RY)


class Curve:
    def __init__(self, pts, sub=24):
        self.P = G.catmull([V(*p) for p in pts], sub)
        self.S = [0.0]
        for i in range(1, len(self.P)):
            self.S.append(self.S[-1] + (self.P[i] - self.P[i - 1]).length)
        self.L = self.S[-1]

    def at(self, s):
        s = max(0.0, min(self.L, s))
        for i in range(1, len(self.S)):
            if self.S[i] >= s:
                t = (s - self.S[i - 1]) / max(1e-9, self.S[i] - self.S[i - 1])
                return self.P[i - 1].lerp(self.P[i], t)
        return self.P[-1].copy()

    def tan(self, s):
        return (self.at(s + 0.3) - self.at(s - 0.3)).normalized()


# v5: tavus kusu / cicek yelpazesi. Her kuyruk kendi yatay acisinda (onden olculur, +sag) ve kendi yukselisinde; sag / sol ciftler
#     ayna DEGIL (yandan bakinca izdusumleri ayri): sag a +70/15, b +110/45, c +150/72; sol e -70/42, d -110/64, f -150/16
TAIL_AE = {"a": (70.0, 15.0), "b": (110.0, 45.0), "c": (150.0, 72.0), "d": (-110.0, 64.0), "e": (-70.0, 42.0), "f": (-150.0, 16.0)}
TAIL_LEN = 46.0


def tail_pts(t):
    al, el = TAIL_AE[t]
    a = math.radians(al); E = math.radians(el)
    d = (math.sin(a), math.cos(a))
    root = (2.5 * math.copysign(1, al), -6.5, 9.0)
    pts = []
    for k in range(7):
        u = k / 6
        e = E * (0.55 + 0.45 * u) if el > 30 else E * (1 - 0.6 * u)        # dikler kalkarak, yerdekiler yere yatarak cikar
        h = TAIL_LEN * u * math.cos(e) + 4.0 * u
        z = root[2] + TAIL_LEN * u * math.sin(e)
        if el <= 30:
            z = max(z, 3.6) + 9.0 * u ** 3                                    # yerdeki kuyrugun ucu yukari kivrik
        pts.append((root[0] + d[0] * h, root[1] + d[1] * h, z))
    return pts


def tail_hint(t):
    al, el = TAIL_AE[t]
    a = math.radians(al)
    if el <= 30:
        return (0.25 * math.sin(a), 0.25 * math.cos(a), 1.0)             # yerdeki: yuzu yukari
    return (0.7 * math.sin(a), 0.7 * math.cos(a) - 0.7, 0.12)            # kalkik: genis yuzu disa-arkaya (onden ve arkadan genis gorunur)


def tail_curve(t):
    return Curve(tail_pts(t))


# ====================================================================== iskelet (dinlenme, on +Y, sag +X)
STALK_R = [(3.4, 3.8, 41.0), (5.2, 5.0, 44.8), (6.6, 6.2, 47.8)]


def rig_def():
    _yc, _rx, _ry = prof_at(SLIT_Z0)
    yf = _yc + _ry                          # yuz onu (agiz yarigi yuksekliginde)
    B = [("root", V(0, 0, 0), V(0, 4, 0), None),
         ("hips", V(0, 0, 6.0), V(0, 0.3, 16.0), "root"),
         ("spine_01", V(0, 0.3, 16.0), V(0, 0.9, 21.5), "hips"),
         ("spine_02", V(0, 0.9, 21.5), V(0, 1.4, 25.5), "spine_01"),
         ("chest", V(0, 1.4, 25.5), V(0, 2.0, 28.0), "spine_02"),
         ("neck_01", V(0, 2.0, 28.0), V(0, 2.6, 30.5), "chest"),
         ("head", V(0, 3.6, 30.5), V(0, 3.6, 39.5), "neck_01"),
         ("jaw", V(0, 3.5, 29.2), V(0, yf - 0.5, 28.9), "head"),
         ("mouth", V(0, yf + 0.3, SLIT_Z0), V(0, yf + 2.3, SLIT_Z0), "head"),     # agiz cikisi: asit / sumuk / bijudama
         ("head_top", V(0, 2.4, HEAD_TOP), V(0, 2.4, HEAD_TOP + 1.6), "head"),    # binici
         ("belly", V(0, 4.0, 11.0), V(0, 10.0, 11.0), "hips")]
    for s, sx in (("R", 1), ("L", -1)):
        def X(v):
            return V(v[0] * sx, v[1], v[2])
        B += [("stalk.%s_1" % s, X(STALK_R[0]), X(STALK_R[1]), "head"), ("stalk.%s_2" % s, X(STALK_R[1]), X(STALK_R[2]), "stalk.%s_1" % s)]
        sh = (10.0, 4.0, 24.5); el = (11.6, 7.6, 20.6); wr = (10.6, 11.3, 18.6); ht = (9.8, 13.4, 17.6)
        B += [("upper_arm." + s, X(sh), X(el), "spine_02"), ("forearm." + s, X(el), X(wr), "upper_arm." + s), ("hand." + s, X(wr), X(ht), "forearm." + s)]
        for i, ox in enumerate((-0.55, 0.0, 0.55)):
            a = (ht[0] + ox * 0.3, ht[1] - 0.2, ht[2] + ox * 0.9)
            b = (a[0] - 0.2, a[1] + 0.9, a[2] - 0.8)
            B.append(("finger%d.%s" % (i + 1, s), X(a), X(b), "hand." + s))
        B += [("thigh." + s, X((7.5, 3.0, 8.0)), X((10.5, 4.5, 3.0)), "hips"),
              ("shin." + s, X((10.5, 4.5, 3.0)), X((9.4, 10.3, 1.4)), "thigh." + s),
              ("foot." + s, X((9.4, 10.3, 1.4)), X((9.4, 14.7, 0.9)), "shin." + s)]
    for t in TAILS:
        c = tail_curve(t)
        prev = "hips"
        for k in range(N_TAIL):
            nm = "tail_%s_%02d" % (t, k + 1)
            B.append((nm, c.at(c.L * k / N_TAIL), c.at(c.L * (k + 1) / N_TAIL), prev)); prev = nm
    return B


# ====================================================================== yuksek parcalar
def tail_w(u):
    """sisman kurek: yari en (m), u = s / L (Storm: kuyruk eni ~ bas eninin 0.7'si)"""
    if u < 0.6:
        return 4.0 + 2.3 * math.sin(u / 0.6 * math.pi / 2)
    k = (u - 0.6) / 0.4
    return 6.3 * math.cos(k * math.pi / 2) ** 0.65 + 0.05


def tail_th(u):
    return max(0.45, 4.4 * (1 - u) ** 0.85 + 1.2 * u * (1 - u))


def blade(name, c, hint, col, ring=20, n=60):
    """yassi kurek kuyruk: her halkada en = U x T yonu, kalinlik T x W; uc yuvarlak kapak"""
    bm = bmesh.new()
    U = V(*hint).normalized()
    rings = []
    for i in range(n + 1):
        u = i / n
        s = c.L * u
        p = c.at(s); T = c.tan(s)
        W = U.cross(T)
        if W.length < 1e-3:
            W = V(1, 0, 0).cross(T)
        W.normalize(); Th = T.cross(W).normalized()
        w = tail_w(u); th = tail_th(u)
        rg = []
        for j in range(ring):
            a = 2 * math.pi * j / ring
            ca, sa = math.cos(a), math.sin(a)
            # mercek kesit: kenarlar ince (|sin| ^ 0.8)
            rg.append(bm.verts.new(p + W * (w * ca) + Th * (th * math.copysign(abs(sa) ** 0.85, sa))))
        rings.append(rg)
    for i in range(n):
        for j in range(ring):
            j2 = (j + 1) % ring
            bm.faces.new((rings[i][j], rings[i][j2], rings[i + 1][j2], rings[i + 1][j]))
    for end in (0, n):
        T = c.tan(0 if end == 0 else c.L)
        cen = bm.verts.new(c.at(0 if end == 0 else c.L) + T * (0.6 if end else -1.2))
        rg = rings[end]
        for j in range(ring):
            j2 = (j + 1) % ring
            bm.faces.new((rg[j2], rg[j], cen) if end == 0 else (rg[j], rg[j2], cen))
    bm.normal_update()
    return G.obj_from_bm(name, bm, (), col)


def build_high(bdef, col):
    bone = {b[0]: b for b in bdef}
    H = lambda n: bone[n][1]
    T = lambda n: bone[n][2]
    parts = []

    def add(o, bones, fall=3.0):
        parts.append((o, bones, fall))
        return o
    # govde: uc katli kardan adam profili
    add(G.tube("hp_torso", [V(0, y, z) for y, z in zip(PROF_YC, PROF_Z)], list(zip(PROF_RX, PROF_RY)), ring=56, sub=5, col=col, cap0=0.03, cap1=0.6),
        ["hips", "spine_01", "spine_02", "chest", "neck_01", "head"], 2.5)
    # karin onu / gogus onu / alin kabariklari (Storm: karin en cok, gogus orta, bas gogsun ustunde one tasar)
    add(G.ellipsoid("hp_belly", V(0, 7.0, 10.5), (14.5, 9.5, 9.5), col=col, seg=48), ["hips", "belly"], 3.0)
    add(G.ellipsoid("hp_chestf", V(0, 6.6, 23.4), (9.0, 6.2, 4.8), col=col, seg=40), ["spine_02", "spine_01"], 3.0)
    add(G.ellipsoid("hp_brow", V(0, 10.8, 36.0), (8.0, 5.2, 4.6), col=col, seg=40), ["head"], 3.0)
    add(G.ellipsoid("hp_lip", V(0, 11.2, 29.3), (7.8, 3.6, 1.9), col=col, seg=40), ["jaw", "head"], 1.0)
    # goz saplari: ince tup + uc topuz
    for s, sx in (("R", 1), ("L", -1)):
        a, m_, t_ = H("stalk.%s_1" % s), T("stalk.%s_1" % s), T("stalk.%s_2" % s)
        d0 = (m_ - a).normalized()
        add(G.tube("hp_stalk" + s, [a - d0 * 1.5, a, m_, t_], [(1.15, 1.15), (0.9, 0.9), (0.72, 0.72), (0.7, 0.7)], ref=V(1, 0, 0), ring=16, sub=4, col=col,
                   cap0=0.5, cap1=0.3), ["stalk.%s_1" % s, "stalk.%s_2" % s], 1.0)
        add(G.ellipsoid("hp_knob" + s, t_ + (t_ - m_).normalized() * 0.4, (1.25, 1.25, 1.25), col=col, seg=24), ["stalk.%s_2" % s], 1.0)
    # kollar: kucuk ve ince (Storm: on kol + 3 parmak gobek ustunde)
    for s, sx in (("R", 1), ("L", -1)):
        add(G.ellipsoid("hp_shoulder" + s, V(9.3 * sx, 3.8, 24.4), (2.3, 2.4, 2.4), col=col, seg=24), ["upper_arm." + s, "spine_02"], 2.0)
        a, b_ = H("upper_arm." + s), T("upper_arm." + s); d = (b_ - a).normalized()
        add(G.tube("hp_uarm" + s, [a - d * 0.6, a + d * 2.0, b_], [(1.4, 1.4), (1.25, 1.2), (1.1, 1.05)], ring=16, col=col), ["upper_arm." + s], 2.0)
        a, b_ = H("forearm." + s), T("forearm." + s); d = (b_ - a).normalized()
        add(G.tube("hp_farm" + s, [a - d * 0.3, a + d * 2.0, b_], [(1.1, 1.05), (1.05, 1.0), (0.95, 0.9)], ring=16, col=col), ["forearm." + s], 2.0)
        a, b_ = H("hand." + s), T("hand." + s); d = (b_ - a).normalized()
        add(G.tube("hp_hand" + s, [a - d * 0.3, a + d * 1.2, b_], [(1.0, 0.9), (1.35, 0.75), (1.25, 0.65)], ref=V(0, 0, 1), ring=16, col=col, cap1=0.6),
            ["hand." + s], 1.0)
        for i in range(1, 4):
            nm = "finger%d.%s" % (i, s)
            a, b_ = H(nm), T(nm); d = (b_ - a).normalized()
            add(G.tube("hp_" + nm, [a - d * 0.3, a + d * 0.5, b_], [(0.42, 0.4), (0.4, 0.38), (0.3, 0.28)], ring=10, sub=3, col=col, cap1=0.7), [nm], 1.0)
        # bacak: cok kisa, karin altindan cikar; yassi pati + 4 kisa parmak
        a, b_ = H("shin." + s), T("shin." + s)
        add(G.tube("hp_leg" + s, [H("thigh." + s), a, b_ + V(0, 0, 0.3)], [(3.0, 3.0), (2.5, 2.4), (2.1, 2.0)], ring=20, col=col), ["thigh." + s, "shin." + s], 1.5)
        fx = H("foot." + s).x
        add(G.ellipsoid("hp_foot" + s, V(fx, 12.5, 1.15), (3.0, 4.1, 1.15), col=col, seg=28), ["foot." + s], 1.0)
        for i, ox in enumerate((-1.9, -0.65, 0.65, 1.9)):
            bx = fx + ox
            add(G.tube("hp_toe%d%s" % (i, s), [V(bx, 15.1, 0.9), V(bx + ox * 0.1, 16.3, 0.75), V(bx + ox * 0.15, 17.1, 0.62)],
                       [(0.62, 0.55), (0.58, 0.5), (0.45, 0.4)], ring=10, sub=3, col=col, cap1=0.8), ["foot." + s], 1.0)
    # alti kuyruk
    for t, (kind, sx) in TAILS.items():
        c = tail_curve(t)
        o = blade("hp_tail_" + t, c, tail_hint(t), col)
        add(o, ["tail_%s_%02d" % (t, k + 1) for k in range(N_TAIL)], 1.5)
    return parts


# ====================================================================== govde: birlesim -> voksel -> agiz delikleri -> sadelestir -> UV
def hole_specs():
    out = []
    for i in range(HOLE_N):
        x = -HOLE_X + 2 * HOLE_X * i / (HOLE_N - 1)
        k = abs(x) / HOLE_X
        out.append((x, hole_z(x), 0.36 - 0.12 * k, 0.78 - 0.24 * k))     # x, z, yari en, yari boy
    return out


def mouth_cutters(bvh, col):
    bm = bmesh.new()
    for (x, z, hw, hh) in hole_specs():
        h = bvh.ray_cast(V(x, 60, z), V(0, -1, 0), 100)
        p, n = h[0], h[1].normalized()
        Xa = V(1, 0, 0); Xa = (Xa - n * Xa.dot(n)).normalized(); Zt = Xa.cross(n).normalized()
        rot = Matrix((Xa, n, Zt)).transposed().to_quaternion()
        e = G.ellipsoid("cut_h", p - n * 0.25, (hw, 1.15, hh), col=col, seg=24, rot=rot)
        bm.from_mesh(e.data); bpy.data.objects.remove(e)
    # agiz yarigi: yuzden iceri egri tup
    pts, rads = [], []
    n_ = 17
    for i in range(n_):
        x = -SLIT_W - 0.3 + (2 * SLIT_W + 0.6) * i / (n_ - 1)
        z = slit_z(x)
        hit = bvh.ray_cast(V(x, 60, z), V(0, -1, 0), 100)
        y = hit[0].y if hit[0] else 10.0
        k = min(1.0, abs(x) / (SLIT_W + 0.3))
        pts.append(V(x, y - 1.0, z)); rads.append((0.08 + 0.30 * (1 - k * k) ** 0.6, 1.9))
    tb = G.tube("cut_slit", pts, rads, ref=V(0, 0, 1), ring=20, sub=3, col=col, cap0=0.9, cap1=0.9)
    bm.from_mesh(tb.data); bpy.data.objects.remove(tb)
    return G.obj_from_bm("cut_mouth", bm, (), col)


def make_body(parts, hcol, gcol, target=86000):
    bm = bmesh.new()
    for o, _, _ in parts:
        bm.from_mesh(o.data)
    uni = G.obj_from_bm("sa_union", bm, (), hcol)
    mr = uni.modifiers.new("rm", 'REMESH'); mr.mode = 'VOXEL'; mr.voxel_size = 0.2; mr.adaptivity = 0.0
    ms = uni.modifiers.new("sm", 'SMOOTH'); ms.factor = 0.5; ms.iterations = 6
    G.apply_mods(uni)
    print('SAI remesh tris', len(uni.data.polygons))
    bvh_pre = BVHTree.FromObject(uni, bpy.context.evaluated_depsgraph_get())
    pc = bpy.data.objects.new('_precut', uni.data.copy()); hcol.objects.link(pc)
    cut = mouth_cutters(bvh_pre, hcol)
    mc = cut.modifiers.new('rm', 'REMESH'); mc.mode = 'VOXEL'; mc.voxel_size = 0.07
    G.apply_mods(cut)
    md = uni.modifiers.new("b", 'BOOLEAN'); md.object = cut; md.operation = 'DIFFERENCE'; md.solver = 'EXACT'
    G.apply_mods(uni)
    bpy.data.objects.remove(cut)
    bmn = bmesh.new(); bmn.from_mesh(uni.data)
    bmesh.ops.recalc_face_normals(bmn, faces=bmn.faces); bmn.to_mesh(uni.data); bmn.free()
    nt = sum(len(p.vertices) - 2 for p in uni.data.polygons)
    print("SAI union tris", nt)
    body = bpy.data.objects.new("Saiken_body", uni.data.copy()); gcol.objects.link(body)
    md = body.modifiers.new("dec", 'DECIMATE'); md.ratio = target / nt; md.use_symmetry = True; md.symmetry_axis = 'X'
    body.modifiers.new("tri", 'TRIANGULATE')
    G.apply_mods(body)
    for p in body.data.polygons:
        p.use_smooth = True
    bpy.data.objects.remove(uni)
    bpy.context.view_layer.objects.active = body
    for o in bpy.context.view_layer.objects:
        o.select_set(o == body)
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.002)
    bpy.ops.object.mode_set(mode='OBJECT')
    print("SAI body tris", len(body.data.polygons))
    return body, bvh_pre


# ====================================================================== boyama
def paint_body(geo, bdef, bvh_pre):
    import numpy as np
    pos, nrm, ao = geo["pos"], geo["nrm"], geo["ao"]
    valid = pos[..., 0] > -9000
    pt = S.Painter(pos, nrm, valid)
    P, Nn = pt.P, pt.N
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    xa = np.abs(x)
    rnd = random.Random(17)
    bone = {b[0]: b for b in bdef}
    # agiz / delik ici: kesimden onceki yuzeyin gerisinde kalanlar
    inside = np.zeros(len(P), dtype=bool)
    win = (xa < SLIT_W + 1.0) & (z > SLIT_Z0 - 1.5) & (z < HOLE_Z0 + HOLE_LIFT + 1.6) & (y > 5)
    for i in np.nonzero(win)[0]:
        h = bvh_pre.ray_cast(Vector((x[i], 60.0, z[i])), Vector((0, -1, 0)), 100)
        if h[0] is not None and y[i] < h[0].y - 0.12:
            inside[i] = True
    zs = SLIT_Z0 + SLIT_LIFT * (np.clip(xa, 0, SLIT_W) / SLIT_W) ** 2
    near_hole = np.zeros(len(P), dtype=bool)
    for (hx_, hz_, hw_, hh_) in hole_specs():
        near_hole |= ((x - hx_) / (hw_ + 0.25)) ** 2 + ((z - hz_) / (hh_ + 0.25)) ** 2 < 1.0
    holes_in = inside & near_hole
    mouth_in = inside & ~near_hole & (np.abs(z - zs) < 0.9)
    # dudak: yarigin alti ve ustunde lavanta bant (Seishin_Sekai), on yuz
    face = (y > 6.0) & (Nn[:, 1] > 0.05)
    k = np.clip(xa / (SLIT_W + 0.8), 0, 1)
    lip_lo = face & (z < zs) & (z > zs - (1.35 - 0.6 * k ** 2)) & (xa < SLIT_W + 0.6)
    lip_up = face & (z >= zs) & (z < zs + 0.38 * (1 - k ** 2)) & (xa < SLIT_W + 0.4)
    lip = (lip_lo | lip_up) & ~inside
    lip_edge = lip & (np.abs(z - (zs - (1.35 - 0.6 * k ** 2))) < 0.12)
    # goz sapi ucu halkasi (topuzun on yuzunde, bebegin cevresi)
    ring = np.zeros(len(P))
    for s in ("R", "L"):
        a = np.array(bone["stalk.%s_2" % s][1]); b = np.array(bone["stalk.%s_2" % s][2])
        d = (b - a) / np.linalg.norm(b - a)
        c = b + d * 0.4
        ed = eye_dir(s)
        e = c + np.array(ed) * 1.0
        dd = np.linalg.norm(P - e, axis=1)
        ring = np.maximum(ring, ((dd > 0.7) & (dd < 1.15) & (np.linalg.norm(P - c, axis=1) < 1.6)).astype(float))
    # kat kirisikleri: govde ici bukumler (AO dusuk + yatay), kalin koyu cizgi yok, ince C_LINE
    aov = ao.reshape(-1)[pt.idx]
    crease = np.zeros(len(P))
    for zc_, wid in ((19.6, 0.22), (27.2, 0.2)):
        yc_, rx_, ry_ = prof_at(zc_)
        zz = zc_ + 0.4 * (y - yc_) / max(ry_, 1) * 0
        band = (np.abs(z - zz) < wid) & (aov < 0.8) & (y > -4) & (xa < rx_ + 0.6)
        crease = np.maximum(crease, band.astype(float))
    # sumuk damla cizgileri (Saiken.png / Biju_Conference: beyaz, ince, asagi akan, ucta damla)
    drip = np.zeros(len(P))
    cand = np.nonzero((Nn[:, 2] > -0.2) & (z > 3) & ~inside)[0]
    rng = np.random.default_rng(9); rng.shuffle(cand)
    seeds = []
    for ci in cand[:40000]:
        p = P[ci]
        if all(np.sum((P[q] - p) ** 2) > 10.5 * 10.5 for q in seeds):
            seeds.append(ci)
        if len(seeds) > 130:
            break
    print("SAI drips", len(seeds))
    for ci in seeds:
        p0 = P[ci]; n0 = Nn[ci]
        Lr = rnd.uniform(1.4, 3.6); W = rnd.uniform(0.05, 0.09)
        # asagi (yuzeye teget) birkac kisa paralel cizgi
        down = np.array([0, 0, -1.0]) - n0 * (-n0[2]); nd = np.linalg.norm(down)
        if nd < 0.2:
            continue
        down /= nd
        side = np.cross(n0, down)
        for j in range(rnd.choice((1, 2, 2, 3))):
            off = side * rnd.uniform(-0.9, 0.9); L = Lr * rnd.uniform(0.5, 1.0)
            wig = rnd.uniform(-0.25, 0.25)
            pts = [p0 + off + down * (L * u) + side * (wig * math.sin(u * 3.0)) for u in np.linspace(0, 1, 7)]
            A = np.array(pts)
            ids = pt.near(A.mean(0), L + 1.5)
            if len(ids) == 0:
                continue
            Q = P[ids]; best = np.full(len(ids), 1e9); bt = np.zeros(len(ids))
            for m in range(len(A) - 1):
                a = A[m]; b = A[m + 1]; ab = b - a; l2 = max(ab @ ab, 1e-9)
                t = np.clip((Q - a) @ ab / l2, 0, 1)
                dd = np.linalg.norm(Q - (a + t[:, None] * ab), axis=1)
                upd = dd < best; best = np.where(upd, dd, best); bt = np.where(upd, (m + t) / (len(A) - 1), bt)
            hw = W * (0.6 + 0.4 * bt) + 0.02
            fc = (Nn[ids] @ n0) > 0.5
            acc = np.clip((hw - best) / 0.03 + 0.5, 0, 1) * fc
            # uc damla
            de = np.linalg.norm(Q - A[-1], axis=1)
            acc = np.maximum(acc, np.clip((W * 1.6 - de) / 0.03 + 0.5, 0, 1) * fc)
            drip[ids] = np.maximum(drip[ids], acc)
    # --- renk
    base = np.array(C_BASE)[None, :].repeat(len(P), 0)
    nz = S.vnoise(P, 0.09, 1) * 0.6 + S.vnoise(P, 0.31, 2) * 0.4
    base *= (0.965 + 0.07 * nz)[:, None]
    base *= (0.985 + 0.03 * S.vnoise(P, 2.7, 3))[:, None]
    # alt yuzler hafif lavanta (boyali ikinci ton), AO ile ucuncu ton
    under = np.clip((-Nn[:, 2] - 0.15) / 0.4, 0, 1)
    t_ao = np.clip((aov - 0.5) / 0.15, 0, 1)
    shade = np.clip(under * 0.55 + (1 - t_ao) * 0.8, 0, 1)
    col = base * (1 - shade[:, None] * 0.55) + np.array(C_SHADE) * (shade[:, None] * 0.55)
    dirt = np.clip((3.2 - z) / 3.0, 0, 1) * (0.5 + 0.5 * S.vnoise(P, 0.6, 4))
    col = col * (1 - dirt[:, None] * 0.35) + np.array(C_DIRT) * dirt[:, None] * 0.35
    dr = np.clip(drip, 0, 1)[:, None]
    col = col * (1 - dr * 0.45) + np.array(C_DRIP) * dr * 0.45     # yumusak sumuk izi (plastik parlama degil)
    col = np.where(lip[:, None], np.array(C_LIP), col)
    col = np.where(lip_edge[:, None], np.array(C_LIP_D), col)
    col = np.where(ring[:, None] > 0.5, np.array(C_RING), col)
    col = np.where(mouth_in[:, None], np.array(C_MOUTH), col)
    col = np.where(holes_in[:, None], np.array(C_HOLE), col)
    img = np.zeros((TEX * TEX, 4), dtype=np.float32); img[:, 3] = 1
    img[:, :3] = np.array(C_BASE)
    img[pt.idx, :3] = np.clip(col, 0, 1)
    os.makedirs(os.path.join(TMP, "tex"), exist_ok=True)
    p = os.path.join(TMP, "tex", "saiken_body.png")
    S.save_png(p, img.reshape(TEX, TEX, 4))
    return p


# ====================================================================== gozler (sap ucunda koyu parlak bebek) + sumuk iplikleri
def eye_dir(s):
    sx = 1 if s == "R" else -1
    return tuple(V(0.55 * sx, 1.0, 0.35).normalized())


def tex_eye():
    import numpy as np
    T = 128
    yy, xx = np.meshgrid((np.arange(T) + 0.5) / T, (np.arange(T) + 0.5) / T, indexing='ij')
    col = np.ones((T, T, 3)) * np.array((0.07, 0.06, 0.10))
    hi = ((xx - 0.30) ** 2 + (yy - 0.72) ** 2) < 0.006
    col = np.where(hi[..., None], np.array((0.92, 0.92, 1.0)), col)
    img = np.ones((T, T, 4), dtype=np.float32); img[..., :3] = col
    p = os.path.join(TMP, "tex", "saiken_eye.png"); S.save_png(p, img)
    return p


def build_face_parts(gcol, bdef):
    bone = {b[0]: b for b in bdef}
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap")
    spec = []
    for s in ("R", "L"):
        a, b = bone["stalk.%s_2" % s][1], bone["stalk.%s_2" % s][2]
        c = b + (b - a).normalized() * 0.4
        d = V(*eye_dir(s))
        cen = c + d * 1.02
        n0 = len(bm.verts)
        tb = bmesh.new(); tuv = tb.loops.layers.uv.new("UVMap")
        bmesh.ops.create_uvsphere(tb, u_segments=20, v_segments=10, radius=0.72, calc_uvs=True)
        q = V(0, 0, 1).rotation_difference(d)
        bmesh.ops.transform(tb, matrix=Matrix.Translation(cen) @ q.to_matrix().to_4x4() @ Matrix.Diagonal((1, 1, 0.75, 1)), verts=tb.verts)
        me = bpy.data.meshes.new("_tmp"); tb.to_mesh(me); tb.free()
        bm.from_mesh(me); bpy.data.meshes.remove(me)
        spec.append((n0, len(bm.verts), "stalk.%s_2" % s))
    eyes = G.obj_from_bm("Saiken_eyes", bm, (), gcol)
    m = S.mat_img("M_saiken_eye", tex_eye(), rough=0.3)
    eyes.data.materials.append(m)
    # duz UV: on izdusum (parlama ust-solda)
    for p in eyes.data.polygons:
        p.use_smooth = True
    uvd = eyes.data.uv_layers[0].data
    for poly in eyes.data.polygons:
        for li in poly.loop_indices:
            vi = eyes.data.loops[li].vertex_index
            co = eyes.data.vertices[vi].co
            sp = 0 if vi < spec[0][1] else 1
            a = bone[spec[sp][2]][1]; b = bone[spec[sp][2]][2]
            c = b + (b - a).normalized() * 0.4 + V(*eye_dir("R" if sp == 0 else "L")) * 1.02
            uvd[li].uv = (0.5 + (co.x - c.x) / 1.6, 0.5 + (co.z - c.z) / 1.6)
    # sumuk iplikleri: kuyruklar / sap arasi gerili ince seritler (Storm: beyaz yari saydam aglar)
    strands = [("tail_c_06", "tail_b_07", 0.5), ("tail_d_06", "tail_e_07", 0.5), ("stalk.L_2", "tail_d_08", 0.35), ("tail_b_09", "tail_a_10", 0.45),
               ("tail_c_09", "stalk.R_2", 0.3)]
    sb = bmesh.new(); suv = sb.loops.layers.uv.new("UVMap")
    sspec = []
    for (b0, b1, w) in strands:
        p0 = (bone[b0][1] + bone[b0][2]) * 0.5; p1 = (bone[b1][1] + bone[b1][2]) * 0.5
        d = (p1 - p0); L = d.length; dn = d.normalized()
        side = dn.cross(V(0, 1, 0.2)).normalized()
        nseg = 10; vs = []
        for i in range(nseg + 1):
            u = i / nseg
            sag = -math.sin(math.pi * u) * L * 0.12
            ww = w * (1.6 - 1.2 * math.sin(math.pi * u)) * (0.8 + 0.2 * math.sin(u * 13))
            c = p0.lerp(p1, u) + V(0, 0, sag)
            vs.append((sb.verts.new(c - side * ww), sb.verts.new(c + side * ww), u))
        n_first = vs[0][0].index if False else None
        for i in range(nseg):
            f = sb.faces.new((vs[i][0], vs[i][1], vs[i + 1][1], vs[i + 1][0]))
            for lp, uv in zip(f.loops, ((0, i / nseg), (1, i / nseg), (1, (i + 1) / nseg), (0, (i + 1) / nseg))):
                lp[suv].uv = uv
        sspec.append((b0, b1, vs))
    sb.verts.index_update()
    wmap = []
    for (b0, b1, vs) in sspec:
        for a_, b_, u in vs:
            wmap.append((a_.index, b0, b1, u))
            wmap.append((b_.index, b0, b1, u))
    slime = G.obj_from_bm("Saiken_slime", sb, (), gcol)
    ms = bpy.data.materials.new("M_saiken_slime"); ms.use_nodes = True
    bs = ms.node_tree.nodes["Principled BSDF"]
    bs.inputs["Base Color"].default_value = (0.86, 0.88, 0.98, 1); bs.inputs["Alpha"].default_value = 0.55
    bs.inputs["Roughness"].default_value = 0.3
    ms.blend_method = 'BLEND'; ms.use_backface_culling = False
    try:
        ms.surface_render_method = 'BLENDED'
    except Exception:
        pass
    slime.data.materials.append(ms)
    return [(eyes, spec), (slime, ("BLEND2", wmap))]


# ====================================================================== deri
def seg_dist(p, a, b):
    ab = b - a
    t = max(0.0, min(1.0, (p - a).dot(ab) / max(ab.length_squared, 1e-9)))
    return (p - (a + ab * t)).length


def jaw_frac(p):
    """agiz yariginin altindaki yuz (alt dudak + cene) -> cene payi"""
    if abs(p.x) > SLIT_W + 2.0 or p.y < 5.0 or p.z < 25.5 or p.z > SLIT_Z0 + SLIT_LIFT + 0.5:
        return 0.0
    zc = slit_z(max(-SLIT_W, min(SLIT_W, p.x)))
    t = min(1.0, max(0.0, (zc - p.z + 0.1) / 0.45))
    side = min(1.0, max(0.0, (SLIT_W + 2.0 - abs(p.x)) / 2.2))
    low = min(1.0, max(0.0, (p.z - 25.5) / 1.6))
    fy = min(1.0, max(0.0, (p.y - 5.0) / 2.5))
    return t * side * low * fy


def skin_body(body, arm, parts, bdef):
    bone = {b[0]: b for b in bdef}
    bv = []
    for o, bones, fall in parts:
        bv.append((BVHTree.FromPolygons([v.co for v in o.data.vertices], [p.vertices for p in o.data.polygons]), bones, fall))
    vg = {n: body.vertex_groups.new(name=n) for n, *_ in bdef}
    for v in body.data.vertices:
        p = v.co
        ds = []
        for b_, bones, fall in bv:
            r = b_.find_nearest(p, 9.0)
            if r[0] is not None:
                ds.append((r[3], bones, fall))
        if not ds:
            ds = [(0, ["hips"], 3)]
        dmin = min(d for d, _, _ in ds)
        acc = {}
        for d, bones, fall in ds:
            if d - dmin > 2.0:
                continue
            wp = math.exp(-(d - dmin) / 0.6)
            if len(bones) == 1:
                sub = {bones[0]: 1.0}
            else:
                bd = [(seg_dist(p, bone[b][1], bone[b][2]), b) for b in bones]
                bmn = min(x for x, _ in bd)
                sub = {b: math.exp(-(x - bmn) / fall) for x, b in bd}
                s_ = sum(sub.values()); sub = {k: w / s_ for k, w in sub.items()}
            for b, w in sub.items():
                acc[b] = acc.get(b, 0.0) + wp * w
        # kuyruk koku govdeye yumusak gecer
        tw = sum(w for b, w in acc.items() if b.startswith("tail_") and b.endswith("_01"))
        if tw > 0:
            ht = acc.get("hips", 0.0)
            acc["hips"] = ht + 0.35 * tw
        hw = acc.get("head", 0.0)
        j = jaw_frac(p)
        if hw > 0 and j > 0:
            acc["jaw"] = acc.get("jaw", 0.0) + hw * j; acc["head"] = hw * (1 - j)
        if p.y > 3 and 2 < p.z < 20 and abs(p.x) < 16:
            g = math.exp(-((p.x / 11.0) ** 2 + ((p.z - 10.5) / 7.0) ** 2))
            tot = sum(acc.get(b, 0) for b in ("hips", "spine_01"))
            if tot > 0 and g > 0.05:
                for b in ("hips", "spine_01"):
                    if b in acc:
                        acc[b] *= (1 - 0.8 * g)
                acc["belly"] = acc.get("belly", 0.0) + tot * 0.8 * g
        top = sorted(acc.items(), key=lambda x: -x[1])[:4]
        s_ = sum(w for _, w in top)
        for b, w in top:
            if w / s_ > 0.01:
                vg[b].add([v.index], w / s_, 'REPLACE')
    md = body.modifiers.new("Armature", 'ARMATURE'); md.object = arm
    body.parent = arm


def skin_rigid(o, arm, spec):
    if isinstance(spec, tuple) and spec[0] == "BLEND2":
        for vi, b0, b1, u in spec[1]:
            for bn, w in ((b0, 1 - u), (b1, u)):
                if w > 0.001:
                    g = o.vertex_groups.get(bn) or o.vertex_groups.new(name=bn)
                    g.add([vi], w, 'REPLACE')
    else:
        for n0, n1, bn in spec:
            g = o.vertex_groups.get(bn) or o.vertex_groups.new(name=bn)
            g.add(list(range(n0, n1)), 1.0, 'REPLACE')
    md = o.modifiers.new("Armature", 'ARMATURE'); md.object = arm
    o.parent = arm


# ====================================================================== animasyon cekirdegi
REST_HAND = {}
REST_FOOT = {}
ACT_INFO = {}
TAIL_SIDE = {"a": 1, "b": 1, "c": 1, "d": -1, "e": -1, "f": -1}
TAIL_KIND = {t: TAILS[t][0] for t in TAILS}
TAIL_D0 = {}


def pose_from(rig, o, t_sec):
    """o: parametre sozlugu -> (R, Tr, S). Ayaklar dunya hedefli IK (verilmezse dinlenme yerinde = kaymaz).
    Parametreler: yaw/lean/roll (kalca), hx/hy/hz, lean2/twist/roll2 (gogus), breathe, belly (karin sisme), squash (karin basik),
    head/head_yaw/head_roll, jaw (derece), stalk (saplar one/arkaya), stalk_spread, stalk_wig,
    hdx_/hdy_/hdz_ el hedefi (IK) + hpitch_, curl (parmak), fx_/fy_/fz_/fpitch_/fyaw_ ayak,
    tail_lift (+ kuyruklar kalkar/one), tail_spread (+ yelpaze acilir), tail_wave/tail_freq, tail_curl, tl_<a..f> tek kuyruk kaldir,
    ty_<a..f> tek kuyruk yana, tail_fwd (kuyruklar govde ustunden one devrilir)"""
    R, Tr, Sc = {}, {}, {}
    g = lambda k, d=0.0: o.get(k, d)
    R["hips"] = S.qz(g("yaw")) @ S.qx(-g("lean")) @ S.qy(g("roll"))
    R["spine_01"] = S.qx(-g("lean2") * 0.35 + g("breathe") * 0.3) @ S.qz(g("twist") * 0.35) @ S.qy(g("roll2") * 0.35)
    R["spine_02"] = S.qx(-g("lean2") * 0.35 + g("breathe") * 0.4) @ S.qz(g("twist") * 0.35) @ S.qy(g("roll2") * 0.35)
    R["chest"] = S.qx(-g("lean2") * 0.3 + g("breathe") * 0.3) @ S.qz(g("twist") * 0.3) @ S.qy(g("roll2") * 0.3)
    R["neck_01"] = S.qx(g("head") * 0.4) @ S.qz(g("head_yaw") * 0.4)
    R["head"] = S.qx(g("head") * 0.6) @ S.qz(g("head_yaw") * 0.6) @ S.qy(g("head_roll"))
    R["jaw"] = S.qx(-g("jaw", 0.0))
    Tr["hips"] = V(g("hx"), g("hy"), g("hz"))
    bl = 1.0 + 0.14 * g("belly"); sq = g("squash")
    Sc["belly"] = V(bl * (1 + 0.1 * sq), bl * (1 + 0.1 * sq), bl * (1 - 0.18 * sq))
    for s, sx in (("R", 1), ("L", -1)):
        st = g("stalk") + g("stalk_" + s)
        wig = g("stalk_wig") * math.sin(2 * math.pi * 1.3 * t_sec + (0 if s == "R" else 1.9))
        R["stalk.%s_1" % s] = S.qx(st * 0.5 + wig) @ S.qy(sx * g("stalk_spread") * 0.5)
        R["stalk.%s_2" % s] = S.qx(st * 0.5 + wig * 0.8) @ S.qy(sx * g("stalk_spread") * 0.5)
        c = g("curl_" + s, g("curl", 0.0))
        for i in range(1, 4):
            R["finger%d.%s" % (i, s)] = S.qx(-c) @ S.qz(sx * (i - 2) * g("spread", 0.0))
    # kuyruklar: kok uc kemigine bolunmus DUNYA eksenli egim (kalkis / one devrilme / yelpaze) + yerel dalga; ikincil hareket benzetimle
    #   tail_lift / tl_<t>  + : kuyruk kokunden yukari kalkar (yerdekiler havalanir, diktekiler sirtin ustune egilir)
    #   tail_fwd / tf_<t>   + : sirtin ustunden one devrilir (dunya X ekseni)
    #   tail_spread / ty_<t>+ : yelpaze disa / one acilir (dunya Z, taraf isaretli)
    tw, tf = g("tail_wave", 2.0), g("tail_freq", 0.25)
    for t in TAILS:
        sx = TAIL_SIDE[t]; kind = TAIL_KIND[t]
        lift = g("tail_lift") * {"low": 1.0, "mid": 0.35, "high": 0.0}[kind] + g("tl_" + t)     # dik kuyruklar birbirine katlanmasin
        spr = g("tail_spread") * (1.0 if kind != "high" else 0.6) + g("ty_" + t)
        fwd = g("tail_fwd") + g("tf_" + t)
        d0 = TAIL_D0[t]
        ax = d0.cross(V(0, 0, 1))
        ax = ax.normalized() if ax.length > 1e-3 else V(1, 0, 0)
        Qw = Quaternion(V(0, 0, 1), math.radians(sx * spr)) @ Quaternion(V(1, 0, 0), math.radians(-fwd)) @ Quaternion(ax, math.radians(lift))
        Qs = Quaternion().slerp(Qw, 1.0 / 3.0)
        ph0 = {"a": 0.0, "b": 1.1, "c": 2.2, "d": 2.9, "e": 4.0, "f": 5.1}[t]
        prev = "hips"
        for k in range(N_TAIL):
            b = "tail_%s_%02d" % (t, k + 1)
            ph = 2 * math.pi * tf * t_sec - k * 0.5 + ph0
            u = k / N_TAIL
            wav = tw * math.sin(ph) * (0.35 + u)
            loc = S.qz(wav) @ S.qx(-g("tail_curl") * u)
            if k < 3:
                Mx = rig.fk(R, Tr)
                Qp = rig.acc(Mx, prev)
                R[b] = Qp.inverted() @ Qs @ Qp @ loc
            else:
                R[b] = loc
            prev = b
    for s, sx in (("R", 1), ("L", -1)):
        ft = V(g("fx_" + s), g("fy_" + s), g("fz_" + s)) + REST_FOOT[s]
        rig.ik2(R, Tr, "thigh." + s, "shin." + s, ft, V(sx * 0.6, -0.6, -0.5))
        rig.orient(R, Tr, "foot." + s, S.qz(g("fyaw_" + s)) @ S.qx(g("fpitch_" + s)))
    for s, sx in (("R", 1), ("L", -1)):
        if g("hik_" + s, 1.0) > 0.5:
            ht = V(g("hdx_" + s), g("hdy_" + s), g("hdz_" + s)) + REST_HAND[s]
            pole = V(sx * 1.0, -0.3, -0.4)
            rig.ik2(R, Tr, "upper_arm." + s, "forearm." + s, ht, pole)
            rig.orient(R, Tr, "hand." + s, S.qz(sx * g("hyaw_" + s)) @ S.qx(g("hpitch_" + s)) @ S.qy(sx * g("hroll_" + s)))
    return R, Tr, Sc


def chains():
    ch = []
    for t in TAILS:
        ch.append((["tail_%s_%02d" % (t, k + 1) for k in range(N_TAIL)], 0.2, 0.84))
    for s in ("R", "L"):
        ch.append((["stalk.%s_1" % s, "stalk.%s_2" % s], 0.4, 0.8))
    return ch


def sim_and_key(rig, frames, loop):
    passes = 3 if loop else 1
    state = {}
    CH = chains()
    for ps in range(passes):
        for f, (R, Tr, Sc) in enumerate(frames):
            M = rig.fk(R, Tr)
            for ci, (ch, stiff, damp) in enumerate(CH):
                des = [M[ch[0]].translation.copy()] + [rig.tail_of(M, b) for b in ch]
                if ci not in state:
                    state[ci] = [[q.copy() for q in des], [q.copy() for q in des]]
                pts, prv = state[ci]
                pts[0] = des[0].copy()
                for i in range(1, len(pts)):
                    vel = (pts[i] - prv[i]) * damp
                    prv[i] = pts[i].copy()
                    pts[i] = pts[i] + vel + (des[i] - pts[i]) * stiff
                    Lb = rig.len[ch[i - 1]]
                    dv = pts[i] - pts[i - 1]
                    if dv.length > 1e-7:
                        pts[i] = pts[i - 1] + dv.normalized() * Lb
                    if pts[i].z < 0.6:                 # kuyruk yerin altina girmez
                        pts[i].z = 0.6
                prv[0] = pts[0].copy()
            if ps == passes - 1:
                for ci, (ch, _, _) in enumerate(CH):
                    pts = state[ci][0]
                    for i, b in enumerate(ch):
                        rig.aim(R, Tr, b, pts[i + 1] - pts[i])
                rig.key(R, Tr, f, Sc)


def run_spec(rig, arm, name, n, fn, loop=False, release=None, notes=""):
    act = G.new_action(arm, name, n - 1 if loop else n)
    frames = []
    rng = range(n) if loop else range(n + 1)
    for f in rng:
        frames.append(pose_from(rig, fn(f), f / FPS))
    sim_and_key(rig, frames, loop)
    G.finish_action(arm, act, loop)
    ACT_INFO[name] = {"frames": n, "sec": round(n / FPS, 3), "loop": loop}
    if release is not None:
        ACT_INFO[name]["release_frame"] = release
        ACT_INFO[name]["release_k"] = round(release / n, 3)
    if notes:
        ACT_INFO[name]["notes"] = notes
    # ayak yuksekligi (yere batma / kayma denetimi): foot kemiginin topuk ve parmak ucu
    mn = 99.0
    for R, Tr, Sc in frames:
        M = rig.fk(R, Tr)
        for s in ("R", "L"):
            mn = min(mn, M["foot." + s].translation.z - REST_FOOT[s].z, rig.tail_of(M, "foot." + s).z - REST_TOE[s].z)
    ACT_INFO[name]["min_foot_z_m"] = round(mn, 3)
    FRAMES[name] = frames
    return frames


REST_TOE = {}
FRAMES = {}


def breath_fn(n, amp=1.0, cycles=1):
    def fn(f):
        b = math.sin(2 * math.pi * cycles * f / n)
        return {"breathe": 1.5 * amp * b, "belly": 0.08 * amp * (0.5 + 0.5 * b), "hz": -0.2 * amp * (0.5 + 0.5 * b),
                "head": -1.0 * amp * b, "squash": 0.15 * amp * (0.5 + 0.5 * b)}
    return fn


def make_actions(arm, bdef):
    rig = S.Rig(arm, bdef)
    for t in TAILS:
        c = tail_curve(t); TAIL_D0[t] = (c.at(c.L / N_TAIL) - c.at(0)).normalized()
    for s in ("R", "L"):
        REST_HAND[s] = rig.head["hand." + s].copy()
        REST_FOOT[s] = rig.head["foot." + s].copy()
        REST_TOE[s] = rig.tail_of(rig.fk({}, {}), "foot." + s).copy()
    rep = {}
    import importlib
    import saiken_actions as A
    importlib.reload(A)
    A.ACTIONS(sys.modules[__name__], rig, arm, rep)
    for pb in arm.pose.bones:
        pb.rotation_quaternion = Quaternion(); pb.location = V(0, 0, 0); pb.scale = V(1, 1, 1)
    rep["ik_clamps"] = rig.clamps
    print("SAI_ANIM", json.dumps(rep)[:2000])
    feet = {"note": "her kare [ayak bilegi, parmak ucu] yerden yukseklik farki (m, dinlenmeye gore) R/L; basan ayakta 0 olmali", "actions": {}}
    for name, frames in FRAMES.items():
        d = {"R": [], "L": []}
        for R, Tr, Sc in frames:
            M = rig.fk(R, Tr)
            for s in ("R", "L"):
                d[s].append([round(M["foot." + s].translation.z - REST_FOOT[s].z, 3), round(rig.tail_of(M, "foot." + s).z - REST_TOE[s].z, 3)])
        feet["actions"][name] = d
    with open(os.path.join(OUT_GLB, "saiken_feet.json"), "w", encoding="utf8") as fh:
        json.dump(feet, fh)
    return rep


# ====================================================================== BUILD
def export(gcol):
    lc = bpy.context.view_layer.layer_collection.children[gcol.name]
    bpy.context.view_layer.active_layer_collection = lc
    kw = dict(filepath=GLB, export_format="GLB", use_active_collection=True, export_apply=False, export_yup=True,
              export_animations=True, export_skins=True, export_morph=True, export_def_bones=False,
              export_animation_mode='ACTIONS', export_force_sampling=True, export_frame_step=1, export_image_format='AUTO')
    bpy.ops.export_scene.gltf(**kw)


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.fps = FPS
    for d in (TMP, OUT_GLB, REN, os.path.join(TMP, "tex")):
        os.makedirs(d, exist_ok=True)
    hcol = bpy.data.collections.new("sai_high"); sc.collection.children.link(hcol)
    gcol = bpy.data.collections.new("saiken"); sc.collection.children.link(gcol)
    bdef = rig_def()
    import numpy as np
    gb = os.path.join(TMP, 'geo.blend'); gz = os.path.join(TMP, 'geo_maps.npz')
    if os.environ.get('SAI_REUSE') and os.path.exists(gb) and os.path.exists(gz):
        bpy.ops.wm.open_mainfile(filepath=gb)
        sc = bpy.context.scene; sc.render.fps = FPS
        hcol = bpy.data.collections["sai_high"]; gcol = bpy.data.collections["saiken"]
        for o in list(hcol.objects):
            if o.name != '_precut':
                bpy.data.objects.remove(o)
        parts = build_high(bdef, hcol)
        body = bpy.data.objects["Saiken_body"]
        bvh_pre = BVHTree.FromObject(bpy.data.objects['_precut'], bpy.context.evaluated_depsgraph_get())
        d = np.load(gz); geo = {k: d[k] for k in d.files}
    else:
        parts = build_high(bdef, hcol)
        print("SAI parts", len(parts))
        body, bvh_pre = make_body(parts, hcol, gcol)
        bpy.ops.wm.save_as_mainfile(filepath=gb)
        geo = S.bake_geo(body)
        np.savez(gz, **geo)
    tex = paint_body(geo, bdef, bvh_pre)
    body.data.materials.clear(); body.data.materials.append(S.mat_img("M_saiken_body", tex, rough=0.9))
    face = build_face_parts(gcol, bdef)
    arm = G.build_armature(bdef, gcol)
    arm.name = "Saiken_rig"; arm.data.name = "Saiken_rig"
    skin_body(body, arm, parts, bdef)
    for o, spec in face:
        skin_rigid(o, arm, spec)
    for o in list(hcol.objects):
        bpy.data.objects.remove(o)
    bpy.data.collections.remove(hcol)
    if os.environ.get('SAI_STOP') == 'model':
        bpy.ops.wm.save_as_mainfile(filepath=BLEND)
        print("SAI_MODEL_OK")
        return
    rep = make_actions(arm, bdef)
    export(gcol)
    bpy.ops.wm.save_as_mainfile(filepath=BLEND)
    tris = {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in gcol.objects if o.type == 'MESH'}
    zh = max(v.co.z for v in body.data.vertices if abs(v.co.x) < 3 and -2 < v.co.y < 8)
    zmax = max(v.co.z for v in body.data.vertices)
    info = {"height_head_top_m": round(zh, 2), "stalk_tip_m": round(max(v.co.z for v in body.data.vertices if abs(v.co.x) > 4 and v.co.y > 0 and v.co.z > 40), 2),
            "max_z_m (kuyruk ucu)": round(zmax, 2), "version": VER,
            "length_m": round(max(v.co.y for v in body.data.vertices) - min(v.co.y for v in body.data.vertices), 1),
            "width_m (yerdeki kuyruklar dahil)": round(2 * max(abs(v.co.x) for v in body.data.vertices), 1),
            "body_width_m": round(2 * max(PROF_RX), 1),
            "axes": "Blender Z up / +Y front / +X right -> glTF +Y up / -Z front", "tris": tris, "total_tris": sum(tris.values()),
            "tail_len_m": {t: round(tail_curve(t).L, 2) for t in TAILS},
            "tails": {t: "%s %s" % (TAILS[t][0], "sag" if TAILS[t][1] > 0 else "sol") for t in TAILS},
            "actions": ACT_INFO, "anim_report": rep,
            "attach": {"mouth": "mouth", "rider_head_top": "head_top", "jaw": "jaw", "hand_R": "hand.R", "hand_L": "hand.L",
                       "foot_R": "foot.R", "foot_L": "foot.L", "belly": "belly", "chest": "chest", "hips": "hips",
                       "eye_R": "stalk.R_2", "eye_L": "stalk.L_2",
                       **{"tail_%s_tip" % t: "tail_%s_%02d" % (t, N_TAIL) for t in TAILS}},
            "bones": [b[0] for b in bdef]}
    with open(os.path.join(OUT_GLB, "saiken_info.json"), "w", encoding="utf8") as fh:
        json.dump(info, fh, indent=1, ensure_ascii=False)
    print("SAI_OK", GLB, tris, "total", sum(tris.values()))


# ====================================================================== on izleme (sekil, gri)
def prev():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    hcol = bpy.data.collections.new("sai_high"); sc.collection.children.link(hcol)
    bdef = rig_def()
    parts = build_high(bdef, hcol)
    m = bpy.data.materials.new("g"); m.use_nodes = True
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.70, 0.71, 0.85, 1)
    for o, _, _ in parts:
        o.data.materials.clear(); o.data.materials.append(m)
        for p in o.data.polygons:
            p.use_smooth = True
    sc2, co = G.render_setup()
    S.matte_ground()
    sc.render.resolution_x, sc.render.resolution_y = (800, 600)
    sc.eevee.taa_render_samples = 4
    out = os.path.join(TMP, "prev"); os.makedirs(out, exist_ok=True)
    tag = os.environ.get("TAG", "p")
    G.shoot(sc, co, os.path.join(out, tag + "_front.png"), (0, 150, 26), (0, -6, 26), 35)
    G.shoot(sc, co, os.path.join(out, tag + "_side.png"), (150, 0, 26), (0, -6, 26), 35)
    G.shoot(sc, co, os.path.join(out, tag + "_q34.png"), (-100, 110, 40), (0, -6, 26), 35)
    G.shoot(sc, co, os.path.join(out, tag + "_back.png"), (60, -130, 40), (0, -6, 26), 35)
    G.shoot(sc, co, os.path.join(out, tag + "_g34.png"), (-110, 110, 92), (0, -6, 20), 35)
    G.shoot(sc, co, os.path.join(out, tag + "_top.png"), (0, -10, 220), (0, -6, 10), 35)
    print("PREV_OK")


# ====================================================================== RENDER
def toonify():
    for m in bpy.data.materials:
        if not m.use_nodes or m.name.startswith("_") or m.name == "M_saiken_slime":
            continue
        nt = m.node_tree; N = nt.nodes; L = nt.links
        b = N.get("Principled BSDF"); out = N.get("Material Output")
        if b is None or out is None:
            continue
        src = None
        for l in nt.links:
            if l.to_socket == b.inputs["Base Color"]:
                src = l.from_socket
        dif = N.new("ShaderNodeBsdfDiffuse")
        s2r = N.new("ShaderNodeShaderToRGB"); L.new(dif.outputs[0], s2r.inputs[0])
        ramp = N.new("ShaderNodeValToRGB")
        ramp.color_ramp.interpolation = 'CONSTANT'
        ramp.color_ramp.elements[0].position = 0.0; ramp.color_ramp.elements[0].color = (0.66, 0.66, 0.80, 1)
        ramp.color_ramp.elements[1].position = 0.2; ramp.color_ramp.elements[1].color = (1, 1, 1, 1)
        L.new(s2r.outputs[0], ramp.inputs[0])
        mx = N.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1
        if src:
            L.new(src, mx.inputs[6])
        else:
            mx.inputs[6].default_value = b.inputs["Base Color"].default_value
        L.new(ramp.outputs[0], mx.inputs[7])
        em = N.new("ShaderNodeEmission"); L.new(mx.outputs[2], em.inputs[0])
        L.new(em.outputs[0], out.inputs[0])
    ol = bpy.data.materials.new("_outline"); ol.use_nodes = True; ol.use_backface_culling = True
    nt = ol.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs[0].default_value = (0.10, 0.09, 0.16, 1)
    nt.links.new(em.outputs[0], nt.nodes["Material Output"].inputs[0])
    for o in bpy.data.objects:
        if o.name != "Saiken_body":
            continue
        o.data.materials.append(ol)
        sm = o.modifiers.new("ol", 'SOLIDIFY'); sm.thickness = 0.1; sm.offset = 1; sm.use_flip_normals = True
        sm.material_offset = len(o.data.materials) - 1; sm.use_rim = False
    sl = bpy.data.objects.get("Saiken_slime")
    if sl:
        sl.visible_shadow = False


def set_action(arm, name, frame):
    arm.animation_data.action = bpy.data.actions[name] if name else None
    if not name:
        for pb in arm.pose.bones:
            pb.rotation_quaternion = Quaternion(); pb.location = V(0, 0, 0); pb.scale = V(1, 1, 1)
    bpy.context.scene.frame_set(frame)


def bone_w(arm, b, tail=False):
    pb = arm.pose.bones[b]
    return arm.matrix_world @ (pb.tail if tail else pb.head)


def render_bg():
    sc = bpy.context.scene
    sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0.30, 0.42, 0.62, 1)


def render(only=None):
    rel = {}
    try:
        _inf = json.load(open(os.path.join(OUT_GLB, "saiken_info.json"), encoding="utf8"))
        for _k, _v in _inf.get("actions", {}).items():
            if _v.get("release_frame") is not None:
                rel[_k] = int(_v["release_frame"])
    except Exception as _e:
        print("no info", _e)
    bpy.ops.wm.open_mainfile(filepath=BLEND)
    os.makedirs(REN, exist_ok=True)
    arm = bpy.data.objects["Saiken_rig"]
    for t in arm.animation_data.nla_tracks:
        t.mute = True
    toonify()
    sc, co = G.render_setup()
    S.matte_ground(); render_bg()
    sc.render.resolution_x, sc.render.resolution_y = (480, 360) if os.environ.get('SAI_LOWRES') else (960, 720)
    sc.eevee.taa_render_samples = 8
    P = lambda n: os.path.join(REN, n + ".png")
    shoot = G.shoot
    if only in (None, "views"):
        set_action(arm, "idle", 0)
        shoot(sc, co, P("front"), (0, 150, 28), (0, -4, 26), 35)
        shoot(sc, co, P("q34"), (-100, 110, 38), (0, -4, 27), 35)
        shoot(sc, co, P("q34r"), (105, 100, 30), (0, -4, 27), 35)
        shoot(sc, co, P("q34_low"), (-50, 75, 6), (0, 0, 28), 30)
        shoot(sc, co, P("full_front_far"), (-30, 190, 26), (0, -8, 28), 35)
        from bpy_extras.object_utils import world_to_camera_view as _w2c
        _tips = {}
        for _vn, _cl, _ct in (("back", (40, -150, 45), (0, -8, 28)), ("top", (0, -20, 200), (0, -4, 10)), ("side", (150, 0, 28), (0, -6, 26)),
                              ("g34_25", (-110, 110, 92), (0, -6, 20)), ("side_25", (155, -6, 92), (0, -6, 20))):
            shoot(sc, co, P(_vn), _cl, _ct, 35)
            bpy.context.view_layer.update()
            _tips[_vn] = {t: list(_w2c(sc, co, bone_w(arm, "tail_%s_12" % t, True))[:2]) for t in TAILS}
        json.dump(_tips, open(os.path.join(REN, "tail_tips.json"), "w"))
        hc = bone_w(arm, "head_top") + V(0, 3, -7)
        shoot(sc, co, P("head_front"), tuple(hc + V(0, 40, 0)), tuple(hc), 50)
        shoot(sc, co, P("head_34"), tuple(hc + V(-26, 30, 4)), tuple(hc), 50)
        shoot(sc, co, P("head_side"), tuple(hc + V(38, 6, 2)), tuple(hc + V(0, 2, 0)), 50)
        shoot(sc, co, P("head_low"), tuple(hc + V(-14, 34, -12)), tuple(hc), 50)
        set_action(arm, "roar", 22)
        hc = bone_w(arm, "mouth")
        shoot(sc, co, P("mouth_open_close"), tuple(hc + V(-10, 32, 3)), tuple(hc), 50)
        shoot(sc, co, P("mouth_open_full"), (-80, 100, 34), (0, 0, 28), 35)
        ec = bone_w(arm, "stalk.R_2", True)
        set_action(arm, "idle", 0)
        ec = bone_w(arm, "stalk.R_2", True)
        shoot(sc, co, P("eye_close"), tuple(ec + V(4, 12, 1)), tuple(ec), 50)
    if only in (None, "anims"):
        for name, act in sorted(bpy.data.actions.items()):
            n = int(act.frame_range[1])
            fr = sorted(set([0, n // 5, 2 * n // 5, 3 * n // 5, 4 * n // 5, n]))
            ri = rel.get(name)
            if ri is not None and ri not in fr:
                fr = sorted(fr[:-2] + [ri, n]) if len(fr) > 5 else sorted(fr + [ri])
            for f in fr:
                set_action(arm, name, f)
                if name in ("walk", "run", "stomp", "leap", "turn_l", "turn_r", "hit", "charge"):
                    shoot(sc, co, P("a_%s_%03d" % (name, f)), (140, 30, 30), (0, 0, 26), 35)
                else:
                    shoot(sc, co, P("a_%s_%03d" % (name, f)), (-100, 115, 38), (0, 0, 27), 35)
    print("SAI_RENDER_OK")


# ====================================================================== sayfalar (PIL)
TT = {}


def compose():
    from PIL import Image, ImageDraw
    os.makedirs(SHOTS, exist_ok=True)
    info = json.load(open(os.path.join(OUT_GLB, "saiken_info.json"), encoding="utf8"))
    ver = info.get("version", "v")

    def fit(p, w, h):
        im = Image.open(p).convert("RGB"); im.thumbnail((w, h))
        bg = Image.new("RGB", (w, h), (30, 30, 30)); bg.paste(im, ((w - im.width) // 2, (h - im.height) // 2))
        return bg

    def save(sh, name):
        out = os.path.join(SHOTS, name + ".png")
        sh.save(out)
        print("SHEET", out)

    def sheet(name, pairs, w=900, h=600):
        sh = Image.new("RGB", (w * 2, (h + 26) * len(pairs)), (16, 16, 16)); d = ImageDraw.Draw(sh)
        for i, (a, b, la, lb) in enumerate(pairs):
            y = i * (h + 26)
            d.text((6, y + 6), "KAYNAK: " + la, fill=(255, 255, 255)); d.text((w + 6, y + 6), "MODEL: " + lb, fill=(255, 255, 255))
            sh.paste(fit(a, w, h), (0, y + 26)); sh.paste(fit(b, w, h), (w, y + 26))
        save(sh, name)

    def grid(name, files, cols=3, w=480, h=360):
        rows = (len(files) + cols - 1) // cols
        sh = Image.new("RGB", (w * cols, (h + 22) * rows), (16, 16, 16)); d = ImageDraw.Draw(sh)
        for i, (p, lab) in enumerate(files):
            x = (i % cols) * w; y = (i // cols) * (h + 22)
            d.text((x + 4, y + 4), lab, fill=(255, 255, 255))
            if os.path.exists(p):
                im_ = Image.open(p)
                sh.paste(fit(p, w, h), (x, y + 22))
                vn = os.path.basename(p)[:-4]
                if vn in TT:          # kuyruk sayimi: her kuyruk ucunda harf + toplam
                    sc_ = min(w / im_.width, h / im_.height); ox = (w - im_.width * sc_) / 2; oy = (h - im_.height * sc_) / 2
                    for t, (u, v) in TT[vn].items():
                        px = x + ox + u * im_.width * sc_; py = y + 22 + oy + (1 - v) * im_.height * sc_
                        d.ellipse((px - 8, py - 8, px + 8, py + 8), outline=(255, 40, 40), width=2); d.text((px + 9, py - 6), t, fill=(255, 40, 40))
                    d.text((x + 4, y + 22 + h - 16), "KUYRUK SAYISI: %d (%s)" % (len(TT[vn]), " ".join(sorted(TT[vn]))), fill=(255, 60, 60))
        save(sh, name)
    R = lambda n: os.path.join(REN, n + ".png")
    F = lambda n: os.path.join(REFS, n)
    try:
        TT.update(json.load(open(os.path.join(REN, "tail_tips.json"))))
    except Exception:
        pass
    if "anims" not in sys.argv:
        sheet("saiken_%s_karsilastirma_govde" % ver, [
            (F("Seishin_Sekai.png"), R("front"), "onden: uc kat yumru, kisa kollar, ayaklar, yelpaze kuyruk (Seishin_Sekai)", "onden"),
            (F("vid/fr_b/b_013.jpg"), R("q34"), "Storm 3/4: bas one tasar, delik siralari, saplar (Storm Connections)", "3/4"),
            (F("Young_Saiken.png"), R("q34_low"), "alt aci: armut govde, ayaklar (Young_Saiken)", "alt aci"),
            (F("vid/fr_b/b_005.jpg"), R("back"), "arka: alti kurek kuyruk yelpaze (Storm)", "arka"),
            (F("Saiken.png"), R("side"), "yan: kat kirisikleri, sumuk cizgileri (Saiken.png)", "yan"),
        ])
        sheet("saiken_%s_karsilastirma_yuz" % ver, [
            (F("vid/fr_b/b_037.jpg"), R("head_34"), "yuz 3/4: yay gibi dikey delik sirasi, sap ucu goz (Storm)", "bas 3/4"),
            (F("Seishin_Sekai.png"), R("head_front"), "yuz onden: delik sirasi + lavanta dudak (Seishin_Sekai)", "bas onden"),
            (F("Saiken.png"), R("head_low"), "yuz alttan: delikler, agiz (Saiken.png)", "bas alttan"),
            (F("Acid_Spray.png"), R("mouth_open_close"), "acik agiz (Acid_Spray)", "kukreme kare 22"),
            (F("Water_Release_Starch_Syrup_Capturing_Field.png"), R("eye_close"), "goz sapi: ici bos tup uc (Starch Syrup)", "goz sapi yakin"),
        ])
        grid("saiken_%s_acilar" % ver, [(R(n), n) for n in ("front", "side", "back", "top", "g34_25", "side_25", "q34", "q34r", "q34_low", "full_front_far", "head_front", "head_34",
                                                             "head_side", "head_low", "mouth_open_close", "mouth_open_full", "eye_close")])
    if "views" in sys.argv:
        return
    names = sorted(info["actions"].keys())
    import glob as _g
    for i in range(0, len(names), 4):
        files = []
        for nm in names[i:i + 4]:
            a = info["actions"][nm]
            n = a["frames"]
            fr = sorted(int(os.path.basename(q)[len("a_%s_" % nm):-4]) for q in _g.glob(R("a_%s_[0-9][0-9][0-9]" % nm)))
            for f in fr:
                files.append((R("a_%s_%03d" % (nm, f)), "%s  kare %d/%d%s" % (nm, f, n, "  <- cikis %d" % a["release_frame"] if a.get("release_frame") is not None else "")))
        grid("saiken_aksiyon_%02d" % (i // 4 + 1), files, cols=6, w=360, h=270)


if __name__ == "__main__":
    if not HAVE_BPY:
        compose()
    else:
        argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["build"]
        if argv[0] == "build":
            build()
        elif argv[0] == "prev":
            prev()
        elif argv[0] == "render":
            render(argv[1] if len(argv) > 1 else None)
