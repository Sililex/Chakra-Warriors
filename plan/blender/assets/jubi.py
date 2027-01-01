"""Jubi (On Kuyruk, ilk bicim) - v3: SIFIRDAN (2026-12-26; kullanici: "bastan yap, ustune yapinca gicik olmus").
Kaynak: anime (Shippuden 327-329 bolum kareleri _tmp/vs/ttf: on bakis 1:39, ust bakis 1:26, 3/4 3:06, isik altinda 0:19;
refs/jubi_forms Juubi_revived, Ten-Tails_emerges, Jubi_vs_Kurama_Gyuki) + Juubi_NXB (animenin 3B yorumu). Ortak tasarim:
- boyunsuz tek govde: arka kutle yere oturur, on govde kalkik; YUZ govdenin on-ustu (dik yumurta). Tepede KUCUK tek goz
  (Rinne Sharingan), iki yaninda yukari-disa kalkan koyu kanat isareti; altinda gozden asagi uzanan DIK OVAL agiz, iki sira uzun,
  ice kivrik fildisi dis (NXB). Agzin altinda yere degen iki yuvarlak gogus lobu (NXB). Cene dikeni YOK (kullanici).
- iki uzun kasli kol: omuz yuksek, dirsek yana, on kol asagi; buyuk pence yerde (4 parmak + bas parmak, uzun tirnak).
- basin arkasinda sirttan yukselen DIKEN KULESI: cekirdege yaslanan, yukari bakan ust uste dar yaprak-dikenler (kozalak / alev),
  dibinde disa acilan kalin boynuz-dikenler (NXB); arkasinda sirt boyunca azalan diken sirasi.
- ON kuyruk arka kutlenin ustunden yelpaze gibi yukselir: genis yaprak bicimi (dipte sap, ortada genis, ucu sivri ve disa kivrik),
  ust uste binen V (ok ucu) tabakali (NXB), tabaka kenarlari kuyruk kenarinda testere disi (revived).
- ten soluk gri-bej (bolum karelerinden olculdu 6B6658..837B6A), ince uzun dallanan koyu cizgiler, seyrek benek kumeleri.
GOVDE METABALL ile yontulur: parcalar heykel gibi yumusak kaynasir (eski surumde parca birlesimi topak / dikis yapiyordu).
Calistir:  blender -b --python plan/blender/assets/jubi.py -- build      (model + aksiyon + glb + .blend)
           blender -b --python plan/blender/assets/jubi.py -- render     (.blend'den goruntuler)
Eksenler: Blender Z yukari, on +Y, sag +X -> glTF/Godot +Y yukari, on -Z. 1 birim = 1 m.
"""
import math, os, sys, random, json

ROOT_DIR = r"D:\Naruto 3D Game"
TMP = os.environ.get("JB_TMP", os.path.join(ROOT_DIR, "_tmp", "jubi_yeni"))
OUT_GLB = os.environ.get("JB_OUT", os.path.join(ROOT_DIR, "_tmp", "jubi_yeni", "glb"))
SHOTS = os.path.join(ROOT_DIR, "Ekran görüntüleri", "2026-12-17", "jubi")
REFS = os.path.join(ROOT_DIR, "refs", "bijuu", "jubi")
REN = os.path.join(TMP, "render")
BLEND = os.path.join(OUT_GLB, "jubi.blend")
GLB = os.path.join(OUT_GLB, "jubi.glb")
TEX = 2048
FPS = 30
VER = os.environ.get("JB_VER", "v3")


def _hx(h):
    return tuple(int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4))


# renkler (sRGB): anime bolum kareleri + NXB
C_SKIN = _hx("7A7464")
C_SKIN_D = _hx("615B4F")
C_SKIN_L = _hx("8D8675")
C_TAIL = _hx("7E7868")
C_LINE = _hx("2B2822")
C_BONE = (0.86, 0.82, 0.70)            # dis (NXB fildisi)
C_BONE_D = (0.50, 0.45, 0.37)
C_MOUTH = (0.10, 0.025, 0.03)

# ---- yuz olculeri (NXB on bakis oranlari: yuz eni ~13.7, agiz eni ~%55, agiz boyu ~ yuz eni, goz kucuk)
HEAD_C = (0.0, 22.5, 18.0)
HEAD_R = (7.5, 6.5, 7.5)
EYE_Z = 22.6
EYE_W = 2.3                         # bolme (koyu badem levha) yari eni
EYE_H = 0.95
IRIS_R = 0.84                       # gozbebegi (Rinne Sharingan) yaricapi: eski boy
EYE_UV = 5.2
MOUTH_W = 7.0                       # agiz yari eni
MOUTH_Z0 = 14.6                     # agzin en genis yeri
MOUTH_HT = 3.2                      # ust kenar (goze dogru hafif sivri yumurta)
MOUTH_HB = 5.4                      # alt kenar (yuvarlak)
MOUTH_LIFT = 0.0
JAW_GAIN = 1.0
N_TAIL = 12
TAILS = "abcdefghij"
FAN = [-88.0, -70.5, -53.0, -35.5, -18.0, 18.0, 35.5, 53.0, 70.5, 88.0]      # kuyruk yelpaze acilari (arkadan bakis, derece; + = sag)
BUD_AX = [(0.0, 11.0, 22.0), (0.0, 10.0, 30.0), (0.0, 8.0, 38.0), (0.0, 5.0, 46.0), (0.0, 2.5, 52.0), (0.0, 0.5, 57.5)]   # diken kulesi ekseni
BUD_R = [7.0, 8.8, 7.6, 5.0, 2.4, 0.4]

try:
    import bpy, bmesh
    from mathutils import Vector, Matrix, Quaternion
    from mathutils.bvhtree import BVHTree
    HAVE_BPY = True
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import gedo_mazo as G
    import son_goku as SG          # yalniz tesisat: bake, boyama yardimcilari, Rig, egri
except ImportError:
    HAVE_BPY = False


def V(*a):
    return Vector(a)


def _u(x):
    import numpy as _np
    return _np.clip(_np.abs(x) / MOUTH_W, 0, 1)


def mouth_top(x):
    """agzin ust kenari: goze dogru hafif sivrilen yumurta"""
    import numpy as _np
    u = _u(x)
    return MOUTH_Z0 + MOUTH_HT * _np.clip(1 - u * u, 0, 1) ** 0.9


def mouth_bot(x):
    """agzin alt kenari: yuvarlak"""
    import numpy as _np
    u = _u(x)
    return MOUTH_Z0 - MOUTH_HB * _np.clip(1 - u * u, 0, 1) ** 0.62


def mouth_zc(x):
    return float((mouth_top(x) + mouth_bot(x)) * 0.5)


def mouth_hz(x):
    """x'teki yari aciklik"""
    return max(0.45, float((mouth_top(x) - mouth_bot(x)) * 0.5))


def eye_lids(u):
    """goz: u (-EYE_W .. +EYE_W) -> (alt kapak v, ust kapak v). Badem-yuvarlak, ust kapak hafif agir (ofke, ortada duz)."""
    t = max(-1.0, min(1.0, u / EYE_W))
    k = max(0.0, 1 - t * t)
    up = EYE_H * k ** 0.85                 # revived / emerges: ust kenar kemerli, iki uc sivri (mercek)
    lo = -EYE_H * 0.92 * k ** 0.95
    return lo, up


# ====================================================================== kuyruk orta cizgileri (v3: kendi tasarim, anime yelpaze)
# Juubi_revived (on bakis): kuyruklar basin arkasindan alev / yaprak gibi neredeyse DIK yukselir, ortadakiler dik, distakiler
# 60 dereceye kadar yana yatik, uclari disa kivrik. NXB: genis, kivrik boynuz-yaprak; kok arka kutlenin ust-arkasinda yay uzerinde.
def tail_ctrl(i):
    """revived + kullanici cizimi: kuyruklar arkadan cikar, yelpaze aci phi yonunde (yandan yukariya) uzanir, yukseldikce
    dikelir (alev), ucu yeniden disa kivrilir. Boy ~85."""
    phi = math.radians(FAN[i])
    sp = math.sin(phi)
    rr = random.Random(100 + i)
    lay = (i % 2) * 2.6

    def f(a):
        return V(math.sin(a), -0.10, math.cos(a)).normalized()
    root = V(7.0 * sp, -12.0 + 1.5 * abs(sp) - lay, 11.0 + 2.5 * math.cos(phi))
    d0 = V(0.3 * sp, -1.0, 0.35).normalized()
    p1 = root + d0 * 7.0
    p2 = p1 + f(phi * 0.95) * 18.0 * rr.uniform(0.94, 1.06)
    p3 = p2 + f(phi * 0.58) * 22.0 * rr.uniform(0.94, 1.06)
    p4 = p3 + f(phi * 0.30) * 23.0 * rr.uniform(0.94, 1.06)
    p5 = p4 + f(phi * 0.48 + math.copysign(0.14, sp)) * 13.0 * rr.uniform(0.9, 1.1)
    return [root - d0 * 3.0, root, p1, p2, p3, p4, p5]


class Curve:
    def __init__(self, ctrl):
        self.P = G.catmull(ctrl, 16)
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
    """alev-yaprak: dipte 2.6, %30'da en genis (6.0), uca dogru sivri"""
    k = max(0.0, min(1.0, k))
    if k < 0.30:
        t = k / 0.30
        return 2.8 + 4.4 * (t * t * (3 - 2 * t))
    t = (k - 0.30) / 0.70
    return 7.2 * max(0.0, 1 - t ** 1.3) ** 0.75 + 0.08


TAIL_FLAT = 0.45             # kesit: yassi yaprak (kalinlik / en)
TAIL_TWIST = 0.12
PLATE_K = 1.0 / 4.5         # tabaka araligi (kuyruk boyu kesri)
PLATE_V = 0.15              # V (ok ucu) derinligi: tabaka siniri ortada uca, kenarda koke dogru


def plate_h(a, k):
    """tabaka icindeki yer: 0 = tabakanin bir oncekinin serbest kenari altindan ciktigi yer, 1 = kendi serbest kenari"""
    return ((k - PLATE_V * (1 - abs(math.cos(a)))) / PLATE_K) % 1.0


def tail_side(Tg):
    """kuyruk kesitinin genis ekseni: teget ve on-arka eksenine dik (yelpaze duzleminde)"""
    s = Tg.cross(V(0, 1, 0))
    if s.length < 1e-3:
        s = V(1, 0, 0)
    return s.normalized()


# ====================================================================== iskelet (dinlenme, on +Y, sag +X)
# NXB on bakis: omuz yuzun yaninda yuksek, ust kol yana neredeyse yatay, dirsek disarida, on kol dik asagi, pence one-disa yerde
SH = (12.5, 15.5, 21.0)
EL = (20.5, 18.5, 17.0)
WR = (26.5, 25.0, 3.0)
KN = (29.0, 28.0, 1.0)
# ARKA BACAK YOK (kanon ilk bicim): oyunun kemik sozlesmesi icin thigh/shin/foot arka kutlenin ICINDE agirliksiz isaret
HIP_J = (8.0, -6.0, 6.0)
KNEE = (11.0, -9.0, 4.0)
ANK = (11.0, -11.0, 1.5)
TOE = (11.0, -9.0, 0.5)


def hand_frame(sx):
    wr = V(WR[0] * sx, WR[1], WR[2]); kn = V(KN[0] * sx, KN[1], KN[2])
    fwd = (kn - wr); fwd.z = 0; fwd.normalize()
    side = V(fwd.y, -fwd.x, 0) * sx          # disa
    return wr, kn, fwd, side


def finger_pts(sx, i):
    """parmak i (0..3, icten disa): taban, orta eklem, uc"""
    wr, kn, fwd, side = hand_frame(sx)
    ox = (-2.0, -0.68, 0.68, 2.0)[i]
    spl = math.radians((-18, -6, 6, 18)[i])
    d = (fwd * math.cos(spl) + side * math.sin(spl)).normalized()
    ln = (0.92, 1.0, 1.0, 0.86)[i]
    base = kn + side * ox + V(0, 0, 0.3)
    j1 = base + d * 3.4 * ln + V(0, 0, -0.5)
    j2 = j1 + d * 3.0 * ln + V(0, 0, -0.4)
    return base, j1, j2, d


