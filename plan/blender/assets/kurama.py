"""Kurama (Kyubi, Dokuz Kuyruk) - kaynaktan, sifirdan Blender modeli + iskelet + aksiyonlar. Yardimcilar: gedo_mazo (G), shukaku (S).

Kaynaklar refs/bijuu/kurama/ (Narutopedia: Kurama2 [onden comelmis durus, 9 kuyruk yelpaze], Kurama_Stares_Down [yuz yakin: sirit,
kirmizi goz, siyah burun, beyaz tirnak], Kyuubi_attack_on_Konoha [yan siluet], Kurama_forming_Bijuudama, Nine-Tails_ep, Kurama_Revived ...)
+ refs/bijuu/kurama/storm (Storm 4 kareleri s4_32/35 yuz, s4_37 el, s4_252-312 dort ayak kosu). Ortak tasarim:
- dort ayak ustunde comelmis dev tilki: dirsekler yana acik uzun kollar, insansi eller (4 parmak + basparmak, beyaz pence), dizler one,
  arka ayak parmak ucunda (topuk yerden yuksek); sirt omuzda yuksek, bas omuz hizasinin altinda one uzanir
- bas: dar uzun tilki burnu, ucta siyah burun; burnun ucundan yanaga kadar uzanan sirit agzi (her an gorunen sivri dis sirasi, siyah dudak)
- gozler cekik (dis kose yukari), kirmizi iris + dikey yarik bebek, kalin siyah ofkeli ust kapak; gozden yukari-disa kulaga uzanan
  KALIN SIYAH serit (kulaklarin on yuzu siyah, kenari turuncu)
- tavsan gibi cok uzun, genis tabanli, yukari-disa acilan sivri kulaklar (bas boyunun ~2 kati)
- yanaklarda asagi-disa sivri tuy tutamlari, dirsek / omuz / gogus alti sivri tuy
- govde tek ton turuncu (alt yuzler koyu) + ince kahve tuy cizgileri
- DOKUZ kalin, ayri kuyruk: kalcanin tek noktasindan yelpaze gibi yana-yukari acilir (Kurama2), uclari sivri
Calistir:  blender -b --python plan/blender/assets/kurama.py -- build      (model + aksiyon + glb + .blend)
           blender -b --python plan/blender/assets/kurama.py -- render [views|face|tails|anims|a:ad1,ad2]
           python plan/blender/assets/kurama.py compose [face]
Eksenler: Blender Z yukari, on +Y, sag +X -> glTF/Godot +Y yukari, on -Z. 1 birim = 1 m.
"""
import math, os, sys, random, json

ROOT_DIR = r"D:\Naruto 3D Game"
TMP = os.path.join(ROOT_DIR, "_tmp", "kurama")
OUT_GLB = os.path.join(ROOT_DIR, "_tmp", "assets", "glb", "kurama")
SHOTS = os.path.join(ROOT_DIR, "Ekran görüntüleri", "2026-12-17", "kurama")
REFS = os.path.join(ROOT_DIR, "refs", "bijuu", "kurama")
REN = os.path.join(TMP, "render")
BLEND = os.path.join(OUT_GLB, "kurama.blend")
GLB = os.path.join(OUT_GLB, "kurama.glb")
TEX = 2048
FPS = 30
N_TAIL = 12
TAILS = "abcdefghi"
VER = os.environ.get("KU_VER", "v1")

# renkler (sRGB) - Kurama2 / Storm 4 s4_32 piksel ornekleri
C_OR = (0.95, 0.55, 0.15)
C_OR_D = (0.76, 0.33, 0.07)
C_OR_L = (1.0, 0.72, 0.33)
C_FUR = (0.46, 0.18, 0.04)
C_INK = (0.05, 0.03, 0.03)
C_MOUTH = (0.55, 0.12, 0.14)

HEAD_C = (0.0, 23.0, 34.6)
HEAD_R = (4.6, 4.8, 4.0)
EYE_X = 2.45
EYE_Z = 35.55
EYE_Y = 27.0
EYE_TILT = 24.0
EYE_W, EYE_H = 1.85, 0.86
CAV_C = (0.0, 28.7, 31.15)
CAV_R = (2.1, 3.8, 0.7)
FINGERS = (-2.6, -0.87, 0.87, 2.6)
HTOES = (-2.3, -0.78, 0.78, 2.3)


def _interp(x, xs, ys):
    if x <= xs[0]:
        return ys[0]
    for i in range(1, len(xs)):
        if x <= xs[i]:
            t = (x - xs[i - 1]) / (xs[i] - xs[i - 1])
            return ys[i - 1] + (ys[i] - ys[i - 1]) * t
    return ys[-1]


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


# ====================================================================== egri
class Curve:
    def __init__(self, pts, sub=24):
        self.P = G.catmull([V(*p) if not isinstance(p, Vector) else p.copy() for p in pts], sub)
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


# ====================================================================== kuyruklar: dokuz kollu yelpaze (Kurama2 arka / ust)
TAIL_LEN = 66.0


def tail_phi(i):
    """arkadan bakista yelpaze acisi (derece, dikeyden): - sol, + sag. Dokuzu esit aralikli -> arkadan / ustten hepsi ayri"""
    return -80.0 + 20.0 * i


TAIL_BACK = [0.30 + 0.45 * ((i * 5) % 9) / 8.0 for i in range(9)]   # geriye egim: komsular farkli -> yandan ust uste binmez


def tail_dir0(i):
    al = math.radians(tail_phi(i))
    return V(math.sin(al), -TAIL_BACK[i], math.cos(al)).normalized()


def tail_ctrl(i):
    al0 = math.radians(tail_phi(i)); b = TAIL_BACK[i]
    root = V(0, -21.0, 30.0) + V(math.sin(al0), 0, math.cos(al0)) * 1.8
    d0 = tail_dir0(i)
    pts = [root - d0 * 2.0, root]
    p = root.copy()
    n = 8
    for k in range(1, n + 1):
        u = k / n
        al = al0 * (1 + 0.16 * u)
        d = V(math.sin(al), -b * (1 - 0.3 * u), math.cos(al) + 0.18 * u).normalized()
        p = p + d * (TAIL_LEN / n)
        pts.append(p.copy())
    return pts


def tail_radius(k):
    """k = s / L: kokte govdeye gomulu, ortada kabarik tilki kuyrugu (r 4.4), uca sivri"""
    r = 4.3 + 1.9 * math.sin(math.pi * min(1.0, k * 1.4)) ** 0.7 - 1.1 * k
    if k > 0.80:
        r *= max(0.04, (1 - k) / 0.20) ** 0.75
    if k < 0.12:
        r = max(r, 3.2 - 6.0 * k)
    return r


# ====================================================================== iskelet (dinlenme, on +Y, sag +X)
def rig_def():
    B = [("root", V(0, 0, 0), V(0, 4, 0), None),
         ("hips", V(0, -16, 27), V(0, -9, 28), "root"),
         ("spine_01", V(0, -9, 28), V(0, -1, 29.5), "hips"),
         ("spine_02", V(0, -1, 29.5), V(0, 6, 31), "spine_01"),
         ("chest", V(0, 6, 31), V(0, 13, 32), "spine_02"),
         ("neck_01", V(0, 13, 32), V(0, 18, 33), "chest"),
         ("neck_02", V(0, 18, 33), V(0, 21.5, 33.6), "neck_01"),
         ("head", V(0, 21.5, 33.6), V(0, 21.5, 40.0), "neck_02"),
         ("jaw", V(0, 24.0, 31.9), V(0, 32.2, 30.6), "head"),
         ("mouth", V(0, 35.4, 31.6), V(0, 37.4, 31.6), "head"),          # agiz cikisi: bijudama / kokuho / hoko
         ("head_top", V(0, 22.6, 38.7), V(0, 22.6, 40.7), "head"),        # binici (alin ustu, kulaklar arasi)
         ("belly", V(0, -2, 23.5), V(0, 6, 23.5), "spine_01")]
    for s, sx in (("R", 1), ("L", -1)):
        def X(v):
            return V(v.x * sx, v.y, v.z)
        eb = V(3.3, 22.3, 37.3); em = V(7.0, 21.0, 45.5); et = V(10.4, 19.6, 55.0)
        B += [("ear.%s_1" % s, X(eb), X(em), "head"), ("ear.%s_2" % s, X(em), X(et), "ear.%s_1" % s)]
        sh = V(10.5, 11.0, 34.0); el = V(21.0, 6.0, 24.0); wr = V(15.5, 15.5, 4.8); kn = V(15.5, 20.6, 2.3)
        B += [("clavicle." + s, X(V(2.0, 12.0, 33.0)), X(sh), "chest"),
              ("upper_arm." + s, X(sh), X(el), "clavicle." + s),
              ("forearm." + s, X(el), X(wr), "upper_arm." + s),
              ("hand." + s, X(wr), X(kn), "forearm." + s)]
        for i, ox in enumerate(FINGERS):
            base = kn + V(ox, -0.25 * abs(ox), 0.0)
            j1 = base + V(0.14 * ox, 3.3, -0.5)
            j2 = j1 + V(0.1 * ox, 2.8, -0.35)
            B += [("finger%d_1.%s" % (i + 1, s), X(base), X(j1), "hand." + s),
                  ("finger%d_2.%s" % (i + 1, s), X(j1), X(j2), "finger%d_1.%s" % (i + 1, s))]
        B += [("thumb_1." + s, X(V(12.6, 17.4, 3.7)), X(V(11.2, 20.0, 2.4)), "hand." + s),
              ("thumb_2." + s, X(V(11.2, 20.0, 2.4)), X(V(10.7, 22.4, 1.7)), "thumb_1." + s)]
        B += [("thigh." + s, X(V(7.0, -15.0, 26.0)), X(V(13.0, -6.0, 15.0)), "hips"),
              ("shin." + s, X(V(13.0, -6.0, 15.0)), X(V(12.0, -17.0, 6.0)), "thigh." + s),
              ("foot." + s, X(V(12.0, -17.0, 6.0)), X(V(12.0, -11.6, 1.2)), "shin." + s),
              ("toe." + s, X(V(12.0, -11.6, 1.2)), X(V(12.0, -7.6, 0.6)), "foot." + s)]
    for i, t in enumerate(TAILS):
        c = Curve(tail_ctrl(i))
        s0 = 2.0
        prev = "hips"
        for k in range(N_TAIL):
            nm = "tail_%s_%02d" % (t, k + 1)
            a = s0 + (c.L - s0) * k / N_TAIL; b = s0 + (c.L - s0) * (k + 1) / N_TAIL
            B.append((nm, c.at(a), c.at(b), prev)); prev = nm
    return B


# ====================================================================== yuksek parcalar (govde birlesimi icin)
HCOL = [None]


def tuft(name, base, tip, r0, col=None, ring=10, flat=None):
    """sivri tuy tutami: tabandan uca incelen hafif kivrik yassi koni"""
    col = col or HCOL[0]
    d = tip - base
    mid = base + d * 0.55 + V(0, 0, -0.06 * d.length)
    fr = flat if flat is not None else 0.55
    return G.tube(name, [base - d.normalized() * 0.6, base, mid, tip], [(r0, r0 * fr), (r0, r0 * fr), (r0 * 0.55, r0 * 0.5 * fr), (0.05, 0.04)],
                  ref=V(0, 0, 1) if abs(d.normalized().z) < 0.8 else V(1, 0, 0), ring=ring, sub=3, col=col, cap0=0.8, cap1=0.2)


