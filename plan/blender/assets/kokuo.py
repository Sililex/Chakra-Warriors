"""Kokuo (Gobi, Bes Kuyruk) - kaynaktan, sifirdan Blender modeli + iskelet + aksiyonlar. Sablon: matatabi.py / shukaku.py (yardimcilar oradan).

Kaynaklar refs/bijuu/kokuo/ (Narutopedia: Kokuo, Kokuos_Tailed_Beast_Ball, Tsunoori, Young_Kokuo, Biju_full_transformation, Seishin_Sekai,
Biju_released, Tailed_Beasts_vs_Madara, Tailed_Beast_Reunion, Fungokyaku, Steam_Armour_Anime) + storm/ (Storm 4 / Revolution kareleri).
Ortak tasarim (wiki: "beyaz at, yunus basli; iki uzun sivri boynuz + onde iki kisa; boynuz uclari, toynaklar ve kuyruk uclari ten rengi,
ondan once ayni renkte benekler; koyu mavi-yesil gozlerin altinda kirmizi isaret"):
- ince uzun bacakli, derin goguslu beyaz at govdesi; uzun kalin boyun one-yukari, bas one-asagi egik (Storm: saldiri tasimasi)
- yunus basi: uzun, yuvarlak uclu gaga, yanlara dogru genisleyen kafatasi, uzun agiz cizgisi gozun altina kadar kalkar (sirit);
  agiz icinde sik ucgen disler (Kokuos_Tailed_Beast_Ball), mor-pembe agiz ici
- gozler basin ust-yanlarinda, ofkeli: kalin ust kapak cizgisi, ic kose asagi, kirmizi cerceve + goz alti kirmizi isaret, acik camgobegi iris
- iki uzun boynuz kafatasinin arkasindan yukari-geri-disa, iki kisa boynuz alinda; uclar ten rengi, oncesinde benekler
- sirtta ve ensede kirpik tuy tutamlari, sirtta acik mavi zikzak tuy cizgileri, kuyruk kokunde tuy yakasi
- bes genis, gur kuyruk yelpaze gibi geriye-yukari; uclari ten rengi, tuy cizgili
- renk: beyaz + acik mavi-gri golge (2-3 ton), ince gri cizgi, alt bacaklarda hafif kir
Calistir:  blender -b --python plan/blender/assets/kokuo.py -- build      (model + aksiyon + glb + .blend)
           blender -b --python plan/blender/assets/kokuo.py -- render     (.blend'den goruntuler)
           python plan/blender/assets/kokuo.py compose                    (kaynak | model sayfalari, PIL)
Eksenler: Blender Z yukari, on +Y, sag +X -> glTF/Godot +Y yukari, on -Z. 1 birim = 1 m.
"""
import math, os, sys, random, json

ROOT_DIR = r"D:\Naruto 3D Game"
TMP = os.path.join(ROOT_DIR, "_tmp", "kokuo")
OUT_GLB = os.path.join(ROOT_DIR, "_tmp", "assets", "glb", "kokuo")
SHOTS = os.path.join(ROOT_DIR, "Ekran görüntüleri", "2026-12-17", "kokuo")
REFS = os.path.join(ROOT_DIR, "refs", "bijuu", "kokuo")
REN = os.path.join(TMP, "render")
BLEND = os.path.join(OUT_GLB, "kokuo.blend")
GLB = os.path.join(OUT_GLB, "kokuo.glb")
TEX = 2048
FPS = 30
N_TAIL = 12
VER = os.environ.get("KK_VER", "v1")

# renkler (sRGB) - Kokuo.png / Biju_full_transformation / Storm kareleri piksel ornekleri
C_WHITE = (0.95, 0.955, 0.97)
C_SHADE = (0.79, 0.83, 0.90)
C_SHADE2 = (0.64, 0.70, 0.81)
C_LINE = (0.36, 0.39, 0.50)
C_SCRATCH = (0.55, 0.68, 0.86)
C_TAN = (0.86, 0.70, 0.47)
C_TAN_D = (0.68, 0.51, 0.31)
C_RED = (0.78, 0.13, 0.16)
C_INK = (0.10, 0.10, 0.14)
C_MOUTH = (0.55, 0.30, 0.46)
C_MOUTH_D = (0.28, 0.12, 0.22)
C_TONGUE = (0.86, 0.50, 0.56)
C_DIRT = (0.62, 0.58, 0.52)

# bas ekseni (arka kafatasi -> gaga ucu) ve kesit yaricaplari (en, yukseklik)
HEAD_AX = [(0, 23.9, 37.3), (0, 26.5, 37.6), (0, 29.5, 36.7), (0, 32.3, 35.1), (0, 34.9, 33.4), (0, 37.1, 32.1), (0, 38.7, 31.2)]
HEAD_RR = [(3.3, 3.2), (4.1, 3.8), (4.1, 3.6), (3.7, 3.3), (3.25, 2.95), (2.85, 2.6), (2.35, 2.15)]
# 2026-12-22 oyuncu: "yuz daha kisa, cene ve goz daha buyuk" (Kokuo.png: kisa, kut, yuvarlak gaga) -> gaga kafatasindan sonra %28 kisalir
HEAD_PIV, HEAD_F = (0.0, 29.5, 36.7), 0.72


def _hs(p):
    """gaga kisaltma: kafatasinin (HEAD_PIV) onundeki her nokta pivota dogru HEAD_F ile cekilir"""
    x, y, z = p
    if y <= HEAD_PIV[1]:
        return (x, y, z)
    return (x, HEAD_PIV[1] + (y - HEAD_PIV[1]) * HEAD_F, HEAD_PIV[2] + (z - HEAD_PIV[2]) * HEAD_F)


HEAD_AX = [_hs(p) for p in HEAD_AX]
MOUTH_BACK = 0.60          # agiz kosesi bas ekseninin %40'inda (gozun altinda)
EYE_W, EYE_H = 1.75, 1.22          # 2026-12-22: daha buyuk, yuvarlak goz (Kokuo.png)
EYE_C = (2.85, 31.0, 38.0)   # hedef (yuzeye izdusurulur)
EYE_VIEW = (0.52, 0.70, 0.48)
EYE_TILT = 4.0

# kuyruklar: yelpaze (taban yaw derece, yukseklik carpani)
# bes ayri kuyruk (Kokuo.png / Biju_full_transformation: bes kalin, ayri, sayilabilir): kokleri sagri boyunca yan yana (x), yelpaze +-18/+-36 derece,
# yukseklikleri kademeli (orta en yuksek) -> arkadan, ustten ve 3/4'ten bes tane net sayilir, birbirine kaynamaz
TAIL_SPEC = (("a", -36.0, 0.70, -3.0, -0.6), ("b", -18.0, 1.10, -1.5, 0.3), ("c", 0.0, 1.45, 0.0, 0.9), ("d", 18.0, 1.10, 1.5, 0.3), ("e", 36.0, 0.70, 3.0, -0.6))
TAIL_ROOT = (0.0, -16.5, 29.0)
TAIL_LEN = 44.0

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


def tail_pts(yaw, hk, xo=0.0, zo=0.0):
    a = math.radians(yaw)
    h = (math.sin(a), -math.cos(a))
    r0 = (TAIL_ROOT[0] + xo, TAIL_ROOT[1], TAIL_ROOT[2] + zo)
    out = []
    prof = [(0.0, 0.0, 0.0), (5.5, 3.6, 0.0), (11.5, 6.8, 0.8), (18.0, 8.6, 1.6), (24.5, 9.0, 1.8), (31.0, 7.8, 1.2), (37.0, 5.4, 0.0), (42.0, 2.6, -1.6)]
    for i, (d, z, w) in enumerate(prof):
        sw = w * (1 if yaw >= 0 else -1) if abs(yaw) > 1 else w * 0.6
        lat = (-h[1], h[0])   # sola-saga kivrim
        out.append((r0[0] + h[0] * d + lat[0] * sw + (0.6 * math.sin(a) if i == 0 else 0.0),
                    r0[1] + h[1] * d + lat[1] * sw, r0[2] + z * hk + (0 if i else 0)))
    return out


TAILS = tuple((t, tail_pts(yw, hk, xo, zo)) for t, yw, hk, xo, zo in TAIL_SPEC)


# ====================================================================== egri (kuyruk / bas orta cizgisi)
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

    def proj(self, p):
        """en yakin s"""
        best = (1e9, 0.0)
        for i in range(len(self.P) - 1):
            a = self.P[i]; b = self.P[i + 1]; ab = b - a
            t = max(0.0, min(1.0, (p - a).dot(ab) / max(ab.length_squared, 1e-9)))
            d = (p - (a + ab * t)).length
            if d < best[0]:
                best = (d, self.S[i] + t * (self.S[i + 1] - self.S[i]))
        return best[1], best[0]


def tail_radius(k):
    """k = s / L: gur tuy kuyrugu - kokte dar, 1/3'te en genis, uca sivri"""
    if k < 0.12:
        return 1.7 + 10.0 * k
    return max(0.35, 2.95 * (1 - ((k - 0.12) / 0.88) ** 1.8) + 0.15)


_HC = None


def HC():
    global _HC
    if _HC is None:
        _HC = Curve(HEAD_AX)
    return _HC


def head_r(k):
    k = max(0.0, min(1.0, k)) * (len(HEAD_RR) - 1)
    i = min(int(k), len(HEAD_RR) - 2); t = k - i
    a, b = HEAD_RR[i], HEAD_RR[i + 1]
    return a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t


def head_frame(s):
    hc = HC()
    c = hc.at(s); d = hc.tan(s)
    U = V(1, 0, 0).cross(d).normalized()
    return c, d, U


def horn_list():
    """(ad, taban, yon, boy, taban yaricap, kemik)"""
    out = []
    for s, sx in (("R", 1), ("L", -1)):
        out.append(("horn." + s, V(2.35 * sx, 25.8, 39.5), V(0.38 * sx, -0.62, 0.68).normalized(), 12.5, 1.55, V(0.5 * sx, 0.2, 0.35)))
        out.append(("horn_f." + s, V(1.45 * sx, 28.7, 40.1), V(0.22 * sx, -0.42, 0.88).normalized(), 5.6, 0.95, V(0.3 * sx, 0.4, 0.2)))
    return out


def horn_curve(base, d, L, bend):
    return [base + d * (L * t) + bend * (L * 0.16 * t * t) for t in (0.0, 0.25, 0.5, 0.75, 1.0)]


