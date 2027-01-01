"""Matatabi (Nibi, Iki Kuyruk) - kaynaktan, sifirdan Blender modeli + iskelet + aksiyonlar. Sablon: shukaku.py (yardimcilar oradan).

Kaynaklar refs/matatabi/ (Narutopedia: Matatabi, Akatsuki_vs_Matatabi, Matatabi_using_Tailed_Beast_Ball, Biju_full_transformation,
Biju_released, Tailed_Beasts_vs_Madara, Tailed_Beast_Reunion, Young_Matatabi, Nibi_mural) + refs/matatabi/storm (Storm 4 kareleri).
Ortak tasarim:
- tamamen mavi alevden dev kedi, dort ayak ustunde; derin gogus, ince bel, uzun ince bacaklar, kalin boyun one-yukari
- kama bas: genis yanaklar (geriye savrulan alev tutamlari), kisa burun, gri-mor genis burun ucu; uzun sivri kulaklar geriye yatik
- gozler cekik, yuvarlak duz renk: SAG sari, SOL yesil; burun koprusunde V gibi birlesen kalin siyah goz yamalari
- kocaman agiz, pembe dudak, beyaz sivri disler, iri ust kopek disleri; cene alti siyah
- govde: orta mavi zemin + acik mavi / buz mavisi bulut lekeleri (alev dokusu) + KALIN siyah sarmal kivrimlar ve kancali alev firca izleri
- sirt, ense, yanak, dirsek, topuk, gogus alti ve kuyruk kenarlarinda geriye savrulan alev dilleri (kendi aglari, sekil anahtari titremesi)
- iki kuyruk govdeden uzun, dalgali serit gibi, kenarlarinda alev dilleri, ucta alev catali
Calistir:  blender -b --python plan/blender/assets/matatabi.py -- build      (model + aksiyon + glb + .blend)
           blender -b --python plan/blender/assets/matatabi.py -- render     (.blend'den goruntuler)
           python plan/blender/assets/matatabi.py compose                    (kaynak | model sayfalari, PIL)
Eksenler: Blender Z yukari, on +Y, sag +X -> glTF/Godot +Y yukari, on -Z. 1 birim = 1 m.
"""
import math, os, sys, random, json

ROOT_DIR = r"D:\Naruto 3D Game"
TMP = os.path.join(ROOT_DIR, "_tmp", "matatabi")
OUT_GLB = os.path.join(ROOT_DIR, "_tmp", "assets", "glb", "matatabi")
SHOTS = os.path.join(ROOT_DIR, "Ekran görüntüleri", "2026-12-17", "matatabi")
REFS = os.path.join(ROOT_DIR, "refs", "matatabi")
REN = os.path.join(TMP, "render")
BLEND = os.path.join(OUT_GLB, "matatabi.blend")
GLB = os.path.join(OUT_GLB, "matatabi.glb")
TEX = 2048
FPS = 30
N_TAIL = 12

# renkler (sRGB) - Matatabi.png / Akatsuki_vs_Matatabi.png piksel ornekleri
C_BLUE = (0.16, 0.40, 0.88)
C_LIGHT = (0.42, 0.68, 0.98)
C_PALE = (0.72, 0.88, 1.0)
C_DEEP = (0.07, 0.17, 0.55)
C_INK = (0.02, 0.025, 0.07)
C_NOSE = (0.30, 0.20, 0.33)
C_LIP = (0.93, 0.50, 0.60)
C_MOUTH = (0.80, 0.38, 0.44)

HEAD_C = (0.0, 27.0, 37.9)
HEAD_R = (6.3, 6.8, 5.5)
EYE_X = 2.7
EYE_Z = 38.45
EYE_TILT = 12.0
EYE_W, EYE_H = 1.45, 1.30      # 2026-12-22 oyuncu "round eyes" (face_storm.png: yuvarlak parlak goz); v10 badem 2.05 x 1.12 idi
CAV_C = (0.0, 32.6, 33.5)
CAV_R = (2.15, 2.7, 0.7)          # dis kose yukari (derece)

TAIL_A = [(2.0, -23.0, 25.0), (4.0, -31.0, 28.0), (7.0, -39.0, 31.0), (9.0, -47.0, 35.5), (9.0, -54.0, 42.0), (7.0, -58.0, 49.0),
          (7.0, -60.0, 56.0), (10.0, -64.0, 62.0), (15.0, -70.0, 65.0)]
TAIL_B = [(-2.0, -23.0, 25.0), (-4.6, -30.5, 27.0), (-8.5, -37.5, 29.0), (-12.0, -44.0, 32.5), (-13.5, -51.0, 38.0), (-12.5, -56.0, 45.0),
          (-11.0, -58.5, 52.0), (-13.0, -62.0, 58.5), (-18.0, -67.0, 62.0)]
TAILS = (("a", TAIL_A), ("b", TAIL_B))
# v11 pati parmaklari (iri ama palyaco degil): x kaymasi + on uc y
FTOES = (-2.7, -0.95, 0.95, 2.7)
HTOES = (-2.45, -0.86, 0.86, 2.45)
FTOE_Y = 19.6
HTOE_Y = -14.2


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


# ====================================================================== egri (kuyruk orta cizgisi)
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


def tail_radius(k):
    """k = s / L: kok 3.1, ortada 2.5, uca dogru incelir (serit gibi)"""
    if k < 0.15:
        return 5.6 - 0.2 * k / 0.15
    return max(1.4, 5.4 * (1 - 0.72 * ((k - 0.15) / 0.85) ** 2.2))


# ====================================================================== iskelet (dinlenme, on +Y, sag +X)
def rig_def():
    B = [("root", V(0, 0, 0), V(0, 4, 0), None),
         ("hips", V(0, -17, 23), V(0, -9, 23.5), "root"),
         ("spine_01", V(0, -9, 23.5), V(0, 0, 24), "hips"),
         ("spine_02", V(0, 0, 24), V(0, 8, 24.5), "spine_01"),
         ("chest", V(0, 8, 24.5), V(0, 16, 26.5), "spine_02"),
         ("neck_01", V(0, 16, 27), V(0, 21.5, 31), "chest"),
         ("neck_02", V(0, 21.5, 31), V(0, 25.5, 34.5), "neck_01"),
         ("head", V(0, 25.5, 34.5), V(0, 25.5, 41.5), "neck_02"),
         ("jaw", V(0, 30.6, 33.6), V(0, 36.2, 32.6), "head"),
         ("mouth", V(0, 36.6, 33.6), V(0, 38.6, 33.6), "head"),          # agiz cikisi: ates topu / nefes / bijudama
         ("head_top", V(0, 27.0, 41.9), V(0, 27.0, 43.9), "head")]       # binici (alin ustu, kulaklar arasi)
    for s, sx in (("R", 1), ("L", -1)):
        def X(v):
            return V(v.x * sx, v.y, v.z)
        eb = V(4.2, 25.6, 40.6); em = V(6.0, 23.4, 43.0); et = V(7.8, 21.0, 45.0)
        B += [("ear.%s_1" % s, X(eb), X(em), "head"), ("ear.%s_2" % s, X(em), X(et), "ear.%s_1" % s)]
        B += [("scapula." + s, X(V(4.6, 17.5, 29.5)), X(V(6.4, 15.5, 21.5)), "chest"),
              ("upper_arm." + s, X(V(6.4, 15.5, 21.5)), X(V(6.7, 10.6, 13.8)), "scapula." + s),      # v11: dirsek yukarida, uzun on kol
              ("forearm." + s, X(V(6.7, 10.6, 13.8)), X(V(6.6, 14.6, 3.4)), "upper_arm." + s),
              ("hand." + s, X(V(6.6, 14.6, 3.4)), X(V(6.6, 17.2, 1.0)), "forearm." + s),
              ("toe_f." + s, X(V(6.6, 17.2, 1.0)), X(V(6.6, 19.8, 0.6)), "hand." + s),
              ("claw_f." + s, X(V(6.6, 19.6, 1.5)), X(V(6.6, 21.4, 1.3)), "toe_f." + s)]
        B += [("thigh." + s, X(V(6.6, -17.5, 22.0)), X(V(7.0, -11.0, 13.2)), "hips"),           # v11: yuksek topuk (uzun, yaylanan arka bacak)
              ("shin." + s, X(V(7.0, -11.0, 13.2)), X(V(7.0, -21.5, 8.0)), "thigh." + s),
              ("hock." + s, X(V(7.0, -21.5, 8.0)), X(V(7.0, -19.2, 1.1)), "shin." + s),
              ("foot." + s, X(V(7.0, -19.2, 1.1)), X(V(7.0, -16.4, 0.7)), "hock." + s),
              ("toe." + s, X(V(7.0, -16.4, 0.7)), X(V(7.0, -14.0, 0.5)), "foot." + s),
              ("claw_h." + s, X(V(7.0, -14.5, 1.4)), X(V(7.0, -12.8, 1.2)), "toe." + s)]
    for t, pts in TAILS:
        c = Curve(pts)
        prev = "hips"
        for k in range(N_TAIL):
            nm = "tail_%s_%02d" % (t, k + 1)
            B.append((nm, c.at(c.L * k / N_TAIL), c.at(c.L * (k + 1) / N_TAIL), prev)); prev = nm
    return B


# ====================================================================== yuksek parcalar (govde birlesimi icin)
def build_high(bdef, col):
    bone = {b[0]: b for b in bdef}
    H = lambda n: bone[n][1]
    T = lambda n: bone[n][2]
    parts = []

    def add(o, bones, fall=3.0):
        parts.append((o, bones, fall))
        return o
    tub = G.tube; ell = G.ellipsoid
    # govde: derin gogus, ince bel, yuvarlak kalca
    # v11 (kullanici: "cok tombul", "bodur"): Storm 4 oranlari - gogus derin ama dar, bel ince ve yukarida, karin toplanmis
    ty = [-25.5, -21, -15, -8, -1, 6, 12, 17, 20.5]
    tz = [23.8, 24.6, 24.8, 24.6, 24.3, 23.6, 23.7, 24.6, 27.5]
    trx = [5.4, 7.2, 7.3, 5.6, 5.5, 7.0, 7.7, 7.3, 5.6]
    trz = [6.0, 7.6, 7.4, 6.0, 6.2, 8.5, 8.9, 8.2, 6.0]
    add(tub("hp_torso", [V(0, y, z) for y, z in zip(ty, tz)], list(zip(trx, trz)), ring=48, sub=5, col=col, cap0=0.8, cap1=0.5),
        ["hips", "spine_01", "spine_02", "chest"], 4.0)
    add(tub("hp_neck", [V(0, 14.5, 27.0), V(0, 19.5, 30.6), V(0, 23.5, 33.8), V(0, 26.6, 35.8)], [(6.0, 7.0), (5.3, 6.0), (4.9, 5.2), (4.6, 4.8)],
            ring=40, col=col), ["chest", "neck_01", "neck_02", "head"], 2.5)
    # ense yelesi + sirt sirti: sivri, geriye savrulan alev tutamlari (gövde aginin parcasi; Storm siluet)
    rnt = random.Random(5)
    for sx in (1, -1):
        for k in range(6):
            yy = 23.0 - 1.8 * k
            a0 = V(sx * (4.5 + 0.25 * k), yy, 33.6 - 1.4 * k)
            d0 = V(sx * 0.7, -0.6, 0.35).normalized()
            L = rnt.uniform(4.0, 5.4)
            pts = [a0 - d0 * 1.5, a0 + d0 * (L * 0.45), a0 + d0 * L + V(0, -0.8, 0.6)]
            add(tub("hp_nruff%d_%d" % (k, sx), pts, [(1.5, 0.8), (1.0, 0.5), (0.1, 0.08)], ref=V(0, 0, 1), ring=14, sub=4, col=col, cap0=0.5, cap1=0.2),
                ["neck_01", "neck_02", "chest"], 2.0)
    for k in range(9):
        yy = 12.0 - 3.6 * k
        zz = _interp(yy, ty, [z_ + r_ for z_, r_ in zip(tz, trz)]) - 0.6
        a0 = V(rnt.uniform(-0.4, 0.4), yy, zz)
        d0 = V(0, -0.8, 0.6).normalized()
        L = rnt.uniform(3.2, 4.4)
        pts = [a0 - d0 * 1.4, a0 + d0 * (L * 0.45), a0 + d0 * L + V(0, -0.6, 0.3)]
        add(tub("hp_ridge%d" % k, pts, [(0.7, 1.3), (0.5, 0.9), (0.08, 0.1)], ref=V(1, 0, 0), ring=14, sub=4, col=col, cap0=0.5, cap1=0.2),
            ["hips", "spine_01", "spine_02", "chest"], 3.0)
    hc = V(*HEAD_C)
    add(ell("hp_head", hc, HEAD_R, col=col, seg=48), ["head"], 3.0)
    add(ell("hp_brow", V(0, 31.4, 39.5), (1.7, 2.5, 1.6), col=col, seg=32), ["head"], 3.0)
    add(ell("hp_muzzle", V(0, 32.6, 35.2), (3.6, 3.5, 2.7), col=col, seg=40), ["head"], 3.0)      # v10: dar, yastik degil
    add(ell("hp_bridge", V(0, 33.2, 37.1), (1.8, 2.7, 1.25), col=col, seg=32), ["head"], 3.0)
    add(ell("hp_nose", V(0, 36.15, 36.5), (1.8, 1.1, 1.0), col=col, seg=24), ["head"], 3.0)      # 2026-12-22 "bigger nose" (1.3 x 0.85 x 0.75 idi)
    for sx in (1, -1):
        # kas kemeri: goz ustune sarkan sirt (goz cukurda)
        add(ell("hp_browr%d" % sx, V(2.75 * sx, 32.45, 39.75), (2.9, 1.55, 1.0), col=col, seg=28,
                rot=Quaternion(V(0, 1, 0), -0.52 * sx) @ Quaternion(V(0, 0, 1), 0.22 * sx)), ["head"], 3.0)   # ofkeli kas: ic uc asagi-one, goz ustune sarkar
    for sx in (1, -1):
        add(ell("hp_cheek%d" % sx, V(4.6 * sx, 28.6, 35.2), (3.25, 4.0, 2.9), col=col, seg=32), ["head"], 3.0)     # v11: yanak yagi yok
        add(ell("hp_lip%d" % sx, V(1.32 * sx, 34.6, 34.55), (1.55, 1.52, 1.3), col=col, seg=28), ["head"], 3.0)   # biyik yastigi (v10: hacim -%38, dar)
        # yanak yelesi (Storm: geriye-disa savrulan alev tutamlari, bas govdesinin parcasi)
        for k in range(4):
            a0 = V(6.0 * sx, 29.6 - 1.2 * k, 36.6 - 0.9 * k)
            d0 = V(sx * 0.75, -0.62, 0.18 - 0.16 * k).normalized()
            L = 4.6 - 0.4 * k
            pts = [a0 - d0 * 1.2, a0 + d0 * (L * 0.4) + V(0, 0, 0.3), a0 + d0 * L + V(0, -0.4, 0.6 - 0.2 * k)]
            add(tub("hp_ruff%d_%d" % (k, sx), pts, [(1.4, 0.75), (0.95, 0.5), (0.1, 0.08)], ref=V(0, 0, 1), ring=14, sub=4, col=col, cap0=0.5, cap1=0.2),
                ["head"], 3.0)
        # kas tutamlari: goz ustunden yukari-geri
        for k in range(2):
            a0 = V(sx * (3.6 + 1.3 * k), 30.4 - 0.8 * k, 40.6 - 0.2 * k)
            d0 = V(sx * 0.35, -0.55, 0.75).normalized()
            pts = [a0 - d0 * 0.8, a0 + d0 * 1.4, a0 + d0 * 2.9 + V(0, -0.5, 0)]
            add(tub("hp_btuft%d_%d" % (k, sx), pts, [(0.9, 0.55), (0.6, 0.38), (0.08, 0.06)], ref=V(1, 0, 0), ring=12, sub=4, col=col, cap0=0.5, cap1=0.2),
                ["head"], 3.0)
    add(ell("hp_chin", V(0, 33.4, 32.6), (2.4, 2.6, 1.35), col=col, seg=32), ["jaw"], 3.0)
    add(ell("hp_throat", V(0, 27.5, 32.4), (3.0, 3.3, 2.0), col=col, seg=32), ["jaw", "head", "neck_02"], 2.0)
    for s, sx in (("R", 1), ("L", -1)):
        b0 = H("ear.%s_1" % s); m_ = T("ear.%s_1" % s); t_ = T("ear.%s_2" % s)
        add(tub("hp_ear" + s, [b0 + V(-0.4 * sx, 0.6, -1.2), b0, m_, t_], [(2.3, 0.8), (2.1, 0.68), (1.2, 0.45), (0.1, 0.08)],
                ref=V(sx, 0.35, 0.0), ring=16, sub=4, col=col, cap0=0.5, cap1=0.3), ["ear.%s_1" % s, "ear.%s_2" % s], 1.0)
        # on bacak: kurek kemigi kasi + ust kol + on kol + pati + 4 parmak
        add(ell("hp_shoulder" + s, V(5.9 * sx, 15.6, 24.4), (4.3, 6.0, 7.4), col=col, seg=32), ["scapula." + s, "upper_arm." + s], 3.0)
        add(ell("hp_tricep" + s, V(6.3 * sx, 12.6, 17.0), (3.4, 3.6, 4.6), col=col, seg=24), ["upper_arm." + s], 2.0)   # arka kol kasi (dirsek belirgin)
        a, b_ = H("upper_arm." + s), T("upper_arm." + s); d = (b_ - a).normalized()
        add(tub("hp_uarm" + s, [a - d * 1.0, a + d * 4.0, b_ + d * 0.6], [(4.4, 5.2), (3.7, 4.3), (2.8, 3.1)], ref=V(1, 0, 0), ring=28, col=col),
            ["upper_arm." + s], 3.0)
        a, b_ = H("forearm." + s), T("forearm." + s); d = (b_ - a).normalized()
        add(tub("hp_farm" + s, [a - d * 0.6, a + d * 3.0, b_ + d * 0.4], [(3.0, 3.3), (2.5, 2.7), (2.15, 2.2)], ref=V(1, 0, 0), ring=24, col=col),
            ["forearm." + s], 2.0)
        add(ell("hp_fmusc" + s, a + d * 2.6 + V(0, 0.6, 0), (2.9, 2.6, 3.6), col=col, seg=20), ["forearm." + s], 1.5)   # on kol kasi (ust ucte)
        px = H("hand." + s).x
        # kaplan patisi (Storm: conn_04/05): bacaktan genis yuvarlak pati, kalin bilek, 4 iri parmak yayi + icte mahmuz parmagi
        add(ell("hp_fpaw" + s, V(px, 16.3, 2.0), (3.8, 3.6, 2.0), col=col, seg=32), ["hand." + s, "toe_f." + s], 1.5)
        add(tub("hp_wrist" + s, [V(px, 13.8, 5.4), V(px, 14.9, 3.0)], [(2.5, 2.5), (3.2, 2.7)], ref=V(1, 0, 0), ring=24, col=col), ["hand." + s], 1.0)
        add(ell("hp_dew" + s, V(px - sx * 3.2, 14.8, 3.0), (0.8, 1.05, 0.9), col=col, seg=16), ["hand." + s], 1.0)
        for i, ox in enumerate(FTOES):
            add(ell("hp_ftoe%d%s" % (i, s), V(px + ox * sx, FTOE_Y - 0.4 * abs(ox) ** 1.2, 1.65), (1.35, 1.55, 1.55), col=col, seg=20), ["toe_f." + s], 1.0)
        # arka bacak: kalca kasi + uyluk + incik + topuk + pati
        add(ell("hp_ham" + s, V(6.0 * sx, -16.2, 20.4), (4.3, 6.6, 7.4), col=col, seg=32), ["thigh." + s, "hips"], 3.0)
        a, b_ = H("thigh." + s), T("thigh." + s); d = (b_ - a).normalized()
        add(tub("hp_thigh" + s, [a - d * 0.5, a + d * 4.5, b_ + d * 0.6], [(4.7, 5.6), (3.9, 4.6), (2.7, 3.0)], ref=V(1, 0, 0), ring=28, col=col),
            ["thigh." + s], 3.0)
        a, b_ = H("shin." + s), T("shin." + s); d = (b_ - a).normalized()
        add(tub("hp_shin" + s, [a - d * 0.5, a + d * 3.5, b_ + d * 0.4], [(3.0, 3.6), (2.5, 2.9), (1.95, 2.0)], ref=V(1, 0, 0), ring=24, col=col),
            ["shin." + s], 2.0)
        add(ell("hp_calf" + s, a + d * 3.0 + V(0, -0.9, 0.3), (2.4, 2.6, 3.4), col=col, seg=20), ["shin." + s], 1.5)   # baldir kasi
        a, b_ = H("hock." + s), T("hock." + s); d = (b_ - a).normalized()
        add(tub("hp_hock" + s, [a - d * 0.5, b_], [(1.9, 1.9), (2.4, 2.1)], ref=V(1, 0, 0), ring=20, col=col), ["hock." + s], 1.0)
        fx = H("foot." + s).x
        add(ell("hp_hpaw" + s, V(fx, -17.0, 1.9), (3.5, 3.5, 1.9), col=col, seg=32), ["foot." + s, "toe." + s], 1.5)
        add(ell("hp_heel" + s, V(fx, -21.9, 7.6), (1.7, 1.6, 1.9), col=col, seg=20), ["hock." + s, "shin." + s], 1.0)    # topuk ucu (belirgin eklem)
        for i, ox in enumerate(HTOES):
            add(ell("hp_htoe%d%s" % (i, s), V(fx + ox * sx, HTOE_Y - 0.4 * abs(ox) ** 1.2, 1.55), (1.25, 1.45, 1.45), col=col, seg=20), ["toe." + s], 1.0)
    # kuyruklar: dalgali uzun serit (hafif yassi kesit)
    for t, pts in TAILS:
        c = Curve(pts)
        n = 22
        cp = [c.at(c.L * i / n) for i in range(n + 1)]
        rr = [(tail_radius(i / n), tail_radius(i / n) * 0.86) for i in range(n + 1)]
        add(tub("hp_tail_" + t, cp, rr, ref=V(1, 0, 0), ring=28, sub=3, col=col, cap0=0.9, cap1=0.3),
            ["tail_%s_%02d" % (t, k + 1) for k in range(N_TAIL)], 2.0)
    return parts


