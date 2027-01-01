"""Shukaku (Ichibi, Bir Kuyruk) - kaynaktan, sifirdan Blender modeli + iskelet + aksiyonlar.

Kaynaklar refs/shukaku/ (Narutopedia: Full_Shukaku_Gaara, Shukaku_Contacts_Gaara, Shukaku, Gaara_lost_control,
Shukaku_Vs_Urashiki, Shukaku_and_young_Gaara, Shukaku's_Trick, Shukaku's_Tailed_Beast_Ball, Shukaku's_Wind_Release,
Shukaku_Struggling, Shukaku_defending_Gaara, Shukaku_Eye.svg, storm_*). Ortak tasarim (piksel olcumu, bas eni W = 1):
- dik duran kambur tanuki: govde armut / kubbe, en genis yer gobek (bel genisligi ~ boy), boyun yok, bas govdenin ust onune gomulu
- bas eni govde eninin ~0.33'u; goz arasi 0.5W, maske eni 0.76W (sivri uclari kulak dibine), burun gozun 0.27W alti,
  agiz 0.73W genis, gozun 0.39W alti; zikzak disler kum renginde; goz kucuk sari, dort koseli yildiz bebek + 4 nokta
- kulak: bas ust koselerinde kucuk sivri ucgen, ici lacivert; cok kalin kollar (on kol ust koldan kalin), 4 sivri parmak;
  kisa tiknaz bacaklar, 3 parmakli ayak
- kuyruk: govde boyundan uzun, kokte govde eninin ~0.45'i kalinlikta, ucuna bakan ust uste binen yaprak pullar
  (her pulda lacivert egri cizgi + nokta), arkadan yukari kalkip one kivrilir
- desen: lacivert, iki ucu sivri, catalli / kancali alev firca izleri + kucuk noktalar; gobekte yay + asagi sarkan cizgiler,
  alinda kivrik sarmallar, cene altinda koyu hilal
Calistir:  blender -b --python plan/blender/assets/shukaku.py -- build      (model + aksiyon + glb + .blend)
           blender -b --python plan/blender/assets/shukaku.py -- render     (.blend'den goruntuler)
           python plan/blender/assets/shukaku.py compose                    (kaynak | model sayfalari, PIL)
Eksenler: Blender Z yukari, on +Y, sag +X -> glTF/Godot +Y yukari, on -Z. 1 birim = 1 m. Bas tepesi ~47.3 m, kulak ucu ~49 m.
"""
import math, os, sys, random, json

ROOT_DIR = r"D:\Naruto 3D Game"
TMP = os.path.join(ROOT_DIR, "_tmp", "shukaku")
OUT_GLB = os.path.join(ROOT_DIR, "_tmp", "assets", "glb", "shukaku")
SHOTS = os.path.join(ROOT_DIR, "Ekran görüntüleri", "2026-12-17", "shukaku")
REFS = os.path.join(ROOT_DIR, "refs", "shukaku")
REN = os.path.join(TMP, "render")
BLEND = os.path.join(OUT_GLB, "shukaku.blend")
GLB = os.path.join(OUT_GLB, "shukaku.glb")
TEX = 2048
FPS = 30

# renkler (sRGB, kaynaktan goz damlasi: Full_Shukaku_Gaara gunduz, Shukaku_Vs_Urashiki)
C_BASE = (0.84, 0.73, 0.58)
C_LIGHT = (0.90, 0.81, 0.67)
C_DIRT = (0.62, 0.53, 0.42)
C_MARK = (0.19, 0.22, 0.46)
C_MARK_D = (0.11, 0.12, 0.28)
C_MASK = (0.07, 0.06, 0.08)
C_LINE = (0.34, 0.27, 0.21)
C_EARIN = (0.16, 0.18, 0.40)
C_MOUTH = (0.16, 0.08, 0.08)
C_NOSE = (0.10, 0.08, 0.10)
C_NOSE_HI = (0.42, 0.40, 0.48)
C_TEETH = (0.90, 0.82, 0.68)

# yuz olculeri (bas eni W = 12.6 m)
HEAD_C = (0.0, 8.5, 41.5)
HEAD_R = (6.8, 6.0, 5.9)
# v5 yuz (kaynak olcumu, bas eni W = 13.6: Shukaku's_Trick, Shukaku.png, Shukaku_Contacts_Gaara yakin kirpimlari):
#   goz arasi 0.43W, goz eni 0.16W badem (ic kose asagi, dis kose yukari = ofkeli), iris acikligin dikeyini doldurur;
#   maske = rakun maskesi: burun kopru ustunden iki yana, gozleri saran, dis ust kose kulak dibine sivri, dis alt kose
#   yanaga sivri; alt kenar burun kubbesinin ustunden kemerle gecer. Burun 0.13W yuvarlak ucgen, namlu ustunde.
#   Agiz 0.70W zikzak, koseler yukari kivrik. Kas cikintisi gozun ustunde, goz cukuru oyuk.
EYE_Z = 42.3
EYE_X = 2.95
EYE_W = 1.1               # badem yari eni
EYE_SLANT = (-0.10, 0.24) # ic / dis kose yuksekligi (goz merkezine gore)
EYE_UV = 2.4              # goz dokusunun kapsadigi kare (m)
EYE_UP, EYE_DN = 0.24, 0.66
IRIS = (0.05, -0.12, 0.46)  # merkez u, v, yaricap
MOUTH_W = 4.75            # agiz yari eni
MOUTH_Z0 = 37.2           # agiz orta yuksekligi
MOUTH_LIFT = 1.5          # koselerde yukari kalkis (sirintı)
MUZZLE_C, MUZZLE_R = (0.0, 13.9, 39.5), (3.3, 2.6, 2.1)
NOSE = (0.0, 16.0, 40.55)
NOSE_TRI = [(-1.0, 41.12), (1.0, 41.12), (0.0, 39.98)]    # on izdusum ucgeni (yuvarlatilir)
# maske sag yarisi: merkez alt -> alt kenar -> alt sivri uc -> dis kenar -> ust sivri uc -> ust kenar -> merkez ust
MASK_R = [(0, 41.2), (0.9, 41.08), (1.8, 40.9), (2.9, 40.8), (3.9, 40.65), (4.9, 39.95),
          (5.0, 41.2), (5.1, 42.5), (5.1, 43.8), (5.05, 45.5),
          (4.2, 44.1), (3.5, 43.6), (2.6, 43.25), (1.7, 43.0), (0.9, 42.85), (0, 42.8)]
MASK_TIPS = (5, 9)
BROW = [(0.9, 42.9), (2.0, 43.2), (3.2, 43.5), (4.2, 43.85)]
# kuyruk orta cizgisi (x = 0 duzleminde)
TAIL_PTS = [(0, -11.0, 10.5), (0, -22.0, 12.5), (0, -31.0, 19.0), (0, -37.0, 30.0), (0, -38.5, 42.0), (0, -35.0, 54.0),
            (0, -26.0, 63.0), (0, -15.0, 68.0), (0, -5.0, 67.0), (0, 1.0, 62.0), (0, 1.5, 57.0)]
N_TAIL = 12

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
    """agiz yarigi yari yuksekligi (dis sirasi burada)"""
    k = min(1.0, abs(x) / (MOUTH_W + 0.4))
    return 0.25 + 0.85 * (1 - k * k) ** 0.7


def eye_lids(u):
    """badem goz: u (-EYE_W ic .. +EYE_W dis) -> (alt kapak v, ust kapak v), goz merkezine gore metre"""
    t = max(-1.0, min(1.0, u / EYE_W))
    mid = EYE_SLANT[0] + (EYE_SLANT[1] - EYE_SLANT[0]) * (t + 1) / 2
    k = max(0.0, 1 - t * t)
    return mid - EYE_DN * k ** 0.65, mid + EYE_UP * k ** 0.75


def head_y(x, z, inset=0.0):
    """bas elipsoidinin on yuzeyi (y), yaklasik"""
    q = 1 - (x / HEAD_R[0]) ** 2 - ((z - HEAD_C[2]) / HEAD_R[2]) ** 2
    return HEAD_C[1] + HEAD_R[1] * math.sqrt(max(q, 0.0)) - inset


def smooth_poly(pts, keep, it=3):
    """Chaikin yumusatma (kapali); keep indeksli sivri uclar korunur"""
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


def mask_poly():
    """tam maske cokgeni (sol yari aynalanir), yumusatilmis"""
    n = len(MASK_R)
    right = [(x, z) for x, z in MASK_R]
    left = [(-x, z) for x, z in reversed(MASK_R)]
    pts = left[:-1] + right[:-1]       # merkez ust / alt tek kez
    keep = set()
    for ti in MASK_TIPS:
        keep.add(len(left) - 1 + ti - 0)          # sag uclar
        keep.add(n - 1 - ti)                      # sol uclar (aynalanmis)
    return smooth_poly(pts, keep, 3)


# ====================================================================== iskelet (dinlenme, on +Y, sag +X)
def rig_def():
    B = [("root", V(0, 0, 0), V(0, 4, 0), None),
         ("hips", V(0, 0, 10), V(0, 0, 20), "root"),
         ("spine", V(0, 0, 20), V(0, -0.5, 29), "hips"),
         ("chest", V(0, -0.5, 29), V(0, 0, 36.5), "spine"),
         ("neck", V(0, 1.0, 36.5), V(0, 4.0, 39.0), "chest"),
         ("head", V(0, 4.0, 39.0), V(0, 4.0, 47.0), "neck"),
         ("jaw", V(0, 6.5, 38.0), V(0, 13.5, 35.6), "head"),
         ("mouth", V(0, 13.6, 37.4), V(0, 15.6, 37.4), "head"),          # agiz cikisi: hava mermisi / bijudama
         ("head_top", V(0, 8.2, 47.3), V(0, 8.2, 49.3), "head"),         # binici (Gaara alin ustu)
         ("belly", V(0, 3.0, 13.0), V(0, 9.0, 13.0), "hips")]            # gobek sisirme (Renkudan)
    for s, sx in (("R", 1), ("L", -1)):
        def X(v):
            return V(v.x * sx, v.y, v.z)
        eb = V(5.0, 8.4, 45.6); em = V(6.0, 8.4, 47.0); et = V(6.9, 8.2, 48.6)
        B += [("ear.%s_1" % s, X(eb), X(em), "head"), ("ear.%s_2" % s, X(em), X(et), "ear.%s_1" % s)]
        sh = V(17.0, 0.0, 33.0); el = V(24.0, -1.5, 21.0); wr = V(25.5, 6.5, 8.6); kn = V(25.5, 11.6, 4.6)   # v4: kollar govdeden ayri (Contacts / Urashiki)
        B += [("clavicle." + s, X(V(3.0, 0.0, 35.0)), X(sh), "chest"),
              ("upper_arm." + s, X(sh), X(el), "clavicle." + s),
              ("forearm." + s, X(el), X(wr), "upper_arm." + s),
              ("hand." + s, X(wr), X(kn), "forearm." + s)]
        fd = V(0, 0.75, -0.62).normalized()
        for i, ox in enumerate((-3.3, -1.1, 1.1, 3.3)):
            dd = (fd + V(ox * 0.05, 0, 0)).normalized()
            base = kn + V(ox, -0.2 * abs(ox) / 3.3, 0.15)
            j1 = base + dd * 3.4
            j2 = j1 + dd * 3.2
            B += [("finger%d_1.%s" % (i + 1, s), X(base), X(j1), "hand." + s),
                  ("finger%d_2.%s" % (i + 1, s), X(j1), X(j2), "finger%d_1.%s" % (i + 1, s))]
        B += [("thigh." + s, X(V(9.0, 1.0, 9.5)), X(V(11.0, 6.0, 5.5)), "hips"),
              ("shin." + s, X(V(11.0, 6.0, 5.5)), X(V(11.0, 4.5, 2.2)), "thigh." + s),
              ("foot." + s, X(V(11.0, 4.5, 2.2)), X(V(11.0, 8.5, 1.0)), "shin." + s),
              ("toe." + s, X(V(11.0, 8.5, 1.0)), X(V(11.0, 11.5, 0.6)), "foot." + s)]
    # kuyruk zinciri: orta cizgi yay uzunluguna esit parcalar
    P, S, L = tail_centerline()
    prev = "hips"
    for k in range(N_TAIL):
        a = tail_point(P, S, L * k / N_TAIL); b = tail_point(P, S, L * (k + 1) / N_TAIL)
        nm = "tail_%02d" % (k + 1)
        B.append((nm, a, b, prev)); prev = nm
    return B


def tail_centerline():
    P = G.catmull([V(*p) for p in TAIL_PTS], 24)
    S = [0.0]
    for i in range(1, len(P)):
        S.append(S[-1] + (P[i] - P[i - 1]).length)
    return P, S, S[-1]


def tail_point(P, S, s):
    s = max(0.0, min(S[-1], s))
    for i in range(1, len(S)):
        if S[i] >= s:
            t = (s - S[i - 1]) / max(1e-9, S[i] - S[i - 1])
            return P[i - 1].lerp(P[i], t)
    return P[-1].copy()


def tail_tangent(P, S, s):
    a = tail_point(P, S, s - 0.3); b = tail_point(P, S, s + 0.3)
    return (b - a).normalized()


def tail_radius(k):
    """k = s / L. kok 7.2, en kalin 8.2 (k=0.22), uca dogru incelir"""
    if k < 0.28:
        return 9.0 + 2.6 * math.sin(k / 0.28 * math.pi / 2)
    u = (k - 0.28) / 0.72
    return max(0.25, 11.6 * (1 - 0.97 * u ** 1.8))