# ====================================================================== iskelet (dinlenme, on +Y, sag +X)
def rig_def():
    B = [("root", V(0, 0, 0), V(0, 4, 0), None),
         ("hips", V(0, -15, 26.5), V(0, -8, 27), "root"),
         ("spine_01", V(0, -8, 27), V(0, -0.5, 27.2), "hips"),
         ("spine_02", V(0, -0.5, 27.2), V(0, 6.5, 27.6), "spine_01"),
         ("chest", V(0, 6.5, 27.6), V(0, 13, 29), "spine_02"),
         ("neck_01", V(0, 13.2, 29.5), V(0, 19.0, 32.6), "chest"),
         ("neck_02", V(0, 19.0, 32.6), V(0, 24.5, 34.9), "neck_01"),
         ("head", V(0, 24.5, 34.9), V(0, 24.5, 40.9), "neck_02"),
         ("jaw", V(0, 29.1, 34.1), V(*_hs((0, 38.5, 28.1))), "head"),
         ("mouth", V(*_hs((0, 40.4, 30.4))), V(*_hs((0, 42.2, 29.3))), "head"),          # agiz cikisi: bijudama / buhar topu
         ("head_top", V(0, 27.1, 41.1), V(0, 27.1, 43.1), "head")]       # binici (alin ustu, boynuzlar arasi)
    for nm, b, d, L, r, bend in horn_list():
        pc = horn_curve(b, d, L, bend)
        B.append((nm, pc[0], pc[-1], "head"))
    for s, sx in (("R", 1), ("L", -1)):
        def X(v):
            return V(v.x * sx, v.y, v.z)
        # at on bacagi: kurek - pazu (geri-asagi) - on kol (dik) - incik (dik) - bilek+toynak
        B += [("scapula." + s, X(V(4.4, 10.5, 28.6)), X(V(5.2, 15.4, 21.4)), "chest"),
              ("upper_arm." + s, X(V(5.2, 15.4, 21.4)), X(V(4.8, 10.9, 16.0)), "scapula." + s),
              ("forearm." + s, X(V(4.8, 10.9, 16.0)), X(V(4.6, 13.0, 8.0)), "upper_arm." + s),
              ("hand." + s, X(V(4.6, 13.0, 8.0)), X(V(4.6, 12.9, 2.7)), "forearm." + s),
              ("toe_f." + s, X(V(4.6, 12.9, 2.7)), X(V(4.6, 14.6, 0.55)), "hand." + s)]
        # arka bacak: uyluk (one-asagi) - incik (geri-asagi) - topuk-incik (dik) - bilek - toynak
        B += [("thigh." + s, X(V(5.0, -13.4, 23.0)), X(V(5.0, -9.6, 15.2)), "hips"),
              ("shin." + s, X(V(5.0, -9.6, 15.2)), X(V(4.9, -15.6, 9.4)), "thigh." + s),
              ("hock." + s, X(V(4.9, -15.6, 9.4)), X(V(4.8, -15.2, 2.7)), "shin." + s),
              ("foot." + s, X(V(4.8, -15.2, 2.7)), X(V(4.8, -14.0, 0.9)), "hock." + s),
              ("toe." + s, X(V(4.8, -14.0, 0.9)), X(V(4.8, -12.6, 0.55)), "foot." + s)]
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
    # govde: derin gogus, kisa sirt, yuvarlak sagri (at)
    ty = [-19.0, -16.5, -12.0, -6.0, 0.0, 6.0, 11.0, 15.0, 17.6]
    tz = [25.6, 25.6, 25.0, 24.2, 23.6, 23.4, 23.8, 24.4, 25.6]
    trx = [3.6, 5.6, 6.3, 5.9, 5.8, 6.2, 6.4, 5.6, 3.8]
    trz = [3.8, 5.4, 5.9, 5.6, 5.8, 6.4, 6.8, 6.0, 4.2]
    add(tub("hp_torso", [V(0, y, z) for y, z in zip(ty, tz)], list(zip(trx, trz)), ring=48, sub=5, col=col, cap0=0.8, cap1=0.6),
        ["hips", "spine_01", "spine_02", "chest"], 4.0)
    # sagri / kalca kaslari, gogus kaslari
    for sx in (1, -1):
        add(ell("hp_rump%d" % sx, V(3.2 * sx, -13.8, 26.4), (3.9, 6.2, 4.6), col=col, seg=32), ["hips"], 3.0)
    add(ell("hp_brisket", V(0, 15.4, 22.6), (4.0, 2.8, 4.8), col=col, seg=32), ["chest"], 2.0)
    add(ell("hp_withers", V(0, 9.5, 29.0), (3.2, 6.0, 2.6), col=col, seg=32), ["chest", "spine_02"], 3.0)
    # boyun: kalin, one-yukari kemerli
    add(tub("hp_neck", [V(0, 11.0, 26.8), V(0, 16.0, 30.4), V(0, 20.4, 33.2), V(0, 24.0, 35.6), V(0, 25.9, 36.9)],
            [(4.9, 6.4), (4.2, 5.3), (3.7, 4.4), (3.3, 3.7), (3.0, 3.2)], ref=V(1, 0, 0), ring=40, col=col, cap0=0.4, cap1=0.4),
        ["chest", "neck_01", "neck_02", "head"], 2.5)
    # yele: ense ve sirt boyunca geriye yatan kirpik tuy tutamlari (Storm a_066 / Kokuo.png)
    rnt = random.Random(5)
    ridge = Curve([(0, 24.8, 40.0), (0, 21.8, 37.6), (0, 18.0, 35.0), (0, 13.6, 32.2), (0, 8.0, 30.6), (0, 2.0, 29.6), (0, -5.0, 29.6),
                   (0, -11.0, 30.4)])
    nr = 22
    for k in range(nr):
        t = k / (nr - 1)
        p = ridge.at(ridge.L * t)
        for j, ox in enumerate((-1.1, 1.1) if t < 0.8 else (0.0,)):
            a0 = p + V(ox + rnt.uniform(-0.3, 0.3), rnt.uniform(-0.6, 0.6), -1.1 - 0.3 * abs(ox))
            d0 = (V(ox * 0.45, -1.0, 0.42 - 0.2 * t)).normalized()
            L = rnt.uniform(1.8, 2.7) * (1.1 if t < 0.5 else 0.85)
            pts = [a0 - d0 * 1.0, a0 + d0 * (L * 0.45) + V(0, 0, 0.2), a0 + d0 * L + V(0, -0.4, 0.25)]
            add(tub("hp_mane%d_%d" % (k, j), pts, [(1.0, 0.8), (0.62, 0.48), (0.06, 0.05)], ref=V(1, 0, 0), ring=12, sub=4, col=col, cap0=0.5, cap1=0.2),
                ["neck_01", "neck_02", "chest", "spine_02", "spine_01", "hips"], 3.0)
    # kuyruk koku tuy yakasi
    for k in range(10):
        a = -math.pi * 0.9 + math.pi * 1.8 * k / 9
        a0 = V(*TAIL_ROOT) + V(math.sin(a) * 2.6, 1.2 - 0.6 * math.cos(a), 1.8 * math.cos(a) - 0.6)
        d0 = V(math.sin(a) * 0.8, -0.6, 0.5 * math.cos(a) + 0.2).normalized()
        pts = [a0 - d0 * 0.8, a0 + d0 * 1.8, a0 + d0 * 3.6 + V(0, -0.6, 0.2)]
        add(tub("hp_tcol%d" % k, pts, [(0.6, 0.8), (0.42, 0.5), (0.05, 0.06)], ref=V(0, 0, 1), ring=12, sub=4, col=col, cap0=0.5, cap1=0.2),
            ["hips"], 2.0)
    # ---- yunus basi: uzun kafatasi + gaga (bas ekseni boyunca elips kesitli tup)
    add(tub("hp_head", [V(*p) for p in HEAD_AX], list(HEAD_RR), ref=V(1, 0, 0), ring=48, sub=5, col=col, cap0=0.85, cap1=0.95),
        ["head"], 3.0)
    hc = HC()
    pitch = math.atan2(HEAD_AX[-1][2] - HEAD_AX[2][2], HEAD_AX[-1][1] - HEAD_AX[2][1])
    qp = Quaternion(V(1, 0, 0), pitch)
    # alt cene hacmi (gaganin alt yarisi dolgun), yanak kaslari
    c, d, U = head_frame(hc.L * 0.62)
    add(ell("hp_jawl", c - U * 1.45 + d * 0.3, (2.85, 5.0, 2.05), col=col, seg=36, rot=qp), ["jaw"], 3.0)      # 2026-12-22 daha iri, yuvarlak alt cene
    for sx in (1, -1):
        c, d, U = head_frame(hc.L * 0.36)
        add(ell("hp_cheek%d" % sx, c + V(2.5 * sx, 0, 0) - U * 1.0, (1.7, 2.6, 1.7), col=col, seg=28, rot=qp), ["head"], 3.0)
        # (kas kemeri kaldirildi 2026-12-22: "no brows on Kokuo")
        c, d, U = head_frame(hc.L * 0.47)
        if False: add(ell("hp_brow%d" % sx, c + V(2.45 * sx, 0, 0) + U * 2.55 + d * 0.1, (1.05, 2.35, 0.62), col=col, seg=28,
                rot=qp @ Quaternion(V(0, 0, 1), -0.30 * sx) @ Quaternion(V(1, 0, 0), -0.22) @ Quaternion(V(0, 1, 0), 0.55 * sx)), ["head"], 3.0)
    # boynuzlar (bas agina dahil; uclari ten boyasi)
    for nm, b, d, L, r, bend in horn_list():
        pc = horn_curve(b, d, L, bend)
        add(tub("hp_" + nm, [b - d * 1.2] + pc, [(r * 1.05, r * 1.05), (r, r), (r * 0.82, r * 0.82), (r * 0.6, r * 0.6), (r * 0.36, r * 0.36), (0.1, 0.1)],
                ref=V(1, 0, 0), ring=18, sub=4, col=col, cap0=0.5, cap1=0.2), [nm], 1.0)
    add(ell("hp_throat", V(0, 26.2, 32.0), (2.7, 3.4, 2.4), col=col, seg=32), ["head", "neck_02"], 2.0)
    for s, sx in (("R", 1), ("L", -1)):
        # on bacak: omuz kasi, pazu, on kol (kasli ust), dik incik, bilek eklemi, toynak
        add(ell("hp_shoulder" + s, V(4.4 * sx, 13.0, 24.0), (2.4, 4.6, 5.6), col=col, seg=32, rot=Quaternion(V(1, 0, 0), 0.5)), ["scapula." + s, "upper_arm." + s], 3.0)
        a, b_ = H("upper_arm." + s), T("upper_arm." + s); d = (b_ - a).normalized()
        add(tub("hp_uarm" + s, [a - d * 1.4, a + d * 2.5, b_ + d * 0.4], [(2.7, 3.2), (2.4, 2.8), (2.0, 2.2)], ref=V(1, 0, 0), ring=28, col=col),
            ["upper_arm." + s], 3.0)
        a, b_ = H("forearm." + s), T("forearm." + s); d = (b_ - a).normalized()
        add(tub("hp_farm" + s, [a - d * 0.8, a + d * 2.2, a + d * 5.0, b_ + d * 0.3], [(2.0, 2.3), (1.75, 1.9), (1.2, 1.25), (1.05, 1.05)],
                ref=V(1, 0, 0), ring=24, col=col), ["forearm." + s], 2.0)
        add(ell("hp_knee" + s, b_ + V(0, 0.15, 0), (1.25, 1.2, 1.35), col=col, seg=20), ["forearm." + s, "hand." + s], 1.0)
        a, b_ = H("hand." + s), T("hand." + s); d = (b_ - a).normalized()
        add(tub("hp_cannon" + s, [a, a + d * 2.5, b_], [(0.95, 0.95), (0.85, 0.85), (0.9, 0.9)], ref=V(1, 0, 0), ring=20, col=col), ["hand." + s], 1.0)
        add(ell("hp_fetl" + s, b_ + V(0, -0.25, 0.1), (1.15, 1.2, 1.15), col=col, seg=20), ["hand." + s, "toe_f." + s], 1.0)
        tf = T("toe_f." + s)
        add(tub("hp_past" + s, [b_ + V(0, 0.1, 0), b_ + V(0, 0.75, -1.0)], [(0.95, 0.95), (1.05, 1.05)], ref=V(1, 0, 0), ring=18, col=col, cap0=0.3, cap1=0.3),
            ["toe_f." + s], 1.0)
        add(ell("hp_hoof" + s, V(tf.x, b_.y + 0.95, 1.2), (1.55, 1.85, 1.2), col=col, seg=24), ["toe_f." + s], 1.0)
        # arka bacak: genis but / gaskin kasi, uyluk, incik, topuk, dik incik, bilek, toynak
        add(ell("hp_ham" + s, V(4.4 * sx, -14.6, 22.0), (2.6, 4.8, 6.2), col=col, seg=32, rot=Quaternion(V(1, 0, 0), -0.25)), ["thigh." + s, "hips"], 3.0)
        a, b_ = H("thigh." + s), T("thigh." + s); d = (b_ - a).normalized()
        add(tub("hp_thigh" + s, [a - d * 0.5, a + d * 4.0, b_ + d * 0.4], [(3.0, 3.8), (2.7, 3.2), (2.0, 2.2)], ref=V(1, 0, 0), ring=28, col=col),
            ["thigh." + s], 3.0)
        a, b_ = H("shin." + s), T("shin." + s); d = (b_ - a).normalized()
        add(tub("hp_shin" + s, [a - d * 0.4, a + d * 2.5, b_ + d * 0.2], [(1.9, 2.4), (1.5, 1.7), (1.0, 1.05)], ref=V(1, 0, 0), ring=24, col=col),
            ["shin." + s], 2.0)
        add(ell("hp_hockj" + s, b_ + V(0, -0.5, 0.2), (1.1, 1.45, 1.4), col=col, seg=20), ["shin." + s, "hock." + s], 1.0)
        a, b_ = H("hock." + s), T("hock." + s); d = (b_ - a).normalized()
        add(tub("hp_hcannon" + s, [a, a + d * 3.0, b_], [(0.95, 0.95), (0.85, 0.85), (0.9, 0.9)], ref=V(1, 0, 0), ring=20, col=col), ["hock." + s], 1.0)
        add(ell("hp_hfetl" + s, b_ + V(0, -0.25, 0.1), (1.1, 1.15, 1.1), col=col, seg=20), ["hock." + s, "foot." + s], 1.0)
        tt = T("toe." + s)
        add(tub("hp_hpast" + s, [b_ + V(0, 0.1, 0), b_ + V(0, 0.75, -1.0)], [(0.9, 0.9), (1.0, 1.0)], ref=V(1, 0, 0), ring=18, col=col, cap0=0.3, cap1=0.3),
            ["foot." + s], 1.0)
        add(ell("hp_hhoof" + s, V(tt.x, b_.y + 0.95, 1.15), (1.45, 1.75, 1.15), col=col, seg=24), ["toe." + s, "foot." + s], 1.0)
    # kuyruklar: gur, hafif yassi tuy kuyrugu
    for t, pts in TAILS:
        c = Curve(pts)
        n = 24
        cp = [c.at(c.L * i / n) for i in range(n + 1)]
        rr = [(tail_radius(i / n), tail_radius(i / n) * 0.72) for i in range(n + 1)]
        add(tub("hp_tail_" + t, cp, rr, ref=V(1, 0, 0), ring=26, sub=3, col=col, cap0=0.7, cap1=0.6),
            ["tail_%s_%02d" % (t, k + 1) for k in range(N_TAIL)], 2.0)
    return parts