# ====================================================================== agiz cizgisi (yuz yuzeyinde)
def mouth_path(bvh, n=17):
    """kedi agzi: burun altindan yanaga kadar acik egri (kose yukari-disa cekik). Yuzeyde noktalar + ice yon"""
    pts = []
    for i in range(n):
        u = -1 + 2 * i / (n - 1)
        a = abs(u)
        # ust gorunus: onde y 34.7, koseye dogru geriye y 28.8; yan: z 33.2 -> kosede 34.4
        y_ = 36.3 - 1.9 * a ** 1.5
        z_ = 33.55 + 0.25 * a ** 2
        x_ = u * 2.5
        o = V(x_ * 2.2, y_ + 6.0 * (1 - a), z_)
        d = (V(x_, y_, z_) - o)
        if d.length < 1e-3:
            d = V(0, -1, 0)
        d.normalize()
        hit = bvh.ray_cast(o, d, 40)
        p = hit[0] if hit[0] is not None else V(x_, y_, z_)
        nrm = hit[1] if hit[1] is not None else -d
        pts.append((p.copy(), nrm.copy()))
    return pts


def mouth_cutter(mp, col):
    pts = [p - nr * 0.9 for p, nr in mp]
    rads = []
    for i in range(len(mp)):
        a = abs(-1 + 2 * i / (len(mp) - 1))
        rads.append((max(0.16, 0.3 * (1 - a ** 3)), 2.2))
    return G.tube("cut_mouth", pts, rads, ref=V(0, 0, 1), ring=24, sub=3, col=col, cap0=0.9, cap1=0.9)


def make_body(parts, hcol, gcol):
    bm = bmesh.new()
    for o, _, _ in parts:
        bm.from_mesh(o.data)
    uni = G.obj_from_bm("mt_union", bm, (), hcol)
    mr = uni.modifiers.new("rm", 'REMESH'); mr.mode = 'VOXEL'; mr.voxel_size = 0.2; mr.adaptivity = 0.0
    ms = uni.modifiers.new("sm", 'SMOOTH'); ms.factor = 0.5; ms.iterations = 4
    G.apply_mods(uni)
    # bas: birlesim kirislerini yumusat (kedi kafatasi yuvarlak; kosesiz gecis burun-yanak-cene)
    vg = uni.vertex_groups.new(name="headsm")
    for v in uni.data.vertices:
        w = min(1.0, max(0.0, (v.co.y - 21.0) / 3.0)) * min(1.0, max(0.0, (v.co.z - 29.0) / 2.0))
        w *= min(1.0, max(0.0, (7.0 - abs(v.co.x)) / 1.2)) * min(1.0, max(0.0, (41.0 - v.co.z) / 1.0))
        if w > 0:
            vg.add([v.index], w, 'REPLACE')
    ls = uni.modifiers.new("lsm", 'LAPLACIANSMOOTH'); ls.vertex_group = "headsm"; ls.iterations = 14; ls.lambda_factor = 0.5
    ls.use_volume_preserve = True; ls.use_normalized = True
    G.apply_mods(uni)
    print('MT remesh tris', len(uni.data.polygons))
    bvh_pre = BVHTree.FromObject(uni, bpy.context.evaluated_depsgraph_get())
    pc = bpy.data.objects.new('_precut', uni.data.copy()); hcol.objects.link(pc)
    mp = mouth_path(bvh_pre)
    cut = mouth_cutter(mp, hcol)
    mc = cut.modifiers.new('rm', 'REMESH'); mc.mode = 'VOXEL'; mc.voxel_size = 0.1
    G.apply_mods(cut)
    md = uni.modifiers.new("b", 'BOOLEAN'); md.object = cut; md.operation = 'DIFFERENCE'; md.solver = 'EXACT'
    G.apply_mods(uni)
    bpy.data.objects.remove(cut)
    # agiz boslugu: yarigin arkasinda gercek ic hacim (acilinca zar degil, ici gorunur)
    cav = G.ellipsoid("cut_cavity", V(*CAV_C), CAV_R, seg=40, col=hcol)
    md = uni.modifiers.new("b2", 'BOOLEAN'); md.object = cav; md.operation = 'DIFFERENCE'; md.solver = 'EXACT'
    G.apply_mods(uni)
    bpy.data.objects.remove(cav)
    nt = sum(len(p.vertices) - 2 for p in uni.data.polygons)
    body = bpy.data.objects.new("Matatabi_body", uni.data.copy()); gcol.objects.link(body)
    # agiz yarigi + goz cevresi seyreltilmez (ince yarik ust-alt dudagi birlestirip zar yapiyordu)
    vgd = body.vertex_groups.new(name="dec")
    cl = [p - nr * 0.9 for p, nr in mp]
    for v in body.data.vertices:
        c = v.co
        if c.y < 26.0 or c.z < 30.0:
            vgd.add([v.index], 1.0, 'REPLACE'); continue
        dmin = min((c - q).length for q in cl)
        vgd.add([v.index], 0.0 if dmin < 2.6 else 1.0, 'REPLACE')
    md = body.modifiers.new("dec", 'DECIMATE'); md.ratio = 78000.0 / nt; md.use_symmetry = False
    md.vertex_group = "dec"; md.vertex_group_factor = 1000.0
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
    print("MT body tris", len(body.data.polygons))
    return body, bvh_pre


def eye_frames(bvh):
    """goz merkezi + yuzey normali + yatay eksen (cekik: dis kose yukari)"""
    out = {}
    for s, sx in (("R", 1), ("L", -1)):
        o = V(EYE_X * sx * 1.25, 52, EYE_Z)
        hit = bvh.ray_cast(o, (V(EYE_X * sx, 30, EYE_Z) - o).normalized(), 60)
        c = hit[0]; n = hit[1].normalized()
        n = (n + V(0, 0.85, 0)).normalized()
        ax = V(sx, 0, 0); ax = (ax - n * ax.dot(n)).normalized()
        up = -n.cross(ax) * sx            # v10: gercekten yukari (+Z); v9'da asagi bakiyordu -> egim ters (uykulu) cikiyordu
        tl = math.radians(EYE_TILT)
        ax2 = (ax * math.cos(tl) + up * math.sin(tl) * 1.0).normalized()      # dis kose yukari
        up2 = -n.cross(ax2) * sx
        out[s] = (c, n, ax2, up2, sx)
    return out


