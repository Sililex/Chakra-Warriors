"""Gyuki (Hachibi, Sekiz Kuyruk) - kaynaktan, sifirdan Blender modeli + iskelet + aksiyonlar.

Kaynaklar refs/bijuu/gyuki/ (wiki/: Narutopedia Gyuki sayfasi 21 kare - Gyuki, B_transformed_into_Gyuki, Gyuki_Restrained (onden),
Hachibi_subduing_team (onden, agiz acik), Gyuki_punches_Kokuo (3/4 yan), Suigetsu_vs_8-Tails, Tsunoori, Young_Gyuki...;
tech/: Ink_Creation, Ink_Clone, Lariat, Ink_Mist, Tailed_Beast_Ball; vid/: Storm Revolution Gyuki hareket seti kareleri).
Ortak tasarim (piksel olcumu, H = bas tepesi):
- dev V govde: omuz eni (deltoid dis) ~0.80H, gogus / karin kaslari belirgin, trapez kaslari basin iki yaninda alin hizasina kadar
  yukselir; bas KUCUK (en ~0.15H, boy ~0.25H), uzun dikdortgen yuz, omuzlarin arasinda one tasar (boyun gorunmez)
- yuz: dikey cizgili (lif) uzun yuz, kalin catik kas (ortada asagi V), altinda kucuk yuvarlak gozler (beyaz halka, pembe iris,
  kucuk koyu bebek), alt yarida acik ten rengi genis bogA burnu (iki delik), hemen altinda dis gosteren genis sirittis
  (ust + alt kare disler, koseler yukari), ceneden asagi sarkan sivri sakal (keci sakali)
- bas yanlarindan cikan iki buyuk, yassi, oluklu boynuz: disa sonra yukari kivrilir, uclar hafif ice (U / lir)
- basin yaninda boynuz altinda kucuk yuvarlak kulak
- kalin uzun kaslı kollar, dirseklerde geriye-yukari sivri diken, bes parmakli el
- bacak YOK: govde alttaki kalin manto / kalcadan cikan 8 kalin ahtapot kolu uzerinde durur (Storm: onde 4 kol yerde
  yayilir, arkada 4 kol dik yukari kalkar, uclari spiral kivrik); kollarda iki sira yuvarlak vantuz (acik pembe-beyaz halka,
  pembe ic, koyu nokta)
- renk: tozlu mor-kahve / gul-gri ten, koyu lif cizgileri; boyali 2-3 ton + hafif kir
Calistir:  blender -b --python plan/blender/assets/gyuki.py -- build      (model + aksiyon + glb + .blend)
           blender -b --python plan/blender/assets/gyuki.py -- prev       (yalniz sekil, gri)
           blender -b --python plan/blender/assets/gyuki.py -- render [views|anims]
           python plan/blender/assets/gyuki.py compose                    (kaynak | model sayfalari, PIL)
Eksenler: Blender Z yukari, on +Y, sag +X -> glTF/Godot +Y yukari, on -Z. 1 birim = 1 m.
Bacak kemikleri (thigh/shin/foot) agirliksiz isaretcidir: foot.R / foot.L = on sag / on sol yerdeki kolun (d / e) basma noktasi.
"""
import math, os, sys, random, json

ROOT_DIR = r"D:\Naruto 3D Game"
TMP = os.path.join(ROOT_DIR, "_tmp", "gyuki")
OUT_GLB = os.path.join(ROOT_DIR, "_tmp", "assets", "glb", "gyuki")
SHOTS = os.path.join(ROOT_DIR, "Ekran görüntüleri", "2026-12-17", "gyuki")
REFS = os.path.join(ROOT_DIR, "refs", "bijuu", "gyuki")
REN = os.path.join(TMP, "render")
BLEND = os.path.join(OUT_GLB, "gyuki.blend")
GLB = os.path.join(OUT_GLB, "gyuki.glb")
TEX = 2048
FPS = 30
N_TAIL = 12
VER = os.environ.get("GY_VER", "v1")

# renkler (sRGB) - Gyuki.png / B_transformed / Hachibi_subduing ortak ton
C_SKIN = (0.64, 0.50, 0.50)
C_SKIN_D = (0.47, 0.34, 0.37)
C_SKIN_L = (0.74, 0.60, 0.58)
C_LINE = (0.30, 0.19, 0.22)
C_NOSE = (0.86, 0.72, 0.62)
C_NOSE_D = (0.70, 0.55, 0.47)
C_NOSTRIL = (0.25, 0.15, 0.15)
C_TOOTH = (0.97, 0.95, 0.90)
C_TOOTH_D = (0.80, 0.77, 0.74)
C_MOUTH = (0.42, 0.20, 0.25)
C_SUCK_RIM = (0.95, 0.90, 0.90)
C_SUCK_IN = (0.86, 0.66, 0.70)
C_SUCK_DOT = (0.30, 0.16, 0.20)

# ---------------------------------------------------------------- bas / yuz
HEAD_C = (0.0, 6.3, 40.8)
HEAD_R = (3.15, 4.0, 5.9)
HEAD_TOP = 46.6
EYE_X, EYE_Z, EYE_R = 1.45, 41.0, 0.80
MOUTH_W = 2.6
MOUTH_Z0 = 37.15
MOUTH_LIFT = 0.75                 # koseler yukari (sirittis)
JAW_GAIN = 1.0
MANTLE_C, MANTLE_R = (0.0, -1.5, 10.0), (12.0, 11.0, 8.0)

TAILS = "abcdefgh"
# harf: (azimut derece: 0 = on +Y, +90 = sag +X, tur)
TENT = {"a": (145.0, "up"), "b": (105.0, "arch"), "c": (70.0, "ground"), "d": (27.0, "ground"),
        "e": (-27.0, "ground"), "f": (-70.0, "ground"), "g": (-105.0, "arch"), "h": (-145.0, "up")}
TL = {"up": 66.0, "arch": 62.0, "ground": 56.0}
K_CONTACT = 6                      # yerdeki kollarda basma noktasi = 5. eklem (tail_x_06 basi)
FOOT_TENT = {"R": "d", "L": "e"}

try:
    import bpy, bmesh
    from mathutils import Vector, Matrix, Quaternion
    from mathutils.bvhtree import BVHTree
    HAVE_BPY = True
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import gedo_mazo as G
    import son_goku as SG
except ImportError:
    HAVE_BPY = False

    class Vector(tuple):
        pass


def V(*a):
    return Vector(a)


def mouth_zc(x):
    return MOUTH_Z0 + MOUTH_LIFT * (x / MOUTH_W) ** 2


def mouth_hz(x):
    k = min(1.0, abs(x) / (MOUTH_W + 0.2))
    return 0.22 + 0.30 * (1 - k * k) ** 0.6


# ====================================================================== ahtapot kollari: sekil cozucu
def tent_radius(u):
    """u = s / L: kok 5.2 m (mantoya gomulu), orta 3.6, uca dogru incelir"""
    if u < 0.10:
        return 6.0 - 0.6 * u / 0.10
    k = (u - 0.10) / 0.90
    return 5.4 * (1 - 0.75 * k ** 1.4)


def tent_root(t):
    az, kind = TENT[t]
    a = math.radians(az)
    zr = {"ground": 7.0, "arch": 10.5, "up": 12.0}[kind]
    k = {"ground": 0.60, "arch": 0.62, "up": 0.58}[kind]
    return V(MANTLE_C[0] + MANTLE_R[0] * k * math.sin(a), MANTLE_C[1] + MANTLE_R[1] * k * math.cos(a), zr)


def hdir(az):
    a = math.radians(az)
    return V(math.sin(a), math.cos(a), 0.0)


def chord_walk(pts, seg, n):
    """yogun cizgi -> n parca, her biri tam 'seg' kiris boyu (kemik boyu). Donus (eklemler, kalan cizgi boyu; tukenirse eksi)"""
    out = [pts[0].copy()]
    i = 0
    cur = pts[0].copy()
    ext = 0.0
    for _ in range(n):
        found = None
        while i < len(pts) - 1:
            a, b = pts[i], pts[i + 1]
            if (b - cur).length >= seg:
                lo, hi = 0.0, 1.0
                for _k in range(32):
                    m = (lo + hi) * 0.5
                    if (a.lerp(b, m) - cur).length < seg:
                        lo = m
                    else:
                        hi = m
                found = a.lerp(b, (lo + hi) * 0.5)
                break
            i += 1
        if found is None:
            d = (pts[-1] - pts[-2]).normalized() if len(pts) > 1 else V(0, 0, 1)
            # cizgi bitti: son noktadan seg kadar uzat
            base = pts[-1] if (pts[-1] - cur).length < seg else cur
            found = cur + (pts[-1] - cur) if False else None
            dd = seg - (pts[-1] - cur).length
            found = pts[-1] + d * max(0.0, dd)
            ext += max(0.0, dd)
            i = len(pts) - 1
        out.append(found)
        cur = found
    rem = 0.0
    if ext > 0:
        rem = -ext
    elif i < len(pts) - 1:
        rem = (pts[i + 1] - cur).length + sum((pts[k + 1] - pts[k]).length for k in range(i + 1, len(pts) - 1))
    return out, rem


def chord_resample(pts, seg, n):
    return chord_walk(pts, seg, n)[0]


def curl_poly(p, d, up_ref, L, kappa_fn, tilt=0.0, step=0.25):
    """p'den d yonunde, egrilik kappa_fn(s) (derece / m) ile bukulen yogun cizgi. Bukulme ekseni: d x (up dondurulmus tilt)"""
    pts = [p.copy()]
    d = d.normalized()
    s = 0.0
    while s < L:
        k = math.radians(kappa_fn(s)) * step
        up = up_ref - d * up_ref.dot(d)
        if up.length < 1e-5:
            up = V(1, 0, 0) - d * d.x
        up.normalize()
        side = d.cross(up)
        bend = (up * math.cos(math.radians(tilt)) + side * math.sin(math.radians(tilt))).normalized()
        d = (d * math.cos(k) + bend * math.sin(k)).normalized()
        up_ref = (up_ref * math.cos(k) - d * 0.0) if False else up_ref
        p = p + d * step
        pts.append(p.copy())
        s += step
    return pts


def bezier_pts(p0, p1, p2, p3, n=120):
    out = []
    for i in range(n + 1):
        t = i / n
        mt = 1 - t
        out.append(p0 * (mt ** 3) + p1 * (3 * mt * mt * t) + p2 * (3 * mt * t * t) + p3 * (t ** 3))
    return out


def free_dense(t, o):
    """serbest (havadaki) kol: azimut + yukselme egrisi + uc kivrimi. o: parametreler"""
    az0, kind = TENT[t]
    L = TL[kind]
    az = az0 + o.get("sweep", 0.0)
    lift = o.get("lift", 0.0)
    wave = o.get("wave", 0.0); ph = o.get("phase", 0.0); wk = o.get("wk", 0.22)
    curl = o.get("curl", 1.0)
    lat = o.get("lat", 0.0)               # yana kivrilma (derece / m)
    if kind == "up":
        th0 = 58.0 + lift * 0.5

        def kap(s):
            k = 2.2 + lift * 0.02 if s < 14 else (-0.12 if s < L - 18 else -10.5 * curl)
            return k + wave * math.cos(ph - wk * s) * (s / L)
    elif kind == "arch":
        th0 = 40.0 + lift * 0.5

        def kap(s):
            k = 3.4 + lift * 0.03 if s < 12 else (-0.45 + lift * 0.02 if s < L - 17 else -10.0 * curl)
            return k + wave * math.cos(ph - wk * s) * (s / L)
    else:
        th0 = -12.0 + lift * 0.6

        def kap(s):
            k = 0.6 + lift * 0.03 if s < 10 else (lift * 0.025 if s < L - 17 else 10.0 * curl)
            return k + wave * math.cos(ph - wk * s) * (s / L)
    a = math.radians(th0)
    h = hdir(az)
    d = h * math.cos(a) + V(0, 0, math.sin(a))
    up = V(0, 0, 1)
    tilt = o.get("tilt", {"up": -20.0 * math.copysign(1, az0), "arch": -20.0 * math.copysign(1, az0), "ground": -65.0 * math.copysign(1, az0)}[kind])
    pts = [tent_root(t)]
    p = pts[0].copy()
    s = 0.0
    step = 0.25
    while s < L + 2.0:
        k = math.radians(kap(s)) * step
        upv = up - d * up.dot(d)
        if upv.length < 1e-4:
            upv = h - d * h.dot(d)
        upv.normalize()
        side = d.cross(upv)
        bend = (upv * math.cos(math.radians(tilt)) + side * math.sin(math.radians(tilt))).normalized()
        d = (d * math.cos(k) + bend * math.sin(k)).normalized()
        if lat:
            q = Quaternion((0, 0, 1), math.radians(lat) * step * (s / L))
            d = q @ d
        p = p + d * step
        pts.append(p.copy())
        s += step
    return pts