def build_high(bdef, col):
    HCOL[0] = col
    bone = {b[0]: b for b in bdef}
    H = lambda n: bone[n][1]
    T = lambda n: bone[n][2]
    parts = []
    rnd = random.Random(9)

    def add(o, bones, fall=3.0):
        parts.append((o, bones, fall))
        return o
    tub = G.tube; ell = G.ellipsoid
    # govde: derin gogus, ince bel, kalca; omuz kamburu
    ty = [-24.5, -20, -13, -6, 1, 7, 12, 15.5]
    tz = [27.6, 28.2, 28.2, 27.8, 28.6, 29.6, 30.2, 30.6]
    trx = [6.0, 8.6, 8.8, 7.4, 8.2, 10.4, 11.0, 8.4]
    trz = [5.8, 7.4, 7.4, 6.6, 7.6, 9.2, 9.6, 7.4]
    add(tub("hp_torso", [V(0, y, z) for y, z in zip(ty, tz)], list(zip(trx, trz)), ring=48, sub=5, col=col, cap0=0.8, cap1=0.5),
        ["hips", "spine_01", "spine_02", "chest"], 4.0)
    add(ell("hp_belly", V(0, 2.0, 24.0), (6.2, 8.0, 3.6), col=col, seg=32), ["belly", "spine_01", "spine_02"], 3.0)
    add(tub("hp_neck", [V(0, 11.5, 31.6), V(0, 16.0, 32.6), V(0, 20.0, 33.4), V(0, 22.5, 34.0)], [(6.4, 6.6), (5.4, 5.6), (4.5, 4.7), (4.0, 4.2)],
            ring=40, col=col), ["chest", "neck_01", "neck_02", "head"], 2.5)
    # sirt: omuz kamburu + kurek kemikleri (Kurama2: omuzlar basin ustunde)
    for sx in (1, -1):
        add(ell("hp_scap%d" % sx, V(7.0 * sx, 9.5, 36.0), (5.0, 6.6, 4.6), col=col, seg=32,
                rot=Quaternion(V(0, 1, 0), 0.35 * sx)), ["chest", "clavicle." + ("R" if sx > 0 else "L")], 3.0)
    # bas
    hc = V(*HEAD_C)
    add(ell("hp_head", hc, HEAD_R, col=col, seg=48), ["head"], 3.0)
    add(ell("hp_brow", V(0, 25.4, 35.9), (3.4, 3.2, 2.5), col=col, seg=36), ["head"], 3.0)
    # uzun dar tilki burnu (yan: alin -> burun ucu hafif asagi egim), burun ucu
    add(tub("hp_snout", [V(0, 24.2, 33.5), V(0, 27.4, 33.2), V(0, 30.6, 32.7), V(0, 33.0, 32.3), V(0, 34.2, 32.1)],
            [(3.9, 3.3), (3.4, 2.8), (2.6, 2.2), (1.9, 1.6), (1.5, 1.3)], ref=V(1, 0, 0), ring=36, sub=5, col=col, cap0=0.6, cap1=0.6),
        ["head"], 3.0)
    add(ell("hp_nose", V(0, 34.5, 32.55), (1.2, 0.9, 0.85), col=col, seg=28), ["head"], 3.0)
    add(ell("hp_bridge", V(0, 28.2, 34.5), (1.8, 4.0, 1.1), col=col, seg=28), ["head"], 3.0)
    # alt cene (agiz yarigi ustunde dis sirasi; cene kemigine)
    add(tub("hp_jaw", [V(0, 24.2, 30.9), V(0, 27.6, 30.5), V(0, 30.6, 30.4), V(0, 33.0, 30.5)], [(3.4, 1.8), (2.9, 1.45), (2.2, 1.1), (1.5, 0.85)],
            ref=V(1, 0, 0), ring=32, sub=4, col=col, cap0=0.5, cap1=0.6), ["jaw"], 3.0)
    add(ell("hp_throat", V(0, 22.6, 30.4), (3.0, 3.2, 2.0), col=col, seg=32), ["jaw", "head", "neck_02"], 2.0)
    for sx in (1, -1):
        add(ell("hp_cheek%d" % sx, V(3.5 * sx, 23.4, 32.4), (2.5, 3.2, 2.5), col=col, seg=32), ["head"], 3.0)
        # ofkeli kas: ic uc asagi-one, goz ustune sarkar
        add(ell("hp_browr%d" % sx, V(2.35 * sx, 26.5, 36.55), (2.3, 1.3, 0.85), col=col, seg=28,
                rot=Quaternion(V(0, 1, 0), -0.55 * sx) @ Quaternion(V(0, 0, 1), 0.28 * sx)), ["head"], 3.0)
        # yanak tuyleri: asagi-disa-geri sivri tutamlar (Kurama2 / s4_32)
        for k in range(5):
            b0 = V(4.6 * sx, 25.0 - 1.1 * k, 33.0 - 0.6 * k)
            tp = b0 + V(sx * (4.2 + 0.3 * k), -1.6 - 0.5 * k, -0.4 - 0.7 * k)
            add(tuft("hp_cheekf%d_%d" % (k, sx), b0, tp, 1.45), ["head"], 2.0)
        for k in range(2):
            b0 = V(3.2 * sx, 23.0 - 1.6 * k, 29.6)
            add(tuft("hp_chinf%d_%d" % (k, sx), b0, b0 + V(sx * 1.2, -1.0, -2.6), 0.9), ["jaw"], 2.0)
    for s, sx in (("R", 1), ("L", -1)):
        b0 = H("ear.%s_1" % s); m_ = T("ear.%s_1" % s); t_ = T("ear.%s_2" % s)
        # tavsan kulagi: genis taban, yassi (on yuz siyah), uca sivri
        add(tub("hp_ear" + s, [b0 + V(-0.5 * sx, 0.6, -1.6), b0, b0.lerp(m_, 0.5), m_, m_.lerp(t_, 0.5), t_],
                [(3.9, 1.2), (3.7, 1.05), (3.3, 0.9), (2.5, 0.75), (1.4, 0.5), (0.1, 0.08)],
                ref=V(sx, -0.25, 0.0), ring=20, sub=4, col=col, cap0=0.5, cap1=0.3), ["ear.%s_1" % s, "ear.%s_2" % s], 1.2)
        # kol: kurek-omuz kasi, ust kol, dirsek tuyu, on kol, el + parmaklar
        add(ell("hp_delt" + s, V(11.4 * sx, 10.4, 32.6), (6.0, 6.2, 6.6), col=col, seg=32), ["clavicle." + s, "upper_arm." + s], 3.0)
        a, b_ = H("upper_arm." + s), T("upper_arm." + s); d = (b_ - a).normalized()
        add(tub("hp_uarm" + s, [a - d * 1.0, a + d * 5.0, a + d * 11.0, b_ + d * 0.8], [(5.6, 5.6), (5.2, 5.0), (4.4, 4.2), (3.8, 3.6)],
                ref=V(0, 1, 0), ring=28, col=col), ["upper_arm." + s], 3.0)
        a, b_ = H("forearm." + s), T("forearm." + s); d = (b_ - a).normalized()
        add(tub("hp_farm" + s, [a - d * 0.8, a + d * 4.0, a + d * 11.0, b_ + d * 0.2], [(4.0, 4.0), (4.4, 4.0), (3.5, 3.2), (2.7, 2.3)],
                ref=V(1, 0, 0), ring=28, col=col), ["forearm." + s], 3.0)
        el = H("forearm." + s)
        for j in range(3):
            b0 = el + V((0.8 + 0.5 * j) * sx, -1.6 - 0.4 * j, 1.8 - 1.6 * j)
            add(tuft("hp_elb%s%d" % (s, j), b0, b0 + V(2.6 * sx, -3.6, 0.6 - 0.4 * j), 1.2), ["upper_arm." + s, "forearm." + s], 2.0)
        for j in range(3):
            b0 = V(12.4 * sx, 8.8 - 1.2 * j, 36.0 - 1.4 * j)
            add(tuft("hp_shf%s%d" % (s, j), b0, b0 + V(2.8 * sx, -3.0, 1.0), 1.25), ["clavicle." + s, "upper_arm." + s], 2.0)
        a, b_ = H("hand." + s), T("hand." + s); d = (b_ - a).normalized()
        add(tub("hp_hand" + s, [a - d * 0.6, a + d * 2.0, b_ + d * 0.3], [(3.0, 2.4), (3.5, 1.9), (3.7, 1.3)], ref=V(1, 0, 0), ring=24, col=col,
                cap1=0.6), ["hand." + s], 2.0)
        for i in range(1, 5):
            n1 = "finger%d_1.%s" % (i, s); n2 = "finger%d_2.%s" % (i, s)
            a, m_, b_ = H(n1), T(n1), T(n2)
            d = (b_ - a).normalized()
            r0 = 1.08 if i in (2, 3) else 0.95
            add(tub("hp_" + n1, [a - (m_ - a).normalized() * 0.8, a, m_, b_], [(r0, r0 * 0.85), (r0, r0 * 0.85), (r0 * 0.9, r0 * 0.8), (r0 * 0.7, r0 * 0.62)],
                    ref=V(1, 0, 0), ring=14, sub=3, col=col, cap1=0.7), [n1, n2], 1.0)
        a, m_, b_ = H("thumb_1." + s), T("thumb_1." + s), T("thumb_2." + s)
        add(tub("hp_thumb" + s, [a - (m_ - a).normalized() * 0.6, a, m_, b_], [(1.2, 1.05), (1.15, 1.0), (1.0, 0.9), (0.8, 0.7)],
                ref=V(1, 0, 0), ring=14, sub=3, col=col, cap0=0.6, cap1=0.7), ["thumb_1." + s, "thumb_2." + s], 1.0)
        # arka bacak: kalca kasi + uyluk + incik + ayak (parmak ucunda) + 4 parmak
        add(ell("hp_ham" + s, V(7.2 * sx, -14.5, 23.8), (6.2, 8.4, 8.6), col=col, seg=32), ["thigh." + s, "hips"], 3.0)
        a, b_ = H("thigh." + s), T("thigh." + s); d = (b_ - a).normalized()
        add(tub("hp_thigh" + s, [a - d * 0.5, a + d * 5.0, b_ + d * 0.8], [(6.2, 6.6), (5.2, 5.5), (3.6, 3.8)], ref=V(1, 0, 0), ring=28, col=col),
            ["thigh." + s], 3.0)
        a, b_ = H("shin." + s), T("shin." + s); d = (b_ - a).normalized()
        add(tub("hp_shin" + s, [a - d * 0.6, a + d * 4.0, b_ + d * 0.4], [(3.6, 3.8), (3.2, 3.4), (2.3, 2.4)], ref=V(1, 0, 0), ring=24, col=col),
            ["shin." + s], 2.0)
        add(ell("hp_calf" + s, a + d * 3.5 + V(0, -1.0, 0.4), (3.0, 3.3, 4.2), col=col, seg=20), ["shin." + s], 1.5)
        a, b_ = H("foot." + s), T("foot." + s); d = (b_ - a).normalized()
        add(tub("hp_foot" + s, [a - d * 0.6, a + d * 2.5, b_], [(2.4, 2.4), (2.2, 2.1), (2.8, 1.8)], ref=V(1, 0, 0), ring=20, col=col), ["foot." + s], 1.0)
        fx = H("toe." + s).x
        add(ell("hp_hpaw" + s, V(fx, -10.6, 1.45), (3.2, 3.3, 1.6), col=col, seg=28), ["foot." + s, "toe." + s], 1.5)
        for i, ox in enumerate(HTOES):
            add(ell("hp_htoe%d%s" % (i, s), V(fx + ox * sx, -8.2 - 0.35 * abs(ox) ** 1.2, 1.15), (1.05, 1.6, 1.2), col=col, seg=20), ["toe." + s], 1.0)
        for j in range(2):
            b0 = H("thigh." + s).lerp(T("thigh." + s), 0.5 + 0.2 * j) + V(3.2 * sx, -2.6, 0)
            add(tuft("hp_thf%s%d" % (s, j), b0, b0 + V(2.0 * sx, -3.6, -1.0), 1.2), ["thigh." + s], 2.0)
        b0 = T("thigh." + s) + V(0.6 * sx, 0.4, 0)
    # gogus alti tuyler (asagi sarkan sivri)
    for j in range(5):
        xx = -3.6 + 1.8 * j
        b0 = V(xx, 14.0 - 0.3 * abs(xx), 23.4 + 0.15 * abs(xx))
        add(tuft("hp_chest%d" % j, b0, b0 + V(xx * 0.25, -1.4, -3.2), 1.3), ["chest"], 2.0)
    # sirt tuyleri (omuz kamburundan geriye)
    for j in range(5):
        b0 = V(rnd.uniform(-0.5, 0.5), 10.0 - 4.5 * j, 37.6 - 0.9 * j - (0 if j else 0))
        add(tuft("hp_back%d" % j, b0, b0 + V(0, -3.8, 1.2), 1.2), ["chest" if j < 2 else "spine_02"], 2.0)
    # kuyruk koku: kalca ustunde kabarik dugum (kuyruklar buradan acilir)
    add(ell("hp_tailroot", V(0, -21.0, 30.4), (5.0, 4.4, 4.6), col=col, seg=28), ["hips"], 2.0)
    return parts


# ====================================================================== agiz cizgisi (sirit: burun altindan goz altina kadar)
def mouth_path(bvh, n=21):
    pts = []
    for i in range(n):
        u = -1 + 2 * i / (n - 1)
        a = abs(u)
        y_ = 33.7 - 8.4 * a ** 1.15
        z_ = 31.25 + 1.05 * a ** 2.2
        if a < 0.12:
            o = V(u * 3, y_ + 6, z_); d = V(0, -1, 0)
        else:
            o = V(math.copysign(10.0, u), y_, z_); d = V(-math.copysign(1.0, u), 0, 0)
        hit = bvh.ray_cast(o, d, 40)
        p = hit[0] if hit[0] is not None else V(0, y_, z_)
        nrm = hit[1] if hit[1] is not None else -d
        pts.append((p.copy(), nrm.copy()))
    return pts


def mouth_cutter(mp, col):
    pts = [p - nr * 0.9 for p, nr in mp]
    rads = []
    for i in range(len(mp)):
        a = abs(-1 + 2 * i / (len(mp) - 1))
        rads.append((max(0.14, 0.26 * (1 - a ** 3)), 2.0))
    return G.tube("cut_mouth", pts, rads, ref=V(0, 0, 1), ring=24, sub=3, col=col, cap0=0.9, cap1=0.9)


def make_body(parts, hcol, gcol):
    bm = bmesh.new()
    for o, _, _ in parts:
        bm.from_mesh(o.data)
    uni = G.obj_from_bm("ku_union", bm, (), hcol)
    mr = uni.modifiers.new("rm", 'REMESH'); mr.mode = 'VOXEL'; mr.voxel_size = 0.2; mr.adaptivity = 0.0
    ms = uni.modifiers.new("sm", 'SMOOTH'); ms.factor = 0.5; ms.iterations = 3
    G.apply_mods(uni)
    print('KU remesh tris', len(uni.data.polygons))
    bvh_pre = BVHTree.FromObject(uni, bpy.context.evaluated_depsgraph_get())
    pc = bpy.data.objects.new('_precut', uni.data.copy()); hcol.objects.link(pc)
    mp = mouth_path(bvh_pre)
    cut = mouth_cutter(mp, hcol)
    mc = cut.modifiers.new('rm', 'REMESH'); mc.mode = 'VOXEL'; mc.voxel_size = 0.1
    G.apply_mods(cut)
    md = uni.modifiers.new("b", 'BOOLEAN'); md.object = cut; md.operation = 'DIFFERENCE'; md.solver = 'EXACT'
    G.apply_mods(uni)
    bpy.data.objects.remove(cut)
    cav = G.ellipsoid("cut_cavity", V(*CAV_C), CAV_R, seg=40, col=hcol)
    md = uni.modifiers.new("b2", 'BOOLEAN'); md.object = cav; md.operation = 'DIFFERENCE'; md.solver = 'EXACT'
    G.apply_mods(uni)
    bpy.data.objects.remove(cav)
    nt = sum(len(p.vertices) - 2 for p in uni.data.polygons)
    body = bpy.data.objects.new("Kurama_body", uni.data.copy()); gcol.objects.link(body)
    vgd = body.vertex_groups.new(name="dec")
    cl = [p - nr * 0.9 for p, nr in mp]
    for v in body.data.vertices:
        c = v.co
        if c.y < 22.0 or c.z < 28.0 or c.z > 38.0:
            vgd.add([v.index], 1.0, 'REPLACE'); continue
        dmin = min((c - q).length for q in cl)
        vgd.add([v.index], 0.0 if dmin < 2.2 else 1.0, 'REPLACE')
    md = body.modifiers.new("dec", 'DECIMATE'); md.ratio = 72000.0 / nt; md.use_symmetry = False
    md.vertex_group = "dec"; md.vertex_group_factor = 1000.0
    body.modifiers.new("tri", 'TRIANGULATE')
    G.apply_mods(body)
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
    bpy.ops.uv.smart_project(angle_limit=math.radians(50), island_margin=0.002)
    bpy.ops.object.mode_set(mode='OBJECT')
    print("KU body tris", len(body.data.polygons))
    return body, bvh_pre