def rig_def():
    B = [("root", V(0, 0, 0), V(0, 4, 0), None),
         ("hips", V(0, -14, 7), V(0, -5, 9.5), "root"),
         ("spine_01", V(0, -5, 9.5), V(0, 3, 11.5), "hips"),
         ("spine_02", V(0, 3, 11.5), V(0, 9, 13.5), "spine_01"),
         ("chest", V(0, 9, 13.5), V(0, 15, 16), "spine_02"),
         ("neck_01", V(0, 15, 16), V(0, 20, 18), "chest"),
         ("head", V(0, 21, 18), V(0, 21, 30), "neck_01"),
         ("jaw", V(0, 22, MOUTH_Z0 - 2.5), V(0, 33, MOUTH_Z0 - 6.5), "head"),
         ("mouth", V(0, 30.0, MOUTH_Z0), V(0, 35.0, MOUTH_Z0), "head"),           # agiz cikisi: bijudama / kukreme
         ("head_top", V(0, 18, 31), V(0, 18, 33), "head"),
         ("belly", V(0, 6, 4), V(0, 12, 1.5), "spine_01")]
    for s, sx in (("R", 1), ("L", -1)):
        def X(v):
            return V(v[0] * sx, v[1], v[2])
        B += [("clavicle." + s, X((3, 13, 16)), X(SH), "chest"),
              ("upper_arm." + s, X(SH), X(EL), "clavicle." + s),
              ("forearm." + s, X(EL), X(WR), "upper_arm." + s),
              ("hand." + s, X(WR), X(KN), "forearm." + s)]
        for i in range(4):
            base, j1, j2, d = finger_pts(sx, i)
            B += [("finger%d_1.%s" % (i + 1, s), base, j1, "hand." + s),
                  ("finger%d_2.%s" % (i + 1, s), j1, j2, "finger%d_1.%s" % (i + 1, s))]
        wr, kn, fwd, side = hand_frame(sx)
        t0 = wr - side * 4.4 + fwd * 3.0 + V(0, 0, -1.6)
        t1 = t0 - side * 2.6 + fwd * 3.2 + V(0, 0, -1.6)
        t2 = t1 - side * 1.2 + fwd * 3.0 + V(0, 0, -1.4)
        B += [("thumb_1." + s, t0, t1, "hand." + s), ("thumb_2." + s, t1, t2, "thumb_1." + s)]
        B += [("thigh." + s, X(HIP_J), X(KNEE), "hips"),
              ("shin." + s, X(KNEE), X(ANK), "thigh." + s),
              ("foot." + s, X(ANK), X(TOE), "shin." + s)]
    for i, t in enumerate(TAILS):
        c = Curve(tail_ctrl(i))
        prev = "hips"
        for k in range(N_TAIL):
            nm = "tail_%s_%02d" % (t, k + 1)
            B.append((nm, c.at(c.L * k / N_TAIL), c.at(c.L * (k + 1) / N_TAIL), prev)); prev = nm
    return B


# ====================================================================== GOVDE: METABALL heykel
MBE = []                     # metaball ogeleri: (tur, merkez, yaricap, sertlik, boyut, donus, eksi)
MB_T = 0.6                   # yuzey esigi


def mb_single(s):
    """tek oge: yuzey yaricapi / oge yaricapi (alan = s*(1-d^2/r^2)^3)"""
    return math.sqrt(1 - (MB_T / s) ** (1 / 3))


def mb_chain(c_, s):
    """sik dizili top zinciri (aralik c_*r): yuzey yaricapi / oge yaricapi"""
    k = MB_T * c_ * 35.0 / (32.0 * s)
    return math.sqrt(1 - k ** (2 / 7))


def build_high(bdef, col):
    """v3: govde metaball ogeleriyle yontulur; her parcanin bir de kaba vekil kabugu olur (deri agirligi icin)."""
    bone = {b[0]: b for b in bdef}
    H = lambda n: bone[n][1]
    T = lambda n: bone[n][2]
    MBE.clear()
    parts = []

    def ell(name, c, R, bones, fall=3.0, rot=None, s=2.0):
        c = V(*c) if not isinstance(c, Vector) else c
        r = max(R) / mb_single(s)
        MBE.append(('ELLIPSOID', c.copy(), r, s, tuple(q / max(R) for q in R), rot, False))
        o = G.ellipsoid("hp_" + name, c, R, col=col, seg=28, rot=rot)
        parts.append((o, bones, fall))

    def chain(name, pts, rads, bones, fall=3.0, s=2.0, c_=0.3, proxy=True):
        pts = [V(*p) if not isinstance(p, Vector) else p.copy() for p in pts]
        P = G.catmull([p.copy() for p in pts], 12)
        cum = [0.0]
        for i in range(1, len(P)):
            cum.append(cum[-1] + (P[i] - P[i - 1]).length)
        L = cum[-1]
        n = len(pts)

        def rad_at(f):                                   # kontrol noktasi indeksine gore yaricap
            x = f * (n - 1); i = min(n - 2, int(x)); t = x - i
            return rads[i] * (1 - t) + rads[i + 1] * t
        fac = mb_chain(c_, s)
        sv = 0.0
        j = 0
        while True:
            while j < len(cum) - 2 and cum[j + 1] < sv:
                j += 1
            t = (sv - cum[j]) / max(1e-9, cum[j + 1] - cum[j])
            p = P[j].lerp(P[j + 1], min(1.0, t))
            R = rad_at((j + min(1.0, t)) / max(1, len(P) - 1))
            r = R / fac
            MBE.append(('BALL', p, r, s, (1, 1, 1), None, False))
            if sv >= L:
                break
            sv = min(L, sv + c_ * r)
        if proxy:
            o = G.tube("hp_" + name, pts, [(R, R) for R in rads], ref=V(0, 0, 1), ring=20, sub=3, col=col, cap0=0.6, cap1=0.6)
            parts.append((o, bones, fall))
    # ---- ana kutleler (yan / on / ust izdusumlerinden, NXB + revived)
    ell("rear", (0, -9.0, 7.5), (13.0, 12.0, 7.5), ["hips", "spine_01"], 4.0)                   # yere oturan arka kutle
    ell("mid", (0, 1.0, 9.5), (13.5, 10.5, 9.5), ["spine_01", "spine_02", "belly"], 4.0)
    ell("torso", (0, 11.0, 13.0), (14.0, 9.0, 13.0), ["spine_02", "chest"], 4.0)             # govde alti yerde
    ell("hump", (0, 6.0, 20.0), (10.0, 9.0, 6.0), ["spine_02", "chest"], 4.0)
    ell("head", HEAD_C, HEAD_R, ["head", "neck_01"], 3.0)                                        # genis, alcak yuz
    ell("muzzle", (0, 26.5, MOUTH_Z0), (MOUTH_W + 1.8, 4.8, MOUTH_HT + 2.4), ["head", "jaw"], 3.0)
    ell("jawm", (0, 25.5, 5.5), (MOUTH_W + 2.2, 5.6, 5.5), ["jaw"], 3.0)                       # yere oturan tek parca U cene
    ell("chest", (0, 17.5, 7.5), (10.5, 6.5, 7.5), ["chest", "belly"], 3.5)
    for s, sx in (("R", 1), ("L", -1)):
        ell("delt" + s, (13.0 * sx, 15.5, 21.5), (6.4, 6.6, 6.0), ["clavicle." + s, "upper_arm." + s], 3.0)
        ell("trap" + s, (8.0 * sx, 13.0, 25.0), (6.5, 7.0, 4.5), ["chest", "clavicle." + s], 4.0)
        ell("flank" + s, (11.0 * sx, -1.0, 7.5), (4.8, 10.0, 7.0), ["spine_01", "spine_02"], 4.0)
    chain("bud", [V(*q) for q in BUD_AX], BUD_R, ["chest", "spine_02"], 4.0)                    # sirttaki sogan
    # ---- kollar: ust kol, pazu / arka kol kasi, dirsek, on kol (dirsek altinda kalin), bilek ince
    for s, sx in (("R", 1), ("L", -1)):
        a, e = H("upper_arm." + s), T("upper_arm." + s)
        w = T("forearm." + s)
        d = (e - a).normalized()
        chain("uarm" + s, [a - d * 1.5, a.lerp(e, 0.5), e], [3.7, 3.4, 3.0], ["upper_arm." + s], 3.0)
        q = d.to_track_quat('X', 'Z')
        up = (V(0, 0, 1) - d * d.z).normalized()
        ell("bicep" + s, a.lerp(e, 0.52) - up * 0.9 + V(0, 0.8, 0), (3.6, 2.4, 2.3), ["upper_arm." + s], 3.0, rot=q)
        ell("tricep" + s, a.lerp(e, 0.45) + up * 1.0 - V(0, 0.6, 0), (4.0, 2.3, 2.2), ["upper_arm." + s], 3.0, rot=q)
        ell("elbow" + s, e + d * 0.3, (3.2, 3.2, 3.2), ["upper_arm." + s, "forearm." + s], 3.0)
        d2 = (w - e).normalized()
        chain("farm" + s, [e, e.lerp(w, 0.25), e.lerp(w, 0.65), w], [3.1, 3.4, 2.7, 2.2], ["forearm." + s], 3.0)
        ell("brach" + s, e.lerp(w, 0.22) + V(0, 0.6, 0), (4.0, 2.0, 2.0), ["forearm." + s], 3.0, rot=d2.to_track_quat('X', 'Z'))
        # pence: genis, basik avuc + parmaklar
        wr, kn, fwd, side = hand_frame(sx)
        zz = V(0, 0, 1); yy = zz.cross(fwd).normalized()
        hq = Matrix((fwd, yy, zz)).transposed().to_quaternion()
        ell("palm" + s, wr.lerp(kn, 0.55) + V(0, 0, 0.2), (3.6, 3.3, 1.5), ["hand." + s], 2.0, rot=hq)
        chain("wrist" + s, [w + d2 * -1.0, wr, wr.lerp(kn, 0.4)], [2.2, 2.0, 2.0], ["forearm." + s, "hand." + s], 2.0)
        for i in range(4):
            n1 = "finger%d_1.%s" % (i + 1, s); n2 = "finger%d_2.%s" % (i + 1, s)
            b0, m_, b_ = H(n1), T(n1), T(n2)
            r0 = 1.15 if i in (1, 2) else 1.05
            chain("f%d" % i + s, [b0 - (m_ - b0).normalized() * 1.2, b0, m_, b_], [r0 * 1.05, r0, r0 * 0.9, r0 * 0.7], [n1, n2], 1.0)
        a, m_, b_ = H("thumb_1." + s), T("thumb_1." + s), T("thumb_2." + s)
        chain("thumb" + s, [a + (a - m_).normalized() * 1.0, a, m_, b_], [1.5, 1.4, 1.2, 0.9], ["thumb_1." + s, "thumb_2." + s], 1.0)
    print("JB metaball ogeleri", len(MBE))
    return parts


# ====================================================================== govde: metaball -> voksel -> agiz / goz oyugu -> sadelestir -> UV
def mouth_cutter(bvh, col):
    pts, rads = [], []
    n = 19
    for i in range(n):
        x = -MOUTH_W + 0.15 + (2 * MOUTH_W - 0.3) * i / (n - 1)       # koselerde yarik birakmasin
        z = mouth_zc(x)
        hit = bvh.ray_cast(V(x, 90, z), V(0, -1, 0), 120)
        y = hit[0].y if hit[0] else 32.0
        pts.append(V(x, y - 3.5, z))
        rads.append((max(0.45, mouth_hz(x)) * 1.02, 9.5))      # derin ve on yuzde tam boy (alt dudak dislerin onune binmesin)
    return G.tube("cut_mouth", pts, rads, ref=V(0, 0, 1), ring=24, sub=3, col=col, cap0=0.9, cap1=0.9)


def eye_point(bvh):
    h = bvh.ray_cast(V(0, 90, EYE_Z), V(0, -1, 0), 120)
    return h[0], h[1].normalized()