def reach_dense(t, C, tC, o, kc=K_CONTACT):
    """kok -> C (kc. eklemde tam C) Bezier, sonra tC yonunde duz + uc kivrimi. Donus (yogun cizgi, h, ulasti_mi)"""
    az0, kind = TENT[t]
    L = TL[kind]
    seg = L / N_TAIL
    sC = kc * seg
    p0 = tent_root(t)
    a = math.radians({"ground": 10.0, "arch": 24.0, "up": 22.0}[kind] + o.get("lift0", 0.0))
    d0 = hdir(az0 + o.get("sweep0", 0.0)) * math.cos(a) + V(0, 0, math.sin(a))
    tC = tC.normalized()
    ok = True
    if (C - p0).length > sC * 0.995:
        C = p0 + (C - p0).normalized() * sC * 0.995
        ok = False

    tin = (tC + V(0, 0, -o.get("dip", 0.40))).normalized()      # ice gelis: hafif yukaridan iner (onceki eklemler yere girmesin)
    dist = (C - p0).length
    hh0 = dist * 0.33 * o.get("hk", 1.0)
    base = bezier_pts(p0, p0 + d0 * hh0, C - tin * hh0, C, 160)
    nb = len(base) - 1

    def build(hump):
        # kemer: taban egrisine yukari kambur (uzunluk kamburla tekduze artar -> ikiye bolme guvenli)
        return [q + V(0, 0, hump * math.sin(math.pi * i / nb) ** 1.2) for i, q in enumerate(base)]
    lo, hi = 0.0, sC * 1.2
    best = 0.0
    for _ in range(40):
        m = (lo + hi) * 0.5
        J, rem = chord_walk(build(m), seg, kc)
        if rem < 0:
            lo = m
        else:
            hi = m
        best = m
        if abs(rem) < 0.002:
            break
    P = build(best)
    rest = L - sC + 2.0
    curl = o.get("curl", 1.0)
    lcurl = 17.0
    tilt = o.get("tilt", -65.0 * math.copysign(1, az0))
    sflat = rest - lcurl - 2.0

    def kap(s):
        return o.get("bend", 0.0) if s < sflat else 9.5 * curl
    tail = free_from(C, tC, rest, kap, tilt, o.get("lat", 1.2 * math.copysign(1, az0)))
    return P + tail[1:], best, ok


def free_from(p, d, L, kap, tilt, lat=0.0, step=0.25):
    pts = [p.copy()]
    d = d.normalized()
    up = V(0, 0, 1)
    s = 0.0
    while s < L:
        k = math.radians(kap(s)) * step
        upv = up - d * up.dot(d)
        if upv.length < 1e-4:
            upv = V(1, 0, 0)
        upv.normalize()
        side = d.cross(upv)
        bend = (upv * math.cos(math.radians(tilt)) + side * math.sin(math.radians(tilt))).normalized()
        d = (d * math.cos(k) + bend * math.sin(k)).normalized()
        if lat:
            d = Quaternion((0, 0, 1), math.radians(lat) * step) @ d
        p = p + d * step
        pts.append(p.copy())
        s += step
    return pts


def rest_contact(t):
    """yerdeki kolun dinlenme basma noktasi (C) ve yonu"""
    az0, kind = TENT[t]
    p0 = tent_root(t)
    h = hdir(az0)
    seg = TL[kind] / N_TAIL
    C = V(p0.x, p0.y, 0) + h * 22.5
    C.z = tent_radius(K_CONTACT / N_TAIL) + 0.12
    return C, h


def ground_fix(J, L, it=3):
    """eklemleri yerin ustunde tut (merkez z >= yaricap + pay), kemik boylarini koru"""
    seg = L / N_TAIL
    for _ in range(it):
        for k in range(1, len(J)):
            r = tent_radius(k / N_TAIL) + 0.08
            if J[k].z < r:
                J[k].z = r
        for k in range(1, len(J)):
            d = J[k] - J[k - 1]
            J[k] = J[k - 1] + d.normalized() * seg
    return J


def tent_joints(t, o=None, mode=None):
    """dinlenme ya da poz: kalca yerel uzayda 13 eklem (kok + 12 kemik ucu)"""
    o = o or {}
    az0, kind = TENT[t]
    L = TL[kind]; seg = L / N_TAIL
    w = o.get("reach_w", 1.0 if kind == "ground" else 0.0)
    Jf = None
    if w < 1.0:
        Jf = chord_resample(free_dense(t, o), seg, N_TAIL)
    if w > 0.0:
        if "C" in o:
            C, tC = o["C"], o.get("tC", hdir(az0))
        else:
            C, tC = rest_contact(t)
        P, h, ok = reach_dense(t, C, tC, o, o.get("kc", K_CONTACT))
        Jr = chord_resample(P, seg, N_TAIL)
        if Jf is None:
            J = Jr
        else:
            J = [a.lerp(b, w) for a, b in zip(Jf, Jr)]
            for k in range(1, len(J)):
                J[k] = J[k - 1] + (J[k] - J[k - 1]).normalized() * seg
    else:
        J = Jf
    if o.get("no_ground"):
        return J
    return ground_fix(J, L)


def dense_rest(t):
    """dinlenme orta cizgisi (ag icin yogun): eklemlerden catmull"""
    J = tent_joints(t)
    return J


# ====================================================================== iskelet (dinlenme, on +Y, sag +X)
REST_J = {}


def rig_def():
    B = [("root", V(0, 0, 0), V(0, 4, 0), None),
         ("hips", V(0, -1.5, 10.5), V(0, -1.2, 17.0), "root"),
         ("spine_01", V(0, -1.2, 17.0), V(0, -0.6, 23.0), "hips"),
         ("spine_02", V(0, -0.6, 23.0), V(0, -0.6, 29.0), "spine_01"),
         ("chest", V(0, -0.6, 29.0), V(0, -0.5, 36.0), "spine_02"),
         ("neck_01", V(0, -0.5, 36.0), V(0, 3.5, 39.0), "chest"),
         ("head", V(0, 3.5, 39.0), V(0, 3.5, 46.0), "neck_01"),
         ("jaw", V(0, 5.6, 38.0), V(0, 10.4, 36.0), "head"),
         ("mouth", V(0, 12.2, 37.2), V(0, 16.2, 37.2), "head"),
         ("head_top", V(0, 6.0, HEAD_TOP), V(0, 6.0, HEAD_TOP + 2.0), "head"),
         ("belly", V(0, 4.0, 21.0), V(0, 10.0, 21.0), "spine_01")]
    for s, sx in (("R", 1), ("L", -1)):
        def X(v):
            return V(v.x * sx, v.y, v.z)
        B += [("ear." + s, X(V(3.4, 4.6, 41.8)), X(V(4.8, 4.4, 42.4)), "head")]
        sh = V(14.2, -1.0, 35.6); el = V(21.0, -5.0, 22.5); wr = V(22.5, 6.0, 10.0); kn = V(22.5, 10.0, 6.0)
        B += [("clavicle." + s, X(V(3.0, -1.0, 37.0)), X(sh), "chest"),
              ("upper_arm." + s, X(sh), X(el), "clavicle." + s),
              ("forearm." + s, X(el), X(wr), "upper_arm." + s),
              ("hand." + s, X(wr), X(kn), "forearm." + s)]
        for i, ox in enumerate((-2.7, -0.9, 0.9, 2.7)):
            base = kn + V(ox, -0.15 * abs(ox), 0.2)
            j1 = base + V(0, 2.3, -1.6)
            j2 = j1 + V(0, 0.6, -1.7)
            B += [("finger%d_1.%s" % (i + 1, s), X(base), X(j1), "hand." + s),
                  ("finger%d_2.%s" % (i + 1, s), X(j1), X(j2), "finger%d_1.%s" % (i + 1, s))]
        B += [("thumb_1." + s, X(V(19.7, 8.6, 8.2)), X(V(18.5, 11.4, 6.4)), "hand." + s),
              ("thumb_2." + s, X(V(18.5, 11.4, 6.4)), X(V(18.3, 13.0, 4.8)), "thumb_1." + s)]
        # bacak YOK: agirliksiz isaretci zinciri, ayak = on yerdeki kolun basma noktasi
        C, h = rest_contact(FOOT_TENT[s])
        th = V(6.0 * sx, 0.0, 8.0)
        kn_ = th.lerp(C, 0.5) + V(0, 2.0, 3.0)
        B += [("thigh." + s, th, kn_, "hips"),
              ("shin." + s, kn_, C, "thigh." + s),
              ("foot." + s, C, C + h * 4.0, "shin." + s)]
    for t in TAILS:
        J = tent_joints(t)
        REST_J[t] = J
        prev = "hips"
        for k in range(N_TAIL):
            nm = "tail_%s_%02d" % (t, k + 1)
            B.append((nm, J[k].copy(), J[k + 1].copy(), prev)); prev = nm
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
    E = G.ellipsoid
    # manto (kollarin ciktigi alt govde) + bel + gogus kafesi
    add(E("hp_mantle", V(*MANTLE_C), MANTLE_R, col=col, seg=48), ["hips"], 4.0)
    tz = [13.0, 17.0, 21.0, 25.0, 29.0, 33.0, 36.5, 39.5]
    tyc = [-1.5, -0.8, 0.0, 0.3, 0.3, -0.3, -1.2, -2.6]
    trx = [11.0, 10.2, 10.4, 11.6, 12.8, 13.2, 12.0, 8.5]
    tryy = [9.6, 8.8, 8.6, 9.0, 9.6, 9.4, 8.2, 6.0]
    add(G.tube("hp_torso", [V(0, y, z) for y, z in zip(tyc, tz)], list(zip(trx, tryy)), ring=48, sub=5, col=col, cap0=0.9, cap1=0.6),
        ["hips", "spine_01", "spine_02", "chest"], 5.0)
    for sx in (1, -1):
        add(E("hp_pec%d" % sx, V(5.8 * sx, 7.0, 32.3), (6.4, 3.6, 4.8), col=col, seg=36), ["chest"], 3.0)
        add(E("hp_lat%d" % sx, V(9.8 * sx, -2.5, 29.5), (5.2, 7.2, 8.0), col=col, seg=32), ["spine_02", "chest"], 4.0)
        for k, zz in enumerate((27.2, 23.6, 20.0)):
            add(E("hp_ab%d_%d" % (sx, k), V(2.3 * sx, 7.7 - 0.2 * k, zz), (2.3, 1.3, 1.6), col=col, seg=24), ["spine_02" if k == 0 else "spine_01"], 3.0)
        add(E("hp_obl%d" % sx, V(8.4 * sx, 3.8, 22.0), (3.2, 4.0, 5.5), col=col, seg=28), ["spine_01"], 3.0)
        # trapez: basin iki yaninda alin hizasina kadar yukselen kas kumbeti
        add(E("hp_trap%d" % sx, V(7.6 * sx, -2.0, 39.6), (6.6, 6.0, 6.0), col=col, seg=36), ["chest", "clavicle." + ("R" if sx > 0 else "L")], 4.0)
    add(E("hp_back", V(0, -6.5, 33.0), (12.0, 5.5, 8.5), col=col, seg=40), ["chest", "spine_02"], 4.0)
    # bas
    hc = V(*HEAD_C)
    add(E("hp_head", hc, HEAD_R, col=col, seg=48), ["head"], 3.0)
    add(E("hp_forehead", V(0, 6.5, 44.6), (3.4, 3.2, 2.6), col=col, seg=36), ["head"], 3.0)
    add(G.tube("hp_hornridge", [V(-3.3, 5.2, 45.0), V(-1.6, 5.9, 46.2), V(0, 6.1, 46.5), V(1.6, 5.9, 46.2), V(3.3, 5.2, 45.0)],
               [(1.1, 1.0)] * 5, ref=V(0, 1, 0), ring=20, sub=3, col=col, cap0=0.8, cap1=0.8), ["head"], 3.0)
    add(E("hp_muzzle", V(0, 8.3, 37.7), (2.95, 2.5, 2.3), col=col, seg=40), ["head"], 3.0)
    add(E("hp_nose", V(0, 10.15, 39.0), (1.6, 1.0, 0.95), col=col, seg=32), ["head"], 3.0)
    add(E("hp_lip", V(0, 9.75, 37.8), (2.7, 0.95, 0.6), col=col, seg=32), ["head"], 3.0)
    # catik kas: dis uclar yukari, ortada asagi V (ofke)
    BROW = [(-3.0, 8.6, 42.8), (-1.75, 9.65, 42.2), (-0.4, 10.0, 41.8), (0.4, 10.0, 41.8), (1.75, 9.65, 42.2), (3.0, 8.6, 42.8)]
    add(G.tube("hp_brow", [V(*p) for p in BROW], [(0.55, 0.5), (0.72, 0.6), (0.6, 0.5), (0.6, 0.5), (0.72, 0.6), (0.55, 0.5)], ref=V(0, 1, 0),
               ring=20, sub=4, col=col, cap0=0.8, cap1=0.8), ["head"], 3.0)
    for sx in (1, -1):
        add(E("hp_cheek%d" % sx, V(2.45 * sx, 8.4, 39.8), (1.2, 1.4, 1.4), col=col, seg=24), ["head"], 3.0)
        add(E("hp_jowl%d" % sx, V(2.6 * sx, 7.5, 36.6), (1.2, 2.2, 1.5), col=col, seg=24), ["jaw", "head"], 3.0)
        # kulak: kucuk yuvarlak, boynuz altinda yana bakar
        s_ = "R" if sx > 0 else "L"
        add(E("hp_ear" + s_, V(3.9 * sx, 4.6, 42.0), (1.0, 1.2, 1.35), col=col, seg=24), ["ear." + s_], 1.5)
    add(E("hp_jaw", V(0, 8.0, 35.8), (2.8, 2.5, 1.5), col=col, seg=36), ["jaw"], 3.0)
    add(E("hp_chin", V(0, 9.2, 35.3), (1.8, 1.1, 1.0), col=col, seg=28), ["jaw"], 3.0)
    add(G.tube("hp_goatee", [V(0, 8.7, 35.4), V(0, 9.5, 34.0), V(0, 9.8, 32.3), V(0, 9.3, 30.6), V(0, 8.6, 29.6)],
               [(1.5, 1.2), (1.35, 1.05), (1.0, 0.8), (0.55, 0.45), (0.1, 0.1)], ref=V(1, 0, 0), ring=20, sub=4, col=col, cap0=0.6, cap1=0.3),
        ["jaw"], 2.0)
    # omuz / kollar / eller
    for s, sx in (("R", 1), ("L", -1)):
        add(E("hp_delt" + s, V(14.0 * sx, -1.0, 36.4), (6.2, 6.8, 6.6), col=col, seg=36), ["clavicle." + s, "upper_arm." + s], 4.0)
        a, b_ = H("upper_arm." + s), T("upper_arm." + s); d = (b_ - a).normalized()
        add(G.tube("hp_uarm" + s, [a - d * 1.0, a + d * 5.0, a + d * 11.0, b_ + d * 0.8], [(5.6, 5.6), (5.6, 5.3), (5.0, 4.7), (4.6, 4.6)],
                   ref=V(0, 1, 0), ring=28, col=col), ["upper_arm." + s], 3.0)
        add(E("hp_bicep" + s, a + d * 8.0 + V(0, 2.8, 0.5), (3.6, 3.0, 4.8), col=col, seg=28), ["upper_arm." + s], 3.0)
        a, b_ = H("forearm." + s), T("forearm." + s); d = (b_ - a).normalized()
        add(G.tube("hp_farm" + s, [a - d * 1.2, a + d * 3.5, a + d * 9.0, b_ + d * 0.4], [(4.8, 4.8), (5.8, 5.2), (4.8, 4.3), (3.6, 3.3)],
                   ref=V(0, 1, 0), ring=28, col=col), ["forearm." + s], 3.0)
        a, b_ = H("hand." + s), T("hand." + s); d = (b_ - a).normalized()
        add(G.tube("hp_hand" + s, [a - d * 0.5, a + d * 2.6, b_ + d * 0.5], [(3.6, 2.9), (4.0, 2.6), (3.8, 2.2)], ref=V(1, 0, 0), ring=24, col=col,
                   cap1=0.6), ["hand." + s], 2.0)
        for i in range(1, 5):
            n1 = "finger%d_1.%s" % (i, s); n2 = "finger%d_2.%s" % (i, s)
            a, m_, b_ = H(n1), T(n1), T(n2)
            d = (b_ - a).normalized()
            r0 = 1.2 if i in (2, 3) else 1.05
            add(G.tube("hp_" + n1, [a - (m_ - a).normalized() * 0.8, a, m_, b_ + d * 0.2], [(r0, r0 * 0.9), (r0, r0 * 0.9), (r0 * 0.95, r0 * 0.85), (r0 * 0.75, r0 * 0.7)],
                       ref=V(1, 0, 0), ring=14, sub=3, col=col, cap1=0.7), [n1, n2], 1.0)
        a, m_, b_ = H("thumb_1." + s), T("thumb_1." + s), T("thumb_2." + s)
        add(G.tube("hp_thumb" + s, [a, m_, b_], [(1.3, 1.1), (1.1, 1.0), (0.85, 0.8)], ref=V(1, 0, 0), ring=14, sub=3, col=col, cap0=0.6, cap1=0.7),
            ["thumb_1." + s, "thumb_2." + s], 1.0)
    # kol kokleri (manto ile kaynasan baslangic; asil kol ayri ag - kok tupu kol aginin ICINDE kalir)
    for t in TAILS:
        J = REST_J[t]
        L = TL[TENT[t][1]]
        pts = [J[0] + (J[1] - J[0]) * (k / 4.0) * 1.4 for k in range(5)]
        add(G.tube("hp_troot" + t, pts, [(tent_radius(k / 4.0 * 0.12) * 0.93,) * 2 for k in range(5)], ref=V(0, 0, 1), ring=24, sub=2, col=col,
                   cap0=0.8, cap1=None), ["hips", "tail_%s_01" % t], 2.0)
    return parts