# ====================================================================== yuksek parcalar (govde birlesimi icin)
def build_high(bdef, col):
    bone = {b[0]: b for b in bdef}
    H = lambda n: bone[n][1]
    T = lambda n: bone[n][2]
    parts = []

    def add(o, bones, fall=3.0):
        parts.append((o, bones, fall))
        return o
    # govde: armut kubbe (en genis gobek), ust sirtta kambur
    tz = [2.2, 5.0, 9.0, 13.5, 19.0, 25.0, 30.5, 35.0, 39.5, 43.5, 46.3]
    trx = [11.0, 16.0, 18.6, 19.3, 19.0, 18.2, 17.4, 16.0, 13.2, 8.6, 3.5]
    tryy = [9.5, 13.6, 15.6, 16.2, 15.8, 15.0, 14.2, 13.0, 11.0, 8.0, 3.5]
    tyc = [0.6, 1.2, 1.6, 1.8, 1.4, 0.6, -0.4, -1.2, -1.8, -2.2, -2.2]
    add(G.tube("hp_torso", [V(0, y, z) for y, z in zip(tyc, tz)], list(zip(trx, tryy)), ring=48, sub=5, col=col, cap0=0.9, cap1=0.6),
        ["hips", "spine", "chest"], 5.0)
    # bas: yuvarlak tanuki basi + kisa burun + yanaklar + cene
    hc = V(*HEAD_C)
    add(G.ellipsoid("hp_head", hc, HEAD_R, col=col, seg=48), ["head"], 3.0)
    # v5 namlu: belirgin kabarik burun-agiz kubbesi + gozler arasindan alna cikan kopru (Shukaku's_Trick, Shukaku.png 3/4)
    add(G.ellipsoid("hp_muzzle", V(*MUZZLE_C), MUZZLE_R, col=col, seg=40), ["head"], 3.0)
    add(G.ellipsoid("hp_bridge", V(0, 13.6, 41.5), (1.6, 1.5, 1.7), col=col, seg=28), ["head"], 3.0)
    # burun: yuvarlak ucgen (ust genis, alt sivri), namlunun on-ust ucunda
    nose = G.ellipsoid("hp_nose", V(*NOSE), (1.0, 0.62, 0.6), col=col, seg=28)
    for v in nose.data.vertices:
        t = min(1.0, max(0.0, (NOSE[2] + 0.2 - v.co.z) / 0.8))
        v.co.x *= 1.0 - 0.55 * t
    add(nose, ["head"], 3.0)
    # kas cikintisi: gozun ustunde, ice-asagi egik (ofkeli bakis)
    for sx in (1, -1):
        bp = [V(sx * bx, head_y(bx, bz, 0.12), bz) for bx, bz in BROW]
        add(G.tube("hp_brow%d" % sx, bp, [(0.42, 0.45), (0.58, 0.62), (0.58, 0.62), (0.38, 0.42)], ref=V(0, 0, 1), ring=20, sub=4,
                   col=col, cap0=0.8, cap1=0.8), ["head"], 3.0)
    for sx in (1, -1):
        add(G.ellipsoid("hp_cheek%d" % sx, V(3.9 * sx, 10.4, 38.4), (3.7, 3.4, 3.2), col=col, seg=32), ["head"], 3.0)
        add(G.ellipsoid("hp_jowl%d" % sx, V(4.0 * sx, 9.8, 36.0), (3.4, 3.0, 2.2), col=col, seg=28), ["jaw", "head"], 3.0)
    add(G.ellipsoid("hp_chin", V(0, 11.5, 35.6), (4.2, 3.0, 1.8), col=col, seg=32), ["jaw"], 3.0)
    # kulaklar: yassi ucgen koni (on yuz one-disa bakar)
    for s, sx in (("R", 1), ("L", -1)):
        b0 = H("ear.%s_1" % s); m_ = T("ear.%s_1" % s); t_ = T("ear.%s_2" % s)
        add(G.tube("hp_ear" + s, [b0 + V(-0.3 * sx, 0, -0.9), b0, m_, t_], [(3.0, 0.85), (2.8, 0.8), (1.6, 0.6), (0.15, 0.12)],
                   ref=V(sx * 0.35, 1, 0.0), ring=16, sub=4, col=col, cap0=0.5, cap1=0.3), ["ear.%s_1" % s, "ear.%s_2" % s], 1.0)
    # omuz / kollar / eller (on kol ust koldan kalin: Shukaku_Vs_Urashiki)
    for s, sx in (("R", 1), ("L", -1)):
        add(G.ellipsoid("hp_shoulder" + s, V(16.0 * sx, -0.5, 31.5), (8.6, 8.8, 8.8), col=col, seg=32), ["clavicle." + s, "upper_arm." + s], 4.0)
        a, b_ = H("upper_arm." + s), T("upper_arm." + s); d = (b_ - a).normalized()
        add(G.tube("hp_uarm" + s, [a - d * 1.0, a + d * 4.5, a + d * 9.5, b_ + d * 0.8], [(8.0, 8.0), (7.4, 7.2), (6.5, 6.3), (6.0, 5.8)],
                   ref=V(0, 1, 0), ring=28, col=col), ["upper_arm." + s], 3.0)
        a, b_ = H("forearm." + s), T("forearm." + s); d = (b_ - a).normalized()
        add(G.tube("hp_farm" + s, [a - d * 0.8, a + d * 4.0, a + d * 9.0, b_ + d * 0.6], [(6.0, 6.0), (7.2, 6.8), (6.6, 6.2), (5.2, 4.6)],
                   ref=V(0, 1, 0), ring=28, col=col), ["forearm." + s], 3.0)
        a, b_ = H("hand." + s), T("hand." + s); d = (b_ - a).normalized()
        add(G.tube("hp_hand" + s, [a - d * 0.5, a + d * 2.5, b_ + d * 0.6], [(5.0, 4.0), (5.8, 3.6), (6.0, 3.0)], ref=V(1, 0, 0), ring=24, col=col,
                   cap1=0.5), ["hand." + s], 2.0)
        for i in range(1, 5):
            n1 = "finger%d_1.%s" % (i, s); n2 = "finger%d_2.%s" % (i, s)
            a, m_, b_ = H(n1), T(n1), T(n2)
            d = (b_ - a).normalized()
            r0 = 1.85 if i in (2, 3) else 1.65
            add(G.tube("hp_" + n1, [a - d * 0.8, a + d * 1.5, m_, m_ + d * 1.6, b_ - d * 0.2, b_ + V(0, 0, -0.35)],
                       [(r0, r0 * 0.9), (r0 * 1.02, r0 * 0.9), (r0 * 0.9, r0 * 0.8), (r0 * 0.66, r0 * 0.58), (r0 * 0.28, r0 * 0.24), (0.06, 0.06)],
                       ref=V(1, 0, 0), ring=14, sub=3, col=col, cap1=0.2), [n1, n2], 1.0)
        # bacak: kisa tiknaz, kalin baldir (gobek alti)
        a, b_ = H("thigh." + s), T("thigh." + s); d = (b_ - a).normalized()
        add(G.tube("hp_thigh" + s, [a - d * 1.0, a + d * 3.0, b_ + d * 0.5], [(6.2, 6.2), (5.6, 5.3), (4.4, 4.2)], ref=V(1, 0, 0), ring=28, col=col),
            ["thigh." + s], 3.0)
        a, b_ = H("shin." + s), T("shin." + s); d = (b_ - a).normalized()
        add(G.tube("hp_shin" + s, [a - d * 0.6, a + d * 1.8, b_ + d * 0.3], [(4.2, 4.0), (3.7, 3.6), (3.2, 3.1)], ref=V(1, 0, 0), ring=24, col=col),
            ["shin." + s], 2.0)
        fx = H("foot." + s).x
        add(G.tube("hp_foot" + s, [V(fx, 2.2, 1.6), V(fx, 4.6, 1.7), V(fx, 7.4, 1.3), V(fx, 9.0, 1.0)], [(3.0, 1.7), (3.6, 1.8), (3.9, 1.4), (3.6, 1.0)],
                   ref=V(1, 0, 0), ring=24, col=col, cap0=0.9, cap1=0.4), ["foot." + s], 2.0)
        for i, ox in enumerate((-2.1, 0.0, 2.1)):
            bx = fx + ox * sx
            add(G.tube("hp_toe%d%s" % (i, s), [V(bx, 8.2, 1.15), V(bx, 9.8, 1.0), V(bx + ox * 0.08 * sx, 11.2, 0.75), V(bx + ox * 0.1 * sx, 12.4, 0.3)],
                       [(1.05, 0.95), (1.0, 0.9), (0.62, 0.55), (0.08, 0.08)], ref=V(1, 0, 0), ring=12, sub=3, col=col, cap1=0.2), ["toe." + s], 1.0)
    return parts


# ====================================================================== govde: birlesim -> voksel -> agiz oyugu -> sadelestir -> UV
def mouth_cutter(bvh, col):
    """agiz oyugu: yuz yuzeyinden iceri giren egri tup (kesit elips: dikey mouth_hz, derinlik 3.6)"""
    pts, rads = [], []
    n = 15
    for i in range(n):
        x = -MOUTH_W - 0.5 + (2 * MOUTH_W + 1.0) * i / (n - 1)
        z = mouth_zc(x)
        hit = bvh.ray_cast(V(x, 40, z), V(0, -1, 0), 60)
        y = hit[0].y if hit[0] else 13.0
        pts.append(V(x, y - 0.7, z))
        rads.append((max(0.3, mouth_hz(x)), 2.1))
    return G.tube("cut_mouth", pts, rads, ref=V(0, 0, 1), ring=24, sub=3, col=col, cap0=0.9, cap1=0.9)


def make_body(parts, hcol, gcol):
    bm = bmesh.new()
    for o, _, _ in parts:
        bm.from_mesh(o.data)
    uni = G.obj_from_bm("sh_union", bm, (), hcol)
    mr = uni.modifiers.new("rm", 'REMESH'); mr.mode = 'VOXEL'; mr.voxel_size = 0.2; mr.adaptivity = 0.0
    ms = uni.modifiers.new("sm", 'SMOOTH'); ms.factor = 0.5; ms.iterations = 5
    G.apply_mods(uni)
    print('SHK remesh tris', len(uni.data.polygons))
    bvh_pre = BVHTree.FromObject(uni, bpy.context.evaluated_depsgraph_get())
    pc = bpy.data.objects.new('_precut', uni.data.copy()); hcol.objects.link(pc)
    cut = mouth_cutter(bvh_pre, hcol)
    # goz cukurlari: yuzey normaline hizali basik elipsoid (derinlik ~0.35 m), agiz kesicisiyle tek nesne
    bmc = bmesh.new(); bmc.from_mesh(cut.data)
    for sx in (1, -1):
        h = bvh_pre.ray_cast(V(EYE_X * sx, 40, EYE_Z), V(0, -1, 0), 60)
        p, n = h[0], h[1].normalized()
        X = V(sx, 0, 0); X = (X - n * X.dot(n)).normalized()
        ang = math.atan2(EYE_SLANT[1] - EYE_SLANT[0], 2 * EYE_W)
        Up = (V(0, 0, 1) - n * n.z).normalized()
        X = (X * math.cos(ang) + Up * math.sin(ang)).normalized()
        Zt = X.cross(n).normalized()
        rot = Matrix((X, n, Zt)).transposed().to_quaternion()
        e = G.ellipsoid("cut_eye", p + n * 0.2 - Up * 0.1, (1.35, 0.55, 0.78), col=hcol, seg=32, rot=rot)
        bmc.from_mesh(e.data); bpy.data.objects.remove(e)
    bmc.to_mesh(cut.data); bmc.free()
    mc = cut.modifiers.new('rm', 'REMESH'); mc.mode = 'VOXEL'; mc.voxel_size = 0.1
    G.apply_mods(cut)
    print('SHK cutter', len(cut.data.polygons))
    md = uni.modifiers.new("b", 'BOOLEAN'); md.object = cut; md.operation = 'DIFFERENCE'; md.solver = 'EXACT'
    G.apply_mods(uni)
    print('SHK bool tris', len(uni.data.polygons), 'cut verts', len(cut.data.vertices))
    bpy.data.objects.remove(cut)
    bmn = bmesh.new(); bmn.from_mesh(uni.data)                  # kesim sonrasi ters donmus ucgen kalmasin
    bmesh.ops.recalc_face_normals(bmn, faces=bmn.faces); bmn.to_mesh(uni.data); bmn.free()
    nt = sum(len(p.vertices) - 2 for p in uni.data.polygons)
    print("SHK union tris", nt)
    body = bpy.data.objects.new("Shukaku_body", uni.data.copy()); gcol.objects.link(body)
    md = body.modifiers.new("dec", 'DECIMATE'); md.ratio = 62000.0 / nt; md.use_symmetry = True; md.symmetry_axis = 'X'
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
    print("SHK body tris", len(body.data.polygons))
    return body, bvh_pre


def bake_geo(body):
    """govdenin kendi UV'sine: nesne uzayi konum + normal (float) + AO. Boyama numpy'de 3B konumdan yapilir."""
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
        img = bpy.data.images.new("shk_" + key, TEX, TEX, alpha=True, float_buffer=True)
        img.colorspace_settings.name = 'Non-Color'
        img.pixels.foreach_set(np.full(TEX * TEX * 4, -9999.0, dtype=np.float32))
        tim.image = img; N.active = tim
        for l in list(em.inputs[0].links):
            L.remove(l)
        L.new(geo.outputs[sock], em.inputs[0])
        bpy.ops.object.bake(type='EMIT', margin=6, margin_type='EXTEND')
        a = np.empty(TEX * TEX * 4, dtype=np.float32); img.pixels.foreach_get(a)
        out[key] = a.reshape(TEX, TEX, 4)[..., :3].copy()
        print("SHK bake", key)
    img = bpy.data.images.new("shk_ao", TEX, TEX, alpha=False, float_buffer=True)
    img.colorspace_settings.name = 'Non-Color'
    tim.image = img; N.active = tim
    sc.cycles.samples = 24
    bpy.ops.object.bake(type='AO', margin=6)
    a = np.empty(TEX * TEX * 4, dtype=np.float32); img.pixels.foreach_get(a)
    out["ao"] = a.reshape(TEX, TEX, 4)[..., 0].copy()
    print("SHK bake ao")
    for o in hidden:
        o.hide_render = False
    return out


# ---------------------------------------------------------------------- numpy boyama yardimcilari
def vnoise(P, scale, seed=0):
    """3B deger gurultusu (0..1), P (N,3)"""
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


def poly_dist(px, py, poly, wfun):
    """2B noktalar -> cokgen cizgiye uzaklik ve o noktadaki yari en. poly: [(x,y)], wfun(t) t in 0..1"""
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


def flame_stroke(rnd, L, W):
    """kaynaktaki alev firca izi: iki ucu sivri egri ana cizgi + 0-2 catal + uc kancasi. (x yanal, y akis yonu)"""
    pts = []
    n = 14
    bend = rnd.uniform(-0.9, 0.9)
    wav = rnd.uniform(0.15, 0.4) * rnd.choice((-1, 1))
    hook = rnd.random() < 0.45
    for i in range(n + 1):
        t = i / n
        y = (t - 0.5) * L
        x = L * (bend * 0.12 * (t - 0.5) ** 2 * 4 + wav * 0.12 * math.sin(t * math.pi * 2))
        pts.append((x, y))
    if hook:   # ucta kanca: son noktadan geri kivrilir
        x0, y0 = pts[-1]
        sg = rnd.choice((-1, 1))
        for k in range(1, 6):
            a = k / 5 * math.pi * 0.9
            pts.append((x0 + sg * L * 0.11 * (1 - math.cos(a)), y0 + L * 0.1 * math.sin(a) - L * 0.02 * k))
    strokes = [(pts, W)]
    for c in range(rnd.choice((0, 1, 1, 2))):
        t0 = rnd.uniform(0.3, 0.65)
        i0 = int(t0 * n)
        bx, by = pts[i0]
        ang = math.radians(rnd.uniform(28, 55)) * rnd.choice((-1, 1))
        ln = L * rnd.uniform(0.28, 0.45)
        br = []
        for k in range(7):
            t = k / 6
            a = ang * (1 + 0.5 * t)
            br.append((bx + math.sin(a) * ln * t, by + math.cos(a) * ln * t))
        strokes.append((br, W * 0.7))
    dots = []
    if rnd.random() < 0.6:
        t = rnd.choice((0.0, 1.0))
        bx, by = pts[0] if t == 0 else pts[n]
        dots.append((bx + rnd.uniform(-0.25, 0.25) * L, by + (0.16 if t else -0.16) * L, W * rnd.uniform(0.7, 1.0)))
    return strokes, dots


def spiral_stroke(r0, turns, W):
    pts = []
    n = int(28 * turns)
    for i in range(n + 1):
        t = i / n
        a = t * turns * 2 * math.pi
        r = r0 * (0.15 + 0.85 * t)
        pts.append((r * math.cos(a), r * math.sin(a)))
    return [(pts, W)], []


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
        self.mark = np.zeros(len(self.P))         # 0..1 desen
        self.dark = np.zeros(len(self.P))         # 0..1 desen koyu cekirdek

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

    def stamp(self, p, n, up, strokes, dots, depth=2.5, val=1.0, field="mark", taper=0.8):
        """tegetsel duzlemde (x = up x n, y = up) firca izlerini isle"""
        np = self.np
        n = Vector(n).normalized()
        y_ = Vector(up) - n * Vector(up).dot(n)
        if y_.length < 1e-4:
            y_ = Vector((0, 1, 0)) - n * n.y
        y_.normalize(); x_ = y_.cross(n)
        R = 0
        for pts, W in strokes:
            for q in pts:
                R = max(R, math.hypot(q[0], q[1]) + W)
        for q in dots:
            R = max(R, math.hypot(q[0], q[1]) + q[2])
        ids = self.near(p, R + depth)
        if len(ids) == 0:
            return
        d = self.P[ids] - np.array(p)
        h = d @ np.array(n)
        face = self.N[ids] @ np.array(n)
        keep = (np.abs(h) < depth) & (face > 0.25)
        ids = ids[keep]; d = d[keep]
        if len(ids) == 0:
            return
        px = d @ np.array(x_); py = d @ np.array(y_)
        acc = np.zeros(len(ids))
        for pts, W in strokes:
            dist, hw = poly_dist(px, py, pts, lambda t: W * np.sin(np.pi * np.clip(t, 0, 1)) ** taper)
            a = np.clip((hw - dist) / 0.06 + 0.5, 0, 1) * (hw > 0.02)
            acc = np.maximum(acc, a)
        for (cx, cy, r) in dots:
            dist = np.hypot(px - cx, py - cy)
            acc = np.maximum(acc, np.clip((r - dist) / 0.06 + 0.5, 0, 1))
        arr = getattr(self, field)
        arr[ids] = np.maximum(arr[ids], acc * val)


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


