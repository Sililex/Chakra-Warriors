"""Son Goku (Yonbi, Dort Kuyruk) - kaynaktan, sifirdan Blender modeli + iskelet + aksiyonlar.

Kaynaklar refs/bijuu/son_goku/ (Narutopedia: Son_Goku, Son_trapped, Son's_Tailed_Beast_Ball, Monkey_Flame_Arson, Biju_released,
Naruto_and_Son_fist_bump, Tailed_Beasts_vs_Madara, Young_Son; storm/ Storm 4 kareleri A, B, head, anime). Ortak tasarim:
- kambur goril govde: dev omuz / trapez kamburu basin arkasinda bas hizasina kadar yukselir, boyun yok, bas gogsun ust onune gomulu
- bas eni omuz eninin ~1/4'u; acik yesil-gri yuz: one cikik maymun burnu (genis yassi burun, iki delik), kalin ofkeli kas (ortada asagi V)
  altinda cukura gomulu turuncu-sari gozler (kucuk siyah bebek), yuzu cevreleyen kirmizi yele / favori, cene altinda kirmizi sakal
- alinda krem renkli tac: alin bandi + ortada iki sarmal kivrim, sakaklardan disa sonra yukari kivrilan iki boynuz (uclari koyu)
- ust cene koselerinden asagi sarkan iki uzun halkali krem dis (uclari koyu), aralarinda iri kare disler; agiz ici pembe-mor
- buyuk sivri ucu maymun kulaklari (acik yesil), kirmizi tuy her yerde dalgali / sivri tutamli siluet
- gogus + karin: genis acik yesil levha (kenari tuy disli), eller ve ayaklar acik yesil, bileklerde tuy yakasi
- dort kalin kirmizi kuyruk, kalcadan arkaya-yukari yelpaze; ust kenarlarinda sira sira krem plaka diken (ucu koyu gri)
Calistir:  blender -b --python plan/blender/assets/son_goku.py -- build      (model + aksiyon + glb + .blend)
           blender -b --python plan/blender/assets/son_goku.py -- render     (.blend'den goruntuler)
           python plan/blender/assets/son_goku.py compose                    (kaynak | model sayfalari, PIL)
Eksenler: Blender Z yukari, on +Y, sag +X -> glTF/Godot +Y yukari, on -Z. 1 birim = 1 m. Bas tepesi ~51.7 m, boynuz ucu ~61 m.
"""
import math, os, sys, random, json

ROOT_DIR = r"D:\Naruto 3D Game"
TMP = os.path.join(ROOT_DIR, "_tmp", "son_goku")
OUT_GLB = os.path.join(ROOT_DIR, "_tmp", "assets", "glb", "son_goku")
SHOTS = os.path.join(ROOT_DIR, "Ekran görüntüleri", "2026-12-17", "son_goku")
REFS = os.path.join(ROOT_DIR, "refs", "bijuu", "son_goku")
REN = os.path.join(TMP, "render")
BLEND = os.path.join(OUT_GLB, "son_goku.blend")
GLB = os.path.join(OUT_GLB, "son_goku.glb")
TEX = 2048
FPS = 30
VER = os.environ.get("SG_VER", "v1")

# renkler (sRGB; kaynaktan: Son_Goku.png, Monkey_Flame_Arson, Storm B)
C_RED = (0.78, 0.13, 0.07)
C_RED_D = (0.50, 0.06, 0.05)
C_RED_L = (0.88, 0.24, 0.12)
C_SKIN = (0.76, 0.84, 0.72)
C_SKIN_D = (0.60, 0.69, 0.58)
C_LINE = (0.30, 0.36, 0.30)
C_BONE = (0.94, 0.85, 0.66)
C_BONE_D = (0.78, 0.66, 0.48)
C_TIP = (0.20, 0.19, 0.22)
C_MOUTH = (0.86, 0.47, 0.57)
C_THROAT = (0.30, 0.10, 0.20)
C_NOSTRIL = (0.16, 0.18, 0.16)

# bas / yuz olculeri
HEAD_C = (0.0, 14.0, 45.5)
HEAD_R = (6.8, 6.6, 6.2)
EYE_Z = 45.25
EYE_X = 3.2
EYE_W = 1.5
EYE_SLANT = (-0.20, 0.20)     # ic kose asagi, dis kose yukari degil: ofke icin ust kapak ice egik (kapak egrisinde)
EYE_UP, EYE_DN = 0.36, 0.46
EYE_UV = 2.6
IRIS = (0.05, -0.06, 0.50)
MOUTH_W = 6.0                 # v6: goril agzi - genis
MOUTH_Z0 = 39.25
MOUTH_LIFT = -0.8             # koseler asagi (hirlama)
# v6: domuz burnu degil goril yuzu: one cikik yuvarlak burun diski yerine genis, yuksek agiz bolgesi (prognati) +
# kas ortasindan inen kopru + alta bakan delikli yassi genis burun (face_front_trapped / face_side_tbb)
MUZZLE_C, MUZZLE_R = (0.0, 18.6, 40.5), (6.2, 3.7, 3.7)
NOSE_C, NOSE_R = (0.0, 21.5, 43.0), (2.5, 1.2, 1.5)
BROW = [(-6.0, 17.4, 48.6), (-3.4, 19.9, 46.9), (0.0, 20.9, 45.9), (3.4, 19.9, 46.9), (6.0, 17.4, 48.6)]
# yuz (acik yesil) on izdusum sag yarisi (x, z), alttan uste
FACE_R = [(0.0, 37.6), (2.2, 37.7), (4.0, 38.1), (5.3, 39.0), (5.7, 40.4), (5.6, 42.2), (5.9, 44.2), (5.8, 46.2), (4.9, 47.8),
          (2.4, 48.7), (0.0, 48.9)]
BELLY_R = [(0.0, 14.8), (7.0, 15.8), (11.2, 18.8), (13.2, 23.0), (13.8, 28.0), (12.8, 33.0), (10.0, 36.6), (5.0, 37.9), (0.0, 37.6)]
N_TAIL = 10
JAW_GAIN = 1.2              # v6: agiz animedeki gibi kocaman acilsin (Son_Goku.png 3/4)
TAILS = "abcd"
TAIL_X0 = (-4.2, -1.4, 1.4, 4.2)

try:
    import bpy, bmesh
    from mathutils import Vector, Matrix, Quaternion
    from mathutils.bvhtree import BVHTree
    HAVE_BPY = True
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import gedo_mazo as G
except ImportError:
    HAVE_BPY = False


def V(*a):
    return Vector(a)


def mouth_zc(x):
    return MOUTH_Z0 + MOUTH_LIFT * (x / MOUTH_W) ** 2


def mouth_hz(x):
    k = min(1.0, abs(x) / (MOUTH_W + 0.4))
    return 0.28 + 0.30 * (1 - k * k) ** 0.7


def eye_lids(u):
    """goz: u (-EYE_W ic .. +EYE_W dis) -> (alt kapak v, ust kapak v). Ust kapak ice dogru asagi (ofke)."""
    t = max(-1.0, min(1.0, u / EYE_W))
    k = max(0.0, 1 - t * t)
    up = EYE_UP * k ** 0.6 - 0.50 * (1 - t) / 2 * k ** 0.3 + 0.10
    lo = -EYE_DN * k ** 0.7 + 0.05 * t
    return lo, up


def head_y(x, z, inset=0.0):
    q = 1 - (x / HEAD_R[0]) ** 2 - ((z - HEAD_C[2]) / HEAD_R[2]) ** 2
    return HEAD_C[1] + HEAD_R[1] * math.sqrt(max(q, 0.0)) - inset


EAR_C = (8.4, 11.3, 46.7)


def ear_frame(sx):
    """kulak cercevesi: merkez, n (disa-one bakan kepce normali), u (yukari), w (geriye: kenar / helix yonu)"""
    n = V(0.75 * sx, 0.66, 0.0).normalized()
    u = V(0.18 * sx, -0.05, 1.0); u = (u - n * u.dot(n)).normalized()
    w = V(0.66 * sx, -0.75, 0.0); w = (w - n * w.dot(n) - u * w.dot(u)).normalized()
    c = V(EAR_C[0] * sx, EAR_C[1], EAR_C[2])
    return c, n, u, w


def smooth_poly(pts, keep, it=3):
    P = [(tuple(p), i in keep) for i, p in enumerate(pts)]
    for _ in range(it):
        Q = []
        n = len(P)
        for i in range(n):
            (a, ka), (b, kb) = P[i], P[(i + 1) % n]
            if ka:
                Q.append((a, True))
            else:
                Q.append(((0.75 * a[0] + 0.25 * b[0], 0.75 * a[1] + 0.25 * b[1]), False))
            Q.append(((0.25 * a[0] + 0.75 * b[0], 0.25 * a[1] + 0.75 * b[1]), False))
        P = Q
    return [p for p, _ in P]


def mirror_poly(R):
    right = list(R)
    left = [(-x, z) for x, z in reversed(R)]
    return smooth_poly(right + left[1:-1], set(), 2)


# ====================================================================== kuyruk orta cizgileri
def tail_ctrl(i):
    x0 = TAIL_X0[i]; s = x0 / 4.2; up = 1 - abs(s)
    # v6: kalcadan GERIYE uzanan, sonra yukari-disa kivrilan genis yelpaze (Monkey_Flame_Arson yan: ~35 derece geri-yukari;
    # Tailed_Beasts_vs_Madara ust: yana acilan S kavisler). Ic kuyruklar daha yuksek, dis kuyruklar daha yatay / yana.
    a = math.radians(44.0 * s)                       # yelpaze acisi (arka yondan disa)
    fwd = V(math.sin(a), -math.cos(a), 0.0); side = V(math.cos(a), math.sin(a), 0.0)
    prof = [(0, 21.0, 0.0), (9, 24.0, 0.0), (18, 29.0, -0.8), (27, 35.0, -1.2), (35, 41.5, 0.0), (42, 48.0, 2.5), (48, 54.0, 5.5), (52, 59.0, 9.0)]
    out = []
    for k, (d, h, w) in enumerate(prof):
        kk = k / (len(prof) - 1)
        hh = h + (5.0 * up - 2.5 * abs(s)) * kk ** 1.5
        out.append(V(x0, -12.0, 0.0) + fwd * d + side * (w * (1 if s >= 0 else -1)) + V(0, 0, hh))
    return out


class Curve:
    def __init__(self, ctrl):
        self.P = G.catmull(ctrl, 24)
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


def tail_radius(k):
    """k = s / L: kok 4.8 (govdeye gomulu), orta 4.2, uca dogru 1.0'a incelir"""
    if k < 0.15:
        return 6.8 - 0.8 * k / 0.15
    u = (k - 0.15) / 0.85
    return max(0.45, 6.0 * (1 - 0.8 * u ** 1.6))


# ====================================================================== iskelet (dinlenme, on +Y, sag +X)
def rig_def():
    B = [("root", V(0, 0, 0), V(0, 4, 0), None),
         ("hips", V(0, -6, 17), V(0, -5, 25), "root"),
         ("spine", V(0, -5, 25), V(0, -2.5, 33), "hips"),
         ("chest", V(0, -2.5, 33), V(0, -1, 41), "spine"),
         ("neck", V(0, 0, 41), V(0, 8, 44.5), "chest"),
         ("head", V(0, 8, 44.5), V(0, 8, 52), "neck"),
         ("jaw", V(0, 11, 40.6), V(0, 20.5, 37.2), "head"),
         ("mouth", V(0, 20.5, 39.3), V(0, 24.5, 39.3), "head"),          # agiz cikisi: lav mermisi / bijudama
         ("head_top", V(0, 14, 51.7), V(0, 14, 53.7), "head"),           # binici (Roshi alin ustu)
         ("belly", V(0, 4, 25), V(0, 11, 25), "hips")]
    for s, sx in (("R", 1), ("L", -1)):
        def X(v):
            return V(v.x * sx, v.y, v.z)
        B += [("ear." + s, X(V(7.0, 12.0, 44.0)), X(V(8.6, 11.0, 50.5)), "head")]
        sh = V(20.0, -1.0, 41.0); el = V(27.0, -4.0, 26.0); wr = V(25.0, 8.0, 10.0); kn = V(24.5, 13.0, 4.2)
        B += [("clavicle." + s, X(V(3.0, -1.0, 42.0)), X(sh), "chest"),
              ("upper_arm." + s, X(sh), X(el), "clavicle." + s),
              ("forearm." + s, X(el), X(wr), "upper_arm." + s),
              ("hand." + s, X(wr), X(kn), "forearm." + s)]
        for i, ox in enumerate((-2.9, -0.95, 0.95, 2.9)):
            base = kn + V(ox, -0.15 * abs(ox), 0.2)
            j1 = base + V(0, 2.4, -1.5)
            j2 = j1 + V(0, 0.7, -1.7)
            B += [("finger%d_1.%s" % (i + 1, s), X(base), X(j1), "hand." + s),
                  ("finger%d_2.%s" % (i + 1, s), X(j1), X(j2), "finger%d_1.%s" % (i + 1, s))]
        B += [("thumb_1." + s, X(V(22.6, 10.0, 7.6)), X(V(21.2, 12.6, 5.6)), "hand." + s),
              ("thumb_2." + s, X(V(21.2, 12.6, 5.6)), X(V(20.8, 14.2, 4.0)), "thumb_1." + s)]
        B += [("thigh." + s, X(V(9.0, -6.0, 17.0)), X(V(13.0, 1.0, 9.0)), "hips"),
              ("shin." + s, X(V(13.0, 1.0, 9.0)), X(V(12.0, -5.0, 3.2)), "thigh." + s),
              ("foot." + s, X(V(12.0, -5.0, 3.2)), X(V(12.0, 3.0, 1.2)), "shin." + s),
              ("toe." + s, X(V(12.0, 3.0, 1.2)), X(V(12.0, 7.0, 0.6)), "foot." + s)]
    for i, t in enumerate(TAILS):
        c = Curve(tail_ctrl(i))
        prev = "hips"
        for k in range(N_TAIL):
            nm = "tail_%s_%02d" % (t, k + 1)
            B.append((nm, c.at(c.L * k / N_TAIL), c.at(c.L * (k + 1) / N_TAIL), prev)); prev = nm
    return B


# ====================================================================== yuksek parcalar (govde birlesimi icin)
def tuft(name, base, tip, r0, col=None, ring=10):
    col = col or HCOL[0]
    """sivri tuy tutami: tabandan uca incelen hafif kivrik koni"""
    d = tip - base
    mid = base + d * 0.55 + V(0, 0, -0.08 * d.length)
    return G.tube(name, [base - d.normalized() * 0.6, base, mid, tip], [(r0, r0 * 0.8), (r0, r0 * 0.8), (r0 * 0.55, r0 * 0.45), (0.05, 0.05)],
                  ring=ring, sub=3, col=col, cap0=0.8, cap1=0.2)


HCOL = [None]