# ====================================================================== on izleme (sekil, gri)
def build_tent_preview(col, joints=None):
    objs = []
    for t in TAILS:
        J = (joints or REST_J)[t]
        L = TL[TENT[t][1]]
        P = G.catmull([p.copy() for p in J], 6)
        rads = []
        for i in range(len(P)):
            u = i / (len(P) - 1)
            r = tent_radius(u)
            rads.append((r, r))
        o = G.tube("pv_tent_" + t, P, rads, ref=V(0, 0, 1), ring=20, sub=1, col=col, cap0=0.8, cap1=0.5)
        objs.append(o)
    return objs


def prev():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    hcol = bpy.data.collections.new("gy_high"); sc.collection.children.link(hcol)
    bdef = rig_def()
    parts = build_high(bdef, hcol)
    tents = build_tent_preview(hcol)
    m = bpy.data.materials.new("g"); m.use_nodes = True
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.42, 0.28, 0.29, 1)
    for o in [p[0] for p in parts] + tents:
        o.data.materials.clear(); o.data.materials.append(m)
        for p in o.data.polygons:
            p.use_smooth = True
    sc2, co = G.render_setup()
    SG.matte_ground()
    sc.render.resolution_x, sc.render.resolution_y = (800, 600)
    sc.eevee.taa_render_samples = 4
    out = os.path.join(TMP, "prev"); os.makedirs(out, exist_ok=True)
    tag = os.environ.get("TAG", "p")
    G.shoot(sc, co, os.path.join(out, tag + "_front.png"), (0, 170, 30), (0, 0, 28), 35)
    G.shoot(sc, co, os.path.join(out, tag + "_side.png"), (170, 0, 30), (0, -4, 28), 35)
    G.shoot(sc, co, os.path.join(out, tag + "_q34.png"), (-120, 130, 45), (0, -2, 28), 35)
    G.shoot(sc, co, os.path.join(out, tag + "_back.png"), (70, -150, 45), (0, -4, 28), 35)
    G.shoot(sc, co, os.path.join(out, tag + "_head.png"), (-14, 40, 42), (0, 6, 41), 50)
    G.shoot(sc, co, os.path.join(out, tag + "_top.png"), (0, 10, 190), (0, 0, 0), 35)
    print("PREV_OK")


# ====================================================================== govde: birlesim -> voksel -> agiz / goz oyugu -> sadelestir -> UV
def mouth_cutter(bvh, col):
    pts, rads = [], []
    n = 15
    for i in range(n):
        x = -MOUTH_W - 0.2 + (2 * MOUTH_W + 0.4) * i / (n - 1)
        z = mouth_zc(x)
        hit = bvh.ray_cast(V(x, 60, z), V(0, -1, 0), 80)
        y = hit[0].y if hit[0] else 10.0
        pts.append(V(x, y - 0.75, z))
        rads.append((max(0.14, mouth_hz(x)), 1.6))
    return G.tube("cut_mouth", pts, rads, ref=V(0, 0, 1), ring=24, sub=3, col=col, cap0=0.9, cap1=0.9)


def eye_frame(bvh, sx):
    acc = V(0, 0, 0)
    p = None
    for dx, dz in ((0, 0), (0.4, 0), (-0.4, 0), (0, 0.3), (0, -0.3)):
        hh = bvh.ray_cast(V(EYE_X * sx + dx, 60, EYE_Z + dz), V(0, -1, 0), 80)
        if hh[0] is not None:
            acc += hh[1]
            if dx == 0 and dz == 0:
                p = hh[0]
    n = acc.normalized()
    Up = (V(0, 0, 1) - n * n.z).normalized()
    Xo = (V(sx, 0, 0) - n * n.x * sx).normalized()
    Xo = (Xo - Up * Xo.dot(Up)).normalized()
    return p, n, Up, Xo


def make_body(parts, hcol, gcol, target=54000):
    bm = bmesh.new()
    for o, _, _ in parts:
        bm.from_mesh(o.data)
    uni = G.obj_from_bm("gy_union", bm, (), hcol)
    mr = uni.modifiers.new("rm", 'REMESH'); mr.mode = 'VOXEL'; mr.voxel_size = 0.2; mr.adaptivity = 0.0
    ms = uni.modifiers.new("sm", 'SMOOTH'); ms.factor = 0.5; ms.iterations = 5
    G.apply_mods(uni)
    print('GY remesh tris', len(uni.data.polygons))
    bvh_pre = BVHTree.FromObject(uni, bpy.context.evaluated_depsgraph_get())
    pc = bpy.data.objects.new('_precut', uni.data.copy()); hcol.objects.link(pc)
    cut = mouth_cutter(bvh_pre, hcol)
    bmc = bmesh.new(); bmc.from_mesh(cut.data)
    for sx in (1, -1):
        p, n, Up, Xo = eye_frame(bvh_pre, sx)
        Zt = Xo.cross(n).normalized()
        rot = Matrix((Xo, n, Zt)).transposed().to_quaternion()
        e = G.ellipsoid("cut_eye", p + n * 0.22, (EYE_R * 1.08, 0.55, EYE_R * 1.02), col=hcol, seg=32, rot=rot)
        bmc.from_mesh(e.data); bpy.data.objects.remove(e)
    bmc.to_mesh(cut.data); bmc.free()
    mc = cut.modifiers.new('rm', 'REMESH'); mc.mode = 'VOXEL'; mc.voxel_size = 0.08
    G.apply_mods(cut)
    md = uni.modifiers.new("b", 'BOOLEAN'); md.object = cut; md.operation = 'DIFFERENCE'; md.solver = 'EXACT'
    G.apply_mods(uni)
    bpy.data.objects.remove(cut)
    bmn = bmesh.new(); bmn.from_mesh(uni.data)
    bmesh.ops.recalc_face_normals(bmn, faces=bmn.faces); bmn.to_mesh(uni.data); bmn.free()
    nt = sum(len(p.vertices) - 2 for p in uni.data.polygons)
    print("GY union tris", nt)
    body = bpy.data.objects.new("Gyuki_body", uni.data.copy()); gcol.objects.link(body)
    md = body.modifiers.new("dec", 'DECIMATE'); md.ratio = target / nt; md.use_symmetry = True; md.symmetry_axis = 'X'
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
    print("GY body tris", len(body.data.polygons))
    return body, bvh_pre