def eye_frames(bvh):
    """goz merkezi + yuzey normali + yatay eksen (cekik: dis kose yukari)"""
    out = {}
    for s, sx in (("R", 1), ("L", -1)):
        o = V(EYE_X * sx * 1.9, EYE_Y + 12, EYE_Z + 0.4)
        hit = bvh.ray_cast(o, (V(EYE_X * sx, EYE_Y, EYE_Z) - o).normalized(), 60)
        c = hit[0]; n = hit[1].normalized()
        n = (n + V(0, 0.55, 0.1)).normalized()
        ax = V(sx, -0.35, 0); ax = (ax - n * ax.dot(n)).normalized()
        up = -n.cross(ax) * sx
        if up.z < 0:
            up = -up
        tl = math.radians(EYE_TILT)
        ax2 = (ax * math.cos(tl) + up * math.sin(tl)).normalized()
        up2 = -n.cross(ax2) * sx
        if up2.z < 0:
            up2 = -up2
        out[s] = (c, n, ax2, up2, sx)
    return out


# ====================================================================== govde boyamasi
def seg_np(P, a, b):
    import numpy as np
    ab = b - a
    t = np.clip(((P - a) @ ab) / max(ab @ ab, 1e-9), 0, 1)
    return np.linalg.norm(P - (a + t[:, None] * ab), axis=1), t


def paint_body(geo, bdef, bvh_pre, mp, eyes):
    import numpy as np
    vnoise = S.vnoise
    pos, nrm, ao = geo["pos"], geo["nrm"], geo["ao"]
    valid = pos[..., 0] > -9000
    pt = S.Painter(pos, nrm, valid)
    P = pt.P; Nn = pt.N
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    rnd = random.Random(7)
    bone = {b[0]: b for b in bdef}
    A = lambda v: np.array(tuple(v))
    is_head = (y > 20.5) & (z > 27.5)
    MP = np.array([tuple(p) for p, _ in mp])

    def dist_poly(Q, C):
        best = np.full(len(Q), 1e9); bt = np.zeros(len(Q))
        for i in range(len(C) - 1):
            d, t = seg_np(Q, C[i], C[i + 1])
            better = d < best
            best = np.where(better, d, best); bt = np.where(better, (i + t) / (len(C) - 1), bt)
        return best, bt
    md, mt = dist_poly(P, MP)
    near_face = is_head & (y > 23.0)
    mdc = np.full(len(P), 1e9)

    def _hz(nr):
        h_ = V(nr.x, nr.y, 0.0)
        return h_.normalized() if h_.length > 1e-4 else V(0, 1, 0)
    for dep in (0.6, 1.2, 1.8):
        MPc = np.array([tuple(p - nr * 0.9 - _hz(nr) * dep) for p, nr in mp])
        dd_, _ = dist_poly(P, MPc)
        mdc = np.minimum(mdc, dd_ - (0.0 if dep < 0.7 else 0.2))
    mouth_in = near_face & (mdc < 0.3)
    cav_d = ((x - CAV_C[0]) / (CAV_R[0] + 0.2)) ** 2 + ((y - CAV_C[1]) / (CAV_R[1] + 0.12)) ** 2 + ((z - CAV_C[2]) / (CAV_R[2] + 0.2)) ** 2
    mouth_in |= is_head & (cav_d < 1.0)
    # siyah dudak: agiz cizgisinin cevresi (onde ince, kosede kalin - Storm s4_32 siyah dis eti cizgisi)
    lipw = 0.30 + 0.10 * np.clip(mt * 2 - 1, -1, 1) ** 2
    lip = near_face & (md < lipw) & ~mouth_in
    nose = (((x / 1.35) ** 2 + ((y - 34.5) / 1.05) ** 2 + ((z - 32.6) / 1.0) ** 2) < 1.0) | \
           ((np.abs(x) < 0.08) & (y > 33.2) & (z > 31.2) & (z < 31.9))
    # --- goz yamasi + gozden kulaga siyah serit (Kurama2 / s4_32): gozun dis-ust kosesinden alin yaninda kulak tabanina, kulagin on yuzunde
    band = np.zeros(len(P), dtype=bool); sock = np.zeros(len(P), dtype=bool); earin = np.zeros(len(P), dtype=bool)
    for s, (c, n_, ax, up, sx) in eyes.items():
        d = P - A(c)
        u = d @ A(ax); v = d @ A(up); h = np.abs(d @ A(n_))
        sock |= (np.hypot(u / (EYE_W * 1.12), v / (EYE_H * 1.55)) < 1.0) & (h < 1.6)
        e0 = A(c + ax * (EYE_W * 0.7) + up * (EYE_H * 0.6))
        eb = bone["ear.%s_1" % s][1]
        e1 = A(eb + V(-0.9 * sx, 1.3, -0.6))
        e2 = A(eb.lerp(bone["ear.%s_1" % s][2], 0.35) + V(-0.6 * sx, 1.0, 0))
        dd, t = seg_np(P, e0, e1)
        band |= is_head & (dd < 0.55 + 0.45 * t) & (Nn[:, 1] > -0.2)
        dd, t = seg_np(P, e1, e2)
        band |= is_head & (dd < 1.0) & (Nn[:, 1] > -0.1)
        # kulak on yuzu siyah, kenari turuncu
        a = A(bone["ear.%s_1" % s][1]); b = A(bone["ear.%s_2" % s][2])
        dd, t = seg_np(P, a, b)
        frontish = (Nn @ A(V(-0.3 * sx, 1.0, 0.1).normalized())) > 0.15
        earin |= (dd < 2.25 * (1 - t) ** 0.9 + 0.05) & frontish & (t > 0.02) & (t < 0.9) & (z > 37.0)
    # --- renk: tek ton turuncu, alt yuzler koyu (anime govde golgesi), ust yuzler hafif acik
    col = np.array(C_OR)[None, :].repeat(len(P), 0)
    col *= (0.97 + 0.05 * vnoise(P, 0.6, 5))[:, None]
    upn = np.clip(Nn[:, 2], -1, 1)
    col = np.where((upn < -0.28 + 0.08 * np.sin(x * 2.3 + y * 1.7))[:, None], np.array(C_OR_D), col)
    hi_ = (upn > 0.55) & (vnoise(P, 0.25, 3) > 0.58)
    col = np.where(hi_[:, None], col * 0.5 + np.array(C_OR_L) * 0.5, col)
    aov = ao.reshape(-1)[pt.idx]
    t = np.clip((aov - 0.55) / 0.12, 0, 1)
    col = col * (0.82 + 0.18 * t)[:, None]
    # --- tuy cizgileri (Kurama2: ince koyu kahve tarama; govde ve kollarda kisa, kancali)
    face_keep = np.zeros(len(P), dtype=bool)
    for s, (c, n_, ax, up, sx) in eyes.items():
        face_keep |= np.linalg.norm(P - A(c), axis=1) < 3.2
    seeds_ok = ~face_keep & ~mouth_in & ~lip & ~nose & ~earin & ~band & (z > 2.0) & (Nn[:, 2] > -0.6)
    cand = np.nonzero(seeds_ok)[0]
    rng = np.random.default_rng(5); rng.shuffle(cand)
    seeds = []
    for ci in cand[:60000]:
        p = P[ci]
        md_ = 3.0 if is_head[ci] else 4.4
        ok = True
        for q in seeds[-300:]:
            if np.sum((P[q] - p) ** 2) < md_ * md_:
                ok = False; break
        if ok:
            seeds.append(ci)
    print("KU fur strokes", len(seeds))
    for ci in seeds:
        p = P[ci]; n_ = Nn[ci]
        if is_head[ci]:
            flow = V(0, -1, 0.15); sc = 0.55
        elif z[ci] < 18:
            flow = V(0, 0, -1); sc = 0.7
        else:
            flow = V(0, -1, -0.2); sc = 1.0
        flow = Quaternion(Vector(n_), rnd.uniform(-0.5, 0.5)) @ flow
        L = rnd.uniform(2.2, 4.2) * sc; W = rnd.uniform(0.05, 0.08) * max(sc, 0.7)
        nlines = rnd.choice((1, 2, 2, 3))
        st = []
        for k in range(nlines):
            ox = (k - (nlines - 1) / 2) * 0.55 * sc
            bend = rnd.uniform(-0.25, 0.25)
            st.append(([(ox + L * bend * math.sin(j / 8 * math.pi * 0.8), -L / 2 + L * j / 8 + 0.3 * k * sc) for j in range(9)], W))
        pt.stamp(tuple(p), tuple(n_), tuple(flow), st, [], depth=1.6, taper=0.7)
    # yuz: burun koprusu hirlama kirisiklari + kas arasi + goz alti cizgileri (s4_32)
    def stripe(c0, view, flow, L, W, bend=0.08, seed=0, depth=1.4):
        hit = bvh_pre.ray_cast(c0 + view * 8, -view, 20)
        if hit[0] is None:
            return
        r_ = random.Random(seed)
        pts = [(L * bend * math.sin(j / 10 * math.pi) * (1 if r_.random() < 0.5 else -1), -L / 2 + L * j / 10) for j in range(11)]
        pt.stamp(tuple(hit[0]), tuple(hit[1]), tuple(flow), [(pts, W)], [], depth=depth, taper=0.7)
    for sx in (1, -1):
        for k in range(3):
            stripe(V(sx * 0.9, 29.4 + 1.0 * k, 34.6 - 0.25 * k), V(0, 0.3, 1).normalized(), V(1, 0.15 * sx * 0, 0.05 * sx), 1.6, 0.1, bend=0.2, seed=40 + k)
        stripe(V(sx * 0.4, 26.0, 37.4), V(0, 0.5, 1).normalized(), V(0.25 * sx, -0.2, 1), 2.2, 0.11, bend=0.1, seed=50)
        stripe(V(sx * 1.6, 26.6, 37.2), V(0, 0.4, 1).normalized(), V(0.6 * sx, -0.3, 1), 1.8, 0.1, bend=0.1, seed=51)
    col = col * (1 - 0.85 * np.clip(pt.mark, 0, 1))[:, None] + np.array(C_FUR) * 0.85 * np.clip(pt.mark, 0, 1)[:, None]
    blk = band | earin | lip
    col = np.where(blk[:, None], np.array(C_INK), col)
    col = np.where((sock & ~blk)[:, None], np.array(C_INK), col)
    col = np.where(nose[:, None], np.array(C_INK), col)
    col = np.where(mouth_in[:, None], np.array(C_MOUTH), col)
    col = np.where((mouth_in & (md < 0.7))[:, None], np.array((0.08, 0.02, 0.03)), col)
    img = np.zeros((TEX * TEX, 4), dtype=np.float32); img[:, 3] = 1
    img[:, :3] = np.array(C_OR)
    img[pt.idx, :3] = np.clip(col, 0, 1)
    p = os.path.join(TMP, "tex", "kurama_body.png")
    S.save_png(p, img.reshape(TEX, TEX, 4))
    return p