def build_high(bdef, col):
    HCOL[0] = col
    bone = {b[0]: b for b in bdef}
    H = lambda n: bone[n][1]
    T = lambda n: bone[n][2]
    parts = []
    rnd = random.Random(4)

    def add(o, bones, fall=3.0):
        parts.append((o, bones, fall))
        return o
    # govde: kambur goril (gobek one, ust sirtta trapez kamburu)
    tz = [11.5, 16.5, 22.5, 28.5, 34.5, 39.5, 44.0, 47.5, 49.6]
    tyc = [-7.0, -6.2, -4.2, -2.4, -1.8, -2.4, -3.6, -5.2, -6.0]
    trx = [9.5, 13.0, 15.0, 16.5, 17.6, 17.8, 14.5, 9.0, 3.5]
    tryy = [8.0, 11.0, 12.6, 13.0, 12.6, 11.2, 9.4, 6.2, 2.5]
    add(G.tube("hp_torso", [V(0, y, z) for y, z in zip(tyc, tz)], list(zip(trx, tryy)), ring=48, sub=5, col=col, cap0=0.9, cap1=0.6),
        ["hips", "spine", "chest"], 5.0)
    add(G.ellipsoid("hp_bellyball", V(0, 1.5, 25.0), (13.0, 10.0, 10.5), col=col, seg=40), ["belly", "hips", "spine"], 4.0)
    add(G.ellipsoid("hp_pecs", V(0, 3.0, 35.0), (14.5, 8.0, 5.5), col=col, seg=40), ["chest"], 3.0)
    # kalca / kic
    add(G.ellipsoid("hp_butt", V(0, -10.0, 17.0), (12.0, 8.5, 7.5), col=col, seg=36), ["hips"], 3.0)
    # bas
    hc = V(*HEAD_C)
    add(G.ellipsoid("hp_head", hc, HEAD_R, col=col, seg=48), ["head"], 3.0)
    add(G.ellipsoid("hp_crown", hc + V(0, -1.5, 2.5), (6.4, 6.4, 4.8), col=col, seg=36), ["head"], 3.0)
    # v6 goril agzi: genis-yuksek agiz bolgesi (prognati), uzun ust dudak, iri cene; burun kas ortasindan inen kopru + yassi genis uc
    add(G.ellipsoid("hp_muzzle", V(*MUZZLE_C), MUZZLE_R, col=col, seg=40), ["head"], 3.0)
    add(G.ellipsoid("hp_lip", V(0, 20.3, 40.7), (5.7, 2.2, 1.8), col=col, seg=36), ["head"], 3.0)
    add(G.tube("hp_nose", [V(0, 20.5, 45.8), V(0, 21.2, 44.6), V(0, 21.9, 43.5), V(0, 22.3, 42.9)],
               [(1.0, 0.8), (1.4, 0.9), (2.1, 1.0), (2.5, 0.9)], ref=V(1, 0, 0), ring=24, sub=4, col=col, cap0=0.6, cap1=0.5), ["head"], 3.0)
    for sx in (1, -1):
        add(G.ellipsoid("hp_ala%d" % sx, V(1.9 * sx, 21.4, 42.75), (1.15, 0.95, 0.85), col=col, seg=24), ["head"], 3.0)
    add(G.tube("hp_brow", [V(*p) for p in BROW], [(1.6, 1.5), (2.2, 1.75), (1.8, 1.5), (2.2, 1.75), (1.6, 1.5)], ref=V(0, 1, 0),
               ring=20, sub=4, col=col, cap0=0.8, cap1=0.8), ["head"], 3.0)
    for sx in (1, -1):
        add(G.ellipsoid("hp_cheek%d" % sx, V(5.0 * sx, 17.0, 42.4), (2.8, 2.7, 2.6), col=col, seg=28), ["head"], 3.0)
        add(G.ellipsoid("hp_jowl%d" % sx, V(5.6 * sx, 15.8, 38.3), (2.8, 3.4, 2.6), col=col, seg=28), ["jaw", "head"], 3.0)
    add(G.ellipsoid("hp_jaw", V(0, 17.6, 37.2), (6.4, 4.8, 2.6), col=col, seg=36), ["jaw"], 3.0)
    add(G.ellipsoid("hp_chin", V(0, 20.2, 36.6), (4.2, 2.2, 1.9), col=col, seg=28), ["jaw"], 3.0)
    # v6 kulaklar: gercek maymun kulagi - kepce disk + arka/ust kivrik kenar (helix) + ic sirt (antihelix) + ust sivri uc
    for s, sx in (("R", 1), ("L", -1)):
        c, n_, u_, w_ = ear_frame(sx)
        rot = Matrix((n_.cross(u_), n_, u_)).transposed().to_quaternion()
        add(G.ellipsoid("hp_eardisc" + s, c, (1.9, 0.45, 2.9), col=col, seg=32, rot=rot), ["ear." + s], 1.0)
        rim = [c + w_ * (1.75 * math.cos(math.radians(a))) + u_ * (2.75 * math.sin(math.radians(a))) + n_ * 0.35 for a in range(-80, 171, 25)]
        add(G.tube("hp_earrim" + s, rim, [(0.55, 0.55)] * len(rim), ref=n_, ring=12, sub=3, col=col, cap0=0.6, cap1=0.6), ["ear." + s], 1.0)
        ah = [c + w_ * (0.8 * math.cos(math.radians(a))) + u_ * (1.3 * math.sin(math.radians(a)) + 0.2) + n_ * 0.4 for a in range(-60, 121, 30)]
        add(G.tube("hp_earah" + s, ah, [(0.32, 0.32)] * len(ah), ref=n_, ring=10, sub=3, col=col, cap0=0.6, cap1=0.6), ["ear." + s], 1.0)
        tip = [c + u_ * 2.0 + w_ * 0.5, c + u_ * 3.1 + w_ * 0.9, c + u_ * 4.0 + w_ * 1.2]
        add(G.tube("hp_eartip" + s, tip, [(0.42, 1.2), (0.38, 0.7), (0.12, 0.12)], ref=n_, ring=12, sub=3, col=col, cap0=0.6, cap1=0.3), ["ear." + s], 1.0)
        add(G.ellipsoid("hp_earstalk" + s, c - w_ * 1.4 - n_ * 0.6 - u_ * 0.6, (1.1, 1.3, 1.7), col=col, seg=20), ["ear." + s, "head"], 1.0)
    # sakal (ceneden asagi sarkan sivri tutamlar) + favoriler + bas arkasi yelesi
    for i in range(11):
        xx = -5.6 + 11.2 * i / 10
        b0 = V(xx, 19.6 - 0.25 * abs(xx), 35.9 + 0.1 * abs(xx))
        tp = V(xx * 1.15 + rnd.uniform(-0.4, 0.4), 20.4 - 0.2 * abs(xx), 30.6 + 0.35 * abs(xx) + rnd.uniform(-0.6, 0.6))
        add(tuft("hp_beard%d" % i, b0, tp, 1.3), ["jaw"], 2.0)
    for sx in (1, -1):
        for j, (b0, tp) in enumerate([((6.0, 15.6, 40.2), (8.6, 13.2, 36.8)), ((6.4, 14.3, 42.4), (9.4, 11.4, 40.4)),
                                      ((6.3, 13.0, 44.6), (9.2, 9.6, 43.6)), ((5.6, 16.8, 38.0), (7.4, 15.2, 34.6))]):
            add(tuft("hp_side%d_%d" % (sx, j), V(b0[0] * sx, b0[1], b0[2]), V(tp[0] * sx, tp[1], tp[2]), 1.35),
                ["jaw"] if j == 3 else ["head"], 2.0)
    for j in range(6):
        a = -0.9 + 1.8 * j / 5
        b0 = hc + V(5.0 * math.sin(a), -4.0, 3.0 + 1.0 * math.cos(a))
        tp = b0 + V(2.5 * math.sin(a), -5.0, -2.0)
        add(tuft("hp_mane%d" % j, b0, tp, 1.5), ["head"], 2.0)
    # omuz / kollar / eller
    for s, sx in (("R", 1), ("L", -1)):
        add(G.ellipsoid("hp_delt" + s, V(19.5 * sx, -1.5, 42.0), (8.0, 8.6, 8.0), col=col, seg=36), ["clavicle." + s, "upper_arm." + s], 4.0)
        add(G.ellipsoid("hp_trap" + s, V(9.5 * sx, -5.0, 46.8), (9.6, 7.4, 5.8), col=col, seg=32), ["chest", "clavicle." + s], 4.0)
        a, b_ = H("upper_arm." + s), T("upper_arm." + s); d = (b_ - a).normalized()
        add(G.tube("hp_uarm" + s, [a - d * 1.0, a + d * 5.0, a + d * 11.0, b_ + d * 0.8], [(6.6, 6.6), (6.4, 6.2), (5.6, 5.4), (5.0, 5.0)],
                   ref=V(0, 1, 0), ring=28, col=col), ["upper_arm." + s], 3.0)
        a, b_ = H("forearm." + s), T("forearm." + s); d = (b_ - a).normalized()
        add(G.tube("hp_farm" + s, [a - d * 0.8, a + d * 4.0, a + d * 10.0, b_ + d * 0.4], [(5.4, 5.4), (6.6, 6.2), (5.8, 5.4), (4.4, 4.0)],
                   ref=V(0, 1, 0), ring=28, col=col), ["forearm." + s], 3.0)
        a, b_ = H("hand." + s), T("hand." + s); d = (b_ - a).normalized()
        add(G.tube("hp_hand" + s, [a - d * 0.5, a + d * 3.0, b_ + d * 0.5], [(4.2, 3.6), (4.6, 3.0), (4.4, 2.6)], ref=V(1, 0, 0), ring=24, col=col,
                   cap1=0.6), ["hand." + s], 2.0)
        for i in range(1, 5):
            n1 = "finger%d_1.%s" % (i, s); n2 = "finger%d_2.%s" % (i, s)
            a, m_, b_ = H(n1), T(n1), T(n2)
            d = (b_ - a).normalized()
            r0 = 1.25 if i in (2, 3) else 1.1
            add(G.tube("hp_" + n1, [a - (m_ - a).normalized() * 0.8, a, m_, b_ + d * 0.2], [(r0, r0 * 0.9), (r0, r0 * 0.9), (r0 * 0.95, r0 * 0.85), (r0 * 0.75, r0 * 0.7)],
                       ref=V(1, 0, 0), ring=14, sub=3, col=col, cap1=0.7), [n1, n2], 1.0)
        a, m_, b_ = H("thumb_1." + s), T("thumb_1." + s), T("thumb_2." + s)
        add(G.tube("hp_thumb" + s, [a, m_, b_], [(1.3, 1.1), (1.1, 1.0), (0.85, 0.8)], ref=V(1, 0, 0), ring=14, sub=3, col=col, cap0=0.6, cap1=0.7),
            ["thumb_1." + s, "thumb_2." + s], 1.0)
        # tuy tutamlari: omuz, dirsek, on kol arkasi, bilek yakasi
        for j in range(4):
            b0 = V((21.5 + 1.5 * j) * sx, -5.5 - 0.6 * j, 46.5 - 2.6 * j)
            add(tuft("hp_shf%s%d" % (s, j), b0, b0 + V(4.0 * sx, -4.5, -5.0), 1.6), ["clavicle." + s, "upper_arm." + s], 2.0)
        el = H("forearm." + s)
        for j in range(3):
            b0 = el + V((0.5 + 0.6 * j) * sx, -4.0, 1.5 - 2.0 * j)
            add(tuft("hp_elb%s%d" % (s, j), b0, b0 + V(2.0 * sx, -4.6, -3.2), 1.6), ["upper_arm." + s, "forearm." + s], 2.0)
        a, b_ = H("forearm." + s), T("forearm." + s); d = (b_ - a).normalized()
        for j in range(3):
            b0 = a + d * (5 + 4 * j) + V(4.6 * sx, -1.5, 0)
            add(tuft("hp_fat%s%d" % (s, j), b0, b0 + V(3.2 * sx, -1.5, -2.6), 1.3), ["forearm." + s], 2.0)
        wr = T("forearm." + s)
        for j in range(7):
            a_ = 2 * math.pi * j / 7
            off = V(math.cos(a_) * 4.4, math.sin(a_) * 3.6, 1.0)
            b0 = wr + off
            add(tuft("hp_cuf%s%d" % (s, j), b0, b0 + off.normalized() * 0.6 + V(0, 1.2, -2.4), 1.0), ["forearm." + s, "hand." + s], 1.5)
        # bacak: kisa kalin, buyuk ayak
        a, b_ = H("thigh." + s), T("thigh." + s); d = (b_ - a).normalized()
        add(G.tube("hp_thigh" + s, [a - d * 1.5, a + d * 4.0, b_ + d * 0.5], [(7.0, 7.0), (6.4, 6.0), (4.8, 4.6)], ref=V(1, 0, 0), ring=28, col=col),
            ["thigh." + s], 3.0)
        a, b_ = H("shin." + s), T("shin." + s); d = (b_ - a).normalized()
        add(G.tube("hp_shin" + s, [a - d * 0.8, a + d * 3.0, b_ + d * 0.3], [(4.6, 4.4), (4.4, 4.2), (3.4, 3.3)], ref=V(1, 0, 0), ring=24, col=col),
            ["shin." + s], 2.0)
        fx = H("foot." + s).x
        add(G.tube("hp_foot" + s, [V(fx, -8.0, 1.8), V(fx, -4.5, 2.4), V(fx, 0.0, 2.2), V(fx, 3.6, 1.5)], [(3.4, 1.9), (4.0, 2.2), (4.3, 1.9), (4.2, 1.3)],
                   ref=V(1, 0, 0), ring=24, col=col, cap0=0.9, cap1=0.4), ["foot." + s], 2.0)
        for i, ox in enumerate((-2.9, -1.0, 1.0, 2.9)):
            bx = fx + ox * sx
            add(G.tube("hp_toe%d%s" % (i, s), [V(bx, 2.6, 1.4), V(bx, 4.6, 1.3), V(bx + ox * 0.08 * sx, 6.4, 0.95), V(bx + ox * 0.1 * sx, 7.4, 0.75)],
                       [(1.2, 1.05), (1.15, 1.0), (0.95, 0.85), (0.7, 0.6)], ref=V(1, 0, 0), ring=12, sub=3, col=col, cap1=0.7), ["toe." + s], 1.0)
        add(G.tube("hp_btoe" + s, [V((fx - 3.6 * sx), -1.0, 1.6), V((fx - 4.8 * sx), 1.4, 1.2), V((fx - 5.2 * sx), 2.8, 0.9)], [(1.3, 1.1), (1.1, 1.0), (0.8, 0.7)],
                   ref=V(1, 0, 0), ring=12, sub=3, col=col, cap1=0.7), ["foot." + s], 1.0)
        for j in range(3):
            b0 = H("thigh." + s) + V((6.0 + 0.5 * j) * sx, -2.0 - 1.5 * j, -2.0 - 2.5 * j)
            add(tuft("hp_thf%s%d" % (s, j), b0, b0 + V(2.6 * sx, -2.0, -4.6), 1.4), ["thigh." + s], 2.0)
        an = H("foot." + s)
        for j in range(5):
            a_ = 2 * math.pi * (j + 0.5) / 5
            off = V(math.cos(a_) * 4.0, math.sin(a_) * 3.6, 1.6)
            b0 = an + off
            add(tuft("hp_akl%s%d" % (s, j), b0, b0 + off.normalized() * 0.8 + V(0, 0, -2.2), 1.0), ["shin." + s, "foot." + s], 1.5)
    # v6 kambur: ensenin arkasinda bas tepesine kadar yukselen buyuk trapez / sirt kamburu (Monkey_Flame_Arson yan, "kambur goril")
    HUMP_C, HUMP_R = V(0, -7.5, 46.0), (13.5, 9.5, 7.6)
    add(G.ellipsoid("hp_hump", HUMP_C, HUMP_R, col=col, seg=40), ["chest"], 4.0)
    # sirt / kambur tuyleri (kambur yuzeyinden)
    for j in range(7):
        a_ = -1.0 + 2.0 * j / 6
        xx, zz = 9.5 * a_, HUMP_C.z + 1.5 - 3.5 * abs(a_)
        q = 1 - (xx / HUMP_R[0]) ** 2 - ((zz - HUMP_C.z) / HUMP_R[2]) ** 2
        b0 = V(xx, HUMP_C.y - HUMP_R[1] * math.sqrt(max(q, 0.0)) + 1.6, zz)
        add(tuft("hp_back%d" % j, b0, b0 + V(2.0 * a_, -4.5, -4.0), 1.8), ["chest"], 2.0)
    for j in range(5):
        a_ = -1.0 + 2.0 * j / 4
        b0 = V(13.5 * a_, -12.0, 33.0 - 2.0 * abs(a_))
        add(tuft("hp_backl%d" % j, b0, b0 + V(2.0 * a_, -4.0, -4.0), 1.6), ["spine"], 2.0)
    # kuyruk kokleri (govdeye kaynasan baslangic; asil kuyruk ayri ag)
    for i, t in enumerate(TAILS):
        c = Curve(tail_ctrl(i))
        # v6: kok tupu kuyruk aginin ICINDE kalir (0.93x, %12'de biter): eklemde top gibi siskinlik / asiri pozda aralik yok
        pts = [c.at(c.L * k / 6 * 0.12) for k in range(7)]
        add(G.tube("hp_troot" + t, pts, [(tail_radius(k / 6 * 0.12) * 0.93,) * 2 for k in range(7)], ref=V(1, 0, 0), ring=24, sub=2, col=col,
                   cap0=0.8, cap1=None), ["hips", "tail_%s_01" % t], 2.0)
    return parts


# ====================================================================== govde: birlesim -> voksel -> agiz / goz oyugu -> sadelestir -> UV
def mouth_cutter(bvh, col):
    pts, rads = [], []
    n = 15
    for i in range(n):
        x = -MOUTH_W - 0.4 + (2 * MOUTH_W + 0.8) * i / (n - 1)
        z = mouth_zc(x)
        hit = bvh.ray_cast(V(x, 60, z), V(0, -1, 0), 80)
        y = hit[0].y if hit[0] else 20.0
        pts.append(V(x, y - 0.9, z))
        rads.append((max(0.22, mouth_hz(x)), 2.4))
    return G.tube("cut_mouth", pts, rads, ref=V(0, 0, 1), ring=24, sub=3, col=col, cap0=0.9, cap1=0.9)


def make_body(parts, hcol, gcol):
    bm = bmesh.new()
    for o, _, _ in parts:
        bm.from_mesh(o.data)
    uni = G.obj_from_bm("sg_union", bm, (), hcol)
    mr = uni.modifiers.new("rm", 'REMESH'); mr.mode = 'VOXEL'; mr.voxel_size = 0.22; mr.adaptivity = 0.0
    ms = uni.modifiers.new("sm", 'SMOOTH'); ms.factor = 0.5; ms.iterations = 4
    G.apply_mods(uni)
    print('SG remesh tris', len(uni.data.polygons))
    bvh_pre = BVHTree.FromObject(uni, bpy.context.evaluated_depsgraph_get())
    pc = bpy.data.objects.new('_precut', uni.data.copy()); hcol.objects.link(pc)
    cut = mouth_cutter(bvh_pre, hcol)
    bmc = bmesh.new(); bmc.from_mesh(cut.data)
    for sx in (1, -1):
        h = bvh_pre.ray_cast(V(EYE_X * sx, 60, EYE_Z), V(0, -1, 0), 80)
        p, n = h[0], h[1].normalized()
        X = V(sx, 0, 0); X = (X - n * X.dot(n)).normalized()
        Up = (V(0, 0, 1) - n * n.z).normalized()
        Zt = X.cross(n).normalized()
        rot = Matrix((X, n, Zt)).transposed().to_quaternion()
        e = G.ellipsoid("cut_eye", p + n * 0.25 - Up * 0.05, (1.35, 0.7, 0.72), col=hcol, seg=32, rot=rot)
        bmc.from_mesh(e.data); bpy.data.objects.remove(e)
    bmc.to_mesh(cut.data); bmc.free()
    mc = cut.modifiers.new('rm', 'REMESH'); mc.mode = 'VOXEL'; mc.voxel_size = 0.1
    G.apply_mods(cut)
    md = uni.modifiers.new("b", 'BOOLEAN'); md.object = cut; md.operation = 'DIFFERENCE'; md.solver = 'EXACT'
    G.apply_mods(uni)
    bpy.data.objects.remove(cut)
    bmn = bmesh.new(); bmn.from_mesh(uni.data)
    bmesh.ops.recalc_face_normals(bmn, faces=bmn.faces); bmn.to_mesh(uni.data); bmn.free()
    nt = sum(len(p.vertices) - 2 for p in uni.data.polygons)
    print("SG union tris", nt)
    body = bpy.data.objects.new("SonGoku_body", uni.data.copy()); gcol.objects.link(body)
    md = body.modifiers.new("dec", 'DECIMATE'); md.ratio = 54000.0 / nt; md.use_symmetry = True; md.symmetry_axis = 'X'
    body.modifiers.new("tri", 'TRIANGULATE')
    G.apply_mods(body)
    # v6: decimate sonrasi bozuk / cift yuzleri temizle (UV katlanmasi = sol kulakta kirmizi tuy lekeleri)
    bmd = bmesh.new(); bmd.from_mesh(body.data)
    bmesh.ops.remove_doubles(bmd, verts=bmd.verts, dist=1e-4)
    bmesh.ops.dissolve_degenerate(bmd, edges=bmd.edges, dist=1e-4)
    bmesh.ops.triangulate(bmd, faces=bmd.faces)
    bmd.to_mesh(body.data); bmd.free(); body.data.validate()
    for p in body.data.polygons:
        p.use_smooth = True
    bpy.data.objects.remove(uni)
    bpy.context.view_layer.objects.active = body
    for o in bpy.context.view_layer.objects:
        o.select_set(o == body)
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(45), island_margin=0.002)   # v6: 66 -> 45 derece: ust uste binen UV 978 -> ~48 yuz
    bpy.ops.object.mode_set(mode='OBJECT')
    print("SG body tris", len(body.data.polygons))
    return body, bvh_pre


def bake_geo(body):
    import numpy as np
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 1
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    w.light_settings.distance = 3.0
    out = {}
    hidden = []
    for o in bpy.data.objects:
        if o != body and not o.hide_render:
            o.hide_render = True; hidden.append(o)
    m = bpy.data.materials.new("M_bakegeo"); m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; L = nt.links
    for n in list(N):
        if n.type != 'OUTPUT_MATERIAL':
            N.remove(n)
    geo = N.new("ShaderNodeNewGeometry"); em = N.new("ShaderNodeEmission")
    L.new(em.outputs[0], N["Material Output"].inputs[0])
    tim = N.new("ShaderNodeTexImage")
    body.data.materials.clear(); body.data.materials.append(m)
    for o in bpy.context.view_layer.objects:
        o.select_set(o == body)
    bpy.context.view_layer.objects.active = body
    for key, sock in (("pos", "Position"), ("nrm", "Normal")):
        img = bpy.data.images.new("sg_" + key, TEX, TEX, alpha=True, float_buffer=True)
        img.colorspace_settings.name = 'Non-Color'
        img.pixels.foreach_set(np.full(TEX * TEX * 4, -9999.0, dtype=np.float32))
        tim.image = img; N.active = tim
        for l in list(em.inputs[0].links):
            L.remove(l)
        L.new(geo.outputs[sock], em.inputs[0])
        bpy.ops.object.bake(type='EMIT', margin=6, margin_type='EXTEND')
        a = np.empty(TEX * TEX * 4, dtype=np.float32); img.pixels.foreach_get(a)
        out[key] = a.reshape(TEX, TEX, 4)[..., :3].copy()
        print("SG bake", key)
    img = bpy.data.images.new("sg_ao", TEX, TEX, alpha=False, float_buffer=True)
    img.colorspace_settings.name = 'Non-Color'
    tim.image = img; N.active = tim
    sc.cycles.samples = 24
    bpy.ops.object.bake(type='AO', margin=6)
    a = np.empty(TEX * TEX * 4, dtype=np.float32); img.pixels.foreach_get(a)
    out["ao"] = a.reshape(TEX, TEX, 4)[..., 0].copy()
    print("SG bake ao")
    for o in hidden:
        o.hide_render = False
    return out


# ---------------------------------------------------------------------- numpy boyama yardimcilari
def vnoise(P, scale, seed=0):
    import numpy as np
    Q = P * scale + seed * 17.13
    i0 = np.floor(Q); f = Q - i0
    f = f * f * (3 - 2 * f)

    def h(ix, iy, iz):
        v = np.sin(ix * 127.1 + iy * 311.7 + iz * 74.7 + seed * 3.1) * 43758.5453
        return v - np.floor(v)
    out = 0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                w = (f[:, 0] if dx else 1 - f[:, 0]) * (f[:, 1] if dy else 1 - f[:, 1]) * (f[:, 2] if dz else 1 - f[:, 2])
                out = out + w * h(i0[:, 0] + dx, i0[:, 1] + dy, i0[:, 2] + dz)
    return out


def worley(P, cell, seed=0):
    """3B Voronoi: (en yakin uzaklik F1, ikinci F2) - lav kabugu catlaklari icin"""
    import numpy as np
    Q = P / cell
    i0 = np.floor(Q).astype(np.int64)
    F1 = np.full(len(P), 9.0); F2 = np.full(len(P), 9.0)
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for dz in (-1, 0, 1):
                c = i0 + np.array([dx, dy, dz])
                hsh = np.sin(c[:, 0] * 127.1 + c[:, 1] * 311.7 + c[:, 2] * 74.7 + seed * 5.3)
                jx = (np.sin(hsh * 43758.5) * 0.5 + 0.5); jy = (np.sin(hsh * 24634.6) * 0.5 + 0.5); jz = (np.sin(hsh * 15731.7) * 0.5 + 0.5)
                fp = c + np.stack([jx, jy, jz], 1) * 0.85 + 0.075
                d = np.linalg.norm(Q - fp, axis=1)
                F2 = np.where(d < F1, F1, np.minimum(F2, d))
                F1 = np.minimum(F1, d)
    return F1 * cell, F2 * cell


def poly_dist(px, py, poly, wfun):
    import numpy as np
    n = len(poly)
    seg = np.array(poly, dtype=np.float64)
    lens = np.hypot(np.diff(seg[:, 0]), np.diff(seg[:, 1]))
    cum = np.concatenate([[0], np.cumsum(lens)]); tot = max(cum[-1], 1e-6)
    best = np.full(px.shape, 1e9); bw = np.zeros(px.shape)
    for i in range(n - 1):
        ax, ay = seg[i]; bx, by = seg[i + 1]
        dx, dy = bx - ax, by - ay
        l2 = max(dx * dx + dy * dy, 1e-12)
        t = np.clip(((px - ax) * dx + (py - ay) * dy) / l2, 0, 1)
        d = np.hypot(px - (ax + t * dx), py - (ay + t * dy))
        better = d < best
        best = np.where(better, d, best)
        tt = (cum[i] + t * lens[i]) / tot
        bw = np.where(better, tt, bw)
    return best, wfun(bw)


def in_poly(x, y, poly):
    import numpy as np
    inside = np.zeros(x.shape, dtype=bool)
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]; x2, y2 = poly[(i + 1) % n]
        cond = ((y1 > y) != (y2 > y))
        xi = (x2 - x1) * (y - y1) / ((y2 - y1) if y2 != y1 else 1e-9) + x1
        inside ^= cond & (x < xi)
    return inside


def tri(t):
    import numpy as np
    return np.abs((t % 1.0) - 0.5) * 2.0


class Painter:
    def __init__(self, pos, nrm, valid):
        import numpy as np
        self.np = np
        self.idx = np.nonzero(valid.ravel())[0]
        self.P = pos.reshape(-1, 3)[self.idx].astype(np.float64)
        self.N = nrm.reshape(-1, 3)[self.idx].astype(np.float64)
        nn = np.linalg.norm(self.N, axis=1, keepdims=True); self.N /= np.maximum(nn, 1e-6)
        self.cs = 3.0
        c = np.floor(self.P / self.cs).astype(np.int64)
        self.cmin = c.min(0)
        c -= self.cmin
        self.dim = c.max(0) + 1
        key = c[:, 0] + c[:, 1] * self.dim[0] + c[:, 2] * self.dim[0] * self.dim[1]
        self.order = np.argsort(key, kind='stable')
        self.skey = key[self.order]
        self.mark = np.zeros(len(self.P))

    def near(self, p, R):
        np = self.np
        lo = np.floor((np.array(p) - R) / self.cs).astype(np.int64) - self.cmin
        hi = np.floor((np.array(p) + R) / self.cs).astype(np.int64) - self.cmin
        lo = np.maximum(lo, 0); hi = np.minimum(hi, self.dim - 1)
        out = []
        for z in range(lo[2], hi[2] + 1):
            for y in range(lo[1], hi[1] + 1):
                k0 = lo[0] + y * self.dim[0] + z * self.dim[0] * self.dim[1]
                k1 = hi[0] + y * self.dim[0] + z * self.dim[0] * self.dim[1]
                a = np.searchsorted(self.skey, k0, 'left'); b = np.searchsorted(self.skey, k1, 'right')
                if b > a:
                    out.append(self.order[a:b])
        return np.concatenate(out) if out else np.zeros(0, dtype=np.int64)