# ---------------------------------------------------------------------- govde boyama
def paint_body(geo, bdef, bvh_pre):
    import numpy as np
    pos, nrm, ao = geo["pos"], geo["nrm"], geo["ao"]
    valid = pos[..., 0] > -9000
    pt = SG.Painter(pos, nrm, valid)
    P, Nn = pt.P, pt.N
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    xa = np.abs(x)
    rnd = random.Random(8)
    bone = {b[0]: b for b in bdef}
    hc = np.array(HEAD_C)
    dh = (P - hc) / np.array([HEAD_R[0] + 1.6, HEAD_R[1] + 3.0, HEAD_R[2] + 2.0])
    head_zone = (np.sum(dh * dh, 1) < 1.0) & (z > 33.0) & (xa < 5.4)
    face = head_zone & (y > HEAD_C[1] + 1.0) & (Nn[:, 1] > -0.2)
    hidx = np.nonzero(head_zone)[0]
    hx, hz_ = x[hidx], z[hidx]
    # agiz oyugu ici
    mouth = np.zeros(len(P), dtype=bool)
    win = (xa < MOUTH_W + 0.5) & (np.abs(z - (MOUTH_Z0 + MOUTH_LIFT * (x / MOUTH_W) ** 2)) < 1.0) & (y > 6)
    for i in np.nonzero(win)[0]:
        h = bvh_pre.ray_cast(Vector((x[i], 60.0, z[i])), Vector((0, -1, 0)), 80)
        if h[0] is not None and y[i] < h[0].y - 0.25:
            mouth[i] = True
    # burun (acik ten), burun delikleri
    dn = ((x / 1.75) ** 2 + ((z - 39.0) / 1.05) ** 2)
    nose = head_zone & (dn < 1.0) & (y > 9.7) & (Nn[:, 1] > 0.1)
    nostril = np.zeros(len(P))
    for sx in (1, -1):
        rx = (x - sx * 0.70); rz = (z - 38.55)
        d = (rx / 0.36) ** 2 + (rz / 0.26) ** 2
        nostril = np.maximum(nostril, ((d < 1.0) & nose & (Nn[:, 2] < 0.35)) * 1.0)

    def fstroke(pl, w, zone, ids=hidx, px=hx, py=hz_):
        dist, hw = SG.poly_dist(px, py, pl, lambda t: w * np.sin(np.pi * np.clip(t, 0, 1)) ** 0.5 + 0.012)
        out = np.zeros(len(P))
        out[ids] = zone[ids] * np.clip((hw - dist) / 0.05 + 0.5, 0, 1)
        return out
    fl = np.zeros(len(P))
    fz = face & ~nose
    # alin + yuz dikey lif cizgileri (Gyuki.png, B_transformed: yuz boyunca uzun dikey cizgiler)
    for k, xx in enumerate((0.0, 0.75, 1.5, 2.25, 2.95)):
        for sx in ((1,) if xx == 0 else (1, -1)):
            x0 = xx * sx
            fl = np.maximum(fl, fstroke([(x0 * 0.92, 42.5 + 0.25 * abs(xx)), (x0, 44.4), (x0 * 1.04, 46.3)], 0.07, fz))
    for sx in (1, -1):
        for xx in (2.2, 2.9):
            fl = np.maximum(fl, fstroke([(sx * xx, 40.3), (sx * (xx + 0.1), 38.9), (sx * (xx + 0.0), 37.8)], 0.06, fz))   # yanak cizgileri
        fl = np.maximum(fl, fstroke([(sx * 0.3, 41.75), (sx * 1.6, 42.05), (sx * 2.9, 42.6)], 0.13, fz))          # kas alti (catik)
        fl = np.maximum(fl, fstroke([(sx * 0.5, 41.5), (sx * 0.7, 40.6), (sx * 0.85, 40.0)], 0.05, fz))           # burun koprusu
        fl = np.maximum(fl, fstroke([(sx * 1.85, 39.9), (sx * 2.3, 38.8), (sx * 2.7, 37.75)], 0.07, fz))           # burun-agiz
    # burun ustu yatay cizgi (Gyuki.png: burun kaydi)
    nl = fstroke([(-1.4, 39.35), (0, 39.45), (1.4, 39.35)], 0.05, nose)
    # dudak cevresi: agiz yarigi kenari koyu
    lip = np.zeros(len(P))
    lz = (xa < MOUTH_W + 0.4) & (np.abs(z - (MOUTH_Z0 + MOUTH_LIFT * (x / MOUTH_W) ** 2)) < 0.75) & ~mouth & head_zone & (Nn[:, 1] > -0.3)
    lip[lz] = 1.0
    # kulak ici
    earin = np.zeros(len(P))
    for sx in (1, -1):
        de = ((x - 4.35 * sx) / 0.75) ** 2 + ((y - 4.7) / 0.9) ** 2 + ((z - 42.0) / 0.95) ** 2
        earin = np.maximum(earin, ((de < 1.0) & (Nn[:, 0] * sx > 0.4)) * 1.0)
    # gogus / karin kas cizgileri (on izdusum)
    torso = (z > 14) & (z < 38) & (Nn[:, 1] > 0.15) & (xa < 13) & ~head_zone
    tidx = np.nonzero(torso)[0]
    tx, tz = x[tidx], z[tidx]

    def tstroke(pl, w):
        return fstroke(pl, w, torso, tidx, tx, tz)
    bl = np.zeros(len(P))
    for sx in (1, -1):
        bl = np.maximum(bl, tstroke([(sx * 0.4, 28.6), (sx * 3.5, 27.9), (sx * 7.0, 28.3), (sx * 9.6, 30.0), (sx * 10.4, 31.5)], 0.10))   # gogus alt kenari
        bl = np.maximum(bl, tstroke([(sx * 2.0, 35.0), (sx * 5.5, 33.8), (sx * 9.5, 34.6)], 0.06))
        for zz in (25.4, 21.8, 18.4):
            bl = np.maximum(bl, tstroke([(sx * 0.5, zz), (sx * 2.4, zz + 0.3), (sx * 4.4, zz)], 0.07))
        bl = np.maximum(bl, tstroke([(sx * 4.8, 27.5), (sx * 5.0, 22.5), (sx * 4.6, 17.0)], 0.07))                          # karin yan
        bl = np.maximum(bl, tstroke([(sx * 7.0, 27.0), (sx * 8.6, 23.0), (sx * 8.3, 18.0)], 0.06))
        for k in range(4):
            zz = 27.0 - 2.4 * k
            bl = np.maximum(bl, tstroke([(sx * 8.8, zz + 0.8), (sx * 10.4, zz - 0.4)], 0.05))                               # serratus
    bl = np.maximum(bl, tstroke([(0, 34.5), (0.05, 24.0), (0, 15.5)], 0.07))
    # --- uzun lif cizgileri (her yerde ince koyu cizgi: Gyuki.png'deki tahta lifi gibi kas cizgileri)
    limbs = []
    for s_ in ("R", "L"):
        for bn, r in (("upper_arm." + s_, 7.0), ("forearm." + s_, 6.6), ("hand." + s_, 5.0), ("clavicle." + s_, 6.0)):
            limbs.append((np.array(bone[bn][1]), np.array(bone[bn][2]), r))
    okpt = ~mouth & ~nose & ~(face & (z > 39.6) & (xa < 3.3) & (z < 43.3))

    def flow(p, n, swirl):
        dwn = None
        for a, b, r in limbs:
            ab = b - a; t = max(0.0, min(1.0, float((p - a) @ ab / (ab @ ab))))
            if np.linalg.norm(p - (a + ab * t)) < r:
                dwn = ab / np.linalg.norm(ab); break
        if dwn is None:
            if np.sum(((p - hc) / np.array([6.0, 7.0, 8.0])) ** 2) < 1:
                dwn = np.array([0.0, 0.0, -1.0])
            elif p[2] < 15:
                dwn = np.array([p[0], p[1] + 1.5, -6.0])
                dwn /= np.linalg.norm(dwn)
            else:
                dwn = np.array([0.18 * np.sign(p[0]) * min(1.0, abs(p[0]) / 10.0), 0.0, -1.0])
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
        if np.sum((P[k] - p) ** 2) > 2.0:
            return None
        return k

    def trace(k0, length, swirl, sgn):
        pts = [P[k0].copy()]; nrm = [Nn[k0].copy()]
        k = k0; step = 0.5; tr = 0.0
        while tr < length:
            d = flow(P[k], Nn[k], swirl)
            if d is None:
                break
            k2 = snap(P[k] + d * step * sgn)
            if k2 is None or not okpt[k2] or k2 == k:
                break
            k = k2; tr += step
            pts.append(P[k].copy()); nrm.append(Nn[k].copy())
        return pts, nrm

    def band(pts, nrm, W):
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
        hw = W * np.sin(np.pi * np.clip(bt, 0, 1)) ** 0.6 + 0.01
        face_ = np.sum(Nn[ids] * bn, 1) > 0.35
        acc = np.clip((hw - best) / 0.04 + 0.5, 0, 1) * face_ * okpt[ids]
        pt.mark[ids] = np.maximum(pt.mark[ids], acc)

    cand = np.nonzero(okpt & ~face)[0]
    rng = np.random.default_rng(5); rng.shuffle(cand)
    seeds = []; MIN_D = 2.3
    from mathutils.kdtree import KDTree
    kd = KDTree(6000); nk = 0
    for ci in cand[:120000]:
        p = P[ci]
        if nk:
            co, _, dist = kd.find(Vector(p))
            if dist < MIN_D:
                continue
        kd.insert(Vector(p), nk); nk += 1; kd.balance()
        seeds.append(ci)
        if nk >= 5900:
            break
    print("GY lif cizgileri", len(seeds))
    for ci in seeds:
        swirl = math.radians(rnd.uniform(-10, 10))
        Lb = rnd.uniform(3.0, 7.5); W = rnd.uniform(0.05, 0.085)
        fw, fn = trace(ci, Lb, swirl, 1.0)
        bw, bnn = trace(ci, Lb * 0.5, swirl, -1.0)
        pts = list(reversed(bw))[:-1] + fw; nr = list(reversed(bnn))[:-1] + fn
        band(pts, nr, W)
    # --- renk birlestirme (sRGB)
    nz = SG.vnoise(P, 0.08, 1) * 0.6 + SG.vnoise(P, 0.3, 2) * 0.4
    grain = SG.vnoise(P, 2.4, 3)
    aov = ao.reshape(-1)[pt.idx]
    t_ao = np.clip((aov - 0.50) / 0.12, 0, 1)
    down = np.clip((-Nn[:, 2] - 0.45) / 0.15, 0, 1)
    sh = np.clip(t_ao * (1 - 0.6 * down), 0, 1)[:, None]
    col = np.array(C_SKIN) * (0.94 + 0.12 * nz)[:, None] * (0.97 + 0.05 * grain)[:, None]
    col = col * sh + np.array(C_SKIN_D) * (1 - sh)
    top = np.clip((Nn[:, 2] - 0.5) / 0.2, 0, 1) * t_ao * (SG.vnoise(P, 0.22, 9) > 0.42)
    col = col * (1 - 0.55 * top[:, None]) + np.array(C_SKIN_L) * 0.55 * top[:, None]
    col = np.where((earin > 0.5)[:, None], np.array(C_SKIN_D) * 0.9, col)
    ns = np.array(C_NOSE) * sh + np.array(C_NOSE_D) * (1 - sh)
    col = np.where(nose[:, None], ns, col)
    dirt = np.clip((4.0 - z) / 3.5, 0, 1) * (0.4 + 0.6 * SG.vnoise(P, 0.5, 4))
    stain = np.clip((SG.vnoise(P, 0.35, 15) - 0.62) / 0.12, 0, 1) * 0.25
    col = col * (1 - 0.30 * dirt[:, None]) + np.array((0.33, 0.27, 0.23)) * 0.30 * dirt[:, None]
    col = col * (1 - stain[:, None] * 0.35)
    m = np.clip(pt.mark, 0, 1)[:, None]
    col = col * (1 - m * 0.75) + np.array(C_LINE) * m * 0.75
    lines = np.clip(np.maximum(np.maximum(fl, bl), nl * 0.8), 0, 1)[:, None]
    col = col * (1 - lines) + np.array(C_LINE) * lines
    col = col * (1 - nostril[:, None]) + np.array(C_NOSTRIL) * nostril[:, None]
    col = np.where((lip > 0.5)[:, None], np.array(C_LINE) * 1.1, col)
    col = np.where(mouth[:, None], np.array(C_MOUTH), col)
    img = np.zeros((TEX * TEX, 4), dtype=np.float32); img[:, 3] = 1
    img[:, :3] = np.array(C_SKIN)
    img[pt.idx, :3] = np.clip(col, 0, 1)
    p = os.path.join(TMP, "tex", "gyuki_body.png")
    SG.save_png(p, img.reshape(TEX, TEX, 4))
    return p


# ====================================================================== ahtapot kollari (ag + vantuzlar)
NR_T = 20
SUCK_U0 = 0.80
SUCK_PROF = [(0.0, -0.10), (0.40, -0.02), (0.66, 0.26), (0.88, 0.40), (1.10, 0.22), (1.26, -0.40)]


def ventral_ref(t):
    az0, kind = TENT[t]
    if kind == "ground":
        h = hdir(az0)
        side = V(-h.y, h.x, 0.0)
        if side.y < 0:
            side = -side
        if abs(side.y) < 0.2:
            side = V(-math.copysign(1, az0) * abs(side.x), abs(side.y), 0)
        return (side * math.cos(math.radians(30)) - V(0, 0, 1) * math.sin(math.radians(30))).normalized()
    # havadaki kollar: one (+Y) ve icerdeki govdeye bakan yuz
    h = hdir(az0)
    return (V(0, 1.0, 0) - h * 0.35).normalized()


def tent_frames(J):
    """dinlenme eklemlerinden yogun orta cizgi + paralel tasima cerceveleri"""
    P = G.catmull([p.copy() for p in J], 8)
    S = [0.0]
    for i in range(1, len(P)):
        S.append(S[-1] + (P[i] - P[i - 1]).length)
    return P, S


class TCurve:
    def __init__(self, J):
        self.P, self.S = tent_frames(J)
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