def paint_body(geo, bdef, bvh_pre):
    import numpy as np
    pos, nrm, ao = geo["pos"], geo["nrm"], geo["ao"]
    valid = pos[..., 0] > -9000
    pt = Painter(pos, nrm, valid)
    P, Nn = pt.P, pt.N
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    rnd = random.Random(11)
    bone = {b[0]: b for b in bdef}
    # --- bolgeler
    hc = np.array(HEAD_C)
    dh = (P - hc) / np.array([HEAD_R[0] + 1.5, HEAD_R[1] + 3.5, HEAD_R[2] + 1.0])
    head_zone = (np.sum(dh * dh, 1) < 1.0) & (z > 34.5)
    face_front = head_zone & (y > 9.0) & (Nn[:, 1] > 0.12)
    socket = ((np.abs(x) - EYE_X) / 1.6) ** 2 + ((z - EYE_Z) / 0.95) ** 2 < 1.0    # goz cukuru duvarlari (normal yukari / geri bakar)
    mask_front = head_zone & (y > 9.0) & ((Nn[:, 1] > -0.05) | socket)      # maske uclari bas yanina / kulak dibine kadar
    xa = np.abs(x)
    # maske (on izdusum)
    poly = mask_poly()
    hidx = np.nonzero(head_zone)[0]
    hx, hz_ = x[hidx], z[hidx]

    def sdist(pl):
        d_, _ = poly_dist(hx, hz_, pl + [pl[0]], lambda t: t)
        out = np.full(len(P), -9.0)
        out[hidx] = np.where(in_poly(hx, hz_, pl), d_, -d_)
        return out
    msd = sdist(poly)                                          # isaretli uzaklik (iceride +)
    mask_a = mask_front * np.clip(msd / 0.07 + 0.5, 0, 1)       # yumusak kenar (merdiven yok)
    mask = mask_a > 0.5
    # agiz oyugu ici: on yuzey (kesimden onceki) gerisinde kalan noktalar
    mouth = np.zeros(len(P), dtype=bool)
    win = (xa < MOUTH_W + 0.8) & (np.abs(z - (MOUTH_Z0 + MOUTH_LIFT * (x / MOUTH_W) ** 2)) < 2.0) & (y > 8)
    for i in np.nonzero(win)[0]:
        h = bvh_pre.ray_cast(Vector((x[i], 40.0, z[i])), Vector((0, -1, 0)), 60)
        if h[0] is not None and y[i] < h[0].y - 0.35:
            mouth[i] = True
    # burun ucu
    ntri = smooth_poly(NOSE_TRI, set(), 3)
    nsd = sdist(ntri)
    nose_zone = (y > NOSE[1] - 0.55) & (Nn[:, 1] > -0.3) & (np.abs(z - NOSE[2]) < 1.2)
    nose_a = nose_zone * np.clip(nsd / 0.05 + 0.5, 0, 1)
    nose = nose_a > 0.5
    # burun parlamasi (Shukaku's_Trick: ust ortada acik leke)
    nh = ((x / 0.42) ** 2 + ((z - (NOSE[2] + 0.36)) / 0.13) ** 2 < 1.0) & nose_zone & (Nn[:, 1] > 0.5)
    # kulak ici (on yuz)
    earin = np.zeros(len(P), dtype=bool)
    for s in ("R", "L"):
        a = np.array(bone["ear.%s_1" % s][1]); b = np.array(bone["ear.%s_2" % s][2])
        ab = b - a; t = np.clip(((P - a) @ ab) / (ab @ ab), 0, 1)
        q = a + t[:, None] * ab
        dist = np.linalg.norm(P - q, axis=1)
        hw = 1.85 * (1 - t) ** 0.9
        earin |= (dist < hw) & (z > a[2] - 0.2) & (Nn[:, 1] > 0.3) & (t > 0.05)
    # agizlik (namlu) acik ton
    dm = (P - np.array(MUZZLE_C) - np.array([0, 0, -0.3])) / (np.array(MUZZLE_R) + np.array([1.0, 0.9, 0.9]))
    muzzle = (np.sum(dm * dm, 1) < 1.0) & (Nn[:, 1] > 0.15) & ~mask
    # yuz cizgileri (C_LINE): kas ustu kirisik, namlu-yanak siniri (agiz kosesine kivrilir), agiz kosesi yukari kivrim
    fline = np.zeros(len(P))

    def fstroke(pl, w, zone):
        dist, hw = poly_dist(hx, hz_, pl, lambda t: w * np.sin(np.pi * np.clip(t, 0, 1)) ** 0.5 + 0.015)
        out = np.zeros(len(P))
        out[hidx] = zone[hidx] * np.clip((hw - dist) / 0.05 + 0.5, 0, 1)
        return out
    for sx in (1, -1):
        brow_l = [(sx * bx, bz + 0.38) for bx, bz in [(0.5, 42.88), (1.7, 43.0), (2.6, 43.25), (3.5, 43.6), (4.1, 44.05)]]
        fline = np.maximum(fline, fstroke(brow_l, 0.06, face_front & ~mask))
        cheek = [(sx * 4.9, 39.95), (sx * 5.0, 39.3), (sx * (MOUTH_W + 0.1), mouth_zc(MOUTH_W) + 0.1)]
        fline = np.maximum(fline, fstroke(cheek, 0.08, face_front & ~mask))
        cx_, cz_ = MOUTH_W + 0.15, mouth_zc(MOUTH_W)
        curl = [(sx * (cx_ - 0.1), cz_ - 0.05), (sx * (cx_ + 0.35), cz_ + 0.3), (sx * (cx_ + 0.45), cz_ + 0.85)]
        fline = np.maximum(fline, fstroke(curl, 0.11, face_front & ~mask))
    sole = (z < 1.3) & (Nn[:, 2] < -0.3)
    # --- desen: gobek yayi + sarkan cizgiler (Shukaku_Contacts_Gaara, Full_Shukaku_Gaara, young_Gaara)
    front = (Nn[:, 1] > 0.3) & (y > 2) & ~head_zone
    arcz = 20.5 - 6.0 * (x / 17.0) ** 2
    pt.mark = np.maximum(pt.mark, front * (xa < 16.5) * np.clip((0.32 - np.abs(z - arcz)) / 0.06 + 0.5, 0, 1))
    for i in range(15):
        sx_ = -15.0 + 30.0 * i / 14 + rnd.uniform(-0.5, 0.5)
        L = rnd.uniform(3.0, 6.5) * (1 - 0.35 * abs(sx_) / 15)
        z0 = 20.5 - 6.0 * (sx_ / 17.0) ** 2
        cur = rnd.uniform(-0.5, 0.5)
        line = [(sx_ + cur * (t / 8) ** 2 * 1.5, z0 - L * t / 8) for t in range(9)]
        dist, hw = poly_dist(x, z, line, lambda t: 0.42 * (1 - t) ** 0.8 + 0.02)
        pt.mark = np.maximum(pt.mark, front * np.clip((hw - dist) / 0.06 + 0.5, 0, 1) * (hw > 0.03))
    # cene alti koyu hilal (Shukaku_and_young_Gaara)
    cres = [(-6.2 + 12.4 * t / 16, 33.4 - 2.0 * math.sin(math.pi * t / 16) + 0.7 * abs(t / 8 - 1) ** 2) for t in range(17)]
    dist, hw = poly_dist(x, z, cres, lambda t: 0.55 * np.sin(np.pi * t) ** 0.6 + 0.02)
    pt.dark = np.maximum(pt.dark, (Nn[:, 1] > 0.25) * (y > 6) * np.clip((hw - dist) / 0.06 + 0.5, 0, 1) * (hw > 0.04))
    # alin sarmallari (young_Gaara, Shukaku's_Tailed_Beast_Ball)
    for (fx, fz, r0, tr, sgn) in ((0.0, 46.0, 0.95, 1.6, 1), (2.3, 46.6, 0.8, 1.4, -1), (-2.3, 46.6, 0.8, 1.4, 1), (1.25, 45.0, 0.5, 1.2, -1),
                                  (-1.3, 44.95, 0.5, 1.2, 1), (3.5, 45.75, 0.45, 1.1, 1), (-3.5, 45.75, 0.45, 1.1, -1)):
        h = bvh_pre.ray_cast(Vector((fx, 40.0, fz)), Vector((0, -1, 0)), 60)
        if h[0] is None:
            continue
        st, dt_ = spiral_stroke(r0, tr, 0.14)
        st = [([(sgn * a, b) for a, b in s[0]], s[1]) for s in st]
        pt.stamp(h[0], h[1], (0, 0, 1), st, dt_, depth=1.5, taper=0.4)
    # alindan maskeye inen iki dalgali ince cizgi (Shukaku.png / Contacts: maske ortasina akar)
    for sx in (1, -1):
        wl = [(sx * (0.35 + 0.18 * math.sin(k * 1.3)), 44.9 - 0.32 * k) for k in range(6)]
        dist, hw = poly_dist(hx, hz_, wl, lambda t: 0.1 * np.sin(np.pi * np.clip(t * 0.9 + 0.1, 0, 1)) ** 0.5 + 0.02)
        acc = np.clip((hw - dist) / 0.05 + 0.5, 0, 1) * face_front[hidx]
        pt.mark[hidx] = np.maximum(pt.mark[hidx], acc)
    # --- govde alev bantlari (v4): kaynakta (Full_Shukaku_Gaara, Shukaku_Vs_Urashiki, Shukaku.png) uzun, dalgali, catalli
    #     lacivert damar/alev bantlari govdenin akisini izler (govdede yukari-yanlara, kolda / bacakta kemik boyunca).
    #     Yuzeyde akis cizgisi izlenir (adim adim tegetsel ilerle + yuzeye otur), sonra 3B cizgiye uzaklikla boyanir.
    limbs = []
    for s_ in ("R", "L"):
        for bn, r in (("upper_arm." + s_, 7.5), ("forearm." + s_, 7.0), ("thigh." + s_, 7.0), ("shin." + s_, 5.5), ("hand." + s_, 5.5)):
            limbs.append((np.array(bone[bn][1]), np.array(bone[bn][2]), r))
    excl = head_zone | sole | (front & (z < 21) & (z > 5) & (xa < 15.5))
    okpt = ~excl

    def flow(p, n, swirl):
        up = np.array([0.0, 0.0, 1.0])
        for a, b, r in limbs:
            ab = b - a; t = max(0.0, min(1.0, float((p - a) @ ab / (ab @ ab))))
            if np.linalg.norm(p - (a + ab * t)) < r:
                up = -ab / np.linalg.norm(ab); break
        else:
            # govdede: yukari + omuza dogru acilan yelpaze (yanlarda disa kivrilir)
            up = np.array([0.35 * np.sign(p[0]) * min(1.0, abs(p[0]) / 12.0), 0.0, 1.0])
        d = up - n * (up @ n)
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
        k = k0; step = 0.7; tr = 0.0
        while tr < length:
            n = Nn[k]
            d = flow(P[k], n, swirl + wave * math.sin(tr / length * math.pi * 2.2 + sgn))
            if d is None:
                break
            q = P[k] + d * step * sgn
            k2 = snap(q)
            if k2 is None or not okpt[k2]:
                break
            k = k2; tr += step
            pts.append(P[k].copy()); nrm.append(Nn[k].copy())
        return pts, nrm

    def band(pts, nrm, W, tag="mark"):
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
        hw = W * np.sin(np.pi * np.clip(bt, 0, 1)) ** 0.55 + 0.03
        face = np.sum(Nn[ids] * bn, 1) > 0.35
        acc = np.clip((hw - best) / 0.06 + 0.5, 0, 1) * face
        arr = getattr(pt, tag); arr[ids] = np.maximum(arr[ids], acc)

    cand = np.nonzero(okpt)[0]
    rng = np.random.default_rng(5); rng.shuffle(cand)
    seeds = []; MIN_D = 8.5
    for ci in cand[:60000]:
        p = P[ci]
        if all(np.sum((P[q] - p) ** 2) > MIN_D * MIN_D for q in seeds):
            seeds.append(ci)
    print("SHK bands", len(seeds))
    for ci in seeds:
        swirl = math.radians(rnd.uniform(-30, 30)); wave = rnd.uniform(0.25, 0.55)
        Lb = rnd.uniform(9.0, 17.0); W = rnd.uniform(0.42, 0.62)
        fw, fn = trace(ci, Lb * 0.55, swirl, wave, 1.0)
        bw, bnn = trace(ci, Lb * 0.45, swirl, wave, -1.0)
        pts = bw[::-1] + fw[1:]; nrm = bnn[::-1] + fn[1:]
        band(pts, nrm, W)
        # 1-2 catal: ana bandin ortasindan 30-50 derece ayrilan kisa kol (kaynaktaki alev dili)
        for f_ in range(rnd.choice((0, 1, 1, 2))):
            if len(pts) < 8:
                break
            m = rnd.randint(len(pts) // 3, 2 * len(pts) // 3)
            k0 = snap(pts[m])
            if k0 is None:
                continue
            sw2 = swirl + math.radians(rnd.uniform(30, 50)) * rnd.choice((-1, 1))
            fp, fnn = trace(k0, Lb * rnd.uniform(0.3, 0.45), sw2, wave * 0.5, 1.0)
            band(fp, fnn, W * 0.7)
        # uc noktasi (kaynakta bant ucunda damla)
        if rnd.random() < 0.4 and len(pts) > 3:
            e = pts[-1] + (pts[-1] - pts[-3]) * 0.9
            k1 = snap(e)
            if k1 is not None:
                ids = pt.near(P[k1], 1.2)
                dd = np.linalg.norm(P[ids] - P[k1], axis=1)
                pt.mark[ids] = np.maximum(pt.mark[ids], np.clip((W * 1.1 - dd) / 0.06 + 0.5, 0, 1) * (Nn[ids] @ Nn[k1] > 0.4))
    # --- renk birlestirme (sRGB)
    base = np.array(C_BASE)[None, :].repeat(len(P), 0)
    nz = vnoise(P, 0.11, 1) * 0.6 + vnoise(P, 0.37, 2) * 0.4
    base *= (0.95 + 0.1 * nz)[:, None]
    grain = vnoise(P, 3.1, 3)
    base *= (0.97 + 0.05 * grain)[:, None]
    dirt = np.clip((4.5 - z) / 4.0, 0, 1) * (0.5 + 0.5 * vnoise(P, 0.5, 4))
    base = base * (1 - dirt[:, None] * 0.45) + np.array(C_DIRT) * dirt[:, None] * 0.45
    base = np.where(muzzle[:, None], base * 0.6 + np.array(C_LIGHT) * 0.4, base)
    aov = ao.reshape(-1)[pt.idx]
    dbg = np.zeros((TEX * TEX, 4), dtype=np.float32); dbg[:, 3] = 1; dbg[pt.idx, 0] = aov; dbg[pt.idx, 1] = 1
    save_png(os.path.join(TMP, 'tex', 'dbg_ao_valid.png'), dbg.reshape(TEX, TEX, 4))
    t = np.clip((aov - 0.55) / 0.12, 0, 1)
    shade = 0.80 + 0.20 * t
    col = base * shade[:, None]
    m = np.clip(pt.mark, 0, 1)[:, None]
    mcol = np.array(C_MARK) * (0.92 + 0.12 * vnoise(P, 0.8, 6))[:, None]
    col = col * (1 - m) + mcol * m
    dk = np.clip(pt.dark, 0, 1)[:, None]
    col = col * (1 - dk) + np.array(C_MARK_D) * dk
    col = np.where(earin[:, None], np.array(C_EARIN), col)
    fl = np.clip(fline, 0, 1)[:, None]
    col = col * (1 - fl) + np.array(C_LINE) * fl
    ma = np.clip(mask_a, 0, 1)[:, None]
    col = col * (1 - ma) + np.array(C_MASK) * ma
    na = np.clip(nose_a, 0, 1)[:, None]
    col = col * (1 - na) + np.array(C_NOSE) * na
    col = np.where(nh[:, None], np.array(C_NOSE_HI), col)
    col = np.where(mouth[:, None], np.array(C_MOUTH), col)
    img = np.zeros((TEX * TEX, 4), dtype=np.float32); img[:, 3] = 1
    img[:, :3] = np.array(C_BASE)
    img[pt.idx, :3] = np.clip(col, 0, 1)
    p = os.path.join(TMP, "tex", "shukaku_body.png")
    save_png(p, img.reshape(TEX, TEX, 4))
    # gobek sisirme icin onden gobek agirlik verisi
    return p


def save_png(path, arr):
    """arr (H,W,4) sRGB 0..1 -> 8 bit PNG (Blender bayt goruntusu: piksel degerleri sRGB olarak saklanir)"""
    import numpy as np
    H_, W_ = arr.shape[:2]
    img = bpy.data.images.new(os.path.basename(path), W_, H_, alpha=True)
    img.pixels.foreach_set(arr.astype(np.float32).ravel())
    img.filepath_raw = path; img.file_format = 'PNG'; img.save()
    bpy.data.images.remove(img)


def mat_img(name, path, rough=0.9, alpha=False):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = rough
    b.inputs["Specular IOR Level"].default_value = 0.12
    im = bpy.data.images.load(path, check_existing=True)
    n = nt.nodes.new("ShaderNodeTexImage"); n.image = im
    nt.links.new(n.outputs["Color"], b.inputs["Base Color"])
    return m


# ====================================================================== kuyruk: yaprak pullu tup (UV dogrudan s / aci)
N_COL = 8


def scale_rows(L):
    rows = []
    s = -2.5
    while s < L:
        Ls = max(1.0, min(9.0, 1.15 * tail_radius(max(0, s) / L)))
        rows.append((s, Ls))
        s += 0.52 * Ls
    return rows


def scale_eval(s, th, L, rows):
    """s, th (numpy) -> (satir, sutun, u, a/hw, hw, kenar payi). Ust pul = koke en yakin (pul ucu bir sonrakinin dibini ortuyor)."""
    import numpy as np
    n = s.shape[0]
    row = np.full(n, -1); col = np.zeros(n, dtype=np.int64); U = np.zeros(n); A = np.zeros(n); HW = np.ones(n)
    r = np.array([tail_radius(max(0, min(1, q / L))) for q in s]) if n < 64 else np.interp(s / L, np.linspace(0, 1, 400), [tail_radius(k) for k in np.linspace(0, 1, 400)])
    dth = 2 * math.pi / N_COL
    for k, (b, Ls) in enumerate(rows):
        u = (s - b) / Ls
        cand = (row < 0) & (u >= 0) & (u <= 1)
        if not cand.any():
            continue
        off = (0.5 * dth) if k % 2 else 0.0
        j = np.round((th - off) / dth)
        a = th - (off + j * dth)
        arc = a * r
        wmax = 0.78 * dth * r
        uu = np.clip(u, 0, 1)
        hw = np.where(uu < 0.35, wmax * (0.72 + 0.28 * uu / 0.35), wmax * np.maximum(0, 1 - ((uu - 0.35) / 0.65) ** 2) ** 0.85)
        inside = cand & (np.abs(arc) < hw)
        row = np.where(inside, k, row); col = np.where(inside, (j.astype(np.int64)) % N_COL, col)
        U = np.where(inside, uu, U); A = np.where(inside, arc, A); HW = np.where(inside, hw, HW)
    return row, col, U, A, HW, r


def build_tail(gcol):
    import numpy as np
    P, S, L = tail_centerline()
    rows = scale_rows(L)
    NR = 64
    ds = 0.33
    ns = int(L / ds) + 1
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("UVMap")
    rings = []
    Xn = V(1, 0, 0)
    svals = [L * i / (ns - 1) for i in range(ns)]
    for si, s in enumerate(svals):
        c = tail_point(P, S, s); Tg = tail_tangent(P, S, s)
        Bn = Tg.cross(Xn).normalized()
        th = np.array([-math.pi / 2 + 2 * math.pi * j / NR for j in range(NR)])
        sa = np.full(NR, s)
        row, col, U, A, HW, r = scale_eval(sa, th, L, rows)
        r0 = tail_radius(s / L)
        T = min(0.75, 0.1 * r0)
        disp = np.where(row >= 0, T * (0.2 + 0.8 * U ** 1.3), 0.0)
        ring = []
        for j in range(NR):
            d = Xn * math.cos(th[j]) + Bn * math.sin(th[j])
            ring.append(bm.verts.new(c + d * (r0 + disp[j])))
        rings.append(ring)
    for i in range(ns - 1):
        for j in range(NR):
            j2 = (j + 1) % NR
            f = bm.faces.new((rings[i][j], rings[i][j2], rings[i + 1][j2], rings[i + 1][j]))
            u0 = j / NR; u1 = (j + 1) / NR
            v0 = svals[i] / L; v1 = svals[i + 1] / L
            for lp, uv in zip(f.loops, ((u0, v0), (u1, v0), (u1, v1), (u0, v1))):
                lp[uvl].uv = uv
    # uc kapagi
    tip = tail_point(P, S, L) + tail_tangent(P, S, L) * 0.5
    cv = bm.verts.new(tip)
    for j in range(NR):
        f = bm.faces.new((rings[-1][j], rings[-1][(j + 1) % NR], cv))
        for lp in f.loops:
            lp[uvl].uv = (j / NR, 0.999)
    # kok kapagi (govde icinde)
    c0 = bm.verts.new(tail_point(P, S, 0) - tail_tangent(P, S, 0) * 2.0)
    for j in range(NR):
        f = bm.faces.new((rings[0][(j + 1) % NR], rings[0][j], c0))
        for lp in f.loops:
            lp[uvl].uv = (j / NR, 0.0)
    bm.normal_update()
    o = G.obj_from_bm("Shukaku_tail", bm, (), gcol)
    for p in o.data.polygons:
        p.use_smooth = True
    o["tail_len"] = L
    tex = paint_tail(L, rows)
    o.data.materials.append(mat_img("M_shukaku_tail", tex))
    print("SHK tail tris", sum(len(p.vertices) - 2 for p in o.data.polygons), "L", round(L, 2))
    return o, L


def paint_tail(L, rows):
    import numpy as np
    T_ = TEX
    uu, vv = np.meshgrid((np.arange(T_) + 0.5) / T_, (np.arange(T_) + 0.5) / T_)
    th = (-math.pi / 2 + 2 * math.pi * uu).ravel()
    s = (vv * L).ravel()
    row, cidx, U, A, HW, r = scale_eval(s, th, L, rows)
    # pul kenari: yanal pay ve uc
    lat = HW - np.abs(A)
    lw = 0.06 + 0.012 * r
    edge = (row >= 0) & ((lat < lw) | (U > 0.985))
    base = np.array(C_BASE)[None, :].repeat(len(s), 0)
    P3 = np.stack([th * 3, s, np.zeros_like(s)], 1)
    base *= (0.95 + 0.1 * vnoise(P3, 0.2, 7))[:, None]
    # pul dibi golgede (bir onceki pulun ucu ortuyor): 2 ton
    shade = np.where(row >= 0, np.where(U < 0.22, 0.82, 1.0), 0.7)
    # pulun ust (sirt) yuzu biraz acik, alt (karin) koyu (r yonu: th = 90 sirt)
    shade *= 0.93 + 0.07 * np.sin(th)
    col = base * shade[:, None]
    # kuyruk bantlari (v4): kaynakta (Full_Shukaku_Gaara, Shukaku_Vs_Urashiki) pullarin ustunden kuyruk boyunca akan uzun
    # dalgali lacivert bantlar; kuyruk kivrimini izleyerek hafif sarmal doner, aralikli kopar, catal verir.
    arcpos = th * r                                         # cevre boyunca metre
    circ = 2 * math.pi * r
    mk = np.zeros(len(s), dtype=bool)
    brnd = random.Random(77)
    NB = 7
    for b in range(NB):
        th0 = 2 * math.pi * b / NB + brnd.uniform(-0.2, 0.2)
        twist = brnd.uniform(0.25, 0.55) * brnd.choice((-1, 1))
        lam = brnd.uniform(9, 15); amp = brnd.uniform(0.10, 0.22); ph = brnd.uniform(0, 6.28)
        cen = th0 + twist * 2 * math.pi * s / L + amp * np.sin(s / lam * 2 * math.pi + ph)
        dth_ = np.angle(np.exp(1j * (th - cen)))             # -pi..pi
        dist = np.abs(dth_) * r
        # parcali: 14-26 m bant, 3-6 m bosluk
        seg = np.zeros(len(s)); sp = -brnd.uniform(0, 10)
        segs = []
        while sp < L:
            ln = brnd.uniform(14, 26); segs.append((sp, sp + ln)); sp += ln + brnd.uniform(3, 6)
        tt = np.full(len(s), -1.0)
        for (a0, a1) in segs:
            inn = (s >= a0) & (s <= a1)
            tt = np.where(inn, (s - a0) / (a1 - a0), tt)
        w = (0.18 + 0.05 * r) * np.where(tt >= 0, np.sin(np.pi * np.clip(tt, 0, 1)) ** 0.5, 0)
        mk |= (dist < w) & (tt >= 0)
        # catallar
        for (a0, a1) in segs:
            if brnd.random() < 0.6:
                sb = brnd.uniform(a0 + 3, max(a0 + 4, a1 - 4)); ln = brnd.uniform(4, 8); sg = brnd.choice((-1, 1))
                u = (s - sb) / ln
                ok = (u >= 0) & (u <= 1)
                cb = th0 + twist * 2 * math.pi * sb / L + amp * math.sin(sb / lam * 2 * math.pi + ph) + sg * u * (ln * 0.6) / np.maximum(r, 1)
                d2 = np.abs(np.angle(np.exp(1j * (th - cb)))) * r
                mk |= ok & (d2 < (0.14 + 0.035 * r) * np.sin(np.pi * np.clip(u, 0, 1)) ** 0.6)
    mk &= (s < L - 1.0)
    col = np.where(mk[:, None], np.array(C_MARK), col)
    col = np.where(edge[:, None], np.array(C_LINE), col)
    img = np.ones((T_ * T_, 4), dtype=np.float32)
    img[:, :3] = np.clip(col, 0, 1)
    p = os.path.join(TMP, "tex", "shukaku_tail.png")
    save_png(p, img.reshape(T_, T_, 4))
    return p


# ====================================================================== agiz ici, disler, gozler
def eye_tex():
    """badem goz dokusu (Shukaku_Eye.svg + Shukaku's_Trick): acik sari goz aki, altin radyal iris (#f1e673 -> #e2a93a),
    siyah dort koseli yildiz bebek + 4 nokta, koyu iris halkasi, kalin ust kapak cizgisi. UV: goz merkezine gore kare olcek EYE_UV m."""
    import numpy as np
    T_ = 512
    S = EYE_UV
    vv, uu = np.meshgrid(((np.arange(T_) + 0.5) / T_ - 0.5) * S, ((np.arange(T_) + 0.5) / T_ - 0.5) * S, indexing='ij')
    t = np.clip(uu / EYE_W, -1, 1)
    mid = EYE_SLANT[0] + (EYE_SLANT[1] - EYE_SLANT[0]) * (t + 1) / 2
    k = np.clip(1 - t * t, 0, 1)
    lo = mid - EYE_DN * k ** 0.65; hi = mid + EYE_UP * k ** 0.75
    d_up = hi - vv; d_lo = vv - lo                     # kapaklara uzaklik (iceride +)
    sclera = np.array([0.98, 0.94, 0.66])
    c0 = np.array([0xf1, 0xe6, 0x73]) / 255.0; c1 = np.array([0xe2, 0xa9, 0x3a]) / 255.0
    ic_u, ic_v, ir = IRIS
    du, dv = (uu - ic_u) / ir, (vv - ic_v) / ir
    r = np.hypot(du, dv)
    tt = np.clip(r, 0, 1)[..., None]
    col = np.where((r < 1.0)[..., None], c0 * (1 - tt) + c1 * tt, sclera)
    # ust kapak golgesi (goz aki / iris ustte koyulasir)
    sh = np.clip(1 - d_up / 0.22, 0, 1)[..., None] * 0.35
    col = col * (1 - sh)
    star = (np.abs(du) ** 0.55 + np.abs(dv) ** 0.55) < 0.6 ** 0.55
    ring = np.abs(r - 0.97) < 0.045
    dots = np.zeros_like(r, dtype=bool)
    for q in range(4):
        a = math.pi / 4 + q * math.pi / 2
        dots |= np.hypot(du - 0.5 * math.cos(a), dv - 0.5 * math.sin(a)) < 0.1
    blk = star | ring | dots
    col = np.where(blk[..., None], np.array([0.03, 0.03, 0.03]), col)
    # kapak cizgisi: ust kalin, alt ince
    lid = (d_up < 0.085) | (d_lo < 0.05) | (np.abs(t) > 0.97)
    col = np.where(lid[..., None], np.array([0.02, 0.02, 0.03]), col)
    img = np.ones((T_, T_, 4), dtype=np.float32); img[..., :3] = col
    p = os.path.join(TMP, "tex", "shukaku_eye.png")
    save_png(p, img)
    return p


def build_face_parts(gcol, bvh_pre, body):
    import numpy as np
    bvh = BVHTree.FromObject(body, bpy.context.evaluated_depsgraph_get())
    out = []
    # --- gozler: goz cukuru tabanina oturan badem yama (ic kose asagi, dis kose yukari), UV goz merkezli kare
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap")
    NU, NS = 28, 10
    for sx in (1, -1):
        h = bvh.ray_cast(V(EYE_X * sx, 40, EYE_Z), V(0, -1, 0), 60)
        p, n = h[0], h[1].normalized()
        # komsu orneklerle ortalama normal (cukur tabani)
        acc = V(0, 0, 0)
        for dx, dz in ((0, 0), (0.6, 0), (-0.6, 0), (0, 0.35), (0, -0.35)):
            hh = bvh.ray_cast(V(EYE_X * sx + dx, 40, EYE_Z + dz), V(0, -1, 0), 60)
            if hh[0] is not None:
                acc += hh[1]
        n = acc.normalized()
        Up = (V(0, 0, 1) - n * n.z).normalized()
        Xo = (V(sx, 0, 0) - n * n.x * sx).normalized()            # disa dogru teget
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
                q = (hh[0] + hh[1].normalized() * 0.04) if hh[0] is not None else q0 + n * 0.04
                col_.append((bm.verts.new(q), (0.5 + u / EYE_UV, 0.5 + v / EYE_UV)))
            grid.append(col_)
        for i in range(NU):
            for j in range(NS):
                a, b_, c, d = grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]
                quad = (a, b_, c, d)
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
    eyes = G.obj_from_bm("Shukaku_eyes", bm, [G.mat_tex("M_shukaku_eye", eye_tex(), rough=0.4, glow=0.35)], gcol)
    out.append((eyes, "head"))
    # --- disler: ust 6 asagi, alt 5 yukari, zikzak (Shukaku's_Trick)
    m_t = G.mat_flat("M_shukaku_teeth", C_TEETH, 0.8)
    bm = bmesh.new()
    vg = []

    def tooth(xc, half_w, up):
        z_rim = mouth_zc(xc) + (mouth_hz(xc) + 0.15) * (1 if up else -1)
        z_tip = mouth_zc(xc) - (0.78 * mouth_hz(xc)) * (1 if up else -1)     # ust / alt disler ic ice gecer: kapali agiz zikzak
        h = bvh_pre.ray_cast(V(xc, 40, mouth_zc(xc) if up else z_rim), V(0, -1, 0), 60)     # ust: agiz cizgisi (namlu cikintisi degil), alt: dudak
        yf = h[0].y if h[0] else 13.5
        n0 = len(bm.verts)
        sl = 0.2 * (xc / MOUTH_W)          # egri agizda yana yatik yuz
        th_ = 0.55
        pts = []
        for dy in (0.15, -th_):
            yb = yf + dy - (0.35 if up else 0.6)
            a = bm.verts.new(V(xc - half_w, yb - sl * -half_w, z_rim + (0.25 if up else 0.08)))      # alt kok dudagin icinde
            b = bm.verts.new(V(xc + half_w, yb - sl * half_w, z_rim + (0.25 if up else 0.08)))
            c = bm.verts.new(V(xc, yb - 0.1, z_tip))
            pts.append((a, b, c))
        (a0, b0, c0), (a1, b1, c1) = pts
        for f in ((a0, c0, b0), (a1, b1, c1), (a0, a1, c1, c0), (b0, c0, c1, b1), (a0, b0, b1, a1)):
            bm.faces.new(f)
        vg.append((n0, len(bm.verts), "head" if up else "jaw"))
    nu, nl = 6, 5          # Shukaku's_Trick: 6 ust / 5 alt genis ucgen dis
    span = 2 * (MOUTH_W - 0.1)
    for i in range(nu):
        xc = -span / 2 + span * (i + 0.5) / nu
        tooth(xc, span / nu * 0.5, True)
    for i in range(nl):
        xc = -span / 2 + span * (i + 1) / nu
        tooth(xc, span / nu * 0.5, False)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    teeth = G.obj_from_bm("Shukaku_teeth", bm, [m_t], gcol)
    out.append((teeth, vg))
    # --- agiz ici kesesi (koyu)
    mi = G.ellipsoid("Shukaku_mouth", V(0, 9.2, MOUTH_Z0 + 0.2), (MOUTH_W + 0.3, 3.2, 2.3), mat=G.mat_flat("M_shukaku_mouth", C_MOUTH, 1.0), col=gcol, seg=32)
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
    """agiz cizgisinin altinda kalan yuz -> cene payi"""
    if abs(p.x) > MOUTH_W + 2.5 or p.y < 6.0 or p.z < 31.5:
        return 0.0
    zc = mouth_zc(max(-MOUTH_W, min(MOUTH_W, p.x)))
    t = min(1.0, max(0.0, (zc - p.z + 0.15) / 0.6))
    side = min(1.0, max(0.0, (MOUTH_W + 2.5 - abs(p.x)) / 2.0))
    low = min(1.0, max(0.0, (p.z - 31.5) / 1.5))
    fy = min(1.0, max(0.0, (p.y - 6.0) / 2.5))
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
        # cene payi
        hw = acc.get("head", 0.0)
        j = jaw_frac(p)
        if hw > 0 and j > 0:
            acc["jaw"] = acc.get("jaw", 0.0) + hw * j; acc["head"] = hw * (1 - j)
        # gobek kemigi: onde gobek
        if p.y > 4 and 3 < p.z < 24 and abs(p.x) < 17:
            g = math.exp(-((p.x / 12.0) ** 2 + ((p.z - 13.0) / 8.0) ** 2))
            tot = sum(acc.get(b, 0) for b in ("hips", "spine"))
            if tot > 0 and g > 0.05:
                for b in ("hips", "spine"):
                    if b in acc:
                        acc[b] *= (1 - 0.85 * g)
                acc["belly"] = tot * 0.85 * g
        top = sorted(acc.items(), key=lambda x: -x[1])[:4]
        s_ = sum(w for _, w in top)
        for b, w in top:
            if w / s_ > 0.01:
                vg[b].add([v.index], w / s_, 'REPLACE')
    md = body.modifiers.new("Armature", 'ARMATURE'); md.object = arm
    body.parent = arm