# ====================================================================== agiz cizgisi (gaga boyunca, gozun altina kadar)
def mouth_path(bvh, n=33):
    """u -1 sol kose .. 0 gaga ucu .. +1 sag kose. Yuzeyde noktalar + normal"""
    hc = HC()
    pts = []
    for i in range(n):
        u = -1 + 2 * i / (n - 1)
        a = abs(u); sx = 1 if u >= 0 else -1
        s = hc.L * (1.0 - MOUTH_BACK * a)
        c, d, U = head_frame(s)
        rx, rz = head_r(s / hc.L)
        rise = S.ss((a - 0.72) / 0.28)
        zo = -0.36 * rz + 1.25 * rise
        k = S.ss(a / 0.14)
        od = (d * (1 - k) + V(sx, 0, 0) * k).normalized()
        tgt = c + U * zo + d * (0.9 * (1 - k))
        o = tgt + od * 25
        hit = bvh.ray_cast(o, -od, 60)
        p = hit[0] if hit[0] is not None else tgt
        nrm = hit[1] if hit[1] is not None else od
        pts.append((p.copy(), nrm.copy()))
    return pts


def _inward(nr):
    U = head_frame(HC().L * 0.7)[2]
    h = nr - U * nr.dot(U)
    return (-h).normalized() if h.length > 1e-4 else V(0, -1, 0)


def mouth_cutter(mp, col):
    U = head_frame(HC().L * 0.7)[2]
    pts = [p + _inward(nr) * 0.95 for p, nr in mp]
    rads = []
    for i in range(len(mp)):
        a = abs(-1 + 2 * i / (len(mp) - 1))
        rads.append((max(0.10, 0.19 * (1 - a ** 4)), 2.1))
    return G.tube("cut_mouth", pts, rads, ref=U, ring=24, sub=3, col=col, cap0=0.9, cap1=0.9)


def _cav_spec():
    hc = HC()
    c, d, U = head_frame(hc.L * 0.70)
    pitch = math.atan2(d.z, d.y)
    return c - U * 0.55, (1.55, 5.2, 0.55), Quaternion(V(1, 0, 0), pitch)


def _head_smooth_w(p):
    hc = HC()
    s, dist = hc.proj(p)
    if p.y < 22.5:
        return 0.0
    c, d, U = head_frame(s)
    rx, rz = head_r(s / hc.L)
    up = (p - c).dot(U)
    if up > rz + 0.6:          # boynuz kokleri yumusatilmaz
        return 0.0
    return min(1.0, max(0.0, (rx + 1.8 - dist) / 1.2))


def make_body(parts, hcol, gcol):
    bm = bmesh.new()
    for o, _, _ in parts:
        bm.from_mesh(o.data)
    uni = G.obj_from_bm("kk_union", bm, (), hcol)
    mr = uni.modifiers.new("rm", 'REMESH'); mr.mode = 'VOXEL'; mr.voxel_size = 0.18; mr.adaptivity = 0.0
    ms = uni.modifiers.new("sm", 'SMOOTH'); ms.factor = 0.5; ms.iterations = 7
    G.apply_mods(uni)
    vg = uni.vertex_groups.new(name="headsm")
    for v in uni.data.vertices:
        w = _head_smooth_w(v.co)
        if w > 0:
            vg.add([v.index], w, 'REPLACE')
    ls = uni.modifiers.new("lsm", 'LAPLACIANSMOOTH'); ls.vertex_group = "headsm"; ls.iterations = 10; ls.lambda_factor = 0.5
    ls.use_volume_preserve = True; ls.use_normalized = True
    G.apply_mods(uni)
    print('KK remesh tris', len(uni.data.polygons))
    bvh_pre = BVHTree.FromObject(uni, bpy.context.evaluated_depsgraph_get())
    pc = bpy.data.objects.new('_precut', uni.data.copy()); hcol.objects.link(pc)
    mp = mouth_path(bvh_pre)
    cut = mouth_cutter(mp, hcol)
    mc = cut.modifiers.new('rm', 'REMESH'); mc.mode = 'VOXEL'; mc.voxel_size = 0.08
    G.apply_mods(cut)
    md = uni.modifiers.new("b", 'BOOLEAN'); md.object = cut; md.operation = 'DIFFERENCE'; md.solver = 'EXACT'
    G.apply_mods(uni)
    bpy.data.objects.remove(cut)
    cc, cr, cq = _cav_spec()
    cav = G.ellipsoid("cut_cavity", cc, cr, seg=40, col=hcol, rot=cq)
    md = uni.modifiers.new("b2", 'BOOLEAN'); md.object = cav; md.operation = 'DIFFERENCE'; md.solver = 'EXACT'
    G.apply_mods(uni)
    bpy.data.objects.remove(cav)
    nt = sum(len(p.vertices) - 2 for p in uni.data.polygons)
    body = bpy.data.objects.new("Kokuo_body", uni.data.copy()); gcol.objects.link(body)
    # agiz yarigi + goz cevresi seyreltilmez
    vgd = body.vertex_groups.new(name="dec")
    cl = [p + _inward(nr) * 0.95 for p, nr in mp]
    ec = [V(EYE_C[0], EYE_C[1], EYE_C[2]), V(-EYE_C[0], EYE_C[1], EYE_C[2])]
    for v in body.data.vertices:
        c = v.co
        if c.y < 22.0 or c.z < 25.0:
            vgd.add([v.index], 1.0, 'REPLACE'); continue
        dmin = min((c - q).length for q in cl)
        de = min((c - q).length for q in ec)
        vgd.add([v.index], 0.0 if (dmin < 1.6 or de < 2.6) else 1.0, 'REPLACE')
    md = body.modifiers.new("dec", 'DECIMATE'); md.ratio = 90000.0 / nt; md.use_symmetry = False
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
    print("KK body tris", len(body.data.polygons))
    return body, bvh_pre