# ====================================================================== govde boyamasi (numpy, 3B konumdan)
def paint_body(geo, bdef, bvh_pre, mp, eyes):
    import numpy as np
    vnoise = S.vnoise
    pos, nrm, ao = geo["pos"], geo["nrm"], geo["ao"]
    valid = pos[..., 0] > -9000
    pt = S.Painter(pos, nrm, valid)
    P = pt.P; Nn = pt.N
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    rnd = random.Random(7)
    tails = [Curve(p) for _, p in TAILS]
    # bolge: kuyruk / bacak / bas / govde
    tdist = np.full(len(P), 1e9); ttan = np.zeros((len(P), 3))
    for c in tails:
        C = np.array([tuple(q) for q in c.P[::3]])
        for i in range(len(C) - 1):
            a = C[i]; b = C[i + 1]; ab = b - a
            t = np.clip(((P - a) @ ab) / max(ab @ ab, 1e-9), 0, 1)
            d = np.linalg.norm(P - (a + t[:, None] * ab), axis=1)
            better = d < tdist
            tdist = np.where(better, d, tdist)
            ttan[better] = ab / np.linalg.norm(ab)
    is_tail = (tdist < 4.2) & (y < -22.5)
    is_head = (y > 21.0) & (z > 29.0)
    is_leg = (z < 14.5) & ~is_tail
    # yuz ozel bolgeleri
    ec = {s: np.array(tuple(e[0])) for s, e in eyes.items()}
    face_keep = np.zeros(len(P), dtype=bool)
    for s, (c, n_, ax, up, sx) in eyes.items():
        d = P - np.array(tuple(c))
        u = d @ np.array(tuple(ax)); v = d @ np.array(tuple(up))
        face_keep |= (np.hypot(u / 4.2, v / 3.0) < 1.0) & (np.abs(d @ np.array(tuple(n_))) < 2.4)
    MP = np.array([tuple(p) for p, _ in mp])

    def dist_poly(Q, C):
        best = np.full(len(Q), 1e9); bt = np.zeros(len(Q))
        for i in range(len(C) - 1):
            a = C[i]; b = C[i + 1]; ab = b - a
            t = np.clip(((Q - a) @ ab) / max(ab @ ab, 1e-9), 0, 1)
            d = np.linalg.norm(Q - (a + t[:, None] * ab), axis=1)
            better = d < best
            best = np.where(better, d, best); bt = np.where(better, (i + t) / (len(C) - 1), bt)
        return best, bt
    md, mt = dist_poly(P, MP)
    near_face = is_head & (y > 29.0)
    # agiz yarigi (kesici 3 m derin): tavan / taban yuzeyleri acilinca gorunur -> hepsi agiz ici rengi
    mdc = np.full(len(P), 1e9)
    def _hz(nr):
        h_ = V(nr.x, nr.y, 0.0)
        return h_.normalized() if h_.length > 1e-4 else V(0, 1, 0)
    for dep in (0.6, 1.2, 1.8, 2.3):
        MPc = np.array([tuple(p - nr * 0.9 - _hz(nr) * dep) for p, nr in mp])
        dd_, _ = dist_poly(P, MPc)
        mdc = np.minimum(mdc, dd_ - (0.0 if dep < 0.5 else 0.25))
    mouth_in = near_face & (mdc < 0.34)
    cav_d = ((x - CAV_C[0]) / (CAV_R[0] + 0.2)) ** 2 + ((y - CAV_C[1]) / (CAV_R[1] + 0.12)) ** 2 + ((z - CAV_C[2]) / (CAV_R[2] + 0.2)) ** 2
    mouth_in |= is_head & (cav_d < 1.0)
    # pembe dudak: agiz cizgisinin hemen cevresi (onde kalin, kosede ince), ic yuzey koyu pembe
    lipw = 0.62 * (1.0 - 0.45 * np.abs(2 * mt - 1))      # 2026-12-22 oyuncu "lips apparent": pembe dudak gorunur (face_storm.png), agiz acilinca da kenari cerceveler
    lip = near_face & ((md < lipw) | (mdc < 0.95)) & ~mouth_in
    # kapali agiz: burundan inen filtrum + kisa ters-Y agiz cizgisi (ince murekkep; kirmizi gorunmez)
    mline = near_face & (md < 0.11) & ~mouth_in
    mline |= (np.abs(x) < 0.09) & (z < 35.95) & (z > 33.6) & (y > 35.0) & (Nn[:, 1] > 0.3)
    nose = (np.abs(x) < 1.05 * np.clip((z - 35.5) / 1.3, 0, 1)) & (z < 37.4) & (y > 35.6) & (Nn[:, 1] > 0.2)      # iri burun (2026-12-22)
    # --- desen: siyah sarmal kivrimlar + kancali alev izleri (Matatabi.png: kalin, yogun, yuzeyin ~%30'u)
    seeds_ok = ~face_keep & ~mouth_in & ~lip & ~nose & (z > 0.9) & (Nn[:, 2] > -0.75)
    cand = np.nonzero(seeds_ok)[0]
    rng = np.random.default_rng(5); rng.shuffle(cand)
    seeds = []
    for ci in cand[:90000]:
        p = P[ci]
        if is_head[ci] and y[ci] > 24.5:
            continue
        md_ = 4.6 if is_tail[ci] else (3.8 if (is_leg[ci] or is_head[ci]) else 7.0)
        ok = True
        for q in seeds[-400:]:
            if np.sum((P[q] - p) ** 2) < md_ * md_:
                ok = False; break
        if ok:
            seeds.append(ci)
    print("MT marks", len(seeds))
    for ci in seeds:
        p = P[ci]; n_ = Nn[ci]
        if is_tail[ci]:
            flow = Vector(ttan[ci]) * -1; sc = 0.75
        elif is_leg[ci]:
            flow = V(0, -0.3, -1); sc = 0.6
        elif is_head[ci]:
            flow = V(0, -0.4, 1.0) if z[ci] > 38 else V(0, -1, 0.2); sc = 0.5
        else:
            flow = V(0, -1, 0.3); sc = 1.0
        ang = rnd.uniform(-0.7, 0.7)
        flow = Quaternion(Vector(n_), ang) @ flow
        if rnd.random() < 0.55:
            r0 = rnd.uniform(2.2, 3.8) * sc; W = rnd.uniform(0.6, 0.95) * sc
            st, dots = S.spiral_stroke(r0, rnd.uniform(1.0, 1.5), W)
            # sarmalin dis ucundan akis yonune uzanan kuyruk (6 / virgul bicimi)
            ex, ey = st[0][0][-1]
            ln = rnd.uniform(3.5, 7.0) * sc
            tail_ = [(ex + (0.15 * ln * math.sin(k / 6 * 2.4)), ey - ln * k / 6) for k in range(7)]
            st = st + [(tail_, W * 0.9)]
            if rnd.random() < 0.5:
                st[0] = ([(-a, b) for a, b in st[0][0]], st[0][1])
        else:
            L = rnd.uniform(8.0, 13.0) * sc; W = rnd.uniform(0.6, 1.0) * sc
            st, dots = S.flame_stroke(rnd, L, W)
        pt.stamp(tuple(p), tuple(n_), tuple(flow), st, dots, depth=2.2 * max(sc, 0.6), taper=0.6)
    # --- karin alti siyah (alev disli sinir) + cene alti siyah
    tooth = 0.12 * np.sin(y * 1.7 + 0.5 * np.sin(x * 2.1)) + 0.08 * np.sin(y * 3.9)
    belly = (~is_tail) & (~is_leg) & (Nn[:, 2] < -0.35 + tooth) & (y > -24) & (y < 21) & (z < 21)
    chin = is_head & (Nn[:, 2] < -0.65 + tooth) & (y > 26) & ~mouth_in & ~lip
    leg_in = is_leg & (Nn[:, 0] * np.sign(x) < -0.55 + tooth) & (z > 3.5)
    # --- goz yamalari: V gibi burun koprusunde birlesen kalin siyah (goz cevresi + ic koseden asagi-ice)
    patch = np.zeros(len(P), dtype=bool); sock = np.zeros(len(P), dtype=bool)
    for s, (c, n_, ax, up, sx) in eyes.items():
        d = P - np.array(tuple(c))
        u = d @ np.array(tuple(ax)); v = d @ np.array(tuple(up))
        h = np.abs(d @ np.array(tuple(n_)))
        Un = u / (EYE_W * 1.02); Vn = v / (EYE_H * 1.05 * np.clip(1 - Un * Un, 0.03, 1) ** 0.7)
        e = np.hypot(Un, Vn)
        pass
        sock |= (np.hypot(u / 2.0, v / 1.45) < 1.0) & (h < 1.8)
        # ic koseden burun koprusune inen kol
        a = np.array(tuple(c)) - np.array(tuple(ax)) * 0.9
        b = np.array((0.9 * sx, 36.8, 37.0))
        ab = b - a; t = np.clip(((P - a) @ ab) / (ab @ ab), 0, 1)
        dd = np.linalg.norm(P - (a + t[:, None] * ab), axis=1)
        pass
    # alinda yukari cikan siyah alev darbeleri (kaynak: alin + kulaklar arasi)
    # yuz: kaplan cizgileri (face_front / face_34_close: alindan geriye yelpaze, goz ustunde ofkeli kas izi, yanakta geriye yatay)
    def stripe(c0, view, flow, L, W, bend=0.08, seed=0):
        hit = bvh_pre.ray_cast(c0 + view * 8, -view, 20)
        if hit[0] is None:
            return
        r_ = random.Random(seed)
        pts = [(L * bend * math.sin(j / 10 * math.pi) * (1 if r_.random() < 0.5 else -1), -L / 2 + L * j / 10) for j in range(11)]
        pt.stamp(tuple(hit[0]), tuple(hit[1]), tuple(flow), [(pts, W)], [], depth=1.6, taper=0.7)
    for i, ox in enumerate((-2.6, -1.3, 0.0, 1.3, 2.6)):
        stripe(V(ox, 30.6 - 0.3 * abs(ox), 41.6), V(0, 0.6, 1).normalized(), V(ox * 0.25, -0.7, 1.0), 5.5 - 0.4 * abs(ox), 0.42, seed=i)
    for sx in (1, -1):
        for k in range(4):
            stripe(V(sx * 6.4, 31.0 - 1.4 * k, 36.6 - 0.7 * k), V(sx, 0.3, 0).normalized(), V(0, -1, 0.12 - 0.05 * k), 4.6 - 0.4 * k, 0.4, seed=20 + k)
        # ofkeli kas kamasi: goz ustunde ic kosede alcak, dis kosede yuksek kalin siyah
        ce, ne, axe, upe, _ = eyes["R" if sx > 0 else "L"]
        fl = (axe * math.cos(math.radians(28)) + upe * math.sin(math.radians(28))).normalized()
        pts = [(0.0, -1.7 + 3.4 * j / 10) for j in range(11)]
        pt.stamp(tuple(ce + upe * 0.85 - axe * 0.35), tuple(ne), tuple(fl), [(pts, 0.3)], [], depth=1.2, taper=0.5)
        # burun koprusu hirlama kirisiklari + kaslar arasi dikey cizgi
        stripe(V(sx * 0.9, 35.0, 37.9), V(0, 0.6, 1).normalized(), V(1, 0, 0.15 * sx), 1.6, 0.13, bend=0.15, seed=40)
        stripe(V(sx * 0.9, 34.4, 38.3), V(0, 0.6, 1).normalized(), V(1, 0, 0.2 * sx), 1.5, 0.12, bend=0.15, seed=41)
        stripe(V(sx * 0.45, 32.9, 39.4), V(0, 0.8, 0.6).normalized(), V(0.1 * sx, -0.3, 1), 1.8, 0.12, bend=0.1, seed=42)
        stripe(V(sx * 1.7, 35.6, 37.6), V(0, 0.4, 1).normalized(), V(sx * 0.3, -1, 0.3), 2.6, 0.28, seed=30)
        stripe(V(sx * 2.6, 34.4, 37.2), V(sx * 0.3, 0.6, 1).normalized(), V(sx * 0.5, -1, 0.2), 2.4, 0.26, seed=31)
    # v10 ofkeli yuz: goz ustunde kalin siyah alev V'leri (Storm face_storm: kas arasindan yukari-disa yayilan alev firca izleri)
    def flame_mark(c0, view, flow, L, W, bend=0.12, flick=0.06, depth=1.6):
        hit = bvh_pre.ray_cast(c0 + view * 8, -view, 20)
        if hit[0] is None:
            return
        pts = [(L * (bend * math.sin(j / 12 * math.pi * 0.9) + flick * math.sin(j / 12 * 2 * math.pi) * j / 12), -L / 2 + L * j / 12) for j in range(13)]
        pt.stamp(tuple(hit[0]), tuple(hit[1]), tuple(flow), [(pts, W)], [], depth=depth, taper=0.42)
    for sx in (1, -1):
        # kas V'si: burun koprusunden goz ic kosesi ustune, oradan yukari-disa
        flame_mark(V(sx * 0.75, 33.9, 38.9), V(0, 0.75, 1).normalized(), V(sx * 0.5, -0.3, 1.0), 4.4, 0.34, bend=0.1 * sx)
        flame_mark(V(sx * 2.0, 33.1, 40.0), V(sx * 0.2, 0.6, 1).normalized(), V(sx * 0.75, -0.45, 0.8), 5.0, 0.48, bend=0.12 * sx)
        flame_mark(V(sx * 3.6, 32.0, 40.4), V(sx * 0.35, 0.6, 1).normalized(), V(sx * 0.95, -0.55, 0.45), 4.6, 0.46, bend=0.1 * sx)
        flame_mark(V(sx * 5.0, 30.8, 39.8), V(sx * 0.7, 0.5, 0.6).normalized(), V(sx * 0.65, -0.9, 0.25), 4.2, 0.42, bend=0.08 * sx)
        # goz altindan yanaga geriye
        flame_mark(V(sx * 4.3, 32.2, 37.4), V(sx * 0.6, 0.8, 0.0).normalized(), V(sx * 0.45, -1.0, -0.05), 3.8, 0.42, bend=0.06 * sx)
        flame_mark(V(sx * 3.3, 33.2, 36.8), V(sx * 0.4, 0.9, 0.1).normalized(), V(sx * 0.6, -0.9, -0.15), 3.2, 0.36, bend=0.06 * sx)
    # yanakta yatay biyik cizgileri (3 her yanda)
    for sx in (1, -1):
        for k in range(3):
            c0 = V(3.8 * sx, 32.0 - 0.4 * k, 35.6 - 0.75 * k)
            hit = bvh_pre.ray_cast(c0 + V(6 * sx, 6, 0), (c0 - (c0 + V(6 * sx, 6, 0))).normalized(), 30)
            if hit[0] is None:
                continue
            pts = [(-1.6 + 3.2 * j / 8, 0.15 * math.sin(j / 8 * math.pi)) for j in range(9)]
            pt.stamp(tuple(hit[0]), tuple(hit[1]), (0, 0, 1), [(pts, 0.2)], [], depth=1.5, taper=0.5)
    # kulak ici koyu (on yuz)
    earin = np.zeros(len(P), dtype=bool)
    bone = {b[0]: b for b in bdef}
    for s, sx in (("R", 1), ("L", -1)):
        a = np.array(tuple(bone["ear.%s_1" % s][1])); b = np.array(tuple(bone["ear.%s_2" % s][2]))
        ab = b - a; t = np.clip(((P - a) @ ab) / (ab @ ab), 0, 1)
        dd = np.linalg.norm(P - (a + t[:, None] * ab), axis=1)
        earin |= (dd < 2.2 * (1 - t) + 0.1) & (Nn[:, 1] > 0.25) & (t > 0.05) & (t < 0.85)
    # --- renk (alev dokusu: 3 ton bulut lekeleri, toon sinirlari keskin)
    n1 = vnoise(P, 0.16, 1) * 0.6 + vnoise(P, 0.45, 2) * 0.4
    n2 = vnoise(P * np.array([1.0, 0.6, 1.4]), 0.33, 3)
    col = np.array(C_BLUE)[None, :].repeat(len(P), 0)
    # leke yok: orta mavi govde + yukari yalayan acik camgobegi alev izleri (z boyunca uzamis)
    lick = vnoise(P * np.array([1.0, 1.0, 0.3]), 0.42, 9) * 0.75 + vnoise(P, 1.1, 10) * 0.25
    col = np.where((lick > 0.66)[:, None], np.array(C_LIGHT), col)
    col = np.where((lick > 0.76)[:, None], np.array(C_PALE), col)
    col *= (0.96 + 0.06 * vnoise(P, 2.7, 5))[:, None]
    # yuz (Storm: tek ton temiz mavi, burun-biyik yastiklari acik; leke yok)
    fz = is_head & (y > 23.0)
    col = np.where(fz[:, None], np.array(C_BLUE), col)
    padl = np.zeros(len(P), dtype=bool)
    for sx_ in (1, -1):
        padl |= ((x - 1.32 * sx_) / 1.75) ** 2 + ((y - 34.6) / 1.9) ** 2 + ((z - 34.35) / 1.45) ** 2 < 1.0
    padl |= ((x / 1.9) ** 2 + ((y - 33.6) / 2.4) ** 2 + ((z - 32.6) / 1.3) ** 2 < 1.0)
    col = np.where((fz & padl)[:, None], np.array(C_LIGHT), col)
    col = np.where((fz & sock)[:, None], col * 0.86 + np.array(C_DEEP) * 0.14, col)
    # isik yonu ustte acik: ust yuzeyler biraz acik, alt yuzeyler koyu mavi (anime govde golgesi)
    up = np.clip(Nn[:, 2], -1, 1)
    col = np.where((up < -0.2)[:, None], col * 0.78 + np.array(C_DEEP) * 0.22, col)
    aov = ao.reshape(-1)[pt.idx]
    t = np.clip((aov - 0.55) / 0.12, 0, 1)
    col = col * (0.80 + 0.20 * t)[:, None]
    # koyu mavi hale: siyah desenin hemen cevresi (anime: siyah izlerin kenari lacivert)
    m = np.clip(pt.mark, 0, 1)[:, None]
    col = col * (1 - m) + np.array(C_INK) * m
    blk = (belly | chin | leg_in | patch | earin | mline)[:, None]
    col = np.where(blk, np.array(C_INK), col)
    # pati: Storm'daki gibi acik mavi ust, altta koyu yastiklar (avuc yastigi + 4 parmak yastigi)
    paw = (z < 4.0) & ~is_tail
    col = np.where(paw[:, None], col * 0.4 + np.array(C_PALE) * 0.6, col)
    pads = np.zeros(len(P), dtype=bool)
    under = (Nn[:, 2] < -0.45) & (z < 0.9)
    for (cx, cy, toes, ty) in ((6.6, 16.0, FTOES, FTOE_Y - 0.1), (-6.6, 16.0, FTOES, FTOE_Y - 0.1), (7.0, -17.2, HTOES, HTOE_Y - 0.1), (-7.0, -17.2, HTOES, HTOE_Y - 0.1)):
        sg = 1 if cx > 0 else -1
        pads |= under & (((x - cx) / 2.0) ** 2 + ((y - cy) / 1.7) ** 2 < 1.0)
        for ox in toes:
            pads |= under & (np.hypot(x - (cx + ox * sg), y - (ty - 0.4 * abs(ox) ** 1.2)) < 0.88)
        # parmak arasi koyu cizgi (ust yuz): Storm'daki ayrik parmaklar
        for o1, o2 in zip(toes[:-1], toes[1:]):
            mx = cx + 0.5 * (o1 + o2) * sg; my = ty - 0.4 * (0.5 * (abs(o1) + abs(o2))) ** 1.2
            pads |= (~under) & (np.abs(x - mx) < 0.14) & (y > my - 0.9) & (y < my + 1.6) & (z > 0.5) & (z < 3.2)
    col = np.where(pads[:, None], np.array((0.10, 0.12, 0.27)), col)
    col = np.where(nose[:, None], np.array(C_NOSE), col)
    col = np.where(lip[:, None], np.array(C_LIP), col)
    col = np.where(mouth_in[:, None], np.array(C_MOUTH), col)
    # yarik agzi (kapaliyken gorunen ince kenar) koyu: kan gibi pembe cizgi yok
    col = np.where((mouth_in & (md < 0.85))[:, None], np.array((0.10, 0.06, 0.14)), col)
    img = np.zeros((TEX * TEX, 4), dtype=np.float32); img[:, 3] = 1
    img[:, :3] = np.array(C_BLUE)
    img[pt.idx, :3] = np.clip(col, 0, 1)
    p = os.path.join(TMP, "tex", "matatabi_body.png")
    S.save_png(p, img.reshape(TEX, TEX, 4))
    return p