def skin_tail(o, arm, L):
    P, S, _ = tail_centerline()
    gs = {k: o.vertex_groups.new(name="tail_%02d" % (k + 1)) for k in range(N_TAIL)}
    gh = o.vertex_groups.new(name="hips")
    seg = L / N_TAIL
    # her kosenin s degeri: halka sirasi
    NR = 64
    for v in o.data.vertices:
        i = v.index
        if i < (len(o.data.vertices) - 2):
            ring = i // NR
            ns = (len(o.data.vertices) - 2) // NR
            s = L * ring / (ns - 1)
        elif i == len(o.data.vertices) - 2:
            s = L
        else:
            s = 0.0
        f = s / seg - 0.5
        k0 = int(math.floor(f)); t = f - k0
        ws = {}
        for k, w in ((k0, 1 - t), (k0 + 1, t)):
            k = max(0, min(N_TAIL - 1, k))
            ws[k] = ws.get(k, 0) + w
        hipw = max(0.0, min(1.0, (2.5 - s) / 3.0))
        for k, w in ws.items():
            if w * (1 - hipw) > 0.01:
                gs[k].add([i], w * (1 - hipw), 'REPLACE')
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


def add_belly_key(body):
    """sekil anahtari: gobek sisirme (oyunda dogrudan surulebilir; aksiyonlarda 'belly' kemigi kullanilir)"""
    body.shape_key_add(name="Basis")
    k = body.shape_key_add(name="belly_inflate")
    vg = body.vertex_groups.get("belly")
    gi = vg.index
    for v in body.data.vertices:
        w = 0.0
        for g in v.groups:
            if g.group == gi:
                w = g.weight
        if w > 0:
            k.data[v.index].co = v.co + v.normal * 3.2 * w