def mat_img(name, path, emit=0.0, rough=0.9):
    m = S.mat_img(name, path, rough)
    if emit > 0:
        nt = m.node_tree; b = nt.nodes["Principled BSDF"]
        n = [l.from_node for l in nt.links if l.to_socket == b.inputs["Base Color"]][0]
        nt.links.new(n.outputs["Color"], b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = emit
    return m


# ====================================================================== kuyruk agi (UV: u cevre, v boy)
NR_T = 22


def build_tails(gcol):
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("UVMap")
    info = []
    for ti, t in enumerate(TAILS):
        c = Curve(tail_ctrl(ti))
        L = c.L
        s0 = 0.5
        ns = 46
        svals = [s0 + (L - s0) * (i / (ns - 1)) ** 0.95 for i in range(ns)]
        rings = []
        v0 = len(bm.verts)
        for s in svals:
            ce = c.at(s); Tg = c.tan(s)
            ref = V(0, 0, 1) if abs(Tg.z) < 0.9 else V(0, -1, 0)
            N1 = (ref - Tg * ref.dot(Tg)).normalized(); B1 = Tg.cross(N1)
            r0 = tail_radius(s / L)
            ring = []
            for j in range(NR_T):
                a = 2 * math.pi * j / NR_T
                # sivri tuy kenari: her 2. kosede disa cikinti + boy boyunca kayan dalga (anime tuy siluet)
                saw = 1.0 + (0.05 if j % 2 == 0 else -0.02) * (0.6 + 0.4 * math.sin(s * 0.9 + j * 1.7)) * min(1.0, s / 6.0)
                ring.append(bm.verts.new(ce + (N1 * math.cos(a) + B1 * math.sin(a)) * r0 * saw))
            rings.append(ring)
        for i in range(ns - 1):
            for j in range(NR_T):
                j2 = (j + 1) % NR_T
                f = bm.faces.new((rings[i][j], rings[i][j2], rings[i + 1][j2], rings[i + 1][j]))
                u0 = j / NR_T; u1 = (j + 1) / NR_T
                for lp, uv in zip(f.loops, ((u0, svals[i] / L), (u1, svals[i] / L), (u1, svals[i + 1] / L), (u0, svals[i + 1] / L))):
                    lp[uvl].uv = uv
        tip = bm.verts.new(c.at(L) + c.tan(L) * 1.2)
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
    o = G.obj_from_bm("Kurama_tails", bm, (), gcol)
    for p in o.data.polygons:
        p.use_smooth = True
    o.data.materials.append(mat_img("M_kurama_tail", paint_tail(), emit=0.3))
    print("KU tails tris", sum(len(p.vertices) - 2 for p in o.data.polygons))
    return o, info


def paint_tail():
    """kuyruk: turuncu, alt yari koyu, boy boyunca kivrik koyu kahve tuy cizgileri, uca dogru biraz acik"""
    import numpy as np
    T_ = 1024
    uu, vv = np.meshgrid((np.arange(T_) + 0.5) / T_, (np.arange(T_) + 0.5) / T_)
    th = uu * 2 * math.pi
    P3 = np.stack([np.cos(th) * 4, np.sin(th) * 4, vv * 50], -1).reshape(-1, 3)
    nz = S.vnoise(P3, 0.2, 7).reshape(T_, T_)
    up = np.cos(th)
    col = np.ones((T_, T_, 3)) * np.array(C_OR) * (0.96 + 0.08 * nz)[..., None]
    shade = (up < -0.3 + 0.1 * np.sin(vv * 60)).astype(float)
    col = col * (1 - shade[..., None]) + np.array(C_OR_D) * shade[..., None]
    hi = (up > 0.55) & (nz > 0.55)
    col = np.where(hi[..., None], col * 0.45 + np.array(C_OR_L) * 0.55, col)
    rnd = random.Random(33)
    mk = np.zeros((T_, T_))
    for k in range(130):
        u0 = rnd.random(); v0_ = rnd.uniform(0.03, 0.9); ln = rnd.uniform(0.04, 0.09); w = rnd.uniform(0.003, 0.006)
        wav = rnd.uniform(-0.015, 0.015)
        tt = (vv - v0_) / ln
        cen = u0 + wav * np.sin(tt * 3.0)
        du = np.abs(((uu - cen + 0.5) % 1.0) - 0.5)
        hw = w * np.clip(tt * 3, 0, 1) ** 0.4 * np.clip(1 - tt, 0, 1) ** 0.6
        mk = np.maximum(mk, ((tt >= 0) & (tt <= 1) & (du < hw)) * 1.0)
    col = col * (1 - 0.85 * mk[..., None]) + np.array(C_FUR) * 0.85 * mk[..., None]
    img = np.ones((T_, T_, 4), dtype=np.float32); img[..., :3] = np.clip(col, 0, 1)
    p = os.path.join(TMP, "tex", "kurama_tail.png")
    S.save_png(p, img)
    return p


# ====================================================================== yuz parcalari: goz, dis sirasi + tirnaklar, agiz ici
def eye_shape(u, v):
    """u -1 ic .. +1 dis, v -1 alt .. +1 ust -> goz duzleminde (X, Y). Ofkeli cekik badem: ic kose asagi sivri, dis kose yukari kivrik."""
    import numpy as np
    u = np.asarray(u, dtype=float); v = np.asarray(v, dtype=float)
    env = np.maximum(0.0, 1 - u * u) ** 0.55
    top = EYE_H * env * (0.40 + 0.60 * (u + 1) / 2)
    bot = EYE_H * 0.70 * env
    droop = -EYE_H * 0.55 * np.maximum(0.0, -u) ** 1.7
    lift = EYE_H * 0.40 * np.maximum(0.0, u) ** 2.0
    Y = np.where(v >= 0, v * top, v * bot) + droop + lift
    return u * EYE_W, Y


EYE_LID_TOP = 0.62
EYE_LID_BOT = -0.75
EYE_OPEN_U = 0.84


def tex_eyes():
    """Storm 4 s4_32: acik sari-beyaz goz aki, kirmizi iris (koyu kirmizi kenar), dikey yarik siyah bebek; kalin siyah ust kapak irisi keser"""
    import numpy as np
    W_, H_ = 512, 256
    yy, xx = np.meshgrid((np.arange(H_) + 0.5) / H_, (np.arange(W_) + 0.5) / W_, indexing='ij')
    img = np.ones((H_, W_, 4), dtype=np.float32)
    uu = np.clip((xx - 0.5) / 0.48, -1, 1); vv = np.clip((yy - 0.5) / 0.48, -1, 1)
    X, Y = eye_shape(uu, vv)
    open_ = (np.abs(uu) < EYE_OPEN_U) & (vv < EYE_LID_TOP - 0.20 * np.clip(-uu, 0, 1)) & (vv > EYE_LID_BOT)
    c = np.ones((H_, W_, 3)) * np.array((1.0, 0.96, 0.84))
    ix, iy, ir = 0.02 * EYE_W, -0.02 * EYE_H, 0.58 * EYE_H
    d = np.hypot(X - ix, Y - iy)
    c = np.where((d < ir)[..., None], np.array((0.92, 0.10, 0.10)), c)
    c = np.where((d < ir * 0.55)[..., None], np.array((1.0, 0.30, 0.22)), c)
    c = np.where(((d < ir) & (d > ir * 0.84))[..., None], np.array((0.40, 0.02, 0.04)), c)
    pup = (np.abs(X - ix) < 0.10 * EYE_H * np.sqrt(np.clip(1 - ((Y - iy) / (ir * 0.95)) ** 2, 0, 1))) & (d < ir)
    c = np.where(pup[..., None], np.array(C_INK), c)
    hl = np.hypot(X - (ix + 0.32 * ir), Y - (iy + 0.34 * ir)) < 0.12 * EYE_H
    c = np.where((hl & open_)[..., None], np.array((1, 1, 1)), c)
    sh = open_ & (vv > EYE_LID_TOP - 0.30 - 0.20 * np.clip(-uu, 0, 1))
    c = np.where(sh[..., None], c * 0.6, c)
    c = np.where((~open_)[..., None], np.array(C_INK), c)
    img[..., :3] = c
    p = os.path.join(TMP, "tex", "kurama_eyes.png"); S.save_png(p, img)
    return p


def tex_fang():
    """sol yari: dis (beyaz, kok gri-krem); sag yari: pence (beyaz-gri, ucta acik, kokte koyu gri)"""
    import numpy as np
    T_ = 64
    v, u = np.meshgrid((np.arange(T_) + 0.5) / T_, (np.arange(T_) + 0.5) / T_, indexing='ij')
    col = np.ones((T_, T_, 3)) * np.array((0.98, 0.97, 0.92))
    col = np.where((v < 0.25)[..., None], np.array((0.82, 0.80, 0.74)), col)
    col = np.where(((u > 0.3) & (u < 0.48) & (v > 0.3))[..., None], np.array((0.90, 0.90, 0.86)), col)
    cl = u >= 0.5
    col = np.where(cl[..., None], np.array((0.88, 0.89, 0.92)), col)
    col = np.where((cl & (v < 0.3))[..., None], np.array((0.55, 0.55, 0.6)), col)
    col = np.where((cl & (np.abs(u - 0.62) < 0.04) & (v > 0.3))[..., None], np.array((1.0, 1.0, 1.0)), col)
    img = np.ones((T_, T_, 4), dtype=np.float32); img[..., :3] = col
    p = os.path.join(TMP, "tex", "kurama_fangs.png"); S.save_png(p, img)
    return p


def tex_mouth():
    import numpy as np
    T_ = 64
    v, u = np.meshgrid((np.arange(T_) + 0.5) / T_, (np.arange(T_) + 0.5) / T_, indexing='ij')
    col = np.where((u < 0.5)[..., None], np.array(C_MOUTH), np.array((0.80, 0.30, 0.34)))
    col = np.where(((u >= 0.5) & (np.abs(u - 0.75) < 0.02))[..., None], np.array((0.5, 0.12, 0.16)), col)
    img = np.ones((T_, T_, 4), dtype=np.float32); img[..., :3] = col
    p = os.path.join(TMP, "tex", "kurama_mouth.png"); S.save_png(p, img)
    return p


def cone_into(bm, uvl, root, tip_dir, ln, wd, curve_dir=None, curve=0.0, ring=8, n=5, flat=1.0, side=None):
    d = tip_dir.normalized()
    ref = side if side is not None else (V(0, 0, 1) if abs(d.z) < 0.9 else V(1, 0, 0))
    a = (ref - d * ref.dot(d)).normalized(); b = d.cross(a)
    rings = []
    for i in range(n):
        t = i / n
        c = root + d * ln * t + (curve_dir * (curve * ln * t * t) if curve_dir is not None else V(0, 0, 0))
        r = wd * (1 - t) ** 0.9
        rings.append([bm.verts.new(c + (a * math.cos(2 * math.pi * j / ring) + b * flat * math.sin(2 * math.pi * j / ring)) * r) for j in range(ring)])
    tipv = bm.verts.new(root + d * ln + (curve_dir * (curve * ln) if curve_dir is not None else V(0, 0, 0)))
    for i in range(n - 1):
        for j in range(ring):
            j2 = (j + 1) % ring
            f = bm.faces.new((rings[i][j], rings[i][j2], rings[i + 1][j2], rings[i + 1][j]))
            for lp, uv in zip(f.loops, ((j / ring, i / n), (j2 / ring, i / n), (j2 / ring, (i + 1) / n), (j / ring, (i + 1) / n))):
                lp[uvl].uv = uv
    for j in range(ring):
        j2 = (j + 1) % ring
        f = bm.faces.new((rings[-1][j], rings[-1][j2], tipv))
        for lp, uv in zip(f.loops, ((j / ring, (n - 1) / n), (j2 / ring, (n - 1) / n), (0.5, 1.0))):
            lp[uvl].uv = uv
    cap = bm.faces.new(list(reversed(rings[0])))
    for lp in cap.loops:
        lp[uvl].uv = (0.5, 0.0)
    return ring * n + 1


def build_face_parts(gcol, bvh, mp, eyes, bdef):
    out = []
    bone = {b[0]: b for b in bdef}
    # --- gozler
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap")
    for s, (c, n_, ax, up, sx) in eyes.items():
        nu, nv = 28, 14
        grid = []; prm = {}
        for j in range(nv + 1):
            row = []
            for i in range(nu + 1):
                u = -1 + 2 * i / nu; v = -1 + 2 * j / nv
                X, Y = eye_shape(u, v)
                p0 = c + ax * float(X) + up * float(Y)
                hit = bvh.ray_cast(p0 + n_ * 3.0, -n_, 6.0)
                p = (hit[0] + hit[1].normalized() * 0.1) if hit[0] is not None else p0
                vt = bm.verts.new(p); prm[vt] = (u, v)
                row.append(vt)
            grid.append(row)
        for j in range(nv):
            for i in range(nu):
                f = bm.faces.new((grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]) if sx < 0 else
                                 (grid[j][i + 1], grid[j][i], grid[j + 1][i], grid[j + 1][i + 1]))
                f.smooth = True
                for lp in f.loops:
                    uu, vv_ = prm[lp.vert]
                    lp[uvl].uv = (0.5 + uu * 0.48, 0.5 + vv_ * 0.48)
    me = bpy.data.meshes.new("Kurama_eyes"); bm.to_mesh(me); bm.free()
    eo = bpy.data.objects.new("Kurama_eyes", me); gcol.objects.link(eo)
    me.materials.append(mat_img("M_kurama_eyes", tex_eyes(), emit=0.8))
    out.append((eo, "head"))
    # --- dis sirasi (sirit: kapali agizda da gorunur, siyah dudak ustunde) + pence tirnaklari
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap")
    ranges = []; n0 = 0
    mpt = mouth_path(bvh, 31)
    M = len(mpt)
    upv = V(0, 0, 1)
    for i, (p, nr) in enumerate(mpt):
        u = -1 + 2 * i / (M - 1); a = abs(u)
        if a > 0.93:
            continue
        canine = abs(a - 0.2) < 0.04
        outw = (V(nr.x, nr.y, 0).normalized() if V(nr.x, nr.y, 0).length > 1e-3 else V(0, 1, 0))
        ln = (2.2 if canine else 1.2 - 0.4 * a); wd = (0.46 if canine else 0.34 - 0.08 * a)
        root = p + upv * 0.42 - outw * 0.25
        k = cone_into(bm, uvl, root, (-upv + outw * 0.32).normalized(), ln, wd, outw, 0.08, flat=0.55, side=V(-outw.y, outw.x, 0))
        ranges.append((n0, n0 + k, "head")); n0 += k
        if i % 2 == 0 or canine:
            root = p - upv * 0.42 - outw * 0.25
            k = cone_into(bm, uvl, root, (upv + outw * 0.32).normalized(), ln * 0.85, wd * 0.95, outw, 0.06, flat=0.55, side=V(-outw.y, outw.x, 0))
            ranges.append((n0, n0 + k, "jaw")); n0 += k
    bm.verts.index_update(); claw_v0 = len(bm.verts)
    for s, sx in (("R", 1), ("L", -1)):
        for i in range(1, 5):
            nb = "finger%d_2.%s" % (i, s)
            a, b_ = bone[nb][1], bone[nb][2]
            d = (b_ - a).normalized()
            k = cone_into(bm, uvl, b_ - d * 0.35 + V(0, 0, 0.25), (d + V(0, 0, -0.35)).normalized(), 2.0, 0.5, V(0, 0, -1), 0.45, flat=0.75)
            ranges.append((n0, n0 + k, nb)); n0 += k
        nb = "thumb_2." + s
        a, b_ = bone[nb][1], bone[nb][2]; d = (b_ - a).normalized()
        k = cone_into(bm, uvl, b_ - d * 0.3 + V(0, 0, 0.2), (d + V(0, 0, -0.3)).normalized(), 1.6, 0.42, V(0, 0, -1), 0.4, flat=0.75)
        ranges.append((n0, n0 + k, nb)); n0 += k
        hx_ = bone["toe." + s][1].x
        for j, ox in enumerate(HTOES):
            root = V(hx_ + ox * sx, -8.2 - 0.35 * abs(ox) ** 1.2 + 1.0, 1.4)
            k = cone_into(bm, uvl, root, V(ox * sx * 0.05, 1, -0.25), 1.6, 0.4, V(0, 0, -1), 0.45, flat=0.75)
            ranges.append((n0, n0 + k, "toe." + s)); n0 += k
    bm.verts.index_update()
    for f_ in bm.faces:
        isc = f_.verts[0].index >= claw_v0
        for lp in f_.loops:
            u_, v_ = lp[uvl].uv
            lp[uvl].uv = ((0.5 + 0.5 * u_) if isc else 0.5 * u_, v_)
    me = bpy.data.meshes.new("Kurama_fangs"); bm.to_mesh(me); bm.free()
    fo = bpy.data.objects.new("Kurama_fangs", me); gcol.objects.link(fo)
    for p_ in me.polygons:
        p_.use_smooth = True
    me.materials.append(mat_img("M_kurama_fangs", tex_fang(), emit=0.3))
    out.append((fo, ranges))
    # --- agiz ici: ust kubbe (bas) + alt kase (cene) + dil
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap")
    ranges = []
    zc = sum(p.z for p, _ in mp) / len(mp)
    for (cz, rz, bn, sgn) in ((CAV_C[2] + 0.1, 1.2, "head", 1), (CAV_C[2] - 0.1, 1.3, "jaw", -1)):
        k0 = len(bm.verts)
        nu, nv = 20, 6
        grid = []
        for j in range(nv + 1):
            v = j / nv
            row = []
            for i in range(nu + 1):
                a = math.pi * i / nu
                rx = 1.9 * math.cos(v * math.pi / 2 * 0.95); ry = 4.6 * math.cos(v * math.pi / 2 * 0.95)
                row.append(bm.verts.new(V(-math.cos(a) * rx, CAV_C[1] - 0.6 + math.sin(a) * ry, cz + sgn * rz * math.sin(v * math.pi / 2))))
            grid.append(row)
        for j in range(nv):
            for i in range(nu):
                q = (grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i])
                f = bm.faces.new(q if sgn < 0 else tuple(reversed(q)))
                for lp in f.loops:
                    lp[uvl].uv = (0.25, 0.5)
        ranges.append((k0, len(bm.verts), bn))
    k0 = len(bm.verts)
    tm = G.ellipsoid("_tg", V(0, CAV_C[1], CAV_C[2] - 0.5), (1.2, 3.4, 0.35), seg=20)
    tbm = bmesh.new(); tbm.from_mesh(tm.data)
    vmap = {v: bm.verts.new(v.co) for v in tbm.verts}
    for f in tbm.faces:
        nf = bm.faces.new([vmap[v] for v in f.verts])
        for lp in nf.loops:
            lp[uvl].uv = (0.6 + 0.3 * ((lp.vert.co.x + 2) / 4), 0.5)
    tbm.free(); bpy.data.objects.remove(tm)
    ranges.append((k0, len(bm.verts), "jaw"))
    me = bpy.data.meshes.new("Kurama_mouth"); bm.to_mesh(me); bm.free()
    mo = bpy.data.objects.new("Kurama_mouth", me); gcol.objects.link(mo)
    me.materials.append(mat_img("M_kurama_mouth", tex_mouth()))
    out.append((mo, ranges))
    return out