def eye_frames(bvh):
    """goz merkezi + yuzey normali + yatay eksen (u+ = dis/arka kose) + yukari"""
    out = {}
    hc = HC()
    for s, sx in (("R", 1), ("L", -1)):
        tgt = V(EYE_C[0] * sx, EYE_C[1], EYE_C[2])
        view = V(EYE_VIEW[0] * sx, EYE_VIEW[1], EYE_VIEW[2]).normalized()
        hit = bvh.ray_cast(tgt + view * 12, -view, 30)
        c = hit[0]; n = hit[1].normalized()
        n = (n * 0.7 + view * 0.3).normalized()
        sp, _ = hc.proj(c)
        _, d, Uh = head_frame(sp)
        ax = V(0, -1, 0.42); ax = (ax - n * ax.dot(n)).normalized()           # dis kose = arka-yukari (ofkeli egim ~23 derece)
        up = Uh - n * Uh.dot(n) - ax * Uh.dot(ax); up.normalize()
        tl = math.radians(EYE_TILT)
        ax2 = (ax * math.cos(tl) + up * math.sin(tl)).normalized()  # dis (arka) kose yukari
        up2 = Uh - n * Uh.dot(n) - ax2 * Uh.dot(ax2); up2.normalize()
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
    # kuyruk bolgesi + kuyruk parametresi
    tdist = np.full(len(P), 1e9); ttan = np.zeros((len(P), 3)); tk = np.zeros(len(P))
    for c in tails:
        C = np.array([tuple(q) for q in c.P[::2]])
        Ss = np.array(c.S[::2])
        for i in range(len(C) - 1):
            a = C[i]; b = C[i + 1]; ab = b - a
            t = np.clip(((P - a) @ ab) / max(ab @ ab, 1e-9), 0, 1)
            d = np.linalg.norm(P - (a + t[:, None] * ab), axis=1)
            better = d < tdist
            tdist = np.where(better, d, tdist)
            ttan[better] = ab / np.linalg.norm(ab)
            tk = np.where(better, (Ss[i] + t * (Ss[i + 1] - Ss[i])) / c.L, tk)
    is_tail = (tdist < 5.2) & (y < -16.0) & (tk > 0.06)
    hc = HC()
    HA = np.array([tuple(q) for q in hc.P])
    hd = np.full(len(P), 1e9)
    for i in range(len(HA) - 1):
        a = HA[i]; b = HA[i + 1]; ab = b - a
        t = np.clip(((P - a) @ ab) / max(ab @ ab, 1e-9), 0, 1)
        hd = np.minimum(hd, np.linalg.norm(P - (a + t[:, None] * ab), axis=1))
    is_head = (hd < 5.2) & (y > 23.0)
    is_leg = (z < 16.0) & ~is_tail
    # boynuz bolgesi + boynuz parametresi
    horn_t = np.full(len(P), -1.0)
    for nm, b, d, L, r, bend in horn_list():
        pc = [np.array(tuple(q)) for q in horn_curve(b, d, L, bend)]
        for i in range(len(pc) - 1):
            a_ = pc[i]; b2 = pc[i + 1]; ab = b2 - a_
            t = np.clip(((P - a_) @ ab) / max(ab @ ab, 1e-9), 0, 1)
            dd = np.linalg.norm(P - (a_ + t[:, None] * ab), axis=1)
            tt = (i + t) / (len(pc) - 1)
            rr = r * (1.05 - 0.9 * tt) + 0.45
            hit = (dd < rr) & (tt > 0.02)
            horn_t = np.where(hit, np.maximum(horn_t, tt), horn_t)
    is_horn = horn_t > 0.08
    # goz cevresi koordinatlari
    face_keep = np.zeros(len(P), dtype=bool)
    red = np.zeros(len(P), dtype=bool); eline = np.zeros(len(P), dtype=bool); sock = np.zeros(len(P), dtype=bool)
    for s, (c, n_, ax, up, sx) in eyes.items():
        d = P - np.array(tuple(c))
        u = d @ np.array(tuple(ax)); v = d @ np.array(tuple(up))
        h = np.abs(d @ np.array(tuple(n_)))
        face_keep |= (np.hypot(u / 4.6, v / 3.2) < 1.0) & (h < 2.6)
        Un = u / (EYE_W * 1.04); e = np.hypot(Un, v / (EYE_H * 1.15))
        near = h < 1.6
        # kirmizi isaret: gozun altinda kalin, dis kosede kuyruk (Storm c_036: goz cevresi kirmizi cerceve)
        red |= near & (e > 0.99) & (e < 1.20 + 0.12 * np.clip(Un, 0, 1)) & (v < -0.05 * EYE_H)
        red |= near & (Un > 0.92) & (Un < 1.55) & (np.abs(v + 0.25 * EYE_H - (Un - 0.92) * 0.4 * EYE_H) < 0.13)
        # ust: kalin koyu kas cizgisi (ofke) - goz ustunde ice (one) inen
        bl = v - EYE_H * (1.32 + 0.30 * np.clip(Un, -1, 1))
        eline |= near & (np.abs(bl) < 0.15) & (np.abs(Un) < 1.25) & False      # kas cizgisi yok (2026-12-22)
        sock |= (e < 1.9) & near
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
    mdc = np.full(len(P), 1e9)
    for dep in (0.5, 1.0, 1.6, 2.2, 2.8):
        MPc = np.array([tuple(p + _inward(nr) * dep) for p, nr in mp])
        dd_, _ = dist_poly(P, MPc)
        mdc = np.minimum(mdc, dd_)
    mouth_in = is_head & (mdc < 0.36) & (md > 0.05)
    cc, cr, cq = _cav_spec()
    Mi = np.array(cq.inverted().to_matrix())
    Lc = (P - np.array(tuple(cc))) @ Mi.T
    mouth_in |= is_head & (((Lc[:, 0] / (cr[0] + 0.2)) ** 2 + (Lc[:, 1] / (cr[1] + 0.2)) ** 2 + (Lc[:, 2] / (cr[2] + 0.2)) ** 2) < 1.0)
    mline = is_head & (md < 0.16) & ~mouth_in
    # --- temel renk + toon golge (sivri disli golge siniri, Kokuo.png gogus / bogur)
    col = np.array(C_WHITE)[None, :].repeat(len(P), 0)
    jag = 0.14 * np.sin(y * 0.9 + 0.6 * np.sin(z * 0.7)) + 0.08 * np.sin(y * 2.3 + x * 0.4)
    sh = (Nn[:, 2] < -0.30 + jag) & ~is_horn
    col = np.where(sh[:, None], np.array(C_SHADE), col)
    sh2 = (Nn[:, 2] < -0.78 + 0.5 * jag) & ~is_head
    col = np.where(sh2[:, None], np.array(C_SHADE) * 0.6 + np.array(C_SHADE2) * 0.4, col)
    aov = ao.reshape(-1)[pt.idx]
    crev = (aov < 0.30) & ~is_horn
    col = np.where(crev[:, None], col * 0.6 + np.array(C_SHADE) * 0.4, col)
    # bacak ici golge + alt bacakta hafif kir (yer tozu)
    leg_in = is_leg & (Nn[:, 0] * np.sign(x) < -0.45 + jag)
    col = np.where(leg_in[:, None], np.array(C_SHADE), col)
    dirt = is_leg & (z < 7.5) & (vnoise(P, 0.9, 11) > 0.58 + 0.03 * z)
    col = np.where(dirt[:, None], col * 0.78 + np.array(C_DIRT) * 0.22, col)
    # yuz: kafa ustu temiz beyaz, gaga alti golge
    # --- tuy cizgileri: kuyruk boyunca ince, sirtta acik mavi zikzak (Kokuo.png)
    cand = np.nonzero(is_tail & (Nn[:, 2] > -0.6))[0]
    rng = np.random.default_rng(5); rng.shuffle(cand)
    seeds = []
    for ci in cand[:60000]:
        p = P[ci]
        ok = True
        for q in seeds[-300:]:
            if np.sum((P[q] - p) ** 2) < 2.6 * 2.6:
                ok = False; break
        if ok:
            seeds.append(ci)
    for ci in seeds:
        flow = Vector(ttan[ci])
        L = rnd.uniform(3.0, 6.0); W = rnd.uniform(0.10, 0.16)
        bend = rnd.uniform(-0.15, 0.15)
        pts = [(L * bend * math.sin(j / 8 * math.pi), -L / 2 + L * j / 8) for j in range(9)]
        pt.stamp(tuple(P[ci]), tuple(Nn[ci]), tuple(flow), [(pts, W)], [], depth=1.4, taper=0.8, field="dark", val=1.0)
    print("KK tail strokes", len(seeds))
    zz = []
    cand = np.nonzero(~is_tail & ~is_head & ~is_leg & (Nn[:, 2] > 0.35) & (z > 25))[0]
    rng.shuffle(cand)
    for ci in cand[:40000]:
        p = P[ci]
        if all(np.sum((P[q] - p) ** 2) > 5.5 * 5.5 for q in zz[-200:]):
            zz.append(ci)
        if len(zz) >= 26:
            break
    zz = []      # mavi zikzak yok (2026-12-22 oyuncu: "no blue marks")
    for ci in zz:
        L = rnd.uniform(2.4, 3.8); W = rnd.uniform(0.16, 0.24)
        sg = rnd.choice((-1, 1))
        zig = [(0.0, -L / 2), (0.35 * L * sg, -L / 4), (-0.12 * L * sg, -L / 12), (0.30 * L * sg, L / 6), (0.0, L / 2)]
        pt.stamp(tuple(P[ci]), tuple(Nn[ci]), (0, -1, 0.2), [(zig, W)], [], depth=1.6, taper=0.5, field="mark", val=1.0)
    print("KK back zigzags", len(zz))
    # --- anime cizgi: kas hatlari (ince gri)
    lines = np.zeros(len(P))

    def stroke(c0, view, flow, L, W, bend=0.1, seed=0, val=1.0):
        hit = bvh_pre.ray_cast(c0 + view * 10, -view, 25)
        if hit[0] is None:
            return
        pts = [(L * bend * math.sin(j / 10 * math.pi), -L / 2 + L * j / 10) for j in range(11)]
        before = pt.mark.copy()
        pt.mark[:] = 0
        pt.stamp(tuple(hit[0]), tuple(hit[1]), tuple(flow), [(pts, W)], [], depth=1.2, taper=0.75)
        lines[:] = np.maximum(lines, pt.mark)
        pt.mark[:] = before
    for sx in (1, -1):
        stroke(V(6.5 * sx, 13.6, 22.5), V(sx, 0.2, 0), V(0, 0.5, 1), 6.0, 0.10, bend=0.18)        # omuz kasi
        stroke(V(6.0 * sx, 10.6, 18.6), V(sx, 0, 0), V(0, -0.2, 1), 3.4, 0.09, bend=-0.2)         # dirsek
        for k in range(3):
            stroke(V(6.6 * sx, 6.0 - 3.0 * k, 21.0 + 0.4 * k), V(sx, 0, -0.2), V(0, 0.25, 1), 4.0, 0.08, bend=0.15)   # kaburga
        stroke(V(6.6 * sx, -12.0, 22.0), V(sx, 0, 0), V(0, 0.6, 1), 7.0, 0.10, bend=-0.16)       # but kasi
        stroke(V(5.8 * sx, -9.2, 16.6), V(sx, 0.3, 0), V(0, 0.4, 1), 3.0, 0.08, bend=0.2)        # diz (stifle)
        stroke(V(4.4 * sx, 17.2, 23.0), V(sx * 0.3, 1, 0), V(0, 0, 1), 5.0, 0.09, bend=0.12)     # gogus
        stroke(V(4.2 * sx, 16.0, 31.6), V(sx, 0.2, 0.1), V(0, 0.55, 1), 6.5, 0.09, bend=-0.1)    # boyun kasi
    # burun delikleri (gaga ustu, ucta iki kucuk virgul)
    for sx in (1, -1):
        c, d, U = head_frame(hc.L * 0.90)
        p0 = c + U * 1.6 + V(0.55 * sx, 0, 0)
        hit = bvh_pre.ray_cast(p0 + U * 6, -U, 12)
        if hit[0] is not None:
            pts = [(0.12 * sx * math.sin(j / 6 * math.pi), -0.35 + 0.7 * j / 6) for j in range(7)]
            before = pt.mark.copy(); pt.mark[:] = 0
            pt.stamp(tuple(hit[0]), tuple(hit[1]), tuple(d), [(pts, 0.11)], [], depth=0.8, taper=0.6)
            lines[:] = np.maximum(lines, pt.mark * 1.5); pt.mark[:] = before
    # --- ten rengi uclar + benekler (boynuz, toynak, kuyruk)
    spk = vnoise(P, 2.3, 21)
    hoof = is_leg & (z < 2.35 + 0.12 * np.sin(x * 3 + y * 2))
    hoof_sp = is_leg & (z >= 2.35) & (z < 4.4) & (spk > 0.80 - 0.04 * (4.4 - z))
    tail_tan = is_tail & (tk > 0.86 + 0.02 * np.sin(P[:, 0] * 2 + P[:, 2]))
    tail_sp = is_tail & (tk > 0.72) & (tk <= 0.86) & (spk > 0.86 - 0.9 * (tk - 0.72))
    horn_tan = is_horn & (horn_t > 0.60 + 0.04 * np.sin(z * 3.0 + x))
    horn_sp = is_horn & (horn_t > 0.38) & (horn_t <= 0.60) & (spk > 0.86 - 1.0 * (horn_t - 0.38))
    tan = hoof | tail_tan | horn_tan
    tan_sp = hoof_sp | tail_sp | horn_sp
    col = np.where(tan[:, None], np.where((Nn[:, 2] < -0.1)[:, None], np.array(C_TAN_D), np.array(C_TAN)), col)
    col = np.where(tan_sp[:, None], np.array(C_TAN) * 0.85 + np.array(C_TAN_D) * 0.15, col)
    # hafif kir: boynuz kokleri + karin alti benekleri
    col *= (0.985 + 0.02 * vnoise(P, 2.2, 5))[:, None]
    # desenler
    m = np.clip(pt.mark, 0, 1)[:, None]
    col = col * (1 - m) + np.array(C_SCRATCH) * m
    dk = np.clip(pt.dark, 0, 1)[:, None] * 0.65
    col = col * (1 - dk) + np.array(C_SHADE2) * dk
    ln = np.clip(lines, 0, 1)[:, None] * 0.85
    col = col * (1 - ln) + np.array(C_LINE) * ln
    # goz cevresi
    col = np.where((sock & ~red & ~eline)[:, None], col * 0.93 + np.array(C_SHADE) * 0.07, col)
    col = np.where(red[:, None], np.array(C_RED), col)
    col = np.where(eline[:, None], np.array(C_INK) * 0.6 + np.array(C_LINE) * 0.4, col)
    # agiz
    col = np.where(mline[:, None], np.array(C_INK) * 0.7 + np.array(C_LINE) * 0.3, col)
    col = np.where(mouth_in[:, None], np.array(C_MOUTH), col)
    col = np.where((mouth_in & (md < 0.6))[:, None], np.array(C_MOUTH_D), col)
    img = np.zeros((TEX * TEX, 4), dtype=np.float32); img[:, 3] = 1
    img[:, :3] = np.array(C_WHITE)
    img[pt.idx, :3] = np.clip(col, 0, 1)
    p = os.path.join(TMP, "tex", "kokuo_body.png")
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