def build_tentacles(gcol):
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("UVMap")
    info = []
    for t in TAILS:
        J = REST_J[t]
        c = TCurve(J)
        L = c.L
        Lb = TL[TENT[t][1]]
        s0 = 0.4
        ds = 0.9
        ns = int((L - s0) / ds) + 1
        svals = [s0 + (L - s0) * i / (ns - 1) for i in range(ns)]
        vref = ventral_ref(t)
        rings = []
        v0 = len(bm.verts)
        frames = []
        for s in svals:
            ce = c.at(s); Tg = c.tan(s)
            N1 = (vref - Tg * vref.dot(Tg))
            if N1.length < 1e-3:
                N1 = V(0, 0, 1) - Tg * Tg.z
            N1.normalize(); B1 = Tg.cross(N1)
            frames.append((ce, Tg, N1, B1))
            r0 = tent_radius(s / L)
            if s > L - 2.0:
                r0 *= math.sqrt(max(0.0, (L - s) / 2.0)) * 0.75 + 0.25
            ring = []
            for j in range(NR_T):
                a = 2 * math.pi * j / NR_T
                # vantuz tarafi hafif yassi (ahtapot kolu kesiti)
                fl = 1.0 - 0.10 * max(0.0, math.cos(a)) ** 2
                ring.append(bm.verts.new(ce + (N1 * math.cos(a) * fl + B1 * math.sin(a)) * r0))
            rings.append(ring)
        for i in range(ns - 1):
            for j in range(NR_T):
                j2 = (j + 1) % NR_T
                f = bm.faces.new((rings[i][j], rings[i][j2], rings[i + 1][j2], rings[i + 1][j]))
                u0 = j / NR_T * 0.78; u1 = (j + 1) / NR_T * 0.78
                for lp, uv in zip(f.loops, ((u0, svals[i] / L), (u1, svals[i] / L), (u1, svals[i + 1] / L), (u0, svals[i + 1] / L))):
                    lp[uvl].uv = uv
        tip = bm.verts.new(c.at(L) + c.tan(L) * 0.5)
        for j in range(NR_T):
            f = bm.faces.new((rings[-1][j], rings[-1][(j + 1) % NR_T], tip))
            for lp in f.loops:
                lp[uvl].uv = (j / NR_T * 0.78, 0.999)
        cv = bm.verts.new(c.at(s0) - c.tan(s0) * 2.5)
        for j in range(NR_T):
            f = bm.faces.new((rings[0][(j + 1) % NR_T], rings[0][j], cv))
            for lp in f.loops:
                lp[uvl].uv = (j / NR_T * 0.78, 0.0)
        v1 = len(bm.verts)
        # vantuzlar: iki sira zikzak, ventral +- 30 derece
        suck = []
        s = L * 0.14
        side = 1
        while s < L - 1.6:
            u = s / L
            r = tent_radius(u)
            Rs = max(0.35, 0.36 * r)
            ce, Tg = c.at(s), c.tan(s)
            N1 = (vref - Tg * vref.dot(Tg)).normalized(); B1 = Tg.cross(N1)
            a = math.radians(30.0) * side
            n = (N1 * math.cos(a) + B1 * math.sin(a)).normalized()
            fl = 1.0 - 0.10 * max(0.0, math.cos(a)) ** 2
            base = ce + n * (r * fl * 0.96)
            e1 = Tg; e2 = n.cross(e1)
            vs0 = len(bm.verts)
            ringv = []
            NSG = 10
            for pi_, (rho, hh) in enumerate(SUCK_PROF):
                rv = []
                for j in range(NSG if rho > 0 else 1):
                    ang = 2 * math.pi * j / NSG
                    rv.append(bm.verts.new(base + (e1 * math.cos(ang) + e2 * math.sin(ang)) * (rho * Rs) + n * (hh * Rs * 0.85)))
                ringv.append(rv)
            for pi_ in range(len(SUCK_PROF) - 1):
                A_, B_ = ringv[pi_], ringv[pi_ + 1]
                ua = SUCK_U0 + 0.19 * pi_ / (len(SUCK_PROF) - 1); ub = SUCK_U0 + 0.19 * (pi_ + 1) / (len(SUCK_PROF) - 1)
                for j in range(NSG):
                    j2 = (j + 1) % NSG
                    va, vb = j / NSG, (j + 1) / NSG
                    if len(A_) == 1:
                        f = bm.faces.new((A_[0], B_[j], B_[j2]))
                        for lp, uv in zip(f.loops, ((ua, (va + vb) / 2), (ub, va), (ub, vb))):
                            lp[uvl].uv = uv
                    else:
                        f = bm.faces.new((A_[j], B_[j], B_[j2], A_[j2]))
                        for lp, uv in zip(f.loops, ((ua, va), (ub, va), (ub, vb), (ua, vb))):
                            lp[uvl].uv = uv
            suck.append((vs0, len(bm.verts), s))
            s += 2.25 * (0.55 + 0.45 * tent_radius(u) / 5.4)
            side = -side
        info.append((t, c, v0, v1, svals, v0 + ns * NR_T, v0 + ns * NR_T + 1, suck))
    bm.normal_update()
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = G.obj_from_bm("Gyuki_tentacles", bm, (), gcol)
    for p in o.data.polygons:
        p.use_smooth = True
    tex = paint_tent()
    o.data.materials.append(SG.mat_img("M_gyuki_tentacle", tex))
    print("GY tentacles tris", sum(len(p.vertices) - 2 for p in o.data.polygons))
    return o, info


def paint_tent():
    """kol dokusu: u 0..0.78 cevre (0 = vantuz tarafi), v = boy; u 0.80..0.99 vantuz halka bantlari"""
    import numpy as np
    T_ = 2048
    uu, vv = np.meshgrid((np.arange(T_) + 0.5) / T_, (np.arange(T_) + 0.5) / T_)
    th = uu / 0.78 * 2 * math.pi
    P3 = np.stack([np.cos(th) * 4, np.sin(th) * 4, vv * 60], -1).reshape(-1, 3)
    nz = SG.vnoise(P3, 0.18, 7).reshape(T_, T_)
    nz2 = SG.vnoise(P3, 0.9, 8).reshape(T_, T_)
    ventral = np.cos(th)                                  # 1 = vantuz tarafi
    col = np.ones((T_, T_, 3)) * np.array(C_SKIN) * (0.94 + 0.12 * nz)[..., None] * (0.97 + 0.05 * nz2)[..., None]
    lighter = np.clip((ventral - 0.55) / 0.3, 0, 1)[..., None]
    col = col * (1 - 0.35 * lighter) + np.array(C_SKIN_L) * 0.35 * lighter
    dors = np.clip((-ventral - 0.2) / 0.3, 0, 1)
    col = col * (1 - 0.18 * dors[..., None]) + np.array(C_SKIN_D) * 0.18 * dors[..., None]
    # kisa tarama cizgileri (refs: kollarin ust yuzunde kisa koyu cizgiler, kokte sik)
    rnd = random.Random(21)
    mk = np.zeros((T_, T_))
    for k in range(260):
        u0 = rnd.uniform(0.15, 0.63); v0_ = rnd.random() ** 1.6 * 0.92 + 0.02
        ln = rnd.uniform(0.012, 0.035) * (1.6 if v0_ < 0.2 else 1.0); w = rnd.uniform(0.0016, 0.0026)
        ang = rnd.uniform(-0.6, 0.6)
        tt = ((vv - v0_) * math.cos(ang) + (uu - u0) * math.sin(ang) * 0.4) / ln
        du = np.abs((uu - u0) * math.cos(ang) - (vv - v0_) * math.sin(ang) * 2.5)
        hw = w * np.clip(tt * 3, 0, 1) ** 0.5 * np.clip(1 - tt, 0, 1) ** 0.7
        mk = np.maximum(mk, ((tt >= 0) & (tt <= 1) & (du < hw)) * 1.0)
    col = col * (1 - 0.8 * mk[..., None]) + np.array(C_LINE) * 0.8 * mk[..., None]
    # vantuz bantlari
    su = (uu - SUCK_U0) / 0.19
    vs = uu >= SUCK_U0 - 0.005
    k = np.clip(su * 5.0, 0, 5)
    sc = np.zeros((T_, T_, 3))
    bands = [(0.0, 0.25, C_SUCK_DOT), (0.25, 1.0, C_SUCK_IN), (1.0, 1.9, C_SUCK_IN), (1.9, 2.7, C_SUCK_RIM), (2.7, 3.6, C_SUCK_RIM),
             (3.6, 4.3, (0.82, 0.74, 0.74)), (4.3, 5.1, C_SKIN)]
    for a, b, c_ in bands:
        msk = (k >= a) & (k < b)
        sc[msk] = np.array(c_)
    sc[(k > 1.5) & (k < 2.0)] = np.array(C_SUCK_IN) * 0.82
    sc[(k > 3.55) & (k < 3.85)] = np.array(C_LINE) * 1.4
    sc = sc * (0.96 + 0.06 * nz2)[..., None]
    col = np.where(vs[..., None], sc, col)
    img = np.ones((T_, T_, 4), dtype=np.float32); img[..., :3] = np.clip(col, 0, 1)
    p = os.path.join(TMP, "tex", "gyuki_tentacle.png")
    SG.save_png(p, img)
    return p


# ====================================================================== boynuz / dirsek dikeni / disler (tek malzeme, atlas)
COLS = {"horn": (0.0, 0.3), "spike": (0.3, 0.55), "tooth": (0.55, 0.8), "dark": (0.8, 1.0)}


def horn_tex():
    import numpy as np
    T_ = 512
    uu, vv = np.meshgrid((np.arange(T_) + 0.5) / T_, (np.arange(T_) + 0.5) / T_)
    col = np.ones((T_, T_, 3)) * np.array(C_SKIN)
    fr = np.zeros_like(uu)
    for k, (a, b) in COLS.items():
        inn = (uu >= a) & (uu < b)
        fr = np.where(inn, (uu - a) / (b - a), fr)
    shade = np.abs(fr - 0.5) > 0.30
    col = np.where((shade & (uu >= 0.55))[..., None], np.array(C_SKIN_D), col)
    horn = uu < 0.55
    col = np.where((horn & (np.abs(fr - 0.5) > 0.40))[..., None], np.array(C_SKIN) * 0.85 + np.array(C_SKIN_D) * 0.15, col)
    # boynuz / diken: boyunca oluk cizgileri (kaynakta boynuzda dikey cizgiler), uca dogru hafif acik
    groove = (np.abs(((fr * 5.0) % 1.0) - 0.5) < 0.035) & (vv < 0.90) & (vv > 0.04)
    col = np.where((horn & groove)[..., None], np.array(C_LINE), col)
    tipl = np.clip((vv - 0.6) / 0.4, 0, 1)[..., None] * horn[..., None]
    col = col * (1 - 0.35 * tipl) + np.array(C_SKIN_L) * 0.35 * tipl
    tooth = (uu >= 0.55) & (uu < 0.8)
    tc = np.where(shade[..., None], np.array(C_TOOTH_D), np.array(C_TOOTH))
    col = np.where(tooth[..., None], tc, col)
    col = np.where((tooth & (vv < 0.08))[..., None], np.array(C_TOOTH_D) * 0.85, col)
    col = np.where((uu >= 0.8)[..., None], np.array(C_MOUTH) * 0.7, col)
    img = np.ones((T_, T_, 4), dtype=np.float32); img[..., :3] = np.clip(col, 0, 1)
    p = os.path.join(TMP, "tex", "gyuki_horn.png")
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
        cen = bm.verts.new(P[end] + T * (min(R[end]) * (0.5 if end else -0.5)))
        rg = rings[end]
        for j in range(ring):
            j2 = (j + 1) % ring
            f = bm.faces.new((rg[j2], rg[j], cen) if end == 0 else (rg[j], rg[j2], cen))
            for lp in f.loops:
                lp[uvl].uv = ((a_ + b_) / 2, 0.0 if end == 0 else 0.999)
    return v0, len(bm.verts)


def surf(bvh, p, d, off=0.0):
    h = bvh.ray_cast(p + d * 20.0, -d, 40.0)
    if h[0] is None:
        return p
    return h[0] + h[1].normalized() * off


HORN_PATH = [(3.0, 5.6, 44.6), (5.0, 5.0, 45.4), (7.4, 4.2, 47.2), (8.8, 3.6, 50.2), (9.0, 3.6, 53.6), (8.0, 4.4, 56.6), (6.4, 5.6, 58.6)]
HORN_RAD = [(1.9, 1.5), (2.1, 1.55), (1.95, 1.45), (1.7, 1.25), (1.35, 1.0), (0.8, 0.62), (0.1, 0.1)]


def build_horn_parts(gcol, bvh_pre, bdef):
    bone = {b[0]: b for b in bdef}
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap")
    spec = []
    for sx in (1, -1):
        hp = [V(p[0] * sx, p[1], p[2]) for p in HORN_PATH]
        spec.append(tube_uv(bm, uvl, hp, HORN_RAD, V(0, 1, 0), "horn", ring=18, sub=4) + ("head",))
        s = "R" if sx > 0 else "L"
        # dirsek dikeni: dirsegin arkasindan geriye-yukari (Gyuki.png, Suigetsu_vs_8-Tails)
        el = bone["forearm." + s][1]; wr = bone["forearm." + s][2]; sh = bone["upper_arm." + s][1]
        df = (el - wr).normalized(); du = (el - sh).normalized()
        dirv = (df * 0.55 + du * 0.25 + V(0.25 * sx, -0.35, 0.55)).normalized()
        base = el - dirv * 1.2
        sp = [base, base + dirv * 3.2, base + dirv * 6.5 + V(0, 0, 0.4), base + dirv * 9.0 + V(0, 0, 1.0)]
        spec.append(tube_uv(bm, uvl, sp, [(2.4, 1.9), (1.9, 1.5), (1.0, 0.8), (0.08, 0.08)], V(sx, 0, 0), "spike", ring=14, sub=3)
                    + ("forearm." + s,))
    # disler: ust ve alt sirada kare iri disler (sirittis)
    for row, bone_, zoff, dz in (("up", "head", 0.28, -1), ("lo", "jaw", -0.32, 1)):
        n = 8
        for i in range(n):
            xc = -MOUTH_W * 0.84 + 2 * MOUTH_W * 0.84 * i / (n - 1)
            z0 = mouth_zc(xc) + zoff
            h = bvh_pre.ray_cast(V(xc, 60, z0 + 0.35 * -dz), V(0, -1, 0), 80)
            yf = (h[0].y if h[0] else 10.0) - 0.42
            wd = 0.34 * (1.0 - 0.12 * abs(xc) / MOUTH_W)
            ln = 0.80 if row == "up" else 0.70
            root = V(xc, yf, z0 - dz * 0.55)
            tip = root + V(0, 0.04, dz * (ln + 0.55))
            spec.append(tube_uv(bm, uvl, [root, root.lerp(tip, 0.5), tip], [(wd, 0.34), (wd, 0.33), (wd * 0.92, 0.3)], V(1, 0, 0), "tooth",
                                ring=8, sub=1) + (bone_,))
    bm.normal_update()
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = G.obj_from_bm("Gyuki_horn", bm, [SG.mat_img("M_gyuki_horn", horn_tex(), rough=0.7)], gcol)
    for p in o.data.polygons:
        p.use_smooth = True
    print("GY horn tris", sum(len(p.vertices) - 2 for p in o.data.polygons))
    return o, [(a, b, bn) for a, b, bn in spec]