def seg_param(P, a, b):
    import numpy as np
    a = np.array(a); b = np.array(b); ab = b - a
    t = (P - a) @ ab / (ab @ ab)
    q = a + np.clip(t, 0, 1)[:, None] * ab
    return t, np.linalg.norm(P - q, axis=1)


def axis_angle(P, a, b):
    """kemik ekseni etrafinda aci (0..1)"""
    import numpy as np
    a = np.array(a); d = np.array(b) - a; d /= np.linalg.norm(d)
    r = np.array([0.0, 0.0, 1.0]) if abs(d[2]) < 0.9 else np.array([1.0, 0.0, 0.0])
    e1 = r - d * (r @ d); e1 /= np.linalg.norm(e1); e2 = np.cross(d, e1)
    q = P - a
    return (np.arctan2(q @ e2, q @ e1) / (2 * math.pi)) % 1.0


def paint_body(geo, bdef, bvh_pre):
    import numpy as np
    pos, nrm, ao = geo["pos"], geo["nrm"], geo["ao"]
    valid = pos[..., 0] > -9000
    pt = Painter(pos, nrm, valid)
    P, Nn = pt.P, pt.N
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    xa = np.abs(x)
    rnd = random.Random(11)
    bone = {b[0]: b for b in bdef}
    hc = np.array(HEAD_C)
    dh = (P - hc) / np.array([HEAD_R[0] + 2.2, HEAD_R[1] + 5.0, HEAD_R[2] + 3.0])
    head_zone = (np.sum(dh * dh, 1) < 1.0) & (z > 35.0)
    hidx = np.nonzero(head_zone)[0]
    hx, hz_ = x[hidx], z[hidx]

    def sdist(pl, ids, px, py):
        d_, _ = poly_dist(px, py, pl + [pl[0]], lambda t: t)
        out = np.full(len(P), -9.0)
        out[ids] = np.where(in_poly(px, py, pl), d_, -d_)
        return out
    # --- yuz (acik yesil): on izdusum + yan kenarda favori disleri (tuy)
    fpoly = mirror_poly(FACE_R)
    fsd = sdist(fpoly, hidx, hx, hz_)
    # v6: yanak siniri temiz - sert testere disleri yerine seyrek, yumusak tuy uclari (favori), normal esigi gevsek (yamali kirmizi yok)
    soft = np.clip(np.sin(z * 0.95 + 0.6), 0, 1) ** 3
    tooth = 0.45 * soft * np.clip((xa - 4.2) / 1.2, 0, 1) + 0.25 * np.clip(np.sin(x * 1.3), 0, 1) ** 3 * np.clip((38.6 - z) / 1.0, 0, 1)
    socket = ((xa - EYE_X) / 2.3) ** 2 + ((z - EYE_Z) / 1.15) ** 2 < 1.0
    face = head_zone & (y > HEAD_C[1] + 1.5) & ((Nn[:, 1] > -0.30) | socket) & (fsd - tooth > 0)
    # agiz oyugu ici
    mouth = np.zeros(len(P), dtype=bool)
    win = (xa < MOUTH_W + 0.8) & (np.abs(z - (MOUTH_Z0 + MOUTH_LIFT * (x / MOUTH_W) ** 2)) < 1.6) & (y > 12)
    for i in np.nonzero(win)[0]:
        h = bvh_pre.ray_cast(Vector((x[i], 60.0, z[i])), Vector((0, -1, 0)), 80)
        if h[0] is not None and y[i] < h[0].y - 0.35:
            mouth[i] = True
    # --- kulak (v6: kepce + helix kenari + ic cukur koyu ton + cizgi)
    ear = np.zeros(len(P), dtype=bool); earin = np.zeros(len(P)); earline = np.zeros(len(P))
    qh = np.sum(((P - hc) / np.array(HEAD_R)) ** 2, 1)
    for s, sx in (("R", 1), ("L", -1)):
        c_, n_, u_, w_ = [np.array(q) for q in ear_frame(sx)]
        q = P - c_
        lw, ln_, lu = q @ w_, q @ n_, q @ u_
        disc = (lw / 2.9) ** 2 + (lu / 3.7) ** 2
        tipz = (lu > 1.8) & (lu < 4.8) & (np.abs(lw - 0.3 * (lu - 1.8)) < 1.5)
        e = ((disc < 1.0) | tipz) & (ln_ > -2.0) & (ln_ < 2.0) & (qh > 1.0) & (x * sx > 6.0)
        ear |= e
        cr = (lw / 1.45) ** 2 + ((lu + 0.1) / 2.35) ** 2
        front = (Nn @ n_) > 0.25
        earin = np.maximum(earin, (e & front & (cr < 1.0)) * 1.0)
        # helix ic kenari: yalniz arka-ust yarida ince cizgi (tam halka 'kulaklik' gibi okunuyordu)
        earline = np.maximum(earline, (e & front & (np.abs(cr - 1.0) < 0.10) & (lw > -0.4)) * 1.0)
    # --- gogus / karin levhasi
    arm_d = np.full(len(P), 99.0)
    for s in ("R", "L"):
        for bn in ("upper_arm." + s, "forearm." + s, "hand." + s, "thigh." + s, "shin." + s):
            _, d = seg_param(P, bone[bn][1], bone[bn][2])
            arm_d = np.minimum(arm_d, d)
    bpoly = mirror_poly(BELLY_R)
    bz = (z > 12) & (z < 40)
    bidx = np.nonzero(bz)[0]
    bsd = sdist(bpoly, bidx, x[bidx], z[bidx])
    btooth = 1.3 * tri(np.arctan2(z - 26.0, x) * 3.2)
    belly = bz & (Nn[:, 1] > 0.05) & (y > -1.0) & (arm_d > 6.0) & ~head_zone & (bsd - btooth > 0)
    # --- eller / ayaklar (bilek / ayak bilegi tuy yakasi disli)
    hand = np.zeros(len(P), dtype=bool); foot = np.zeros(len(P), dtype=bool)
    for s in ("R", "L"):
        el, wr = bone["forearm." + s][1], bone["forearm." + s][2]
        kn = bone["hand." + s][2]
        t, d = seg_param(P, wr, kn)
        near_h = d < 6.5
        for i in range(1, 5):
            _, d2 = seg_param(P, bone["finger%d_1.%s" % (i, s)][1], bone["finger%d_2.%s" % (i, s)][2])
            near_h |= d2 < 2.2
        _, d3 = seg_param(P, bone["thumb_1." + s][1], bone["thumb_2." + s][2])
        near_h |= d3 < 2.2
        ang = axis_angle(P, el, wr)
        dd = np.array(wr) - np.array(el); dd /= np.linalg.norm(dd)
        proj = (P - np.array(wr)) @ dd
        hand |= near_h & (proj > 0.6 - 1.4 * tri(ang * 7))
        an, toe = bone["foot." + s][1], bone["toe." + s][2]
        _, df = seg_param(P, an, toe)
        fang = axis_angle(P, bone["shin." + s][1], an)
        foot |= (df < 6.5) & (z < 3.4 - 1.3 * tri(fang * 6) + 0.6 * np.clip((y - np.array(an)[1]) / 6.0, 0, 1))
    skin = face | ear | belly | hand | foot
    # --- yuz cizgileri (koyu yesil): kas alti, burun koprusu kirisiklari, goz alti, burun-agiz cizgisi, dudak
    fl = np.zeros(len(P))
    fzone = face & (Nn[:, 1] > -0.1)

    def fstroke(pl, w, zone, ids=hidx, px=hx, py=hz_):
        dist, hw = poly_dist(px, py, pl, lambda t: w * np.sin(np.pi * np.clip(t, 0, 1)) ** 0.5 + 0.015)
        out = np.zeros(len(P))
        out[ids] = zone[ids] * np.clip((hw - dist) / 0.05 + 0.5, 0, 1)
        return out
    for sx in (1, -1):
        fl = np.maximum(fl, fstroke([(sx * 0.5, 45.35), (sx * 1.8, 45.75), (sx * 3.2, 46.25), (sx * 4.7, 46.95)], 0.22, fzone))     # kas alti
        fl = np.maximum(fl, fstroke([(sx * 2.2, 44.6), (sx * 3.2, 44.25), (sx * 4.3, 44.5)], 0.07, fzone))                       # goz alti
        fl = np.maximum(fl, fstroke([(sx * 2.0, 44.0), (sx * 3.0, 43.5), (sx * 4.2, 43.7)], 0.05, fzone))
        fl = np.maximum(fl, fstroke([(sx * 2.9, 42.9), (sx * 4.0, 41.9), (sx * 5.0, 40.6), (sx * 5.6, 39.4)], 0.09, fzone))     # burun-agiz
        fl = np.maximum(fl, fstroke([(sx * 4.9, 41.6), (sx * 5.6, 42.8), (sx * 5.9, 44.4)], 0.07, fzone))                        # elmacik
    for k in range(3):
        zz = 45.5 - 0.45 * k
        fl = np.maximum(fl, fstroke([(-0.9 + 0.1 * k, zz - 0.05), (0, zz + 0.08), (0.9 - 0.1 * k, zz - 0.05)], 0.06, fzone))     # burun koprusu
    nostril = np.zeros(len(P))
    # v6: goril burun delikleri - genis yassi burnun ALTINDA, one-asagi bakan iri virgul delikler (domuz diski gibi one bakmaz)
    for sx in (1, -1):
        rx = (x - sx * 1.25); rz = (z - 42.35)
        ca, sa = math.cos(0.35), math.sin(0.35) * sx
        d = ((rx * ca + rz * sa) / 0.85) ** 2 + ((-rx * sa + rz * ca) / 0.42) ** 2
        nostril = np.maximum(nostril, ((d < 1.0) & (y > 20.6) & (Nn[:, 2] < 0.15) & (Nn[:, 1] > -0.1)) * 1.0)
    # gogus / karin kas cizgileri
    bl = np.zeros(len(P))
    bzone = belly & (Nn[:, 1] > 0.15)
    for sx in (1, -1):
        bl = np.maximum(bl, fstroke([(sx * 0.6, 32.0), (sx * 4.0, 31.0), (sx * 7.5, 31.6), (sx * 10.0, 33.4)], 0.13, bzone, bidx, x[bidx], z[bidx]))
        for k, zz in enumerate((27.0, 22.5)):
            bl = np.maximum(bl, fstroke([(sx * 0.8, zz), (sx * 3.0, zz + 0.4), (sx * 5.2, zz + 0.1)], 0.09, bzone, bidx, x[bidx], z[bidx]))
        bl = np.maximum(bl, fstroke([(sx * 9.5, 30.0), (sx * 10.5, 25.5), (sx * 9.8, 20.5)], 0.08, bzone, bidx, x[bidx], z[bidx]))
    bl = np.maximum(bl, fstroke([(0, 31.0), (0.1, 25.0), (0, 19.0)], 0.08, bzone, bidx, x[bidx], z[bidx]))
    # el / ayak eklem cizgileri: parmak arasi koyu
    # --- kirmizi tuy: koyu kirmizi uclu tuy fircasi izleri (akis: govdede asagi-disa, kol / bacakta kemik boyunca asagi)
    limbs = []
    for s_ in ("R", "L"):
        for bn, r in (("upper_arm." + s_, 7.5), ("forearm." + s_, 7.0), ("thigh." + s_, 7.5), ("shin." + s_, 5.5)):
            limbs.append((np.array(bone[bn][1]), np.array(bone[bn][2]), r))
    okpt = ~skin & ~mouth

    def flow(p, n, swirl):
        dwn = None
        for a, b, r in limbs:
            ab = b - a; t = max(0.0, min(1.0, float((p - a) @ ab / (ab @ ab))))
            if np.linalg.norm(p - (a + ab * t)) < r:
                dwn = ab / np.linalg.norm(ab); break
        if dwn is None:
            if np.sum(((p - hc) / np.array([9.0, 10.0, 9.0])) ** 2) < 1:
                dwn = np.array([0.0, -0.6, -0.4]) + np.array([np.sign(p[0]) * 0.5, 0, 0])
            else:
                dwn = np.array([0.3 * np.sign(p[0]) * min(1.0, abs(p[0]) / 12.0), -0.25, -1.0])
        d = dwn - n * (dwn @ n)
        nd = np.linalg.norm(d)
        if nd < 1e-4:
            return None
        d /= nd
        c = math.cos(swirl); sn = math.sin(swirl); side = np.cross(n, d)
        return d * c + side * sn

    def snap(p):
        ids = pt.near(p, 2.0)
        if len(ids) == 0:
            return None
        k = ids[np.argmin(np.sum((P[ids] - p) ** 2, 1))]
        if np.sum((P[k] - p) ** 2) > 4.0:
            return None
        return k

    def trace(k0, length, swirl, wave, sgn):
        pts = [P[k0].copy()]; nrm = [Nn[k0].copy()]
        k = k0; step = 0.6; tr = 0.0
        while tr < length:
            n = Nn[k]
            d = flow(P[k], n, swirl + wave * math.sin(tr / length * math.pi * 2.0 + sgn))
            if d is None:
                break
            k2 = snap(P[k] + d * step * sgn)
            if k2 is None or not okpt[k2]:
                break
            k = k2; tr += step
            pts.append(P[k].copy()); nrm.append(Nn[k].copy())
        return pts, nrm

    def band(pts, nrm, W, taper=0.55):
        if len(pts) < 4:
            return
        A = np.array(pts); Nb = np.array(nrm)
        c = A.mean(0); R = np.max(np.linalg.norm(A - c, axis=1)) + W + 1.0
        ids = pt.near(c, R)
        if len(ids) == 0:
            return
        Q = P[ids]; best = np.full(len(ids), 1e9); bt = np.zeros(len(ids)); bn = np.zeros((len(ids), 3))
        n_ = len(A) - 1
        for m in range(n_):
            a = A[m]; b = A[m + 1]; ab = b - a; l2 = max(ab @ ab, 1e-9)
            t = np.clip((Q - a) @ ab / l2, 0, 1)
            dd = np.linalg.norm(Q - (a + t[:, None] * ab), axis=1)
            upd = dd < best
            best = np.where(upd, dd, best); bt = np.where(upd, (m + t) / n_, bt)
            bn[upd] = Nb[m]
        # tuy fircasi: bir ucu kalin (kok), diger ucu sivri
        hw = W * np.clip(bt * 3.0, 0, 1) ** 0.4 * (1 - bt) ** taper + 0.02
        face_ = np.sum(Nn[ids] * bn, 1) > 0.35
        acc = np.clip((hw - best) / 0.05 + 0.5, 0, 1) * face_ * okpt[ids]
        pt.mark[ids] = np.maximum(pt.mark[ids], acc)

    cand = np.nonzero(okpt)[0]
    rng = np.random.default_rng(5); rng.shuffle(cand)
    seeds = []; MIN_D = 6.5
    from mathutils.kdtree import KDTree
    kd = KDTree(4000); nk = 0
    for ci in cand[:90000]:
        p = P[ci]
        if nk:
            co, _, dist = kd.find(Vector(p))
            if dist < MIN_D:
                continue
        kd.insert(Vector(p), nk); nk += 1; kd.balance()
        seeds.append(ci)
        if nk >= 3990:
            break
    print("SG fur strokes", len(seeds))
    for ci in seeds:
        swirl = math.radians(rnd.uniform(-22, 22)); wave = rnd.uniform(0.15, 0.4)
        Lb = rnd.uniform(4.0, 8.0); W = rnd.uniform(0.22, 0.32)
        fw, fn = trace(ci, Lb, swirl, wave, 1.0)
        band(fw, fn, W)
        if rnd.random() < 0.45 and len(fw) > 6:      # yan catal (tuy tutami)
            m = rnd.randint(len(fw) // 4, len(fw) // 2)
            k0 = snap(fw[m])
            if k0 is not None:
                fp, fnn = trace(k0, Lb * 0.5, swirl + math.radians(rnd.uniform(25, 40)) * rnd.choice((-1, 1)), wave * 0.5, 1.0)
                band(fp, fnn, W * 0.75)
    # --- renk birlestirme (sRGB)
    nz = vnoise(P, 0.09, 1) * 0.6 + vnoise(P, 0.31, 2) * 0.4
    grain = vnoise(P, 2.7, 3)
    aov = ao.reshape(-1)[pt.idx]
    t_ao = np.clip((aov - 0.52) / 0.10, 0, 1)
    down = np.clip((-Nn[:, 2] - 0.45) / 0.15, 0, 1)            # alt yuzler koyu ton (boyali 2 ton)
    sh = np.clip(t_ao * (1 - 0.7 * down), 0, 1)[:, None]
    red = np.array(C_RED) * (0.94 + 0.12 * nz)[:, None] * (0.97 + 0.05 * grain)[:, None]
    red = red * sh + np.array(C_RED_D) * (1 - sh)
    top = np.clip((Nn[:, 2] - 0.55) / 0.2, 0, 1) * t_ao * (vnoise(P, 0.25, 9) > 0.45)
    red = red * (1 - 0.6 * top[:, None]) + np.array(C_RED_L) * 0.6 * top[:, None]
    m = np.clip(pt.mark, 0, 1)[:, None]
    red = red * (1 - m * 0.7) + np.array(C_RED_D) * 0.82 * m * 0.7
    sk = np.array(C_SKIN) * (0.95 + 0.08 * nz)[:, None]
    sk = sk * sh + np.array(C_SKIN_D) * (1 - sh)
    sk = np.where((earin > 0.5)[:, None], np.array(C_SKIN_D) * 0.85, sk)
    dirt = np.clip((3.2 - z) / 3.0, 0, 1) * (0.4 + 0.6 * vnoise(P, 0.6, 4))
    col = np.where(skin[:, None], sk, red)
    col = col * (1 - 0.35 * dirt[:, None]) + np.array((0.36, 0.30, 0.24)) * 0.35 * dirt[:, None]
    lines = np.clip(np.maximum(np.maximum(fl, bl), earline * ear), 0, 1)[:, None]
    col = col * (1 - lines) + np.array(C_LINE) * lines
    col = col * (1 - nostril[:, None]) + np.array(C_NOSTRIL) * nostril[:, None]
    col = np.where(mouth[:, None], np.array(C_MOUTH) * 0.85, col)
    img = np.zeros((TEX * TEX, 4), dtype=np.float32); img[:, 3] = 1
    img[:, :3] = np.array(C_RED)
    img[pt.idx, :3] = np.clip(col, 0, 1)
    p = os.path.join(TMP, "tex", "son_goku_body.png")
    save_png(p, img.reshape(TEX, TEX, 4))
    # lav zirhi dokusu (ayni UV): koyu sogumus kabuk hucreleri + aralarda parlayan sari-turuncu lav (Lava_Release_Chakra_Mode, Shakugaikoken)
    F1, F2 = worley(P, 2.6, 3)
    edge = F2 - F1
    seam = np.clip(1 - edge / 0.30, 0, 1)
    flow_n = vnoise(P * np.array([1, 1, 0.35]), 0.35, 12)
    crust = (seam < 0.62) & ~(vnoise(P, 0.22, 13) > 0.80)          # cogunluk koyu kabuk, ince parlak dikisler + seyrek erimis yamalar
    lav = np.array((1.0, 0.62, 0.10)) * (1 - seam[:, None]) + np.array((1.0, 0.92, 0.45)) * seam[:, None]
    lav = np.where((flow_n > 0.62)[:, None], lav * np.array((1.0, 0.75, 0.6)), lav)
    cr = np.array((0.16, 0.09, 0.07)) * (0.85 + 0.3 * vnoise(P, 1.4, 14))[:, None]
    lc = np.where(crust[:, None], cr, lav)
    img2 = np.zeros((TEX * TEX, 4), dtype=np.float32); img2[:, 3] = 1
    img2[:, :3] = np.array((1.0, 0.6, 0.1))
    img2[pt.idx, :3] = np.clip(lc, 0, 1)
    p2 = os.path.join(TMP, "tex", "son_goku_lava_armor.png")
    save_png(p2, img2.reshape(TEX, TEX, 4))
    return p, p2


def save_png(path, arr):
    import numpy as np
    H_, W_ = arr.shape[:2]
    img = bpy.data.images.new(os.path.basename(path), W_, H_, alpha=True)
    img.pixels.foreach_set(arr.astype(np.float32).ravel())
    img.filepath_raw = path; img.file_format = 'PNG'; img.save()
    bpy.data.images.remove(img)


def mat_img(name, path, rough=0.9, emit=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = rough
    b.inputs["Specular IOR Level"].default_value = 0.12
    im = bpy.data.images.load(path, check_existing=True)
    n = nt.nodes.new("ShaderNodeTexImage"); n.image = im
    nt.links.new(n.outputs["Color"], b.inputs["Base Color"])
    if emit > 0:
        nt.links.new(n.outputs["Color"], b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = emit
    return m


# ====================================================================== kuyruklar (UV dogrudan aci / s)
NR_T = 28


def build_tails(gcol):
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("UVMap")
    info = []
    for ti, t in enumerate(TAILS):
        c = Curve(tail_ctrl(ti))
        L = c.L
        s0 = L * 0.03                    # v6: kok govdenin derininde baslar, kok tupunu (hp_troot) tamamen ortur
        ds = 1.0
        ns = int((L - s0) / ds) + 1
        svals = [s0 + (L - s0) * i / (ns - 1) for i in range(ns)]
        rings = []
        v0 = len(bm.verts)
        for s in svals:
            ce = c.at(s); Tg = c.tan(s)
            ref = V(0, 0, 1) if abs(Tg.z) < 0.9 else V(0, -1, 0)
            N1 = (ref - Tg * ref.dot(Tg)).normalized(); B1 = Tg.cross(N1)
            r0 = tail_radius(s / L)
            if s > L - 2.5:
                r0 *= math.sqrt(max(0.0, (L - s) / 2.5)) * 0.85 + 0.15
            ring = []
            for j in range(NR_T):
                a = 2 * math.pi * j / NR_T
                bump = 1 + 0.035 * math.sin(a * 5 + s * 0.6)
                ring.append(bm.verts.new(ce + (N1 * math.cos(a) + B1 * math.sin(a)) * r0 * bump))
            rings.append(ring)
        for i in range(ns - 1):
            for j in range(NR_T):
                j2 = (j + 1) % NR_T
                f = bm.faces.new((rings[i][j], rings[i][j2], rings[i + 1][j2], rings[i + 1][j]))
                u0 = j / NR_T; u1 = (j + 1) / NR_T
                if j2 == 0:
                    u1 = 1.0
                for lp, uv in zip(f.loops, ((u0, svals[i] / L), (u1, svals[i] / L), (u1, svals[i + 1] / L), (u0, svals[i + 1] / L))):
                    lp[uvl].uv = uv
        tip = bm.verts.new(c.at(L) + c.tan(L) * 0.4)
        for j in range(NR_T):
            f = bm.faces.new((rings[-1][j], rings[-1][(j + 1) % NR_T], tip))
            for lp in f.loops:
                lp[uvl].uv = (j / NR_T, 0.999)
        cv = bm.verts.new(c.at(s0) - c.tan(s0) * 2.0)
        for j in range(NR_T):
            f = bm.faces.new((rings[0][(j + 1) % NR_T], rings[0][j], cv))
            for lp in f.loops:
                lp[uvl].uv = (j / NR_T, 0.0)
        info.append((t, c, v0, len(bm.verts), svals, v0 + ns * NR_T, v0 + ns * NR_T + 1))
    bm.normal_update()
    o = G.obj_from_bm("SonGoku_tails", bm, (), gcol)
    for p in o.data.polygons:
        p.use_smooth = True
    tex = paint_tail()
    o.data.materials.append(mat_img("M_son_goku_tail", tex))
    print("SG tails tris", sum(len(p.vertices) - 2 for p in o.data.polygons))
    return o, info


def paint_tail():
    """kuyruk dokusu: kirmizi, sirtta acik / karinda koyu ton, kuyruk boyunca kivrik koyu kirmizi tuy fircasi"""
    import numpy as np
    T_ = 1024
    uu, vv = np.meshgrid((np.arange(T_) + 0.5) / T_, (np.arange(T_) + 0.5) / T_)
    th = uu * 2 * math.pi
    P3 = np.stack([np.cos(th) * 4, np.sin(th) * 4, vv * 55], -1).reshape(-1, 3)
    nz = vnoise(P3, 0.2, 7).reshape(T_, T_)
    up = np.cos(th)                               # N1 (yukari) yonu = aci 0
    col = np.ones((T_, T_, 3)) * np.array(C_RED) * (0.94 + 0.12 * nz)[..., None]
    shade = np.where(up < -0.35, 0.0, 1.0)
    col = col * shade[..., None] + np.array(C_RED_D) * (1 - shade[..., None])
    hi = (up > 0.6) & (nz > 0.5)
    col = np.where(hi[..., None], col * 0.4 + np.array(C_RED_L) * 0.6, col)
    rnd = random.Random(33)
    mk = np.zeros((T_, T_))
    for k in range(70):
        u0 = rnd.random(); v0_ = rnd.uniform(0.05, 0.95); ln = rnd.uniform(0.05, 0.12); w = rnd.uniform(0.006, 0.01)
        wav = rnd.uniform(-0.02, 0.02)
        tt = (vv - v0_) / ln
        cen = u0 + wav * np.sin(tt * 3.0)
        du = np.abs(((uu - cen + 0.5) % 1.0) - 0.5)
        hw = w * np.clip(tt * 3, 0, 1) ** 0.4 * np.clip(1 - tt, 0, 1) ** 0.6
        mk = np.maximum(mk, ((tt >= 0) & (tt <= 1) & (du < hw)) * 1.0)
    col = col * (1 - 0.85 * mk[..., None]) + np.array(C_RED_D) * 0.8 * 0.85 * mk[..., None]
    img = np.ones((T_, T_, 4), dtype=np.float32); img[..., :3] = np.clip(col, 0, 1)
    p = os.path.join(TMP, "tex", "son_goku_tail.png")
    save_png(p, img)
    return p


# ====================================================================== kemik / boynuz parcalari (tek malzeme, atlas doku)
# u sutunlari: 0-0.25 boynuz | 0.25-0.5 dis (halkali) | 0.5-0.75 kuyruk dikeni | 0.75-0.9 duz krem | 0.9-1 oyma cizgi
COLS = {"horn": (0.0, 0.25), "tusk": (0.25, 0.5), "spike": (0.5, 0.75), "plain": (0.75, 0.9), "line": (0.9, 1.0)}


def bone_tex():
    import numpy as np
    T_ = 512
    uu, vv = np.meshgrid((np.arange(T_) + 0.5) / T_, (np.arange(T_) + 0.5) / T_)
    col = np.ones((T_, T_, 3)) * np.array(C_BONE)
    # ton: sutun icinde u'nun ikinci yarisi (cevrenin arka yuzu) golge tonu
    fr = np.zeros_like(uu)
    for k, (a, b) in COLS.items():
        inn = (uu >= a) & (uu < b)
        fr = np.where(inn, (uu - a) / (b - a), fr)
    shade = (np.abs(fr - 0.5) > 0.3)
    col = np.where(shade[..., None], np.array(C_BONE_D), col)
    horn = uu < 0.25
    col = np.where((horn & (vv > 0.80))[..., None], np.array(C_TIP) * (1 - np.clip((0.86 - vv) / 0.06, 0, 1))[..., None] +
                   col * np.clip((0.86 - vv) / 0.06, 0, 1)[..., None], col)
    # boynuz govdesinde ince yatay oyma halkalar (Son_Goku.png)
    col = np.where((horn & (np.abs(((vv * 9) % 1.0) - 0.5) < 0.04) & (vv < 0.75))[..., None], np.array(C_BONE_D) * 0.9, col)
    tusk = (uu >= 0.25) & (uu < 0.5)
    rings = np.zeros_like(vv, dtype=bool)
    for v0 in (0.22, 0.30, 0.38):
        rings |= np.abs(vv - v0) < 0.018
    col = np.where((tusk & rings)[..., None], np.array(C_BONE_D) * 0.75, col)
    col = np.where((tusk & (vv > 0.86))[..., None], np.array(C_TIP), col)
    spike = (uu >= 0.5) & (uu < 0.75)
    col = np.where((spike & (vv > 0.70))[..., None], np.array((0.30, 0.29, 0.31)) * np.where(shade, 0.75, 1.0)[..., None], col)   # plaka ucu koyu gri
    col = np.where((uu >= 0.9)[..., None], np.array(C_BONE_D) * 0.62, col)
    img = np.ones((T_, T_, 4), dtype=np.float32); img[..., :3] = np.clip(col, 0, 1)
    p = os.path.join(TMP, "tex", "son_goku_bone.png")
    save_png(p, img)
    return p


def tube_uv(bm, uvl, pts, rads, ref, col_key, ring=16, sub=3, cap1=True, cap0=True):
    """bm'ye UV'li tup ekler (u = sutun icinde cevre, v = boy 0..1). Donus: (ilk kose, son kose+1)"""
    a_, b_ = COLS[col_key]
    P = G.catmull([p.copy() for p in pts], sub)
    R = G.lerp_list(rads, sub)
    arcs = [0.0]
    for i in range(1, len(P)):
        arcs.append(arcs[-1] + (P[i] - P[i - 1]).length)
    Lt = max(arcs[-1], 1e-6)
    v0 = len(bm.verts)
    rings = []
    for i, c in enumerate(P):
        T = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
        N = ref - ref.dot(T) * T
        if N.length < 1e-4:
            N = V(0, 0, 1) - V(0, 0, 1).dot(T) * T
        N.normalize(); B = T.cross(N)
        rings.append([bm.verts.new(c + N * (R[i][0] * math.cos(2 * math.pi * j / ring)) + B * (R[i][1] * math.sin(2 * math.pi * j / ring)))
                      for j in range(ring)])
    for i in range(len(P) - 1):
        for j in range(ring):
            j2 = (j + 1) % ring
            f = bm.faces.new((rings[i][j], rings[i][j2], rings[i + 1][j2], rings[i + 1][j]))
            u0 = a_ + (b_ - a_) * (j / ring) * 0.98 + 0.002
            u1 = a_ + (b_ - a_) * ((j + 1) / ring) * 0.98 + 0.002
            for lp, uv in zip(f.loops, ((u0, arcs[i] / Lt), (u1, arcs[i] / Lt), (u1, arcs[i + 1] / Lt), (u0, arcs[i + 1] / Lt))):
                lp[uvl].uv = uv
    for end, on in ((0, cap0), (len(P) - 1, cap1)):
        if not on:
            continue
        T = (P[1] - P[0]).normalized() if end == 0 else (P[-1] - P[-2]).normalized()
        cen = bm.verts.new(P[end] + T * (min(R[end]) * (0.6 if end else -0.6)))
        rg = rings[end]
        for j in range(ring):
            j2 = (j + 1) % ring
            f = bm.faces.new((rg[j2], rg[j], cen) if end == 0 else (rg[j], rg[j2], cen))
            for lp in f.loops:
                lp[uvl].uv = ((a_ + b_) / 2, 0.0 if end == 0 else 0.999)
    return v0, len(bm.verts)


def box_uv(bm, uvl, c, ax, ay, az, col_key="plain"):
    a_, b_ = COLS[col_key]
    v0 = len(bm.verts)
    vs = []
    for sz in (-1, 1):
        for sy in (-1, 1):
            for sx in (-1, 1):
                vs.append(bm.verts.new(c + ax * sx + ay * sy + az * sz))
    for f in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)):
        fc = bm.faces.new([vs[i] for i in f])
        for k, lp in enumerate(fc.loops):
            lp[uvl].uv = (a_ + (b_ - a_) * (0.2 + 0.6 * (k in (1, 2))), 0.1 + 0.6 * (k in (2, 3)))
    return v0, len(bm.verts)


def surf(bvh, p, d=None, off=0.0):
    """p'yi govde yuzeyine oturt (d yonunden isin), off kadar disari"""
    d = d if d is not None else (p - V(HEAD_C[0], HEAD_C[1] - 2, HEAD_C[2])).normalized()
    h = bvh.ray_cast(p + d * 20.0, -d, 40.0)
    if h[0] is None:
        return p
    return h[0] + h[1].normalized() * off


def build_bone_parts(gcol, bvh_pre, tails_info):
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap")
    spec = []
    # --- alin tac bandi (yuzeye oturan) + iki sarmal dugum + boynuzlar
    band = []
    for k in range(13):
        u = -1 + 2 * k / 12
        xx = 6.7 * u
        zz = 48.75 + 0.55 * abs(u) ** 2 - 0.45 * (1 - abs(u)) ** 3
        p0 = V(xx, HEAD_C[1], zz)
        band.append(surf(bvh_pre, p0, (V(xx * 0.9, 7.0, (zz - HEAD_C[2]) * 0.6)).normalized(), 0.35))
    spec.append(tube_uv(bm, uvl, band, [(0.95, 0.55)] * len(band), V(0, 0, 1), "plain", ring=14, sub=2) + ("head",))
    for sx in (1, -1):
        cc = surf(bvh_pre, V(1.25 * sx, HEAD_C[1], 48.55), V(0.15 * sx, 1, 0.1).normalized(), 0.75)
        sp = []
        for k in range(30):
            a = k / 29 * 1.75 * 2 * math.pi
            r = 1.15 * (0.12 + 0.88 * (1 - k / 29))
            sp.append(cc + V(sx * r * math.cos(a), 0.0, r * math.sin(a)) + V(0, 0.18 * (1 - k / 29), 0))
        spec.append(tube_uv(bm, uvl, sp, [(0.26, 0.26)] * len(sp), V(0, 1, 0), "line", ring=8, sub=1) + ("head",))
        disk = [cc - V(0, 0.6, 0), cc + V(0, 0.05, 0)]
        spec.append(tube_uv(bm, uvl, disk, [(1.35, 1.35), (1.2, 1.2)], V(1, 0, 0), "plain", ring=20, sub=1) + ("head",))
        # boynuz: sakaktan disa, sonra yukari, uc hafif ice-geri
        e = band[0] if sx < 0 else band[-1]
        hp = [e - V(0.6 * sx, 0, 0.2)] + [e + (q * 0.7) for q in (V(1.6 * sx, -0.3, 0.9), V(4.4 * sx, -0.8, 2.6), V(6.4 * sx, -1.6, 5.6),
              V(6.6 * sx, -2.6, 9.2), V(5.6 * sx, -3.4, 11.8), V(4.4 * sx, -3.8, 13.0))]
        spec.append(tube_uv(bm, uvl, hp, [(1.35, 1.25), (1.6, 1.4), (1.5, 1.35), (1.25, 1.1), (0.9, 0.8), (0.5, 0.45), (0.1, 0.1)],
                            V(0, 1, 0), "horn", ring=16, sub=4) + ("head",))
    # --- ust cene uzun disleri (halkali, ucu koyu)
    for sx in (1, -1):
        base = surf(bvh_pre, V(4.5 * sx, 19.0, 40.0), V(0.2 * sx, 1, 0.1).normalized(), -0.5)
        tp = [base, base + V(0.3 * sx, 1.4, -2.2), base + V(0.2 * sx, 1.9, -4.6), base + V(-0.2 * sx, 1.6, -6.4), base + V(-0.6 * sx, 1.0, -7.4)]
        spec.append(tube_uv(bm, uvl, tp, [(0.95, 0.9), (0.95, 0.88), (0.8, 0.75), (0.5, 0.48), (0.08, 0.08)], V(0, 1, 0), "tusk", ring=14, sub=3)
                    + ("head",))
    # --- v6 duzensiz iri disler (Son_Goku.png acik agiz): ust ve alt sirada farkli boy / en, yer yer sivri kopek disi,
    #     yer yer kutlu azi; uclar hafif egik. Tup (yuvarlak kesit, kut / sivri uc), kare blok yok.
    trnd = random.Random(77)

    def tooth(root, down, ln, wd, dp, sharp, lean, bone_):
        tip_r = 0.08 if sharp else 0.45
        pts = [root - down * 0.5, root + down * (ln * 0.45), root + down * ln + V(lean, 0, 0)]
        return tube_uv(bm, uvl, pts, [(wd, dp), (wd * (0.8 if sharp else 0.97), dp * 0.9), (wd * tip_r + 0.05, dp * tip_r + 0.05)], V(1, 0, 0), "plain",
                       ring=12, sub=2) + (bone_,)
    # ust sira: orta iki genis kesici, yanlarda sivri / kut karisik (koseler ust uzun disler)
    UP = [(-3.5, 0.95, 0.55, 1), (-2.55, 1.15, 0.50, 0), (-1.65, 1.30, 0.55, 0), (-0.55, 1.45, 0.62, 0), (0.55, 1.40, 0.60, 0),
          (1.6, 1.25, 0.52, 0), (2.5, 1.05, 0.50, 1), (3.45, 1.0, 0.52, 0)]
    for xc, ln, wd, sh in UP:
        ln *= trnd.uniform(0.9, 1.12); wd *= trnd.uniform(0.92, 1.08)
        z0 = mouth_zc(xc) + 0.45
        h = bvh_pre.ray_cast(V(xc, 60, z0), V(0, -1, 0), 80)
        yf = (h[0].y if h[0] else 22.0) - 0.9
        spec.append(tooth(V(xc, yf, z0), V(0, 0.08, -1).normalized(), ln, wd, 0.5, sh, trnd.uniform(-0.12, 0.12), "head"))
    # alt sira: iki iri alt kopek disi (yukari sivri) + arada kut azi / kesiciler
    LO = [(-4.3, 1.9, 0.62, 1), (-3.2, 0.9, 0.55, 0), (-2.2, 1.05, 0.5, 0), (-1.1, 0.85, 0.5, 0), (0.0, 1.0, 0.52, 0), (1.1, 0.8, 0.5, 0),
          (2.2, 1.1, 0.52, 0), (3.2, 0.95, 0.55, 0), (4.3, 2.0, 0.62, 1)]
    for xc, ln, wd, sh in LO:
        ln *= trnd.uniform(0.9, 1.12)
        z0 = mouth_zc(xc) - 0.75
        h = bvh_pre.ray_cast(V(xc, 60, z0), V(0, -1, 0), 80)
        yl = (h[0].y if h[0] else 21.0) - 1.0
        spec.append(tooth(V(xc, yl, z0), V(0, 0.05, 1).normalized(), ln, wd, 0.5, sh, trnd.uniform(-0.12, 0.12), "jaw"))
    # --- kuyruk dikenleri: sirt (yukari-dis) kenarda, uca egik krem plakalar, ucu koyu
    for (t, c, _, _, _, _, _), ti in zip(tails_info, range(4)):
        L = c.L
        sgn = TAIL_X0[ti] / 4.2
        for k in range(8):
            s = L * (0.20 + 0.10 * k)
            ce = c.at(s); Tg = c.tan(s)
            ref = V(0, 0, 1) if abs(Tg.z) < 0.9 else V(0, -1, 0)
            N1 = (ref - Tg * ref.dot(Tg)).normalized(); B1 = Tg.cross(N1)
            dors = (N1 * 0.85 - B1 * 0.5 * sgn).normalized() if abs(sgn) > 0.1 else N1
            dors = (N1 * 0.8 + V(sgn * 0.6, -0.3, 0)).normalized()
            dors = (dors - Tg * dors.dot(Tg)).normalized()
            r = tail_radius(s / L)
            # v6: genis yassi krem plaka (yassilmis boynuz, stegozor sirti gibi kuyrugun dikey duzleminde): yandan genis paralelkenar
            # (Son_Goku.png / Monkey_Flame_Arson), eni kuyruk boyunca ~ kuyruk eni, ucu kut ve koyu gri, uca dogru ~40 derece yatik
            ln = 0.75 * r + 2.2
            wd = 0.5 * r + 0.7
            b0 = ce + dors * (r * 0.70)
            d = (dors * 0.66 + Tg * 0.75).normalized()
            pts = [b0, b0 + d * ln * 0.5, b0 + d * ln + dors * 0.35]
            k_bone = min(N_TAIL - 1, int(s / L * N_TAIL))
            spec.append(tube_uv(bm, uvl, pts, [(wd, 0.55), (wd * 0.95, 0.45), (wd * 0.85, 0.25)], Tg, "spike", ring=16, sub=3)
                        + ("tail_%s_%02d" % (t, k_bone + 1),))
    bm.normal_update()
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = G.obj_from_bm("SonGoku_bone", bm, [mat_img("M_son_goku_bone", bone_tex(), rough=0.7)], gcol)
    for p in o.data.polygons:
        p.use_smooth = True
    print("SG bone tris", sum(len(p.vertices) - 2 for p in o.data.polygons))
    return o, [(a, b, bn) for a, b, bn in spec]


# ====================================================================== gozler + agiz ici
def eye_tex():
    """goz dokusu: soluk sari goz aki, turuncu iris (ic sari -> dis koyu turuncu), kucuk siyah bebek, kalin siyah ust kapak"""
    import numpy as np
    T_ = 512
    S = EYE_UV
    vv, uu = np.meshgrid(((np.arange(T_) + 0.5) / T_ - 0.5) * S, ((np.arange(T_) + 0.5) / T_ - 0.5) * S, indexing='ij')
    lo = np.zeros_like(uu); hi = np.zeros_like(uu)
    flat_u = uu.ravel()
    l_, h_ = zip(*[eye_lids(u) for u in flat_u])
    lo = np.array(l_).reshape(uu.shape); hi = np.array(h_).reshape(uu.shape)
    d_up = hi - vv; d_lo = vv - lo
    sclera = np.array([0.98, 0.92, 0.70])
    c0 = np.array([1.0, 0.78, 0.22]); c1 = np.array([0.93, 0.42, 0.08])
    ic_u, ic_v, ir = IRIS
    du, dv = (uu - ic_u) / ir, (vv - ic_v) / ir
    r = np.hypot(du, dv)
    tt = np.clip(r, 0, 1)[..., None]
    col = np.where((r < 1.0)[..., None], c0 * (1 - tt) + c1 * tt, sclera)
    sh = np.clip(1 - d_up / 0.25, 0, 1)[..., None] * 0.45
    col = col * (1 - sh)
    col = np.where((r < 0.26)[..., None], np.array([0.03, 0.02, 0.02]), col)
    col = np.where((np.abs(r - 0.98) < 0.05)[..., None], np.array([0.35, 0.12, 0.04]), col)
    hl = np.hypot(du + 0.35, dv - 0.35) < 0.14
    col = np.where(hl[..., None], np.array([1.0, 0.97, 0.85]), col)
    lid = (d_up < 0.10) | (d_lo < 0.05) | (np.abs(uu / EYE_W) > 0.97)
    col = np.where(lid[..., None], np.array([0.02, 0.02, 0.02]), col)
    img = np.ones((T_, T_, 4), dtype=np.float32); img[..., :3] = col
    p = os.path.join(TMP, "tex", "son_goku_eye.png")
    save_png(p, img)
    return p


def build_face_parts(gcol, body):
    bvh = BVHTree.FromObject(body, bpy.context.evaluated_depsgraph_get())
    out = []
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap")
    NU, NS = 28, 10
    for sx in (1, -1):
        h = bvh.ray_cast(V(EYE_X * sx, 60, EYE_Z), V(0, -1, 0), 80)
        p = h[0]
        acc = V(0, 0, 0)
        for dx, dz in ((0, 0), (0.6, 0), (-0.6, 0), (0, 0.35), (0, -0.35)):
            hh = bvh.ray_cast(V(EYE_X * sx + dx, 60, EYE_Z + dz), V(0, -1, 0), 80)
            if hh[0] is not None:
                acc += hh[1]
        n = acc.normalized()
        Up = (V(0, 0, 1) - n * n.z).normalized()
        Xo = (V(sx, 0, 0) - n * n.x * sx).normalized()
        Xo = (Xo - Up * Xo.dot(Up)).normalized()
        grid = []
        for i in range(NU + 1):
            u = -EYE_W + 2 * EYE_W * i / NU
            lo, hi = eye_lids(u)
            col_ = []
            for j in range(NS + 1):
                v = lo + (hi - lo) * j / NS
                q0 = p + Xo * u + Up * v
                hh = bvh.ray_cast(q0 + n * 2.0, -n, 4.0)
                q = (hh[0] + hh[1].normalized() * 0.05) if hh[0] is not None else q0 + n * 0.05
                col_.append((bm.verts.new(q), (0.5 + u / EYE_UV, 0.5 + v / EYE_UV)))
            grid.append(col_)
        for i in range(NU):
            for j in range(NS):
                quad = (grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1])
                try:
                    f = bm.faces.new([e[0] for e in quad])
                except ValueError:
                    continue
                for lp, e in zip(f.loops, quad):
                    lp[uvl].uv = e[1]
                f.normal_update()
                if f.normal.dot(n) < 0:
                    f.normal_flip()
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    for f in bm.faces:
        f.smooth = True
    eyes = G.obj_from_bm("SonGoku_eyes", bm, [G.mat_tex("M_son_goku_eye", eye_tex(), rough=0.4, glow=0.35)], gcol)
    out.append((eyes, "head"))
    mi = G.ellipsoid("SonGoku_mouth", V(0, 15.8, MOUTH_Z0 - 0.3), (MOUTH_W + 0.2, 5.0, 2.6), mat=G.mat_flat("M_son_goku_mouth", C_MOUTH, 1.0), col=gcol, seg=32)
    for p in mi.data.polygons:
        p.use_smooth = True
    out.append((mi, "MOUTH_SPLIT"))
    return out