def make_body(parts, hcol, gcol):
    mb = bpy.data.metaballs.new("jb_mb")
    mb.resolution = 0.26; mb.render_resolution = 0.26; mb.threshold = MB_T
    mo = bpy.data.objects.new("jb_mb", mb); hcol.objects.link(mo)
    for typ, c, r, s, sz, rot, neg in MBE:
        e = mb.elements.new(type=typ)
        e.co = c; e.radius = r; e.stiffness = s; e.use_negative = neg
        if typ == 'ELLIPSOID':
            e.size_x, e.size_y, e.size_z = sz
        if rot is not None:
            e.rotation = rot
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(mo.evaluated_get(dg))
    bpy.data.objects.remove(mo)
    uni = bpy.data.objects.new("jb_union", me); hcol.objects.link(uni)
    print('JB metaball verts', len(me.vertices))
    mr = uni.modifiers.new("rm", 'REMESH'); mr.mode = 'VOXEL'; mr.voxel_size = 0.26; mr.adaptivity = 0.0
    ms = uni.modifiers.new("sm", 'SMOOTH'); ms.factor = 0.5; ms.iterations = 2
    G.apply_mods(uni)
    print('JB remesh tris', len(uni.data.polygons))
    # arka kutlenin yere oturan tabani: yere degen koseler duz bir tabana (z 0.35) toplanir
    for v in uni.data.vertices:
        if v.co.z < 0.35:
            v.co.z = 0.35
    bvh_pre = BVHTree.FromObject(uni, bpy.context.evaluated_depsgraph_get())
    pc = bpy.data.objects.new('_precut', uni.data.copy()); hcol.objects.link(pc)
    cut = mouth_cutter(bvh_pre, hcol)
    bmc = bmesh.new(); bmc.from_mesh(cut.data)
    bmc.to_mesh(cut.data); bmc.free()
    mc = cut.modifiers.new('rm', 'REMESH'); mc.mode = 'VOXEL'; mc.voxel_size = 0.12
    G.apply_mods(cut)
    md = uni.modifiers.new("b", 'BOOLEAN'); md.object = cut; md.operation = 'DIFFERENCE'; md.solver = 'EXACT'
    G.apply_mods(uni)
    bpy.data.objects.remove(cut)
    # dudak: kesik kenarini yumusat (kesik keskin kalmasin, anime dudagi yuvarlak)
    bmn = bmesh.new(); bmn.from_mesh(uni.data)
    bmesh.ops.recalc_face_normals(bmn, faces=bmn.faces)
    rim = [v for v in bmn.verts if abs(v.co.x) < MOUTH_W + 1.2 and MOUTH_Z0 - MOUTH_HB - 1.2 < v.co.z < MOUTH_Z0 + MOUTH_HT + 1.2 and v.co.y > HEAD_C[1]
           and any(abs(f.normal.y) < 0.6 for f in v.link_faces) and any(f.normal.y > 0.6 for f in v.link_faces)]
    if rim:
        bmesh.ops.smooth_vert(bmn, verts=rim, factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    bmn.to_mesh(uni.data); bmn.free()
    nt = sum(len(p.vertices) - 2 for p in uni.data.polygons)
    print("JB union tris", nt)
    body = bpy.data.objects.new("Jubi_body", uni.data.copy()); gcol.objects.link(body)
    md = body.modifiers.new("dec", 'DECIMATE'); md.ratio = 60000.0 / nt; md.use_symmetry = True; md.symmetry_axis = 'X'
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
    bpy.ops.uv.smart_project(angle_limit=math.radians(45), island_margin=0.002)
    bpy.ops.object.mode_set(mode='OBJECT')
    print("JB body tris", len(body.data.polygons))
    return body, bvh_pre


# ====================================================================== govde dokusu (numpy): anime gibi temiz, az ama uzun cizgi
def paint_body(geo, bdef, bvh_pre):
    import numpy as np
    pos, nrm, ao = geo["pos"], geo["nrm"], geo["ao"]
    valid = pos[..., 0] > -9000
    pt = SG.Painter(pos, nrm, valid)
    P, Nn = pt.P, pt.N
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    xa = np.abs(x)
    rnd = random.Random(17)
    bone = {b[0]: b for b in bdef}
    hc = np.array(HEAD_C)
    # --- agiz oyugu ici (on yuzeyin gerisinde kalan) + dudaga yakin koyu kenar
    mouth = np.zeros(len(P), dtype=bool)
    mrim = np.zeros(len(P), dtype=bool)
    zc_ = (mouth_top(x) + mouth_bot(x)) * 0.5
    hz_ = np.maximum(0.45, (mouth_top(x) - mouth_bot(x)) * 0.5)
    win = (xa < MOUTH_W + 0.4) & (np.abs(z - zc_) < hz_ + 0.3) & (y > HEAD_C[1] - 8)
    for i in np.nonzero(win)[0]:
        h = bvh_pre.ray_cast(Vector((x[i], 90.0, z[i])), Vector((0, -1, 0)), 120)
        if h[0] is not None and y[i] < h[0].y - 0.55:
            mouth[i] = True
            if y[i] > h[0].y - 2.6:
                mrim[i] = True
    dl = np.abs(np.abs(z - zc_) - hz_ - 0.2)
    lip = ((dl < 0.24) & (xa < MOUTH_W - 0.05) & (y > HEAD_C[1] - 4) & ~mouth) * 1.0
    # --- yuz cizgileri (x-z on izdusumunde)
    ep, en = eye_point(bvh_pre)
    ep = np.array(ep)
    face = (y > HEAD_C[1] - 3.0) & (z > MOUTH_Z0 - 9) & (Nn[:, 1] > 0.45)
    fids = np.nonzero(face)[0]
    fx_, fz_ = x[fids], z[fids]

    def fstroke(pl, w, zone_ids, px, py, tap=0.5):
        dist, hw = SG.poly_dist(px, py, pl, lambda t: w * np.sin(np.pi * np.clip(t, 0, 1)) ** tap + 0.02)
        out = np.zeros(len(P))
        out[zone_ids] = np.clip((hw - dist) / 0.07 + 0.5, 0, 1)
        return out
    fl = np.zeros(len(P))
    ez, W_, H_ = EYE_Z, EYE_W, EYE_H
    mtop = float(mouth_top(0.0))
    for sx in (1, -1):
        # revived: ust kapaktan yukari-disa kalkan iki kalin kivrik boynuz izi, ucu incelir
        fl = np.maximum(fl, fstroke([(sx * W_ * 0.26, ez + H_ * 0.55), (sx * W_ * 0.50, ez + H_ + 0.30), (sx * W_ * 0.80, ez + H_ + 0.55),
                                     (sx * W_ * 0.98, ez + H_ + 1.25)], 0.26, fids, fx_, fz_, tap=0.30))
        # goz koselerinden yana uzayan ince cizgi (mercek bicimi)
        fl = np.maximum(fl, fstroke([(sx * (W_ - 0.2), ez + 0.0), (sx * (W_ + 0.5), ez + 0.05), (sx * (W_ + 1.0), ez + 0.0)], 0.12, fids, fx_, fz_))
        # alt kapaktan agza inen iki cizgi
        fl = np.maximum(fl, fstroke([(sx * W_ * 0.30, ez - H_ * 0.80), (sx * W_ * 0.40, ez - H_ - 1.1), (sx * W_ * 0.48, mtop + 0.5)],
                                    0.15, fids, fx_, fz_))
        # agiz yaninda agiz kenarina kosut iki kivrim
        for k_, off_ in enumerate((1.0, 1.9)):
            zs_ = np.linspace(MOUTH_Z0 - MOUTH_HB * (0.8 - 0.15 * k_), MOUTH_Z0 + MOUTH_HT * (0.6 - 0.1 * k_), 11)
            pl_ = []
            for zq in zs_:
                xs_ = np.linspace(0, MOUTH_W, 200)
                inside = (mouth_bot(xs_) <= zq) & (mouth_top(xs_) >= zq)
                xw = float(xs_[inside].max()) if inside.any() else 0.0
                pl_.append((sx * (xw + off_), float(zq)))
            fl = np.maximum(fl, fstroke(pl_, 0.12 - 0.02 * k_, fids, fx_, fz_))
    fl = np.maximum(fl, fstroke([(0.0, ez + H_ + 0.05), (0.06, ez + H_ + 1.6), (0.0, ez + H_ + 3.2)], 0.11, fids, fx_, fz_))
    lite = fstroke([(-W_ * 0.62, ez - H_ - 0.35), (0.0, ez - H_ - 0.75), (W_ * 0.62, ez - H_ - 0.35)], 0.16, fids, fx_, fz_, tap=0.6)   # revived: goz alti acik hilal
    # --- uzun, dallanan ince cizgiler (anime: kok / damar gibi, govdede asagi-disa, kolda kemik boyunca, basta gozden disa)
    limbs = []
    for s_ in ("R", "L"):
        for bn, r in (("upper_arm." + s_, 6.0), ("forearm." + s_, 5.0), ("hand." + s_, 4.0)):
            limbs.append((np.array(bone[bn][1]), np.array(bone[bn][2]), r))
    okpt = ~mouth & ~(lip > 0)

    def flow(p, n):
        dwn = None
        for a, b, r in limbs:
            ab = b - a; t = max(0.0, min(1.0, float((p - a) @ ab / (ab @ ab))))
            if np.linalg.norm(p - (a + ab * t)) < r:
                dwn = ab / np.linalg.norm(ab); break
        if dwn is None:
            dh = (p - hc) / np.array([HEAD_R[0] + 2, HEAD_R[1] + 2, HEAD_R[2] + 2])
            if np.sum(dh * dh) < 1.0 and p[1] > HEAD_C[1] - 6:
                dwn = p - ep; dwn = dwn / max(np.linalg.norm(dwn), 1e-6)
            else:
                dwn = np.array([0.6 * np.sign(p[0]) * min(1.0, abs(p[0]) / 9.0), -0.2, -1.0])
        d = dwn - n * (dwn @ n)
        nd = np.linalg.norm(d)
        if nd < 1e-4:
            return None
        return d / nd

    def snap(p):
        ids = pt.near(p, 2.0)
        if len(ids) == 0:
            return None
        k = ids[np.argmin(np.sum((P[ids] - p) ** 2, 1))]
        if np.sum((P[k] - p) ** 2) > 4.0:
            return None
        return k

    def trace(k0, length, wob, ph):
        pts = [P[k0].copy()]; nrm_ = [Nn[k0].copy()]
        k = k0; step = 0.7; tr = 0.0
        while tr < length:
            n = Nn[k]
            d = flow(P[k], n)
            if d is None:
                break
            side = np.cross(n, d)
            d = d + side * wob * math.sin(tr * 0.3 + ph)
            d = d / np.linalg.norm(d)
            k2 = snap(P[k] + d * step)
            if k2 is None or not okpt[k2]:
                break
            k = k2; tr += step
            pts.append(P[k].copy()); nrm_.append(Nn[k].copy())
        return pts, nrm_

    def band(pts, nrm_, W):
        if len(pts) < 4:
            return
        A = np.array(pts); Nb = np.array(nrm_)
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
        hw = W * np.clip(bt * 5.0, 0, 1) ** 0.5 * (1 - bt) ** 0.8 + 0.012
        face_ = np.sum(Nn[ids] * bn, 1) > 0.35
        acc = np.clip((hw - best) / 0.05 + 0.5, 0, 1) * face_ * okpt[ids]
        pt.mark[ids] = np.maximum(pt.mark[ids], acc)

    cand = np.nonzero(okpt & (z > 1.0))[0]
    rng = np.random.default_rng(7); rng.shuffle(cand)
    from mathutils.kdtree import KDTree
    kd = KDTree(4000); nk = 0; seeds = []
    for ci in cand[:160000]:
        p = P[ci]
        if nk:
            co, _, dist = kd.find(Vector(p))
            if dist < 7.0:
                continue
        kd.insert(Vector(p), nk); nk += 1; kd.balance()
        seeds.append(ci)
        if nk >= 3990:
            break
    print("JB cizgi", len(seeds))
    for ci in seeds:
        Lb = rnd.uniform(9.0, 22.0); W = rnd.uniform(0.06, 0.10)
        ph = rnd.uniform(0, 6.28); wob = rnd.uniform(0.1, 0.3)
        fw, fn = trace(ci, Lb, wob, ph)
        band(fw, fn, W)
        for _b in range(2):
            if rnd.random() < 0.6 and len(fw) > 8:
                m = rnd.randint(len(fw) // 4, 3 * len(fw) // 4)
                k0 = snap(fw[m])
                if k0 is not None:
                    fp, fnn = trace(k0, Lb * 0.4, wob + 0.7, ph + 1.5 + _b)
                    band(fp, fnn, W * 0.7)
    # --- seyrek kucuk koyu benek kumeleri (1:39 yuz yanlari, omuz)
    spk = np.zeros(len(P))
    cand2 = np.nonzero(okpt & (z > 8.0) & (Nn[:, 2] > -0.3))[0]
    srng = np.random.default_rng(29)
    for cc in srng.choice(cand2, 40, replace=False):
        ids_c = pt.near(P[cc], 2.2)
        if len(ids_c) < 5:
            continue
        for dc in srng.choice(ids_c, min(len(ids_c), int(srng.integers(3, 9))), replace=False):
            ids = pt.near(P[dc], 0.3)
            if len(ids) == 0:
                continue
            dd = np.linalg.norm(P[ids] - P[dc], axis=1); rr = srng.uniform(0.05, 0.10)
            spk[ids] = np.maximum(spk[ids], np.clip((rr - dd) / 0.03 + 0.5, 0, 1) * okpt[ids])
    # --- renk (sRGB, 2-3 ton boyali)
    nz = SG.vnoise(P, 0.07, 1) * 0.6 + SG.vnoise(P, 0.23, 2) * 0.4
    aov = ao.reshape(-1)[pt.idx]
    t_ao = np.clip((aov - 0.55) / 0.10, 0, 1)
    down = np.clip((-Nn[:, 2] - 0.40) / 0.15, 0, 1)
    sh = np.clip(t_ao * (1 - 0.7 * down), 0, 1)[:, None]
    col = np.array(C_SKIN) * (0.96 + 0.07 * nz)[:, None]
    col = col * sh + np.array(C_SKIN_D) * (1 - sh)
    top = np.clip((Nn[:, 2] - 0.5) / 0.2, 0, 1) * t_ao
    col = col * (1 - 0.45 * top[:, None]) + np.array(C_SKIN_L) * 0.45 * top[:, None]
    col = col * (1 - 0.8 * lite[:, None]) + np.array(C_SKIN_L) * 1.12 * 0.8 * lite[:, None]
    dirt = np.clip((2.5 - z) / 2.5, 0, 1) * (0.4 + 0.6 * SG.vnoise(P, 0.5, 4))
    col = col * (1 - 0.25 * dirt[:, None]) + np.array((0.30, 0.27, 0.23)) * 0.25 * dirt[:, None]
    m = np.clip(pt.mark, 0, 1)[:, None] * 0.9
    col = col * (1 - m) + np.array(C_LINE) * m
    lines = np.clip(np.maximum(np.maximum(fl, lip * 0.85), spk * 0.75), 0, 1)[:, None]
    col = col * (1 - lines) + np.array(C_LINE) * lines
    col = np.where(mouth[:, None], np.array(C_MOUTH), col)
    col = np.where(mrim[:, None], np.array(C_LINE) * 0.9, col)
    img = np.zeros((TEX * TEX, 4), dtype=np.float32); img[:, 3] = 1
    img[:, :3] = np.array(C_SKIN)
    img[pt.idx, :3] = np.clip(col, 0, 1)
    p = os.path.join(TMP, "tex", "jubi_body.png")
    SG.save_png(p, img.reshape(TEX, TEX, 4))
    return p


# ====================================================================== kuyruklar (UV dogrudan aci / k)
NR_T = 32


def tail_frame(c, s):
    """kuyruk kesit cercevesi: Wr = yaprak eni (yelpaze duzleminde), Nr = kalinlik"""
    Tg = c.tan(s)
    W1 = tail_side(Tg); N1 = Tg.cross(W1).normalized()
    tw = TAIL_TWIST * 2 * math.pi * (s / c.L)
    Wr = W1 * math.cos(tw) + N1 * math.sin(tw)
    Nr = N1 * math.cos(tw) - W1 * math.sin(tw)
    return Tg, Wr, Nr


def build_tails(gcol):
    """v3: her kuyruk genis YAPRAK: yassi kesit, dipte sap, ortada genis, ucu sivri; yuzeyi koke dogru acilan V (ok ucu)
    tabakalarla kapli: her tabakanin serbest kenari bir sonrakinin ustune biner (kesitte basamak), kuyruk kenarinda basamak
    daha derin = testere disi siluet (revived)."""
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("UVMap")
    info = []
    for ti, t in enumerate(TAILS):
        c = Curve(tail_ctrl(ti))
        L = c.L
        s0 = L * 0.02
        ns = int((L - s0) / 1.1) + 1
        svals = [s0 + (L - s0) * i / (ns - 1) for i in range(ns)]
        rings = []
        v0 = len(bm.verts)
        for s in svals:
            k = s / L
            ce = c.at(s)
            Tg, Wr, Nr = tail_frame(c, s)
            r0 = tail_radius(k)
            if s > L - 2.5:
                r0 *= math.sqrt(max(0.0, (L - s) / 2.5)) * 0.85 + 0.15
            ring = []
            for j in range(NR_T):
                a = 2 * math.pi * j / NR_T
                h = plate_h(a, k)
                ed = abs(math.cos(a)) ** 4
                lay = 1.0 + 0.012 * ed * h ** 1.6 * min(1.0, k / 0.08)
                ca, sa = math.cos(a), math.sin(a)
                ring.append(bm.verts.new(ce + (Wr * ca * lay + Nr * sa * TAIL_FLAT * (1.0 + 0.06 * h ** 1.6)) * r0))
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
        tip = bm.verts.new(c.at(L) + c.tan(L) * 0.6)
        for j in range(NR_T):
            f = bm.faces.new((rings[-1][j], rings[-1][(j + 1) % NR_T], tip))
            for lp in f.loops:
                lp[uvl].uv = (j / NR_T, 0.999)
        cv = bm.verts.new(c.at(s0) - c.tan(s0) * 1.5)
        for j in range(NR_T):
            f = bm.faces.new((rings[0][(j + 1) % NR_T], rings[0][j], cv))
            for lp in f.loops:
                lp[uvl].uv = (j / NR_T, 0.0)
        info.append((t, c, v0, len(bm.verts), svals, v0 + ns * NR_T, v0 + ns * NR_T + 1))
    bm.normal_update()
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = G.obj_from_bm("Jubi_tails", bm, (), gcol)
    for p in o.data.polygons:
        p.use_smooth = True
    o.data.materials.append(SG.mat_img("M_jubi_tail", paint_tail()))
    print("JB tails tris", sum(len(p.vertices) - 2 for p in o.data.polygons))
    return o, info


def paint_tail():
    """tabaka serbest kenarinda koyu ince hat, altinda (bir sonraki tabakanin cikisi) golge seridi, kenara dogru acik;
    genis yuzun ortasinda boyuna ince damar (NXB)."""
    import numpy as np
    T_ = 1024
    uu, vv = np.meshgrid((np.arange(T_) + 0.5) / T_, (np.arange(T_) + 0.5) / T_)
    a = uu * 2 * math.pi
    ca = np.abs(np.cos(a))
    h = ((vv - PLATE_V * (1 - ca)) / PLATE_K) % 1.0
    P3 = np.stack([np.cos(a) * 4, np.sin(a) * 4, vv * 60], -1).reshape(-1, 3)
    nz = SG.vnoise(P3, 0.18, 7).reshape(T_, T_)
    col = np.ones((T_, T_, 3)) * np.array(C_TAIL) * (0.96 + 0.07 * nz)[..., None]
    sh = np.clip(1 - h / 0.12, 0, 1) ** 1.4 * 0.35
    col = col * (1 - sh[..., None]) + np.array(C_SKIN_D) * sh[..., None]
    hi = np.clip((h - 0.70) / 0.28, 0, 1) * 0.35
    col = col * (1 - hi[..., None]) + np.array(C_SKIN_L) * hi[..., None]
    edge = (h > 0.985) | (h < 0.006)
    col = np.where(edge[..., None] & (vv > 0.03)[..., None], np.array(C_LINE), col)
    rib = (ca < 0.035) & (vv > 0.06) & (vv < 0.9)
    col = np.where(rib[..., None], col * 0.35 + np.array(C_LINE) * 0.65, col)
    img = np.ones((T_, T_, 4), dtype=np.float32); img[..., :3] = np.clip(col, 0, 1)
    p = os.path.join(TMP, "tex", "jubi_tail.png")
    SG.save_png(p, img)
    return p


# ====================================================================== diken / dis / tirnak parcalari (tek malzeme, atlas doku)
COLS = {"horn": (0.0, 0.3), "tooth": (0.3, 0.55), "claw": (0.55, 0.7), "spike": (0.7, 0.8), "thorn": (0.8, 1.0)}


def bone_tex():
    import numpy as np
    T_ = 512
    uu, vv = np.meshgrid((np.arange(T_) + 0.5) / T_, (np.arange(T_) + 0.5) / T_)
    fr = np.zeros_like(uu)
    for k, (a, b) in COLS.items():
        inn = (uu >= a) & (uu < b)
        fr = np.where(inn, (uu - a) / (b - a), fr)
    col = np.ones((T_, T_, 3)) * np.array(C_BONE)
    # diken (kule yapragi / sirt dikeni): ten rengi, yan kenarlari golgeli, ortada boyuna ince cizgi, uca dogru acik
    horn = (uu < 0.3) | (uu >= 0.7)
    side = np.abs(np.cos(fr * 2 * math.pi))
    hc = np.array(C_TAIL) * (1 - 0.25 * side[..., None]) + np.array(C_SKIN_D) * 0.25 * side[..., None]
    hc = hc * (1 - 0.35 * vv[..., None]) + np.array(C_SKIN_L) * 0.35 * vv[..., None]
    col = np.where(horn[..., None], hc, col)
    mid = horn & (np.abs(np.cos(fr * 2 * math.pi)) < 0.06) & (vv > 0.05) & (vv < 0.88)
    col = np.where(mid[..., None], np.array(C_LINE), col)
    # dis: NXB fildisi, kok koyu, uca dogru acik; kok dibinde koyu dis eti
    tooth = (uu >= 0.3) & (uu < 0.55)
    t_ = np.clip(vv, 0, 1)[..., None] ** 0.7
    tcol = np.array(C_BONE_D) * (1 - t_) + np.array(C_BONE) * t_
    tcol = tcol * (1 - 0.18 * side[..., None])
    col = np.where(tooth[..., None], tcol, col)
    col = np.where((tooth & (vv < 0.08))[..., None], np.array(C_MOUTH) * 1.5, col)
    # tirnak: koyu kemik, ucu daha koyu
    claw = (uu >= 0.55) & (uu < 0.7)
    ccol = np.array((0.55, 0.51, 0.44)) * (1 - vv[..., None]) + np.array((0.26, 0.23, 0.21)) * vv[..., None]
    col = np.where(claw[..., None], ccol, col)
    img = np.ones((T_, T_, 4), dtype=np.float32); img[..., :3] = np.clip(col, 0, 1)
    p = os.path.join(TMP, "tex", "jubi_bone.png")
    SG.save_png(p, img)
    return p


def tube_uv(bm, uvl, pts, rads, ref, col_key, ring=16, sub=3, cap1=True, cap0=True):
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


def surf(bvh, p, d, off=0.0):
    h = bvh.ray_cast(p + d * 30.0, -d, 60.0)
    if h[0] is None:
        return p, d
    return h[0] + h[1].normalized() * off, h[1].normalized()


def build_bone_parts(gcol, bvh_pre, bdef, tails_info):
    bone = {b[0]: b for b in bdef}
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap")
    spec = []
    sr = random.Random(41)
    # ---------------- DIKEN KULESI (revived: cekirdege yaslanan, yukari bakan ust uste dar yaprak-dikenler; NXB: dipte disa
    # acilan kalin boynuz-dikenler). Yapraklar yassi (genis ekseni cekirdegin cevresine teget), uclari hafif disa acilir.
    bax = [V(*q) for q in BUD_AX]
    bcum = [0.0]
    for k in range(1, len(bax)):
        bcum.append(bcum[-1] + (bax[k] - bax[k - 1]).length)
    bL = bcum[-1]

    def bud_at(h):
        sv = max(0.0, min(1.0, h)) * bL
        k = 1
        while k < len(bax) - 1 and bcum[k] < sv:
            k += 1
        f_ = (sv - bcum[k - 1]) / max(1e-6, bcum[k] - bcum[k - 1])
        return bax[k - 1].lerp(bax[k], f_), (bax[k] - bax[k - 1]).normalized()

    def bud_surf(c, rdir, h, off=-0.5):
        hh = bvh_pre.ray_cast(c + rdir * 14.0, -rdir, 14.0)
        if hh[0] is None:
            return c, rdir
        return hh[0] + hh[1].normalized() * off, hh[1].normalized()

    def leaf(q, d, rdir, ln, w, bone_, flare=0.25):
        """yassi yaprak-diken: q'dan d yonunde, genis ekseni rdir'e dik (teget), ucu rdir yonunde disa acilir"""
        tg_ = d.cross(rdir)
        if tg_.length < 1e-3:
            tg_ = V(1, 0, 0)
        tg_.normalize()
        pts = [q - d * 0.8, q + d * ln * 0.33 + rdir * 0.1, q + d * ln * 0.68 + rdir * ln * flare * 0.35, q + d * ln + rdir * ln * flare]
        spec.append(tube_uv(bm, uvl, pts, [(w, w * 0.36), (w * 0.86, w * 0.3), (w * 0.45, w * 0.18), (0.04, 0.04)], tg_,
                            "horn", ring=12, sub=4) + (bone_,))

    def thorn(q, d, ln, r0, bone_, bend=V(0, 0, 0)):
        pts = [q - d * 0.8, q + d * ln * 0.38, q + d * ln * 0.72 + bend * ln * 0.12, q + d * ln + bend * ln * 0.3]
        ref = d.cross(V(0, 0, 1))
        if ref.length < 1e-3:
            ref = V(1, 0, 0)
        spec.append(tube_uv(bm, uvl, pts, [(r0, r0 * 0.8), (r0 * 0.66, r0 * 0.55), (r0 * 0.3, r0 * 0.25), (0.04, 0.04)], ref.normalized(),
                            "spike", ring=12, sub=3) + (bone_,))
    # SOGAN: yaprak pullar soganin yuzeyine yapisik, uca dogru birlesir (alt tabaka genis + kisa, ustte dar + uzun),
    # uclari hafif disa kalkar (revived kulesi); aralarda birkac kisa diken.
    LAYS = [(0.00, 0.40, 9, 0.0), (0.10, 0.58, 8, 0.5), (0.26, 0.75, 7, 0.0), (0.44, 0.90, 6, 0.5), (0.62, 1.00, 4, 0.25)]
    for li, (h0, h1, n_, ph_) in enumerate(LAYS):
        for k in range(n_):
            a_ = 2 * math.pi * (k + ph_) / n_ + sr.uniform(-0.12, 0.12)
            lift = sr.uniform(0.5, 1.4) * (1.0 - 0.5 * h1)
            pts = []; rs = []
            for t in (0.0, 0.25, 0.5, 0.75, 1.0):
                h = h0 + (h1 - h0) * t
                c, tg = bud_at(min(h, 0.995))
                X = (V(1, 0, 0) - tg * tg.x).normalized(); Y = tg.cross(X).normalized()
                rdir = (X * math.cos(a_) + Y * math.sin(a_)).normalized()
                q, nn = bud_surf(c, rdir, h, off=0.0)
                rs.append(max(0.6, (q - c).length))
                pts.append(q + nn * (0.12 + lift * t * t))
            if h1 >= 0.999:
                pts[-1] = bud_at(1.0)[0] + bud_at(1.0)[1] * 2.2
            w = rs[2] * math.pi / n_ * 1.2
            mid = pts[2]
            c2, tg2 = bud_at(min(h0 + (h1 - h0) * 0.5, 0.995))
            ref = tg2.cross((mid - c2).normalized())
            if ref.length < 1e-3:
                ref = V(1, 0, 0)
            spec.append(tube_uv(bm, uvl, pts, [(w * 0.55, 0.22), (w * 0.95, 0.32), (w, 0.32), (w * 0.62, 0.24), (0.05, 0.05)],
                                ref.normalized(), "horn", ring=14, sub=4) + ("chest",))
    for k in range(7):                                                               # sogan yanlarinda kisa diken
        h = sr.uniform(0.15, 0.6)
        c, tg = bud_at(h)
        a_ = 2 * math.pi * (k + 0.3) / 7 + sr.uniform(-0.2, 0.2)
        X = (V(1, 0, 0) - tg * tg.x).normalized(); Y = tg.cross(X).normalized()
        rdir = (X * math.cos(a_) + Y * math.sin(a_)).normalized()
        q, nn = bud_surf(c, rdir, h, off=-0.3)
        thorn(q, (nn * 0.55 + tg * 0.8).normalized(), sr.uniform(2.2, 3.4), 0.6, "chest", bend=tg)
    # ---------------- DISLER (NXB): oval agzin butun kenari boyunca sik, uzun, ice-geriye kivrik fildisi disler; ust ve alt
    # ortada en uzun, yanlarda kisa; ic sira kisa ve yarim aralik kaydirilmis.
    trnd = random.Random(91)

    def tooth(root, dirv, ln, wd, bone_, ref_, curl):
        cb = V(0, -1, 0) * curl
        tip = root + dirv * ln + cb * ln * 0.35
        pts = [root - dirv * 0.35, root + dirv * (ln * 0.32), root + dirv * (ln * 0.68) + cb * ln * 0.1, tip]
        return tube_uv(bm, uvl, pts, [(wd, wd * 0.72), (wd * 0.8, wd * 0.58), (wd * 0.42, wd * 0.3), (0.04, 0.035)], ref_, "tooth",
                       ring=12, sub=3) + (bone_,)

    def front_y(xc, zz):
        h = bvh_pre.ray_cast(V(xc, 90, zz), V(0, -1, 0), 120)
        return h[0].y if h[0] else 32.0
    import numpy as _np
    xs = _np.linspace(-MOUTH_W, MOUTH_W, 161)
    outline = [V(float(xv), 0, float(mouth_top(xv))) for xv in xs[::-1]] + [V(float(xv), 0, float(mouth_bot(xv))) for xv in xs[1:-1]]
    cum = [0.0]
    for k in range(1, len(outline) + 1):
        cum.append(cum[-1] + (outline[k % len(outline)] - outline[k - 1]).length)
    per = cum[-1]
    zmid = MOUTH_Z0

    def rim_at(sv):
        sv = sv % per
        k = 1
        while cum[k] < sv:
            k += 1
        a_, b_ = outline[k - 1], outline[k % len(outline)]
        f_ = (sv - cum[k - 1]) / max(1e-6, cum[k] - cum[k - 1])
        return a_.lerp(b_, f_), (b_ - a_).normalized()
    for row, (N, sc, ins, back) in enumerate(((36, 1.0, 0.97, 0.45), (26, 0.66, 0.86, 1.7))):
        for i in range(N):
            q, tg = rim_at(per * (i + 0.5 * row) / N + trnd.uniform(-0.15, 0.15))
            xc, zz = q.x * ins, zmid + (q.z - zmid) * ins
            yf = front_y(xc, zz) - back
            u = min(1.0, abs(xc) / MOUTH_W)
            up_ = zz < zmid
            dirv = V(-0.12 * xc / MOUTH_W, -0.22, 1.0 if up_ else -1.0).normalized()
            if up_:
                ln = (0.9 + 2.0 * (1 - u * u) ** 0.8) * sc * trnd.uniform(0.7, 1.2)
            else:
                ln = (1.0 + 2.8 * (1 - u * u) ** 0.8) * sc * trnd.uniform(0.7, 1.25)
            wd = 0.52 * sc * trnd.uniform(0.85, 1.15)
            spec.append(tooth(V(xc, yf, zz), dirv, ln, wd, "head" if zz > MOUTH_Z0 - 0.3 else "jaw", V(1, 0, 0), curl=0.35))
    # ---------------- el tirnaklari (her parmak + bas parmak)
    for s, sx in (("R", 1), ("L", -1)):
        for i in range(4):
            n2 = "finger%d_2.%s" % (i + 1, s)
            a, b_ = bone[n2][1], bone[n2][2]
            d = (b_ - a).normalized()
            base = b_ - d * 0.9 + V(0, 0, 0.3)
            dd = (d + V(0, 0, -0.30)).normalized()
            pts = [base, base + dd * 0.9 + V(0, 0, 0.15), base + dd * 1.8 + V(0, 0, -0.05), base + dd * 2.4 + V(0, 0, -0.6)]
            spec.append(tube_uv(bm, uvl, pts, [(0.72, 0.6), (0.62, 0.5), (0.36, 0.28), (0.04, 0.04)], V(0, 0, 1), "claw", ring=12, sub=3) + (n2,))
        a, b_ = bone["thumb_2." + s][1], bone["thumb_2." + s][2]
        d = (b_ - a).normalized(); base = b_ - d * 0.7 + V(0, 0, 0.3)
        dd = (d + V(0, 0, -0.35)).normalized()
        spec.append(tube_uv(bm, uvl, [base, base + dd * 1.4, base + dd * 2.6 + V(0, 0, -0.6)], [(0.85, 0.7), (0.6, 0.48), (0.05, 0.05)], V(0, 0, 1), "claw",
                            ring=12, sub=3) + ("thumb_2." + s,))
    bm.normal_update()
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = G.obj_from_bm("Jubi_bone", bm, [SG.mat_img("M_jubi_bone", bone_tex(), rough=0.75)], gcol)
    for p in o.data.polygons:
        p.use_smooth = True
    print("JB bone tris", sum(len(p.vertices) - 2 for p in o.data.polygons))
    return o, [(a, b, bn) for a, b, bn in spec]


# ====================================================================== goz (Rinne Sharingan) + agiz ici
def eye_tex():
    """Rinne Sharingan (wiki Rinne_Sharingan.svg): kirmizi iris (merkez acik -> kenar koyu), 3 es merkezli halka (0.33 / 0.57 / 0.80),
    her halkada 3 tomoe (halkalar 60 derece kaydirilmis), kucuk siyah bebek; dar soluk goz aki; kalin siyah kapak."""
    import numpy as np
    T_ = 512
    S = EYE_UV
    vv, uu = np.meshgrid(((np.arange(T_) + 0.5) / T_ - 0.5) * S, ((np.arange(T_) + 0.5) / T_ - 0.5) * S, indexing='ij')
    l_, h_ = zip(*[eye_lids(u) for u in uu.ravel()])
    lo = np.array(l_).reshape(uu.shape); hi = np.array(h_).reshape(uu.shape)
    d_up = hi - vv; d_lo = vv - lo
    ir = IRIS_R
    r = np.hypot(uu, vv + 0.02) / ir
    sclera = np.array([0.17, 0.155, 0.14])          # bolme: koyu gri levha (emerges / revived), kenari siyah
    c0 = np.array([0.93, 0.20, 0.22]); c1 = np.array([0.62, 0.04, 0.09])
    tt = np.clip(r, 0, 1)[..., None] ** 1.3
    col = np.where((r < 1.0)[..., None], c0 * (1 - tt) + c1 * tt, sclera)
    for rr in (0.33, 0.57, 0.80, 0.985):
        col = np.where((np.abs(r - rr) < 0.016)[..., None], np.array([0.12, 0.01, 0.02]), col)
    ang = np.arctan2(vv + 0.02, uu)
    for ri, (rr, off) in enumerate(((0.33, math.pi / 2), (0.57, math.pi / 2 + math.pi / 3), (0.80, math.pi / 2))):
        for k in range(3):
            a0 = off + 2 * math.pi * k / 3
            cx, cy = rr * math.cos(a0), rr * math.sin(a0)
            px = uu / ir - cx; py = (vv + 0.02) / ir - cy
            head = np.hypot(px, py) < 0.058
            # tomoe kuyrugu: cember boyunca saat yonunde incelen hilal
            tail_a = np.mod(a0 - ang, 2 * math.pi)
            tl = (tail_a > 0.0) & (tail_a < 0.42) & (np.abs(r - rr - 0.035 * (tail_a / 0.42)) < 0.028 * (1 - tail_a / 0.42) + 0.004)
            col = np.where((head | tl)[..., None], np.array([0.05, 0.0, 0.01]), col)
    col = np.where((r < 0.085)[..., None], np.array([0.02, 0.0, 0.0]), col)
    sh = np.clip(1 - d_up / 0.5, 0, 1)[..., None] * 0.30
    col = col * (1 - sh)
    hl = np.hypot(uu / ir + 0.42, (vv + 0.02) / ir - 0.44) < 0.10
    col = np.where(hl[..., None], np.array([1.0, 0.88, 0.86]), col)
    lid = (d_up < 0.10) | (d_lo < 0.09) | (np.abs(uu / EYE_W) > 0.985)
    col = np.where(lid[..., None], np.array([0.03, 0.02, 0.02]), col)
    img = np.ones((T_, T_, 4), dtype=np.float32); img[..., :3] = col
    p = os.path.join(TMP, "tex", "jubi_eye.png")
    SG.save_png(p, img)
    return p


def build_face_parts(gcol, body):
    bvh = BVHTree.FromObject(body, bpy.context.evaluated_depsgraph_get())
    out = []
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap")
    NU, NS = 32, 16
    h = bvh.ray_cast(V(0, 90, EYE_Z), V(0, -1, 0), 120)
    p = h[0]
    acc = V(0, 0, 0)
    for dx, dz in ((0, 0), (1.5, 0), (-1.5, 0), (0, 1.0), (0, -1.0)):
        hh = bvh.ray_cast(V(dx, 90, EYE_Z + dz), V(0, -1, 0), 120)
        if hh[0] is not None:
            acc += hh[1]
    n = acc.normalized()
    Up = (V(0, 0, 1) - n * n.z).normalized()
    Xo = (V(1, 0, 0) - n * n.x).normalized()
    Xo = (Xo - Up * Xo.dot(Up)).normalized()
    grid = []
    for i in range(NU + 1):
        u = -EYE_W + 2 * EYE_W * i / NU
        lo, hi = eye_lids(u)
        col_ = []
        for j in range(NS + 1):
            v = lo + (hi - lo) * j / NS
            q0 = p + Xo * u + Up * v
            hh = bvh.ray_cast(q0 + n * 4.0, -n, 8.0)
            q = (hh[0] + hh[1].normalized() * 0.10) if hh[0] is not None else q0 + n * 0.10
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
    eyes = G.obj_from_bm("Jubi_eye", bm, [G.mat_tex("M_jubi_eye", eye_tex(), rough=0.4, glow=0.45)], gcol)
    out.append((eyes, "head"))
    mi = G.ellipsoid("Jubi_mouth", V(0, HEAD_C[1] - 1.5, MOUTH_Z0 + (MOUTH_HT - MOUTH_HB) * 0.5), (MOUTH_W + 0.4, 5.5, (MOUTH_HT + MOUTH_HB) * 0.5 + 0.6), mat=G.mat_flat("M_jubi_mouth", C_MOUTH, 1.0), col=gcol, seg=36)
    # bogaz: agiz ici arkasi koyu
    me = mi.data
    bmm = bmesh.new(); bmm.from_mesh(me)
    for f in bmm.faces:
        c = f.calc_center_median()
        f.material_index = 0
    bmm.to_mesh(me); bmm.free()
    for p_ in mi.data.polygons:
        p_.use_smooth = True
    out.append((mi, "MOUTH_SPLIT"))
    return out


# ====================================================================== deri
def seg_dist(p, a, b):
    ab = b - a
    t = max(0.0, min(1.0, (p - a).dot(ab) / max(ab.length_squared, 1e-9)))
    return (p - (a + ab * t)).length


def jaw_frac(p):
    y0 = HEAD_C[1] - 8.0
    if abs(p.x) > MOUTH_W + 3.5 or p.y < y0 or p.z < -1.0:
        return 0.0
    zc = MOUTH_Z0                                   # cene: agzin en genis yerinin (koselerin) alti
    t = min(1.0, max(0.0, (zc - p.z + 0.2) / 1.0))
    side = min(1.0, max(0.0, (MOUTH_W + 3.5 - abs(p.x)) / 2.5))
    fy = min(1.0, max(0.0, (p.y - y0) / 5.0))
    lowz = 1.0
    return t * side * fy * lowz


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
            r = b_.find_nearest(p, 12.0)
            if r[0] is not None:
                ds.append((r[3], bones, fall))
        if not ds:
            ds = [(0, ["hips"], 3)]
        dmin = min(d for d, _, _ in ds)
        acc = {}
        for d, bones, fall in ds:
            if d - dmin > 3.0:
                continue
            wp = math.exp(-(d - dmin) / 0.9)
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
            t = min(1.0, max(0.0, (MOUTH_Z0 + 0.6 - v.co.z) / 1.2))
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


# ====================================================================== animasyon
def qx(d):
    return G.qx(d)


def qy(d):
    return G.qy(d)


def qz(d):
    return G.qz(d)


def ss(t):
    return G.ss(t)


def curve(keys, f):
    """monoton kubik Hermite (Fritsch-Carlson): anahtarlar arasinda asla tasmaz; esit iki anahtar arasi duz kalir
    (son_goku.curve duz bolumde onceki egimi tasiyip yere gomulme yapiyordu, o yuzden burada kendi egri)."""
    if not keys:
        return 0.0
    if f <= keys[0][0]:
        return keys[0][1]
    if f >= keys[-1][0]:
        return keys[-1][1]
    n = len(keys)
    for i in range(n - 1):
        f0, v0 = keys[i]; f1, v1 = keys[i + 1]
        if f0 <= f <= f1:
            h = max(1e-9, f1 - f0)
            d = (v1 - v0) / h

            def slope(k):
                if k <= 0 or k >= n - 1:
                    return 0.0 if n > 1 else 0.0
                a = (keys[k][1] - keys[k - 1][1]) / max(1e-9, keys[k][0] - keys[k - 1][0])
                b = (keys[k + 1][1] - keys[k][1]) / max(1e-9, keys[k + 1][0] - keys[k][0])
                if a * b <= 0:
                    return 0.0
                return 2 * a * b / (a + b)
            m0 = slope(i) if i > 0 else d
            m1 = slope(i + 1) if i + 1 < n - 1 else d
            if d == 0:
                m0 = m1 = 0.0
            else:
                m0 = max(0.0, min(m0 / d, 3.0)) * d
                m1 = max(0.0, min(m1 / d, 3.0)) * d
            t = (f - f0) / h
            t2 = t * t; t3 = t2 * t
            return (2 * t3 - 3 * t2 + 1) * v0 + (t3 - 2 * t2 + t) * h * m0 + (-2 * t3 + 3 * t2) * v1 + (t3 - t2) * h * m1
    return keys[-1][1]

REST_HAND = {}
REST_FOOT = {}
REST_TIP = {}
FINGER_AX = {}
TSIGN = [math.sin(math.radians(a)) for a in FAN]


def pose_from(rig, o, t_sec):
    """o: parametre sozlugu -> (R, Tr, S). Eller dunya hedefli IK (verilmezse dinlenme yerinde sabit = kaymaz).
    ARKA BACAK YOK: govde, arka kutlenin yere degen merkezi (REAR_PC) etrafinda doner; hz = omuz cizgisinin yukselip alcalmasi
    (arka yerde kalir, iki kol tasir). free=1 (sicrama / cagirma) eski anlam: kalca basi etrafinda donus + hz tum govdeyi tasir.
    Her iki modda arka kutle yere en fazla REAR_TOL girer (girerse govde o kadar kalkar)."""
    R, Tr, S = {}, {}, {}
    g = lambda k, d=0.0: o.get(k, d)
    h = rig.head["hips"]
    if g("free") > 0.5:
        q = qz(g("yaw")) @ qx(-g("lean")) @ qy(g("roll"))
        T = V(g("hx"), g("hy"), g("hz"))
    else:
        dp = math.degrees(math.asin(max(-0.9, min(0.9, g("hz") / REAR_LEV))))
        q = qz(g("yaw")) @ qx(-g("lean") + dp) @ qy(g("roll"))
        T = V(g("hx"), g("hy"), 0.0) + (REAR_PC - h) - q @ (REAR_PC - h)
    if g("noclamp") < 0.5 and REAR_PTS:
        dfc = 0.0
        for p in REAR_PTS:
            dfc = max(dfc, p.z - REAR_TOL - (h + q @ (p - h) + T).z)
        T = T + V(0, 0, dfc)
    R["hips"] = q
    for b, w in (("spine_01", 0.3), ("spine_02", 0.35), ("chest", 0.35)):
        R[b] = qx(-g("lean2") * w + g("breathe") * w) @ qz(g("twist") * w) @ qy(g("roll2") * w)
    R["neck_01"] = qx(g("head") * 0.4) @ qz(g("head_yaw") * 0.4)
    R["head"] = qx(g("head") * 0.6) @ qz(g("head_yaw") * 0.6) @ qy(g("head_roll"))
    R["jaw"] = qx(-g("jaw", 0.0) * JAW_GAIN)
    Tr["hips"] = T
    bl = 1.0 + 0.06 * g("belly")
    S["belly"] = V(bl, bl, bl)
    for s, sx in (("R", 1), ("L", -1)):
        R["clavicle." + s] = qy(-sx * g("shrug_" + s, g("shrug"))) @ qz(sx * g("clav_fwd_" + s, 0.0))
        c = g("curl_" + s, g("curl", 0.0))
        for i in range(1, 5):
            ax = FINGER_AX[(i, s)]
            spr = sx * (i - 2.5) * g("spread", 0.0)
            R["finger%d_1.%s" % (i, s)] = Quaternion(ax, math.radians(-c * 0.6)) @ qz(-spr)
            R["finger%d_2.%s" % (i, s)] = Quaternion(ax, math.radians(-c))
        R["thumb_1." + s] = qz(-sx * c * 0.3)
        R["thumb_2." + s] = Quaternion(FINGER_AX[(0, s)], math.radians(-c * 0.5))
    ty, tp, tw, tf = g("tail_yaw"), g("tail_pitch"), g("tail_wave", 2.0), g("tail_freq", 0.25)
    YW = [0.5, 1.8, 1.8, 1.6, 1.0, 0.8, 0.7, 0.6, 0.6, 0.5, 0.5, 0.5]
    PW = [0.5, 1.6, 1.6, 1.5, 1.3, 1.0, 0.8, 0.7, 0.6, 0.6, 0.5, 0.4]
    for i, t in enumerate(TAILS):
        sg = TSIGN[i]
        sp = g("tail_spread") * (1 if sg >= 0 else -1) * (0.4 + 0.6 * abs(sg))
        for k in range(N_TAIL):
            ph = 2 * math.pi * (tf * t_sec) - k * 0.5 + i * 1.13
            amp = (0.3 + k / N_TAIL) * (0.3 if k == 0 else 1.0)
            R["tail_%s_%02d" % (t, k + 1)] = qz(ty / N_TAIL * YW[k] + tw * math.sin(ph) * amp) @ \
                qx(-tp / N_TAIL * PW[k] - g("tail_curl") * (k / N_TAIL) + 0.5 * tw * math.cos(ph * 0.8) * amp) @ \
                qy(sp / N_TAIL * PW[k])
    for s, sx in (("R", 1), ("L", -1)):
        ht = V(g("hdx_" + s), g("hdy_" + s), g("hdz_" + s)) + REST_HAND[s]
        pole = V(sx * 1.0, -0.7 + g("pole_y_" + s), 0.7 + g("pole_z_" + s))
        rig.ik2(R, Tr, "upper_arm." + s, "forearm." + s, ht, pole)
        rig.orient(R, Tr, "hand." + s, qz(sx * g("hyaw_" + s)) @ qx(g("hpitch_" + s)) @ qy(sx * g("hroll_" + s)))
    if not g("underground") and g("hz") > -20:
        body_guard(rig, R, Tr, g("free") > 0.5)
    ground_guard(rig, R, Tr)
    return R, Tr, S


BODY_GUARD = []          # govde alt yuzu ornekleri (on kisim: karin, gogus, cene) - yere girme denetimi


def body_guard(rig, R, Tr, free=False):
    """v2: karin yerde yattigi icin one egilme (lean, bas asagi) on govdeyi / ceneyi yere sokar. Girerse govde, arka kutlenin yere
    degen merkezi (REAR_PC) etrafinda girme kadar geri kalkar: arka yerde kalir, on kisim yerin ustunde (cene yere 'neredeyse' deger)."""
    if not BODY_GUARD or REAR_PC is None:
        return
    h = rig.head["hips"]
    for it in range(8):
        M = rig.fk(R, Tr)
        low = None
        for p, b in BODY_GUARD:
            w = M[b] @ rig.rest[b].inverted() @ p
            if low is None or w.z < low.z:
                low = w
        if low is None or low.z >= -0.05:
            return
        if free:                       # sicrama: govde havada; yere inerken gomulmesin diye dikey kaldirilir
            Tr["hips"] = Tr["hips"] + V(0, 0, 0.25 - low.z)
            continue
        lever = max(8.0, abs(low.y - REAR_PC.y))
        ang = math.degrees(math.asin(min(0.9, (0.25 - low.z) / lever)))
        rx = qx(ang)
        q = R["hips"]; T = Tr["hips"]
        R["hips"] = rx @ q
        Tr["hips"] = REAR_PC + rx @ (h + T - REAR_PC) - h


TIP_FLOOR = {}
REAR_PTS = []            # arka kutlenin yere degen ornek koseleri (dinlenme, m)
REAR_PC = None           # donus merkezi: orta hattaki en alt arka kose
REAR_LEV = 36.0          # REAR_PC -> omuz cizgisi (y) uzakligi
REAR_TOL = 0.15
BODY_LOW = []            # govdenin alt yuzundeki ornekler (kose, en agir kemik): her karede yere girme olcumu


def ground_guard(rig, R, Tr):
    """parmak ucu / ayak ucu dinlenmedeki temas yuksekliginin altina inerse (bukulme, el / ayak egimi) o parmagi / ayagi yukari
    dondurerek yere oturtur: yere gomulme olmaz. Kok / kalca asagi indirilen 'summon' gibi bilerek yeralti pozlari haric (o zaman
    bilek de yerin altinda kalir ve dokunulmaz)."""
    for it in range(3):
        M = rig.fk(R, Tr)
        fixed = False
        for s in ("R", "L"):
            if M["hand." + s].translation.z < REST_HAND[s].z - 2.0:
                continue
            for i in range(1, 6):
                n1, n2, ax = (("finger%d_1.%s" % (i, s), "finger%d_2.%s" % (i, s), FINGER_AX[(i, s)]) if i < 5 else
                              ("thumb_1." + s, "thumb_2." + s, FINGER_AX[(0, s)]))
                tip = rig.tail_of(M, n2)
                fl = TIP_FLOOR[n2]
                if tip.z < fl - 0.02:
                    lever = max(1.0, (tip - M[n1].translation).length)
                    ang = math.degrees(math.asin(min(1.0, (fl - tip.z) / lever))) * 1.15
                    R[n1] = Quaternion(ax, math.radians(ang)) @ R.get(n1, Quaternion())
                    fixed = True
        if not fixed:
            break


def chains():
    return [(["tail_%s_%02d" % (t, k + 1) for k in range(N_TAIL)], 0.16, 0.85) for t in TAILS]


def sim_and_key(rig, frames, loop):
    passes = 3 if loop else 1
    state = {}
    CH = chains()
    out = []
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
                    # kuyruk yere girmez: yere degen kisim yerde uzanir / surunur (yukari itilip boy korunur)
                    zf = tail_radius(i / N_TAIL) * 0.80 + 0.25
                    if des[0].z < -3.0:          # kok yerin altinda (summon cikisi): kuyruk da altta kalir, yuzeye serilmez
                        zf = -1e9
                    if pts[i].z < zf:
                        pts[i].z = zf
                        dv = pts[i] - pts[i - 1]
                        if dv.length > 1e-7:
                            pts[i] = pts[i - 1] + dv.normalized() * Lb
                        if pts[i].z < zf:
                            pts[i].z = zf
                prv[0] = pts[0].copy()
            if ps == passes - 1:
                for ci, (ch, _, _) in enumerate(CH):
                    pts = state[ci][0]
                    for i, b in enumerate(ch):
                        rig.aim(R, Tr, b, pts[i + 1] - pts[i])
                rig.key(R, Tr, f, S)
                out.append({ci: [q.copy() for q in state[ci][0]] for ci in range(len(CH))})
    return out


ACT_INFO = {}
FOOT_CHECK = {}
TAIL_GROUND = {}
LIMB_LOG = {}
CONTACT = {}


def limb_probe(rig, M):
    """her uzuvun yere degen noktalari (dunya z): bilek / ayak bilegi + parmak / ayak ucu"""
    out = {}
    for s in ("R", "L"):
        tips = [rig.tail_of(M, "finger%d_2.%s" % (i, s)) for i in range(1, 5)]
        out["hand." + s] = (M["hand." + s].translation.copy(), min(q.z for q in tips))
    return out


def run_spec(rig, arm, name, n, fn, loop=False, release=None, notes="", releases=None):
    if os.environ.get("JB_ONLY") and name not in os.environ["JB_ONLY"].split(","):
        return []
    act = G.new_action(arm, name, n - 1 if loop else n)
    c0 = rig.clamps
    frames = []; params = []
    rng = range(n) if loop else range(n + 1)
    for f in rng:
        o = fn(f)
        params.append(o)
        frames.append(pose_from(rig, o, f / FPS))
    TP = sim_and_key(rig, frames, loop)
    G.finish_action(arm, act, loop)
    ACT_INFO[name] = {"frames": n, "sec": round(n / FPS, 3), "loop": loop, "ik_clamps": rig.clamps - c0}
    if release is not None:
        ACT_INFO[name]["release_frame"] = release
        ACT_INFO[name]["release_k"] = round(release / n, 3)
    if releases:
        ACT_INFO[name]["release_frames"] = releases
    if notes:
        ACT_INFO[name]["notes"] = notes
    worst = 0.0; low = 1e9; log = {k: [] for k in ("hand.R", "hand.L", "body_min_z", "rear_min_z")}
    bmin_all = 1e9
    tmin = 1e9
    for f, ((R, Tr, S), o, tp) in enumerate(zip(frames, params, TP)):
        M = rig.fk(R, Tr)
        pr = limb_probe(rig, M)
        for key, (wpos, tipz) in pr.items():
            r0, t0 = CONTACT[key]
            log[key].append([round(wpos.z - r0.z, 3), round(tipz - t0, 3)])
            low = min(low, tipz - t0)
        bz = 1e9; rz = 1e9
        for p, b, rear in BODY_LOW:
            w = (M[b] @ rig.rest[b].inverted() @ p).z
            bz = min(bz, w)
            if rear:
                rz = min(rz, w)
        log["body_min_z"].append(round(bz, 3)); log["rear_min_z"].append(round(rz, 3))
        if o.get("hz", 0) > -20 and not o.get("underground"):
            bmin_all = min(bmin_all, bz)
        for s in ("R", "L"):
            if all(abs(o.get(k + s, 0)) < 1e-6 for k in ("hdx_", "hdy_", "hdz_")):
                worst = max(worst, (M["hand." + s].translation - REST_HAND[s]).length)
        for ci, pts in tp.items():
            for k in range(1, N_TAIL + 1):
                tmin = min(tmin, pts[k].z - tail_radius(k / N_TAIL) * 0.85)
    FOOT_CHECK[name] = {"planted_max_drift_m": round(worst, 4), "lowest_contact_below_rest_m": round(min(0.0, low), 3),
                        "body_min_z_m": round(bmin_all, 3), "rear_min_z_m": min(log["rear_min_z"]), "rear_max_z_m": max(log["rear_min_z"])}
    ACT_INFO[name]["ground"] = FOOT_CHECK[name]
    TAIL_GROUND[name] = round(tmin, 2)
    LIMB_LOG[name] = log
    return frames


def breath_fn(n, amp=1.0, cycles=1):
    def fn(f):
        b = math.sin(2 * math.pi * cycles * f / n)
        return {"breathe": 1.4 * amp * b, "belly": 0.6 * amp * (0.5 + 0.5 * b), "hz": -0.35 * amp * (0.5 + 0.5 * b), "head": -0.8 * amp * b}
    return fn


def compute_contacts(body):
    """arka kutle yer temas ornekleri + govde alt yuzu ornekleri (en agir kemigiyle)"""
    global REAR_PC, REAR_LEV
    names = {g.index: g.name for g in body.vertex_groups}
    dom = {}
    for v in body.data.vertices:
        if v.groups:
            gmax = max(v.groups, key=lambda e: e.weight)
            dom[v.index] = names[gmax.group]
    vs = body.data.vertices
    rear = [v for v in vs if v.co.y < -4.0 and dom.get(v.index) == "hips"]
    zmin = min(v.co.z for v in rear)
    pts = []
    for v in sorted([v for v in rear if v.co.z < zmin + 2.0], key=lambda v: v.co.z):
        if all((v.co - q).length > 3.0 for q in pts):
            pts.append(v.co.copy())
        if len(pts) >= 48:
            break
    REAR_PTS[:] = pts
    ctr = [p for p in pts if abs(p.x) < 5.0] or pts
    pc = min(ctr, key=lambda p: (p.y, p.z))
    REAR_PC = V(0.0, sum(p.y for p in pts) / len(pts), zmin)
    REAR_LEV = abs(SH[1] - REAR_PC.y)
    low = []
    for v in vs:
        b = dom.get(v.index)
        if b is None or b.startswith(("hand", "finger", "thumb", "forearm", "upper_arm", "tail")):
            continue
        if v.co.z < 16.0:
            low.append((v.co.copy(), b, b == "hips"))
    rnd = random.Random(5)
    rnd.shuffle(low)
    BODY_LOW[:] = low[:400] + [(p, "hips", True) for p in pts]
    fr = [(p, b) for p, b, rear in low if not rear and p.z < 5.0]
    BODY_GUARD[:] = fr[:160]
    print("JB CONTACT rear pts", len(pts), "zmin", round(zmin, 3), "PC", tuple(round(c, 2) for c in REAR_PC), "lev", round(REAR_LEV, 2), "low", len(BODY_LOW))


def make_actions(arm, bdef):
    rig = SG.Rig(arm, bdef)
    for s in ("R", "L"):
        REST_HAND[s] = rig.head["hand." + s].copy()
        for i in range(1, 5):
            d = rig.dir0["finger%d_1.%s" % (i, s)]
            FINGER_AX[(i, s)] = d.cross(V(0, 0, 1)).normalized()
        d = rig.dir0["thumb_2." + s]
        FINGER_AX[(0, s)] = d.cross(V(0, 0, 1)).normalized()
    M0 = rig.fk({}, {})
    for k, v in limb_probe(rig, M0).items():
        CONTACT[k] = v
    for s in ("R", "L"):
        for i in range(1, 5):
            TIP_FLOOR["finger%d_2.%s" % (i, s)] = rig.tail_of(M0, "finger%d_2.%s" % (i, s)).z
        TIP_FLOOR["thumb_2." + s] = rig.tail_of(M0, "thumb_2." + s).z
    rep = {}
    import importlib
    import jubi_actions as A
    importlib.reload(A)
    A.ACTIONS(sys.modules[__name__], rig, arm, rep)
    for pb in arm.pose.bones:
        pb.rotation_quaternion = Quaternion(); pb.location = V(0, 0, 0); pb.scale = V(1, 1, 1)
    rep["ik_clamps"] = rig.clamps
    rep["planted_limbs"] = FOOT_CHECK
    rep["tail_min_clear_z_m"] = TAIL_GROUND
    print("JB_ANIM", json.dumps(rep)[:4000])
    feet = {"note": "Jubi (ilk bicim) ARKA BACAKSIZ: iki kolla basar, arka kutle yerde surunur. hand.R/L her kare [bilek z farki, en alt parmak ucu "
                    "z farki] (m, dinlenmeye gore; basan karede 0, negatif = yere giriyor). body_min_z = govde alt yuzunun en alt noktasi (yer 0), "
                    "rear_min_z = arka kutlenin yere degen en alt noktasi (dinlenmede ~0.35 = tabani yerde). foot.R/L kemikleri arka kutlenin "
                    "icinde agirliksiz isaret (rear_support).",
            "rest_contact_z_m": {k: [round(v[0].z, 3), round(v[1], 3)] for k, v in CONTACT.items()},
            "actions": LIMB_LOG}
    with open(os.path.join(OUT_GLB, "jubi_feet.json"), "w", encoding="utf8") as fh:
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
    hcol = bpy.data.collections.new("jb_high"); sc.collection.children.link(hcol)
    gcol = bpy.data.collections.new("jubi"); sc.collection.children.link(gcol)
    bdef = rig_def()
    parts = build_high(bdef, hcol)
    print("JB parts", len(parts))
    import numpy as np
    gb = os.path.join(TMP, 'geo.blend'); gz = os.path.join(TMP, 'geo_maps.npz')
    if os.environ.get('JB_REUSE') and os.path.exists(gb) and os.path.exists(gz):
        bpy.ops.wm.open_mainfile(filepath=gb)
        sc = bpy.context.scene; sc.render.fps = FPS
        hcol = bpy.data.collections["jb_high"]; gcol = bpy.data.collections["jubi"]
        for o in list(hcol.objects):
            if o.name != '_precut':
                bpy.data.objects.remove(o)
        parts = build_high(bdef, hcol)
        body = bpy.data.objects["Jubi_body"]
        bvh_pre = BVHTree.FromObject(bpy.data.objects['_precut'], bpy.context.evaluated_depsgraph_get())
        d = np.load(gz); geo = {k: d[k] for k in d.files}
    else:
        body, bvh_pre = make_body(parts, hcol, gcol)
        bpy.ops.wm.save_as_mainfile(filepath=gb)
        geo = SG.bake_geo(body)
        np.savez(gz, **geo)
    if os.environ.get('JB_STOP') == 'body':
        return
    tex = paint_body(geo, bdef, bvh_pre)
    body.data.materials.clear(); body.data.materials.append(SG.mat_img("M_jubi_body", tex))
    tails, tinfo = build_tails(gcol)
    bones_o, bspec = build_bone_parts(gcol, bvh_pre, bdef, tinfo)
    face = build_face_parts(gcol, body)
    arm = G.build_armature(bdef, gcol)
    arm.name = "Jubi_rig"; arm.data.name = "Jubi_rig"
    skin_body(body, arm, parts, bdef)
    skin_tails(tails, arm, tinfo)
    skin_rigid(bones_o, arm, bspec)
    for o, spec in face:
        skin_rigid(o, arm, spec)
    for o in list(hcol.objects):
        bpy.data.objects.remove(o)
    bpy.data.collections.remove(hcol)
    compute_contacts(body)
    rep = {}
    if os.environ.get('JB_STOP') != 'noanim':
        rep = make_actions(arm, bdef)
    export(gcol)
    bpy.ops.wm.save_as_mainfile(filepath=BLEND)
    tris = {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in gcol.objects if o.type == 'MESH'}
    tl = {t: round(c.L, 2) for t, c, *_ in tinfo}
    headv = [v.co.z for v in body.data.vertices if v.co.y > 4.0 and abs(v.co.x) < 16]
    _ht = round(max(headv), 2)
    _horn = round(max(v.co.z for v in bones_o.data.vertices), 2)
    _tail_top = round(max(v.co.z for v in tails.data.vertices), 2)
    xs = [v.co.x for v in body.data.vertices]
    _w = round(max(xs) - min(xs), 2)
    ys = [v.co.y for v in body.data.vertices]
    hand_low = min(v.co.z for v in body.data.vertices if abs(v.co.x) > 24 and v.co.y > 22)
    info = {"version": VER, "height_head_top_m": _ht, "head_top_bone_m": round(arm.data.bones["head_top"].head_local.z, 2), "spike_tip_m": _horn,
            "tail_top_m": _tail_top, "width_m (eller dahil)": _w, "length_body_m": round(max(ys) - min(ys), 2),
            "hand_lowest_z_m": round(hand_low, 3),
            "axes": "Blender Z up / +Y front -> glTF +Y up / -Z front", "tris": tris,
            "total_tris": sum(tris.values()), "tails": 10, "tail_bones": ["tail_%s_01..tail_%s_%02d" % (t, t, N_TAIL) for t in TAILS],
            "tail_fan_deg_from_back": {t: round(FAN[i], 1) for i, t in enumerate(TAILS)},
            "tail_len_m": tl, "actions": ACT_INFO, "anim_report": rep,
            "attach": {"mouth": "mouth", "rider_head_top": "head_top", "eye": "head (goz merkezi bas onunde z %.1f)" % EYE_Z, "jaw": "jaw", "head": "head",
                       "hand_R": "hand.R", "hand_L": "hand.L", "rear_support_R": "foot.R (arka bacak yok: arka kutle icinde agirliksiz isaret)",
                       "rear_support_L": "foot.L (arka bacak yok: arka kutle icinde agirliksiz isaret)", "rear_contact_center_m": [round(c, 2) for c in REAR_PC], "belly": "belly", "chest": "chest", "hips": "hips",
                       **{"tail_%s_tip" % t: "tail_%s_%02d" % (t, N_TAIL) for t in TAILS}},
            "bones": [b[0] for b in bdef]}
    _ip = os.path.join(OUT_GLB, "jubi_info.json")
    if os.path.exists(_ip):                       # diger bicimlerin bolumleri (jubi_forms.py) korunur
        _old = json.load(open(_ip, encoding="utf8"))
        if "forms" in _old:
            info["forms"] = _old["forms"]
    info.setdefault("forms", {})["form1"] = {"glb": "jubi_form1.glb (= jubi.glb, ilk bicim, kanon Juubi_NXB: arka bacaksiz, iki kolla tasinir)",
                                             "height_head_top_m": info.get("height_head_top_m"), "actions": "bkz. ust duzey 'actions'"}
    with open(_ip, "w", encoding="utf8") as fh:
        json.dump(info, fh, indent=1, ensure_ascii=False)
    import shutil
    shutil.copyfile(os.path.join(OUT_GLB, "jubi.glb"), os.path.join(OUT_GLB, "jubi_form1.glb"))
    print("JB_OK", GLB, tris, "total", sum(tris.values()), "head_top", _ht)


# ====================================================================== RENDER
def toonify():
    for m in bpy.data.materials:
        if not m.use_nodes or m.name.startswith("_"):
            continue
        nt = m.node_tree; N = nt.nodes; L = nt.links
        b = N.get("Principled BSDF"); out = N.get("Material Output")
        if b is None or out is None:
            continue
        if b.inputs["Emission Strength"].default_value > 0 and "eye" not in m.name:
            continue
        src = None
        for l in nt.links:
            if l.to_socket == b.inputs["Base Color"]:
                src = l.from_socket
        dif = N.new("ShaderNodeBsdfDiffuse")
        s2r = N.new("ShaderNodeShaderToRGB"); L.new(dif.outputs[0], s2r.inputs[0])
        ramp = N.new("ShaderNodeValToRGB")
        ramp.color_ramp.interpolation = 'CONSTANT'
        ramp.color_ramp.elements[0].position = 0.0; ramp.color_ramp.elements[0].color = (0.64, 0.60, 0.68, 1)
        ramp.color_ramp.elements[1].position = 0.2; ramp.color_ramp.elements[1].color = (1, 1, 1, 1)
        L.new(s2r.outputs[0], ramp.inputs[0])
        if "eye" in m.name:
            ramp.color_ramp.elements[0].color = (0.92, 0.92, 0.92, 1)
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
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs[0].default_value = (0.05, 0.03, 0.035, 1)
    nt.links.new(em.outputs[0], nt.nodes["Material Output"].inputs[0])
    for o in bpy.data.objects:
        if o.type != 'MESH' or o.name.startswith("_") or o.name in ("Jubi_mouth", "Jubi_eye"):
            continue
        th = 0.16 if o.name in ("Jubi_body", "Jubi_tails") else 0.06
        o.data.materials.append(ol)
        sm = o.modifiers.new("ol", 'SOLIDIFY'); sm.thickness = th; sm.offset = 1; sm.use_flip_normals = True
        sm.material_offset = len(o.data.materials) - 1; sm.use_rim = False


def set_action(arm, name, frame):
    if arm.animation_data is None:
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


def render(only=None):
    try:
        _inf = json.load(open(os.path.join(OUT_GLB, "jubi_info.json"), encoding="utf8"))
        for _k, _v in _inf.get("actions", {}).items():
            if _v.get("release_frame") is not None:
                ACT_RELEASE[_k] = int(_v["release_frame"])
    except Exception as _e:
        print("no info", _e)
    bpy.ops.wm.open_mainfile(filepath=BLEND)
    os.makedirs(REN, exist_ok=True)
    arm = bpy.data.objects["Jubi_rig"]
    if arm.animation_data:
        for t in arm.animation_data.nla_tracks:
            t.mute = True
    toonify()
    sc, co = G.render_setup()
    SG.matte_ground()
    g = bpy.data.objects.get("_ground")
    if g:
        g.scale = (14, 14, 1)
    sc.render.resolution_x, sc.render.resolution_y = (480, 360) if os.environ.get('JB_LOWRES') else (960, 720)
    sc.eevee.taa_render_samples = 8
    sc.camera.data.clip_end = 3000
    P = lambda n: os.path.join(REN, n + ".png")
    _only = [q for q in os.environ.get("JB_VIEWS", "").split(",") if q]

    def shoot(sc_, co_, path, *a, **k):
        if _only and os.path.splitext(os.path.basename(path))[0] not in _only:
            return
        G.shoot(sc_, co_, path, *a, **k)
    if only in (None, "views"):
        has = "idle" in bpy.data.actions
        set_action(arm, "idle" if has else None, 0)
        from bpy_extras.object_utils import world_to_camera_view
        labels = {}

        def lab(view):
            bpy.context.view_layer.update()
            cam = sc.camera
            d = {}
            for t in TAILS:
                pb = arm.pose.bones["tail_%s_%02d" % (t, 10)]
                w = arm.matrix_world @ pb.tail
                q = world_to_camera_view(sc, cam, w)
                d[t] = [round(q.x, 4), round(1 - q.y, 4)]
            labels[view] = d
        shoot(sc, co, P("front"), (0, 230, 40), (0, -20, 34), 35); lab("front")
        shoot(sc, co, P("side"), (250, -20, 40), (0, -30, 34), 35)
        shoot(sc, co, P("side_l"), (-250, -20, 40), (0, -30, 34), 35)
        shoot(sc, co, P("back"), (30, -280, 70), (0, -30, 40), 35); lab("back")
        shoot(sc, co, P("q34"), (-165, 175, 55), (0, -20, 32), 35); lab("q34")
        shoot(sc, co, P("q34_back"), (180, -180, 80), (0, -30, 38), 35); lab("q34_back")
        shoot(sc, co, P("q34_low"), (-130, 120, 14), (0, -10, 30), 35)
        shoot(sc, co, P("side_ciz"), (270, 0, 40), (0, -10, 34), 35)          # kullanici ciziminin (asdasd.png) alttaki karesiyle ayni aci
        shoot(sc, co, P("top"), (0, 0, 300), (0, -25, 0), 35); lab("top")
        shoot(sc, co, P("storm_front"), (-15, 130, 10), (0, 0, 30), 30)
        with open(os.path.join(REN, "tail_labels.json"), "w") as fh:
            json.dump(labels, fh)
        hc = bone_w(arm, "head_top") + V(0, 10, -16)
        shoot(sc, co, P("head_front"), tuple(hc + V(0, 70, 2)), tuple(hc), 50)
        shoot(sc, co, P("head_34"), tuple(hc + V(-45, 52, 8)), tuple(hc), 50)
        shoot(sc, co, P("head_side"), tuple(hc + V(70, 6, 4)), tuple(hc + V(0, 2, 0)), 50)
        shoot(sc, co, P("sirt_on"), (0, 120, 40), (0, 14, 26), 45)
        shoot(sc, co, P("sirt_yan"), (-110, 10, 34), (0, 12, 26), 45)
        shoot(sc, co, P("head_prof"), tuple(hc + V(-75, 30, 6)), tuple(hc + V(0, 7, 0)), 50)
        shoot(sc, co, P("mouth_close"), tuple(hc + V(-8, 45, 0)), tuple(hc + V(0, 7, -1)), 50)
        shoot(sc, co, P("head_low"), tuple(hc + V(-16, 56, -24)), tuple(hc), 50)
        ec = V(0, 44, EYE_Z)
        shoot(sc, co, P("eye_close"), tuple(ec + V(-2.0, 22, 1.0)), tuple(ec), 50)
        if has and "roar" in bpy.data.actions:
            set_action(arm, "roar", ACT_RELEASE.get("roar", 20) + 8)
            hc2 = bone_w(arm, "mouth")
            shoot(sc, co, P("mouth_open_close"), tuple(hc2 + V(-14, 52, 6)), tuple(hc2 + V(0, -4, 0)), 50)
            shoot(sc, co, P("mouth_open_full"), (-150, 190, 50), (0, 0, 32), 35)
        set_action(arm, None, 0)
        shoot(sc, co, P("rest_front"), (0, 270, 40), (0, 0, 34), 35)
        shoot(sc, co, P("hand_close"), (-95, 75, 18), (-55, 28, 4), 40)
        shoot(sc, co, P("bel_yan"), (-120, -10, 22), (0, -6, 14), 45)
        shoot(sc, co, P("bel_arka"), (-60, -110, 40), (0, -6, 14), 45)
    if only in (None, "anims"):
        for name, act in sorted(bpy.data.actions.items()):
            if name.startswith("Jubi") or name.startswith("Key"):
                continue
            n = int(act.frame_range[1])
            fr = sorted(set([0, n // 5, 2 * n // 5, 3 * n // 5, 4 * n // 5, n]))
            ri = ACT_RELEASE.get(name)
            if ri is not None and ri not in fr:
                fr = sorted(fr[:-2] + [ri, n]) if len(fr) > 5 else sorted(fr + [ri])
            for f in fr:
                set_action(arm, name, f)
                if name in ("walk", "run", "leap", "turn_l", "turn_r", "hit", "charge", "stomp"):
                    shoot(sc, co, P("a_%s_%03d" % (name, f)), (280, 30, 40), (0, 0, 32), 35)
                else:
                    shoot(sc, co, P("a_%s_%03d" % (name, f)), (-200, 220, 66), (0, 0, 34), 35)
    print("JB_RENDER_OK")


# ====================================================================== sayfalar (PIL)
def compose():
    from PIL import Image, ImageDraw
    os.makedirs(SHOTS, exist_ok=True)
    ip = os.path.join(OUT_GLB, "jubi_info.json")
    info = json.load(open(ip, encoding="utf8")) if os.path.exists(ip) else {"actions": {}}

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
    sheet("jubi_%s_govde" % VER, [
        (F("vid/storm/hi_13.jpg"), R("storm_front"), "Storm 4 onden: genis bas, tek goz, enli disli agiz, yana acik kollar", "onden alcak (ayni aci)"),
        (F("wiki/Ten-Tails__Juubi_NXB.png"), R("front"), "NXB onden: camelik, eller yerde, gogus loblari, yelpaze kuyruk", "onden"),
        (F("vid/storm/hi_22.jpg"), R("q34_back"), "Storm 4 arka 3/4: sirt dikenleri, kambur, yassi kuyruklar", "arka 3/4"),
        (F("wiki/Ten-Tails__Juubi_revived.png"), R("back"), "anime: on kuyruk yelpaze, damarli", "arka"),
        (F("wiki/Ten-Tails__Ten-Tails_emerges.png"), R("q34"), "anime 3/4: dikey agiz, goz, dikenler, kollar", "3/4"),
        (F("wiki/Ten-Tails__Jubi_vs._Kurama&Gyuki.png"), R("side"), "anime yan: kambur, bas one, kol yere", "yan"),
    ])
    sheet("jubi_%s_yuz" % VER, [
        (F("vid/storm/hi_13.jpg"), R("head_front"), "Storm 4: goz ortada, agiz enli, dikey ince disler", "bas onden"),
        (F("wiki/Ten-Tails__Ten-Tails_emerges.png"), R("mouth_open_close"), "acik agiz: dikey oval, cevresi uzun sivri disler", "kukreme"),
        (F("wiki/Rinne_Sharingan.png"), R("eye_close"), "Rinne Sharingan: 3 halka x 3 tomoe", "goz yakin"),
        (F("wiki/Ten-Tails__Bijudama_flick.png"), R("head_34"), "goz cevresi capraz koyu cizgiler, catlaklar", "bas 3/4"),
        (F("wiki/Ten-Tails__Juubi_NXB.png"), R("head_side"), "NXB: tepe dikenleri, agiz", "bas yan"),
    ])
    lbp = os.path.join(REN, "tail_labels.json")
    if os.path.exists(lbp):
        labels = json.load(open(lbp))
        W_, H_ = 900, 675
        views = [v for v in ("back", "top", "q34", "q34_back") if v in labels]
        sh = Image.new("RGB", (W_ * 2, (H_ + 30) * ((len(views) + 1) // 2) + 24), (16, 16, 16)); d = ImageDraw.Draw(sh)
        for i, v in enumerate(views):
            x0 = (i % 2) * W_; y0 = (i // 2) * (H_ + 30)
            im = Image.open(R(v)).convert("RGB").resize((W_, H_))
            dd = ImageDraw.Draw(im)
            for k, t in enumerate(TAILS):
                u, w_ = labels[v][t]
                cx, cy = u * W_, w_ * H_
                dd.ellipse((cx - 15, cy - 15, cx + 15, cy + 15), fill=(255, 220, 0), outline=(0, 0, 0), width=2)
                dd.text((cx - (7 if k == 9 else 4), cy - 7), str(k + 1), fill=(0, 0, 0))
            sh.paste(im, (x0, y0 + 30))
            d.text((x0 + 6, y0 + 8), "MODEL %s %s: 10 KUYRUK - sari numaralar 1-10 her kuyrugun 10. eklemi (soldan saga)" % (VER, v), fill=(255, 255, 255))
        d.text((6, sh.height - 18), "  ".join("%d=%s(%+d)" % (k + 1, t, round(FAN[k])) for k, t in enumerate(TAILS)), fill=(255, 220, 0))
        save(sh, "jubi_%s_kuyruk_sayisi" % VER)
    grid("jubi_%s_acilar" % VER, [(R(n), n) for n in ("front", "side", "back", "q34", "q34_back", "q34_low", "top", "storm_front", "rest_front",
                                                   "head_front", "head_34", "head_side", "head_low", "mouth_open_close", "mouth_open_full", "eye_close",
                                                   "hand_close")])
    if os.environ.get("JB_SHEETS_ANIM", "1") == "1" and info.get("actions"):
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
            grid("jubi_aksiyon_%02d" % (i // 4 + 1), files, cols=6, w=360, h=270)


if __name__ == "__main__":
    if not HAVE_BPY:
        compose()
    else:
        argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["build"]
        if argv[0] == "build":
            build()
        elif argv[0] == "render":
            render(argv[1] if len(argv) > 1 else None)