def mat_img(name, path, emit=0.0, rough=0.9, alpha=False):
    m = S.mat_img(name, path, rough)
    if emit > 0:
        nt = m.node_tree; b = nt.nodes["Principled BSDF"]
        n = [l.from_node for l in nt.links if l.to_socket == b.inputs["Base Color"]][0]
        nt.links.new(n.outputs["Color"], b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = emit
    return m


# ====================================================================== alev dilleri (kendi agi + titreme sekil anahtarlari)
def tex_flame():
    """alev dili dokusu: v boyunca (0 kok, 1 uc) orta mavi -> acik -> buz mavisi uc; ortada siyah kivrik cizgi; kenar lacivert"""
    import numpy as np
    Tn = 512
    v, u = np.meshgrid((np.arange(Tn) + 0.5) / Tn, (np.arange(Tn) + 0.5) / Tn, indexing='ij')
    col = np.ones((Tn, Tn, 3)) * np.array(C_BLUE)
    col = np.where((v > 0.30)[..., None], np.array(C_LIGHT), col)
    col = np.where((v > 0.62)[..., None], np.array(C_PALE), col)
    col = np.where((v > 0.85)[..., None], np.array((0.86, 0.97, 1.0)), col)
    edge = np.abs(u - 0.5) * 2
    # v10: parlak camgobegi kenar (alev katmani zayif okunuyordu); kokte kenar ince, uca dogru kalinlasir
    ew = 0.80 - 0.22 * v
    col = np.where((edge > ew)[..., None], np.array((0.50, 0.93, 1.0)), col)
    col = np.where((edge > ew + 0.13)[..., None], np.array((0.80, 1.0, 1.0)), col)
    img = np.ones((Tn, Tn, 4), dtype=np.float32); img[..., :3] = col
    # yari saydam mavi ates: kokte dolu, uca dogru seffaf; kenar parlak ve daha opak
    img[..., 3] = np.clip(0.95 - 0.45 * v ** 1.4, 0.45, 1.0) * np.where(edge > ew, 0.92, 0.85)
    p = os.path.join(TMP, "tex", "matatabi_flames.png"); S.save_png(p, img)
    return p


def tongue_pts(base, d, side, L, W, bend, wav, ph, ring=6, n=9):
    """yassi alev dili: kokten d yonunde S kivrimli. side = kivrimin yattigi yon (yuzeyden disa). Kose listesi (n halka x ring + uc)."""
    d = d.normalized(); side = (side - d * side.dot(d)).normalized(); wid = d.cross(side).normalized()
    out = []
    for i in range(n):
        t = i / n
        c = base + d * (L * t) + side * (L * (bend * t * t + wav * 0.12 * math.sin(t * math.pi * 1.6 + ph))) - d * (L * 0.18 * max(0.0, t - 0.7) ** 2 / 0.09 * abs(bend))
        w = W * (math.sin(math.pi * min(1.0, 0.25 + t * 0.9)) ** 0.6) * (1 - t) ** 0.8
        th = w * 0.2 + 0.05
        for j in range(ring):
            a = 2 * math.pi * j / ring
            out.append(c + wid * (w * math.cos(a)) + side * (th * math.sin(a)))
    c = base + d * L * 0.97 + side * (L * (bend * 1.25 + wav * 0.12 * math.sin(math.pi * 1.6 + ph)))
    out.append(c)
    return out


def tongue_topo(ring=6, n=9):
    fs = []; uvs = []
    for i in range(n - 1):
        for j in range(ring):
            j2 = (j + 1) % ring
            a = i * ring + j; b = i * ring + j2; c = (i + 1) * ring + j2; d_ = (i + 1) * ring + j
            fs.append((a, b, c, d_))
            u0 = 0.5 + 0.5 * math.cos(2 * math.pi * j / ring); u1 = 0.5 + 0.5 * math.cos(2 * math.pi * j2 / ring)
            uvs.append([(u0, i / n), (u1, i / n), (u1, (i + 1) / n), (u0, (i + 1) / n)])
    tip = n * ring
    for j in range(ring):
        j2 = (j + 1) % ring
        fs.append(((n - 1) * ring + j, (n - 1) * ring + j2, tip))
        u0 = 0.5 + 0.5 * math.cos(2 * math.pi * j / ring); u1 = 0.5 + 0.5 * math.cos(2 * math.pi * j2 / ring)
        uvs.append([(u0, (n - 1) / n), (u1, (n - 1) / n), (0.5, 1.0)])
    return fs, uvs


def flame_specs(bvh, bdef):
    """her alev dili: (kok, yon, yan, boy, en, bukum, dalga, faz, kemik agirliklari)"""
    rnd = random.Random(11)
    bone = {b[0]: b for b in bdef}
    specs = []

    def snap(p, out):
        hit = bvh.ray_cast(p + out * 12, -out, 30)
        if hit[0] is None:
            return None, None
        return hit[0] - hit[1] * 0.35, hit[1]

    def bw_near(p, names):
        ds = sorted((S.seg_dist(p, bone[b][1], bone[b][2]), b) for b in names)
        d0, b0 = ds[0]
        if len(ds) > 1 and ds[1][0] - d0 < 2.0:
            w1 = math.exp(-(ds[1][0] - d0) / 0.8)
            return {b0: 1.0 / (1 + w1), ds[1][1]: w1 / (1 + w1)}
        return {b0: 1.0}
    spine = ["hips", "spine_01", "spine_02", "chest", "neck_01", "neck_02", "head"]
    # sirt / ense yelesi: geriye savrulan alev dilleri
    for i in range(40):
        t = i / 39
        yy = 19.0 - t * 43.0
        p0 = V(rnd.uniform(-0.8, 0.8), yy, 50)
        b, n_ = snap(p0, V(0, 0, 1))
        if b is None:
            continue
        L = (11.0 if t < 0.25 else 9.5) * rnd.uniform(0.8, 1.25)
        specs.append((b, V(rnd.uniform(-0.4, 0.4), -0.7, 1.0), n_, L, L * 0.34, rnd.uniform(0.3, 0.55), rnd.uniform(0.6, 1.2), rnd.uniform(0, 6.28),
                      bw_near(b, spine)))
    # yanak tutamlari (geriye-disa), kulak arkasi
    for s, sx in (("R", 1), ("L", -1)):
        for k in range(4):
            p0 = V(sx * 7.5, 29.4 - 1.1 * k, 36.6 - 1.0 * k)
            b, n_ = snap(p0, V(sx, 0.2, -0.1).normalized())
            if b is None:
                continue
            L = rnd.uniform(6.0, 8.0)
            specs.append((b, V(sx * 0.6, -1, 0.5 - 0.1 * k), V(0, 0, 1), L * 1.25, L * 0.36, rnd.uniform(-0.2, 0.2), 0.8, rnd.uniform(0, 6.28), {"head": 1.0}))
        # v10: kas ustu alev dilleri (Storm: goz ustunden yukari-geri yalayan alev), siluet icin kisa
        for k in range(2):
            p0 = V(sx * (3.4 + 1.6 * k), 31.0 - 1.0 * k, 41.0)
            b, n_ = snap(p0, V(sx * 0.3, 0.5, 1).normalized())
            if b is None:
                continue
            L = 5.0 - 0.6 * k
            specs.append((b, V(sx * 0.45, -0.8, 1.0), n_, L, L * 0.32, rnd.uniform(0.2, 0.35), 0.8, rnd.uniform(0, 6.28), {"head": 1.0}))
        # dirsek arkasi (on bacak), topuk arkasi (arka bacak), omuz ustu
        # v11: kemik eklemlerine gore (ince bacak: dil kisa)
        el_ = bone["upper_arm." + s][2]; hk_ = bone["shin." + s][2]; kn_ = bone["thigh." + s][2]
        for (bn, pp, dd, L0) in (("upper_arm." + s, el_ + V(0.4 * sx, -0.4, 0.4), V(0, -1, -0.2), 3.6),
                                 ("forearm." + s, el_.lerp(bone["forearm." + s][2], 0.35) + V(0.2 * sx, -0.6, 0), V(0, -1, -0.5), 2.8),
                                 ("shin." + s, hk_ + V(0.2 * sx, -0.6, 0.6), V(0, -1, 0.3), 3.4),
                                 ("thigh." + s, kn_.lerp(bone["thigh." + s][1], 0.45) + V(0.2 * sx, -3.0, 0), V(0, -1, 0.2), 4.0),
                                 ("scapula." + s, V(5.2 * sx, 17.6, 28.5), V(0.4 * sx, -1, 0.6), 4.0)):
            b, n_ = snap(pp, V(sx, -0.6, 0).normalized())
            if b is None:
                continue
            for k in range(2):
                L = L0 * 1.5 * rnd.uniform(0.75, 1.1)
                specs.append((b + V(0, 0, -1.6 * k), dd, n_, L, L * 0.34, rnd.uniform(0.1, 0.3), 0.8, rnd.uniform(0, 6.28), {bn: 1.0}))
    # yan bogurler: yukari-geri yalayan diller (Akatsuki_vs_Matatabi: silueti alev kenari)
    for sx in (1, -1):
        for i in range(7):
            yy = 14.0 - i * 5.2 + rnd.uniform(-1, 1)
            b, n_ = snap(V(sx * 30, yy, 23.5 + rnd.uniform(-2, 3)), V(sx, 0, 0))
            if b is None:
                continue
            L = rnd.uniform(5.0, 7.0)
            specs.append((b, V(sx * 0.3, -0.7, 1.0), n_, L * 1.3, L * 0.34, rnd.uniform(0.25, 0.45), 0.9, rnd.uniform(0, 6.28), bw_near(b, spine)))
    # gogus / karin alti: asagi-geri sarkan diller
    for i in range(10):
        yy = 14.0 - i * 3.2
        b, n_ = snap(V(rnd.uniform(-2.5, 2.5), yy, -10), V(0, 0, -1))
        if b is None:
            continue
        L = rnd.uniform(4.5, 6.5)
        specs.append((b, V(0, -0.8, -1), n_, L, L * 0.34, rnd.uniform(0.1, 0.25), 0.8, rnd.uniform(0, 6.28), bw_near(b, spine)))
    # kuyruklar: iki kenarda dil sirasi + ucta 3 dilli catal
    for t, pts in TAILS:
        c = Curve(pts)
        names = ["tail_%s_%02d" % (t, k + 1) for k in range(N_TAIL)]
        for side_ in (1, -1):
            for i in range(20):
                s_ = c.L * (0.08 + 0.86 * i / 19 + rnd.uniform(-0.02, 0.02))
                p = c.at(s_); tg = c.tan(s_)
                lat = tg.cross(V(0, 0, 1)).normalized() * side_
                r = tail_radius(s_ / c.L) * 0.8
                b = p + lat * r
                L = rnd.uniform(6.5, 9.0) * (1.0 - 0.2 * s_ / c.L)
                specs.append((b, (tg * 1.0 + lat * 0.85).normalized(), V(0, 0, 1), L, L * 0.36, rnd.uniform(0.25, 0.45) * side_, 0.9, rnd.uniform(0, 6.28),
                              bw_near(b, names)))
        p = c.at(c.L * 0.96); tg = c.tan(c.L * 0.96)
        for k, a in enumerate((-0.9, -0.45, 0.0, 0.45, 0.9)):
            lat = tg.cross(V(0, 0, 1)).normalized()
            d = (tg + lat * a).normalized()
            L = 14.0 if k == 2 else 10.0
            specs.append((p, d, V(0, 0, 1), L, L * 0.42, 0.2 * (1 if a >= 0 else -1), 1.0, rnd.uniform(0, 6.28), {names[-1]: 1.0}))
    return specs


def build_flames(gcol, bvh, bdef, arm):
    specs = flame_specs(bvh, bdef)
    fs, uvs = tongue_topo()
    nv1 = len(tongue_pts(V(0, 0, 0), V(0, 1, 0), V(0, 0, 1), 1, 1, 0, 0, 0))
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap")
    for sp in specs:
        b, d, sd, L, W, bend, wav, ph, _ = sp
        vv = [bm.verts.new(p) for p in tongue_pts(b, d, sd, L, W, bend, wav, ph)]
        for f, uv in zip(fs, uvs):
            face = bm.faces.new([vv[i] for i in f])
            face.smooth = True
            for lp, u in zip(face.loops, uv):
                lp[uvl].uv = u
    me = bpy.data.meshes.new("Matatabi_flames"); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new("Matatabi_flames", me); gcol.objects.link(ob)
    mf = mat_img("M_matatabi_flames", tex_flame(), emit=1.8)
    nt = mf.node_tree; bsd = nt.nodes["Principled BSDF"]
    tx = [n for n in nt.nodes if n.type == 'TEX_IMAGE'][0]
    nt.links.new(tx.outputs["Alpha"], bsd.inputs["Alpha"])
    mf.blend_method = 'BLEND'
    try:
        mf.shadow_method = 'NONE'
    except Exception:
        pass
    me.materials.append(mf)
    # titreme: iki sekil anahtari (dil ucu baska yone kivrilir + uzar / kisalir)
    ob.shape_key_add(name="Basis")
    for kn, dph, dl, db in (("flicker_a", 1.9, 1.18, 0.22), ("flicker_b", -2.3, 0.86, -0.2)):
        k = ob.shape_key_add(name=kn)
        co = []
        for sp in specs:
            b, d, sd, L, W, bend, wav, ph, _ = sp
            for p in tongue_pts(b, d, sd, L * dl, W, bend + db, wav * 1.4, ph + dph):
                co.extend((p.x, p.y, p.z))
        k.data.foreach_set("co", co)
    # deri: her dil kendi kemik(ler)ine
    vg = {}
    for i, sp in enumerate(specs):
        for bn, w in sp[8].items():
            if bn not in vg:
                vg[bn] = ob.vertex_groups.new(name=bn)
            vg[bn].add(list(range(i * nv1, (i + 1) * nv1)), w, 'REPLACE')
    md = ob.modifiers.new("Armature", 'ARMATURE'); md.object = arm
    ob.parent = arm
    # titreme aksiyonu (sekil anahtari, 1 sn dongu) - glTF'te ayri 'flame_flicker' animasyonu
    sk = me.shape_keys; sk.animation_data_create()
    act = bpy.data.actions.new("flame_flicker"); act.use_fake_user = True
    sk.animation_data.action = act
    ka, kb = sk.key_blocks["flicker_a"], sk.key_blocks["flicker_b"]
    for f in range(0, 31, 3):
        ph = 2 * math.pi * f / 30
        ka.value = 0.5 + 0.5 * math.sin(ph); kb.value = 0.5 + 0.5 * math.sin(ph * 2 + 1.3)
        ka.keyframe_insert("value", frame=f); kb.keyframe_insert("value", frame=f)
    for fc in act.fcurves:
        for kp in fc.keyframe_points:
            kp.interpolation = 'LINEAR'
    tr = sk.animation_data.nla_tracks.new(); tr.name = "flame_flicker"
    tr.strips.new("flame_flicker", 0, act)
    sk.animation_data.action = None
    print("MT flames", len(specs), len(me.vertices))
    return ob, len(specs)


# ====================================================================== yuz parcalari: goz, disler + pence, agiz ici
def eye_shape(u, v):
    """goz parametresi (u -1 ic/burun .. +1 dis, v -1 alt .. +1 ust) -> goz duzleminde (X, Y) m.
    Ofkeli badem: ust kapak ice dogru alcalir (ic kose burna dogru sarkik uc), dis kose yukari kivrik; alt kapak hafif."""
    import numpy as np
    u = np.asarray(u, dtype=float); v = np.asarray(v, dtype=float)
    env = np.maximum(0.0, 1 - u * u) ** 0.55
    env = np.sqrt(np.maximum(0.0, 1 - u * u))                     # 2026-12-22: yuvarlak goz (badem degil)
    top = EYE_H * env
    bot = EYE_H * 0.92 * env
    droop = -EYE_H * 0.10 * np.maximum(0.0, -u) ** 1.7
    lift = EYE_H * 0.05 * np.maximum(0.0, u) ** 2.2
    Y = np.where(v >= 0, v * top, v * bot) + droop + lift
    return u * EYE_W, Y


EYE_LID_TOP = 0.80     # v > bu: kalin siyah ust kapak (+ kas golgesi)
EYE_LID_BOT = -0.86    # v < bu: alt kapak cizgisi
EYE_OPEN_U = 0.92      # |u| > bu: sivri siyah kose kanatlari


def tex_eyes():
    """iki yari: sol yari SARI (sag goz), sag yari YESIL (sol goz). Badem goz: siyah kalin ust kapak irisi capraz keser,
    yuvarlak iris (kapak altinda kesik), dikey yarik bebek, irisin altinda ince acik serit, sivri siyah koseler."""
    import numpy as np
    W_, H_ = 512, 256
    yy, xx = np.meshgrid((np.arange(H_) + 0.5) / H_, (np.arange(W_) + 0.5) / W_, indexing='ij')
    img = np.ones((H_, W_, 4), dtype=np.float32)
    for half, iris, dark, pale in ((0, (1.0, 0.84, 0.10), (0.62, 0.40, 0.04), (1.0, 0.97, 0.80)),
                                   (1, (0.40, 0.96, 0.36), (0.08, 0.42, 0.14), (0.86, 1.0, 0.86))):
        uu = np.clip((xx - 0.5 * half - 0.25) / 0.24, -1, 1); vv = np.clip((yy - 0.5) / 0.48, -1, 1)
        X, Y = eye_shape(uu, vv)
        # acik bolge (kapaklar arasi)
        open_ = (np.abs(uu) < EYE_OPEN_U) & (vv < EYE_LID_TOP) & (vv > EYE_LID_BOT)
        # ust kapak capraz: ic tarafta daha asagi iner (ofke) -> ust sinir u ile egik
        lid_cut = vv > EYE_LID_TOP - 0.12 * np.clip(-uu, 0, 1) - 0.03 * np.clip(uu, 0, 1)
        open_ &= ~lid_cut
        c = np.ones((H_, W_, 3)) * np.array(dark)
        # iris: fiziksel daire (kapaklar keser)
        ix, iy, ir = -0.03 * EYE_W, -0.04 * EYE_H, 0.72 * EYE_H
        d = np.hypot(X - ix, Y - iy)
        c = np.where((d < ir)[..., None], np.array(iris), c)
        c = np.where(((d < ir) & (d > ir * 0.88))[..., None], np.array(dark), c)        # iris kenari
        # dikey yarik bebek
        pup = (np.abs(X - ix) < 0.075 * EYE_H * np.sqrt(np.clip(1 - ((Y - iy) / (ir * 0.92)) ** 2, 0, 1))) & (d < ir * 0.95)
        c = np.where(pup[..., None], np.array(C_INK), c)
        # irisin altinda ince acik serit (beyaz kenar)
        rim = (d > ir) & (vv < EYE_LID_BOT + 0.30) & (vv > EYE_LID_BOT) & (np.abs(uu) < 0.62)
        c = np.where(rim[..., None], np.array(pale), c)
        # parlama
        hl = np.hypot(X - (ix + 0.30 * ir), Y - (iy + 0.36 * ir)) < 0.13 * EYE_H
        c = np.where((hl & open_)[..., None], np.array((1, 1, 1)), c)
        # ust kapak altinda gölge seridi (kas golgesi irisin ustunu karartir)
        sh = open_ & (vv > EYE_LID_TOP - 0.22 - 0.12 * np.clip(-uu, 0, 1))
        c = np.where(sh[..., None], c * 0.55, c)
        c = np.where((~open_)[..., None], np.array(C_INK), c)
        sel = (xx >= 0.5 * half) & (xx < 0.5 * half + 0.5)
        img[..., :3] = np.where(sel[..., None], c, img[..., :3])
    p = os.path.join(TMP, "tex", "matatabi_eyes.png"); S.save_png(p, img)
    return p


def tex_fang():
    import numpy as np
    T_ = 64
    v, u = np.meshgrid((np.arange(T_) + 0.5) / T_, (np.arange(T_) + 0.5) / T_, indexing='ij')
    col = np.ones((T_, T_, 3)) * np.array((0.97, 0.98, 1.0))
    col = np.where((v < 0.3)[..., None], np.array((0.80, 0.88, 0.98)), col)
    col = np.where(((u > 0.31) & (u < 0.5) & (v > 0.3))[..., None], np.array((0.86, 0.92, 1.0)), col)
    cl = u >= 0.5
    col = np.where(cl[..., None], np.array((0.04, 0.05, 0.13)), col)
    col = np.where((cl & (np.abs(u - 0.62) < 0.05) & (v > 0.2))[..., None], np.array((0.20, 0.26, 0.50)), col)
    img = np.ones((T_, T_, 4), dtype=np.float32); img[..., :3] = col
    p = os.path.join(TMP, "tex", "matatabi_fangs.png"); S.save_png(p, img)
    return p


def tex_mouth():
    import numpy as np
    T_ = 64
    v, u = np.meshgrid((np.arange(T_) + 0.5) / T_, (np.arange(T_) + 0.5) / T_, indexing='ij')
    col = np.where((u < 0.5)[..., None], np.array(C_MOUTH), np.array((0.88, 0.42, 0.52)))
    col = np.where(((u >= 0.5) & (np.abs(u - 0.75) < 0.02))[..., None], np.array((0.62, 0.22, 0.32)), col)
    img = np.ones((T_, T_, 4), dtype=np.float32); img[..., :3] = col
    p = os.path.join(TMP, "tex", "matatabi_mouth.png"); S.save_png(p, img)
    return p


def cone_into(bm, uvl, root, tip_dir, ln, wd, curve_dir=None, curve=0.0, ring=8, n=5):
    """egri sivri koni (dis / pence). UV v kokten uca"""
    d = tip_dir.normalized()
    ref = V(0, 0, 1) if abs(d.z) < 0.9 else V(1, 0, 0)
    a = d.cross(ref).normalized(); b = d.cross(a)
    rings = []
    for i in range(n):
        t = i / n
        c = root + d * ln * t + (curve_dir * (curve * ln * t * t) if curve_dir is not None else V(0, 0, 0))
        r = wd * (1 - t) ** 0.9
        rings.append([bm.verts.new(c + (a * math.cos(2 * math.pi * j / ring) + b * math.sin(2 * math.pi * j / ring)) * r) for j in range(ring)])
    tipv = bm.verts.new(root + d * ln + (curve_dir * (curve * ln) if curve_dir is not None else V(0, 0, 0)))
    vs = []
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
    # --- gozler (yassi, cekik badem; yuzeyden hafif disarida)
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap")
    for s, (c, n_, ax, up, sx) in eyes.items():
        half = 0 if s == "R" else 1
        nu, nv = 28, 14
        grid = []; prm = {}
        for j in range(nv + 1):
            row = []
            for i in range(nu + 1):
                u = -1 + 2 * i / nu; v = -1 + 2 * j / nv
                X, Y = eye_shape(u, v)
                p0 = c + ax * float(X) + up * float(Y)
                # yuze oturt: her kose bas yuzeyine (on yonden) izdusur, hafif disari (kas altinda gomulu goz)
                hit = bvh.ray_cast(p0 + n_ * 3.0, -n_, 6.0)
                p = (hit[0] + hit[1].normalized() * 0.12) if hit[0] is not None else p0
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
                    lp[uvl].uv = (0.5 * half + 0.25 + uu * 0.24, 0.5 + vv_ * 0.48)
    me = bpy.data.meshes.new("Matatabi_eyes"); bm.to_mesh(me); bm.free()
    eo = bpy.data.objects.new("Matatabi_eyes", me); gcol.objects.link(eo)
    me.materials.append(mat_img("M_matatabi_eyes", tex_eyes(), emit=0.8))
    out.append((eo, "head"))
    # --- disler + pence tirnaklari (tek malzeme)
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap")
    ranges = []
    n0 = 0
    upv = V(0, 0, 1)
    mpt = mouth_path(bvh, 13)
    M = len(mpt)
    for i, (p, nr) in enumerate(mpt):
        u = -1 + 2 * i / (M - 1); a = abs(u)
        canine = abs(a - 0.67) < 0.05
        molar = 0.8 < a < 0.9
        # v10: kapali agizda dudak cizgisinde dis sirasi yok: on (kesici) kucuk disler kaldirildi; yalniz iki ust kopek disi ucu
        # disarida. Alt kopek disi ustun arkasinda (onden ortulur), azi disleri kosede derinde (agiz acilinca gorunur).
        if not (canine or molar):
            continue
        inward = -nr
        ln = 1.5 if canine else 0.5
        wd = 0.42 if canine else 0.22
        root = p + inward * (0.55 if canine else 1.0) + upv * 0.3
        k = cone_into(bm, uvl, root, (-upv + inward * 0.15).normalized(), ln, wd, nr, 0.12 if canine else 0.0)
        ranges.append((n0, n0 + k, "head")); n0 += k
        ln = 1.25 if canine else 0.45
        root = p + inward * (0.55 if canine else 1.0) - upv * 0.35
        k = cone_into(bm, uvl, root, (upv + inward * 0.1).normalized(), ln, wd * 0.9, nr, 0.1 if canine else 0.0)
        ranges.append((n0, n0 + k, "jaw")); n0 += k
    # pati tirnaklari (Storm: koyu lacivert, kivrik; geri cekilebilir: claw_f / claw_h kemigi olcegi)
    bm.verts.index_update(); n_teeth_v = len(bm.verts)
    for s, sx in (("R", 1), ("L", -1)):
        px = bone["hand." + s][1].x
        for j, ox in enumerate(FTOES):
            root = V(px + ox * sx, FTOE_Y - 0.4 * abs(ox) ** 1.2 + 1.05, 1.85)
            k = cone_into(bm, uvl, root, V(ox * sx * 0.06, 1, -0.1), 2.25, 0.42, V(0, 0, -1), 0.6)
            ranges.append((n0, n0 + k, "claw_f." + s)); n0 += k
        root = V(px - sx * 3.2, 15.4, 2.9)
        k = cone_into(bm, uvl, root, V(-sx * 0.2, 1, -0.4), 1.0, 0.24, V(0, 0, -1), 0.5)
        ranges.append((n0, n0 + k, "hand." + s)); n0 += k
        hx_ = bone["foot." + s][1].x
        for j, ox in enumerate(HTOES):
            root = V(hx_ + ox * sx, HTOE_Y - 0.4 * abs(ox) ** 1.2 + 0.95, 1.75)
            k = cone_into(bm, uvl, root, V(ox * sx * 0.06, 1, -0.1), 1.9, 0.37, V(0, 0, -1), 0.6)
            ranges.append((n0, n0 + k, "claw_h." + s)); n0 += k
    claw_v0 = n_teeth_v
    bm.verts.index_update()
    for f_ in bm.faces:
        isc = f_.verts[0].index >= claw_v0
        for lp in f_.loops:
            u_, v_ = lp[uvl].uv
            lp[uvl].uv = ((0.5 + 0.5 * u_) if isc else 0.5 * u_, v_)
    me = bpy.data.meshes.new("Matatabi_fangs"); bm.to_mesh(me); bm.free()
    fo = bpy.data.objects.new("Matatabi_fangs", me); gcol.objects.link(fo)
    for p_ in me.polygons:
        p_.use_smooth = True
    me.materials.append(mat_img("M_matatabi_fangs", tex_fang(), emit=0.3))
    out.append((fo, ranges))
    # --- agiz ici: ust kubbe (bas) + alt kase (cene) + dil
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap")
    ranges = []; n0 = 0
    zc = sum(p.z for p, _ in mp) / len(mp)
    for (cz, rz, bn, uoff, sgn) in ((zc + 0.1, 1.4, "head", 0.0, 1), (zc - 0.1, 1.5, "jaw", 0.0, -1)):
        k0 = len(bm.verts)
        nu, nv = 20, 6
        grid = []
        for j in range(nv + 1):
            v = j / nv
            row = []
            for i in range(nu + 1):
                a = math.pi * i / nu
                rx = 2.1 * math.cos(v * math.pi / 2 * 0.95); ry = 2.6 * math.cos(v * math.pi / 2 * 0.95)
                row.append(bm.verts.new(V(-math.cos(a) * rx, 32.4 + math.sin(a) * ry, cz + sgn * rz * math.sin(v * math.pi / 2))))
            grid.append(row)
        for j in range(nv):
            for i in range(nu):
                q = (grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i])
                f = bm.faces.new(q if sgn < 0 else tuple(reversed(q)))
                for lp in f.loops:
                    lp[uvl].uv = (0.25, 0.5)
        k1 = len(bm.verts)
        ranges.append((k0, k1, bn))
    # dil
    k0 = len(bm.verts)
    tm = G.ellipsoid("_tg", V(0, 32.4, zc - 0.55), (1.3, 1.8, 0.4), seg=20)
    tbm = bmesh.new(); tbm.from_mesh(tm.data)
    vmap = {v: bm.verts.new(v.co) for v in tbm.verts}
    for f in tbm.faces:
        nf = bm.faces.new([vmap[v] for v in f.verts])
        for lp in nf.loops:
            lp[uvl].uv = (0.6 + 0.3 * ((lp.vert.co.x + 2) / 4), 0.5)
    tbm.free(); bpy.data.objects.remove(tm)
    ranges.append((k0, len(bm.verts), "jaw"))
    me = bpy.data.meshes.new("Matatabi_mouth"); bm.to_mesh(me); bm.free()
    mo = bpy.data.objects.new("Matatabi_mouth", me); gcol.objects.link(mo)
    me.materials.append(mat_img("M_matatabi_mouth", tex_mouth()))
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
                for dep in (-1.0, -0.5, 0.0, 0.5, 1.0, 1.5, 2.0, 2.4):
                    pts.append(c0 - hz * dep)
        pts.append(mp[-1][0])
        kd = KDTree(len(pts))
        for i, q in enumerate(pts):
            kd.insert(q, i)
        kd.balance()
        _KD[key] = kd
    return _KD[key]