# ====================================================================== animasyon
class Rig(G.Rig if HAVE_BPY else object):
    def acc(self, M, b):
        if b is None:
            return Quaternion()
        return (M[b] @ self.rest[b].inverted()).to_quaternion()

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
    """anahtarlar [(kare, deger)] arasinda Catmull-Rom (agirlikli, dogal gecis); uclarda sabit"""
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
            # yumusak: catmull tegetleri, asiri tasmayi sinirla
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
    R["jaw"] = qx(-g("jaw", 0.0))
    Tr["hips"] = V(g("hx"), g("hy"), g("hz"))
    bl = 1.0 + 0.16 * g("belly")
    S["belly"] = V(bl, bl, bl)
    for s, sx in (("R", 1), ("L", -1)):
        R["clavicle." + s] = qy(-sx * g("shrug_" + s, g("shrug"))) @ qz(sx * g("clav_fwd_" + s, 0.0))
        eb = g("ears_back")
        R["ear.%s_1" % s] = qx(eb) @ qy(sx * g("ear_flick_" + s))
        R["ear.%s_2" % s] = qx(eb * 0.5)
        c = g("curl_" + s, g("curl", 0.0))
        for i in range(1, 5):
            R["finger%d_1.%s" % (i, s)] = qx(-c * 0.7) @ qz(sx * (i - 2.5) * g("spread", 0.0))
            R["finger%d_2.%s" % (i, s)] = qx(-c)
        R["toe." + s] = qx(g("toe_" + s))
    # kuyruk: taban acisi + dalga (ikincil hareket sonra benzetimle eklenir)
    ty, tp, tw, tf = g("tail_yaw"), g("tail_pitch"), g("tail_wave", 3.0), g("tail_freq", 0.25)
    for k in range(N_TAIL):
        ph = 2 * math.pi * (tf * t_sec) - k * 0.55
        R["tail_%02d" % (k + 1)] = qz(ty / N_TAIL * (1.6 if k < 4 else 0.6) + tw * math.sin(ph) * (0.4 + k / N_TAIL)) @ qx(-tp / N_TAIL * (1.5 if k < 5 else 0.7) - g("tail_curl") * (k / N_TAIL))
    # bacaklar
    for s, sx in (("R", 1), ("L", -1)):
        ft = V(g("fx_" + s), g("fy_" + s), g("fz_" + s)) + REST_FOOT[s]
        rig.ik2(R, Tr, "thigh." + s, "shin." + s, ft, V(sx * 0.45, 1, 0.1))
        rig.orient(R, Tr, "foot." + s, qz(g("fyaw_" + s)) @ qx(g("fpitch_" + s)))
    # kollar: IK (hedef dunya) ya da FK acisi
    for s, sx in (("R", 1), ("L", -1)):
        if g("hik_" + s, 1.0) > 0.5:
            ht = V(g("hdx_" + s), g("hdy_" + s), g("hdz_" + s)) + REST_HAND[s]
            pole = V(sx * 1.0, -0.6 + g("pole_y_" + s), 0.2 + g("pole_z_" + s))
            rig.ik2(R, Tr, "upper_arm." + s, "forearm." + s, ht, pole)
            rig.orient(R, Tr, "hand." + s, qz(sx * g("hyaw_" + s)) @ qx(g("hpitch_" + s)) @ qy(sx * g("hroll_" + s)))
        else:
            R["upper_arm." + s] = qx(g("ua_x_" + s)) @ qy(sx * g("ua_y_" + s)) @ qz(sx * g("ua_z_" + s))
            R["forearm." + s] = qx(g("fa_x_" + s))
            R["hand." + s] = qx(g("hpitch_" + s))
    return R, Tr, S


def chains():
    ch = [(["tail_%02d" % (k + 1) for k in range(N_TAIL)], 0.16, 0.86)]
    for s in ("R", "L"):
        ch.append((["ear.%s_1" % s, "ear.%s_2" % s], 0.45, 0.8))
    return ch


def sim_and_key(rig, frames, loop):
    """ikincil hareket: kuyruk ve kulak zinciri yayli verlet (hedef poza gecikmeli, sonumlu yaklasir). Donguler 3 tur isinir."""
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


def run_spec(rig, arm, name, n, fn, loop=False, release=None, notes=""):
    act = G.new_action(arm, name, n - 1 if loop else n)
    frames = []
    rng = range(n) if loop else range(n + 1)
    for f in rng:
        o = fn(f)
        frames.append(pose_from(rig, o, f / FPS))
    sim_and_key(rig, frames, loop)
    G.finish_action(arm, act, loop)
    ACT_INFO[name] = {"frames": n, "sec": round(n / FPS, 3), "loop": loop}
    if release is not None:
        ACT_INFO[name]["release_frame"] = release
        ACT_INFO[name]["release_k"] = round(release / n, 3)
    if notes:
        ACT_INFO[name]["notes"] = notes
    return frames


def K(keys):
    """{'param': [(kare, deger), ...]} -> f -> sozluk"""
    def fn(f):
        return {k: curve(v, f) for k, v in keys.items()}
    return fn


def merge(*fns):
    def fn(f):
        o = {}
        for g_ in fns:
            for k, v in g_(f).items():
                o[k] = o.get(k, 0.0) + v
        return o
    return fn


def breath_fn(n, amp=1.0, cycles=1):
    def fn(f):
        b = math.sin(2 * math.pi * cycles * f / n)
        return {"breathe": 1.6 * amp * b, "belly": 0.06 * amp * (0.5 + 0.5 * b), "hz": -0.25 * amp * (0.5 + 0.5 * b),
                "head": -1.0 * amp * b}
    return fn