# ====================================================================== deri
_KD = {}


def _slot_kd(mp):
    key = id(mp)
    if key not in _KD:
        from mathutils.kdtree import KDTree
        pts = []
        for i in range(len(mp) - 1):
            (p0, n0), (p1, n1) = mp[i], mp[i + 1]
            for k in range(6):
                t = k / 6
                pp = p0.lerp(p1, t); nn = n0.lerp(n1, t).normalized()
                c0 = pp - nn * 0.9
                hz = V(nn.x, nn.y, 0.0)
                hz = hz.normalized() if hz.length > 1e-4 else V(0, 1, 0)
                for dep in (-1.0, -0.5, 0.0, 0.5, 1.0, 1.5, 2.0, 2.4, 3.0):
                    pts.append(c0 - hz * dep)
        pts.append(mp[-1][0])
        kd = KDTree(len(pts))
        for i, q in enumerate(pts):
            kd.insert(q, i)
        kd.balance()
        _KD[key] = kd
    return _KD[key]


MZ = (4.9, 24.0, 27.6, 33.6)      # agiz bolgesi: |x| <, y >, z araligi


def jaw_frac(p, mp):
    if abs(p.x) > MZ[0] or p.y < MZ[1] or p.z < MZ[2] or p.z > MZ[3]:
        return 0.0
    kd = _slot_kd(mp)
    q, _, _ = kd.find(p)
    t = min(1.0, max(0.0, (q.z - p.z + 0.05) / 0.2))
    side = min(1.0, max(0.0, (MZ[0] - abs(p.x)) / 1.4))
    back = min(1.0, max(0.0, (p.y - MZ[1]) / 2.0))
    return t * side * back