def jaw_frac(p, mp):
    """agiz cizgisinin altinda kalan yuz -> cene payi"""
    if abs(p.x) > 4.2 or p.y < 29.0 or p.z < 29.0 or p.z > 36.0:
        return 0.0
    # en yakin yarik noktasinin yuksekligi (3B: yarik ortasi, 0-3 m derinlik) -> ustu bas, alti cene
    kd = _slot_kd(mp)
    q, _, _ = kd.find(p)
    zc = q.z
    t = min(1.0, max(0.0, (zc - p.z + 0.05) / 0.2))   # yarik ayirir: tavan bas, taban cene (zar yok)
    side = min(1.0, max(0.0, (4.2 - abs(p.x)) / 1.6))
    back = min(1.0, max(0.0, (p.y - 29.0) / 2.4))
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
        j = jaw_frac(p, mp)
        if hw > 0 and (abs(p.x) < 4.2 and p.y > 29.0 and 29.0 < p.z < 36.0):
            # agiz bolgesinde bas/cene payi yalniz yariga gore (karisik agirlik = acilinca zar)
            acc["jaw"] = hw * j; acc["head"] = hw * (1 - j)
        top = sorted(acc.items(), key=lambda x: -x[1])[:4]
        s_ = sum(w for _, w in top)
        for b, w in top:
            if w / s_ > 0.01:
                vg[b].add([v.index], w / s_, 'REPLACE')
    md = body.modifiers.new("Armature", 'ARMATURE'); md.object = arm
    body.parent = arm