def make_actions(arm, bdef):
    rig = Rig(arm, bdef)
    for s in ("R", "L"):
        REST_HAND[s] = rig.head["hand." + s].copy()
        REST_FOOT[s] = rig.head["foot." + s].copy()
    rep = {}

    # ---------------- idle (4 sn dongu: agir nefes, gobek, kulak seyirmesi, kuyruk salinimi)
    n = 120

    def idle(f):
        t = f / n
        o = breath_fn(n)(f)
        o.update({"jaw": 2.0 + 1.0 * (0.5 + 0.5 * math.sin(2 * math.pi * t)), "head_yaw": 4 * math.sin(2 * math.pi * t),
                  "roll": 1.0 * math.sin(2 * math.pi * t + 0.7), "tail_wave": 2.5, "tail_freq": 1.0 / 4.0, "curl": 6,
                  "hx": 0.25 * math.sin(2 * math.pi * t + 0.7)})
        if 0.55 < t < 0.62:
            o["ear_flick_R"] = 14 * math.sin((t - 0.55) / 0.07 * math.pi)
        return o
    run_spec(rig, arm, "idle", n, idle, loop=True)

    # ---------------- idle_aggro (savas durusu: alcak, one egik, eller yerden kalkik, kuyruk kamci)
    def idle_ag(f):
        t = f / n
        o = breath_fn(n, 1.3, 2)(f)
        o.update({"lean": 10, "hz": -2.2 + o["hz"], "hy": 0.8, "head": -6, "jaw": 6 + 2 * math.sin(4 * math.pi * t), "ears_back": 18,
                  "hdy_R": 4.0, "hdz_R": 3.5, "hdx_R": -1.5, "hdy_L": 4.0, "hdz_L": 3.5, "hdx_L": 1.5, "curl": 22, "spread": 4,
                  "tail_wave": 5.0, "tail_freq": 2.0 / 4.0, "tail_pitch": 12, "fx_R": 1.0, "fx_L": -1.0, "shrug": 4})
        return o
    run_spec(rig, arm, "idle_aggro", n, idle_ag, loop=True)

    # ---------------- walk / run (yerinde; basan ayak sabit hizla geri kayar = yerde sabit). Kayma: IK hedefi - FK ayak bilegi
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
                    pt_ = -18 * math.sin(math.pi * min(1, k * 1.5)) if k < 0.66 else 8 * math.sin(math.pi * (k - 0.66) / 0.34)
                o["fy_" + s] = yy; o["fz_" + s] = zz; o["fpitch_" + s] = pt_
                tg[s] = V(0, yy, zz) + REST_FOOT[s]
            targets.append(tg)
            # agirlik basan ayaga: kalca yana kayar, iki temas aninda cokus
            ph = 2 * math.pi * t
            pk = (0.5 + 0.5 * math.cos(4 * math.pi * (t - 0.04))) ** 4
            o.update({"hx": -sway * math.cos(ph), "hz": -0.4 - bob * pk, "roll": -4.5 * math.cos(ph) * sway / 1.4,
                      "yaw": 4 * math.sin(ph), "twist": -6 * math.sin(ph), "lean": lean + 2 * pk, "head": -lean * 0.6 - 2 * pk,
                      "head_roll": 2.5 * math.cos(ph), "jaw": 3 + 2 * pk, "tail_wave": 3.5, "tail_freq": 1.0 / T_,
                      "breathe": 0.8 * math.sin(2 * ph)})
            for s, sx in (("R", 1), ("L", -1)):
                sw = math.cos(ph) * (1 if s == "L" else -1)
                # el: kol salinimi, parmaklar yerden kalkik (yerle cakismaz)
                o["hdy_" + s] = 3.0 + arm_sw * sw
                o["hdz_" + s] = 3.2 + 1.2 * max(0, -sw) + 0.6
                o["hdx_" + s] = -0.8 * sx
                o["hpitch_" + s] = 12 + 10 * sw
                o["curl_" + s] = 18
            if extra:
                extra(o, t)
            return o
        frames = run_spec(rig, arm, name, n, fn, loop=True)
        # kayma olcumu: basan ayakta FK ayak bilegi - hedef (ve basan ayagin kareler arasi dunya kaymasi, hedef hiziyla duzeltilmis)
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
                        # dunya kaymasi: kok her karede speed/FPS ileri gider, basan ayak geri gider -> toplam 0 olmali
                        d = (fp - prev[s][1]) + V(0, speed / FPS, 0)
                        slip = max(slip, d.length)
                prev[s] = (p < stance and ((f + 1) / n - off) % 1.0 < stance, fp)
        rep[name] = {"frames": n, "speed_mps": round(speed, 3), "stance_ankle_ik_err_m": round(err, 4), "stance_world_slip_m_per_frame": round(slip, 4)}
        ACT_INFO[name]["root_speed_mps"] = round(speed, 3)
        ACT_INFO[name]["foot_slip"] = rep[name]

    gait("walk", 84, 2.6, 0.62, 1.7, 1.4, 0.7, 4.0, 2.5)
    gait("run", 48, 3.6, 0.42, 2.6, 1.0, 1.4, 12.0, 4.0,
         extra=lambda o, t: o.update({"ears_back": 25, "tail_pitch": 18, "jaw": 8, "curl_R": 24, "curl_L": 24}))

    # ---------------- donus (yerinde adimlarla 45 derece; oyun kok donusunu verir, govde onden doner)
    for name, sg in (("turn_l", 1), ("turn_r", -1)):
        n = 54

        def turn(f, sg=sg):
            t = f / n
            o = {"yaw": sg * 14 * math.sin(math.pi * t), "twist": sg * 10 * math.sin(math.pi * t), "head_yaw": sg * 20 * math.sin(math.pi * min(1, t * 1.4)),
                 "roll": -sg * 3 * math.sin(math.pi * t), "tail_yaw": -sg * 25 * math.sin(math.pi * t), "tail_wave": 2}
            # once ic ayak, sonra dis ayak adim (yere basinca sabit)
            for s, t0, t1 in ((("L" if sg > 0 else "R"), 0.1, 0.45), (("R" if sg > 0 else "L"), 0.45, 0.85)):
                k = max(0.0, min(1.0, (t - t0) / (t1 - t0)))
                o["fz_" + s] = 1.6 * math.sin(math.pi * k)
                o["fyaw_" + s] = sg * 10 * math.sin(math.pi * k)
            o.update(breath_fn(n)(f))
            return o
        run_spec(rig, arm, name, n, turn, notes="yerinde donus: kok donusunu oyun verir (45 derece / 1.8 sn onerisi)")

    # ---------------- kukreme (Gaara_lost_control: bas geri, agiz acik, gogus acilir)
    run_spec(rig, arm, "roar", 54, K({
        "head": [(0, 0), (8, -8), (16, 26), (40, 24), (54, 0)], "jaw": [(0, 2), (8, 4), (16, 30), (40, 28), (54, 2)],
        "lean": [(0, 0), (8, 6), (16, -8), (40, -6), (54, 0)], "breathe": [(0, 0), (8, -3), (16, 5), (40, 4), (54, 0)],
        "ears_back": [(0, 0), (16, 35), (40, 30), (54, 0)], "hz": [(0, 0), (8, -1.5), (16, 0.6), (54, 0)],
        "hdx_R": [(0, 0), (16, 3), (40, 3), (54, 0)], "hdx_L": [(0, 0), (16, -3), (40, -3), (54, 0)],
        "hdz_R": [(0, 0), (16, 6), (40, 6), (54, 0)], "hdz_L": [(0, 0), (16, 6), (40, 6), (54, 0)],
        "hdy_R": [(0, 0), (16, -1), (54, 0)], "hdy_L": [(0, 0), (16, -1), (54, 0)],
        "curl": [(0, 6), (16, 30), (40, 30), (54, 6)], "spread": [(0, 0), (16, 6), (54, 0)],
        "tail_pitch": [(0, 0), (16, 20), (40, 18), (54, 0)], "tail_wave": [(0, 2), (54, 2)], "shrug": [(0, 0), (16, 8), (54, 0)],
        "head_roll": [(16, 0), (22, 3), (28, -3), (34, 3), (40, 0)]}), release=16, notes="ses + sok dalgasi kare 16")

    # ---------------- pence (swipe_r: sag kol sagdan sola yatay supurur; swipe_l ayna) — oyunda 1.2 sn
    for name, s, sx in (("swipe_r", "R", 1), ("swipe_l", "L", -1)):
        o_ = "L" if s == "R" else "R"
        run_spec(rig, arm, name, 36, K({
            "hdx_" + s: [(0, 0), (9, 6 * sx), (14, -6 * sx), (18, -26 * sx), (26, -22 * sx), (36, 0)],
            "hdy_" + s: [(0, 0), (9, -5), (14, 10), (18, 9), (26, 6), (36, 0)],
            "hdz_" + s: [(0, 0), (9, 18), (14, 16), (18, 12), (26, 10), (36, 0)],
            "hpitch_" + s: [(0, 0), (9, -40), (16, 50), (26, 40), (36, 0)], "hyaw_" + s: [(0, 0), (9, -30 * sx), (18, 40 * sx), (36, 0)],
            "curl_" + s: [(0, 6), (9, 10), (14, 40), (26, 40), (36, 6)], "spread": [(0, 0), (9, 8), (18, 2), (36, 0)],
            "yaw": [(0, 0), (9, -10 * sx), (18, 16 * sx), (26, 14 * sx), (36, 0)], "twist": [(0, 0), (9, -10 * sx), (18, 18 * sx), (36, 0)],
            "roll": [(0, 0), (9, 4 * sx), (18, -6 * sx), (36, 0)], "lean": [(0, 0), (9, -2), (18, 10), (36, 0)],
            "head_yaw": [(0, 0), (9, 6 * sx), (18, -14 * sx), (36, 0)], "jaw": [(0, 2), (14, 14), (26, 10), (36, 2)],
            "hdz_" + o_: [(0, 0), (18, 1), (36, 0)], "tail_yaw": [(0, 0), (9, 12 * sx), (20, -26 * sx), (36, 0)],
            "ears_back": [(0, 0), (12, 20), (36, 0)], "hz": [(0, 0), (9, -0.8), (18, -1.5), (36, 0)],
            "fy_" + s: [(0, 0), (36, 0)]}), release=16, notes="pence temas kare 16 (yatay supurme, govdenin %s yanindan)" % ("sag" if sx > 0 else "sol"))

    # ---------------- slam (iki el bastan yukari -> one yere cakma) 1.0 sn
    run_spec(rig, arm, "slam", 30, K({
        "hdz_R": [(0, 0), (10, 34), (13, 34), (16, 0.5), (22, 0.0), (30, 0)], "hdz_L": [(0, 0), (10, 34), (13, 34), (16, 0.5), (22, 0.0), (30, 0)],
        "hdy_R": [(0, 0), (10, -6), (16, 12), (22, 12), (30, 0)], "hdy_L": [(0, 0), (10, -6), (16, 12), (22, 12), (30, 0)],
        "hdx_R": [(0, 0), (10, -10), (16, -9), (30, 0)], "hdx_L": [(0, 0), (10, 10), (16, 9), (30, 0)],
        "hpitch_R": [(0, 0), (10, -60), (16, 10), (30, 0)], "hpitch_L": [(0, 0), (10, -60), (16, 10), (30, 0)],
        "lean": [(0, 0), (10, -14), (16, 26), (22, 24), (30, 0)], "hz": [(0, 0), (10, 1.0), (16, -3.0), (22, -3.0), (30, 0)],
        "hy": [(0, 0), (10, -1.5), (16, 2.5), (30, 0)], "head": [(0, 0), (10, 14), (16, -12), (30, 0)], "jaw": [(0, 2), (10, 18), (16, 24), (30, 2)],
        "curl": [(0, 6), (10, 30), (16, 10), (30, 6)], "ears_back": [(0, 0), (10, 30), (30, 0)], "tail_pitch": [(0, 0), (10, -14), (16, 26), (30, 0)],
        "shrug": [(0, 0), (10, 14), (16, 0), (30, 0)]}), release=16, notes="iki avuc yere carpar kare 16; vurus merkezi onde ~(0, 33, 0) m")

    # ---------------- stomp (sag ayak kalkar, agirlik sola, yere vurur) 1.5 sn
    run_spec(rig, arm, "stomp", 45, K({
        "fz_R": [(0, 0), (10, 2.5), (20, 6.0), (24, 0.0), (45, 0)], "fy_R": [(0, 0), (20, 2.0), (24, 2.2), (45, 2.2)],
        "fpitch_R": [(0, 0), (20, -15), (24, 0), (45, 0)], "hx": [(0, 0), (12, -3.0), (22, -2.6), (26, -0.5), (45, 0)],
        "roll": [(0, 0), (12, -8), (22, -6), (26, 2), (45, 0)], "hz": [(0, 0), (12, 0.6), (22, 0.8), (25, -2.0), (34, -1.0), (45, 0)],
        "lean": [(0, 0), (20, -6), (25, 10), (45, 0)], "head": [(0, 0), (20, 8), (25, -10), (45, 0)], "jaw": [(0, 2), (20, 12), (26, 20), (45, 2)],
        "hdz_R": [(0, 0), (20, 6), (25, 2), (45, 0)], "hdz_L": [(0, 0), (20, 4), (25, 1), (45, 0)], "hdx_R": [(0, 0), (20, 3), (45, 0)],
        "ears_back": [(0, 0), (24, 25), (45, 0)], "tail_pitch": [(0, 0), (20, 12), (25, -8), (45, 0)]}), release=24,
        notes="sag ayak yere kare 24; sonunda ayak 2.2 m onde kalir (oyunda kok kaymaz)")

    # ---------------- kuyruk supurme (govde doner, kuyruk yandan one dev yay cizer) 2.0 sn
    run_spec(rig, arm, "tail", 60, K({
        "yaw": [(0, 0), (16, 18), (30, -30), (42, -24), (60, 0)], "twist": [(0, 0), (16, 10), (30, -18), (60, 0)],
        "tail_yaw": [(0, 0), (16, 60), (28, -120), (40, -110), (60, 0)], "tail_pitch": [(0, 0), (16, -10), (28, -40), (40, -36), (60, 0)],
        "tail_wave": [(0, 2), (60, 2)], "roll": [(0, 0), (16, 4), (30, -6), (60, 0)], "head_yaw": [(0, 0), (16, -20), (30, 20), (60, 0)],
        "hz": [(0, 0), (16, -1.5), (30, -1.0), (60, 0)], "jaw": [(0, 2), (28, 12), (60, 2)], "fy_R": [(0, 0), (60, 0)],
        "hdz_R": [(0, 0), (16, 3), (60, 0)], "hdz_L": [(0, 0), (16, 3), (60, 0)]}), release=28,
        notes="kuyruk ucu govdenin yanindan one supurur kare 22-34 (vurus kare 28)")

    # ---------------- leap (comel -> zipla (kalca +22 m) -> in) 1.5 sn
    run_spec(rig, arm, "leap", 45, K({
        "hz": [(0, 0), (8, -4.0), (12, -4.2), (16, 8), (24, 22), (32, 8), (36, -4.5), (40, -3.0), (45, 0)],
        "fz_R": [(0, 0), (13, 0), (18, 10), (24, 22), (30, 12), (36, 0), (45, 0)], "fz_L": [(0, 0), (13, 0), (18, 10), (24, 22), (30, 12), (36, 0), (45, 0)],
        "fy_R": [(0, 0), (24, 1.5), (36, 0)], "fy_L": [(0, 0), (24, 1.5), (36, 0)],
        "hdz_R": [(0, 0), (8, -1.5), (16, 12), (24, 30), (32, 14), (36, 0), (45, 0)], "hdz_L": [(0, 0), (8, -1.5), (16, 12), (24, 30), (32, 14), (36, 0), (45, 0)],
        "hdy_R": [(0, 0), (24, 6), (36, 2), (45, 0)], "hdy_L": [(0, 0), (24, 6), (36, 2), (45, 0)],
        "hdx_R": [(0, 0), (24, 4), (45, 0)], "hdx_L": [(0, 0), (24, -4), (45, 0)],
        "lean": [(0, 0), (10, 14), (16, -6), (28, 6), (36, 18), (45, 0)], "head": [(0, 0), (10, -8), (20, 10), (36, -10), (45, 0)],
        "jaw": [(0, 2), (20, 16), (36, 14), (45, 2)], "tail_pitch": [(0, 0), (12, 10), (24, -30), (36, 20), (45, 0)],
        "ears_back": [(0, 0), (16, 40), (36, 20), (45, 0)], "curl": [(0, 6), (24, 26), (45, 6)]}), release=36,
        notes="kalca yerinde 22 m yukselir (kare 24 tepe); oyun ileri hizi verir; yere inis kare 36")

    # ---------------- hit (sarsilma: gogus geri, bas yana, kulak geri) 0.8 sn
    run_spec(rig, arm, "hit", 24, K({
        "lean": [(0, 0), (4, -12), (10, -6), (24, 0)], "hy": [(0, 0), (4, -2.0), (12, -1.0), (24, 0)], "head": [(0, 0), (4, 14), (10, 4), (24, 0)],
        "head_yaw": [(0, 0), (4, -16), (12, -6), (24, 0)], "jaw": [(0, 2), (4, 18), (14, 6), (24, 2)], "ears_back": [(0, 0), (4, 40), (24, 0)],
        "hdz_R": [(0, 0), (4, 6), (24, 0)], "hdz_L": [(0, 0), (4, 6), (24, 0)], "hdx_R": [(0, 0), (4, 3), (24, 0)], "hdx_L": [(0, 0), (4, -3), (24, 0)],
        "tail_pitch": [(0, 0), (4, 16), (24, 0)], "roll": [(0, 0), (4, 4), (12, -2), (24, 0)], "curl": [(0, 6), (4, 30), (24, 6)]}),
        release=2, notes="vurus aninda kare 2'de en geri")

    # ---------------- death (coker: dizler, one gobek ustu, bas yere, kuyruk duser) 3.0 sn, son poz tutulur
    run_spec(rig, arm, "death", 90, K({
        "head": [(0, 0), (10, 20), (30, -10), (60, -24), (90, -30)], "jaw": [(0, 2), (10, 26), (40, 18), (90, 10)],
        "hz": [(0, 0), (10, 0.5), (30, -4), (55, -8.5), (90, -9.0)], "hy": [(0, 0), (30, 2), (60, 6), (90, 6.5)],
        "lean": [(0, 0), (10, -8), (30, 8), (60, 34), (90, 38)], "roll": [(0, 0), (30, 5), (60, -3), (90, -4)],
        "hdz_R": [(0, 0), (10, 8), (30, 3), (60, 0), (90, 0)], "hdz_L": [(0, 0), (10, 8), (30, 3), (60, 0), (90, 0)],
        "hdy_R": [(0, 0), (30, 6), (60, 14), (90, 15)], "hdy_L": [(0, 0), (30, 6), (60, 14), (90, 15)],
        "hdx_R": [(0, 0), (60, 4), (90, 5)], "hdx_L": [(0, 0), (60, -4), (90, -5)],
        "hpitch_R": [(0, 0), (60, 40), (90, 45)], "hpitch_L": [(0, 0), (60, 40), (90, 45)], "curl": [(0, 6), (30, 30), (90, 4)],
        "fy_R": [(0, 0), (40, -1.5), (90, -2.0)], "fy_L": [(0, 0), (40, -1.5), (90, -2.0)],
        "ears_back": [(0, 0), (30, 30), (90, 45)], "tail_pitch": [(0, 0), (30, 20), (70, -40), (90, -46)], "tail_wave": [(0, 2), (60, 0.5), (90, 0)]}),
        release=60, notes="gobek yere kare ~55-60; son kare tutulur (kum dagilma efekti istege bagli)")

    # ---------------- summon (kum icinden yukselir: kalca -46 m'den yukari, kum dokulur) 3.0 sn
    run_spec(rig, arm, "summon", 90, K({
        "hz": [(0, -46), (50, -6), (66, 1.0), (78, -0.6), (90, 0)], "lean": [(0, 20), (50, 6), (66, -10), (78, -4), (90, 0)],
        "head": [(0, -20), (50, -4), (66, 24), (78, 16), (90, 0)], "jaw": [(0, 2), (60, 8), (66, 28), (80, 24), (90, 2)],
        "hdz_R": [(0, 0), (50, 0), (66, 10), (80, 6), (90, 0)], "hdz_L": [(0, 0), (50, 0), (66, 10), (80, 6), (90, 0)],
        "hdx_R": [(0, 0), (66, 4), (90, 0)], "hdx_L": [(0, 0), (66, -4), (90, 0)],
        "fz_R": [(0, 0), (90, 0)], "ears_back": [(0, 40), (60, 20), (66, 35), (90, 0)], "tail_pitch": [(0, -50), (50, -20), (70, 24), (90, 0)],
        "tail_wave": [(0, 1), (60, 4), (90, 2)], "curl": [(0, 30), (66, 34), (90, 6)], "shrug": [(0, 10), (66, 10), (90, 0)]}),
        release=66, notes="kalca -46 m (tamamen yer alti) -> 0; kukreme kare 66. Ayak IK hedefi yerde: alt kareler gizli kalir")

    # ---------------- kneel (boyun egme / muhur: oturur, gobek yere, eller onde yerde, bas egik) 2.0 sn, son poz tutulur
    run_spec(rig, arm, "kneel", 60, K({
        "hz": [(0, 0), (30, -5.5), (60, -6.0)], "hy": [(0, 0), (30, 2.0), (60, 2.0)], "lean": [(0, 0), (30, 16), (60, 18)],
        "head": [(0, 0), (30, -18), (60, -22)], "jaw": [(0, 2), (60, 3)], "fy_R": [(0, 0), (30, 3.0), (60, 3.0)], "fy_L": [(0, 0), (30, 3.0), (60, 3.0)],
        "fx_R": [(0, 0), (30, 3.5)], "fx_L": [(0, 0), (30, -3.5)], "fyaw_R": [(0, 0), (30, 20)], "fyaw_L": [(0, 0), (30, -20)],
        "hdy_R": [(0, 0), (30, 9), (60, 9)], "hdy_L": [(0, 0), (30, 9), (60, 9)], "hdx_R": [(0, 0), (30, -5)], "hdx_L": [(0, 0), (30, 5)],
        "ears_back": [(0, 0), (30, 40)], "tail_pitch": [(0, 0), (40, -38)], "tail_wave": [(0, 1.5), (60, 0.6)], "curl": [(0, 6), (60, 4)]}),
        release=30, notes="son poz tutulur (oyun 999 sn oynatir)")

    # ---------------- extract (muhurleme / cekip alma: zincirli, bas geri kivranir, kollar yanda gerili; Shukaku_Struggling) 3 sn dongu
    n = 90

    def extract(f):
        t = f / n; ph = 2 * math.pi * t
        return {"hz": -4.0, "lean": 8 + 4 * math.sin(ph), "head": 14 + 10 * math.sin(2 * ph), "head_yaw": 22 * math.sin(ph), "jaw": 22 + 8 * math.sin(3 * ph),
                "roll": 5 * math.sin(ph + 1), "twist": 8 * math.sin(ph), "ears_back": 40, "hdx_R": 6 + 2 * math.sin(ph), "hdx_L": -6 + 2 * math.sin(ph),
                "hdz_R": 2 + 2 * math.sin(ph * 2), "hdz_L": 2 - 2 * math.sin(ph * 2), "hdy_R": 4.0, "hdy_L": 4.0, "curl": 34, "spread": 6,
                "fx_R": 1.5, "fx_L": -1.5, "tail_wave": 6, "tail_freq": 2 / 3.0, "tail_pitch": -10, "breathe": 3 * math.sin(3 * ph)}
    run_spec(rig, arm, "extract", n, extract, loop=True, notes="muhurleme / bijū cekme direnci dongusu")

    # ---------------- ball (kisa top sarji: bas one, agiz cok acik) 1.2 sn, son kare tutulabilir
    run_spec(rig, arm, "ball", 36, K({
        "head": [(0, 0), (12, -14), (36, -12)], "jaw": [(0, 2), (12, 34), (36, 34)], "lean": [(0, 0), (12, 14), (36, 14)], "hz": [(0, 0), (12, -2.5), (36, -2.5)],
        "hy": [(0, 0), (12, 1.5)], "hdy_R": [(0, 0), (12, 5)], "hdy_L": [(0, 0), (12, 5)], "hdx_R": [(0, 0), (12, -1)], "hdx_L": [(0, 0), (12, 1)],
        "curl": [(0, 6), (12, 34)], "spread": [(0, 0), (12, 6)], "ears_back": [(0, 0), (12, 35)], "tail_pitch": [(0, 0), (12, 22)],
        "tail_wave": [(0, 2), (36, 4)], "shrug": [(0, 0), (12, 8)], "head_roll": [(12, 0), (18, 1.5), (24, -1.5), (30, 1.5), (36, 0)]}),
        release=12, notes="agiz acik sarj pozu kare 12'den itibaren (top 'mouth' kemiginde)")

    # ---------------- bijudama (Shukaku's_Tailed_Beast_Ball: sarj -> sikistir -> yutma -> agizdan atis -> geri tepme) 4.2 sn
    run_spec(rig, arm, "bijudama", 126, K({
        "head": [(0, 0), (16, -14), (60, -12), (72, -18), (80, 6), (88, -4), (94, -16), (98, 8), (106, 4), (126, 0)],
        "jaw": [(0, 2), (16, 34), (64, 36), (72, 8), (80, 4), (88, 6), (94, 38), (106, 30), (126, 2)],
        "lean": [(0, 0), (16, 14), (64, 16), (72, 10), (84, -6), (94, 18), (98, 2), (110, 2), (126, 0)],
        "hz": [(0, 0), (16, -2.5), (64, -3.0), (84, -1.5), (94, -3.5), (100, -0.5), (126, 0)],
        "hy": [(0, 0), (16, 1.5), (94, 2.5), (100, -3.0), (112, -1.0), (126, 0)],
        "belly": [(0, 0), (72, 0), (80, 1.0), (88, 0.9), (94, 0.2), (126, 0)], "breathe": [(0, 0), (72, 0), (80, 6), (94, -2), (126, 0)],
        "hdy_R": [(0, 0), (16, 5), (94, 6), (126, 0)], "hdy_L": [(0, 0), (16, 5), (94, 6), (126, 0)],
        "hdx_R": [(0, 0), (16, -1), (126, 0)], "hdx_L": [(0, 0), (16, 1), (126, 0)],
        "curl": [(0, 6), (16, 34), (94, 38), (126, 6)], "spread": [(0, 0), (16, 6), (126, 0)], "ears_back": [(0, 0), (16, 35), (94, 45), (126, 0)],
        "tail_pitch": [(0, 0), (16, 22), (94, 30), (100, -14), (126, 0)], "tail_wave": [(0, 2), (60, 4), (94, 1), (126, 2)],
        "shrug": [(0, 0), (16, 8), (126, 0)], "head_roll": [(20, 0), (30, 1.5), (40, -1.5), (50, 1.5), (60, -1.5), (64, 0)]}),
        release=95, notes="0-60 sarj (top 'mouth' kemiginde buyur), 64-72 sikistirma, 72-80 yutma (gobek sisi), 94-95 agizdan atis, 98 geri tepme")

    # ---------------- oyunun genel teknik hareketleri (BijuuArts.ANIM): cast / breath / rear / guard / charge / tails
    run_spec(rig, arm, "cast", 30, K({
        "head": [(0, 0), (8, 10), (11, -10), (18, -6), (30, 0)], "jaw": [(0, 2), (8, 10), (11, 30), (20, 24), (30, 2)],
        "lean": [(0, 0), (8, -6), (11, 10), (20, 6), (30, 0)], "belly": [(0, 0), (8, 0.7), (11, 0.1), (30, 0)],
        "hdy_R": [(0, 0), (8, 3), (11, 6), (30, 0)], "hdy_L": [(0, 0), (8, 3), (11, 6), (30, 0)], "hz": [(0, 0), (8, 0.6), (11, -1.5), (30, 0)],
        "ears_back": [(0, 0), (11, 30), (30, 0)], "tail_pitch": [(0, 0), (11, 16), (30, 0)], "curl": [(0, 6), (11, 26), (30, 6)]}),
        release=11, notes="genel 'cast' (1.0 sn, cikis 0.36): agizdan mermi")
    run_spec(rig, arm, "breath", 54, K({
        "head": [(0, 0), (8, 14), (12, -6), (40, -8), (54, 0)], "jaw": [(0, 2), (8, 6), (11, 32), (40, 30), (54, 2)],
        "lean": [(0, 0), (8, -8), (12, 10), (40, 10), (54, 0)], "belly": [(0, 0), (8, 1.0), (14, 0.2), (40, 0.0), (54, 0)],
        "breathe": [(0, 0), (8, 5), (14, -2), (54, 0)], "head_yaw": [(12, 0), (24, 8), (36, -8), (44, 0)],
        "hdy_R": [(0, 0), (12, 4), (54, 0)], "hdy_L": [(0, 0), (12, 4), (54, 0)], "hz": [(0, 0), (12, -1.5), (54, 0)],
        "ears_back": [(0, 0), (12, 30), (54, 0)], "curl": [(0, 6), (12, 26), (54, 6)], "tail_pitch": [(0, 0), (12, 16), (54, 0)]}),
        release=10, notes="genel 'breath' (1.8 sn, cikis 0.18): agizdan surekli nefes kare 10-42")
    run_spec(rig, arm, "rear", 42, K({
        "lean": [(0, 0), (14, -16), (20, -18), (25, 20), (32, 18), (42, 0)], "hz": [(0, 0), (14, 2.5), (25, -3.0), (42, 0)],
        "hdz_R": [(0, 0), (14, 30), (20, 32), (25, 0.5), (32, 0.2), (42, 0)], "hdz_L": [(0, 0), (14, 30), (20, 32), (25, 0.5), (32, 0.2), (42, 0)],
        "hdy_R": [(0, 0), (14, -6), (25, 10), (42, 0)], "hdy_L": [(0, 0), (14, -6), (25, 10), (42, 0)],
        "hdx_R": [(0, 0), (14, -6), (25, -2), (42, 0)], "hdx_L": [(0, 0), (14, 6), (25, 2), (42, 0)],
        "hpitch_R": [(0, 0), (14, -50), (25, 0), (42, 0)], "hpitch_L": [(0, 0), (14, -50), (25, 0), (42, 0)],
        "head": [(0, 0), (14, 20), (25, -12), (42, 0)], "jaw": [(0, 2), (14, 26), (25, 20), (42, 2)], "ears_back": [(0, 0), (14, 35), (42, 0)],
        "tail_pitch": [(0, 0), (14, -20), (25, 26), (42, 0)], "curl": [(0, 6), (14, 30), (25, 2), (42, 6)]}),
        release=25, notes="genel 'rear' (1.4 sn, cikis 0.58): saha kalkip iki avucu yere vurur")
    run_spec(rig, arm, "guard", 39, K({
        "hdz_R": [(0, 0), (10, 26), (32, 26), (39, 0)], "hdz_L": [(0, 0), (10, 26), (32, 26), (39, 0)],
        "hdy_R": [(0, 0), (10, 8), (32, 8), (39, 0)], "hdy_L": [(0, 0), (10, 8), (32, 8), (39, 0)],
        "hdx_R": [(0, 0), (10, -17), (32, -17), (39, 0)], "hdx_L": [(0, 0), (10, 17), (32, 17), (39, 0)],
        "hpitch_R": [(0, 0), (10, -70), (32, -70), (39, 0)], "hpitch_L": [(0, 0), (10, -70), (32, -70), (39, 0)],
        "lean": [(0, 0), (10, 10), (32, 10), (39, 0)], "hz": [(0, 0), (10, -2.5), (32, -2.5), (39, 0)], "head": [(0, 0), (10, -16), (32, -16), (39, 0)],
        "ears_back": [(0, 0), (10, 40), (32, 40), (39, 0)], "tail_yaw": [(0, 0), (10, 60), (32, 60), (39, 0)], "tail_pitch": [(0, 0), (10, -30), (32, -30), (39, 0)],
        "curl": [(0, 6), (10, 20), (39, 6)], "jaw": [(0, 2), (39, 2)]}), release=10, notes="genel 'guard' (1.3 sn, cikis 0.25): kollar yuzun onunde capraz, kuyruk yana sarilir")
    run_spec(rig, arm, "charge", 30, K({
        "lean": [(0, 0), (8, -6), (14, 22), (22, 20), (30, 0)], "hy": [(0, 0), (8, -2), (14, 8), (22, 8), (30, 0)], "hz": [(0, 0), (8, -1), (14, -2.5), (30, 0)],
        "fy_R": [(0, 0), (6, 0), (12, 4), (16, 7), (30, 7)], "fz_R": [(0, 0), (6, 0), (10, 2), (14, 0), (30, 0)],
        "fy_L": [(0, 0), (14, 0), (20, 4), (24, 7), (30, 7)], "fz_L": [(0, 0), (16, 0), (19, 2), (22, 0), (30, 0)],
        "hdy_R": [(0, 0), (14, 14), (30, 8)], "hdy_L": [(0, 0), (14, 14), (30, 8)], "hdz_R": [(0, 0), (14, 6), (30, 0)], "hdz_L": [(0, 0), (14, 6), (30, 0)],
        "head": [(0, 0), (14, -18), (30, 0)], "jaw": [(0, 2), (14, 22), (30, 2)], "ears_back": [(0, 0), (14, 45), (30, 0)], "tail_pitch": [(0, 0), (14, 30), (30, 0)]}),
        release=14, notes="genel 'charge' (1.0 sn): govde one atilir, ayaklar 7 m onde biter")
    run_spec(rig, arm, "tails", 36, K({
        "yaw": [(0, 0), (10, 14), (18, -16), (36, 0)], "tail_yaw": [(0, 0), (10, 40), (16, -40), (20, -60), (36, 0)],
        "tail_pitch": [(0, 0), (10, -20), (16, 40), (20, 46), (36, 0)], "lean": [(0, 0), (10, -4), (16, 8), (36, 0)], "jaw": [(0, 2), (16, 18), (36, 2)],
        "hz": [(0, 0), (16, -1.5), (36, 0)]}), release=16, notes="genel 'tails' (1.2 sn, cikis 0.45): kuyruk ustten one kamci")

    # ---------------- Shukaku teknikleri (kendi hareketleri; etkiler shukaku_fx.py)
    # Renkudan: gobek sisirir, sag avuc gobege vurur (davul), agizdan sikistirilmis hava mermisi (Part I, Shukaku's_Wind_Release)
    run_spec(rig, arm, "sk_renkudan", 36, K({
        "belly": [(0, 0), (10, 1.0), (13, 1.05), (15, 0.1), (36, 0)], "breathe": [(0, 0), (10, 6), (15, -3), (36, 0)],
        "head": [(0, 0), (10, 14), (14, -12), (22, -8), (36, 0)], "jaw": [(0, 2), (10, 4), (13, 34), (24, 26), (36, 2)],
        "lean": [(0, 0), (10, -10), (14, 12), (24, 8), (36, 0)], "hz": [(0, 0), (10, 0.8), (14, -1.8), (36, 0)],
        "hdx_R": [(0, 0), (8, -6), (11, -15), (13, -15.5), (20, -10), (36, 0)], "hdy_R": [(0, 0), (8, 6), (11, 14), (13, 14), (20, 8), (36, 0)],
        "hdz_R": [(0, 0), (8, 16), (11, 9), (13, 8.5), (20, 6), (36, 0)], "hpitch_R": [(0, 0), (8, -40), (12, -80), (20, -40), (36, 0)],
        "hyaw_R": [(0, 0), (12, -60), (36, 0)], "curl_R": [(0, 6), (12, 0), (36, 6)],
        "ears_back": [(0, 0), (13, 40), (36, 0)], "tail_pitch": [(0, 0), (10, -10), (14, 24), (36, 0)], "shrug": [(0, 0), (10, 8), (36, 0)]}),
        release=13, notes="sag avuc gobege kare 12, hava mermisi agizdan kare 13")
    # Renkudan Rensha: bes vurus, her biri bir mermi
    rel = [10, 18, 26, 34, 42]
    kb, kj, kh, kx, ky, kz = [(0, 0)], [(0, 2)], [(0, 0)], [(0, 0)], [(0, 0)], [(0, 0)]
    for i, r in enumerate(rel):
        sgn = 1 if i % 2 == 0 else -1
        kb += [(r - 4, 0.9), (r, 0.2)]; kj += [(r - 3, 8), (r, 32)]; kh += [(r - 4, 8), (r, -10 + 4 * sgn)]
        kx += [(r - 4, -8), (r - 1, -15), (r + 2, -10)]; ky += [(r - 4, 8), (r - 1, 14), (r + 2, 10)]; kz += [(r - 4, 14), (r - 1, 9), (r + 2, 11)]
    kb += [(52, 0)]; kj += [(52, 2)]; kh += [(52, 0)]; kx += [(52, 0)]; ky += [(52, 0)]; kz += [(52, 0)]
    run_spec(rig, arm, "sk_renkudan_rensha", 52, K({
        "belly": kb, "jaw": kj, "head": kh, "hdx_R": kx, "hdy_R": ky, "hdz_R": kz, "head_yaw": [(0, 0), (10, -16), (18, -8), (26, 0), (34, 8), (42, 16), (52, 0)],
        "yaw": [(0, 0), (10, -8), (26, 0), (42, 8), (52, 0)], "hpitch_R": [(0, 0), (8, -70), (44, -70), (52, 0)], "hyaw_R": [(0, 0), (8, -60), (44, -60), (52, 0)],
        "lean": [(0, 0), (8, 8), (44, 10), (52, 0)], "hz": [(0, 0), (8, -1.5), (44, -1.5), (52, 0)], "ears_back": [(0, 0), (8, 40), (44, 40), (52, 0)],
        "tail_pitch": [(0, 0), (8, 20), (44, 20), (52, 0)], "tail_wave": [(0, 3), (52, 3)]}),
        release=10, notes="5 mermi: kareler 10, 18, 26, 34, 42 (bas yelpaze gibi -16..+16 derece doner)")
    # Sabaku Taiso: saha kalkip iki avucu yere gomer, kum dalgasini one iter
    run_spec(rig, arm, "sk_sabaku_taiso", 54, K({
        "lean": [(0, 0), (14, -16), (22, 26), (36, 30), (54, 0)], "hz": [(0, 0), (14, 2.0), (22, -4.0), (36, -4.5), (54, 0)], "hy": [(0, 0), (22, 3), (36, 5), (54, 0)],
        "hdz_R": [(0, 0), (14, 32), (22, -0.8), (36, -0.8), (54, 0)], "hdz_L": [(0, 0), (14, 32), (22, -0.8), (36, -0.8), (54, 0)],
        "hdy_R": [(0, 0), (14, -6), (22, 12), (36, 22), (54, 0)], "hdy_L": [(0, 0), (14, -6), (22, 12), (36, 22), (54, 0)],
        "hdx_R": [(0, 0), (14, -8), (22, -6), (36, -4), (54, 0)], "hdx_L": [(0, 0), (14, 8), (22, 6), (36, 4), (54, 0)],
        "hpitch_R": [(0, 0), (14, -60), (22, 20), (36, 30), (54, 0)], "hpitch_L": [(0, 0), (14, -60), (22, 20), (36, 30), (54, 0)],
        "head": [(0, 0), (14, 22), (22, -6), (36, -12), (54, 0)], "jaw": [(0, 2), (14, 30), (24, 24), (54, 2)], "ears_back": [(0, 0), (14, 40), (54, 0)],
        "tail_pitch": [(0, 0), (14, -24), (24, 30), (54, 0)], "curl": [(0, 6), (14, 30), (22, -10), (36, -10), (54, 6)], "spread": [(0, 0), (22, 10), (54, 0)]}),
        release=22, notes="avuclar kuma girer kare 22, dalga kare 22-36 one itilir")
    # Ryusa Bakuryu Sabaku Soso: oturur, avuclar yerde, kumu besler (titreme), alan kum seline doner
    run_spec(rig, arm, "sk_ryusa_soso", 72, K({
        "hz": [(0, 0), (14, -3.0), (60, -3.2), (72, 0)], "lean": [(0, 0), (14, 20), (60, 22), (72, 0)], "hy": [(0, 0), (14, 2), (72, 0)],
        "hdy_R": [(0, 0), (14, 10), (60, 10), (72, 0)], "hdy_L": [(0, 0), (14, 10), (60, 10), (72, 0)], "hdz_R": [(0, 0), (10, 8), (14, -0.6), (60, -0.6), (72, 0)],
        "hdz_L": [(0, 0), (10, 8), (14, -0.6), (60, -0.6), (72, 0)], "hdx_R": [(0, 0), (14, 2), (72, 0)], "hdx_L": [(0, 0), (14, -2), (72, 0)],
        "curl": [(0, 6), (14, -12), (60, -12), (72, 6)], "spread": [(0, 0), (14, 14), (60, 14), (72, 0)], "head": [(0, 0), (14, -10), (40, 18), (60, 20), (72, 0)],
        "jaw": [(0, 2), (14, 10), (40, 34), (60, 30), (72, 2)], "ears_back": [(0, 0), (14, 30), (40, 45), (72, 0)],
        "tail_pitch": [(0, 0), (14, -20), (40, 30), (72, 0)], "tail_wave": [(0, 2), (40, 8), (72, 2)], "tail_freq": [(0, 0.5), (72, 1.5)],
        "head_roll": [(20, 0), (26, 2), (32, -2), (38, 2), (44, -2), (50, 0)], "breathe": [(14, 0), (40, 6), (72, 0)]}),
        release=18, notes="avuclar yere kare 14, kum seli kare 18'den itibaren buyur, kukreme kare 40")
    # Suna no Tate: kollar capraz, kuyruk one sarilir, kum duvari yerden
    run_spec(rig, arm, "sk_suna_tate", 45, K({
        "hdz_R": [(0, 0), (10, 26), (36, 26), (45, 0)], "hdz_L": [(0, 0), (10, 26), (36, 26), (45, 0)], "hdy_R": [(0, 0), (10, 9), (36, 9), (45, 0)],
        "hdy_L": [(0, 0), (10, 9), (36, 9), (45, 0)], "hdx_R": [(0, 0), (10, -17), (36, -17), (45, 0)], "hdx_L": [(0, 0), (10, 17), (36, 17), (45, 0)],
        "hpitch_R": [(0, 0), (10, -70), (36, -70), (45, 0)], "hpitch_L": [(0, 0), (10, -70), (36, -70), (45, 0)],
        "lean": [(0, 0), (10, 12), (36, 12), (45, 0)], "hz": [(0, 0), (10, -3.0), (36, -3.0), (45, 0)], "head": [(0, 0), (10, -20), (36, -18), (45, 0)],
        "ears_back": [(0, 0), (10, 45), (36, 45), (45, 0)], "tail_yaw": [(0, 0), (12, 90), (36, 90), (45, 0)], "tail_pitch": [(0, 0), (12, -40), (36, -40), (45, 0)],
        "jaw": [(0, 2), (8, 14), (45, 2)]}), release=8, notes="kum duvari kare 8'den yukselir, kare 36'ya kadar durur")
    # Fuuton Sasandan: derin nefes, agizdan kum saçmasi
    run_spec(rig, arm, "sk_suna_sasandan", 30, K({
        "belly": [(0, 0), (8, 0.8), (11, 0.0), (30, 0)], "head": [(0, 0), (8, 14), (11, -8), (20, -6), (30, 0)], "jaw": [(0, 2), (8, 6), (11, 30), (22, 26), (30, 2)],
        "lean": [(0, 0), (8, -6), (11, 8), (30, 0)], "head_yaw": [(11, 0), (16, 6), (21, -6), (26, 0)], "ears_back": [(0, 0), (11, 30), (30, 0)],
        "hz": [(0, 0), (11, -1.0), (30, 0)], "tail_pitch": [(0, 0), (11, 16), (30, 0)]}), release=11, notes="kum saçmasi agizdan kare 11-22")
    # Suna Shuriken: iki kol yandan one firlatir (alti yildiz: her el 3)
    run_spec(rig, arm, "sk_suna_shuriken", 30, K({
        "hdx_R": [(0, 0), (8, 10), (12, -6), (18, -10), (30, 0)], "hdx_L": [(0, 0), (8, -10), (12, 6), (18, 10), (30, 0)],
        "hdy_R": [(0, 0), (8, -6), (12, 12), (18, 10), (30, 0)], "hdy_L": [(0, 0), (8, -6), (12, 12), (18, 10), (30, 0)],
        "hdz_R": [(0, 0), (8, 20), (12, 18), (18, 12), (30, 0)], "hdz_L": [(0, 0), (8, 20), (12, 18), (18, 12), (30, 0)],
        "hpitch_R": [(0, 0), (8, -50), (12, 20), (30, 0)], "hpitch_L": [(0, 0), (8, -50), (12, 20), (30, 0)],
        "curl": [(0, 6), (8, 34), (12, -8), (30, 6)], "spread": [(0, 0), (12, 14), (30, 0)], "lean": [(0, 0), (8, -8), (12, 10), (30, 0)],
        "jaw": [(0, 2), (12, 20), (30, 2)], "ears_back": [(0, 0), (12, 30), (30, 0)], "tail_pitch": [(0, 0), (12, 16), (30, 0)]}),
        release=12, notes="her iki elden 3 kum yildizi kare 12")
    # Sabaku Kyu: sag kol one uzanir, avuc acik -> yumruk sikilir (yerden kum eli ayni hareketi yapar)
    run_spec(rig, arm, "sk_sabaku_kyu", 42, K({
        "hdx_R": [(0, 0), (12, -6), (42, 0)], "hdy_R": [(0, 0), (12, 16), (30, 16), (42, 0)], "hdz_R": [(0, 0), (12, 20), (30, 20), (42, 0)],
        "hpitch_R": [(0, 0), (12, -80), (30, -80), (42, 0)], "curl_R": [(0, 6), (12, -14), (22, -14), (26, 70), (34, 70), (42, 6)],
        "spread": [(0, 0), (12, 12), (24, 12), (26, 0)], "lean": [(0, 0), (12, 8), (26, 12), (42, 0)], "head": [(0, 0), (12, -6), (26, 6), (42, 0)],
        "jaw": [(0, 2), (12, 10), (26, 24), (36, 20), (42, 2)], "ears_back": [(0, 0), (26, 30), (42, 0)], "yaw": [(0, 0), (12, -6), (42, 0)],
        "tail_pitch": [(0, 0), (26, 18), (42, 0)], "shrug_R": [(0, 0), (26, 8), (42, 0)]}),
        release=24, notes="kum eli yerden kare 12-24 yukselir, yumruk sikilir kare 24-26")
    # Tanuki Neiri: uyku muhru acilir: once esner, gozler devrilir, sonra uyanis kukremesi (canavar: guc artisi)
    run_spec(rig, arm, "sk_tanuki_neiri", 60, K({
        "head": [(0, 0), (16, 20), (24, 10), (34, -8), (40, 26), (52, 22), (60, 0)], "jaw": [(0, 2), (16, 26), (24, 6), (34, 2), (40, 34), (52, 30), (60, 2)],
        "lean": [(0, 0), (16, -6), (30, 6), (40, -10), (60, 0)], "breathe": [(0, 0), (16, 6), (30, -2), (40, 7), (60, 0)],
        "belly": [(0, 0), (16, 0.6), (30, 0), (40, 0.6), (60, 0)], "ears_back": [(0, 0), (30, 0), (40, 45), (60, 0)],
        "hdz_R": [(0, 0), (40, 10), (52, 10), (60, 0)], "hdz_L": [(0, 0), (40, 10), (52, 10), (60, 0)], "hdx_R": [(0, 0), (40, 5), (60, 0)],
        "hdx_L": [(0, 0), (40, -5), (60, 0)], "curl": [(0, 6), (40, 36), (60, 6)], "spread": [(0, 0), (40, 10), (60, 0)],
        "tail_pitch": [(0, 0), (30, -10), (40, 30), (60, 0)], "tail_wave": [(0, 2), (40, 6), (60, 2)],
        "head_roll": [(40, 0), (44, 3), (48, -3), (52, 0)]}), release=40, notes="esneme kare 16, uyanis kukremesi + guc dalgasi kare 40")
    # Suna Shigure: iki kol gokyuzune, kum yukari puskurur ve hedefe yagar
    run_spec(rig, arm, "sk_suna_shigure", 54, K({
        "hdz_R": [(0, 0), (12, 2), (20, 36), (40, 36), (54, 0)], "hdz_L": [(0, 0), (12, 2), (20, 36), (40, 36), (54, 0)],
        "hdy_R": [(0, 0), (12, 6), (20, 2), (54, 0)], "hdy_L": [(0, 0), (12, 6), (20, 2), (54, 0)], "hdx_R": [(0, 0), (20, -2), (54, 0)], "hdx_L": [(0, 0), (20, 2), (54, 0)],
        "hpitch_R": [(0, 0), (12, 30), (20, -90), (40, -90), (54, 0)], "hpitch_L": [(0, 0), (12, 30), (20, -90), (40, -90), (54, 0)],
        "curl": [(0, 6), (12, 40), (20, -12), (40, -12), (54, 6)], "spread": [(0, 0), (20, 14), (54, 0)],
        "lean": [(0, 0), (12, 12), (20, -16), (40, -14), (54, 0)], "hz": [(0, 0), (12, -2.0), (20, 1.0), (54, 0)], "head": [(0, 0), (12, -10), (20, 28), (40, 26), (54, 0)],
        "jaw": [(0, 2), (20, 30), (40, 26), (54, 2)], "ears_back": [(0, 0), (20, 30), (54, 0)], "tail_pitch": [(0, 0), (20, 26), (54, 0)]}),
        release=20, notes="kum kollardan yukari kare 12-20 kalkar, yagmur kare 30'dan itibaren hedefte")
    for pb in arm.pose.bones:
        pb.rotation_quaternion = Quaternion(); pb.location = V(0, 0, 0); pb.scale = V(1, 1, 1)
    rep["ik_clamps"] = rig.clamps
    print("SHK_ANIM", rep)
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
    hcol = bpy.data.collections.new("shk_high"); sc.collection.children.link(hcol)
    gcol = bpy.data.collections.new("shukaku"); sc.collection.children.link(gcol)
    bdef = rig_def()
    parts = build_high(bdef, hcol)
    print("SHK parts", len(parts))
    import numpy as np
    gb = os.path.join(TMP, 'geo.blend'); gz = os.path.join(TMP, 'geo_maps.npz')
    if os.environ.get('SHK_REUSE') and os.path.exists(gb) and os.path.exists(gz):
        # onbellek: ayni govde agi + pisirilmis haritalar (yalniz boyama / iskelet / aksiyon yinelemesi icin)
        bpy.ops.wm.open_mainfile(filepath=gb)
        sc = bpy.context.scene; sc.render.fps = FPS
        hcol = bpy.data.collections["shk_high"]; gcol = bpy.data.collections["shukaku"]
        for o in list(hcol.objects):
            if o.name != '_precut':
                bpy.data.objects.remove(o)
        parts = build_high(bdef, hcol)
        body = bpy.data.objects["Shukaku_body"]
        bvh_pre = BVHTree.FromObject(bpy.data.objects['_precut'], bpy.context.evaluated_depsgraph_get())
        if os.environ.get('SHK_REBAKE'):
            geo = bake_geo(body); np.savez(gz, **geo)
        else:
            d = np.load(gz); geo = {k: d[k] for k in d.files}
    else:
        body, bvh_pre = make_body(parts, hcol, gcol)
        bpy.ops.wm.save_as_mainfile(filepath=gb)
        geo = bake_geo(body)
        np.savez(gz, **geo)
    if os.environ.get('SHK_STOP') == 'body':
        return
    tex = paint_body(geo, bdef, bvh_pre)
    body.data.materials.clear(); body.data.materials.append(mat_img("M_shukaku_body", tex))
    tail, L = build_tail(gcol)
    face = build_face_parts(gcol, bvh_pre, body)
    arm = G.build_armature(bdef, gcol)
    arm.name = "Shukaku_rig"; arm.data.name = "Shukaku_rig"
    skin_body(body, arm, parts, bdef)
    add_belly_key(body)
    skin_tail(tail, arm, L)
    for o, spec in face:
        skin_rigid(o, arm, spec)
    for o in list(hcol.objects):
        bpy.data.objects.remove(o)
    bpy.data.collections.remove(hcol)
    rep = make_actions(arm, bdef)
    export(gcol)
    bpy.ops.wm.save_as_mainfile(filepath=BLEND)
    tris = {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in gcol.objects if o.type == 'MESH'}
    info = {"height_head_top_m": 47.3, "ear_tip_m": 49.0, "axes": "Blender Z up / +Y front -> glTF +Y up / -Z front", "tris": tris,
            "total_tris": sum(tris.values()), "tail_len_m": round(L, 2), "actions": ACT_INFO, "anim_report": rep,
            "attach": {"mouth": "mouth", "rider_head_top": "head_top", "hand_R": "hand.R", "hand_L": "hand.L",
                       "tail_tip": "tail_%02d" % N_TAIL, "foot_R": "foot.R", "foot_L": "foot.L", "belly": "belly", "jaw": "jaw"},
            "bones": [b[0] for b in bdef]}
    with open(os.path.join(OUT_GLB, "shukaku_info.json"), "w", encoding="utf8") as fh:
        json.dump(info, fh, indent=1, ensure_ascii=False)
    print("SHK_OK", GLB, tris, "total", sum(tris.values()))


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
        ramp.color_ramp.elements[0].position = 0.0; ramp.color_ramp.elements[0].color = (0.62, 0.58, 0.62, 1)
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
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs[0].default_value = (0.05, 0.035, 0.03, 1)
    nt.links.new(em.outputs[0], nt.nodes["Material Output"].inputs[0])
    for o in bpy.data.objects:
        if o.type != 'MESH' or o.name.startswith("_") or o.name in ("Shukaku_mouth", "Shukaku_eyes"):
            continue
        th = 0.11 if o.name in ("Shukaku_body", "Shukaku_tail") else 0.04
        o.data.materials.append(ol)
        sm = o.modifiers.new("ol", 'SOLIDIFY'); sm.thickness = th; sm.offset = 1; sm.use_flip_normals = True
        sm.material_offset = len(o.data.materials) - 1; sm.use_rim = False