# ====================================================================== deri
def seg_dist(p, a, b):
    ab = b - a
    t = max(0.0, min(1.0, (p - a).dot(ab) / max(ab.length_squared, 1e-9)))
    return (p - (a + ab * t)).length


def jaw_frac(p):
    if abs(p.x) > MOUTH_W + 2.6 or p.y < 11.0 or p.z < 30.5:
        return 0.0
    zc = mouth_zc(max(-MOUTH_W, min(MOUTH_W, p.x)))
    t = min(1.0, max(0.0, (zc - p.z + 0.15) / 0.6))
    side = min(1.0, max(0.0, (MOUTH_W + 2.6 - abs(p.x)) / 2.0))
    fy = min(1.0, max(0.0, (p.y - 11.0) / 3.0))
    return t * side * fy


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
            if d - dmin > 2.5:
                continue
            wp = math.exp(-(d - dmin) / 0.7)
            if len(bones) == 1:
                sub = {bones[0]: 1.0}
            else:
                bd = [(seg_dist(p, bone[b][1], bone[b][2]), b) for b in bones]
                bmn = min(x for x, _ in bd)
                sub = {b: math.exp(-(x - bmn) / fall) for x, b in bd}
                s_ = sum(sub.values()); sub = {k: w / s_ for k, w in sub.items()}
            for b, w in sub.items():
                acc[b] = acc.get(b, 0.0) + wp * w
        hw = acc.get("head", 0.0)
        j = jaw_frac(p)
        if hw > 0 and j > 0:
            acc["jaw"] = acc.get("jaw", 0.0) + hw * j; acc["head"] = hw * (1 - j)
        top = sorted(acc.items(), key=lambda x: -x[1])[:4]
        s_ = sum(w for _, w in top)
        for b, w in top:
            if w / s_ > 0.01:
                vg[b].add([v.index], w / s_, 'REPLACE')
    md = body.modifiers.new("Armature", 'ARMATURE'); md.object = arm
    body.parent = arm