HEAD_SET = ("head", "jaw", "mouth", "head_top", "ear.R_1", "ear.R_2", "ear.L_1", "ear.L_2")
HEAD_PIVOT = (0.0, 25.5, 34.5)
# v11: bas %5 iri (v10 %20: govdeye gore koca bas), bas one-asagi kayar (uzun boyun), bel 3 m uzar (uzun govde).
# v10'daki bacak kisaltma (_zmap 0.72) kalkti: bacaklar ham uzunlukta. Bas tepesi 40.14 m'de tutulur (HEAD_D z).
HEAD_S = 1.05
HEAD_D = (0.0, 1.6, -6.20)
WAIST_STRETCH = 3.0
LEG_LIFT, LEG_Z0, LEG_Z1 = 2.5, 3.0, 15.0     # v11 ("bacaklar bodur"): bacaklar z 3-15 arasinda +2.5 m uzar, ustu kalkar, patiler ayni
NECK_Y0, NECK_Y1 = 16.0, 25.5


def _sm(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def _neck_w(y):
    return _sm((y - NECK_Y0) / (NECK_Y1 - NECK_Y0))


def _xf(p, wh):
    c = V(*HEAD_PIVOT)
    q = p + ((p - c) * (HEAD_S - 1.0) + V(*HEAD_D)) * wh
    q.y = q.y - WAIST_STRETCH * _sm((-4.0 - q.y) / 8.0)
    q.z = q.z + LEG_LIFT * max(0.0, min(1.0, (q.z - LEG_Z0) / (LEG_Z1 - LEG_Z0)))
    return q


def reproportion(gcol, arm, bdef):
    """yalin govde: bas biraz buyur ve one-asagi kayar, bel uzar. Kemik + tum aglar birlikte (bagli deri bozulmaz)"""
    for o in gcol.objects:
        if o.type != 'MESH':
            continue
        hidx = {o.vertex_groups[n].index for n in HEAD_SET if n in o.vertex_groups}
        nidx = {o.vertex_groups[n].index for n in ("neck_01", "neck_02") if n in o.vertex_groups}
        wh = []
        for v in o.data.vertices:
            w = sum(g.weight for g in v.groups if g.group in hidx)
            w += sum(g.weight for g in v.groups if g.group in nidx) * _neck_w(v.co.y)
            wh.append(min(1.0, w))
        if o.data.shape_keys:
            for kb in o.data.shape_keys.key_blocks:
                for i, d in enumerate(kb.data):
                    d.co = _xf(d.co.copy(), wh[i])
            for i, v in enumerate(o.data.vertices):
                v.co = _xf(v.co.copy(), wh[i])
        else:
            for i, v in enumerate(o.data.vertices):
                v.co = _xf(v.co.copy(), wh[i])
        o.data.update()

    def bw(name, p):
        if name in HEAD_SET:
            return 1.0
        if name.startswith("neck_"):
            return _neck_w(p.y)
        return 0.0
    bpy.context.view_layer.objects.active = arm
    for ob in bpy.context.view_layer.objects:
        ob.select_set(ob == arm)
    bpy.ops.object.mode_set(mode='EDIT')
    for eb in arm.data.edit_bones:
        h, t = _xf(eb.head.copy(), bw(eb.name, eb.head)), _xf(eb.tail.copy(), bw(eb.name, eb.tail))
        eb.head = h; eb.tail = t
    bpy.ops.object.mode_set(mode='OBJECT')
    nb = []
    for b in bdef:
        nb.append((b[0], _xf(b[1].copy(), bw(b[0], b[1])), _xf(b[2].copy(), bw(b[0], b[2]))) + tuple(b[3:]))
    return nb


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


# ====================================================================== animasyon
if HAVE_BPY:
    qx, qy, qz, ss, curve, K, merge = S.qx, S.qy, S.qz, S.ss, S.curve, S.K, S.merge
REST = {}      # bilek / topuk / pati dinlenme konumlari


def pose_from(rig, o, t_sec):
    """o: parametre sozlugu -> (R, Tr, S). Dort ayak dunya hedefli IK (verilmezse dinlenme yerinde = kaymaz)."""
    R, Tr, Sc = {}, {}, {}
    g = lambda k, d=0.0: o.get(k, d)
    R["hips"] = qz(g("yaw")) @ qx(g("pitch")) @ qy(g("roll"))
    bend, side, tw = g("bend"), g("side"), g("twist")
    R["spine_01"] = qx(bend * 0.3) @ qz(side * 0.3) @ qy(tw * 0.3)
    R["spine_02"] = qx(bend * 0.35 + g("breathe") * 0.3) @ qz(side * 0.35) @ qy(tw * 0.35)
    R["chest"] = qx(bend * 0.35 + g("breathe") * 0.5 + g("chest_p")) @ qz(side * 0.35) @ qy(tw * 0.35 + g("chest_roll"))
    nk = g("neck") - 9.0; hd = g("head") + 7.0   # alcak, avci bas tasima
    R["neck_01"] = qx(nk * 0.5) @ qz(g("neck_yaw") * 0.5)
    R["neck_02"] = qx(nk * 0.5) @ qz(g("neck_yaw") * 0.5)
    R["head"] = qx(hd) @ qz(g("head_yaw")) @ qy(g("head_roll"))
    R["jaw"] = qx(-g("jaw", 0.0))
    Tr["hips"] = V(g("hx"), g("hy"), g("hz"))
    cs = 1.0 + g("swell")
    Sc["chest"] = V(cs, cs, cs)
    # v10: gogus sismesi (olcek) on bacaklara gecmesin: kurek kemigi ters olcek + bilek hedefi kurek kaymasi kadar geri
    # (eski: olcek bacak boyunu %13'e kadar uzatip patiyi 2 m yere sokuyordu)
    for s_ in ("R", "L"):
        Sc["scapula." + s_] = V(1.0 / cs, 1.0 / cs, 1.0 / cs)
    for s, sx in (("R", 1), ("L", -1)):
        eb = g("ears_back")
        R["ear.%s_1" % s] = qx(eb) @ qy(sx * g("ear_flick_" + s)) @ qz(-sx * g("ears_out"))
        R["ear.%s_2" % s] = qx(eb * 0.4)
    # kuyruklar: taban acisi + dalga (ikincil hareket sonra benzetimle)
    for t, sgn, ph0 in (("a", 1, 0.0), ("b", -1, 2.1)):
        ty = g("tail_yaw") + sgn * g("tail_spread"); tp = g("tail_pitch") + g("tp_" + t); tw_, tf = g("tail_wave", 4.0), g("tail_freq", 0.25)
        for k in range(N_TAIL):
            ph = 2 * math.pi * (tf * t_sec) - k * 0.55 + ph0
            R["tail_%s_%02d" % (t, k + 1)] = qz(ty / N_TAIL * (1.6 if k < 4 else 0.6) + tw_ * math.sin(ph) * (0.35 + k / N_TAIL)) @ \
                qx(-tp / N_TAIL * (1.6 if k < 5 else 0.6) - g("tail_curl") * (k / N_TAIL) + 0.5 * tw_ * math.cos(ph * 0.7) * (k / N_TAIL))
    fol = g("follow")
    hip_off = V(g("hx"), g("hy"), g("hz") if g("follow_neg") > 0.5 else max(0.0, g("hz"))) * fol
    # on bacaklar (bilek hedefi) - kurek kemigi
    for s, sx in (("R", 1), ("L", -1)):
        R["scapula." + s] = qx(g("scap_" + s))
        wik = min(1.0, max(0.0, g("fik_" + s, 1.0)))
        if wik > 0.001:
            tgt = REST["wrist." + s] + V(g("fx_" + s), g("fy_" + s), g("fz_" + s)) + hip_off
            tgt = tgt - (rig.head["scapula." + s] - rig.head["chest"]) * (cs - 1.0)
            rig.ik2(R, Tr, "upper_arm." + s, "forearm." + s, tgt, V(sx * 0.15, -1, 0.05))
            rig.orient(R, Tr, "hand." + s, qz(sx * g("fyaw_" + s)) @ qx(g("fp_" + s)))
        if wik < 0.999:
            fk_ = {"upper_arm." + s: qx(g("ua_" + s)) @ qz(sx * g("uaz_" + s)) @ qy(sx * g("uay_" + s)),
                   "forearm." + s: qx(g("fa_" + s)), "hand." + s: qx(g("fp_" + s))}
            for b_, q_ in fk_.items():
                # v10: IK <-> FK gecisi kareler boyunca harmanlanir (eski: tek karede atlama, pati 2-3 m yere giriyordu)
                R[b_] = q_.slerp(R[b_], wik) if wik > 0.001 else q_
        R["toe_f." + s] = qx(g("ftoe_" + s))
        c_ = 0.3 + 0.7 * min(1.0, max(0.0, g("claws_" + s, g("claws", 0.35))))
        Sc["claw_f." + s] = V(c_, c_, c_)
    # arka bacaklar (topuk hedefi)
    for s, sx in (("R", 1), ("L", -1)):
        if g("bik_" + s, 1.0) > 0.5:
            tgt = REST["hockp." + s] + V(g("bx_" + s), g("by_" + s), g("bz_" + s)) + hip_off
            rig.ik2(R, Tr, "thigh." + s, "shin." + s, tgt, V(sx * 0.1, 1, -0.1))
            rig.orient(R, Tr, "hock." + s, qz(sx * g("byaw_" + s)) @ qx(g("bp_" + s)))
        else:
            R["thigh." + s] = qx(g("th_" + s)) @ qy(sx * g("thy_" + s))
            R["shin." + s] = qx(g("sh_" + s))
            R["hock." + s] = qx(g("bp_" + s))
        R["foot." + s] = qx(g("fpitch_" + s))
        R["toe." + s] = qx(g("toe_" + s))
        c_ = 0.3 + 0.7 * min(1.0, max(0.0, g("claws_h", 0.35)))
        Sc["claw_h." + s] = V(c_, c_, c_)
    return R, Tr, Sc


def chains():
    ch = []
    for t in ("a", "b"):
        ch.append((["tail_%s_%02d" % (t, k + 1) for k in range(N_TAIL)], 0.15, 0.86))
    for s in ("R", "L"):
        ch.append((["ear.%s_1" % s, "ear.%s_2" % s], 0.45, 0.8))
    return ch


def sim_and_key(rig, frames, loop):
    """ikincil hareket: kuyruk / kulak zincirleri yayli verlet. Donguler 3 tur isinir."""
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
                prv[0] = pts[0].copy()
            if ps == passes - 1:
                for ci, (ch, _, _) in enumerate(CH):
                    pts = state[ci][0]
                    for i, b in enumerate(ch):
                        rig.aim(R, Tr, b, pts[i + 1] - pts[i])
                rig.key(R, Tr, f, Sc)


ACT_INFO = {}
FEET = (("RF", "hand.R", "toe_f.R"), ("LF", "hand.L", "toe_f.L"), ("RH", "foot.R", "toe.R"), ("LH", "foot.L", "toe.L"))


def foot_heights(rig, frames):
    """her kare her ayak: pati topu (tail) ve parmak ucu dunya yuksekligi - dinlenme yuksekligi (m)"""
    out = {k: [] for k, _, _ in FEET}
    for R, Tr, Sc in frames:
        M = rig.fk(R, Tr)
        for k, b, tb in FEET:
            ball = M[b] @ V(0, rig.len[b], 0)
            tip = M[tb] @ V(0, rig.len[tb], 0)
            out[k].append((round(ball.z - REST["ball_z." + b], 3), round(tip.z - REST["tip_z." + tb], 3)))
    return out


# ---------------------------------------------------------------- yer siniri (v10)
# Yere batma olcumu (v9): rinkaku -3.6, rengokuen -4.4, leap -3.5, pounce -3.1, rear -2.9 m ... Kok: bacak / pati / tirnak
# poz hesabinda yer gozetilmiyordu. Her karede deri orneklerinin (kemige bagli govde + tirnak koseleri) en alti olculur:
# pati kismi batarsa o bacagin IK hedefi kalkar, ust bacak / govde batarsa kalca kalkar. Olum / cikarma / yatma / cagirma muaf.
NO_GROUND = ("death", "extract", "kneel", "summon")
GROUND_FLOOR = -0.35          # dinlenme pozunda pati alti -0.32 (yer duzlemi = 0)
PROBES = {}
LEG_PAW = {}
LEG_UP = {}
GROUND_LOG = {}
GROUND_WHY = []


def build_probes(rig):
    import numpy as np
    objs = [bpy.data.objects["Matatabi_body"], bpy.data.objects["Matatabi_fangs"]]
    acc = {}
    for o in objs:
        names = {g.index: g.name for g in o.vertex_groups}
        for v in o.data.vertices:
            best, bw = None, 0.0
            for g in v.groups:
                nm = names[g.group]
                if nm in rig.rest and g.weight > bw:
                    best, bw = nm, g.weight
            if best is None or best.startswith("tail_"):
                continue
            if o.name == "Matatabi_body" and v.co.z > 16.0 and (v.index % 7):
                continue
            acc.setdefault(best, []).append((v.co.x, v.co.y, v.co.z, 1.0))
    for b, pts in acc.items():
        PROBES[b] = (np.array(pts).T, np.array(rig.rest[b].inverted()))
    for s in ("R", "L"):
        LEG_PAW["F" + s] = ("hand." + s, "toe_f." + s, "claw_f." + s)
        LEG_UP["F" + s] = ("scapula." + s, "upper_arm." + s, "forearm." + s)
        LEG_PAW["H" + s] = ("hock." + s, "foot." + s, "toe." + s, "claw_h." + s)
        LEG_UP["H" + s] = ("thigh." + s, "shin." + s)


def probe_min(M, Sc, bones):
    import numpy as np
    mn = 1e9
    for b in bones:
        if b not in PROBES:
            continue
        P, Ri = PROBES[b]
        A = np.array(M[b])
        if b in Sc and b.startswith("claw"):
            A = A @ np.diag([Sc[b].x, Sc[b].y, Sc[b].z, 1.0])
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


def run_spec(rig, arm, name, n, fn, loop=False, release=None, notes=""):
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
        GROUND_LOG[name] = {"max_paw_lift_m": max(a for a, _ in glog), "max_hip_lift_m": max(b for _, b in glog),
                            "max_hip_lift_step_m": round(max([abs(glog[i][1] - glog[i - 1][1]) for i in range(1, len(glog))] + [0.0]), 2)}
        if os.environ.get("MT_GDBG"):
            GROUND_LOG[name]["frames"] = [(i, a, b, w) for i, ((a, b), w) in enumerate(zip(glog, GROUND_WHY)) if a > 0 or b > 0]
    sim_and_key(rig, frames, loop)
    G.finish_action(arm, act, loop)
    ACT_INFO[name] = {"frames": n, "sec": round(n / FPS, 3), "loop": loop}
    if release is not None:
        ACT_INFO[name]["release_frame"] = release
        ACT_INFO[name]["release_k"] = round(release / n, 3)
    if notes:
        ACT_INFO[name]["notes"] = notes
    fh = foot_heights(rig, frames)
    ACT_INFO[name]["min_foot_z_m"] = round(min(min(a, b) for k in fh for a, b in fh[k]), 3)
    return frames, fh


def breath_fn(n, amp=1.0, cycles=1):
    def fn(f):
        b = math.sin(2 * math.pi * cycles * f / n)
        return {"breathe": 1.4 * amp * b, "hz": -0.2 * amp * (0.5 + 0.5 * b), "head": -0.8 * amp * b, "swell": 0.012 * amp * (0.5 + 0.5 * b)}
    return fn


def make_actions(arm, bdef):
    rig = S.Rig(arm, bdef)
    build_probes(rig)
    for s in ("R", "L"):
        REST["wrist." + s] = rig.head["hand." + s].copy()
        REST["hockp." + s] = rig.head["hock." + s].copy()
    for k, b, tb in FEET:
        REST["ball_z." + b] = (rig.head[b] + rig.dir0[b] * rig.len[b]).z
        REST["tip_z." + tb] = (rig.head[tb] + rig.dir0[tb] * rig.len[tb]).z
    return define_actions(rig, arm)


# ====================================================================== aksiyon tanimlari
FEET_LOG = {}


def front(s, x, y, z, p=0.0):
    return {"fx_" + s: x, "fy_" + s: y, "fz_" + s: z, "fp_" + s: p}


def hind(s, x, y, z, p=0.0):
    return {"bx_" + s: x, "by_" + s: y, "bz_" + s: z, "bp_" + s: p}


def clearance(rig, fr, s, pt_, curl=0.0):
    """salinimda pati egilince pati topu / parmak ucu yerin altina inmesin: gereken ek yukseklik"""
    chain = ["hand." + s, "toe_f." + s] if fr else ["hock." + s, "foot." + s, "toe." + s]
    q = qx(pt_)
    acc = V(0, 0, 0); need = 0.0
    rot = V(0, 0, 0)
    for b in chain:
        seg = rig.dir0[b] * rig.len[b]
        if b.startswith("toe"):
            seg_r = q @ (qx(curl) @ seg)
        else:
            seg_r = q @ seg
        acc = acc + seg; rot = rot + seg_r
        need = max(need, acc.z - rot.z)
    return need


def gait(rig, arm, rep, name, n, a_half, stance, offs, lift_f, lift_h, extra):
    """yerinde yuruyus: basan ayak sabit hizla geri kayar (kok oyunda ileri = yerde sabit). Kayma + ayak yuksekligi olcumu"""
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
                # v11: hizli kalkis (us 0.8), yumusak inis (us 1.7): pati yere hafifce konar
                zz = (lift_f if fr else lift_h) * math.sin(math.pi * k) ** (0.8 if k < 0.5 else 1.7)
                if fr:
                    pt_ = -70 * math.sin(math.pi * min(1, k * 1.5)) if k < 0.66 else 6 * math.sin(math.pi * (k - 0.66) / 0.34)
                else:
                    pt_ = -35 * math.sin(math.pi * min(1, k * 1.5)) if k < 0.66 else 10 * math.sin(math.pi * (k - 0.66) / 0.34)
                curl = -(28 if fr else 20) * math.sin(math.pi * min(1, k * 1.5)) if k < 0.66 else 0.0
                o[("ftoe_" if fr else "toe_") + s] = curl
                zz = max(zz, clearance(rig, fr, s, pt_, curl) + 0.05 * math.sin(math.pi * k))
            if fr:
                o.update(front(s, 0, yy, zz, pt_))
                tg[key] = REST["wrist." + s] + V(0, yy, zz)
            else:
                o.update(hind(s, 0, yy, zz, pt_))
                tg[key] = REST["hockp." + s] + V(0, yy, zz)
        targets.append(tg)
        extra(o, t)
        return o
    frames, fh = run_spec(rig, arm, name, n, fn, loop=True)
    err = 0.0; slip = 0.0; hst = 0.0
    prev = {}
    boneof = {"FR": "hand.R", "FL": "hand.L", "HR": "hock.R", "HL": "hock.L"}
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
    rep[name] = {"frames": n, "speed_mps": round(speed, 3), "stance_ankle_ik_err_m": round(err, 4),
                 "stance_world_slip_m_per_frame": round(slip, 4), "stance_foot_height_max_m": round(hst, 4),
                 "swing_foot_height_max_m": {k: round(max(a for a, b in v), 3) for k, v in fh.items()},
                 "min_foot_height_m": round(min(min(a, b) for v in fh.values() for a, b in v), 3)}
    ACT_INFO[name]["root_speed_mps"] = round(speed, 3)
    ACT_INFO[name]["foot_slip"] = rep[name]
    FEET_LOG[name] = fh


def turn(rig, arm, rep, name, sgn):
    """yerinde donus: kok donusunu oyun verir (45 derece / 1.8 sn dogrusal) - basan ayaklar dunyada sabit"""
    n = 54
    PSI = math.radians(45) * sgn
    order = ["FR", "HL", "FL", "HR"] if sgn > 0 else ["FL", "HR", "FR", "HL"]
    wins = {k: [(0.02 + 0.118 * i, 0.19 + 0.118 * i), (0.02 + 0.118 * (i + 4), 0.19 + 0.118 * (i + 4))] for i, k in enumerate(order)}

    def phase(key, t):
        """('st', son inis psi) ya da ('sw', k, kalkis psi, kalkis t)"""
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
             "tail_wave": 6, "tail_freq": 0.6, "tail_yaw": -18 * sgn * math.sin(math.pi * t)}
        o["hz"] = -1.6 * math.sin(math.pi * t) ** 0.5
        for key in wins:
            s = key[1]; fr = key[0] == "F"
            rest = REST["wrist." + s] if fr else REST["hockp." + s]
            ph_ = phase(key, t)
            if ph_[0] == "st":
                pl = ph_[1]
                loc = rz(rest, pl - psi); yaw_ = pl - psi
            else:
                k, pl, a = ph_[1], ph_[2], ph_[3]
                l0 = rz(rest, pl - PSI * a)
                e = ss(k)
                loc = l0.lerp(rest, e) + V(0, 0, 2.4 * math.sin(math.pi * k))
                yaw_ = (pl - PSI * a) * (1 - e)
                if fr:
                    o["fp_" + s] = -40 * math.sin(math.pi * k)
                else:
                    o["bp_" + s] = -20 * math.sin(math.pi * k)
            d = loc - rest
            sx = 1 if s == "R" else -1
            if fr:
                o["fx_" + s] = d.x; o["fy_" + s] = d.y; o["fz_" + s] = d.z; o["fyaw_" + s] = math.degrees(yaw_) * sx
            else:
                o["bx_" + s] = d.x; o["by_" + s] = d.y; o["bz_" + s] = d.z; o["byaw_" + s] = math.degrees(yaw_) * sx
        return o
    frames, fh = run_spec(rig, arm, name, n, fn, notes="yerinde donus: kok donusunu oyun verir (45 derece / 1.8 sn dogrusal); basan ayaklar dunyada sabit")
    slip = 0.0; prev = {}
    for f, (R, Tr, Sc) in enumerate(frames):
        M = rig.fk(R, Tr); psi = PSI * f / n
        for key in wins:
            bn = ("hand." if key[0] == "F" else "hock.") + key[1]
            w = rz(M[bn] @ V(0, rig.len[bn], 0), psi)
            st = phase(key, f / n)[0] == "st" and phase(key, (f + 1) / n)[0] == "st"
            if key in prev and prev[key][0] and st:
                slip = max(slip, (w - prev[key][1]).length)
            prev[key] = (st, w)
    rep[name] = {"stance_world_slip_m_per_frame": round(slip, 4)}
    ACT_INFO[name]["foot_slip"] = rep[name]
    FEET_LOG[name] = fh