# ====================================================================== yuz parcalari: goz, disler, agiz ici
def eye_shape(u, v):
    """u -1 ic/on (gaga yonu) .. +1 dis/arka, v -1 alt .. +1 ust -> goz duzleminde (X, Y) m.
    Ofkeli badem: ust kapak one (ice) dogru alcalir, dis kose yukari; alt kapak hafif."""
    import numpy as np
    u = np.asarray(u, dtype=float); v = np.asarray(v, dtype=float)
    env = np.maximum(0.0, 1 - u * u) ** 0.55
    top = EYE_H * env * (0.80 + 0.20 * (u + 1) / 2)          # 2026-12-22: yuvarlak, iri goz (Kokuo.png), ofkeli badem degil
    bot = EYE_H * 0.85 * env
    droop = -EYE_H * 0.18 * np.maximum(0.0, -u) ** 1.8
    lift = EYE_H * 0.10 * np.maximum(0.0, u) ** 2.0
    Y = np.where(v >= 0, v * top, v * bot) + droop + lift
    return u * EYE_W, Y


EYE_LID_TOP = 0.72
EYE_LID_BOT = -0.70
EYE_OPEN_U = 0.84


def tex_eyes():
    """beyaz goz aki, kucuk acik camgobegi iris + koyu kenar, kucuk bebek; kalin koyu ust kapak (ice inen), alt ve dis kose kirmizi cerceve"""
    import numpy as np
    W_, H_ = 512, 256
    yy, xx = np.meshgrid((np.arange(H_) + 0.5) / H_, (np.arange(W_) + 0.5) / W_, indexing='ij')
    img = np.ones((H_, W_, 4), dtype=np.float32)
    uu = np.clip((xx - 0.5) / 0.48, -1, 1); vv = np.clip((yy - 0.5) / 0.48, -1, 1)
    X, Y = eye_shape(uu, vv)
    open_ = (np.abs(uu) < EYE_OPEN_U) & (vv < EYE_LID_TOP) & (vv > EYE_LID_BOT)
    lid_cut = vv > EYE_LID_TOP - 0.10 * np.clip(-uu, 0, 1) - 0.04 * np.clip(uu, 0, 1)
    open_ &= ~lid_cut
    c = np.ones((H_, W_, 3)) * np.array((0.97, 0.97, 0.98))
    ix, iy, ir = -0.06 * EYE_W, -0.10 * EYE_H, 0.50 * EYE_H
    d = np.hypot(X - ix, Y - iy)
    c = np.where((d < ir)[..., None], np.array((0.50, 0.78, 0.80)), c)
    c = np.where(((d < ir) & (d > ir * 0.80))[..., None], np.array((0.18, 0.40, 0.46)), c)
    c = np.where((d < ir * 0.36)[..., None], np.array((0.05, 0.08, 0.10)), c)
    hl = np.hypot(X - (ix + 0.32 * ir), Y - (iy + 0.34 * ir)) < 0.15 * EYE_H
    c = np.where((hl & open_)[..., None], np.array((1, 1, 1)), c)
    # ust kapak golgesi
    sh = open_ & (vv > EYE_LID_TOP - 0.22 - 0.10 * np.clip(-uu, 0, 1))
    c = np.where(sh[..., None], c * 0.72, c)
    # kapali bolge: ust = koyu kapak, alt + dis kose = kirmizi
    lower = (vv <= 0.0) | (uu > EYE_OPEN_U)
    c = np.where((~open_ & lower)[..., None], np.array(C_RED), c)
    c = np.where((~open_ & ~lower)[..., None], np.array(C_INK), c)
    # acik alan ile kirmizi arasinda ince koyu cizgi
    edge = (~open_) & lower & (vv > EYE_LID_BOT - 0.10) & (np.abs(uu) < EYE_OPEN_U + 0.06)
    c = np.where(edge[..., None], np.array(C_INK), c)
    img[..., :3] = c
    p = os.path.join(TMP, "tex", "kokuo_eyes.png"); S.save_png(p, img)
    return p


def tex_teeth():
    import numpy as np
    T_ = 64
    v, u = np.meshgrid((np.arange(T_) + 0.5) / T_, (np.arange(T_) + 0.5) / T_, indexing='ij')
    col = np.ones((T_, T_, 3)) * np.array((0.97, 0.97, 0.95))
    col = np.where((v < 0.28)[..., None], np.array((0.80, 0.80, 0.84)), col)
    col = np.where(((u > 0.30) & (u < 0.48) & (v > 0.3))[..., None], np.array((0.86, 0.87, 0.92)), col)
    img = np.ones((T_, T_, 4), dtype=np.float32); img[..., :3] = col
    p = os.path.join(TMP, "tex", "kokuo_teeth.png"); S.save_png(p, img)
    return p


def tex_mouth():
    import numpy as np
    T_ = 64
    v, u = np.meshgrid((np.arange(T_) + 0.5) / T_, (np.arange(T_) + 0.5) / T_, indexing='ij')
    col = np.where((u < 0.5)[..., None], np.array(C_MOUTH), np.array(C_TONGUE))
    col = np.where(((u < 0.5) & (v > 0.75))[..., None], np.array(C_MOUTH_D), col)
    col = np.where(((u >= 0.5) & (np.abs(u - 0.75) < 0.02))[..., None], np.array((0.62, 0.30, 0.36)), col)
    img = np.ones((T_, T_, 4), dtype=np.float32); img[..., :3] = col
    p = os.path.join(TMP, "tex", "kokuo_mouth.png"); S.save_png(p, img)
    return p