def skin_tails(o, arm, info):
    gs = {}
    gh = o.vertex_groups.new(name="hips")
    for (t, c, v0, v1, svals, tip, cv) in info:
        L = c.L; seg = L / N_TAIL
        for k in range(N_TAIL):
            gs[(t, k)] = o.vertex_groups.new(name="tail_%s_%02d" % (t, k + 1))
        for i in range(v0, v1):
            if i == tip:
                s = L
            elif i == cv:
                s = svals[0]
            else:
                s = svals[(i - v0) // NR_T]
            f = s / seg - 0.5
            k0 = int(math.floor(f)); tt = f - k0
            ws = {}
            for k, w in ((k0, 1 - tt), (k0 + 1, tt)):
                k = max(0, min(N_TAIL - 1, k))
                ws[k] = ws.get(k, 0) + w
            hipw = max(0.0, min(1.0, (svals[0] + 6.0 - s) / 6.0)) * 0.75
            for k, w in ws.items():
                if w * (1 - hipw) > 0.01:
                    gs[(t, k)].add([i], w * (1 - hipw), 'REPLACE')
            if hipw > 0.01:
                gh.add([i], hipw, 'REPLACE')
    md = o.modifiers.new("Armature", 'ARMATURE'); md.object = arm
    o.parent = arm


def skin_rigid(o, arm, spec):
    if spec == "MOUTH_SPLIT":
        gh = o.vertex_groups.new(name="head"); gj = o.vertex_groups.new(name="jaw")
        for v in o.data.vertices:
            t = min(1.0, max(0.0, (MOUTH_Z0 + 0.4 - v.co.z) / 0.8))
            if t < 1:
                gh.add([v.index], 1 - t, 'REPLACE')
            if t > 0:
                gj.add([v.index], t, 'REPLACE')
    elif isinstance(spec, list):
        for n0, n1, bn in spec:
            g = o.vertex_groups.get(bn) or o.vertex_groups.new(name=bn)
            g.add(list(range(n0, n1)), 1.0, 'REPLACE')
    else:
        g = o.vertex_groups.new(name=spec)
        g.add([v.index for v in o.data.vertices], 1.0, 'REPLACE')
    md = o.modifiers.new("Armature", 'ARMATURE'); md.object = arm
    o.parent = arm


def build_armor(body, gcol, tex):
    """Yoton no Yoroi: govdenin skinli kopyasi, lav dokulu. Sekil anahtari 'armor_on': 0 = govde icinde (gizli), 1 = govdeyi saran lav tabakasi.
    'armor_drip': lav asagi sarkar (alt yuzlerde damla sisleri). Oyun gorunurlugu + agirligi surer."""
    import numpy as np
    o = bpy.data.objects.new("SonGoku_lava_armor", body.data.copy()); gcol.objects.link(o)
    o.parent = body.parent
    for g in body.vertex_groups:
        pass
    md = o.modifiers.new("dec", 'DECIMATE'); md.ratio = 0.45
    G.apply_mods(o)
    o.data.materials.clear(); o.data.materials.append(mat_img("M_son_goku_lava_armor", tex, rough=0.5, emit=1.6))
    md = o.modifiers.new("Armature", 'ARMATURE'); md.object = body.parent
    o.shape_key_add(name="Basis")
    kon = o.shape_key_add(name="armor_on")
    kdr = o.shape_key_add(name="armor_drip")
    me = o.data
    me.calc_normals_split() if hasattr(me, "calc_normals_split") else None
    co = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    nr = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("normal", nr); nr = nr.reshape(-1, 3)
    lump = vnoise(co, 0.5, 21)
    base = co - nr * 0.6
    on = co + nr * (0.35 + 0.35 * lump)[:, None]
    drip = on.copy()
    dz = np.clip(-nr[:, 2], 0, 1) * (vnoise(co, 0.9, 22) > 0.55) * 1.6
    drip[:, 2] -= dz
    o.data.shape_keys.key_blocks["Basis"].data.foreach_set("co", base.ravel())
    for v in me.vertices:
        pass
    me.vertices.foreach_set("co", base.ravel())
    kon.data.foreach_set("co", on.ravel()); kdr.data.foreach_set("co", drip.ravel())
    for p in me.polygons:
        p.use_smooth = True
    print("SG armor tris", sum(len(p.vertices) - 2 for p in me.polygons))
    return o


# ====================================================================== animasyon
class Rig(G.Rig if HAVE_BPY else object):
    def tail_of(self, M, b):
        return M[b] @ V(0, self.len[b], 0)

    def key(self, R, Tr, frame, S=None):
        M = G.Rig.key(self, R, Tr, frame)
        if S:
            for b, sv in S.items():
                pb = self.arm.pose.bones[b]
                pb.scale = sv
                pb.keyframe_insert("scale", frame=frame)
        return M


def qx(d):
    return G.qx(d)


def qy(d):
    return G.qy(d)


def qz(d):
    return G.qz(d)


def ss(t):
    return G.ss(t)


def curve(keys, f):
    if not keys:
        return 0.0
    if f <= keys[0][0]:
        return keys[0][1]
    if f >= keys[-1][0]:
        return keys[-1][1]
    for i in range(len(keys) - 1):
        f0, v0 = keys[i]; f1, v1 = keys[i + 1]
        if f0 <= f <= f1:
            t = (f - f0) / max(1e-9, f1 - f0)
            vm = keys[i - 1][1] if i > 0 else v0
            vp = keys[i + 2][1] if i + 2 < len(keys) else v1
            m0 = (v1 - vm) * 0.5; m1 = (vp - v0) * 0.5
            if (v1 - v0) * m0 < 0:
                m0 = 0.0
            if (v1 - v0) * m1 < 0:
                m1 = 0.0
            t2 = t * t; t3 = t2 * t
            return (2 * t3 - 3 * t2 + 1) * v0 + (t3 - 2 * t2 + t) * m0 + (-2 * t3 + 3 * t2) * v1 + (t3 - t2) * m1
    return keys[-1][1]


REST_HAND = {}
REST_FOOT = {}


def pose_from(rig, o, t_sec):
    """o: parametre sozlugu -> (R, Tr, S). Ayaklar ve eller dunya hedefli IK (verilmezse dinlenme yerinde sabit = kaymaz)."""
    R, Tr, S = {}, {}, {}
    g = lambda k, d=0.0: o.get(k, d)
    R["hips"] = qz(g("yaw")) @ qx(-g("lean")) @ qy(g("roll"))
    R["spine"] = qx(-g("lean2") * 0.5 + g("breathe") * 0.4) @ qz(g("twist") * 0.5) @ qy(g("roll2") * 0.5)
    R["chest"] = qx(-g("lean2") * 0.5 + g("breathe") * 0.6) @ qz(g("twist") * 0.5) @ qy(g("roll2") * 0.5)
    R["neck"] = qx(g("head") * 0.35) @ qz(g("head_yaw") * 0.4)
    R["head"] = qx(g("head") * 0.65) @ qz(g("head_yaw") * 0.6) @ qy(g("head_roll"))
    R["jaw"] = qx(-g("jaw", 0.0) * JAW_GAIN)
    Tr["hips"] = V(g("hx"), g("hy"), g("hz"))
    bl = 1.0 + 0.10 * g("belly")
    S["belly"] = V(bl, bl, bl)
    for s, sx in (("R", 1), ("L", -1)):
        R["clavicle." + s] = qy(-sx * g("shrug_" + s, g("shrug"))) @ qz(sx * g("clav_fwd_" + s, 0.0))
        R["ear." + s] = qx(g("ears_back")) @ qy(sx * g("ear_flick_" + s))
        c = g("curl_" + s, g("curl", 0.0))
        for i in range(1, 5):
            R["finger%d_1.%s" % (i, s)] = qx(-c * 0.7) @ qz(sx * (i - 2.5) * g("spread", 0.0))
            R["finger%d_2.%s" % (i, s)] = qx(-c)
        R["thumb_1." + s] = qz(-sx * c * 0.3)
        R["thumb_2." + s] = qx(-c * 0.5)
        R["toe." + s] = qx(g("toe_" + s))
    ty, tp, tw, tf = g("tail_yaw"), g("tail_pitch"), g("tail_wave", 3.0), g("tail_freq", 0.25)
    # v6: dinlenme kuyruklari artik geriye-yatay; asagi egme (negatif) yere gommesin diye yumusatilir
    if tp < 0:
        tp *= 0.35
    # kok kemigi (tail_*_01) az doner: govde-kuyruk eklemi acilmasin; donusun gerisi 2-5. kemiklere
    YW = [0.4, 2.0, 2.0, 2.0, 0.6, 0.6, 0.6, 0.6, 0.6, 0.6]
    PW = [0.4, 1.775, 1.775, 1.775, 1.775, 0.7, 0.7, 0.7, 0.7, 0.7]
    for i, t in enumerate(TAILS):
        sg = TAIL_X0[i] / 4.2
        sp = g("tail_spread") * sg
        for k in range(N_TAIL):
            ph = 2 * math.pi * (tf * t_sec) - k * 0.55 + i * 1.7
            R["tail_%s_%02d" % (t, k + 1)] = qz((ty + sp) / N_TAIL * YW[k] + tw * math.sin(ph) * (0.35 + k / N_TAIL) * (0.3 if k == 0 else 1.0)) @ \
                qx(-tp / N_TAIL * PW[k] - g("tail_curl") * (k / N_TAIL) + 0.5 * tw * math.cos(ph * 0.8) * (k / N_TAIL))
    for s, sx in (("R", 1), ("L", -1)):
        ft = V(g("fx_" + s), g("fy_" + s), g("fz_" + s)) + REST_FOOT[s]
        rig.ik2(R, Tr, "thigh." + s, "shin." + s, ft, V(sx * 0.5, 1, 0.1))
        rig.orient(R, Tr, "foot." + s, qz(g("fyaw_" + s)) @ qx(g("fpitch_" + s)))
    for s, sx in (("R", 1), ("L", -1)):
        ht = V(g("hdx_" + s), g("hdy_" + s), g("hdz_" + s)) + REST_HAND[s]
        pole = V(sx * 1.0, -0.8 + g("pole_y_" + s), 0.1 + g("pole_z_" + s))
        rig.ik2(R, Tr, "upper_arm." + s, "forearm." + s, ht, pole)
        rig.orient(R, Tr, "hand." + s, qz(sx * g("hyaw_" + s)) @ qx(g("hpitch_" + s)) @ qy(sx * g("hroll_" + s)))
    return R, Tr, S


def chains():
    ch = [(["tail_%s_%02d" % (t, k + 1) for k in range(N_TAIL)], 0.15, 0.86) for t in TAILS]
    return ch


def sim_and_key(rig, frames, loop):
    passes = 3 if loop else 1
    state = {}
    CH = chains()
    for ps in range(passes):
        for f, (R, Tr, S) in enumerate(frames):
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
                prv[0] = pts[0].copy()
            if ps == passes - 1:
                for ci, (ch, _, _) in enumerate(CH):
                    pts = state[ci][0]
                    for i, b in enumerate(ch):
                        rig.aim(R, Tr, b, pts[i + 1] - pts[i])
                rig.key(R, Tr, f, S)


ACT_INFO = {}
FOOT_CHECK = {}
TAIL_GROUND = {}


def run_spec(rig, arm, name, n, fn, loop=False, release=None, notes="", releases=None):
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
    if releases:
        ACT_INFO[name]["release_frames"] = releases
    if notes:
        ACT_INFO[name]["notes"] = notes
    # sabit ayak denetimi: hedefi verilmeyen (yerde kalan) ayaklarin FK bilegi dinlenme yerinden ne kadar kayiyor
    worst = 0.0
    for f, (R, Tr, S) in enumerate(frames):
        M = rig.fk(R, Tr)
        for s in ("R", "L"):
            o = fn(f)
            if abs(o.get("fz_" + s, 0)) < 1e-6 and abs(o.get("fy_" + s, 0)) < 1e-6 and abs(o.get("fx_" + s, 0)) < 1e-6:
                worst = max(worst, (M["foot." + s].translation - REST_FOOT[s]).length)
    FOOT_CHECK[name] = round(worst, 4)
    # v6: kuyruk alt yuzeyi yere giriyor mu (kemik eklemi z - kuyruk yaricapi, kalca yer altinda olan summon haric anlamli)
    tmin = 1e9
    for f, (R, Tr, S) in enumerate(frames):
        M = rig.fk(R, Tr)
        for t in TAILS:
            for k in range(N_TAIL):
                bn = "tail_%s_%02d" % (t, k + 1)
                tmin = min(tmin, rig.tail_of(M, bn).z - tail_radius((k + 1) / N_TAIL) * 0.9)
    TAIL_GROUND[name] = round(tmin, 2)
    return frames


def K(keys):
    def fn(f):
        return {k: curve(v, f) for k, v in keys.items()}
    return fn


def breath_fn(n, amp=1.0, cycles=1):
    def fn(f):
        b = math.sin(2 * math.pi * cycles * f / n)
        return {"breathe": 1.6 * amp * b, "belly": 0.06 * amp * (0.5 + 0.5 * b), "hz": -0.3 * amp * (0.5 + 0.5 * b), "head": -1.0 * amp * b}
    return fn


def make_actions(arm, bdef):
    rig = Rig(arm, bdef)
    for s in ("R", "L"):
        REST_HAND[s] = rig.head["hand." + s].copy()
        REST_FOOT[s] = rig.head["foot." + s].copy()
    rep = {}
    # ---------------- idle (4 sn: agir nefes, omuz kalkar, yumruklar yere yakin, kuyruklar yavas dalga)
    n = 120

    def idle(f):
        t = f / n
        o = breath_fn(n)(f)
        o.update({"jaw": 4.0 + 2.0 * (0.5 + 0.5 * math.sin(2 * math.pi * t)), "head_yaw": 5 * math.sin(2 * math.pi * t),
                  "roll": 1.0 * math.sin(2 * math.pi * t + 0.7), "tail_wave": 2.5, "tail_freq": 1.0 / 4.0, "curl": 20,
                  "hdz_R": 1.2 + 0.4 * math.sin(2 * math.pi * t), "hdz_L": 1.2 + 0.4 * math.sin(2 * math.pi * t + 1), "shrug": 2 * math.sin(2 * math.pi * t),
                  "hx": 0.25 * math.sin(2 * math.pi * t + 0.7), "tail_spread": 4})
        return o
    run_spec(rig, arm, "idle", n, idle, loop=True)

    def idle_ag(f):
        t = f / n
        o = breath_fn(n, 1.4, 2)(f)
        o.update({"lean": 8, "hz": -2.4 + o["hz"], "hy": 0.8, "head": -4, "jaw": 12 + 4 * math.sin(4 * math.pi * t),
                  "hdy_R": 3.0, "hdz_R": 6.5, "hdx_R": -2.0, "hdy_L": 3.0, "hdz_L": 6.5, "hdx_L": 2.0, "curl": 45,
                  "hpitch_R": -20, "hpitch_L": -20, "tail_wave": 5.0, "tail_freq": 2.0 / 4.0, "tail_pitch": 10, "tail_spread": 14,
                  "fx_R": 1.2, "fx_L": -1.2, "shrug": 6})
        return o
    run_spec(rig, arm, "idle_aggro", n, idle_ag, loop=True)

    # ---------------- walk / run (yerinde; basan ayak sabit hizla geri kayar = yerde sabit). Kayma olculur.
    def gait(name, n, a_half, stance, lift, sway, bob, lean, arm_sw, extra=None):
        T_ = n / FPS
        speed = 2 * a_half / (stance * T_)
        targets = []

        def fn(f):
            t = f / n
            o = {}
            tg = {}
            for s, off in (("L", 0.0), ("R", 0.5)):
                p = (t - off) % 1.0
                if p < stance:
                    k = p / stance
                    yy = a_half - 2 * a_half * k; zz = 0.0; pt_ = 0.0
                else:
                    k = (p - stance) / (1 - stance)
                    e = ss(k)
                    yy = -a_half + 2 * a_half * e
                    zz = lift * math.sin(math.pi * k) ** 0.8
                    pt_ = -16 * math.sin(math.pi * min(1, k * 1.5)) if k < 0.66 else 8 * math.sin(math.pi * (k - 0.66) / 0.34)
                    # v6: parmak ucu yere girmesin: ayak one-asagi egilirken bilek en az parmak boyu * sin(egim) kadar yukarida
                    if pt_ < 0:
                        zz = max(zz, 12.2 * math.sin(math.radians(-pt_)) + 0.2)
                o["fy_" + s] = yy; o["fz_" + s] = zz; o["fpitch_" + s] = pt_
                tg[s] = V(0, yy, zz) + REST_FOOT[s]
            targets.append(tg)
            ph = 2 * math.pi * t
            pk = (0.5 + 0.5 * math.cos(4 * math.pi * (t - 0.04))) ** 4
            o.update({"hx": -sway * math.cos(ph), "hz": -0.5 - bob * pk, "roll": -4.0 * math.cos(ph) * sway / 1.4,
                      "yaw": 5 * math.sin(ph), "twist": -8 * math.sin(ph), "lean": lean + 2 * pk, "head": -lean * 0.6 - 2 * pk,
                      "head_roll": 2.5 * math.cos(ph), "jaw": 5 + 2 * pk, "tail_wave": 3.5, "tail_freq": 1.0 / T_,
                      "breathe": 0.8 * math.sin(2 * ph), "tail_spread": 6})
            for s, sx in (("R", 1), ("L", -1)):
                sw = math.cos(ph) * (1 if s == "L" else -1)
                o["hdy_" + s] = 2.0 + arm_sw * sw
                o["hdz_" + s] = 4.5 + 2.0 * max(0, -sw)
                o["hdx_" + s] = -0.8 * sx
                o["hpitch_" + s] = -10 + 14 * sw
                o["curl_" + s] = 40
            if extra:
                extra(o, t)
            return o
        frames = run_spec(rig, arm, name, n, fn, loop=True)
        err = 0.0; slip = 0.0
        prev = {}
        for f, (R, Tr, S) in enumerate(frames):
            M = rig.fk(R, Tr)
            for s, off in (("L", 0.0), ("R", 0.5)):
                p = (f / n - off) % 1.0
                fp = M["foot." + s].translation.copy()
                if p < stance:
                    err = max(err, (fp - targets[f][s]).length)
                    if s in prev and prev[s][0]:
                        d = (fp - prev[s][1]) + V(0, speed / FPS, 0)
                        slip = max(slip, d.length)
                prev[s] = (p < stance and ((f + 1) / n - off) % 1.0 < stance, fp)
        rep[name] = {"frames": n, "speed_mps": round(speed, 3), "stance_ankle_ik_err_m": round(err, 4), "stance_world_slip_m_per_frame": round(slip, 4)}
        ACT_INFO[name]["root_speed_mps"] = round(speed, 3)
        ACT_INFO[name]["foot_slip"] = rep[name]

    gait("walk", 84, 3.0, 0.62, 2.0, 1.5, 0.8, 4.0, 3.5)
    gait("run", 46, 4.2, 0.42, 3.0, 1.0, 1.6, 12.0, 6.0,
         extra=lambda o, t: o.update({"tail_pitch": 16, "jaw": 14, "curl_R": 50, "curl_L": 50, "tail_spread": 10}))

    for name, sg in (("turn_l", 1), ("turn_r", -1)):
        n = 54

        def turn(f, sg=sg):
            t = f / n
            o = {"yaw": sg * 14 * math.sin(math.pi * t), "twist": sg * 10 * math.sin(math.pi * t), "head_yaw": sg * 20 * math.sin(math.pi * min(1, t * 1.4)),
                 "roll": -sg * 3 * math.sin(math.pi * t), "tail_yaw": -sg * 25 * math.sin(math.pi * t), "tail_wave": 2, "curl": 20}
            for s, t0, t1 in ((("L" if sg > 0 else "R"), 0.1, 0.45), (("R" if sg > 0 else "L"), 0.45, 0.85)):
                k = max(0.0, min(1.0, (t - t0) / (t1 - t0)))
                o["fz_" + s] = 1.8 * math.sin(math.pi * k)
                o["fyaw_" + s] = sg * 10 * math.sin(math.pi * k)
            o.update(breath_fn(n)(f))
            return o
        run_spec(rig, arm, name, n, turn, notes="yerinde donus: kok donusunu oyun verir (45 derece / 1.8 sn onerisi)")

    # ---------------- kukreme + gogus dovme (goril): bas geri, agiz cok acik, iki yumruk gogse
    run_spec(rig, arm, "roar", 60, K({
        "head": [(0, 0), (8, -8), (16, 26), (44, 24), (60, 0)], "jaw": [(0, 4), (8, 6), (16, 34), (44, 32), (60, 4)],
        "lean": [(0, 0), (8, 6), (16, -12), (44, -10), (60, 0)], "breathe": [(0, 0), (8, -3), (16, 6), (44, 5), (60, 0)],
        "hz": [(0, 0), (8, -1.5), (16, 1.0), (60, 0)],
        "hdx_R": [(0, 0), (16, -12), (22, -9), (28, -12), (34, -9), (40, -12), (60, 0)], "hdx_L": [(0, 0), (16, 12), (25, 9), (31, 12), (37, 9), (44, 12), (60, 0)],
        "hdz_R": [(0, 0), (16, 26), (44, 26), (60, 0)], "hdz_L": [(0, 0), (16, 26), (44, 26), (60, 0)],
        "hdy_R": [(0, 0), (16, -4), (22, -7), (28, -4), (34, -7), (40, -4), (60, 0)], "hdy_L": [(0, 0), (16, -4), (25, -7), (31, -4), (37, -7), (44, -4), (60, 0)],
        "hpitch_R": [(0, 0), (16, -90), (44, -90), (60, 0)], "hpitch_L": [(0, 0), (16, -90), (44, -90), (60, 0)],
        "curl": [(0, 20), (16, 70), (44, 70), (60, 20)], "tail_pitch": [(0, 0), (16, 22), (44, 18), (60, 0)], "tail_spread": [(0, 4), (16, 24), (44, 20), (60, 4)],
        "tail_wave": [(0, 2), (60, 3)], "shrug": [(0, 0), (16, 10), (60, 0)],
        "head_roll": [(16, 0), (22, 3), (28, -3), (34, 3), (40, 0)]}), release=16, notes="kukreme + ses kare 16; gogus dovme kareler 22-44")

    for name, s, sx in (("swipe_r", "R", 1), ("swipe_l", "L", -1)):
        o_ = "L" if s == "R" else "R"
        run_spec(rig, arm, name, 36, K({
            "hdx_" + s: [(0, 0), (9, 8 * sx), (14, -4 * sx), (18, -28 * sx), (26, -24 * sx), (36, 0)],
            "hdy_" + s: [(0, 0), (9, -6), (14, 12), (18, 12), (26, 8), (36, 0)],
            "hdz_" + s: [(0, 0), (9, 20), (14, 18), (18, 13), (26, 11), (36, 0)],
            "hpitch_" + s: [(0, 0), (9, -40), (16, 40), (26, 30), (36, 0)], "hyaw_" + s: [(0, 0), (9, -30 * sx), (18, 40 * sx), (36, 0)],
            "curl_" + s: [(0, 20), (9, 10), (14, 50), (26, 50), (36, 20)], "spread": [(0, 0), (9, 8), (18, 2), (36, 0)],
            "yaw": [(0, 0), (9, -12 * sx), (18, 18 * sx), (26, 15 * sx), (36, 0)], "twist": [(0, 0), (9, -12 * sx), (18, 20 * sx), (36, 0)],
            "roll": [(0, 0), (9, 4 * sx), (18, -6 * sx), (36, 0)], "lean": [(0, 0), (9, -2), (18, 10), (36, 0)],
            "head_yaw": [(0, 0), (9, 6 * sx), (18, -14 * sx), (36, 0)], "jaw": [(0, 4), (14, 22), (26, 16), (36, 4)],
            "hdz_" + o_: [(0, 0), (18, 2), (36, 0)], "tail_yaw": [(0, 0), (9, 12 * sx), (20, -26 * sx), (36, 0)],
            "hz": [(0, 0), (9, -0.8), (18, -1.6), (36, 0)], "curl_" + o_: [(0, 20), (36, 20)]}),
            release=16, notes="pence / yumruk temas kare 16 (yatay supurme, %s yandan)" % ("sag" if sx > 0 else "sol"))

    run_spec(rig, arm, "slam", 30, K({
        "hdz_R": [(0, 0), (10, 34), (13, 34), (16, 1.6), (22, 1.4), (30, 0)], "hdz_L": [(0, 0), (10, 34), (13, 34), (16, 1.6), (22, 1.4), (30, 0)],
        "hdy_R": [(0, 0), (10, -8), (16, 10), (22, 10), (30, 0)], "hdy_L": [(0, 0), (10, -8), (16, 10), (22, 10), (30, 0)],
        "hdx_R": [(0, 0), (10, -10), (16, -8), (30, 0)], "hdx_L": [(0, 0), (10, 10), (16, 8), (30, 0)],
        "hpitch_R": [(0, 0), (10, -70), (16, 0), (30, 0)], "hpitch_L": [(0, 0), (10, -70), (16, 0), (30, 0)],
        "lean": [(0, 0), (10, -16), (16, 22), (22, 20), (30, 0)], "hz": [(0, 0), (10, 1.5), (16, -3.0), (22, -3.0), (30, 0)],
        "hy": [(0, 0), (10, -1.5), (16, 2.5), (30, 0)], "head": [(0, 0), (10, 16), (16, -12), (30, 0)], "jaw": [(0, 4), (10, 26), (16, 32), (30, 4)],
        "curl": [(0, 20), (10, 70), (30, 20)], "tail_pitch": [(0, 0), (10, -14), (16, 26), (30, 0)], "tail_spread": [(0, 4), (16, 20), (30, 4)],
        "shrug": [(0, 0), (10, 14), (16, 0), (30, 0)]}), release=16, notes="iki yumruk yere carpar kare 16; vurus merkezi onde ~(0, 23, 0) m")

    run_spec(rig, arm, "stomp", 45, K({
        "fz_R": [(0, 0), (10, 2.8), (20, 6.5), (24, 0.0), (45, 0)], "fy_R": [(0, 0), (20, 2.0), (24, 2.2), (45, 2.2)],
        "fpitch_R": [(0, 0), (20, -15), (24, 0), (45, 0)], "hx": [(0, 0), (12, -3.2), (22, -2.8), (26, -0.5), (45, 0)],
        "roll": [(0, 0), (12, -8), (22, -6), (26, 2), (45, 0)], "hz": [(0, 0), (12, 0.6), (22, 0.8), (25, -2.2), (34, -1.0), (45, 0)],
        "lean": [(0, 0), (20, -6), (25, 10), (45, 0)], "head": [(0, 0), (20, 8), (25, -10), (45, 0)], "jaw": [(0, 4), (20, 16), (26, 26), (45, 4)],
        "hdz_R": [(0, 0), (20, 8), (25, 3), (45, 0)], "hdz_L": [(0, 0), (20, 5), (25, 1), (45, 0)], "hdx_R": [(0, 0), (20, 3), (45, 0)],
        "curl": [(0, 20), (24, 60), (45, 20)], "tail_pitch": [(0, 0), (20, 12), (25, -8), (45, 0)]}), release=24,
        notes="sag ayak yere kare 24; sonunda ayak 2.2 m onde kalir (oyunda kok kaymaz)")

    run_spec(rig, arm, "tail", 60, K({
        "yaw": [(0, 0), (16, 18), (30, -30), (42, -24), (60, 0)], "twist": [(0, 0), (16, 10), (30, -18), (60, 0)],
        "tail_yaw": [(0, 0), (16, 60), (28, -120), (40, -110), (60, 0)], "tail_pitch": [(0, 0), (16, -10), (28, -40), (40, -36), (60, 0)],
        "tail_wave": [(0, 2), (60, 2)], "roll": [(0, 0), (16, 4), (30, -6), (60, 0)], "head_yaw": [(0, 0), (16, -20), (30, 20), (60, 0)],
        "hz": [(0, 0), (16, -1.5), (30, -1.0), (60, 0)], "jaw": [(0, 4), (28, 16), (60, 4)], "curl": [(0, 20), (60, 20)],
        "hdz_R": [(0, 0), (16, 3), (60, 0)], "hdz_L": [(0, 0), (16, 3), (60, 0)]}), release=28,
        notes="dort kuyruk govdenin yanindan one supurur kare 22-34 (vurus kare 28)")

    run_spec(rig, arm, "leap", 45, K({
        "hz": [(0, 0), (8, -4.0), (12, -4.2), (16, 8), (24, 22), (32, 8), (36, -4.5), (40, -3.0), (45, 0)],
        "fz_R": [(0, 0), (13, 0), (18, 10), (24, 22), (30, 12), (36, 0), (45, 0)], "fz_L": [(0, 0), (13, 0), (18, 10), (24, 22), (30, 12), (36, 0), (45, 0)],
        "fy_R": [(0, 0), (24, 1.5), (36, 0)], "fy_L": [(0, 0), (24, 1.5), (36, 0)],
        "hdz_R": [(0, 0), (8, -0.5), (16, 12), (24, 30), (32, 14), (36, 0), (45, 0)], "hdz_L": [(0, 0), (8, -0.5), (16, 12), (24, 30), (32, 14), (36, 0), (45, 0)],
        "hdy_R": [(0, 0), (24, 6), (36, 2), (45, 0)], "hdy_L": [(0, 0), (24, 6), (36, 2), (45, 0)],
        "hdx_R": [(0, 0), (24, 4), (45, 0)], "hdx_L": [(0, 0), (24, -4), (45, 0)],
        "lean": [(0, 0), (10, 14), (16, -6), (28, 6), (36, 18), (45, 0)], "head": [(0, 0), (10, -8), (20, 10), (36, -10), (45, 0)],
        "jaw": [(0, 4), (20, 20), (36, 18), (45, 4)], "tail_pitch": [(0, 0), (12, 10), (24, -30), (36, 20), (45, 0)], "tail_spread": [(0, 4), (24, 20), (45, 4)],
        "curl": [(0, 20), (24, 60), (45, 20)]}), release=36,
        notes="kalca yerinde 22 m yukselir (kare 24 tepe); oyun ileri hizi verir; yere inis kare 36")

    run_spec(rig, arm, "hit", 24, K({
        "lean": [(0, 0), (4, -12), (10, -6), (24, 0)], "hy": [(0, 0), (4, -2.0), (12, -1.0), (24, 0)], "head": [(0, 0), (4, 14), (10, 4), (24, 0)],
        "head_yaw": [(0, 0), (4, -16), (12, -6), (24, 0)], "jaw": [(0, 4), (4, 24), (14, 8), (24, 4)],
        "hdz_R": [(0, 0), (4, 6), (24, 0)], "hdz_L": [(0, 0), (4, 6), (24, 0)], "hdx_R": [(0, 0), (4, 3), (24, 0)], "hdx_L": [(0, 0), (4, -3), (24, 0)],
        "tail_pitch": [(0, 0), (4, 16), (24, 0)], "roll": [(0, 0), (4, 4), (12, -2), (24, 0)], "curl": [(0, 20), (4, 50), (24, 20)]}),
        release=2, notes="vurus aninda kare 2'de en geri")

    run_spec(rig, arm, "death", 90, K({
        "head": [(0, 0), (10, 20), (30, -10), (60, -24), (90, -30)], "jaw": [(0, 4), (10, 30), (40, 20), (90, 12)],
        "hz": [(0, 0), (10, 0.5), (30, -5), (55, -10.5), (90, -11.0)], "hy": [(0, 0), (30, 2), (60, 6), (90, 6.5)],
        "lean": [(0, 0), (10, -8), (30, 8), (60, 32), (90, 36)], "roll": [(0, 0), (30, 5), (60, -3), (90, -4)],
        "hdz_R": [(0, 0), (10, 8), (30, 3), (60, 0), (90, 0)], "hdz_L": [(0, 0), (10, 8), (30, 3), (60, 0), (90, 0)],
        "hdy_R": [(0, 0), (30, 4), (60, 8), (90, 9)], "hdy_L": [(0, 0), (30, 4), (60, 8), (90, 9)],
        "hdx_R": [(0, 0), (60, 4), (90, 5)], "hdx_L": [(0, 0), (60, -4), (90, -5)], "curl": [(0, 20), (30, 50), (90, 10)],
        "hpitch_R": [(0, 0), (60, 30), (90, 35)], "hpitch_L": [(0, 0), (60, 30), (90, 35)],
        "fy_R": [(0, 0), (40, -1.5), (90, -2.0)], "fy_L": [(0, 0), (40, -1.5), (90, -2.0)],
        "tail_pitch": [(0, 0), (30, 20), (70, -40), (90, -46)], "tail_spread": [(0, 4), (90, 30)], "tail_wave": [(0, 2), (60, 0.5), (90, 0)]}),
        release=60, notes="gobek yere kare ~55-60; son kare tutulur")

    run_spec(rig, arm, "summon", 90, K({
        "hz": [(0, -52), (50, -6), (66, 1.0), (78, -0.6), (90, 0)], "lean": [(0, 20), (50, 6), (66, -12), (78, -4), (90, 0)],
        "head": [(0, -20), (50, -4), (66, 24), (78, 16), (90, 0)], "jaw": [(0, 4), (60, 10), (66, 34), (80, 30), (90, 4)],
        "hdz_R": [(0, 0), (50, 0), (66, 24), (80, 20), (90, 0)], "hdz_L": [(0, 0), (50, 0), (66, 24), (80, 20), (90, 0)],
        "hdx_R": [(0, 0), (66, -10), (72, -7), (78, -10), (90, 0)], "hdx_L": [(0, 0), (66, 10), (75, 7), (81, 10), (90, 0)],
        "hdy_R": [(0, 0), (66, -4), (90, 0)], "hdy_L": [(0, 0), (66, -4), (90, 0)],
        "hpitch_R": [(0, 0), (66, -90), (82, -90), (90, 0)], "hpitch_L": [(0, 0), (66, -90), (82, -90), (90, 0)],
        "fz_R": [(0, 0), (90, 0)], "tail_pitch": [(0, -50), (50, -20), (70, 24), (90, 0)], "tail_spread": [(0, 0), (66, 26), (90, 4)],
        "tail_wave": [(0, 1), (60, 4), (90, 2)], "curl": [(0, 40), (66, 70), (90, 20)], "shrug": [(0, 10), (66, 10), (90, 0)]}),
        release=66, notes="kalca -52 m (yer alti) -> 0; kukreme + gogus dovme kare 66-82")

    run_spec(rig, arm, "kneel", 60, K({
        "hz": [(0, 0), (30, -6.5), (60, -7.0)], "hy": [(0, 0), (30, 2.0), (60, 2.0)], "lean": [(0, 0), (30, 16), (60, 18)],
        "head": [(0, 0), (30, -18), (60, -22)], "jaw": [(0, 4), (60, 3)], "fy_R": [(0, 0), (30, 3.0), (60, 3.0)], "fy_L": [(0, 0), (30, 3.0), (60, 3.0)],
        "fx_R": [(0, 0), (30, 3.5)], "fx_L": [(0, 0), (30, -3.5)], "fyaw_R": [(0, 0), (30, 20)], "fyaw_L": [(0, 0), (30, -20)],
        "hdy_R": [(0, 0), (30, 4), (60, 4)], "hdy_L": [(0, 0), (30, 4), (60, 4)], "hdx_R": [(0, 0), (30, -5)], "hdx_L": [(0, 0), (30, 5)],
        "tail_pitch": [(0, 0), (40, -38)], "tail_wave": [(0, 1.5), (60, 0.6)], "curl": [(0, 20), (60, 10)]}),
        release=30, notes="son poz tutulur (oyun 999 sn oynatir)")

    n = 90

    def extract(f):
        t = f / n; ph = 2 * math.pi * t
        return {"hz": -4.0, "lean": 8 + 4 * math.sin(ph), "head": 14 + 10 * math.sin(2 * ph), "head_yaw": 22 * math.sin(ph), "jaw": 26 + 8 * math.sin(3 * ph),
                "roll": 5 * math.sin(ph + 1), "twist": 8 * math.sin(ph), "hdx_R": 10 + 2 * math.sin(ph), "hdx_L": -10 + 2 * math.sin(ph),
                "hdz_R": 14 + 3 * math.sin(ph * 2), "hdz_L": 14 - 3 * math.sin(ph * 2), "hdy_R": -2.0, "hdy_L": -2.0, "curl": 60, "spread": 6,
                "fx_R": 1.5, "fx_L": -1.5, "tail_wave": 6, "tail_freq": 2 / 3.0, "tail_pitch": -10, "tail_spread": 20, "breathe": 3 * math.sin(3 * ph)}
    run_spec(rig, arm, "extract", n, extract, loop=True, notes="muhurleme / biju cekme direnci dongusu (zincirli: kollar yana gerili, Son_trapped)")

    run_spec(rig, arm, "ball", 36, K({
        "head": [(0, 0), (12, -14), (36, -12)], "jaw": [(0, 4), (12, 38), (36, 38)], "lean": [(0, 0), (12, 14), (36, 14)], "hz": [(0, 0), (12, -2.5), (36, -2.5)],
        "hy": [(0, 0), (12, 1.5)], "hdy_R": [(0, 0), (12, 3)], "hdy_L": [(0, 0), (12, 3)], "hdx_R": [(0, 0), (12, -1)], "hdx_L": [(0, 0), (12, 1)],
        "curl": [(0, 20), (12, 70)], "tail_pitch": [(0, 0), (12, 22)], "tail_spread": [(0, 4), (12, 24)],
        "tail_wave": [(0, 2), (36, 4)], "shrug": [(0, 0), (12, 8)], "head_roll": [(12, 0), (18, 1.5), (24, -1.5), (30, 1.5), (36, 0)]}),
        release=12, notes="agiz acik sarj pozu kare 12'den itibaren (top 'mouth' kemiginde)")

    run_spec(rig, arm, "bijudama", 126, K({
        "head": [(0, 0), (16, -14), (60, -12), (72, -18), (80, 6), (88, -4), (94, -16), (98, 8), (106, 4), (126, 0)],
        "jaw": [(0, 4), (16, 38), (64, 40), (72, 8), (80, 4), (88, 6), (94, 40), (106, 32), (126, 4)],
        "lean": [(0, 0), (16, 14), (64, 16), (72, 10), (84, -6), (94, 18), (98, 2), (110, 2), (126, 0)],
        "hz": [(0, 0), (16, -2.5), (64, -3.0), (84, -1.5), (94, -3.5), (100, -0.5), (126, 0)],
        "hy": [(0, 0), (16, 1.5), (94, 2.5), (100, -3.0), (112, -1.0), (126, 0)],
        "belly": [(0, 0), (72, 0), (80, 1.0), (88, 0.9), (94, 0.2), (126, 0)], "breathe": [(0, 0), (72, 0), (80, 6), (94, -2), (126, 0)],
        "hdy_R": [(0, 0), (16, 3), (94, 4), (126, 0)], "hdy_L": [(0, 0), (16, 3), (94, 4), (126, 0)],
        "hdx_R": [(0, 0), (16, -1), (126, 0)], "hdx_L": [(0, 0), (16, 1), (126, 0)],
        "curl": [(0, 20), (16, 70), (126, 20)], "tail_pitch": [(0, 0), (16, 22), (94, 30), (100, -14), (126, 0)], "tail_spread": [(0, 4), (16, 26), (94, 30), (126, 4)],
        "tail_wave": [(0, 2), (60, 4), (94, 1), (126, 2)], "shrug": [(0, 0), (16, 8), (126, 0)],
        "head_roll": [(20, 0), (30, 1.5), (40, -1.5), (50, 1.5), (60, -1.5), (64, 0)]}),
        release=95, notes="0-60 sarj (top 'mouth' kemiginde buyur), 64-72 sikistirma, 72-80 yutma, 94-95 agizdan atis, 98 geri tepme")

    run_spec(rig, arm, "cast", 30, K({
        "head": [(0, 0), (8, 10), (11, -10), (18, -6), (30, 0)], "jaw": [(0, 4), (8, 12), (11, 34), (20, 28), (30, 4)],
        "lean": [(0, 0), (8, -6), (11, 10), (20, 6), (30, 0)], "belly": [(0, 0), (8, 0.7), (11, 0.1), (30, 0)],
        "hdy_R": [(0, 0), (8, 2), (11, 4), (30, 0)], "hdy_L": [(0, 0), (8, 2), (11, 4), (30, 0)], "hz": [(0, 0), (8, 0.6), (11, -1.5), (30, 0)],
        "tail_pitch": [(0, 0), (11, 16), (30, 0)], "curl": [(0, 20), (11, 60), (30, 20)]}),
        release=11, notes="genel 'cast' (1.0 sn, cikis 0.36): agizdan mermi")
    run_spec(rig, arm, "breath", 54, K({
        "head": [(0, 0), (8, 14), (12, -6), (40, -8), (54, 0)], "jaw": [(0, 4), (8, 8), (11, 36), (40, 34), (54, 4)],
        "lean": [(0, 0), (8, -8), (12, 10), (40, 10), (54, 0)], "belly": [(0, 0), (8, 1.0), (14, 0.2), (40, 0.0), (54, 0)],
        "breathe": [(0, 0), (8, 5), (14, -2), (54, 0)], "head_yaw": [(12, 0), (24, 8), (36, -8), (44, 0)],
        "hdy_R": [(0, 0), (12, 3), (54, 0)], "hdy_L": [(0, 0), (12, 3), (54, 0)], "hz": [(0, 0), (12, -1.5), (54, 0)],
        "curl": [(0, 20), (12, 60), (54, 20)], "tail_pitch": [(0, 0), (12, 16), (54, 0)]}),
        release=10, notes="genel 'breath' (1.8 sn, cikis 0.18): agizdan surekli nefes kare 10-42")
    run_spec(rig, arm, "rear", 42, K({
        "lean": [(0, 0), (14, -16), (20, -18), (25, 20), (32, 18), (42, 0)], "hz": [(0, 0), (14, 2.5), (25, -3.0), (42, 0)],
        "hdz_R": [(0, 0), (14, 32), (20, 33), (25, 1.6), (32, 1.4), (42, 0)], "hdz_L": [(0, 0), (14, 32), (20, 33), (25, 1.6), (32, 1.4), (42, 0)],
        "hdy_R": [(0, 0), (14, -8), (25, 10), (42, 0)], "hdy_L": [(0, 0), (14, -8), (25, 10), (42, 0)],
        "hdx_R": [(0, 0), (14, -6), (25, -2), (42, 0)], "hdx_L": [(0, 0), (14, 6), (25, 2), (42, 0)],
        "hpitch_R": [(0, 0), (14, -60), (25, 0), (42, 0)], "hpitch_L": [(0, 0), (14, -60), (25, 0), (42, 0)],
        "head": [(0, 0), (14, 20), (25, -12), (42, 0)], "jaw": [(0, 4), (14, 32), (25, 24), (42, 4)],
        "tail_pitch": [(0, 0), (14, -20), (25, 26), (42, 0)], "curl": [(0, 20), (14, 70), (42, 20)]}),
        release=25, notes="genel 'rear' (1.4 sn, cikis 0.58): saha kalkip iki yumrugu yere vurur")
    run_spec(rig, arm, "guard", 39, K({
        "hdz_R": [(0, 0), (10, 30), (32, 30), (39, 0)], "hdz_L": [(0, 0), (10, 30), (32, 30), (39, 0)],
        "hdy_R": [(0, 0), (10, 4), (32, 4), (39, 0)], "hdy_L": [(0, 0), (10, 4), (32, 4), (39, 0)],
        "hdx_R": [(0, 0), (10, -20), (32, -20), (39, 0)], "hdx_L": [(0, 0), (10, 20), (32, 20), (39, 0)],
        "hpitch_R": [(0, 0), (10, -80), (32, -80), (39, 0)], "hpitch_L": [(0, 0), (10, -80), (32, -80), (39, 0)],
        "lean": [(0, 0), (10, 10), (32, 10), (39, 0)], "hz": [(0, 0), (10, -2.5), (32, -2.5), (39, 0)], "head": [(0, 0), (10, -16), (32, -16), (39, 0)],
        "tail_yaw": [(0, 0), (10, 60), (32, 60), (39, 0)], "tail_pitch": [(0, 0), (10, -30), (32, -30), (39, 0)],
        "curl": [(0, 20), (10, 70), (39, 20)], "jaw": [(0, 4), (39, 4)]}), release=10, notes="genel 'guard' (1.3 sn, cikis 0.25): kollar yuzun onunde capraz")
    run_spec(rig, arm, "charge", 30, K({
        "lean": [(0, 0), (8, -6), (14, 22), (22, 20), (30, 0)], "hy": [(0, 0), (8, -2), (14, 8), (22, 8), (30, 0)], "hz": [(0, 0), (8, -1), (14, -2.5), (30, 0)],
        "fy_R": [(0, 0), (6, 0), (12, 4), (16, 7), (30, 7)], "fz_R": [(0, 0), (6, 0), (10, 2), (14, 0), (30, 0)],
        "fy_L": [(0, 0), (14, 0), (20, 4), (24, 7), (30, 7)], "fz_L": [(0, 0), (16, 0), (19, 2), (22, 0), (30, 0)],
        "hdy_R": [(0, 0), (14, 12), (30, 8)], "hdy_L": [(0, 0), (14, 12), (30, 8)], "hdz_R": [(0, 0), (14, 6), (30, 0)], "hdz_L": [(0, 0), (14, 6), (30, 0)],
        "head": [(0, 0), (14, -18), (30, 0)], "jaw": [(0, 4), (14, 28), (30, 4)], "tail_pitch": [(0, 0), (14, 30), (30, 0)], "curl": [(0, 20), (14, 60), (30, 20)]}),
        release=14, notes="genel 'charge' (1.0 sn): govde one atilir, ayaklar 7 m onde biter")
    run_spec(rig, arm, "tails", 36, K({
        "yaw": [(0, 0), (10, 14), (18, -16), (36, 0)], "tail_yaw": [(0, 0), (10, 40), (16, -40), (20, -60), (36, 0)],
        "tail_pitch": [(0, 0), (10, -20), (16, 40), (20, 46), (36, 0)], "lean": [(0, 0), (10, -4), (16, 8), (36, 0)], "jaw": [(0, 4), (16, 22), (36, 4)],
        "hz": [(0, 0), (16, -1.5), (36, 0)], "curl": [(0, 20), (36, 20)]}), release=16, notes="genel 'tails' (1.2 sn, cikis 0.45): kuyruklar ustten one kamci")

    # ================= Son Goku teknikleri (kendi hareketleri; etkiler son_goku_fx.py)
    # Kakogan: gogus sisirir, bas geri, sonra uc kez one tukurur (lav kaya mermisi)
    rel = [14, 21, 28]
    kh, kj, kl, kb = [(0, 0), (9, 18)], [(0, 4), (9, 10)], [(0, 0), (9, -8)], [(0, 0), (9, 1.0)]
    for r in rel:
        kh += [(r - 2, 6), (r, -12), (r + 3, -6)]; kj += [(r - 2, 18), (r, 40), (r + 3, 30)]; kl += [(r - 2, 0), (r, 10), (r + 3, 6)]; kb += [(r - 2, 0.6), (r, 0.0)]
    kh += [(40, 0)]; kj += [(40, 4)]; kl += [(40, 0)]; kb += [(40, 0)]
    run_spec(rig, arm, "sk_kakogan", 40, K({
        "head": kh, "jaw": kj, "lean": kl, "belly": kb, "breathe": [(0, 0), (9, 6), (14, -1), (40, 0)],
        "head_yaw": [(0, 0), (14, -6), (21, 0), (28, 6), (40, 0)], "hz": [(0, 0), (9, 0.8), (14, -1.5), (34, -1.0), (40, 0)],
        "hdz_R": [(0, 0), (9, 4), (14, 1), (40, 0)], "hdz_L": [(0, 0), (9, 4), (14, 1), (40, 0)], "curl": [(0, 20), (9, 70), (40, 20)],
        "tail_pitch": [(0, 0), (9, -10), (14, 20), (40, 0)], "tail_spread": [(0, 4), (14, 18), (40, 4)], "shrug": [(0, 0), (9, 10), (14, 0)]}),
        release=14, releases=rel, notes="agizdan 3 lav kaya mermisi: kareler 14, 21, 28 (bas -6 / 0 / +6 derece)")
    # Funkatsu: iki yumruk yukari, yere cakar -> onde yer patlar
    run_spec(rig, arm, "sk_funkatsu", 48, K({
        "hdz_R": [(0, 0), (14, 36), (18, 36), (22, 0.3), (32, 0.3), (48, 0)], "hdz_L": [(0, 0), (14, 36), (18, 36), (22, 0.3), (32, 0.3), (48, 0)],
        "hdy_R": [(0, 0), (14, -8), (22, 12), (32, 12), (48, 0)], "hdy_L": [(0, 0), (14, -8), (22, 12), (32, 12), (48, 0)],
        "hdx_R": [(0, 0), (14, -9), (22, -6), (48, 0)], "hdx_L": [(0, 0), (14, 9), (22, 6), (48, 0)],
        "hpitch_R": [(0, 0), (14, -80), (22, 0), (48, 0)], "hpitch_L": [(0, 0), (14, -80), (22, 0), (48, 0)],
        "lean": [(0, 0), (14, -18), (22, 24), (32, 22), (48, 0)], "hz": [(0, 0), (14, 2.0), (22, -3.5), (32, -3.0), (48, 0)],
        "head": [(0, 0), (14, 20), (22, -12), (48, 0)], "jaw": [(0, 4), (14, 30), (22, 38), (36, 30), (48, 4)], "curl": [(0, 20), (14, 75), (48, 20)],
        "tail_pitch": [(0, 0), (14, -16), (22, 28), (48, 0)], "tail_spread": [(0, 4), (22, 28), (48, 4)], "shrug": [(0, 0), (14, 14), (22, 0)]}),
        release=22, notes="yumruklar yere kare 22; patlama hatti onde 20-70 m")
    # Yoton no Yoroi: comelir, kollar yana guc pozu, kukrer: lav govdeyi kaplar
    run_spec(rig, arm, "sk_yoton_yoroi", 60, K({
        "hz": [(0, 0), (12, -3.0), (30, -3.5), (40, -0.5), (60, 0)], "lean": [(0, 0), (12, 14), (30, 12), (40, -8), (60, 0)],
        "hdx_R": [(0, 0), (12, -4), (30, -4), (40, 10), (52, 10), (60, 0)], "hdx_L": [(0, 0), (12, 4), (30, 4), (40, -10), (52, -10), (60, 0)],
        "hdz_R": [(0, 0), (12, 8), (30, 9), (40, 16), (52, 16), (60, 0)], "hdz_L": [(0, 0), (12, 8), (30, 9), (40, 16), (52, 16), (60, 0)],
        "hdy_R": [(0, 0), (12, 6), (40, -4), (60, 0)], "hdy_L": [(0, 0), (12, 6), (40, -4), (60, 0)],
        "hpitch_R": [(0, 0), (12, -40), (40, -60), (60, 0)], "hpitch_L": [(0, 0), (12, -40), (40, -60), (60, 0)], "curl": [(0, 20), (12, 80), (60, 20)],
        "head": [(0, 0), (12, -14), (30, -10), (40, 24), (52, 20), (60, 0)], "jaw": [(0, 4), (12, 14), (30, 12), (40, 40), (52, 36), (60, 4)],
        "shrug": [(0, 0), (12, 12), (40, 16), (60, 0)], "breathe": [(0, 0), (12, -3), (40, 7), (60, 0)],
        "tail_pitch": [(0, 0), (12, -10), (40, 28), (60, 0)], "tail_spread": [(0, 4), (40, 34), (60, 4)], "tail_wave": [(0, 2), (40, 6), (60, 2)],
        "head_roll": [(40, 0), (44, 3), (48, -3), (52, 0)]}), release=12, notes="lav kaplama kare 12'den yayilir (zirh agi 'armor_on' 12->40), kukreme kare 40")
    # Kazan-u: dogrulur, kollar goge, agizdan goge lav puskurur
    run_spec(rig, arm, "sk_kazan_u", 72, K({
        "hz": [(0, 0), (14, -2.5), (24, 3.0), (54, 2.5), (72, 0)], "lean": [(0, 0), (14, 10), (24, -26), (54, -22), (72, 0)],
        "head": [(0, 0), (14, -10), (24, 40), (54, 36), (72, 0)], "jaw": [(0, 4), (14, 10), (24, 42), (54, 40), (72, 4)],
        "hdz_R": [(0, 0), (14, 4), (24, 40), (54, 40), (72, 0)], "hdz_L": [(0, 0), (14, 4), (24, 40), (54, 40), (72, 0)],
        "hdx_R": [(0, 0), (24, 4), (54, 4), (72, 0)], "hdx_L": [(0, 0), (24, -4), (54, -4), (72, 0)],
        "hdy_R": [(0, 0), (14, 4), (24, -10), (54, -10), (72, 0)], "hdy_L": [(0, 0), (14, 4), (24, -10), (54, -10), (72, 0)],
        "hpitch_R": [(0, 0), (24, -100), (54, -100), (72, 0)], "hpitch_L": [(0, 0), (24, -100), (54, -100), (72, 0)],
        "curl": [(0, 20), (14, 70), (24, 0), (54, 0), (72, 20)], "spread": [(0, 0), (24, 10), (72, 0)], "breathe": [(0, 0), (14, 6), (24, -3), (72, 0)],
        "tail_pitch": [(0, 0), (24, 30), (72, 0)], "tail_spread": [(0, 4), (24, 34), (54, 30), (72, 4)], "tail_wave": [(0, 2), (24, 5), (72, 2)]}),
        release=24, notes="goge lav sutunu kare 24-50 (agizdan yukari); yagmur hedefte kare ~45'ten itibaren")
    # Funka: iki yumruk tokmak gibi yere -> cizgi halinde yer yarilir
    run_spec(rig, arm, "sk_yoton_funka", 60, K({
        "hdz_R": [(0, 0), (14, 34), (17, 34), (20, 0.3), (40, 0.3), (60, 0)], "hdz_L": [(0, 0), (14, 34), (17, 34), (20, 0.3), (40, 0.3), (60, 0)],
        "hdx_R": [(0, 0), (14, -16), (20, -14), (40, -14), (60, 0)], "hdx_L": [(0, 0), (14, 16), (20, 14), (40, 14), (60, 0)],
        "hdy_R": [(0, 0), (14, -6), (20, 13), (40, 13), (60, 0)], "hdy_L": [(0, 0), (14, -6), (20, 13), (40, 13), (60, 0)],
        "hpitch_R": [(0, 0), (14, -90), (20, 0), (60, 0)], "hpitch_L": [(0, 0), (14, -90), (20, 0), (60, 0)],
        "lean": [(0, 0), (14, -20), (20, 26), (40, 24), (60, 0)], "hz": [(0, 0), (14, 2.5), (20, -4.0), (40, -3.5), (60, 0)], "hy": [(0, 0), (20, 2.5), (40, 2.5), (60, 0)],
        "head": [(0, 0), (14, 22), (20, -10), (30, 10), (40, 8), (60, 0)], "jaw": [(0, 4), (14, 32), (20, 40), (40, 34), (60, 4)],
        "curl": [(0, 20), (14, 80), (60, 20)], "tail_pitch": [(0, 0), (14, -16), (20, 30), (60, 0)], "tail_spread": [(0, 4), (20, 30), (60, 4)],
        "shrug": [(0, 0), (14, 14), (20, 0)]}), release=20, notes="yumruklar yere kare 20; yarik onde 20 m'den baslar, sutunlar kare 26'dan itibaren 4 karede bir")
    # Kakazan: comelip govdeyi sisirir, sonra patlar gibi aciliar: sirttan / omuzlardan lav bombalari
    run_spec(rig, arm, "sk_kakazan", 84, K({
        "hz": [(0, 0), (20, -4.5), (30, 0.5), (70, 0.0), (84, 0)], "lean": [(0, 0), (20, 22), (30, -14), (70, -10), (84, 0)],
        "breathe": [(0, 0), (20, 8), (30, -2), (40, 6), (50, -2), (60, 6), (70, 0), (84, 0)], "belly": [(0, 0), (20, 1.0), (30, 0.2), (84, 0)],
        "head": [(0, 0), (20, -20), (30, 30), (70, 26), (84, 0)], "jaw": [(0, 4), (20, 10), (30, 44), (70, 40), (84, 4)],
        "hdx_R": [(0, 0), (20, -6), (30, 12), (70, 12), (84, 0)], "hdx_L": [(0, 0), (20, 6), (30, -12), (70, -12), (84, 0)],
        "hdz_R": [(0, 0), (20, 6), (30, 22), (70, 22), (84, 0)], "hdz_L": [(0, 0), (20, 6), (30, 22), (70, 22), (84, 0)],
        "hdy_R": [(0, 0), (20, 6), (30, -8), (70, -8), (84, 0)], "hdy_L": [(0, 0), (20, 6), (30, -8), (70, -8), (84, 0)],
        "hpitch_R": [(0, 0), (30, -70), (70, -70), (84, 0)], "hpitch_L": [(0, 0), (30, -70), (70, -70), (84, 0)],
        "curl": [(0, 20), (20, 80), (30, -5), (70, -5), (84, 20)], "spread": [(0, 0), (30, 12), (84, 0)], "shrug": [(0, 0), (20, 16), (30, 4), (84, 0)],
        "tail_pitch": [(0, 0), (20, -20), (30, 34), (70, 30), (84, 0)], "tail_spread": [(0, 4), (30, 40), (70, 36), (84, 4)],
        "tail_wave": [(0, 2), (30, 7), (84, 2)], "head_roll": [(30, 0), (36, 3), (42, -3), (48, 3), (54, -3), (60, 0)]}),
        release=30, notes="govde yanardag: lav bombalari kare 30-70 arasi sirttan / omuzlardan yay cizerek (efekt kokte)")
    # En'en Hoka: derin nefes, agizdan lav-alev seli, bas soldan saga supurur
    run_spec(rig, arm, "sk_enen_hoka", 66, K({
        "head": [(0, 0), (12, 18), (18, -10), (54, -12), (66, 0)], "jaw": [(0, 4), (12, 10), (18, 42), (54, 40), (66, 4)],
        "head_yaw": [(18, -14), (36, 0), (54, 14), (66, 0)], "yaw": [(0, 0), (18, -6), (54, 6), (66, 0)],
        "lean": [(0, 0), (12, -10), (18, 12), (54, 12), (66, 0)], "belly": [(0, 0), (12, 1.0), (20, 0.2), (66, 0)], "breathe": [(0, 0), (12, 7), (20, -2), (66, 0)],
        "hz": [(0, 0), (12, 0.8), (18, -2.0), (54, -2.0), (66, 0)], "hdy_R": [(0, 0), (18, 3), (66, 0)], "hdy_L": [(0, 0), (18, 3), (66, 0)],
        "hdz_R": [(0, 0), (12, 4), (18, 1.5), (66, 0)], "hdz_L": [(0, 0), (12, 4), (18, 1.5), (66, 0)],
        "curl": [(0, 20), (12, 70), (66, 20)], "tail_pitch": [(0, 0), (18, 20), (66, 0)], "tail_spread": [(0, 4), (18, 22), (66, 4)]}),
        release=18, notes="lav-alev seli agizdan kare 18-54; bas -14 -> +14 derece supurur")
    # Shakugaryugan: art arda 4 kizgin kaya (bas her atista one vurur)
    rel = [12, 22, 32, 42]
    kh, kj, kl = [(0, 0), (6, 12)], [(0, 4), (6, 10)], [(0, 0), (6, -6)]
    for r in rel:
        kh += [(r - 3, 10), (r, -14), (r + 3, -4)]; kj += [(r - 3, 14), (r, 42), (r + 3, 26)]; kl += [(r - 3, -2), (r, 10), (r + 3, 4)]
    kh += [(54, 0)]; kj += [(54, 4)]; kl += [(54, 0)]
    run_spec(rig, arm, "sk_shakugaryugan", 54, K({
        "head": kh, "jaw": kj, "lean": kl, "head_yaw": [(0, 0), (12, -10), (22, -3), (32, 3), (42, 10), (54, 0)],
        "hz": [(0, 0), (6, 0.5), (12, -1.5), (46, -1.5), (54, 0)], "hdz_R": [(0, 0), (6, 3), (54, 0)], "hdz_L": [(0, 0), (6, 3), (54, 0)],
        "curl": [(0, 20), (6, 70), (54, 20)], "tail_pitch": [(0, 0), (12, 18), (54, 0)], "tail_wave": [(0, 3), (54, 4)], "tail_spread": [(0, 4), (12, 18), (54, 4)]}),
        release=12, releases=rel, notes="4 kizgin kaya: kareler 12, 22, 32, 42 (bas -10 .. +10 derece yelpaze)")
    # Yoken Rengeki: sag - sol - sag yumruk, son: sol yukari aparkat (savurur)
    run_spec(rig, arm, "sk_yoken_rengeki", 60, K({
        "hdy_R": [(0, 0), (6, -4), (12, 18), (16, 6), (24, -2), (32, 18), (36, 6), (46, 2), (60, 0)],
        "hdz_R": [(0, 0), (6, 16), (12, 14), (16, 10), (24, 14), (32, 14), (36, 8), (60, 0)],
        "hdx_R": [(0, 0), (6, 0), (12, -8), (24, 0), (32, -8), (60, 0)],
        "hdy_L": [(0, 0), (12, -2), (18, -4), (22, 18), (26, 6), (40, -4), (46, 14), (52, 8), (60, 0)],
        "hdz_L": [(0, 0), (12, 14), (18, 16), (22, 14), (26, 10), (40, 4), (46, 34), (52, 30), (60, 0)],
        "hdx_L": [(0, 0), (18, 0), (22, 8), (40, 2), (46, 9), (60, 0)],
        "hpitch_R": [(0, 0), (6, -60), (12, -80), (24, -60), (32, -80), (60, 0)], "hpitch_L": [(0, 0), (18, -60), (22, -80), (40, -40), (46, -120), (60, 0)],
        "curl": [(0, 20), (6, 85), (52, 85), (60, 20)],
        "yaw": [(0, 0), (6, -8), (12, 14), (18, 4), (22, -14), (28, 0), (32, 14), (40, 0), (46, -16), (60, 0)],
        "twist": [(0, 0), (12, 14), (22, -14), (32, 14), (46, -18), (60, 0)],
        "lean": [(0, 0), (12, 10), (22, 12), (32, 12), (40, 16), (46, -14), (60, 0)], "hz": [(0, 0), (12, -1.5), (32, -1.5), (40, -3.0), (46, 1.5), (60, 0)],
        "head": [(0, 0), (12, -8), (40, -10), (46, 14), (60, 0)], "jaw": [(0, 4), (12, 24), (46, 40), (60, 4)],
        "tail_pitch": [(0, 0), (12, 16), (46, 26), (60, 0)], "tail_spread": [(0, 4), (46, 28), (60, 4)]}),
        release=12, releases=[12, 22, 32, 46], notes="4 lav kapli darbe: sag 12, sol 22, sag 32, sol aparkat 46 (savurur); el efekti hand.R / hand.L")
    # Yoganryu: avuclar yere, yeri yarar ve one iter: lav nehri
    run_spec(rig, arm, "sk_yoganryu", 60, K({
        "hz": [(0, 0), (14, 2.0), (22, -4.5), (44, -4.5), (60, 0)], "lean": [(0, 0), (14, -12), (22, 26), (44, 30), (60, 0)], "hy": [(0, 0), (22, 3), (44, 5), (60, 0)],
        "hdz_R": [(0, 0), (14, 26), (22, 0.3), (44, 0.3), (60, 0)], "hdz_L": [(0, 0), (14, 26), (22, 0.3), (44, 0.3), (60, 0)],
        "hdy_R": [(0, 0), (14, -6), (22, 10), (44, 20), (60, 0)], "hdy_L": [(0, 0), (14, -6), (22, 10), (44, 20), (60, 0)],
        "hdx_R": [(0, 0), (14, -6), (22, -7), (44, -5), (60, 0)], "hdx_L": [(0, 0), (14, 6), (22, 7), (44, 5), (60, 0)],
        "hpitch_R": [(0, 0), (14, -60), (22, 10), (44, 20), (60, 0)], "hpitch_L": [(0, 0), (14, -60), (22, 10), (44, 20), (60, 0)],
        "curl": [(0, 20), (14, 60), (22, -10), (44, -10), (60, 20)], "spread": [(0, 0), (22, 12), (60, 0)],
        "head": [(0, 0), (14, 20), (22, -8), (44, -12), (60, 0)], "jaw": [(0, 4), (14, 32), (24, 30), (60, 4)],
        "tail_pitch": [(0, 0), (14, -20), (24, 28), (60, 0)], "tail_spread": [(0, 4), (24, 26), (60, 4)]}),
        release=22, notes="avuclar yere kare 22, yarik + lav nehri onde kare 22'den itibaren 120 m akar")
    for pb in arm.pose.bones:
        pb.rotation_quaternion = Quaternion(); pb.location = V(0, 0, 0); pb.scale = V(1, 1, 1)
    rep["ik_clamps"] = rig.clamps
    rep["planted_foot_max_drift_m"] = FOOT_CHECK
    rep["tail_min_z_m"] = TAIL_GROUND
    print("SG_ANIM", json.dumps(rep))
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
    hcol = bpy.data.collections.new("sg_high"); sc.collection.children.link(hcol)
    gcol = bpy.data.collections.new("son_goku"); sc.collection.children.link(gcol)
    bdef = rig_def()
    parts = build_high(bdef, hcol)
    print("SG parts", len(parts))
    import numpy as np
    gb = os.path.join(TMP, 'geo.blend'); gz = os.path.join(TMP, 'geo_maps.npz')
    if os.environ.get('SG_REUSE') and os.path.exists(gb) and os.path.exists(gz):
        bpy.ops.wm.open_mainfile(filepath=gb)
        sc = bpy.context.scene; sc.render.fps = FPS
        hcol = bpy.data.collections["sg_high"]; gcol = bpy.data.collections["son_goku"]
        for o in list(hcol.objects):
            if o.name != '_precut':
                bpy.data.objects.remove(o)
        parts = build_high(bdef, hcol)
        body = bpy.data.objects["SonGoku_body"]
        bvh_pre = BVHTree.FromObject(bpy.data.objects['_precut'], bpy.context.evaluated_depsgraph_get())
        d = np.load(gz); geo = {k: d[k] for k in d.files}
    else:
        body, bvh_pre = make_body(parts, hcol, gcol)
        bpy.ops.wm.save_as_mainfile(filepath=gb)
        geo = bake_geo(body)
        np.savez(gz, **geo)
    if os.environ.get('SG_STOP') == 'body':
        return
    tex, tex_armor = paint_body(geo, bdef, bvh_pre)
    body.data.materials.clear(); body.data.materials.append(mat_img("M_son_goku_body", tex))
    tails, tinfo = build_tails(gcol)
    bones_o, bspec = build_bone_parts(gcol, bvh_pre, tinfo)
    face = build_face_parts(gcol, body)
    arm = G.build_armature(bdef, gcol)
    arm.name = "SonGoku_rig"; arm.data.name = "SonGoku_rig"
    skin_body(body, arm, parts, bdef)
    skin_tails(tails, arm, tinfo)
    skin_rigid(bones_o, arm, bspec)
    for o, spec in face:
        skin_rigid(o, arm, spec)
    armor = build_armor(body, gcol, tex_armor)
    for o in list(hcol.objects):
        bpy.data.objects.remove(o)
    bpy.data.collections.remove(hcol)
    rep = make_actions(arm, bdef)
    export(gcol)
    bpy.ops.wm.save_as_mainfile(filepath=BLEND)
    tris = {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in gcol.objects if o.type == 'MESH'}
    tl = {t: round(c.L, 2) for t, c, *_ in tinfo}
    _ht = round(arm.data.bones["head_top"].head_local.z, 2)
    _hump = round(max(v.co.z for v in body.data.vertices if v.co.y < -2.0), 2)
    _horn = round(max(v.co.z for v in bones_o.data.vertices), 2)
    info = {"height_head_top_m": _ht, "horn_tip_m": _horn, "shoulder_hump_m": _hump,
            "axes": "Blender Z up / +Y front -> glTF +Y up / -Z front", "tris": tris,
            "total_tris": sum(tris.values()), "tails": 4, "tail_bones": ["tail_%s_01..tail_%s_%02d" % (t, t, N_TAIL) for t in TAILS],
            "tail_len_m": tl, "actions": ACT_INFO, "anim_report": rep,
            "attach": {"mouth": "mouth", "rider_head_top": "head_top", "hand_R": "hand.R", "hand_L": "hand.L",
                       "tail_a_tip": "tail_a_%02d" % N_TAIL, "tail_b_tip": "tail_b_%02d" % N_TAIL, "tail_c_tip": "tail_c_%02d" % N_TAIL,
                       "tail_d_tip": "tail_d_%02d" % N_TAIL, "foot_R": "foot.R", "foot_L": "foot.L", "belly": "belly", "jaw": "jaw",
                       "chest": "chest", "hips": "hips", "head": "head"},
            "lava_armor": {"mesh": "SonGoku_lava_armor", "shape_keys": ["armor_on", "armor_drip"],
                           "notes": "varsayilan gizli tutulmali (armor_on=0 iken govde icinde). Yoton no Yoroi: gorunur yap, armor_on 0->1 (sk_yoton_yoroi kare 12->40), "
                                    "sure boyunca armor_drip 0..0.6 salinir; malzeme isikli (emission)."},
            "bones": [b[0] for b in bdef]}
    with open(os.path.join(OUT_GLB, "son_goku_info.json"), "w", encoding="utf8") as fh:
        json.dump(info, fh, indent=1, ensure_ascii=False)
    print("SG_OK", GLB, tris, "total", sum(tris.values()))


# ====================================================================== RENDER
def toonify():
    for m in bpy.data.materials:
        if not m.use_nodes or m.name.startswith("_"):
            continue
        nt = m.node_tree; N = nt.nodes; L = nt.links
        b = N.get("Principled BSDF"); out = N.get("Material Output")
        if b is None or out is None:
            continue
        if b.inputs["Emission Strength"].default_value > 0 and "armor" not in m.name:
            continue
        src = None
        for l in nt.links:
            if l.to_socket == b.inputs["Base Color"]:
                src = l.from_socket
        dif = N.new("ShaderNodeBsdfDiffuse")
        s2r = N.new("ShaderNodeShaderToRGB"); L.new(dif.outputs[0], s2r.inputs[0])
        ramp = N.new("ShaderNodeValToRGB")
        ramp.color_ramp.interpolation = 'CONSTANT'
        ramp.color_ramp.elements[0].position = 0.0; ramp.color_ramp.elements[0].color = (0.62, 0.58, 0.62, 1)
        ramp.color_ramp.elements[1].position = 0.2; ramp.color_ramp.elements[1].color = (1, 1, 1, 1)
        L.new(s2r.outputs[0], ramp.inputs[0])
        if "armor" in m.name:
            ramp.color_ramp.elements[0].color = (1, 1, 1, 1)
        mx = N.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1
        if src:
            L.new(src, mx.inputs[6])
        else:
            mx.inputs[6].default_value = b.inputs["Base Color"].default_value
        L.new(ramp.outputs[0], mx.inputs[7])
        em = N.new("ShaderNodeEmission"); L.new(mx.outputs[2], em.inputs[0])
        if "armor" in m.name:
            em.inputs[1].default_value = 1.6
        L.new(em.outputs[0], out.inputs[0])
    ol = bpy.data.materials.new("_outline"); ol.use_nodes = True; ol.use_backface_culling = True
    nt = ol.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs[0].default_value = (0.05, 0.02, 0.02, 1)
    nt.links.new(em.outputs[0], nt.nodes["Material Output"].inputs[0])
    for o in bpy.data.objects:
        if o.type != 'MESH' or o.name.startswith("_") or o.name in ("SonGoku_mouth", "SonGoku_eyes", "SonGoku_lava_armor"):
            continue
        th = 0.12 if o.name in ("SonGoku_body", "SonGoku_tails") else 0.05
        o.data.materials.append(ol)
        sm = o.modifiers.new("ol", 'SOLIDIFY'); sm.thickness = th; sm.offset = 1; sm.use_flip_normals = True
        sm.material_offset = len(o.data.materials) - 1; sm.use_rim = False


def matte_ground():
    g = bpy.data.objects.get("_ground")
    if g is None:
        return
    g.scale = (8, 8, 1)
    b = bpy.data.materials["_ground"].node_tree.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 1.0
    b.inputs["Specular IOR Level"].default_value = 0.0
    b.inputs["Base Color"].default_value = (0.32, 0.30, 0.27, 1)


def set_action(arm, name, frame):
    arm.animation_data.action = bpy.data.actions[name] if name else None
    if not name:
        for pb in arm.pose.bones:
            pb.rotation_quaternion = Quaternion(); pb.location = V(0, 0, 0); pb.scale = V(1, 1, 1)
    bpy.context.scene.frame_set(frame)


def bone_w(arm, b, tail=False):
    pb = arm.pose.bones[b]
    return arm.matrix_world @ (pb.tail if tail else pb.head)


ACT_RELEASE = {}


def render(only=None):
    try:
        _inf = json.load(open(os.path.join(OUT_GLB, "son_goku_info.json"), encoding="utf8"))
        for _k, _v in _inf.get("actions", {}).items():
            if _v.get("release_frame") is not None:
                ACT_RELEASE[_k] = int(_v["release_frame"])
    except Exception as _e:
        print("no info", _e)
    bpy.ops.wm.open_mainfile(filepath=BLEND)
    os.makedirs(REN, exist_ok=True)
    arm = bpy.data.objects["SonGoku_rig"]
    for t in arm.animation_data.nla_tracks:
        t.mute = True
    armor = bpy.data.objects.get("SonGoku_lava_armor")
    if armor:
        armor.hide_render = True
    toonify()
    sc, co = G.render_setup()
    matte_ground()
    sc.render.resolution_x, sc.render.resolution_y = (480, 360) if os.environ.get('SG_LOWRES') else (960, 720)
    sc.eevee.taa_render_samples = 8
    P = lambda n: os.path.join(REN, n + ".png")
    shoot = G.shoot
    if only in (None, "views"):
        set_action(arm, "idle", 0)
        shoot(sc, co, P("front"), (0, 160, 34), (0, 0, 32), 35)
        shoot(sc, co, P("side"), (160, 0, 34), (0, -4, 32), 35)
        shoot(sc, co, P("back"), (30, -170, 46), (0, -8, 34), 35)
        shoot(sc, co, P("tail_close"), (-75, -20, 62), (-12, -38, 38), 40)
        shoot(sc, co, P("q34"), (-110, 120, 40), (0, -2, 32), 35)
        shoot(sc, co, P("q34_low"), (-60, 85, 8), (0, 0, 34), 30)
        shoot(sc, co, P("full_front_far"), (-35, 200, 26), (0, -8, 36), 35)
        hc = bone_w(arm, "head_top") + V(0, 2, -5)
        shoot(sc, co, P("head_front"), tuple(hc + V(0, 40, 0)), tuple(hc), 50)
        shoot(sc, co, P("head_34"), tuple(hc + V(-26, 28, 4)), tuple(hc), 50)
        shoot(sc, co, P("head_side"), tuple(hc + V(38, 6, 2)), tuple(hc + V(0, 2, 0)), 50)
        shoot(sc, co, P("head_top"), tuple(hc + V(-10, 30, 20)), tuple(hc + V(0, 4, -1)), 50)
        shoot(sc, co, P("head_far"), tuple(hc + V(-35, 170, -12)), tuple(hc + V(0, 0, -3)), 50)
        set_action(arm, "roar", 30)
        hc = bone_w(arm, "mouth")
        shoot(sc, co, P("mouth_open_close"), tuple(hc + V(-8, 34, 4)), tuple(hc + V(0, 0, 1)), 50)
        shoot(sc, co, P("mouth_open_full"), (-80, 100, 34), (0, 0, 34), 35)
        set_action(arm, None, 0)
        shoot(sc, co, P("rest_front"), (0, 160, 34), (0, 0, 32), 35)
        ec = bone_w(arm, "head_top") + V(EYE_X, 18.6 - 14.0, EYE_Z - 51.7)
        shoot(sc, co, P("eye_close"), tuple(ec + V(-1.5, 12, 1.0)), tuple(ec), 50)
        if armor:
            armor.hide_render = False
            set_action(arm, "idle", 0)
            armor.data.shape_keys.key_blocks["armor_on"].value = 1.0
            shoot(sc, co, P("armor_q34"), (-110, 120, 40), (0, -2, 32), 35)
            armor.data.shape_keys.key_blocks["armor_on"].value = 0.5
            shoot(sc, co, P("armor_half"), (-110, 120, 40), (0, -2, 32), 35)
            armor.hide_render = True
    if only in (None, "anims"):
        for name, act in sorted(bpy.data.actions.items()):
            if name.startswith("SonGoku") or name.startswith("Key"):
                continue
            n = int(act.frame_range[1])
            fr = sorted(set([0, n // 5, 2 * n // 5, 3 * n // 5, 4 * n // 5, n]))
            ri = ACT_RELEASE.get(name)
            if ri is not None and ri not in fr:
                fr = sorted(fr[:-2] + [ri, n]) if len(fr) > 5 else sorted(fr + [ri])
            for f in fr:
                set_action(arm, name, f)
                if name in ("walk", "run", "stomp", "leap", "turn_l", "turn_r", "hit"):
                    shoot(sc, co, P("a_%s_%03d" % (name, f)), (150, 20, 30), (0, 0, 28), 35)
                else:
                    shoot(sc, co, P("a_%s_%03d" % (name, f)), (-105, 125, 40), (0, 0, 30), 35)
    print("SG_RENDER_OK")


# ====================================================================== sayfalar (PIL)
def compose():
    from PIL import Image, ImageDraw
    os.makedirs(SHOTS, exist_ok=True)
    info = json.load(open(os.path.join(OUT_GLB, "son_goku_info.json"), encoding="utf8"))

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
            d.text((6, y + 6), "KAYNAK: " + la, fill=(255, 255, 255)); d.text((w + 6, y + 6), "MODEL %s: " % VER + lb, fill=(255, 255, 255))
            if os.path.exists(a):
                sh.paste(fit(a, w, h), (0, y + 26))
            if os.path.exists(b):
                sh.paste(fit(b, w, h), (w, y + 26))
        save(sh, name)

    def grid(name, files, cols=3, w=480, h=360):
        rows = (len(files) + cols - 1) // cols
        sh = Image.new("RGB", (w * cols, (h + 22) * rows), (16, 16, 16)); d = ImageDraw.Draw(sh)
        for i, (p, lab) in enumerate(files):
            x = (i % cols) * w; y = (i // cols) * (h + 22)
            d.text((x + 4, y + 4), lab, fill=(255, 255, 255))
            if os.path.exists(p):
                sh.paste(fit(p, w, h), (x, y + 22))
        save(sh, name)
    R = lambda n: os.path.join(REN, n + ".png")
    F = lambda n: os.path.join(REFS, n)
    sheet("son_goku_%s_govde" % VER, [
        (F("Son_Goku.png"), R("q34"), "3/4 govde, kuyruk dikenleri (Son_Goku)", "3/4"),
        (F("storm/B.png"), R("full_front_far"), "Storm 4 onden (B)", "onden uzak"),
        (F("Monkey_Flame_Arson.png"), R("side"), "yan, kambur goril (Monkey_Flame_Arson)", "yan"),
        (F("Biju_released.png"), R("back"), "arka / kuyruk yelpazesi (Biju_released)", "arka 3/4"),
        (F("storm/A.png"), R("q34_low"), "Storm 4 (A)", "alt aci"),
    ])
    sheet("son_goku_%s_yuz" % VER, [
        (F("face_front_trapped.png"), R("head_front"), "onden: tac, kas, burun, disler, sakal (Son_trapped)", "bas onden"),
        (F("face_side_tbb.png"), R("head_side"), "yan: burun, uzun dis, kulak (Son's_Tailed_Beast_Ball)", "bas yan"),
        (F("storm/head.png"), R("head_34"), "anime yakin cekimler (storm/head)", "bas 3/4"),
        (F("Son_Goku.png"), R("mouth_open_close"), "acik agiz: uzun disler, pembe agiz ici", "kukreme kare 30"),
        (F("storm/head.png"), R("eye_close"), "goz: turuncu iris, kucuk bebek", "goz yakin"),
        (F("Naruto_and_Son_fist_bump.png"), R("head_far"), "uzaktan okunurluk", "bas uzak"),
    ])
    grid("son_goku_%s_acilar" % VER, [(R(n), n) for n in ("front", "side", "back", "q34", "q34_low", "rest_front", "head_front", "head_34", "head_side",
                                                       "head_top", "head_far", "mouth_open_close", "mouth_open_full", "eye_close", "full_front_far",
                                                       "armor_q34", "armor_half")])
    if os.environ.get("SG_SHEETS_ANIM", "1") == "1":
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
            grid("son_goku_aksiyon_%02d" % (i // 4 + 1), files, cols=6, w=360, h=270)


if __name__ == "__main__":
    if not HAVE_BPY:
        compose()
    else:
        argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["build"]
        if argv[0] == "build":
            build()
        elif argv[0] == "render":
            render(argv[1] if len(argv) > 1 else None)