# ====================================================================== gozler + agiz ici
EYE_UV = 2.0


def eye_lids(u):
    """yuvarlak goz (kaynak: beyaz halkali yuvarlak goz); ust-ic koseyi catik kas kesir. u: -EYE_R (ic) .. +EYE_R (dis)"""
    t = max(-1.0, min(1.0, u / EYE_R))
    k = max(0.0, 1 - t * t)
    lo = -EYE_R * k ** 0.5
    up = EYE_R * k ** 0.5
    lid = EYE_R * (0.62 + 0.42 * t)          # ic kose asagi (ofke), dis kose tam acik
    return lo, min(up, lid)


def eye_tex():
    import numpy as np
    T_ = 512
    S = EYE_UV
    vv, uu = np.meshgrid(((np.arange(T_) + 0.5) / T_ - 0.5) * S, ((np.arange(T_) + 0.5) / T_ - 0.5) * S, indexing='ij')
    r = np.hypot(uu, vv) / EYE_R
    col = np.ones(uu.shape + (3,)) * np.array([0.97, 0.93, 0.92])
    col = np.where((r < 0.74)[..., None], np.array([0.93, 0.58, 0.72]), col)       # pembe iris
    col = np.where((r < 0.50)[..., None], np.array([0.98, 0.82, 0.88]), col)       # ic acik halka
    col = np.where((np.abs(r - 0.74) < 0.04)[..., None], np.array([0.50, 0.22, 0.32]), col)
    col = np.where((r < 0.17)[..., None], np.array([0.10, 0.05, 0.07]), col)       # kucuk koyu bebek
    col = np.where((np.abs(r - 0.98) < 0.05)[..., None], np.array([0.25, 0.14, 0.16]), col)
    hl = np.hypot(uu / EYE_R + 0.30, vv / EYE_R - 0.30) < 0.12
    col = np.where(hl[..., None], np.array([1.0, 1.0, 1.0]), col)
    lo = np.zeros_like(uu); hi = np.zeros_like(uu)
    l_, h_ = zip(*[eye_lids(u) for u in uu.ravel()])
    lo = np.array(l_).reshape(uu.shape); hi = np.array(h_).reshape(uu.shape)
    lid = (hi - vv < 0.13) | (vv - lo < 0.05)
    col = np.where(lid[..., None], np.array([0.12, 0.06, 0.08]), col)
    img = np.ones((T_, T_, 4), dtype=np.float32); img[..., :3] = col
    p = os.path.join(TMP, "tex", "gyuki_eye.png")
    SG.save_png(p, img)
    return p


def build_face_parts(gcol, body):
    bvh = BVHTree.FromObject(body, bpy.context.evaluated_depsgraph_get())
    out = []
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap")
    NU, NS = 24, 12
    for sx in (1, -1):
        p, n, Up, Xo = eye_frame(bvh, sx)
        grid = []
        for i in range(NU + 1):
            u = -EYE_R + 2 * EYE_R * i / NU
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
    eyes = G.obj_from_bm("Gyuki_eyes", bm, [G.mat_tex("M_gyuki_eye", eye_tex(), rough=0.4, glow=0.25)], gcol)
    out.append((eyes, "head"))
    mi = G.ellipsoid("Gyuki_mouth", V(0, 7.5, MOUTH_Z0 - 0.2), (MOUTH_W + 0.1, 2.8, 1.3), mat=G.mat_flat("M_gyuki_mouth", C_MOUTH, 1.0), col=gcol, seg=28)
    for p in mi.data.polygons:
        p.use_smooth = True
    out.append((mi, "MOUTH_SPLIT"))
    return out


# ====================================================================== deri
def jaw_frac(p):
    if abs(p.x) > MOUTH_W + 1.6 or p.y < 5.5 or p.z < 28.0:
        return 0.0
    zc = mouth_zc(max(-MOUTH_W, min(MOUTH_W, p.x)))
    t = min(1.0, max(0.0, (zc - p.z + 0.12) / 0.45))
    side = min(1.0, max(0.0, (MOUTH_W + 1.6 - abs(p.x)) / 1.4))
    fy = min(1.0, max(0.0, (p.y - 5.5) / 2.0))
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
                bd = [(SG.seg_dist(p, bone[b][1], bone[b][2]), b) for b in bones]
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