CLAW_OUT = ("swipe_r", "swipe_l", "slam", "stomp", "leap", "pounce", "charge", "rear", "guard", "sk_neko_pounce", "sk_daibyo_sogeki",
            "sk_bakeneko_rengeki", "sk_aobi_rinkaku", "sk_nibi_rengokuen", "roar")


def KS(rig, arm, name, n, keys, release=None, notes="", breath=0.5, loop=False):
    """saldirilarda tirnaklar cikar (kedi tirnagi geri cekilir; vurusta disari)"""
    if name in CLAW_OUT and "claws" not in keys:
        r = release if release is not None else n // 2
        a0 = max(1, min(r - 4, int(r * 0.45))); b0 = min(n - 1, r + 10)
        keys = dict(keys)
        keys["claws"] = [(0, 0.35), (a0, 0.35), (min(r, a0 + 5), 1.0), (b0, 1.0), (min(n, b0 + 6), 0.35)]
        if name in ("leap", "pounce", "sk_neko_pounce", "rear", "sk_bakeneko_rengeki"):
            keys["claws_h"] = list(keys["claws"])
    fn = merge(breath_fn(n, breath), K(keys))
    run_spec(rig, arm, name, n, fn, loop=loop, release=release, notes=notes)


def pounce_k(n_, t0, land, fwd=8.0, up=12.0):
    k = {"hz": [(0, 0), (t0 - 6, -2.8), (t0, -2.4), ((t0 + land) // 2, up), (land, -1.2), (land + 6, -0.8), (n_, 0)],
         "follow": [(0, 0), (t0, 0), (t0 + 2, 1), (land - 2, 1), (land, 0)],
         "hx": [(0, 0), (t0 - 10, 0.8), (t0 - 7, -0.8), (t0 - 4, 0.6), (t0, 0)],
         "bend": [(0, 0), (t0, -6), (t0 + 6, 10), (land, -4), (n_, 0)], "pitch": [(0, 0), (t0, -3), (t0 + 6, 12), (land - 2, -4), (land, -2), (n_, 0)],
         "neck": [(0, 0), (t0, -14), (land, -6), (n_, 0)], "head": [(0, 0), (t0, 10), (n_, 0)], "jaw": [(0, 2), (t0 + 4, 30), (land, 34), (land + 8, 6), (n_, 2)],
         "ears_back": [(0, 0), (t0 - 8, 32), (n_ - 4, 0)], "tail_pitch": [(0, 5), (t0 - 6, 20), (t0 + 6, -8), (land, 20), (n_, 5)],
         "tail_wave": [(0, 9), (t0, 3), (n_, 5)], "tail_freq": [(0, 0.8)]}
    for s in ("R", "L"):
        k.update({"fy_" + s: [(0, 0), (t0, 0), (t0 + 6, fwd), (land, fwd * 0.75), (land + 8, fwd * 0.75), (n_, 0)],
                  "fz_" + s: [(0, 0), (t0, 0), (t0 + 6, 6), (land - 2, 2.5), (land, 0), (land + 8, 0), (n_ - 4, 0)],
                  "fp_" + s: [(0, 0), (t0, 0), (t0 + 6, -20), (land - 2, 15), (land, 0)],
                  "bz_" + s: [(0, 0), (t0, 0), (t0 + 6, 2), (land, 0)], "by_" + s: [(0, 0), (t0, 0), (t0 + 6, -5), (land, 0)],
                  "bp_" + s: [(0, 0), (t0, -10), (t0 + 6, -40), (land, 0)]})
    return k


def define_actions(rig, arm):
    from matatabi_actions import ACTIONS
    rep = {}
    ACTIONS(sys.modules[__name__], rig, arm, rep)
    with open(os.path.join(OUT_GLB, "matatabi_feet.json"), "w", encoding="utf8") as fh_:
        json.dump({"note": "her kare [pati topu, parmak ucu] yerden yukseklik farki (m, dinlenmeye gore); basan ayakta 0 olmali",
                   "actions": FEET_LOG}, fh_)
    rep["ik_clamps"] = rig.clamps
    rep["ground_fix"] = GROUND_LOG
    return rep


def export(gcol):
    lc =bpy.context.view_layer.layer_collection.children[gcol.name]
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
    hcol = bpy.data.collections.new("mt_high"); sc.collection.children.link(hcol)
    gcol = bpy.data.collections.new("matatabi"); sc.collection.children.link(gcol)
    bdef = rig_def()
    parts = build_high(bdef, hcol)
    print("MT parts", len(parts))
    import numpy as np
    gb = os.path.join(TMP, 'geo.blend'); gz = os.path.join(TMP, 'geo_maps.npz')
    if os.environ.get('MT_REUSE') and os.path.exists(gb) and os.path.exists(gz):
        bpy.ops.wm.open_mainfile(filepath=gb)
        sc = bpy.context.scene; sc.render.fps = FPS
        hcol = bpy.data.collections["mt_high"]; gcol = bpy.data.collections["matatabi"]
        for o in list(hcol.objects):
            if o.name != '_precut':
                bpy.data.objects.remove(o)
        parts = build_high(bdef, hcol)
        body = bpy.data.objects["Matatabi_body"]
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
    body.data.materials.clear(); body.data.materials.append(mat_img("M_matatabi_body", tex, emit=0.35))
    arm = G.build_armature(bdef, gcol)
    arm.name = "Matatabi_rig"; arm.data.name = "Matatabi_rig"
    face = build_face_parts(gcol, bvh_pre, mp, eyes, bdef)
    flames, nfl = build_flames(gcol, bvh_pre, bdef, arm)
    skin_body(body, arm, parts, bdef, mp)
    for o, spec in face:
        skin_rigid(o, arm, spec)
    for o in list(hcol.objects):
        bpy.data.objects.remove(o)
    bpy.data.collections.remove(hcol)
    bdef = reproportion(gcol, arm, bdef)
    if os.environ.get('MT_STOP') == 'model':
        bpy.ops.wm.save_as_mainfile(filepath=BLEND)
        return
    rep = make_actions(arm, bdef)
    export(gcol)
    bpy.ops.wm.save_as_mainfile(filepath=BLEND)
    tris = {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in gcol.objects if o.type == 'MESH'}
    bone = {b[0]: b for b in bdef}
    zt = max(v.co.z for v in body.data.vertices if v.co.y > 15)
    zh = max(v.co.z for v in body.data.vertices if abs(v.co.x) < 2.5 and v.co.y > 22)
    zw = max(v.co.z for v in body.data.vertices if 8.0 < v.co.y < 18.0 and abs(v.co.x) < 3.0)
    yr = -25.5 - WAIST_STRETCH - 0.5          # kalca arkasi (govde tupunun ucu)
    info = {"height_head_top_m": round(zh, 2), "ear_tip_m": round(zt, 2), "shoulder_m": round(zw, 2),
            "length_nose_to_rump_m": round(max(v.co.y for v in body.data.vertices) - yr, 1),
            "axes": "Blender Z up / +Y front / +X right -> glTF +Y up / -Z front", "tris": tris,
            "total_tris": sum(tris.values()), "flame_tongues": nfl,
            "tail_len_m": {t: round(Curve(p).L, 2) for t, p in TAILS},
            "eyes": "sag (+X) sari, sol (-X) yesil",
            "flame_flicker": "Matatabi_flames sekil anahtarlari flicker_a / flicker_b; glTF animasyonu 'flame_flicker' (1 sn dongu) ya da oyunda "
                             "agirliklar sin(t*2pi), sin(t*4pi+1.3) ile surulur",
            "actions": ACT_INFO, "anim_report": rep,
            "attach": {"mouth": "mouth", "rider_head_top": "head_top", "jaw": "jaw", "paw_front_R": "hand.R", "paw_front_L": "hand.L",
                       "paw_hind_R": "foot.R", "paw_hind_L": "foot.L", "claw_tip_R": "claw_f.R", "claw_tip_L": "claw_f.L",
                       "tail_a_tip": "tail_a_%02d" % N_TAIL, "tail_b_tip": "tail_b_%02d" % N_TAIL, "chest": "chest", "hips": "hips"},
            "bones": [b[0] for b in bdef]}
    with open(os.path.join(OUT_GLB, "matatabi_info.json"), "w", encoding="utf8") as fh:
        json.dump(info, fh, indent=1, ensure_ascii=False)
    print("MT_OK", GLB, tris, "total", sum(tris.values()))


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
        ramp.color_ramp.elements[0].position = 0.0; ramp.color_ramp.elements[0].color = (0.66, 0.66, 0.74, 1)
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
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs[0].default_value = (0.01, 0.015, 0.05, 1)
    nt.links.new(em.outputs[0], nt.nodes["Material Output"].inputs[0])
    for o in bpy.data.objects:
        if o.type != 'MESH' or o.name.startswith("_") or o.name in ("Matatabi_mouth", "Matatabi_eyes"):
            continue
        th = 0.11 if o.name == "Matatabi_body" else 0.05
        o.data.materials.append(ol)
        sm = o.modifiers.new("ol", 'SOLIDIFY'); sm.thickness = th; sm.offset = 1; sm.use_flip_normals = True
        sm.material_offset = len(o.data.materials) - 1; sm.use_rim = False


def set_action(arm, name, frame):
    arm.animation_data_create()
    arm.animation_data.action = bpy.data.actions[name] if name else None
    if not name:
        for pb in arm.pose.bones:
            pb.rotation_quaternion = Quaternion(); pb.location = V(0, 0, 0); pb.scale = V(1, 1, 1)
    fl = bpy.data.objects.get("Matatabi_flames")
    if fl and fl.data.shape_keys:
        ph = 2 * math.pi * frame / 30
        fl.data.shape_keys.key_blocks["flicker_a"].value = 0.5 + 0.5 * math.sin(ph)
        fl.data.shape_keys.key_blocks["flicker_b"].value = 0.5 + 0.5 * math.sin(2 * ph + 1.3)
    bpy.context.scene.frame_set(frame)


def bone_w(arm, b, tail=False):
    pb = arm.pose.bones[b]
    return arm.matrix_world @ (pb.tail if tail else pb.head)


ACT_RELEASE = {}
SIDE_CAM = ("walk", "run", "leap", "pounce", "turn_l", "turn_r", "hit", "rear", "sk_neko_pounce", "sk_bakeneko_rengeki", "summon", "death")


def render(only=None):
    try:
        _inf = json.load(open(os.path.join(OUT_GLB, "matatabi_info.json"), encoding="utf8"))
        for _k, _v in _inf.get("actions", {}).items():
            if _v.get("release_frame") is not None:
                ACT_RELEASE[_k] = int(_v["release_frame"])
    except Exception as _e:
        print("no info", _e)
    bpy.ops.wm.open_mainfile(filepath=BLEND)
    os.makedirs(REN, exist_ok=True)
    arm = bpy.data.objects["Matatabi_rig"]
    if arm.animation_data:
        for t in arm.animation_data.nla_tracks:
            t.mute = True
    fl = bpy.data.objects.get("Matatabi_flames")
    if fl and fl.data.shape_keys and fl.data.shape_keys.animation_data:
        for t in fl.data.shape_keys.animation_data.nla_tracks:
            t.mute = True
    toonify()
    sc, co = G.render_setup()
    S.matte_ground()
    sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0.42, 0.50, 0.58, 1)
    sc.render.resolution_x, sc.render.resolution_y = (480, 360) if os.environ.get('MT_LOWRES') else (960, 720)
    sc.eevee.taa_render_samples = 8
    P = lambda n: os.path.join(REN, n + ".png")
    shoot = G.shoot
    if only in (None, "views"):
        set_action(arm, "idle" if "idle" in bpy.data.actions else None, 0)
        shoot(sc, co, P("front"), (0, 150, 30), (0, 0, 24), 35)
        shoot(sc, co, P("side"), (150, 0, 28), (0, -12, 26), 35)
        shoot(sc, co, P("back"), (40, -170, 50), (0, -20, 30), 35)
        shoot(sc, co, P("q34"), (-100, 110, 40), (0, -6, 26), 35)
        shoot(sc, co, P("q34_low"), (-50, 85, 8), (0, 4, 26), 30)
        shoot(sc, co, P("top"), (0, -10, 200), (0, -10, 20), 35)
        hc = bone_w(arm, "head_top") + V(0, 3, -4)
        shoot(sc, co, P("head_front"), tuple(hc + V(0, 34, 0)), tuple(hc), 50)
        shoot(sc, co, P("head_34"), tuple(hc + V(-22, 24, 4)), tuple(hc), 50)
        shoot(sc, co, P("head_side"), tuple(hc + V(32, 6, 2)), tuple(hc + V(0, 2, 0)), 50)
        if "roar" in bpy.data.actions:
            set_action(arm, "roar", 20)
            hc = bone_w(arm, "mouth")
            shoot(sc, co, P("mouth_open_close"), tuple(hc + V(-8, 30, 4)), tuple(hc + V(0, -2, 0)), 50)
            shoot(sc, co, P("mouth_open_full"), (-80, 100, 30), (0, 0, 28), 35)
        if "idle_aggro" in bpy.data.actions:
            set_action(arm, "idle_aggro", 0)
            shoot(sc, co, P("aggro_front"), (-30, 120, 22), (0, 4, 24), 35)
        set_action(arm, None, 0)
        shoot(sc, co, P("rest_front"), (0, 150, 30), (0, 0, 24), 35)
        ec = bone_w(arm, "head") + V(EYE_X, 7.5, EYE_Z - 34.5)
        shoot(sc, co, P("eye_close"), tuple(ec + V(-2, 10, 0.5)), tuple(ec + V(-1.4, 0, 0)), 50)
    if only in (None, "views", "paws"):
        # pati yakin: Storm kaynagiyla ayni aci (on, yan, alt, adim ortasi, tirnak disarida)
        set_action(arm, "idle" if "idle" in bpy.data.actions else None, 0)
        pc = bone_w(arm, "toe_f.R") + V(0, -0.5, 1.5)
        shoot(sc, co, P("paw_front"), tuple(pc + V(-6, 30, 9)), tuple(pc), 50)
        shoot(sc, co, P("paw_side"), tuple(pc + V(30, 2, 5)), tuple(pc + V(0, -1, 0)), 50)
        hp = bone_w(arm, "toe.R") + V(0, -1, 2)
        shoot(sc, co, P("paw_hind"), tuple(hp + V(30, -10, 6)), tuple(hp + V(0, -1, 1.5)), 50)
        g_ = bpy.data.objects.get("_ground")
        if g_:
            g_.hide_render = True
        shoot(sc, co, P("paw_under"), tuple(pc + V(4, 0, -26)), tuple(pc + V(0, -0.8, 0)), 50)
        if g_:
            g_.hide_render = False
        if "walk" in bpy.data.actions:
            set_action(arm, "walk", 14)
            pc2 = bone_w(arm, "toe_f.R")
            shoot(sc, co, P("paw_step"), tuple(pc2 + V(34, 4, 6)), tuple(pc2 + V(0, -2, 2)), 45)
        if "swipe_r" in bpy.data.actions:
            set_action(arm, "swipe_r", ACT_RELEASE.get("swipe_r", 16))
            pc3 = bone_w(arm, "toe_f.R")
            shoot(sc, co, P("paw_claws"), tuple(pc3 + V(-10, 30, 6)), tuple(pc3), 50)
    if only in (None, "views", "face"):
        # yuz sayfasi: kaynak kirpintilariyla ayni aci / olcek
        def jaw_open(deg):
            set_action(arm, None, 0)
            pb = arm.pose.bones["jaw"]
            pb.rotation_quaternion = Quaternion(V(1, 0, 0), -math.radians(deg))
            bpy.context.view_layer.update()
        hc = _xf(V(0, 31.0, 37.0), 1.0)
        jaw_open(0)
        shoot(sc, co, P("face_front"), tuple(hc + 1.3 * V(0, 40, 6)), tuple(hc + 1.3 * V(0, 0, -0.5)), 50)
        shoot(sc, co, P("face_34"), tuple(hc + 1.3 * V(-26, 30, 7)), tuple(hc), 50)
        shoot(sc, co, P("face_side"), tuple(hc + 1.3 * V(-42, 0, 3)), tuple(hc + 1.3 * V(0, -1, 0)), 50)
        shoot(sc, co, P("angry_front"), tuple(hc + 1.3 * V(0, 26, 3)), tuple(hc + 1.3 * V(0, 0, 1.0)), 50)
        shoot(sc, co, P("angry_34"), tuple(hc + 1.3 * V(-17, 20, 3)), tuple(hc + 1.3 * V(0, 1, 0.5)), 50)
        shoot(sc, co, P("body_34"), (-100, 110, 40), (0, -6, 26), 35)
        shoot(sc, co, P("body_side"), (150, 0, 28), (0, -12, 26), 35)
        jaw_open(32)
        shoot(sc, co, P("face_front_open"), tuple(hc + 1.3 * V(0, 40, 8)), tuple(hc + 1.3 * V(0, 0, -1.5)), 50)
        shoot(sc, co, P("face_34_open"), tuple(hc + 1.3 * V(-24, 32, 4)), tuple(hc), 50)
        jaw_open(0)
        ec = bone_w(arm, "head") + V(EYE_X, 7.0, EYE_Z - 34.5)
        shoot(sc, co, P("eye_close"), tuple(ec + V(-2, 10, 0.5)), tuple(ec + V(-1.4, 0, 0)), 50)
    if only in (None, "anims") or (only and only.startswith("a:")):
        names = only[2:].split(",") if (only and only.startswith("a:")) else None
        for name, act in sorted(bpy.data.actions.items()):
            if name == "flame_flicker" or (names and name not in names):
                continue
            n = int(act.frame_range[1])
            fr = sorted(set([0, n // 5, 2 * n // 5, 3 * n // 5, 4 * n // 5, n]))
            ri = ACT_RELEASE.get(name)
            if ri is not None and ri not in fr:
                fr = sorted(fr[:-2] + [ri, n]) if len(fr) > 5 else sorted(fr + [ri])
            for f in fr:
                set_action(arm, name, f)
                if name in SIDE_CAM:
                    shoot(sc, co, P("a_%s_%03d" % (name, f)), (150, 10, 28), (0, -8, 24), 35)
                else:
                    shoot(sc, co, P("a_%s_%03d" % (name, f)), (-100, 115, 40), (0, 0, 26), 35)
    print("MT_RENDER_OK")


# ====================================================================== sayfalar (PIL)
def compose():
    from PIL import Image, ImageDraw
    os.makedirs(SHOTS, exist_ok=True)
    info = json.load(open(os.path.join(OUT_GLB, "matatabi_info.json"), encoding="utf8"))

    def fit(p, w, h):
        im = Image.open(p).convert("RGB"); im.thumbnail((w, h))
        bg = Image.new("RGB", (w, h), (30, 30, 30)); bg.paste(im, ((w - im.width) // 2, (h - im.height) // 2))
        return bg

    def save(sh, name):
        if os.environ.get("MT_TAG"):
            name = name.replace("matatabi_", "matatabi_%s_" % os.environ["MT_TAG"], 1)
        out = os.path.join(SHOTS, name + ".png")
        sh.save(out); print("SHEET", out)

    def sheet(name, pairs, w=900, h=600):
        sh = Image.new("RGB", (w * 2, (h + 26) * len(pairs)), (16, 16, 16)); d = ImageDraw.Draw(sh)
        for i, (a, b, la, lb) in enumerate(pairs):
            y = i * (h + 26)
            d.text((6, y + 6), "KAYNAK: " + la, fill=(255, 255, 255)); d.text((w + 6, y + 6), "MODEL: " + lb, fill=(255, 255, 255))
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
    # yuz kirpintisi (Matatabi.png)
    try:
        im = Image.open(F("Matatabi.png")).convert("RGB"); W_, H_ = im.size
        im.crop((int(W_ * 0.28), int(H_ * 0.12), int(W_ * 0.72), int(H_ * 0.62))).save(os.path.join(TMP, "crop_face.png"))
    except Exception as e:
        print("crop", e)
    sheet("matatabi_karsilastirma_govde", [
        (F("Matatabi.png"), R("aggro_front"), "onden alcak saldiri durusu (Matatabi)", "idle_aggro onden"),
        (F("Akatsuki_vs_Matatabi.png"), R("q34"), "3/4, kivrimlar + alev dilleri (Akatsuki_vs_Matatabi)", "3/4"),
        (os.path.join(REFS, "storm", "g_B_33.4.png"), R("side"), "yan, uzun govde + kuyruk (Storm 4)", "yan"),
        (F("Biju_full_transformation.png"), R("front"), "on, diger bijuu ile (Biju_full_transformation)", "on"),
        (os.path.join(REFS, "storm", "g_A_18.4.png"), R("back"), "iki kuyruk serit (Storm 4)", "arka 3/4"),
    ])
    FC = lambda n: os.path.join(REFS, "face", n)
    SR = lambda n: os.path.join(REFS, "storm", n)
    if "paws" in sys.argv or "face" not in sys.argv:
        sheet("matatabi_pati_karsilastirma", [
            (SR("paw_front_storm.png"), R("paw_front"), "Storm 4: on patiler (genis, 4 parmak, koyu tirnak)", "on pati onden"),
            (SR("paw_side_storm.png"), R("paw_side"), "Storm 4: pati yandan", "on pati yandan"),
            (SR("paw_side_storm.png"), R("paw_hind"), "Storm 4: arka pati + topuk", "arka pati + topuk"),
            (SR("paw_front_storm.png"), R("paw_under"), "alt: kaynakta gorunmuyor (kedi anatomisi: avuc + 4 parmak yastigi)", "pati alti"),
            (SR("paw_side_storm.png"), R("paw_step"), "adim", "yuruyus kare 14 (parmak kivrik)"),
            (SR("paw_front_storm.png"), R("paw_claws"), "saldiri: tirnaklar disarida", "pence vurusu (tirnak disari)"),
        ], w=700, h=520)
        if "paws" in sys.argv:
            return
    if "face" in sys.argv:
        sheet("matatabi_kizgin_yuz", [
            (SR("face_storm.png"), R("angry_front"), "Storm 4: ofkeli bakis (yakin)", "onden yakin, dinlenme ifadesi"),
            (FC("face_34_open.png"), R("angry_34"), "Akatsuki_vs_Matatabi: hirlama", "3/4 yakin"),
            (SR("conn_01.png") if os.path.exists(SR("conn_01.png")) else SR("face_storm.png"), R("body_34"), "Storm 4: tam govde", "tam govde 3/4"),
            (os.path.join(REFS, "storm", "g_B_33.4.png"), R("body_side"), "Storm 4: yan siluet", "tam govde yan"),
        ], w=700, h=520)
        sheet("matatabi_yuz_sayfasi", [
            (SR("face_storm.png"), R("face_front"), "Storm 4 yakin cekim (yuvarlak bas, kisa burun)", "onden, agiz KAPALI"),
            (FC("face_34_close.png"), R("face_34"), "3/4 (Cat_Flame_Roaring_Fire)", "3/4, agiz kapali"),
            (os.path.join(REFS, "storm", "g_B_33.4.png"), R("face_side"), "yan (Storm 4 kare)", "yan, agiz kapali"),
            (SR("face_storm.png"), R("face_front_open"), "Storm 4: agiz acik (oval, pembe dudak)", "onden, agiz acik (cene 32)"),
            (FC("face_34_open.png"), R("face_34_open"), "3/4 hirlama (Akatsuki_vs_Matatabi)", "3/4 agiz acik"),
        ], w=700, h=520)
        return
    sheet("matatabi_karsilastirma_yuz", [
        (os.path.join(TMP, "crop_face.png"), R("head_front"), "yuz onden (Matatabi)", "bas onden"),
        (F("Matatabi_using_Tailed_Beast_Ball.png"), R("mouth_open_close"), "acik agiz, disler (Tailed_Beast_Ball)", "kukreme kare 20"),
        (os.path.join(REFS, "skills", "Cat_Flame_Roaring_Fire.png"), R("head_34"), "yuz yakin (Cat_Flame_Roaring_Fire)", "bas 3/4"),
        (F("Akatsuki_vs_Matatabi.png"), R("head_side"), "kulak, yanak alevi", "bas yan"),
        (os.path.join(TMP, "crop_face.png"), R("eye_close"), "goz: sag sari / sol yesil", "goz yakin"),
    ])
    grid("matatabi_acilar", [(R(n), n) for n in ("front", "side", "back", "q34", "q34_low", "top", "rest_front", "aggro_front", "head_front",
                                                  "head_34", "head_side", "mouth_open_close", "mouth_open_full", "eye_close")])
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
        grid("matatabi_aksiyon_%02d" % (i // 4 + 1), files, cols=6, w=360, h=270)


if __name__ == "__main__":
    if not HAVE_BPY:
        compose()
    else:
        argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["build"]
        if argv[0] == "build":
            build()
        elif argv[0] == "render":
            render(argv[1] if len(argv) > 1 else None)