def cone_into(bm, uvl, root, tip_dir, ln, wd, flat=None, ring=6, n=3):
    """sivri ucgen dis (yassi istege bagli). UV v kokten uca"""
    d = tip_dir.normalized()
    ref = flat if flat is not None else (V(0, 0, 1) if abs(d.z) < 0.9 else V(1, 0, 0))
    a = d.cross(ref).normalized(); b = d.cross(a)
    rings = []
    for i in range(n):
        t = i / n
        c = root + d * ln * t
        r = wd * (1 - t) ** 0.9
        rings.append([bm.verts.new(c + (a * math.cos(2 * math.pi * j / ring) + b * 0.45 * math.sin(2 * math.pi * j / ring)) * r) for j in range(ring)])
    tipv = bm.verts.new(root + d * ln)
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
                p = (hit[0] + hit[1].normalized() * 0.10) if hit[0] is not None else p0
                vt = bm.verts.new(p); prm[vt] = (u, v)
                row.append(vt)
            grid.append(row)
        flip = ax.cross(up).dot(n_) < 0
        for j in range(nv):
            for i in range(nu):
                q = (grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i])
                f = bm.faces.new(tuple(reversed(q)) if flip else q)
                f.smooth = True
                for lp in f.loops:
                    uu, vv_ = prm[lp.vert]
                    lp[uvl].uv = (0.5 + uu * 0.48, 0.5 + vv_ * 0.48)
    me = bpy.data.meshes.new("Kokuo_eyes"); bm.to_mesh(me); bm.free()
    eo = bpy.data.objects.new("Kokuo_eyes", me); gcol.objects.link(eo)
    me.materials.append(mat_img("M_kokuo_eyes", tex_eyes(), emit=0.8))
    out.append((eo, "head"))
    # --- disler: gaga boyunca sik ucgen dis sirasi (ust bas, alt cene)
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap")
    ranges = []; n0 = 0
    mpt = mouth_path(bvh, 47)
    M = len(mpt)
    for i, (p, nr) in enumerate(mpt):
        u = -1 + 2 * i / (M - 1); a = abs(u)
        if a > 0.95:
            continue
        s_ = HC().L * (1.0 - MOUTH_BACK * a)
        _, d, U = head_frame(s_)
        inw = _inward(nr)
        big = 1.0 + 0.25 * math.sin(i * 2.1) ** 2
        ln = (0.62 + 0.30 * (1 - a)) * big
        wd = 0.26 * big
        root = p + inw * 0.85 + U * 0.30
        k = cone_into(bm, uvl, root, (-U + inw * 0.12).normalized(), ln * 0.8, wd, flat=inw)
        ranges.append((n0, n0 + k, "head")); n0 += k
        if i % 2 == 0:
            root = p + inw * 0.9 - U * 0.30
            k = cone_into(bm, uvl, root, (U + inw * 0.10).normalized(), ln * 0.7, wd * 0.9, flat=inw)
            ranges.append((n0, n0 + k, "jaw")); n0 += k
    me = bpy.data.meshes.new("Kokuo_teeth"); bm.to_mesh(me); bm.free()
    fo = bpy.data.objects.new("Kokuo_teeth", me); gcol.objects.link(fo)
    for p_ in me.polygons:
        p_.use_smooth = True
    me.materials.append(mat_img("M_kokuo_teeth", tex_teeth(), emit=0.3))
    out.append((fo, ranges))
    # --- agiz ici: ust damak (bas) + alt taban (cene) + dil; yarigin sol-sag cizgileri arasinda
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap")
    ranges = []
    half = (M - 1) // 2
    for sgn, bn in ((1, "head"), (-1, "jaw")):
        k0 = len(bm.verts)
        rows = []
        for r_ in range(1, half + 1):
            iL = half - r_; iR = half + r_
            pL, nL = mpt[iL]; pR, nR = mpt[iR]
            a = r_ / half
            _, d, U = head_frame(HC().L * (1.0 - MOUTH_BACK * a))
            L_ = pL + _inward(nL) * 0.9; R_ = pR + _inward(nR) * 0.9
            row = []
            for j in range(9):
                t = j / 8
                q = L_.lerp(R_, t) + U * sgn * (0.22 + 0.55 * math.sin(math.pi * t) * min(1.0, a * 3))
                row.append(bm.verts.new(q))
            rows.append(row)
        for r_ in range(len(rows) - 1):
            for j in range(8):
                qd = (rows[r_][j], rows[r_][j + 1], rows[r_ + 1][j + 1], rows[r_ + 1][j])
                f = bm.faces.new(qd if sgn < 0 else tuple(reversed(qd)))
                for lp in f.loops:
                    lp[uvl].uv = (0.25, 0.85 if (j == 0 or j == 7) else 0.4)
        ranges.append((k0, len(bm.verts), bn))
    k0 = len(bm.verts)
    c, d, U = head_frame(HC().L * 0.66)
    pitch = math.atan2(d.z, d.y)
    tm = G.ellipsoid("_tg", c - U * 0.95, (1.2, 3.8, 0.35), seg=20, rot=Quaternion(V(1, 0, 0), pitch))
    tbm = bmesh.new(); tbm.from_mesh(tm.data)
    vmap = {v: bm.verts.new(v.co) for v in tbm.verts}
    for f in tbm.faces:
        nf = bm.faces.new([vmap[v] for v in f.verts])
        for lp in nf.loops:
            lp[uvl].uv = (0.6 + 0.3 * ((lp.vert.co.x + 2) / 4), 0.5)
    tbm.free(); bpy.data.objects.remove(tm)
    ranges.append((k0, len(bm.verts), "jaw"))
    me = bpy.data.meshes.new("Kokuo_mouth"); bm.to_mesh(me); bm.free()
    mo = bpy.data.objects.new("Kokuo_mouth", me); gcol.objects.link(mo)
    me.materials.append(mat_img("M_kokuo_mouth", tex_mouth()))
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
                for dep in (-1.0, -0.5, 0.0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0):
                    pts.append(pp + _inward(nn) * dep)
        pts.append(mp[-1][0])
        kd = KDTree(len(pts))
        for i, q in enumerate(pts):
            kd.insert(q, i)
        kd.balance()
        _KD[key] = kd
    return _KD[key]


def mouth_region(p):
    hc = HC()
    if p.y < 25.5:
        return False, 0.0, None
    s, dist = hc.proj(p)
    k = s / hc.L
    rx, rz = head_r(k)
    if k < 0.33 or dist > rx + 1.4:
        return False, 0.0, None
    c, d, U = head_frame(s)
    if (p - c).dot(U) > 1.6:
        return False, 0.0, None
    return True, k, U


def jaw_frac(p, mp):
    ok, k, U = mouth_region(p)
    if not ok:
        return 0.0
    kd = _slot_kd(mp)
    q, _, _ = kd.find(p)
    t = min(1.0, max(0.0, ((q - p).dot(U) + 0.05) / 0.2))
    back = min(1.0, max(0.0, (k - 0.33) / 0.07))
    return t * back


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
        if hw > 0 and mouth_region(p)[0]:
            j = jaw_frac(p, mp)
            acc["jaw"] = hw * j; acc["head"] = hw * (1 - j)
        top = sorted(acc.items(), key=lambda x: -x[1])[:4]
        s_ = sum(w for _, w in top)
        for b, w in top:
            if w / s_ > 0.01:
                vg[b].add([v.index], w / s_, 'REPLACE')
    md = body.modifiers.new("Armature", 'ARMATURE'); md.object = arm
    body.parent = arm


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
REST = {}
TAIL_IDX = {"a": -2, "b": -1, "c": 0, "d": 1, "e": 2}


def pose_from(rig, o, t_sec):
    """o: parametre sozlugu -> (R, Tr, S). Dort toynak dunya hedefli IK (verilmezse dinlenme yerinde = kaymaz)."""
    R, Tr, Sc = {}, {}, {}
    g = lambda k, d=0.0: o.get(k, d)
    R["hips"] = qz(g("yaw")) @ qx(g("pitch")) @ qy(g("roll"))
    bend, side, tw = g("bend"), g("side"), g("twist")
    R["spine_01"] = qx(bend * 0.3) @ qz(side * 0.3) @ qy(tw * 0.3)
    R["spine_02"] = qx(bend * 0.35 + g("breathe") * 0.3) @ qz(side * 0.35) @ qy(tw * 0.35)
    R["chest"] = qx(bend * 0.35 + g("breathe") * 0.5 + g("chest_p")) @ qz(side * 0.35) @ qy(tw * 0.35 + g("chest_roll"))
    nk = g("neck"); hd = g("head")
    R["neck_01"] = qx(nk * 0.5) @ qz(g("neck_yaw") * 0.5)
    R["neck_02"] = qx(nk * 0.5) @ qz(g("neck_yaw") * 0.5) @ qy(g("neck_roll"))
    R["head"] = qx(hd) @ qz(g("head_yaw")) @ qy(g("head_roll"))
    R["jaw"] = qx(-g("jaw", 0.0))
    Tr["hips"] = V(g("hx"), g("hy"), g("hz"))
    cs = 1.0 + g("swell")
    Sc["chest"] = V(cs, cs, cs)
    if abs(cs - 1.0) > 1e-6:        # gogus sisme yalniz gogus kemiginde: boyun ve on bacaklar olcegi miras almasin (toynak yere girmesin)
        for b in ("neck_01", "scapula.R", "scapula.L"):
            Sc[b] = V(1 / cs, 1 / cs, 1 / cs)
    # kuyruklar: yelpaze acisi + dalga (ikincil hareket sonra benzetimle)
    for t, idx in TAIL_IDX.items():
        ty = g("tail_yaw") + idx * g("tail_spread") * 0.5
        tp = g("tail_pitch") + g("tp_" + t) + abs(idx) * g("tail_fan_up")
        tw_, tf = g("tail_wave", 4.0), g("tail_freq", 0.25)
        ph0 = (idx + 2) * 1.3
        for k in range(N_TAIL):
            ph = 2 * math.pi * (tf * t_sec) - k * 0.5 + ph0
            R["tail_%s_%02d" % (t, k + 1)] = qz(ty / N_TAIL * (1.6 if k < 4 else 0.6) + tw_ * math.sin(ph) * (0.35 + k / N_TAIL)) @ \
                qx(-tp / N_TAIL * (1.6 if k < 5 else 0.6) - g("tail_curl") * (k / N_TAIL) + 0.5 * tw_ * math.cos(ph * 0.7) * (k / N_TAIL))
    fol = g("follow")
    hip_off = V(g("hx"), g("hy"), g("hz") if g("follow_neg") > 0.5 else max(0.0, g("hz"))) * fol
    for s, sx in (("R", 1), ("L", -1)):
        R["scapula." + s] = qx(g("scap_" + s))
        if g("fik_" + s, 1.0) > 0.5:
            tgt = REST["wrist." + s] + V(g("fx_" + s), g("fy_" + s), g("fz_" + s)) + hip_off
            rig.ik2(R, Tr, "upper_arm." + s, "forearm." + s, tgt, V(sx * 0.1, -1, 0.05))
            rig.orient(R, Tr, "hand." + s, qz(sx * g("fyaw_" + s)) @ qx(g("fp_" + s)))
        else:
            R["upper_arm." + s] = qx(g("ua_" + s)) @ qz(sx * g("uaz_" + s)) @ qy(sx * g("uay_" + s))
            R["forearm." + s] = qx(g("fa_" + s))
            R["hand." + s] = qx(g("fp_" + s))
        R["toe_f." + s] = qx(g("ftoe_" + s))
    for s, sx in (("R", 1), ("L", -1)):
        if g("bik_" + s, 1.0) > 0.5:
            tgt = REST["hockp." + s] + V(g("bx_" + s), g("by_" + s), g("bz_" + s)) + hip_off
            rig.ik2(R, Tr, "thigh." + s, "shin." + s, tgt, V(sx * 0.05, 1, -0.1))
            rig.orient(R, Tr, "hock." + s, qz(sx * g("byaw_" + s)) @ qx(g("bp_" + s)))
        else:
            R["thigh." + s] = qx(g("th_" + s)) @ qy(sx * g("thy_" + s))
            R["shin." + s] = qx(g("sh_" + s))
            R["hock." + s] = qx(g("bp_" + s))
        R["foot." + s] = qx(g("fpitch_" + s))
        R["toe." + s] = qx(g("toe_" + s))
    return R, Tr, Sc