def skin_tentacles(o, arm, info):
    gh = o.vertex_groups.new(name="hips")
    for (t, c, v0, v1, svals, tip, cv, suck) in info:
        L = c.L; seg = L / N_TAIL
        gs = {k: o.vertex_groups.new(name="tail_%s_%02d" % (t, k + 1)) for k in range(N_TAIL)}

        def put(i, s):
            f = s / seg - 0.5
            k0 = int(math.floor(f)); tt = f - k0
            ws = {}
            for k, w in ((k0, 1 - tt), (k0 + 1, tt)):
                k = max(0, min(N_TAIL - 1, k))
                ws[k] = ws.get(k, 0) + w
            hipw = max(0.0, min(1.0, (svals[0] + 5.0 - s) / 5.0)) * 0.7
            for k, w in ws.items():
                if w * (1 - hipw) > 0.01:
                    gs[k].add([i], w * (1 - hipw), 'REPLACE')
            if hipw > 0.01:
                gh.add([i], hipw, 'REPLACE')
        for i in range(v0, v1):
            if i == tip:
                s = L
            elif i == cv:
                s = svals[0]
            else:
                s = svals[(i - v0) // NR_T]
            put(i, s)
        for a, b, s in suck:
            for i in range(a, b):
                put(i, s)
    md = o.modifiers.new("Armature", 'ARMATURE'); md.object = arm
    o.parent = arm


def skin_rigid(o, arm, spec):
    if spec == "MOUTH_SPLIT":
        gh = o.vertex_groups.new(name="head"); gj = o.vertex_groups.new(name="jaw")
        for v in o.data.vertices:
            t = min(1.0, max(0.0, (MOUTH_Z0 + 0.3 - v.co.z) / 0.6))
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


# ====================================================================== animasyon cercevesi
def qx(d):
    return G.qx(d)


def qy(d):
    return G.qy(d)


def qz(d):
    return G.qz(d)


def ss(t):
    return G.ss(t)


def curve(keys, f):
    return SG.curve(keys, f)


REST_HAND = {}
REST_C = {}          # yerdeki kollarin dinlenme basma noktasi (dunya = dinlenme uzayi)
REST_TC = {}
FRAMES = {}
ACT_INFO = {}
CHECKS = {}


def body_pose(rig, o):
    R, Tr, S = {}, {}, {}
    g = lambda k, d=0.0: o.get(k, d)
    lean = g("lean")
    R["hips"] = qz(g("yaw") * 0.6 + g("spin")) @ qx(-lean * 0.25 - g("hip_pitch")) @ qy(g("roll") * 0.5)
    R["spine_01"] = qx(-lean * 0.25 - g("lean2") * 0.35 + g("breathe") * 0.3) @ qz(g("twist") * 0.3 + g("yaw") * 0.15) @ qy(g("roll") * 0.25 + g("roll2") * 0.35)
    R["spine_02"] = qx(-lean * 0.28 - g("lean2") * 0.35 + g("breathe") * 0.4) @ qz(g("twist") * 0.35 + g("yaw") * 0.15) @ qy(g("roll") * 0.25 + g("roll2") * 0.35)
    R["chest"] = qx(-lean * 0.22 - g("lean2") * 0.3 + g("breathe") * 0.5) @ qz(g("twist") * 0.35 + g("yaw") * 0.1) @ qy(g("roll2") * 0.3)
    R["neck_01"] = qx(g("head") * 0.35) @ qz(g("head_yaw") * 0.4)
    R["head"] = qx(g("head") * 0.65) @ qz(g("head_yaw") * 0.6) @ qy(g("head_roll"))
    R["jaw"] = qx(-g("jaw", 0.0) * JAW_GAIN)
    Tr["hips"] = V(g("hx"), g("hy"), g("hz"))
    bl = 1.0 + 0.08 * g("belly")
    S["belly"] = V(bl, bl, bl)
    for s, sx in (("R", 1), ("L", -1)):
        R["clavicle." + s] = qy(-sx * g("shrug_" + s, g("shrug"))) @ qz(sx * g("clav_fwd_" + s, g("clav_fwd")))
        R["ear." + s] = qy(sx * g("ear_flick_" + s)) @ qx(g("ears_back"))
        c = g("curl_" + s, g("curl", 0.0))
        for i in range(1, 5):
            R["finger%d_1.%s" % (i, s)] = qx(-c * 0.7) @ qz(sx * (i - 2.5) * g("spread", 0.0))
            R["finger%d_2.%s" % (i, s)] = qx(-c)
        R["thumb_1." + s] = qz(-sx * c * 0.3)
        R["thumb_2." + s] = qx(-c * 0.5)
    for s, sx in (("R", 1), ("L", -1)):
        ht = V(g("hdx_" + s), g("hdy_" + s), g("hdz_" + s)) + REST_HAND[s]
        if ht.z < 9.0:            # bilek: yumruk / parmak eklemleri yere girmesin (eklem bilekten ~4 m asagida, yumruk yaricapi ~3.4)
            ht.z = 9.0 - 0.4 * (1 - math.exp((ht.z - 9.0) / 0.4))
        pole = V(sx * 1.0, -0.9 + g("pole_y_" + s), 0.2 + g("pole_z_" + s))
        rig.ik2(R, Tr, "upper_arm." + s, "forearm." + s, ht, pole)
        rig.orient(R, Tr, "hand." + s, qz(sx * g("hyaw_" + s)) @ qx(g("hpitch_" + s)) @ qy(sx * g("hroll_" + s)))
    return R, Tr, S


def tent_params(o, t, t_sec):
    """aksiyon sozlugu -> tek kol parametreleri (dinlenme uzayinda)"""
    g = lambda k, d=0.0: o.get(k, d)
    az0, kind = TENT[t]
    sg = math.copysign(1, az0)
    i = TAILS.index(t)
    ph = 2 * math.pi * g("tail_freq", 0.25) * t_sec + i * 1.3 + g("tail_ph")
    p = {"lift": g("tail_lift") + g("tl_" + t), "sweep": sg * g("tail_spread") + g("ts_" + t) + g("tail_yaw"),
         "wave": g("tail_wave", 1.2) * g("tw_" + t, 1.0), "phase": ph, "curl": 1.0 + g("tail_curl") + g("tc_" + t),
         "lat": g("tlat_" + t)}
    if kind == "ground":
        p["reach_w"] = g("gw_" + t, 1.0)
        p["bend"] = g("tip_bend") + g("tb_" + t) + g("tip_wave", 1.0) * 1.2 * math.sin(ph * 0.9)
    return p


def pose_frame(rig, o, t_sec):
    R, Tr, S = body_pose(rig, o)
    M = rig.fk(R, Tr)
    Mh = M["hips"] @ rig.rest["hips"].inverted()
    if CUR_ACT[0] not in ("death",):
        for _ in range(4):        # govde dik-hafif one: kalca -> bas tepesi vektoru dikeyden 0..15 derece ONE (geriye yaslanma yok)
            hp = M["hips"].translation
            tp = rig.tail_of(M, "head")
            v = tp - hp
            ang = math.degrees(math.atan2(v.y, v.z))
            if 1.0 <= ang <= 14.0:
                break
            o = dict(o); o["lean"] = o.get("lean", 0.0) + ((1.5 - ang) if ang < 1.0 else (13.5 - ang)) * 1.1
            R, Tr, S = body_pose(rig, o)
            M = rig.fk(R, Tr)
            Mh = M["hips"] @ rig.rest["hips"].inverted()
    if MANTLE_PROBES:
        for _ in range(3):        # manto (kollarin kok kutlesi) yere girmesin: kalca yukari itilir
            mz = min((Mh @ q).z for q in MANTLE_PROBES)
            if mz >= 0.35:
                break
            o = dict(o); o["hz"] = o.get("hz", 0.0) + (0.40 - mz)
            R, Tr, S = body_pose(rig, o)
            M = rig.fk(R, Tr)
            Mh = M["hips"] @ rig.rest["hips"].inverted()
    Mi = Mh.inverted()
    TT, ST = {}, {}
    for t in TAILS:
        az0, kind = TENT[t]
        L = TL[kind]
        p = tent_params(o, t, t_sec)
        kc = K_CONTACT
        if "reach_" + t in o:                       # ozel hedef (yakala / sar): dunya uzayinda (C, tC, w, kc)
            C, tC, w, kc = o["reach_" + t]
            p["reach_w"] = w
            p["C"] = Mi @ C; p["tC"] = Mi.to_3x3() @ tC; p["kc"] = kc
            p["sweep0"] = o.get("rs0_" + t, 0.0); p["lift0"] = o.get("rl0_" + t, 0.0)
            p["tilt"] = o.get("rtilt_" + t, -65.0 * math.copysign(1, az0))
            p["curl"] = o.get("rcurl_" + t, p["curl"])
            p["hk"] = o.get("rhk_" + t, 1.0)
        elif kind == "ground" and p["reach_w"] > 0:
            Cw = REST_C[t] + V(o.get("gx_" + t, 0.0), o.get("gy_" + t, 0.0), o.get("gz_" + t, 0.0))
            tCw = Quaternion((0, 0, 1), math.radians(-o.get("gyaw_" + t, 0.0))) @ REST_TC[t]
            p["C"] = Mi @ Cw; p["tC"] = Mi.to_3x3() @ tCw
        J = tent_joints(t, p, mode=None) if False else None
        p["no_ground"] = True
        Jl = tent_joints(t, p)
        Jw = [Mh @ q for q in Jl]
        Jw0 = [q.copy() for q in Jw]
        Jw = ground_fix(Jw, L)
        if kind == "ground" and "C" in p and "reach_" + t not in o:
            DIAG.append((t, round((Jw0[kc] - Cw).length, 3), round((Jw[kc] - Cw).length, 3), round(min(Jw0[k].z - tent_radius(k / N_TAIL) for k in range(1, kc + 1)), 2)))
        TT[t] = Jw
        w = p.get("reach_w", 0.0)
        st = []
        for k in range(N_TAIL + 1):
            if w > 0.99 and k <= kc:
                st.append(1.0)
            else:
                u = k / N_TAIL
                st.append(max(o.get("stiff", 0.30), 1.0 - 1.6 * u) if w < 0.99 else max(0.35, 1.0 - 0.15 * (k - kc)))
        ST[t] = st
    # bacak isaretcileri: ayak = on yerdeki kolun basma eklemi
    for s, sx in (("R", 1), ("L", -1)):
        ft = TT[FOOT_TENT[s]][K_CONTACT]
        rig.ik2(R, Tr, "thigh." + s, "shin." + s, ft, V(sx * 0.3, 1, 0.4))
        dvec = TT[FOOT_TENT[s]][K_CONTACT + 1] - ft
        dvec.z = 0
        if dvec.length > 1e-4:
            rig.orient(R, Tr, "foot." + s, V(0, 1, 0).rotation_difference(dvec.normalized()))
    return R, Tr, S, TT, ST


def aim_chains(rig, R, Tr, P):
    M = rig.fk(R, Tr)
    Qh = (M["hips"] @ rig.rest["hips"].inverted()).to_quaternion()
    for t in TAILS:
        Qp = Qh
        pts = P[t]
        for k in range(N_TAIL):
            b = "tail_%s_%02d" % (t, k + 1)
            cur = Qp @ rig.dir0[b]
            D = cur.rotation_difference((pts[k + 1] - pts[k]).normalized())
            R[b] = Qp.inverted() @ D @ Qp
            Qp = D @ Qp


def sim_and_key(rig, frames, loop):
    passes = 3 if loop else 1
    state = {}
    out = []
    for ps in range(passes):
        for f, (R, Tr, S, TT, ST) in enumerate(frames):
            P = {}
            for t in TAILS:
                des = TT[t]
                if t not in state:
                    state[t] = [[q.copy() for q in des], [q.copy() for q in des]]
                pts, prv = state[t]
                L = TL[TENT[t][1]]; seg = L / N_TAIL
                st = ST[t]
                pts[0] = des[0].copy()
                for i in range(1, len(pts)):
                    if st[i] >= 0.999:
                        prv[i] = pts[i].copy(); pts[i] = des[i].copy()
                        continue
                    vel = (pts[i] - prv[i]) * 0.80
                    prv[i] = pts[i].copy()
                    pts[i] = pts[i] + vel + (des[i] - pts[i]) * st[i]
                    dv = pts[i] - pts[i - 1]
                    if dv.length > 1e-7:
                        pts[i] = pts[i - 1] + dv.normalized() * seg
                ground_fix(pts, L, it=5)
                prv[0] = pts[0].copy()
                P[t] = [q.copy() for q in pts]
            if ps == passes - 1:
                aim_chains(rig, R, Tr, P)
                rig.key(R, Tr, f, S)
                out.append(P)
    return out


def run_spec(rig, arm, name, n, fn, loop=False, release=None, notes="", releases=None, plant=None, speed=0.0):
    if os.environ.get("GY_ONLY") and name not in os.environ["GY_ONLY"].split(","):
        CHECKS[name] = {}
        return []
    CUR_ACT[0] = name
    """plant(f) -> {kol harfi: True} basan kollar (kayma olcumu). speed: yerinde yurume hizi (m/sn, basan nokta geriye kayar)"""
    act = G.new_action(arm, name, n - 1 if loop else n)
    frames = []
    rng = range(n) if loop else range(n + 1)
    params = []
    for f in rng:
        o = fn(f)
        params.append(o)
        frames.append(pose_frame(rig, o, f / FPS))
    P = sim_and_key(rig, frames, loop)
    G.finish_action(arm, act, loop)
    FRAMES[name] = frames
    ACT_INFO[name] = {"frames": n, "sec": round(n / FPS, 3), "loop": loop}
    if release is not None:
        ACT_INFO[name]["release_frame"] = release
        ACT_INFO[name]["release_k"] = round(release / n, 3)
    if releases:
        ACT_INFO[name]["release_frames"] = releases
    if notes:
        ACT_INFO[name]["notes"] = notes
    # olcumler: kol yere giriyor mu, govde / manto / el / dirsek yere giriyor mu, basan kol kayiyor mu
    tmin = 1e9; bmin = 1e9; hmin = 1e9; slip = 0.0
    prev = {}
    for f, ((R, Tr, S, TT, ST), Pf) in enumerate(zip(frames, P)):
        M = rig.fk(R, Tr)
        for t in TAILS:
            for k in range(1, N_TAIL + 1):
                tmin = min(tmin, Pf[t][k].z - tent_radius(k / N_TAIL))
        Mh = M["hips"] @ rig.rest["hips"].inverted()
        for q in MANTLE_PROBES:
            bmin = min(bmin, (Mh @ q).z)
        for s in ("R", "L"):
            for b in ("hand." + s, "forearm." + s) + tuple("finger%d_2.%s" % (i, s) for i in range(1, 5)):
                hmin = min(hmin, rig.tail_of(M, b).z - (1.0 if b.startswith("finger") else 3.4))
        if plant:
            pl = plant(f)
            for t, on in pl.items():
                c = Pf[t][K_CONTACT].copy()
                if on and t in prev and prev[t][0]:
                    d = (c - prev[t][1]) + V(0, speed / FPS, 0)
                    slip = max(slip, d.length)
                prev[t] = (on, c)
    CHECKS[name] = {"tent_min_clear_m": round(tmin, 3), "mantle_min_z_m": round(bmin, 2), "hand_min_clear_m": round(hmin, 2)}
    if plant:
        CHECKS[name]["planted_tentacle_slip_m_per_frame"] = round(slip, 4)
        ACT_INFO[name]["foot_slip"] = round(slip, 4)
    if speed:
        ACT_INFO[name]["root_speed_mps"] = round(speed, 3)
    return frames


MANTLE_PROBES = []
DIAG = []
CUR_ACT = ['']


def breath_fn(n, amp=1.0, cycles=1):
    def fn(f):
        b = math.sin(2 * math.pi * cycles * f / n)
        return {"breathe": 1.5 * amp * b, "belly": 0.5 * amp * (0.5 + 0.5 * b), "hz": -0.25 * amp * (0.5 + 0.5 * b), "head": -1.0 * amp * b}
    return fn


def make_actions(arm, bdef):
    rig = SG.Rig(arm, bdef)
    for s in ("R", "L"):
        REST_HAND[s] = rig.head["hand." + s].copy()
    for t in TAILS:
        if TENT[t][1] == "ground":
            C, h = rest_contact(t)
            REST_C[t] = REST_J[t][K_CONTACT].copy()
            d = REST_J[t][K_CONTACT + 1] - REST_J[t][K_CONTACT]; d.z = 0
            REST_TC[t] = d.normalized()
    MANTLE_PROBES[:] = [V(*MANTLE_C) + V(MANTLE_R[0] * math.cos(a) * 0.7, MANTLE_R[1] * math.sin(a) * 0.7, -MANTLE_R[2] * 0.72) for a in
                        [k * math.pi / 4 for k in range(8)]] + [V(MANTLE_C[0], MANTLE_C[1], MANTLE_C[2] - MANTLE_R[2])]
    rep = {}
    import importlib
    import gyuki_actions as A
    importlib.reload(A)
    A.ACTIONS(sys.modules[__name__], rig, arm, rep)
    for pb in arm.pose.bones:
        pb.rotation_quaternion = Quaternion(); pb.location = V(0, 0, 0); pb.scale = V(1, 1, 1)
    rep["ik_clamps"] = rig.clamps
    rep["checks"] = CHECKS
    print("GY_ANIM", json.dumps(rep)[:3000])
    feet = {"note": "Gyuki bacaksiz: foot.R/L = on sag (d) / on sol (e) yerdeki kolun basma noktasi. Her kare [basma noktasi z farki, sonraki eklem z farki] "
                    "(m, dinlenmeye gore); basan kareda 0 olmali. 'tentacles': yerdeki 4 kolun (c,d,e,f) basma noktasi z farki", "actions": {}}
    for name, frames in FRAMES.items():
        d = {"R": [], "L": [], "tentacles": {t: [] for t in "cdef"}}
        for R, Tr, Sc, TT, ST in frames:
            M = rig.fk(R, Tr)
            for s in ("R", "L"):
                t = FOOT_TENT[s]
                d[s].append([round(TT[t][K_CONTACT].z - REST_C[t].z, 3), round(TT[t][K_CONTACT + 1].z - REST_J[t][K_CONTACT + 1].z, 3)])
            for t in "cdef":
                d["tentacles"][t].append(round(TT[t][K_CONTACT].z - REST_C[t].z, 3))
        feet["actions"][name] = d
    with open(os.path.join(OUT_GLB, "gyuki_feet.json"), "w", encoding="utf8") as fh:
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
    hcol = bpy.data.collections.new("gy_high"); sc.collection.children.link(hcol)
    gcol = bpy.data.collections.new("gyuki"); sc.collection.children.link(gcol)
    bdef = rig_def()
    import numpy as np
    gb = os.path.join(TMP, 'geo.blend'); gz = os.path.join(TMP, 'geo_maps.npz')
    if os.environ.get('GY_REUSE') and os.path.exists(gb) and os.path.exists(gz):
        bpy.ops.wm.open_mainfile(filepath=gb)
        sc = bpy.context.scene; sc.render.fps = FPS
        hcol = bpy.data.collections["gy_high"]; gcol = bpy.data.collections["gyuki"]
        for o in list(hcol.objects):
            if o.name != '_precut':
                bpy.data.objects.remove(o)
        parts = build_high(bdef, hcol)
        body = bpy.data.objects["Gyuki_body"]
        bvh_pre = BVHTree.FromObject(bpy.data.objects['_precut'], bpy.context.evaluated_depsgraph_get())
        d = np.load(gz); geo = {k: d[k] for k in d.files}
    else:
        parts = build_high(bdef, hcol)
        print("GY parts", len(parts))
        body, bvh_pre = make_body(parts, hcol, gcol)
        bpy.ops.wm.save_as_mainfile(filepath=gb)
        geo = SG.bake_geo(body)
        np.savez(gz, **geo)
    tex = paint_body(geo, bdef, bvh_pre)
    body.data.materials.clear(); body.data.materials.append(SG.mat_img("M_gyuki_body", tex))
    tents, tinfo = build_tentacles(gcol)
    horn, hspec = build_horn_parts(gcol, bvh_pre, bdef)
    face = build_face_parts(gcol, body)
    arm = G.build_armature(bdef, gcol)
    arm.name = "Gyuki_rig"; arm.data.name = "Gyuki_rig"
    skin_body(body, arm, parts, bdef)
    skin_tentacles(tents, arm, tinfo)
    skin_rigid(horn, arm, hspec)
    for o, spec in face:
        skin_rigid(o, arm, spec)
    for o in list(hcol.objects):
        bpy.data.objects.remove(o)
    bpy.data.collections.remove(hcol)
    if os.environ.get('GY_STOP') == 'model':
        bpy.ops.wm.save_as_mainfile(filepath=BLEND)
        print("GY_MODEL_OK")
        return
    rep = make_actions(arm, bdef)
    export(gcol)
    bpy.ops.wm.save_as_mainfile(filepath=BLEND)
    tris = {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in gcol.objects if o.type == 'MESH'}
    ht = round(max(v.co.z for v in body.data.vertices if abs(v.co.x) < 1.5 and v.co.y > 3.0), 2)
    horn_tip = round(max(v.co.z for v in horn.data.vertices), 2)
    info = {"height_head_top_m": ht, "head_top_bone_m": round(arm.data.bones["head_top"].head_local.z, 2), "horn_tip_m": horn_tip,
            "max_z_m (havadaki kol)": round(max(v.co.z for v in tents.data.vertices), 2), "version": VER,
            "width_m (yerdeki kollar dahil)": round(2 * max(abs(v.co.x) for v in tents.data.vertices), 1),
            "length_m": round(max(v.co.y for v in tents.data.vertices) - min(v.co.y for v in tents.data.vertices), 1),
            "shoulder_width_m": round(2 * max(abs(v.co.x) for v in body.data.vertices if v.co.z > 30), 1),
            "axes": "Blender Z up / +Y front / +X right -> glTF +Y up / -Z front", "tris": tris, "total_tris": sum(tris.values()),
            "tentacles": {t: {"azimuth_deg": TENT[t][0], "kind": {"up": "havada dik (arka)", "arch": "havada kemer (arka yan)",
                                                                   "ground": "yerde (basar)"}[TENT[t][1]], "len_m": TL[TENT[t][1]]} for t in TAILS},
            "legs": "bacak yok (kanon): thigh/shin/foot agirliksiz isaretci, foot.R = kol d basma noktasi, foot.L = kol e basma noktasi",
            "actions": ACT_INFO, "anim_report": rep,
            "attach": {"mouth": "mouth", "rider_head_top": "head_top", "jaw": "jaw", "head": "head", "hand_R": "hand.R", "hand_L": "hand.L",
                       "foot_R": "foot.R", "foot_L": "foot.L", "belly": "belly", "chest": "chest", "hips": "hips",
                       "elbow_spike_R": "forearm.R", "elbow_spike_L": "forearm.L",
                       **{"tail_%s_tip" % t: "tail_%s_%02d" % (t, N_TAIL) for t in TAILS},
                       **{"tail_%s_contact" % t: "tail_%s_%02d" % (t, K_CONTACT + 1) for t in "cdef"}},
            "bones": [b[0] for b in bdef]}
    with open(os.path.join(OUT_GLB, "gyuki_info.json"), "w", encoding="utf8") as fh:
        json.dump(info, fh, indent=1, ensure_ascii=False)
    print("GY_OK", GLB, tris, "total", sum(tris.values()))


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
        ramp.color_ramp.elements[0].position = 0.0; ramp.color_ramp.elements[0].color = (0.62, 0.58, 0.66, 1)
        ramp.color_ramp.elements[1].position = 0.2; ramp.color_ramp.elements[1].color = (1, 1, 1, 1)
        L.new(s2r.outputs[0], ramp.inputs[0])
        if "eye" in m.name:
            ramp.color_ramp.elements[0].color = (0.9, 0.9, 0.9, 1)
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
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs[0].default_value = (0.06, 0.03, 0.04, 1)
    nt.links.new(em.outputs[0], nt.nodes["Material Output"].inputs[0])
    for o in bpy.data.objects:
        if o.type != 'MESH' or o.name.startswith("_") or o.name in ("Gyuki_mouth", "Gyuki_eyes"):
            continue
        th = 0.11 if o.name in ("Gyuki_body", "Gyuki_tentacles") else 0.05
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
        _inf = json.load(open(os.path.join(OUT_GLB, "gyuki_info.json"), encoding="utf8"))
        for _k, _v in _inf.get("actions", {}).items():
            if _v.get("release_frame") is not None:
                ACT_RELEASE[_k] = int(_v["release_frame"])
    except Exception as _e:
        print("no info", _e)
    bpy.ops.wm.open_mainfile(filepath=BLEND)
    os.makedirs(REN, exist_ok=True)
    arm = bpy.data.objects["Gyuki_rig"]
    if arm.animation_data:
        for t in arm.animation_data.nla_tracks:
            t.mute = True
    toonify()
    sc, co = G.render_setup()
    SG.matte_ground()
    sc.render.resolution_x, sc.render.resolution_y = (480, 360) if os.environ.get('GY_LOWRES') else (960, 720)
    sc.eevee.taa_render_samples = 8
    P = lambda n: os.path.join(REN, n + ".png")
    shoot = G.shoot
    if only in (None, "views"):
        has = "idle" in bpy.data.actions
        set_action(arm, "idle" if has else None, 0)
        shoot(sc, co, P("front"), (0, 175, 34), (0, 0, 30), 35)
        shoot(sc, co, P("side"), (175, 0, 34), (0, -4, 30), 35)
        from bpy_extras.object_utils import world_to_camera_view
        labels = {}

        def lab(view):
            bpy.context.view_layer.update()
            cam = sc.camera
            d = {}
            for t in TAILS:
                pb = arm.pose.bones["tail_%s_%02d" % (t, 9)]
                w = arm.matrix_world @ pb.tail
                q = world_to_camera_view(sc, cam, w)
                d[t] = [round(q.x, 4), round(1 - q.y, 4)]
            labels[view] = d
        shoot(sc, co, P("back"), (40, -180, 50), (0, -6, 30), 35); lab("back")
        shoot(sc, co, P("q34"), (-125, 135, 44), (0, -2, 30), 35); lab("q34")
        shoot(sc, co, P("q34_low"), (-70, 95, 8), (0, 0, 34), 30)
        shoot(sc, co, P("top"), (0, 30, 200), (0, 0, 0), 35); lab("top")
        shoot(sc, co, P("back_high"), (0, -150, 120), (0, -4, 10), 35); lab("back_high")
        with open(os.path.join(REN, "tail_labels.json"), "w") as fh:
            json.dump(labels, fh)
        hc = bone_w(arm, "head_top") + V(0, 3, -5)
        shoot(sc, co, P("head_front"), tuple(hc + V(0, 40, 2)), tuple(hc + V(0, 0, 1.5)), 50)
        shoot(sc, co, P("head_34"), tuple(hc + V(-26, 30, 5)), tuple(hc + V(0, 0, 2)), 50)
        shoot(sc, co, P("head_side"), tuple(hc + V(40, 6, 3)), tuple(hc + V(0, 1, 2)), 50)
        shoot(sc, co, P("head_low"), tuple(hc + V(-10, 32, -14)), tuple(hc + V(0, 0, 2)), 50)
        shoot(sc, co, P("head_far"), tuple(hc + V(-35, 170, -12)), tuple(hc + V(0, 0, -3)), 50)
        ec = bone_w(arm, "head_top") + V(EYE_X, 10.0 - 6.0, EYE_Z - HEAD_TOP)
        shoot(sc, co, P("eye_close"), tuple(ec + V(-1.5, 12, 0.6)), tuple(ec), 50)
        if has and "roar" in bpy.data.actions:
            set_action(arm, "roar", 24)
            hc = bone_w(arm, "mouth")
            shoot(sc, co, P("mouth_open_close"), tuple(hc + V(-8, 30, 3)), tuple(hc + V(0, -2, 1)), 50)
            shoot(sc, co, P("mouth_open_full"), (-90, 110, 36), (0, 0, 32), 35)
        set_action(arm, None, 0)
        shoot(sc, co, P("rest_front"), (0, 175, 34), (0, 0, 30), 35)
        shoot(sc, co, P("tent_close"), (-60, 60, 12), (-14, 10, 6), 40)
    if only in (None, "views", "pose"):
        # dik durus kontrolu: saf yan + 25 derece yukseklikten 3/4 (bekleme + 3 teknik, cikis karesinde)
        for nm, f in (("idle", 0), ("idle_aggro", 30), ("sk_sumi", 20), ("sk_hachi_ude", 34), ("sk_tsuno_tsuki", 14)):
            if nm not in bpy.data.actions:
                continue
            set_action(arm, nm, f)
            shoot(sc, co, P("pose_%s_side" % nm), (180, 0, 28), (0, 0, 28), 35)
            shoot(sc, co, P("pose_%s_q34e25" % nm), (-117, 117, 105), (0, 0, 28), 35)
    if only in (None, "anims"):
        for name, act in sorted(bpy.data.actions.items()):
            if name.startswith("Gyuki") or name.startswith("Key"):
                continue
            n = int(act.frame_range[1])
            fr = sorted(set([0, n // 5, 2 * n // 5, 3 * n // 5, 4 * n // 5, n]))
            ri = ACT_RELEASE.get(name)
            if ri is not None and ri not in fr:
                fr = sorted(fr[:-2] + [ri, n]) if len(fr) > 5 else sorted(fr + [ri])
            for f in fr:
                set_action(arm, name, f)
                if name in ("walk", "run", "leap", "turn_l", "turn_r", "hit", "charge", "stomp"):
                    shoot(sc, co, P("a_%s_%03d" % (name, f)), (170, 25, 36), (0, 0, 28), 35)
                else:
                    shoot(sc, co, P("a_%s_%03d" % (name, f)), (-120, 140, 46), (0, 0, 30), 35)
    print("GY_RENDER_OK")


# ====================================================================== sayfalar (PIL)
def compose():
    from PIL import Image, ImageDraw
    os.makedirs(SHOTS, exist_ok=True)
    info = json.load(open(os.path.join(OUT_GLB, "gyuki_info.json"), encoding="utf8")) if os.path.exists(os.path.join(OUT_GLB, "gyuki_info.json")) else {"actions": {}}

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
    sheet("gyuki_%s_govde" % VER, [
        (F("wiki/Gyūki_Restrained.png"), R("front"), "onden: V govde, kucuk bas, U boynuz, kollar (Gyuki_Restrained)", "onden"),
        (F("vid/hi/s_73.png"), R("q34"), "Storm: onde yerde kollar, arkada dik kollar", "3/4"),
        (F("wiki/Gyuki_punches_Kokuo.png"), R("side"), "yan / 3-4: one tasan bas, dirsek dikeni", "yan"),
        (F("wiki/Gyuki.png"), R("back"), "kollar, vantuzlar, spiral uclar (Gyuki)", "arka 3/4"),
        (F("wiki/Hachibi_subduing_team.png"), R("q34_low"), "alt aci, agiz acik (Hachibi_subduing_team)", "alt aci"),
    ])
    sheet("gyuki_%s_yuz" % VER, [
        (F("wiki/Gyuki.png"), R("head_34"), "3/4 yuz: sirittis, ten burun, lif cizgileri, boynuz (Gyuki)", "bas 3/4"),
        (F("wiki/Gyūki_Restrained.png"), R("head_front"), "onden: catik kas, yuvarlak gozler, keci sakali", "bas onden"),
        (F("wiki/Gyuki_punches_Kokuo.png"), R("head_side"), "yan: boynuz, kulak, burun cikintisi", "bas yan"),
        (F("wiki/B_transformed_into_Gyūki.png"), R("mouth_open_close"), "acik agiz: kare disler", "kukreme"),
        (F("wiki/Suigetsu_vs_8-Tails.png"), R("eye_close"), "goz: beyaz halka, pembe iris, kucuk bebek", "goz yakin"),
        (F("vid/hi/s_73.png"), R("head_far"), "uzaktan okunurluk (Storm)", "bas uzak"),
    ])
    lbp = os.path.join(REN, "tail_labels.json")
    if os.path.exists(lbp):
        labels = json.load(open(lbp))
        W_, H_ = 900, 675
        views = [v for v in ("back", "back_high", "top", "q34") if v in labels]
        sh = Image.new("RGB", (W_ * 2, (H_ + 30) * ((len(views) + 1) // 2)), (16, 16, 16)); d = ImageDraw.Draw(sh)
        names = {"a": "arka sag dik", "b": "yan sag kemer", "c": "sag yer", "d": "on sag yer", "e": "on sol yer", "f": "sol yer", "g": "yan sol kemer", "h": "arka sol dik"}
        for i, v in enumerate(views):
            x0 = (i % 2) * W_; y0 = (i // 2) * (H_ + 30)
            im = Image.open(R(v)).convert("RGB").resize((W_, H_))
            dd = ImageDraw.Draw(im)
            for k, t in enumerate(TAILS):
                u, w_ = labels[v][t]
                cx, cy = u * W_, w_ * H_
                dd.ellipse((cx - 15, cy - 15, cx + 15, cy + 15), fill=(255, 220, 0), outline=(0, 0, 0), width=2)
                dd.text((cx - 4, cy - 7), str(k + 1), fill=(0, 0, 0))
            sh.paste(im, (x0, y0 + 30))
            d.text((x0 + 6, y0 + 8), "MODEL %s %s: 8 KUYRUK (dokunac) - sari numaralar 1-8 her kolun 9. eklemi" % (VER, v), fill=(255, 255, 255))
        d.text((6, sh.height - 16), "  ".join("%d=%s" % (k + 1, names[t]) for k, t in enumerate(TAILS)), fill=(255, 220, 0))
        save(sh, "gyuki_%s_kuyruk_sayisi" % VER)
    pf = []
    for nm in ("idle", "idle_aggro", "sk_sumi", "sk_hachi_ude", "sk_tsuno_tsuki"):
        pf += [(R("pose_%s_side" % nm), "%s saf yan (govde dik / hafif one)" % nm), (R("pose_%s_q34e25" % nm), "%s 3/4, 25 derece yukseklik" % nm)]
    if os.path.exists(R("pose_idle_side")):
        grid("gyuki_%s_durus" % VER, pf, cols=2, w=720, h=540)
    grid("gyuki_%s_acilar" % VER, [(R(n), n) for n in ("front", "side", "back", "q34", "q34_low", "top", "rest_front", "head_front", "head_34",
                                                    "head_side", "head_low", "head_far", "mouth_open_close", "mouth_open_full", "eye_close", "tent_close")])
    if os.environ.get("GY_SHEETS_ANIM", "1") == "1" and info.get("actions"):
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
            grid("gyuki_aksiyon_%02d" % (i // 4 + 1), files, cols=6, w=360, h=270)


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