def matte_ground():
    """render zemini: mat (yansima / parlama yok), ufka kadar genis"""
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


STRIPS = {  # aksiyon: (kareler, kamera)
}


ACT_RELEASE = {}


def render(only=None):
    try:
        _inf = json.load(open(os.path.join(OUT_GLB, "shukaku_info.json"), encoding="utf8"))
        for _k, _v in _inf.get("actions", {}).items():
            if _v.get("release_frame") is not None:
                ACT_RELEASE[_k] = int(_v["release_frame"])
    except Exception as _e:
        print("no info", _e)
    bpy.ops.wm.open_mainfile(filepath=BLEND)
    os.makedirs(REN, exist_ok=True)
    arm = bpy.data.objects["Shukaku_rig"]
    for t in arm.animation_data.nla_tracks:
        t.mute = True
    toonify()
    sc, co = G.render_setup()
    matte_ground()
    sc.render.resolution_x, sc.render.resolution_y = (480, 360) if os.environ.get('SHK_LOWRES') else (960, 720)
    sc.eevee.taa_render_samples = 8
    P = lambda n: os.path.join(REN, n + ".png")
    shoot = G.shoot
    if only in (None, "views"):
        set_action(arm, "idle", 0)
        shoot(sc, co, P("front"), (0, 140, 30), (0, 0, 27), 35)
        shoot(sc, co, P("side"), (140, 0, 30), (0, -6, 27), 35)
        shoot(sc, co, P("back"), (20, -150, 40), (0, -8, 30), 35)
        shoot(sc, co, P("q34"), (-95, 105, 36), (0, -4, 28), 35)
        shoot(sc, co, P("q34_low"), (-45, 70, 6), (0, 0, 30), 30)
        shoot(sc, co, P("full_front_far"), (-25, 170, 22), (0, -8, 32), 35)
        hc = bone_w(arm, "head_top") + V(0, 0, -6)
        shoot(sc, co, P("head_front"), tuple(hc + V(0, 34, 0)), tuple(hc), 50)
        shoot(sc, co, P("head_34"), tuple(hc + V(-22, 24, 4)), tuple(hc), 50)
        shoot(sc, co, P("head_side"), tuple(hc + V(32, 6, 2)), tuple(hc + V(0, 2, 0)), 50)
        shoot(sc, co, P("head_top"), tuple(hc + V(-9, 26, 17)), tuple(hc + V(0, 4, -1)), 50)
        shoot(sc, co, P("head_far"), tuple(hc + V(-30, 150, -10)), tuple(hc + V(0, 0, -3)), 50)
        set_action(arm, "roar", 22)
        hc = bone_w(arm, "mouth")
        shoot(sc, co, P("mouth_open_close"), tuple(hc + V(-6, 30, 3)), tuple(hc), 50)
        shoot(sc, co, P("mouth_open_full"), (-70, 90, 30), (0, 0, 30), 35)
        set_action(arm, None, 0)
        shoot(sc, co, P("rest_front"), (0, 140, 30), (0, 0, 27), 35)
        ec = bone_w(arm, "head_top") + V(EYE_X, 5.6, EYE_Z - 47.3)
        shoot(sc, co, P("eye_close"), tuple(ec + V(-1.5, 11, 0.8)), tuple(ec), 50)
    if only in (None, "anims"):
        for name, act in sorted(bpy.data.actions.items()):
            n = int(act.frame_range[1])
            fr = sorted(set([0, n // 5, 2 * n // 5, 3 * n // 5, 4 * n // 5, n]))
            ri = ACT_RELEASE.get(name)
            if ri is not None and ri not in fr:
                fr = sorted(fr[:-2] + [ri, n]) if len(fr) > 5 else sorted(fr + [ri])
            rel = None
            for f in fr:
                set_action(arm, name, f)
                if name in ("walk", "run", "stomp", "leap", "turn_l", "turn_r", "hit"):
                    shoot(sc, co, P("a_%s_%03d" % (name, f)), (125, 20, 26), (0, 0, 24), 35)
                else:
                    shoot(sc, co, P("a_%s_%03d" % (name, f)), (-90, 105, 34), (0, 0, 26), 35)
    print("SHK_RENDER_OK")


# ====================================================================== sayfalar (PIL)
def compose():
    from PIL import Image, ImageDraw
    os.makedirs(SHOTS, exist_ok=True)
    info = json.load(open(os.path.join(OUT_GLB, "shukaku_info.json"), encoding="utf8"))

    def fit(p, w, h):
        im = Image.open(p).convert("RGB"); im.thumbnail((w, h))
        bg = Image.new("RGB", (w, h), (30, 30, 30)); bg.paste(im, ((w - im.width) // 2, (h - im.height) // 2))
        return bg

    def save(sh, name):
        out = os.path.join(SHOTS, name + ".png")
        try:
            sh.save(out)
        except OSError:
            out = os.path.join(SHOTS, name + "_yeni.png"); sh.save(out)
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
                sh.paste(fit(p, w, h), (x, y + 22))
        save(sh, name)
    R = lambda n: os.path.join(REN, n + ".png")
    F = lambda n: os.path.join(REFS, n)
    sheet("shukaku_karsilastirma_govde", [
        (F("Full_Shukaku_Gaara.png"), R("full_front_far"), "onden, kuyruk arkada yukari (Full_Shukaku_Gaara)", "onden uzak"),
        (F("Shukaku_Contacts_Gaara.png"), R("q34_low"), "alt aci onden (Shukaku_Contacts_Gaara)", "alt aci"),
        (F("Gaara_lost_control.png"), R("side"), "yan, dik kambur (Gaara_lost_control)", "yan"),
        (F("Shukaku.png"), R("q34"), "3/4 (Shukaku)", "3/4"),
        (F("Shukaku_Vs_Urashiki.png"), R("back"), "kuyruk pullari + desen (Shukaku_Vs_Urashiki)", "arka 3/4"),
    ])
    sheet("shukaku_karsilastirma_yuz", [
        (F("face/f_front_trick.png"), R("head_front"), "onden: maske, goz, burun, zikzak (Shukaku's_Trick)", "bas onden"),
        (F("face/f_front_contacts.png"), R("head_front"), "onden: maske sivri uclari, namlu, burun (Contacts_Gaara)", "bas onden"),
        (F("face/f_34_shukaku.png"), R("head_34"), "3/4: maske, kas, sarmal (Shukaku)", "bas 3/4"),
        (F("face/f_top_defend.png"), R("head_top"), "ustten: alin kivrimlari, kas, maske ucu (defending_Gaara)", "bas ustten"),
        (F("face/f_open_bijudama.png"), R("mouth_open_close"), "acik agiz: namlu ustu burun, sarkik ust disler", "kukreme kare 22"),
        (F("face/f_eye_trick.png"), R("eye_close"), "goz: badem, sari, arti bebek (Trick) + Shukaku_Eye.svg", "goz yakin"),
        (F("Full_Shukaku_Gaara.png"), R("head_far"), "uzaktan okunurluk (Full_Shukaku_Gaara)", "bas uzak (150 m)"),
    ])
    grid("shukaku_acilar", [(R(n), n) for n in ("front", "side", "back", "q34", "q34_low", "rest_front", "head_front", "head_34", "head_side",
                                                 "head_top", "head_far", "mouth_open_close", "mouth_open_full", "eye_close", "full_front_far")])
    names = sorted(info["actions"].keys())
    for i in range(0, len(names), 4):
        files = []
        for nm in names[i:i + 4]:
            a = info["actions"][nm]
            n = a["frames"]
            import glob as _g
            fr = sorted(int(os.path.basename(q)[len("a_%s_" % nm):-4]) for q in _g.glob(R("a_%s_[0-9][0-9][0-9]" % nm)))
            for f in fr:
                files.append((R("a_%s_%03d" % (nm, f)), "%s  kare %d/%d%s" % (nm, f, n, "  <- cikis %d" % a["release_frame"] if a.get("release_frame") is not None else "")))
        grid("shukaku_aksiyon_%02d" % (i // 4 + 1), files, cols=6, w=360, h=270)


if __name__ == "__main__":
    if not HAVE_BPY:
        compose()
    else:
        argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["build"]
        if argv[0] == "build":
            build()
        elif argv[0] == "render":
            render(argv[1] if len(argv) > 1 else None)