def chains():
    return [(["tail_%s_%02d" % (t, k + 1) for k in range(N_TAIL)], 0.15, 0.86) for t in TAIL_IDX]


def sim_and_key(rig, frames, loop):
    """ikincil hareket: kuyruk zincirleri yayli verlet. Donguler 3 tur isinir."""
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
    """her kare her ayak: bilek (fetlock) ve toynak ucu dunya yuksekligi - dinlenme yuksekligi (m)"""
    out = {k: [] for k, _, _ in FEET}
    for R, Tr, Sc in frames:
        M = rig.fk(R, Tr)
        for k, b, tb in FEET:
            ball = M[b] @ V(0, rig.len[b], 0)
            tip = M[tb] @ V(0, rig.len[tb], 0)
            out[k].append((round(ball.z - REST["ball_z." + b], 3), round(tip.z - REST["tip_z." + tb], 3)))
    return out


def run_spec(rig, arm, name, n, fn, loop=False, release=None, notes=""):
    act = G.new_action(arm, name, n - 1 if loop else n)
    frames = []
    for f in (range(n) if loop else range(n + 1)):
        frames.append(pose_from(rig, fn(f), f / FPS))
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
        return {"breathe": 1.2 * amp * b, "hz": -0.2 * amp * (0.5 + 0.5 * b), "head": -0.8 * amp * b, "swell": 0.01 * amp * (0.5 + 0.5 * b)}
    return fn


def make_actions(arm, bdef):
    rig = S.Rig(arm, bdef)
    for s in ("R", "L"):
        REST["wrist." + s] = rig.head["hand." + s].copy()
        REST["hockp." + s] = rig.head["hock." + s].copy()
    for k, b, tb in FEET:
        REST["ball_z." + b] = (rig.head[b] + rig.dir0[b] * rig.len[b]).z
        REST["tip_z." + tb] = (rig.head[tb] + rig.dir0[tb] * rig.len[tb]).z
    return define_actions(rig, arm)


# ====================================================================== aksiyon yardimcilari
FEET_LOG = {}


def front(s, x, y, z, p=0.0):
    return {"fx_" + s: x, "fy_" + s: y, "fz_" + s: z, "fp_" + s: p}


def hind(s, x, y, z, p=0.0):
    return {"bx_" + s: x, "by_" + s: y, "bz_" + s: z, "bp_" + s: p}


def clearance(rig, fr, s, pt_, curl=0.0):
    """salinimda toynak egilince bilek / toynak ucu yerin altina inmesin: gereken ek yukseklik"""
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


def gait(rig, arm, rep, name, n, a_half, stance, offs, lift_f, lift_h, extra, fp_sw=-95.0, bp_sw=-40.0):
    """yerinde yuruyus: basan toynak sabit hizla geri kayar (kok oyunda ileri = yerde sabit). Kayma + toynak yuksekligi olcumu"""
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
                zz = (lift_f if fr else lift_h) * math.sin(math.pi * k) ** 0.8
                if fr:
                    pt_ = fp_sw * math.sin(math.pi * min(1, k * 1.5)) if k < 0.66 else 6 * math.sin(math.pi * (k - 0.66) / 0.34)
                else:
                    pt_ = bp_sw * math.sin(math.pi * min(1, k * 1.5)) if k < 0.66 else 10 * math.sin(math.pi * (k - 0.66) / 0.34)
                curl = (30 if fr else 22) * math.sin(math.pi * min(1, k * 1.5)) if k < 0.66 else 0.0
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
    """yerinde donus: kok donusunu oyun verir (45 derece / 1.8 sn dogrusal) - basan toynaklar dunyada sabit"""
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
             "tail_wave": 6, "tail_freq": 0.6, "tail_yaw": -18 * sgn * math.sin(math.pi * t)}
        o["hz"] = -1.2 * math.sin(math.pi * t) ** 0.5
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
                loc = l0.lerp(rest, e) + V(0, 0, 2.6 * math.sin(math.pi * k))
                yaw_ = (pl - PSI * a) * (1 - e)
                if fr:
                    o["fp_" + s] = -60 * math.sin(math.pi * k)
                else:
                    o["bp_" + s] = -25 * math.sin(math.pi * k)
            d = loc - rest
            sx = 1 if s == "R" else -1
            if fr:
                o["fx_" + s] = d.x; o["fy_" + s] = d.y; o["fz_" + s] = d.z; o["fyaw_" + s] = math.degrees(yaw_) * sx
            else:
                o["bx_" + s] = d.x; o["by_" + s] = d.y; o["bz_" + s] = d.z; o["byaw_" + s] = math.degrees(yaw_) * sx
        return o
    frames, fh = run_spec(rig, arm, name, n, fn, notes="yerinde donus: kok donusunu oyun verir (45 derece / 1.8 sn dogrusal); basan toynaklar dunyada sabit")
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


def KS(rig, arm, name, n, keys, release=None, notes="", breath=0.5, loop=False):
    fn = merge(breath_fn(n, breath), K(keys))
    run_spec(rig, arm, name, n, fn, loop=loop, release=release, notes=notes)


def define_actions(rig, arm):
    from kokuo_actions import ACTIONS
    rep = {}
    ACTIONS(sys.modules[__name__], rig, arm, rep)
    with open(os.path.join(OUT_GLB, "kokuo_feet.json"), "w", encoding="utf8") as fh_:
        json.dump({"note": "her kare [bilek (fetlock), toynak ucu] yerden yukseklik farki (m, dinlenmeye gore); basan ayakta 0 olmali",
                   "actions": FEET_LOG}, fh_)
    rep["ik_clamps"] = rig.clamps
    return rep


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
    hcol = bpy.data.collections.new("kk_high"); sc.collection.children.link(hcol)
    gcol = bpy.data.collections.new("kokuo"); sc.collection.children.link(gcol)
    bdef = rig_def()
    parts = build_high(bdef, hcol)
    print("KK parts", len(parts))
    import numpy as np
    gb = os.path.join(TMP, 'geo.blend'); gz = os.path.join(TMP, 'geo_maps.npz')
    if os.environ.get('KK_REUSE') and os.path.exists(gb) and os.path.exists(gz):
        bpy.ops.wm.open_mainfile(filepath=gb)
        sc = bpy.context.scene; sc.render.fps = FPS
        hcol = bpy.data.collections["kk_high"]; gcol = bpy.data.collections["kokuo"]
        for o in list(hcol.objects):
            if o.name != '_precut':
                bpy.data.objects.remove(o)
        parts = build_high(bdef, hcol)
        body = bpy.data.objects["Kokuo_body"]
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
    body.data.materials.clear(); body.data.materials.append(mat_img("M_kokuo_body", tex, emit=0.3))
    arm = G.build_armature(bdef, gcol)
    arm.name = "Kokuo_rig"; arm.data.name = "Kokuo_rig"
    face = build_face_parts(gcol, bvh_pre, mp, eyes, bdef)
    skin_body(body, arm, parts, bdef, mp)
    for o, spec in face:
        skin_rigid(o, arm, spec)
    for o in list(hcol.objects):
        bpy.data.objects.remove(o)
    bpy.data.collections.remove(hcol)
    if os.environ.get('KK_STOP') == 'model':
        bpy.ops.wm.save_as_mainfile(filepath=BLEND)
        return
    rep = make_actions(arm, bdef)
    export(gcol)
    bpy.ops.wm.save_as_mainfile(filepath=BLEND)
    tris = {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in gcol.objects if o.type == 'MESH'}
    bone = {b[0]: b for b in bdef}
    zh = max(v.co.z for v in body.data.vertices if abs(v.co.x) < 1.5 and v.co.y > 22.5 and v.co.y < 33)
    zhorn = max(v.co.z for v in body.data.vertices)
    zw = max(v.co.z for v in body.data.vertices if abs(v.co.y - 9.0) < 1.5 and abs(v.co.x) < 2)
    info = {"height_head_top_m": round(zh, 2), "horn_tip_m": round(zhorn, 2), "withers_m": round(zw, 2),
            "head_top_bone_m": round(bone["head_top"][1].z, 2),
            "length_nose_to_rump_m": round(max(v.co.y for v in body.data.vertices if v.co.z > 20) - min(v.co.y for v in body.data.vertices if v.co.z > 18 and abs(v.co.x) < 6 and v.co.y > -21), 1),
            "axes": "Blender Z up / +Y front / +X right -> glTF +Y up / -Z front", "tris": tris,
            "total_tris": sum(tris.values()),
            "tail_len_m": {t: round(Curve(p).L, 2) for t, p in TAILS},
            "eyes": "iki goz ayni: acik camgobegi iris, kirmizi cerceve + goz alti kirmizi isaret",
            "actions": ACT_INFO, "anim_report": rep,
            "attach": {"mouth": "mouth", "rider_head_top": "head_top", "jaw": "jaw", "horn_tip_R": "horn.R (kuyruk ucu)", "horn_tip_L": "horn.L (kuyruk ucu)",
                       "horn_front_R": "horn_f.R", "horn_front_L": "horn_f.L",
                       "hoof_front_R": "toe_f.R", "hoof_front_L": "toe_f.L", "hoof_hind_R": "toe.R", "hoof_hind_L": "toe.L",
                       "tail_tips": ["tail_%s_%02d" % (t, N_TAIL) for t in TAIL_IDX], "chest": "chest", "hips": "hips"},
            "bones": [b[0] for b in bdef]}
    with open(os.path.join(OUT_GLB, "kokuo_info.json"), "w", encoding="utf8") as fh:
        json.dump(info, fh, indent=1, ensure_ascii=False)
    print("KK_OK", GLB, tris, "total", sum(tris.values()))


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
        ramp.color_ramp.elements[0].position = 0.0; ramp.color_ramp.elements[0].color = (0.74, 0.77, 0.86, 1)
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
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs[0].default_value = (0.05, 0.055, 0.08, 1)
    nt.links.new(em.outputs[0], nt.nodes["Material Output"].inputs[0])
    for o in bpy.data.objects:
        if o.type != 'MESH' or o.name.startswith("_") or o.name in ("Kokuo_mouth", "Kokuo_eyes"):
            continue
        th = 0.09 if o.name == "Kokuo_body" else 0.03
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
SIDE_CAM = ("walk", "run", "leap", "turn_l", "turn_r", "hit", "rear", "summon", "death", "sk_horn_ram", "sk_gokaku_totsugeki", "sk_fungokyaku",
            "sk_tsunoori", "charge", "kneel", "stomp")