def skin_body(body, arm, parts, bdef, mp):
    bone = {b[0]: b for b in bdef}
    bv = []
    for o, bones, fall in parts:
        bv.append((BVHTree.FromPolygons([v.co for v in o.data.vertices], [p.vertices for p in o.data.polygons]), bones, fall))
    vg = {n: body.vertex_groups.new(name=n) for n, *_ in bdef}
    for v in body.data.vertices:
        p = v.co
        ds = []
        for b_, bones, fall in bv:
            r = b_.find_nearest(p, 6.0)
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
                bd = [(S.seg_dist(p, bone[b][1], bone[b][2]), b) for b in bones]
                bmn = min(x for x, _ in bd)
                sub = {b: math.exp(-(x - bmn) / fall) for x, b in bd}
                s_ = sum(sub.values()); sub = {k: w / s_ for k, w in sub.items()}
            for b, w in sub.items():
                acc[b] = acc.get(b, 0.0) + wp * w
        hw = acc.get("head", 0.0) + acc.get("jaw", 0.0)
        if hw > 0 and (abs(p.x) < MZ[0] and p.y > MZ[1] and MZ[2] < p.z < MZ[3]):
            j = jaw_frac(p, mp)
            acc["jaw"] = hw * j; acc["head"] = hw * (1 - j)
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
        L = c.L; s0b = 2.0; seg = (L - s0b) / N_TAIL
        for k in range(N_TAIL):
            gs[(t, k)] = o.vertex_groups.new(name="tail_%s_%02d" % (t, k + 1))
        for i in range(v0, v1):
            if i == tip:
                s = L
            elif i == cv:
                s = svals[0]
            else:
                s = svals[(i - v0) // NR_T]
            f = (s - s0b) / seg - 0.5
            k0 = int(math.floor(f)); tt = f - k0
            ws = {}
            for k, w in ((k0, 1 - tt), (k0 + 1, tt)):
                k = max(0, min(N_TAIL - 1, k))
                ws[k] = ws.get(k, 0) + w
            hipw = max(0.0, min(1.0, (4.0 - s) / 4.0)) * 0.8
            for k, w in ws.items():
                if w * (1 - hipw) > 0.01:
                    gs[(t, k)].add([i], w * (1 - hipw), 'REPLACE')
            if hipw > 0.01:
                gh.add([i], hipw, 'REPLACE')
    md = o.modifiers.new("Armature", 'ARMATURE'); md.object = arm
    o.parent = arm


def skin_rigid(o, arm, spec):
    if isinstance(spec, list):
        for n0, n1, bn in spec:
            g = o.vertex_groups.get(bn) or o.vertex_groups.new(name=bn)
            g.add(list(range(n0, n1)), 1.0, 'REPLACE')
    else:
        g = o.vertex_groups.new(name=spec)
        g.add([v.index for v in o.data.vertices], 1.0, 'REPLACE')
    md = o.modifiers.new("Armature", 'ARMATURE'); md.object = arm
    o.parent = arm


# ====================================================================== oran: bas iri + alcak-onde (Kurama2: bas dirseklerin arasinda asagida)
HEAD_SET = ("head", "jaw", "mouth", "head_top", "ear.R_1", "ear.R_2", "ear.L_1", "ear.L_2")
HEAD_PIVOT = (0.0, 21.5, 33.6)
HEAD_S = 1.16
HEAD_D = (0.0, 1.6, -5.2)
NECK_Y0, NECK_Y1 = 12.0, 21.5


def _sm(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def _xf(p, wh=1.0):
    c = V(*HEAD_PIVOT)
    return p + ((p - c) * (HEAD_S - 1.0) + V(*HEAD_D)) * wh


def reproportion(gcol, arm, bdef):
    for o in gcol.objects:
        if o.type != 'MESH':
            continue
        hidx = {o.vertex_groups[n].index for n in HEAD_SET if n in o.vertex_groups}
        nidx = {o.vertex_groups[n].index for n in ("neck_01", "neck_02") if n in o.vertex_groups}
        for v in o.data.vertices:
            w = sum(g.weight for g in v.groups if g.group in hidx)
            w += sum(g.weight for g in v.groups if g.group in nidx) * _sm((v.co.y - NECK_Y0) / (NECK_Y1 - NECK_Y0))
            v.co = _xf(v.co.copy(), min(1.0, w))
        o.data.update()

    def bw(name, p):
        if name in HEAD_SET:
            return 1.0
        if name.startswith("neck_"):
            return _sm((p.y - NECK_Y0) / (NECK_Y1 - NECK_Y0))
        return 0.0
    bpy.context.view_layer.objects.active = arm
    for ob in bpy.context.view_layer.objects:
        ob.select_set(ob == arm)
    bpy.ops.object.mode_set(mode='EDIT')
    for eb in arm.data.edit_bones:
        h, t = _xf(eb.head.copy(), bw(eb.name, eb.head)), _xf(eb.tail.copy(), bw(eb.name, eb.tail))
        eb.head = h; eb.tail = t
    bpy.ops.object.mode_set(mode='OBJECT')
    return [(b[0], _xf(b[1].copy(), bw(b[0], b[1])), _xf(b[2].copy(), bw(b[0], b[2]))) + tuple(b[3:]) for b in bdef]


# ====================================================================== animasyon
if HAVE_BPY:
    qx, qy, qz, ss, curve, K, merge = S.qx, S.qy, S.qz, S.ss, S.curve, S.K, S.merge
REST = {}
TAIL_DIR = {}     # kuyruk -> (yatay yon, kaldirma ekseni)


def pose_from(rig, o, t_sec):
    """o: parametre sozlugu -> (R, Tr, S). On kol (bilek) + arka bacak (topuk) dunya hedefli IK; verilmezse dinlenme yerinde = kaymaz."""
    R, Tr, Sc = {}, {}, {}
    g = lambda k, d=0.0: o.get(k, d)
    R["hips"] = qz(g("yaw")) @ qx(g("pitch")) @ qy(g("roll"))
    bend, side, tw = g("bend"), g("side"), g("twist")
    R["spine_01"] = qx(bend * 0.3) @ qz(side * 0.3) @ qy(tw * 0.3)
    R["spine_02"] = qx(bend * 0.35 + g("breathe") * 0.3) @ qz(side * 0.35) @ qy(tw * 0.35)
    R["chest"] = qx(bend * 0.35 + g("breathe") * 0.5 + g("chest_p")) @ qz(side * 0.35) @ qy(tw * 0.35 + g("chest_roll"))
    nk = g("neck"); hd = g("head")
    R["neck_01"] = qx(nk * 0.5) @ qz(g("neck_yaw") * 0.5)
    R["neck_02"] = qx(nk * 0.5) @ qz(g("neck_yaw") * 0.5)
    R["head"] = qx(hd) @ qz(g("head_yaw")) @ qy(g("head_roll"))
    R["jaw"] = qx(-g("jaw", 0.0))
    Tr["hips"] = V(g("hx"), g("hy"), g("hz"))
    cs = 1.0 + g("swell")
    Sc["chest"] = V(cs, cs, cs)
    bl = 1.0 + 0.10 * g("belly")
    Sc["belly"] = V(bl, bl, bl)
    for s_ in ("R", "L"):
        Sc["clavicle." + s_] = V(1.0 / cs, 1.0 / cs, 1.0 / cs)
    for s, sx in (("R", 1), ("L", -1)):
        eb = g("ears_back")
        R["ear.%s_1" % s] = qx(-eb) @ qy(sx * g("ear_flick_" + s)) @ qz(-sx * g("ears_out"))
        R["ear.%s_2" % s] = qx(-eb * 0.4)
    # dokuz kuyruk: her biri kendi yelpaze yonunde kalkar (kaldirma ekseni = yatay yon x Z), yana acilir (Z), dalga
    tp_all, ty_all, spr, tw_, tf = g("tail_pitch"), g("tail_yaw"), g("tail_spread"), g("tail_wave", 4.0), g("tail_freq", 0.25)
    for i, t in enumerate(TAILS):
        dh, lax = TAIL_DIR[t]
        a = tail_phi(i) / 80.0
        tp = tp_all + g("tp_" + t); ty = ty_all + spr * a + g("ty_" + t)
        for k in range(N_TAIL):
            ph = 2 * math.pi * (tf * t_sec) - k * 0.5 + i * 1.3
            wk = 1.8 if k < 4 else 0.55
            lift = tp / N_TAIL * wk - g("tail_curl") * (k / N_TAIL) + 0.5 * tw_ * math.cos(ph * 0.8) * (k / N_TAIL)
            yaw = ty / N_TAIL * wk + tw_ * math.sin(ph) * (0.3 + k / N_TAIL)
            R["tail_%s_%02d" % (t, k + 1)] = qz(yaw) @ Quaternion(lax, math.radians(lift))
    fol = g("follow")
    hip_off = V(g("hx"), g("hy"), g("hz") if g("follow_neg") > 0.5 else max(0.0, g("hz"))) * fol
    for s, sx in (("R", 1), ("L", -1)):
        R["clavicle." + s] = qy(-sx * g("shrug_" + s, g("shrug"))) @ qz(sx * g("clav_fwd_" + s, 0.0))
        wik = min(1.0, max(0.0, g("fik_" + s, 1.0)))
        if wik > 0.001:
            tgt = REST["wrist." + s] + V(g("fx_" + s), g("fy_" + s), g("fz_" + s)) + hip_off
            rig.ik2(R, Tr, "upper_arm." + s, "forearm." + s, tgt, V(sx * 1.0, -0.55 + g("pole_y_" + s), 0.15 + g("pole_z_" + s)))
            rig.orient(R, Tr, "hand." + s, qz(sx * g("fyaw_" + s)) @ qx(g("fp_" + s)) @ qy(sx * g("froll_" + s)))
        if wik < 0.999:
            fk_ = {"upper_arm." + s: qx(g("ua_" + s)) @ qz(sx * g("uaz_" + s)) @ qy(sx * g("uay_" + s)),
                   "forearm." + s: qx(g("fa_" + s)) @ qz(sx * g("faz_" + s)), "hand." + s: qx(g("fp_" + s)) @ qy(sx * g("froll_" + s))}
            for b_, q_ in fk_.items():
                R[b_] = q_.slerp(R[b_], wik) if wik > 0.001 else q_
        c = g("curl_" + s, g("curl", 0.0))
        for i in range(1, 5):
            R["finger%d_1.%s" % (i, s)] = qx(-c * 0.6) @ qz(sx * (i - 2.5) * g("spread", 0.0))
            R["finger%d_2.%s" % (i, s)] = qx(-c * 0.9)
        R["thumb_1." + s] = qz(-sx * c * 0.35)
        R["thumb_2." + s] = qx(-c * 0.5)
    for s, sx in (("R", 1), ("L", -1)):
        if g("bik_" + s, 1.0) > 0.5:
            tgt = REST["hock." + s] + V(g("bx_" + s), g("by_" + s), g("bz_" + s)) + hip_off
            rig.ik2(R, Tr, "thigh." + s, "shin." + s, tgt, V(sx * 0.35, 1, 0.05))
            rig.orient(R, Tr, "foot." + s, qz(sx * g("byaw_" + s)) @ qx(g("bp_" + s)))
        else:
            R["thigh." + s] = qx(g("th_" + s)) @ qy(sx * g("thy_" + s))
            R["shin." + s] = qx(g("sh_" + s))
            R["foot." + s] = qx(g("bp_" + s))
        R["toe." + s] = qx(g("toe_" + s))
    return R, Tr, Sc


def chains():
    ch = [(["tail_%s_%02d" % (t, k + 1) for k in range(N_TAIL)], 0.16, 0.85) for t in TAILS]
    for s in ("R", "L"):
        ch.append((["ear.%s_1" % s, "ear.%s_2" % s], 0.5, 0.78))
    return ch


TAIL_R_END = {}


def sim_and_key(rig, frames, loop, ground=True):
    """ikincil hareket: kuyruk / kulak zincirleri yayli verlet + kuyruklar yerin altina girmez"""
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
                    dv = pts[i] - pts[i - 1]
                    if dv.length > 1e-7:
                        pts[i] = pts[i - 1] + dv.normalized() * rig.len[ch[i - 1]]
                    if ground and ch[0].startswith("tail"):
                        rmin = TAIL_R_END.get(i, 1.0) + 0.25
                        if pts[i].z < rmin:
                            pts[i].z = rmin
                            dv = pts[i] - pts[i - 1]
                            pts[i] = pts[i - 1] + dv.normalized() * rig.len[ch[i - 1]]
                prv[0] = pts[0].copy()
            if ps == passes - 1:
                for ci, (ch, _, _) in enumerate(CH):
                    pts = state[ci][0]
                    for i, b in enumerate(ch):
                        rig.aim(R, Tr, b, pts[i + 1] - pts[i])
                rig.key(R, Tr, f, Sc)


ACT_INFO = {}
FEET = (("RF", "hand.R", "finger2_2.R"), ("LF", "hand.L", "finger2_2.L"), ("RH", "foot.R", "toe.R"), ("LH", "foot.L", "toe.L"))


def foot_heights(rig, frames):
    out = {k: [] for k, _, _ in FEET}
    for R, Tr, Sc in frames:
        M = rig.fk(R, Tr)
        for k, b, tb in FEET:
            ball = M[b] @ V(0, rig.len[b], 0)
            tip = M[tb] @ V(0, rig.len[tb], 0)
            out[k].append((round(ball.z - REST["ball_z." + b], 3), round(tip.z - REST["tip_z." + tb], 3)))
    return out


# ---------------------------------------------------------------- yer siniri: deri orneklerinin en alti olculur, batan kisim kaldirilir
NO_GROUND = ("death", "extract", "kneel", "summon")
GROUND_FLOOR = -0.35
PROBES = {}
LEG_PAW = {}
LEG_UP = {}
GROUND_LOG = {}
GROUND_WHY = []


def build_probes(rig):
    import numpy as np
    objs = [bpy.data.objects["Kurama_body"], bpy.data.objects["Kurama_fangs"]]
    acc = {}
    for o in objs:
        names = {g.index: g.name for g in o.vertex_groups}
        for v in o.data.vertices:
            best, bw = None, 0.0
            for g in v.groups:
                nm = names[g.group]
                if nm in rig.rest and g.weight > bw:
                    best, bw = nm, g.weight
            if best is None or best.startswith("tail_") or best.startswith("ear"):
                continue
            if o.name == "Kurama_body" and v.co.z > 14.0 and (v.index % 7):
                continue
            acc.setdefault(best, []).append((v.co.x, v.co.y, v.co.z, 1.0))
    for b, pts in acc.items():
        PROBES[b] = (np.array(pts).T, np.array(rig.rest[b].inverted()))
    for s in ("R", "L"):
        LEG_PAW["F" + s] = tuple(["hand." + s, "thumb_1." + s, "thumb_2." + s] + ["finger%d_%d.%s" % (i, j, s) for i in range(1, 5) for j in (1, 2)])
        LEG_UP["F" + s] = ("clavicle." + s, "upper_arm." + s, "forearm." + s)
        LEG_PAW["H" + s] = ("foot." + s, "toe." + s)
        LEG_UP["H" + s] = ("thigh." + s, "shin." + s)


def probe_min(M, Sc, bones):
    import numpy as np
    mn = 1e9
    for b in bones:
        if b not in PROBES:
            continue
        P, Ri = PROBES[b]
        A = np.array(M[b])
        z = (A @ (Ri @ P))[2]
        mn = min(mn, float(z.min()))
    return mn


def ground_fix(rig, o, t_sec):
    o = dict(o)
    body = [b for b in PROBES if not any(b in LEG_PAW[k] or b in LEG_UP[k] for k in LEG_PAW)]
    lift_t = 0.0; lift_h = 0.0; why = []
    for it in range(5):
        R, Tr, Sc = pose_from(rig, o, t_sec)
        M = rig.fk(R, Tr)
        changed = False
        need_h = 0.0
        for k in LEG_PAW:
            s = k[1]; fr = k[0] == "F"
            ik = o.get(("fik_" if fr else "bik_") + s, 1.0) > 0.5
            mp = probe_min(M, Sc, LEG_PAW[k])
            if mp < GROUND_FLOOR - 0.02:
                d = GROUND_FLOOR - mp + 0.03
                if ik:
                    key = ("fz_" if fr else "bz_") + s
                    o[key] = o.get(key, 0.0) + d; lift_t = max(lift_t, d); changed = True
                else:
                    need_h = max(need_h, d)
                why.append(k + ("paw" if ik else "pawFK"))
            mu = probe_min(M, Sc, LEG_UP[k])
            if mu < GROUND_FLOOR - 0.02:
                need_h = max(need_h, GROUND_FLOOR - mu + 0.03); why.append(k + "up")
        mb = probe_min(M, Sc, body)
        if mb < GROUND_FLOOR - 0.02:
            need_h = max(need_h, GROUND_FLOOR - mb + 0.03); why.append("body")
        if need_h > 0:
            o["hz"] = o.get("hz", 0.0) + need_h; lift_h += need_h; changed = True
        if not changed:
            break
    GROUND_WHY.append(sorted(set(why)))
    return o, lift_t, lift_h


TAIL_GROUND = {}


def run_spec(rig, arm, name, n, fn, loop=False, release=None, notes="", releases=None):
    act = G.new_action(arm, name, n - 1 if loop else n)
    frames = []
    glog = []
    del GROUND_WHY[:]
    for f in (range(n) if loop else range(n + 1)):
        o = fn(f)
        if PROBES and name not in NO_GROUND:
            o, lt, lh = ground_fix(rig, o, f / FPS)
            glog.append((round(lt, 2), round(lh, 2)))
        frames.append(pose_from(rig, o, f / FPS))
    if glog:
        GROUND_LOG[name] = {"max_paw_lift_m": max(a for a, _ in glog), "max_hip_lift_m": max(b for _, b in glog)}
    sim_and_key(rig, frames, loop, ground=name not in ("summon",))
    G.finish_action(arm, act, loop)
    ACT_INFO[name] = {"frames": n, "sec": round(n / FPS, 3), "loop": loop}
    if release is not None:
        ACT_INFO[name]["release_frame"] = release
        ACT_INFO[name]["release_k"] = round(release / n, 3)
    if releases:
        ACT_INFO[name]["release_frames"] = releases
    if notes:
        ACT_INFO[name]["notes"] = notes
    fh = foot_heights(rig, frames)
    ACT_INFO[name]["min_foot_z_m"] = round(min(min(a, b) for k in fh for a, b in fh[k]), 3)
    return frames, fh


def breath_fn(n, amp=1.0, cycles=1):
    def fn(f):
        b = math.sin(2 * math.pi * cycles * f / n)
        return {"breathe": 1.4 * amp * b, "hz": -0.25 * amp * (0.5 + 0.5 * b), "head": -0.8 * amp * b, "swell": 0.012 * amp * (0.5 + 0.5 * b)}
    return fn


def front(s, x, y, z, p=0.0):
    return {"fx_" + s: x, "fy_" + s: y, "fz_" + s: z, "fp_" + s: p}


def hind(s, x, y, z, p=0.0):
    return {"bx_" + s: x, "by_" + s: y, "bz_" + s: z, "bp_" + s: p}


def clearance(rig, fr, s, pt_, curl=0.0):
    """salinimda el / ayak egilince parmak ucu yerin altina inmesin: gereken ek yukseklik"""
    chain = ["hand." + s, "finger2_1." + s, "finger2_2." + s] if fr else ["foot." + s, "toe." + s]
    q = qx(pt_)
    acc = V(0, 0, 0); need = 0.0; rot = V(0, 0, 0)
    for b in chain:
        seg = rig.dir0[b] * rig.len[b]
        seg_r = q @ (qx(-curl) @ seg) if (b.startswith("finger") or b.startswith("toe")) else q @ seg
        acc = acc + seg; rot = rot + seg_r
        need = max(need, acc.z - rot.z)
    return need


FEET_LOG = {}


def gait(rig, arm, rep, name, n, a_half, stance, offs, lift_f, lift_h, extra):
    """yerinde yuruyus: basan el / ayak sabit hizla geri kayar (kok oyunda ileri = yerde sabit). Kayma olcumu"""
    T_ = n / FPS
    speed = 2 * a_half / (stance * T_)
    targets = []

    def fn(f):
        t = f / n
        o = {}
        tg = {}
        for key, off in offs.items():
            s = key[1]; fr = key[0] == "F"
            p = (t - off) % 1.0
            if p < stance:
                k = p / stance
                yy = a_half - 2 * a_half * k; zz = 0.0; pt_ = 0.0
            else:
                k = (p - stance) / (1 - stance)
                yy = -a_half + 2 * a_half * ss(k)
                zz = (lift_f if fr else lift_h) * math.sin(math.pi * k) ** (0.8 if k < 0.5 else 1.7)
                if fr:
                    pt_ = -45 * math.sin(math.pi * min(1, k * 1.5)) if k < 0.66 else 6 * math.sin(math.pi * (k - 0.66) / 0.34)
                else:
                    pt_ = -30 * math.sin(math.pi * min(1, k * 1.5)) if k < 0.66 else 8 * math.sin(math.pi * (k - 0.66) / 0.34)
                curl = (30 if fr else 20) * math.sin(math.pi * min(1, k * 1.5)) if k < 0.66 else 0.0
                o[("curl_" if fr else "toe_") + s] = curl if fr else -curl
                zz = max(zz, clearance(rig, fr, s, pt_, curl if fr else -curl) + 0.05 * math.sin(math.pi * k))
            if fr:
                o.update(front(s, 0, yy, zz, pt_))
                tg[key] = REST["wrist." + s] + V(0, yy, zz)
            else:
                o.update(hind(s, 0, yy, zz, pt_))
                tg[key] = REST["hock." + s] + V(0, yy, zz)
        targets.append(tg)
        extra(o, t)
        return o
    frames, fh = run_spec(rig, arm, name, n, fn, loop=True)
    err = 0.0; slip = 0.0; hst = 0.0
    prev = {}
    boneof = {"FR": "hand.R", "FL": "hand.L", "HR": "foot.R", "HL": "foot.L"}
    fkey = {"FR": "RF", "FL": "LF", "HR": "RH", "HL": "LH"}
    for f, (R, Tr, Sc) in enumerate(frames):
        M = rig.fk(R, Tr)
        for key, off in offs.items():
            b_ik = boneof[key]
            p = (f / n - off) % 1.0
            jp = M[b_ik].translation.copy()
            ball = M[b_ik] @ V(0, rig.len[b_ik], 0)
            st = p < stance and ((f + 1) / n - off) % 1.0 < stance
            if p < stance:
                err = max(err, (jp - targets[f][key]).length)
                hst = max(hst, abs(fh[fkey[key]][f][0]))
                if key in prev and prev[key][0]:
                    d = (ball - prev[key][1]) + V(0, speed / FPS, 0)
                    slip = max(slip, d.length)
            prev[key] = (st, ball)
    rep[name] = {"frames": n, "speed_mps": round(speed, 3), "stance_ik_err_m": round(err, 4),
                 "stance_world_slip_m_per_frame": round(slip, 4), "stance_foot_height_max_m": round(hst, 4),
                 "min_foot_height_m": round(min(min(a, b) for v in fh.values() for a, b in v), 3)}
    ACT_INFO[name]["root_speed_mps"] = round(speed, 3)
    ACT_INFO[name]["foot_slip"] = rep[name]
    FEET_LOG[name] = fh


def turn(rig, arm, rep, name, sgn):
    """yerinde donus: kok donusunu oyun verir (45 derece / 1.8 sn) - basan el / ayaklar dunyada sabit"""
    n = 54
    PSI = math.radians(45) * sgn
    order = ["FR", "HL", "FL", "HR"] if sgn > 0 else ["FL", "HR", "FR", "HL"]
    wins = {k: [(0.02 + 0.118 * i, 0.19 + 0.118 * i), (0.02 + 0.118 * (i + 4), 0.19 + 0.118 * (i + 4))] for i, k in enumerate(order)}

    def phase(key, t):
        pl = 0.0
        for a, b in wins[key]:
            if t < a:
                return ("st", pl)
            if t <= b:
                return ("sw", (t - a) / (b - a), pl, a)
            pl = PSI * b
        return ("st", pl)

    def rz(v, a):
        c, s_ = math.cos(a), math.sin(a)
        return V(c * v.x - s_ * v.y, s_ * v.x + c * v.y, v.z)

    def fn(f):
        t = f / n
        psi = PSI * t
        o = {"head_yaw": 14 * sgn * math.sin(math.pi * t), "neck_yaw": 8 * sgn * math.sin(math.pi * t), "side": 5 * sgn * math.sin(math.pi * t),
             "tail_wave": 5, "tail_freq": 0.6, "tail_yaw": -18 * sgn * math.sin(math.pi * t), "jaw": 3}
        o["hz"] = -1.2 * math.sin(math.pi * t) ** 0.5
        for key in wins:
            s = key[1]; fr = key[0] == "F"
            rest = REST["wrist." + s] if fr else REST["hock." + s]
            ph_ = phase(key, t)
            if ph_[0] == "st":
                pl = ph_[1]
                loc = rz(rest, pl - psi); yaw_ = pl - psi
            else:
                k, pl, a = ph_[1], ph_[2], ph_[3]
                l0 = rz(rest, pl - PSI * a)
                e = ss(k)
                loc = l0.lerp(rest, e) + V(0, 0, 2.6 * math.sin(math.pi * k))
                yaw_ = (pl - PSI * a) * (1 - e)
                if fr:
                    o["fp_" + s] = -30 * math.sin(math.pi * k); o["curl_" + s] = 25 * math.sin(math.pi * k)
                else:
                    o["bp_" + s] = -20 * math.sin(math.pi * k)
            d = loc - rest
            sx = 1 if s == "R" else -1
            if fr:
                o["fx_" + s] = d.x; o["fy_" + s] = d.y; o["fz_" + s] = d.z; o["fyaw_" + s] = math.degrees(yaw_) * sx
            else:
                o["bx_" + s] = d.x; o["by_" + s] = d.y; o["bz_" + s] = d.z; o["byaw_" + s] = math.degrees(yaw_) * sx
        return o
    frames, fh = run_spec(rig, arm, name, n, fn, notes="yerinde donus: kok donusunu oyun verir (45 derece / 1.8 sn dogrusal); basan el / ayaklar dunyada sabit")
    slip = 0.0; prev = {}
    for f, (R, Tr, Sc) in enumerate(frames):
        M = rig.fk(R, Tr); psi = PSI * f / n
        for key in wins:
            bn = ("hand." if key[0] == "F" else "foot.") + key[1]
            w = rz(M[bn] @ V(0, rig.len[bn], 0), psi)
            st = phase(key, f / n)[0] == "st" and phase(key, (f + 1) / n)[0] == "st"
            if key in prev and prev[key][0] and st:
                slip = max(slip, (w - prev[key][1]).length)
            prev[key] = (st, w)
    rep[name] = {"stance_world_slip_m_per_frame": round(slip, 4)}
    ACT_INFO[name]["foot_slip"] = rep[name]
    FEET_LOG[name] = fh


def KS(rig, arm, name, n, keys, release=None, notes="", breath=0.5, loop=False, releases=None):
    fn = merge(breath_fn(n, breath), K(keys))
    run_spec(rig, arm, name, n, fn, loop=loop, release=release, notes=notes, releases=releases)


def make_actions(arm, bdef):
    rig = S.Rig(arm, bdef)
    build_probes(rig)
    for s in ("R", "L"):
        REST["wrist." + s] = rig.head["hand." + s].copy()
        REST["hock." + s] = rig.head["foot." + s].copy()
    for k, b, tb in FEET:
        REST["ball_z." + b] = (rig.head[b] + rig.dir0[b] * rig.len[b]).z
        REST["tip_z." + tb] = (rig.head[tb] + rig.dir0[tb] * rig.len[tb]).z
    from kurama_actions import ACTIONS
    rep = {}
    ACTIONS(sys.modules[__name__], rig, arm, rep)
    with open(os.path.join(OUT_GLB, "kurama_feet.json"), "w", encoding="utf8") as fh_:
        json.dump({"note": "her kare [el/ayak topu, parmak ucu] yerden yukseklik farki (m, dinlenmeye gore); basan ayakta 0 olmali",
                   "actions": FEET_LOG}, fh_)
    for pb in arm.pose.bones:
        pb.rotation_quaternion = Quaternion(); pb.location = V(0, 0, 0); pb.scale = V(1, 1, 1)
    rep["ik_clamps"] = rig.clamps
    rep["ground_fix"] = GROUND_LOG
    return rep


def init_tail_dirs():
    for i, t in enumerate(TAILS):
        d0 = tail_dir0(i)
        dh = V(d0.x, d0.y, 0).normalized()
        TAIL_DIR[t] = (dh, dh.cross(V(0, 0, 1)).normalized())
    for k in range(N_TAIL + 1):
        TAIL_R_END[k] = tail_radius(k / N_TAIL)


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
    init_tail_dirs()
    hcol = bpy.data.collections.new("ku_high"); sc.collection.children.link(hcol)
    gcol = bpy.data.collections.new("kurama"); sc.collection.children.link(gcol)
    bdef = rig_def()
    parts = build_high(bdef, hcol)
    print("KU parts", len(parts))
    import numpy as np
    gb = os.path.join(TMP, 'geo.blend'); gz = os.path.join(TMP, 'geo_maps.npz')
    if os.environ.get('KU_REUSE') and os.path.exists(gb) and os.path.exists(gz):
        bpy.ops.wm.open_mainfile(filepath=gb)
        sc = bpy.context.scene; sc.render.fps = FPS
        hcol = bpy.data.collections["ku_high"]; gcol = bpy.data.collections["kurama"]
        for o in list(hcol.objects):
            if o.name != '_precut':
                bpy.data.objects.remove(o)
        parts = build_high(bdef, hcol)
        body = bpy.data.objects["Kurama_body"]
        bvh_pre = BVHTree.FromObject(bpy.data.objects['_precut'], bpy.context.evaluated_depsgraph_get())
        d = np.load(gz); geo = {k: d[k] for k in d.files}
    else:
        body, bvh_pre = make_body(parts, hcol, gcol)
        bpy.ops.wm.save_as_mainfile(filepath=gb)
        geo = S.bake_geo(body)
        np.savez(gz, **geo)
    mp = mouth_path(bvh_pre)
    eyes = eye_frames(bvh_pre)
    tex = paint_body(geo, bdef, bvh_pre, mp, eyes)
    body.data.materials.clear(); body.data.materials.append(mat_img("M_kurama_body", tex, emit=0.3))
    arm = G.build_armature(bdef, gcol)
    arm.name = "Kurama_rig"; arm.data.name = "Kurama_rig"
    face = build_face_parts(gcol, bvh_pre, mp, eyes, bdef)
    tails, tinfo = build_tails(gcol)
    skin_body(body, arm, parts, bdef, mp)
    skin_tails(tails, arm, tinfo)
    for o, spec in face:
        skin_rigid(o, arm, spec)
    for o in list(hcol.objects):
        bpy.data.objects.remove(o)
    bpy.data.collections.remove(hcol)
    bdef = reproportion(gcol, arm, bdef)
    tris = {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in gcol.objects if o.type == 'MESH'}
    print("KU tris", tris, sum(tris.values()))
    if os.environ.get('KU_STOP') == 'model':
        bpy.ops.wm.save_as_mainfile(filepath=BLEND)
        return
    rep = make_actions(arm, bdef)
    export(gcol)
    bpy.ops.wm.save_as_mainfile(filepath=BLEND)
    bone = {b[0]: b for b in bdef}
    zh = max(v.co.z for v in body.data.vertices if abs(v.co.x) < 2.5 and 18 < v.co.y < 30)
    zt = max(v.co.z for v in body.data.vertices)
    zs = max(v.co.z for v in body.data.vertices if 6.0 < v.co.y < 14.0)
    info = {"height_head_top_m": round(zh, 2), "ear_tip_m": round(zt, 2), "shoulder_m": round(zs, 2),
            "length_nose_to_rump_m": round(max(v.co.y for v in body.data.vertices) - min(v.co.y for v in body.data.vertices), 1),
            "axes": "Blender Z up / +Y front / +X right -> glTF +Y up / -Z front", "tris": tris, "total_tris": sum(tris.values()),
            "tails": {"count": 9, "names": ["tail_%s_01..%02d" % (t, N_TAIL) for t in TAILS], "fan_deg": [tail_phi(i) for i in range(9)],
                      "len_m": round(Curve(tail_ctrl(4)).L, 1)},
            "eyes": "kirmizi iris + dikey yarik bebek (iki goz ayni)",
            "actions": ACT_INFO, "anim_report": rep,
            "attach": {"mouth": "mouth", "rider_head_top": "head_top", "jaw": "jaw", "hand_R": "hand.R", "hand_L": "hand.L",
                       "palm_R": "hand.R (tail ucu = avuc / parmak kokleri)", "claw_tip_R": "finger2_2.R", "claw_tip_L": "finger2_2.L",
                       "foot_R": "foot.R", "foot_L": "foot.L", "chest": "chest", "hips": "hips", "belly": "belly",
                       "tail_tips": {t: "tail_%s_%02d" % (t, N_TAIL) for t in TAILS}},
            "bones": [b[0] for b in bdef]}
    with open(os.path.join(OUT_GLB, "kurama_info.json"), "w", encoding="utf8") as fh:
        json.dump(info, fh, indent=1, ensure_ascii=False)
    print("KU_OK", GLB, tris, "total", sum(tris.values()))


# ====================================================================== RENDER
def toonify():
    for m in bpy.data.materials:
        if not m.use_nodes or m.name.startswith("_"):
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
        ramp.color_ramp.elements[0].position = 0.0; ramp.color_ramp.elements[0].color = (0.70, 0.64, 0.64, 1)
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
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs[0].default_value = (0.03, 0.01, 0.005, 1)
    nt.links.new(em.outputs[0], nt.nodes["Material Output"].inputs[0])
    for o in bpy.data.objects:
        if o.type != 'MESH' or o.name.startswith("_") or o.name in ("Kurama_mouth", "Kurama_eyes"):
            continue
        th = 0.10 if o.name in ("Kurama_body", "Kurama_tails") else 0.04
        o.data.materials.append(ol)
        sm = o.modifiers.new("ol", 'SOLIDIFY'); sm.thickness = th; sm.offset = 1; sm.use_flip_normals = True
        sm.material_offset = len(o.data.materials) - 1; sm.use_rim = False


def set_action(arm, name, frame):
    arm.animation_data_create()
    arm.animation_data.action = bpy.data.actions[name] if name else None
    if not name:
        for pb in arm.pose.bones:
            pb.rotation_quaternion = Quaternion(); pb.location = V(0, 0, 0); pb.scale = V(1, 1, 1)
    bpy.context.scene.frame_set(frame)


def bone_w(arm, b, tail=False):
    pb = arm.pose.bones[b]
    return arm.matrix_world @ (pb.tail if tail else pb.head)


ACT_RELEASE = {}
SIDE_CAM = ("walk", "run", "leap", "turn_l", "turn_r", "hit", "rear", "summon", "death", "charge", "sk_bijudama_rasengan", "sk_biju_rasenshuriken")


def label_tails(sc, co, path):
    """arka / ust goruntude 9 kuyruk ucuna numara (sayilabilirlik kaniti): kamera izdusumu json'a"""
    from bpy_extras.object_utils import world_to_camera_view
    arm = bpy.data.objects["Kurama_rig"]
    out = []
    for t in TAILS:
        p = bone_w(arm, "tail_%s_%02d" % (t, N_TAIL), tail=True)
        c = world_to_camera_view(sc, co, p)
        out.append((t, round(c.x, 4), round(1 - c.y, 4)))
    with open(path + ".json", "w") as fh:
        json.dump(out, fh)


def render(only=None):
    try:
        _inf = json.load(open(os.path.join(OUT_GLB, "kurama_info.json"), encoding="utf8"))
        for _k, _v in _inf.get("actions", {}).items():
            if _v.get("release_frame") is not None:
                ACT_RELEASE[_k] = int(_v["release_frame"])
    except Exception as _e:
        print("no info", _e)
    bpy.ops.wm.open_mainfile(filepath=BLEND)
    os.makedirs(REN, exist_ok=True)
    arm = bpy.data.objects["Kurama_rig"]
    if arm.animation_data:
        for t in arm.animation_data.nla_tracks:
            t.mute = True
    toonify()
    sc, co = G.render_setup()
    S.matte_ground()
    sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0.42, 0.50, 0.58, 1)
    sc.render.resolution_x, sc.render.resolution_y = (480, 360) if os.environ.get('KU_LOWRES') else (960, 720)
    sc.eevee.taa_render_samples = 8
    P = lambda n: os.path.join(REN, n + ".png")
    shoot = G.shoot
    idle = "idle" if "idle" in bpy.data.actions else None
    if only in (None, "views"):
        set_action(arm, idle, 0)
        shoot(sc, co, P("front"), (0, 160, 26), (0, 0, 26), 35)
        shoot(sc, co, P("front_low"), (0, 95, 12), (0, 0, 28), 32)
        shoot(sc, co, P("side"), (170, 0, 28), (0, -8, 28), 35)
        shoot(sc, co, P("back"), (0, -175, 60), (0, -20, 38), 35)
        label_tails(sc, co, P("back"))
        shoot(sc, co, P("back34"), (-110, -140, 55), (0, -18, 36), 35)
        shoot(sc, co, P("q34"), (-115, 120, 38), (0, -6, 30), 35)
        shoot(sc, co, P("top"), (0, -15, 230), (0, -15, 20), 35)
        label_tails(sc, co, P("top"))
        set_action(arm, None, 0)
        shoot(sc, co, P("rest_front"), (0, 160, 26), (0, 0, 26), 35)
    if only in (None, "views", "tails"):
        set_action(arm, idle, 0)
        for nm, cl, ct in (("cnt_back", (0, -175, 60), (0, -20, 38)), ("cnt_top", (0, -15, 230), (0, -15, 20)),
                           ("cnt_back34", (-120, -135, 60), (0, -18, 36)), ("cnt_side", (175, -10, 34), (0, -12, 32)),
                           ("cnt_game", (-95, 120, 75), (0, -4, 30)), ("cnt_front", (0, 165, 30), (0, -10, 32))):
            shoot(sc, co, P(nm), cl, ct, 35)
            label_tails(sc, co, P(nm))
    if only in (None, "views", "face"):
        set_action(arm, None, 0)
        hc = _xf(V(0, 27.0, 34.0))
        shoot(sc, co, P("face_front"), tuple(hc + V(0, 42, 3)), tuple(hc + V(0, 0, 0.5)), 50)
        shoot(sc, co, P("face_34"), tuple(hc + V(-28, 32, 6)), tuple(hc), 50)
        shoot(sc, co, P("face_side"), tuple(hc + V(-44, 0, 2)), tuple(hc + V(0, 0, 0)), 50)
        shoot(sc, co, P("face_low34"), tuple(hc + V(-18, 26, -8)), tuple(hc + V(0, 0, 1.5)), 50)
        shoot(sc, co, P("head_ears"), tuple(hc + V(-30, 60, 12)), tuple(hc + V(0, -4, 8)), 40)
        ec = _xf(V(EYE_X, EYE_Y, EYE_Z))
        shoot(sc, co, P("eye_close"), tuple(ec + V(-3, 12, 1)), tuple(ec), 60)
        pb = arm.pose.bones["jaw"]; pb.rotation_quaternion = Quaternion(V(1, 0, 0), -math.radians(30))
        bpy.context.view_layer.update()
        shoot(sc, co, P("face_front_open"), tuple(hc + V(0, 42, 4)), tuple(hc + V(0, 0, -0.5)), 50)
        shoot(sc, co, P("face_34_open"), tuple(hc + V(-28, 32, 6)), tuple(hc), 50)
        set_action(arm, None, 0)
        hp = bone_w(arm, "hand.R", True)
        shoot(sc, co, P("hand_close"), tuple(hp + V(14, 22, 8)), tuple(hp + V(0, 0, 1)), 45)
        if "idle" in bpy.data.actions:
            set_action(arm, "idle", 0)
            shoot(sc, co, P("body_34"), (-115, 120, 38), (0, -6, 30), 35)
        if "idle_aggro" in bpy.data.actions:
            set_action(arm, "idle_aggro", 30)
            shoot(sc, co, P("aggro_front"), (-20, 120, 20), (0, 4, 26), 35)
            hc2 = bone_w(arm, "mouth") + V(0, -8, 2)
            shoot(sc, co, P("aggro_face"), tuple(hc2 + V(-10, 36, 4)), tuple(hc2), 50)
    if only in (None, "anims") or (only and only.startswith("a:")):
        names = only[2:].split(",") if (only and only.startswith("a:")) else None
        for name, act in sorted(bpy.data.actions.items()):
            if names and name not in names:
                continue
            if name.startswith("Kurama") or name.startswith("kurama"):
                continue
            n = int(act.frame_range[1])
            fr = sorted(set([0, n // 5, 2 * n // 5, 3 * n // 5, 4 * n // 5, n]))
            ri = ACT_RELEASE.get(name)
            if ri is not None and ri not in fr:
                fr = sorted(fr[:-2] + [ri, n]) if len(fr) > 5 else sorted(fr + [ri])
            for f in fr:
                set_action(arm, name, f)
                if name in SIDE_CAM:
                    shoot(sc, co, P("a_%s_%03d" % (name, f)), (175, 10, 34), (0, -6, 30), 35)
                else:
                    shoot(sc, co, P("a_%s_%03d" % (name, f)), (-115, 125, 45), (0, 0, 30), 35)
    print("KU_RENDER_OK")


# ====================================================================== sayfalar (PIL)
def compose():
    from PIL import Image, ImageDraw
    os.makedirs(SHOTS, exist_ok=True)
    tag = os.environ.get("KU_TAG", VER)

    def fit(p, w, h):
        im = Image.open(p).convert("RGB"); im.thumbnail((w, h))
        bg = Image.new("RGB", (w, h), (30, 30, 30)); bg.paste(im, ((w - im.width) // 2, (h - im.height) // 2))
        return bg, im.size

    def save(sh, name):
        out = os.path.join(SHOTS, name.replace("kurama_", "kurama_%s_" % tag, 1) + ".png")
        sh.save(out); print("SHEET", out)

    def sheet(name, pairs, w=760, h=520):
        sh = Image.new("RGB", (w * 2, (h + 26) * len(pairs)), (16, 16, 16)); d = ImageDraw.Draw(sh)
        for i, (a, b, la, lb) in enumerate(pairs):
            y = i * (h + 26)
            d.text((6, y + 6), "KAYNAK: " + la, fill=(255, 255, 255)); d.text((w + 6, y + 6), "MODEL: " + lb, fill=(255, 255, 255))
            if os.path.exists(a):
                sh.paste(fit(a, w, h)[0], (0, y + 26))
            if os.path.exists(b):
                im, (iw, ih) = fit(b, w, h)
                lab = b + ".json"
                if os.path.exists(lab):
                    dd = ImageDraw.Draw(im)
                    ox, oy = (w - iw) // 2, (h - ih) // 2
                    for k, (t, cx, cy) in enumerate(json.load(open(lab))):
                        px, py = ox + cx * iw, oy + cy * ih
                        dd.ellipse((px - 11, py - 11, px + 11, py + 11), fill=(20, 20, 20)); dd.text((px - 4, py - 6), str(k + 1), fill=(255, 255, 0))
                    dd.text((8, h - 22), "KUYRUK SAYISI: %d" % len(json.load(open(lab))), fill=(255, 255, 0))
                sh.paste(im, (w, y + 26))
        save(sh, name)

    def grid(name, files, cols=3, w=480, h=360):
        rows = (len(files) + cols - 1) // cols
        sh = Image.new("RGB", (w * cols, (h + 22) * rows), (16, 16, 16)); d = ImageDraw.Draw(sh)
        for i, (p, lab) in enumerate(files):
            x = (i % cols) * w; y = (i // cols) * (h + 22)
            d.text((x + 4, y + 4), lab, fill=(255, 255, 255))
            if os.path.exists(p):
                sh.paste(fit(p, w, h)[0], (x, y + 22))
        save(sh, name)
    R = lambda n: os.path.join(REN, n + ".png")
    F = lambda n: os.path.join(REFS, n)
    SR = lambda n: os.path.join(REFS, "storm", n)
    if "anims" not in sys.argv:
        sheet("kurama_karsilastirma_govde", [
            (F("Kurama2.png"), R("front_low"), "onden comelmis durus (Kurama2)", "onden alcak"),
            (F("Kyuubi_attack_on_Konoha.png"), R("side"), "yan siluet (Kyuubi_attack_on_Konoha)", "yan"),
            (SR("s4_252.png"), R("q34"), "Storm 4: dort ayak, kuyruk yelpaze", "3/4"),
            (F("Kurama2.png"), R("back"), "9 kuyruk yelpaze (Kurama2)", "arka (kuyruk numarali)"),
            (F("Nine-Tails_ep.png"), R("top"), "kuyruklar (Nine-Tails_ep)", "ust (kuyruk numarali)"),
        ])
        sheet("kurama_yuz", [
            (SR("s4_32.png"), R("face_34"), "Storm 4: sirit, kirmizi goz, gozden kulaga siyah serit", "3/4 yakin, agiz kapali"),
            (F("Kurama_Stares_Down.png"), R("face_front"), "anime: yuz onden (Kurama_Stares_Down)", "onden yakin"),
            (SR("s4_67.png"), R("face_side"), "Storm 4: yan (uzun burun, dis sirasi)", "yan"),
            (SR("s4_35.png"), R("face_low34"), "Storm 4: alttan 3/4", "alttan 3/4"),
            (F("Kurama_Stares_Down.png"), R("face_34_open"), "agiz acik dis", "agiz acik (cene 30)"),
            (SR("s4_37.png"), R("hand_close"), "Storm 4: el + beyaz pence", "el yakin"),
        ])
        grid("kurama_acilar", [(R(n), n) for n in ("front", "front_low", "side", "back", "back34", "q34", "top", "rest_front", "face_front",
                                                   "face_34", "face_side", "head_ears", "eye_close", "face_front_open", "hand_close")])
    if "tails" in sys.argv or "anims" not in sys.argv:
        files = [(R(n), lab) for n, lab in (("cnt_back", "ARKA"), ("cnt_top", "UST"), ("cnt_back34", "ARKA 3/4"), ("cnt_side", "YAN"),
                                            ("cnt_game", "OYUN KAMERASI (on 3/4, 25 derece)"), ("cnt_front", "ON"))]
        W_, H_ = 760, 570
        sh = Image.new("RGB", (W_ * 2, (H_ + 26) * 3 + 40), (16, 16, 16)); d = ImageDraw.Draw(sh)
        d.text((8, 8), "KURAMA - KUYRUK SAYISI: 9 (her kuyruk ucu numarali; numara = kamera izdusumu)", fill=(255, 255, 0))
        for i, (p_, lab) in enumerate(files):
            x = (i % 2) * W_; y = 40 + (i // 2) * (H_ + 26)
            d.text((x + 6, y + 6), lab, fill=(255, 255, 255))
            if not os.path.exists(p_):
                continue
            im, (iw, ih) = fit(p_, W_, H_)
            dd = ImageDraw.Draw(im); ox, oy = (W_ - iw) // 2, (H_ - ih) // 2
            labs = json.load(open(p_ + ".json")) if os.path.exists(p_ + ".json") else []
            for k, (t, cx, cy) in enumerate(labs):
                px, py = ox + cx * iw, oy + cy * ih
                dd.ellipse((px - 12, py - 12, px + 12, py + 12), fill=(20, 20, 20), outline=(255, 255, 0)); dd.text((px - 4, py - 6), str(k + 1), fill=(255, 255, 0))
            sh.paste(im, (x, y + 26))
        save(sh, "kurama_kuyruk_sayisi")
    if "anims" in sys.argv:
        info = json.load(open(os.path.join(OUT_GLB, "kurama_info.json"), encoding="utf8"))
        names = sorted(k for k in info["actions"].keys())
        import glob as _g
        for i in range(0, len(names), 4):
            files = []
            for nm in names[i:i + 4]:
                a = info["actions"][nm]
                n = a["frames"]
                fr = sorted(int(os.path.basename(q)[len("a_%s_" % nm):-4]) for q in _g.glob(R("a_%s_[0-9][0-9][0-9]" % nm)))
                for f in fr:
                    files.append((R("a_%s_%03d" % (nm, f)), "%s  kare %d/%d%s" % (nm, f, n, "  <- cikis %d" % a["release_frame"] if a.get("release_frame") is not None else "")))
            grid("kurama_aksiyon_%02d" % (i // 4 + 1), files, cols=6, w=360, h=270)


if __name__ == "__main__":
    if not HAVE_BPY:
        compose()
    else:
        argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["build"]
        if argv[0] == "build":
            build()
        elif argv[0] == "render":
            render(argv[1] if len(argv) > 1 else None)