def render(only=None):
    try:
        _inf = json.load(open(os.path.join(OUT_GLB, "kokuo_info.json"), encoding="utf8"))
        for _k, _v in _inf.get("actions", {}).items():
            if _v.get("release_frame") is not None:
                ACT_RELEASE[_k] = int(_v["release_frame"])
    except Exception as _e:
        print("no info", _e)
    bpy.ops.wm.open_mainfile(filepath=BLEND)
    os.makedirs(REN, exist_ok=True)
    arm = bpy.data.objects["Kokuo_rig"]
    if arm.animation_data:
        for t in arm.animation_data.nla_tracks:
            t.mute = True
    toonify()
    sc, co = G.render_setup()
    S.matte_ground()
    sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0.42, 0.50, 0.58, 1)
    sc.render.resolution_x, sc.render.resolution_y = (480, 360) if os.environ.get('KK_LOWRES') else (960, 720)
    sc.eevee.taa_render_samples = 8
    P = lambda n: os.path.join(REN, n + ".png")
    shoot = G.shoot
    has = lambda a: a in bpy.data.actions
    if only in (None, "views"):
        set_action(arm, "idle" if has("idle") else None, 0)
        shoot(sc, co, P("front"), (0, 175, 34), (0, 0, 28), 35)
        shoot(sc, co, P("side"), (175, -4, 30), (0, -6, 28), 35)
        shoot(sc, co, P("back"), (60, -190, 60), (0, -16, 30), 35)
        shoot(sc, co, P("q34"), (-115, 125, 45), (0, -4, 28), 35)
        shoot(sc, co, P("q34_low"), (-60, 95, 10), (0, 4, 30), 30)
        shoot(sc, co, P("top"), (0, -10, 230), (0, -10, 20), 35)
        hc = bone_w(arm, "head") + V(0, 6, 0)
        shoot(sc, co, P("head_front"), tuple(hc + V(0, 40, -4)), tuple(hc), 50)
        shoot(sc, co, P("head_34"), tuple(hc + V(-28, 28, 4)), tuple(hc), 50)
        shoot(sc, co, P("head_side"), tuple(hc + V(38, 4, 1)), tuple(hc + V(0, 2, 0)), 50)
        if has("roar"):
            set_action(arm, "roar", ACT_RELEASE.get("roar", 20))
            hc = bone_w(arm, "head") + V(0, 6, -2)
            shoot(sc, co, P("mouth_open_close"), tuple(hc + V(-26, 30, 2)), tuple(hc), 50)
            shoot(sc, co, P("mouth_open_full"), (-90, 115, 34), (0, 0, 30), 35)
        if has("idle_aggro"):
            set_action(arm, "idle_aggro", 0)
            shoot(sc, co, P("aggro_front"), (-36, 135, 26), (0, 4, 26), 35)
            shoot(sc, co, P("aggro_side"), (175, 0, 28), (0, -4, 26), 35)
        set_action(arm, None, 0)
        shoot(sc, co, P("rest_front"), (0, 175, 34), (0, 0, 28), 35)
    if only in (None, "views", "face"):
        set_action(arm, None, 0)
        hc = bone_w(arm, "head") + V(0, 7.0, 0.5)
        ec = V(EYE_C[0], EYE_C[1], EYE_C[2])
        shoot(sc, co, P("face_front"), tuple(hc + V(0, 34, -6)), tuple(hc), 50)
        shoot(sc, co, P("face_34"), tuple(hc + V(-24, 26, 4)), tuple(hc), 50)
        shoot(sc, co, P("face_side"), tuple(hc + V(-36, 2, 1)), tuple(hc), 50)
        shoot(sc, co, P("eye_close"), tuple(ec + V(10, 3, 1.5)), tuple(ec), 50)
        pb = arm.pose.bones["jaw"]
        pb.rotation_quaternion = Quaternion(V(1, 0, 0), -math.radians(30))
        bpy.context.view_layer.update()
        shoot(sc, co, P("face_34_open"), tuple(hc + V(-24, 26, 4)), tuple(hc), 50)
        shoot(sc, co, P("face_side_open"), tuple(hc + V(-36, 2, 1)), tuple(hc), 50)
        pb.rotation_quaternion = Quaternion()
        if has("walk"):
            set_action(arm, "walk", 0)
            pc = bone_w(arm, "toe_f.R")
            shoot(sc, co, P("hoof_front"), tuple(pc + V(16, 18, 6)), tuple(pc + V(0, 0, 2)), 50)
    if only in (None, "anims") or (only and only.startswith("a:")):
        names = only[2:].split(",") if (only and only.startswith("a:")) else None
        for name, act in sorted(bpy.data.actions.items()):
            if names and name not in names:
                continue
            n = int(act.frame_range[1])
            fr = sorted(set([0, n // 5, 2 * n // 5, 3 * n // 5, 4 * n // 5, n]))
            ri = ACT_RELEASE.get(name)
            if ri is not None and ri not in fr:
                fr = sorted(fr[:-2] + [ri, n]) if len(fr) > 5 else sorted(fr + [ri])
            for f in fr:
                set_action(arm, name, f)
                if name in SIDE_CAM:
                    shoot(sc, co, P("a_%s_%03d" % (name, f)), (175, 6, 32), (0, -6, 26), 35)
                else:
                    shoot(sc, co, P("a_%s_%03d" % (name, f)), (-115, 130, 46), (0, 0, 28), 35)
    print("KK_RENDER_OK")


def ACT_INFO_NAMES():
    try:
        return set(json.load(open(os.path.join(OUT_GLB, "kokuo_info.json"), encoding="utf8"))["actions"].keys())
    except Exception:
        return set()


# ====================================================================== sayfalar (PIL)
def compose():
    from PIL import Image, ImageDraw
    os.makedirs(SHOTS, exist_ok=True)
    info = json.load(open(os.path.join(OUT_GLB, "kokuo_info.json"), encoding="utf8")) if os.path.exists(os.path.join(OUT_GLB, "kokuo_info.json")) else {"actions": {}}

    def fit(p, w, h):
        im = Image.open(p).convert("RGB"); im.thumbnail((w, h))
        bg = Image.new("RGB", (w, h), (30, 30, 30)); bg.paste(im, ((w - im.width) // 2, (h - im.height) // 2))
        return bg

    def save(sh, name):
        out = os.path.join(SHOTS, name + ".png")
        sh.save(out); print("SHEET", out)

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
    SR = lambda n: os.path.join(REFS, "storm", n)
    CR = lambda n: os.path.join(REFS, "crops", n)
    os.makedirs(os.path.join(REFS, "crops"), exist_ok=True)
    # kaynak kirpintilari
    for src, box, dst in (("storm/c_036.png", (0.33, 0.18, 0.62, 0.66), "face_front_storm.png"),
                          ("Kokuo.png", (0.0, 0.18, 0.45, 0.82), "face_34_anime.png"),
                          ("Kokuōs_Tailed_Beast_Ball.png", (0.10, 0.0, 0.58, 0.85), "face_tbb.png"),
                          ("Tsunoori.png", (0.0, 0.10, 0.55, 0.80), "face_open_side.png"),
                          ("storm/c_060.png", (0.30, 0.34, 0.92, 0.80), "side_storm.png"),
                          ("storm/c_059.png", (0.48, 0.28, 0.78, 0.80), "front_storm.png"),
                          ("storm/a_040.png", (0.18, 0.05, 0.90, 0.85), "q34_storm.png"),
                          ("Biju_full_transformation.png", (0.0, 0.03, 0.30, 0.62), "full_anime.png")):
        try:
            im = Image.open(F(src)).convert("RGB"); W_, H_ = im.size
            im.crop((int(W_ * box[0]), int(H_ * box[1]), int(W_ * box[2]), int(H_ * box[3]))).save(CR(dst))
        except Exception as e:
            print("crop", src, e)
    sheet("kokuo_%s_karsilastirma_govde" % VER, [
        (CR("side_storm.png"), R("side"), "Storm 4 yan (c_060): uzun ince bacak, govde boyu ~ omuz yuksekligi", "yan (idle kare 0)"),
        (CR("front_storm.png"), R("front"), "Storm 4 on (c_059): iki uzun + iki kisa boynuz, ince bacak", "on"),
        (CR("q34_storm.png"), R("q34"), "Storm Rev. 3/4 (a_040): bas asagi-one, kuyruklar geriye yelpaze", "3/4"),
        (CR("full_anime.png"), R("q34_low"), "anime (Biju_full_transformation)", "3/4 alttan"),
        (F("Kokuo.png"), R("back"), "anime (Kokuo.png): sirtta tuy + zikzak, ten uclu kuyruklar", "arka 3/4"),
    ])
    sheet("kokuo_%s_yuz_sayfasi" % VER, [
        (CR("face_front_storm.png"), R("face_front"), "Storm 4 yakin (c_036): ofkeli goz, kirmizi cerceve", "onden, agiz kapali"),
        (CR("face_34_anime.png"), R("face_34"), "anime 3/4 (Kokuo.png): uzun yunus basi, agiz cizgisi goz altina", "3/4 agiz kapali"),
        (CR("face_tbb.png"), R("face_34_open"), "anime (Kokuos_Tailed_Beast_Ball): sik ucgen disler", "3/4 agiz acik (cene 30)"),
        (CR("face_open_side.png"), R("face_side_open"), "anime (Tsunoori): yan, agiz acik, dil", "yan agiz acik"),
        (CR("face_front_storm.png"), R("eye_close"), "goz: acik camgobegi iris, kirmizi cerceve", "goz yakin"),
    ], w=700, h=520)
    grid("kokuo_%s_acilar" % VER, [(R(n), n) for n in ("front", "side", "back", "q34", "q34_low", "top", "rest_front", "aggro_front", "aggro_side",
                                                       "head_front", "head_34", "head_side", "mouth_open_close", "mouth_open_full", "hoof_front")])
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
        if files:
            grid("kokuo_aksiyon_%02d" % (i // 4 + 1), files, cols=6, w=360, h=270)


if __name__ == "__main__":
    if not HAVE_BPY:
        compose()
    else:
        argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["build"]
        if argv[0] == "build":
            build()
        elif argv[0] == "render":
            render(argv[1] if len(argv) > 1 else None)
