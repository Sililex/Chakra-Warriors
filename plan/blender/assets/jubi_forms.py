"""Jubi'nin DIGER bicimleri (kanon, Narutopedia 'Ten-Tails / Appearance'):
- form2 (ikinci bicim, Juubi_Revolution.png + evrim videosu 'The Giant' karti): siska insansi, uzun ince uzuvlar, burgulu uzun boyun,
  gorunur bacaklar; iki bacak + SAG kolla durur, SOL kol dirsekten asagisi YOK. Bas: tek goz onde, sag yanda tek kulak, agiz SOL yanda
  (duz disli sirit), agzin ustunde ucgen burun deligi, boynuzlar: yuzun iki yaninda ikiser, gozun altinda iki, kulagin altinda bir,
  tepede tac. Kuyruklarin ucundaki tomurcuklar dusmus: on uzun kuyrugun ucunda insan eli.
- form3 (ucuncu bicim, Juubi_NXB_3rd_form.png + 'Massive 10-Tails v1/v2' kartlari): kaslanmis, tam sol kol, iki ayak ustunde dik
  durur, tepe boynuzlari buyumus; kuyruk uclari yine el.
- shinju (agac bicimi, Ten-Tails_tree.png + 'Tree of 10-Tails v1/v2' kartlari): dumduz uzun burgulu govde, yere yayilan dev kokler,
  tepede tek MOR tomurcuk; tomurcugun icinde Jubi'nin gozu.
Ilk bicim (legless, Juubi_NXB) = jubi.py (jubi.glb; jubi_form1.glb onun kopyasi).
Calistir:  blender -b --python plan/blender/assets/jubi_forms.py -- build form2|form3|shinju
           blender -b --python plan/blender/assets/jubi_forms.py -- render form2|form3|shinju
           python plan/blender/assets/jubi_forms.py compose
"""
import math, os, sys, random, json

ROOT_DIR = r"D:\Naruto 3D Game"
OUT_GLB = os.path.join(ROOT_DIR, "_tmp", "assets", "glb", "jubi")
TMPB = os.path.join(ROOT_DIR, "_tmp", "jubi", "forms")
SHOTS = os.path.join(ROOT_DIR, "Ekran görüntüleri", "2026-12-17", "jubi")
FREFS = os.path.join(ROOT_DIR, "refs", "bijuu", "jubi", "forms")
FPS = 30
TAILS = "abcdefghij"
N_TAIL = 12

try:
    import bpy, bmesh
    from mathutils import Vector, Matrix, Quaternion
    from mathutils.bvhtree import BVHTree
    HAVE_BPY = True
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import gedo_mazo as G
    import son_goku as SG
    import jubi as J
except ImportError:
    HAVE_BPY = False


def V(*a):
    return Vector(a)


# ====================================================================== bicim tanimlari (m, Blender: Z yukari, +Y on, +X sag)
FORMS = {
    "form2": dict(
        title="Jubi ikinci bicim (siska insansi)",
        skin=(0.72, 0.66, 0.52), skin_d=(0.50, 0.45, 0.40), skin_l=(0.82, 0.77, 0.64), line=(0.22, 0.18, 0.16),
        hips=((0, -6, 40), (0, -2, 50)), spine=[(0, -2, 50), (0, 2, 58), (0, 6, 66), (0, 10, 74)],
        neck=((0, 10, 74), (2, 22, 85)), head=((2, 22, 85), (2, 23, 99)), head_c=(2, 25, 92), head_r=(8.0, 9.5, 11.0),
        head_top=105.0, eye=(2.0, 96.5), eye_k=1.25, mouth=(-5.5, 87.0), stump_l=True,
        legs=dict(hip=(9, -6, 38), knee=(22, 14, 34), ank=(20, 2, 5.5), toe=(20, 12, 1.4), r=(5.8, 4.2, 3.0)),
        arm_r=dict(sh=(14, 6, 72), el=(34, 10, 44), wr=(30, 30, 6.5), kn=(31, 37, 2.2), r=(4.6, 3.8, 2.9), planted=True),
        arm_l=dict(sh=(-14, 6, 72), el=(-26, 0, 52), wr=(-28, -2, 45.5), kn=(-28.2, -2.2, 44.8), r=(4.6, 3.8, 2.9), planted=False),
        torso=[((0, -9, 38), (11.5, 9)), ((0, -3, 46), (9.5, 7.5)), ((0, 0, 53), (8.2, 6.4)), ((0, 5, 62), (12.5, 9.8)), ((0, 9, 70), (14.5, 10)), ((0, 11, 75), (11.5, 7.5))],
        tail_root=(0, -13, 44), tail_L=96.0, tail_r=(5.2, 3.6), tail_hand=10.0, fan=150.0, lean=10.0,
        refs=["Ten-Tails__Juubi_Revolution.png", "form2_giant.png", "form1_transformation.png"], body_tris=42000, voxel=0.22),
    "form3": dict(
        title="Jubi ucuncu bicim (kasli, iki ayak)",
        skin=(0.66, 0.62, 0.58), skin_d=(0.46, 0.42, 0.43), skin_l=(0.78, 0.75, 0.70), line=(0.20, 0.17, 0.17),
        hips=((0, 0, 52), (0, 2, 62)), spine=[(0, 2, 62), (0, 3, 72), (0, 4, 82), (0, 5, 92)],
        neck=((0, 5, 92), (0, 9, 101)), head=((0, 9, 101), (0, 10, 117)), head_c=(0, 12, 109), head_r=(9.5, 10.5, 12.0),
        head_top=126.0, eye=(0.0, 113.0), eye_k=1.45, mouth=(-6.0, 103.5), stump_l=False,
        legs=dict(hip=(13, 0, 50), knee=(19, 9, 27), ank=(21, 0, 5.5), toe=(21, 12, 1.4), r=(8.5, 6.2, 4.0)),
        arm_r=dict(sh=(22, 2, 94), el=(36, -3, 70), wr=(42, 6, 45), kn=(43, 9, 35), r=(7.6, 6.4, 4.6), planted=False),
        arm_l=dict(sh=(-22, 2, 94), el=(-36, -3, 70), wr=(-42, 6, 45), kn=(-43, 9, 35), r=(7.6, 6.4, 4.6), planted=False),
        torso=[((0, -2, 48), (14, 10)), ((0, 1, 58), (12.5, 9)), ((0, 3, 70), (14, 9.5)), ((0, 4, 82), (18, 11)), ((0, 5, 91), (20, 11)), ((0, 6, 96), (13, 8))],
        tail_root=(0, -10, 58), tail_L=120.0, tail_r=(6.0, 4.2), tail_hand=12.0, fan=160.0, lean=16.0,
        refs=["Ten-Tails__Juubi_NXB_3rd_form.png", "form3_massive_v1.png", "form3_massive_v2.png"], body_tris=52000, voxel=0.26),
}


def X(v, sx):
    return V(v[0] * sx, v[1], v[2])


def fan_deg(F, i):
    return -F["fan"] / 2 + F["fan"] * i / 9


def tail_ctrl(F, i):
    """kuyruk orta cizgisi: belin altindan yelpaze gibi acilir, yukari-disa kalkar, ucu (elli) disa-one kivrilir"""
    phi = math.radians(fan_deg(F, i))
    root = V(*F["tail_root"]) + V(math.sin(phi) * 4.0, -2.0, math.cos(phi) * 2.0 - 1.0)
    L = F["tail_L"] * (1 - 0.12 * math.sin(phi) ** 2)
    stag = 1 if i % 2 else -1
    p = root.copy(); out = [p.copy()]
    NS = 40
    for k in range(1, NS + 1):
        u = k / NS
        ph = phi * (1 + 0.35 * u) + 0.30 * math.sin(2 * math.pi * 1.1 * u + i * 1.7) * u
        o = V(math.sin(ph), 0, math.cos(ph))
        b = math.radians(F["lean"] + 8 * stag) + math.radians(30) * math.sin(math.pi * u) - math.radians(60) * u ** 2.2
        d = (o * math.cos(b) + V(0, -1, 0) * math.sin(b)).normalized()
        p = p + d * (L / NS)
        if k % 4 == 0:
            out.append(p.copy())
    return out


def finger_set(wr, kn, side, planted, sx, scale):
    """el: 4 parmak (2 bogum) + bas parmak; yerde basan elde parmaklar one-asagi, sarkan elde asagi uzanir"""
    fwd = (kn - wr).normalized()
    out = []
    for i in range(4):
        ox = (-1.5 + i) * 1.15 * scale
        spl = math.radians((-12, -4, 4, 12)[i])
        if planted:
            f2 = V(fwd.x, fwd.y, 0).normalized()
            d = (f2 * math.cos(spl) + side * math.sin(spl)).normalized()
            base = kn + side * ox + V(0, 0, 0.5 * scale)
            j1 = base + d * 2.2 * scale + V(0, 0, -0.75 * scale)
            j2 = j1 + d * 1.9 * scale + V(0, 0, -0.65 * scale)
        else:
            d = (fwd + side * math.sin(spl) * 0.6).normalized()
            base = kn + side * ox
            j1 = base + d * 2.6 * scale + V(0, 1, 0) * 0.3 * scale
            j2 = j1 + (d + V(0, 0.4, 0)).normalized() * 2.2 * scale
        out.append((base, j1, j2))
    t0 = wr + fwd * 0.4 * scale - side * 1.9 * scale
    t1 = t0 + (fwd - side * 0.6).normalized() * 1.8 * scale
    t2 = t1 + (fwd - side * 0.2).normalized() * 1.6 * scale
    return out, (t0, t1, t2)


def rig_def(F):
    B = [("root", V(0, 0, 0), V(0, 4, 0), None),
         ("hips", V(*F["hips"][0]), V(*F["hips"][1]), "root")]
    sp = F["spine"]
    for nm, a, b, par in (("spine_01", sp[0], sp[1], "hips"), ("spine_02", sp[1], sp[2], "spine_01"), ("chest", sp[2], sp[3], "spine_02")):
        B.append((nm, V(*a), V(*b), par))
    B.append(("neck_01", V(*F["neck"][0]), V(*F["neck"][1]), "chest"))
    B.append(("head", V(*F["head"][0]), V(*F["head"][1]), "neck_01"))
    hc = V(*F["head_c"]); mx, mz = F["mouth"]
    B.append(("jaw", V(mx, hc.y + 2, mz + 1), V(mx, hc.y + F["head_r"][1], mz - 1.5), "head"))
    B.append(("mouth", V(mx, hc.y + F["head_r"][1] + 2.0, mz), V(mx, hc.y + F["head_r"][1] + 6.0, mz), "head"))
    B.append(("head_top", V(hc.x, hc.y - 1, F["head_top"]), V(hc.x, hc.y - 1, F["head_top"] + 2), "head"))
    B.append(("belly", V(*F["spine"][0]) + V(0, 4, -2), V(*F["spine"][0]) + V(0, 6, -8), "spine_01"))
    for s, sx in (("R", 1), ("L", -1)):
        A = F["arm_r"] if s == "R" else F["arm_l"]
        sh, el, wr, kn = (V(*A[k]) for k in ("sh", "el", "wr", "kn"))
        B += [("clavicle." + s, V(4 * sx, sh.y + 2, sh.z), sh, "chest"),
              ("upper_arm." + s, sh, el, "clavicle." + s),
              ("forearm." + s, el, wr, "upper_arm." + s),
              ("hand." + s, wr, kn, "forearm." + s)]
        side = V(sx, 0, 0) if A["planted"] else V(0, 1, 0).cross(kn - wr).normalized() * -sx
        sc = A["r"][2] / 2.4 * 1.0
        fs, th = finger_set(wr, kn, V(sx, 0, 0) if A["planted"] else V(sx, 0, 0), A["planted"], sx, max(1.0, sc))
        for i, (b0, j1, j2) in enumerate(fs):
            B += [("finger%d_1.%s" % (i + 1, s), b0, j1, "hand." + s), ("finger%d_2.%s" % (i + 1, s), j1, j2, "finger%d_1.%s" % (i + 1, s))]
        B += [("thumb_1." + s, th[0], th[1], "hand." + s), ("thumb_2." + s, th[1], th[2], "thumb_1." + s)]
        Lg = F["legs"]
        B += [("thigh." + s, X(Lg["hip"], sx), X(Lg["knee"], sx), "hips"),
              ("shin." + s, X(Lg["knee"], sx), X(Lg["ank"], sx), "thigh." + s),
              ("foot." + s, X(Lg["ank"], sx), X(Lg["toe"], sx), "shin." + s)]
    for i, t in enumerate(TAILS):
        c = J.Curve(tail_ctrl(F, i))
        prev = "hips"
        for k in range(N_TAIL):
            nm = "tail_%s_%02d" % (t, k + 1)
            B.append((nm, c.at(c.L * k / N_TAIL), c.at(c.L * (k + 1) / N_TAIL), prev)); prev = nm
    return B


def build_high(F, bdef, col):
    bone = {b[0]: b for b in bdef}
    H = lambda n: bone[n][1]
    T = lambda n: bone[n][2]
    parts = []

    def add(o, bones, fall=3.0):
        parts.append((o, bones, fall))
    tp = [V(*p) for p, r in F["torso"]]; tr = [r for p, r in F["torso"]]
    add(G.tube("hp_torso", tp, tr, ref=V(1, 0, 0), ring=40, sub=5, col=col, cap0=0.8, cap1=0.5), ["hips", "spine_01", "spine_02", "chest"], 4.0)
    if F is FORMS["form3"]:
        # gogus: tek yassi kama (omuzlara uzanir), ortada omurga sirti; yuvarlak gogus / kalca kureleri YOK
        add(G.tube("hp_chest", [V(-19, 3, 89), V(0, 9.5, 87), V(19, 3, 89)], [(7.5, 4.5), (7.0, 4.0), (7.5, 4.5)], ref=V(0, 0, 1), ring=24, sub=4,
                   col=col, cap0=0.8, cap1=0.8), ["chest"], 3.0)
        add(G.tube("hp_keel", [V(0, 9, 92), V(0, 10.5, 84), V(0, 9.5, 74)], [(2.0, 1.6), (1.8, 1.6), (1.4, 1.2)], ref=V(1, 0, 0), ring=12, sub=3,
                   col=col, cap0=0.6, cap1=0.6), ["chest", "spine_02"], 2.0)
        for sx in (1, -1):        # gogus / karin / sirt kaslari
            add(G.ellipsoid("hp_lat%d" % sx, V(13 * sx, -1, 80), (6.5, 7.0, 11.0), col=col, seg=32), ["spine_02", "chest"], 3.0)
            add(G.ellipsoid("hp_trap%d" % sx, V(11 * sx, 0, 96), (10, 7, 5), col=col, seg=28), ["chest", "clavicle." + ("R" if sx > 0 else "L")], 3.0)
    else:
        for sx in (1, -1):        # siska: kalca kemigi, kaburga cikintisi, kurek
            add(G.ellipsoid("hp_pelv%d" % sx, V(6.5 * sx, -5, 40), (5.0, 5.5, 4.5), col=col, seg=28), ["hips"], 2.0)
            add(G.ellipsoid("hp_scap%d" % sx, V(8 * sx, 2, 71), (5.5, 3.5, 5.0), col=col, seg=28), ["chest"], 2.0)
            for k in range(5):        # kaburgalar (deri altinda kabarik serit)
                z = 70 - 3.0 * k
                a = [V(0.8 * sx, 8.5 + 0.2 * k, z + 0.5), V(6.0 * sx, 7.5, z - 0.4), V(10.0 * sx, 3.5, z - 1.6), V(10.0 * sx, -1.5, z - 1.8)]
                add(G.tube("hp_rib%d%d" % (sx, k), a, [(0.9, 0.7)] * 4, ref=V(0, 0, 1), ring=10, sub=3, col=col, cap0=0.6, cap1=0.6), ["chest", "spine_02"], 2.0)
    hc = V(*F["head_c"]); hr = F["head_r"]
    nk0, nk1 = V(*F["neck"][0]), V(*F["neck"][1])
    nr = 4.5 if F is FORMS["form2"] else 7.5
    add(G.tube("hp_neck", [nk0 - V(0, 2, 2), nk0.lerp(nk1, 0.5) + V(0.8, 0, 0), nk1, hc - V(0, 3, 2)], [(nr * 1.3, nr), (nr, nr * 0.9), (nr, nr * 0.95), (nr * 1.1, nr)],
                 ref=V(1, 0, 0), ring=24, sub=4, col=col), ["neck_01", "chest", "head"], 3.0)
    add(G.ellipsoid("hp_head", hc, hr, col=col, seg=48), ["head"], 3.0)
    add(G.ellipsoid("hp_face", hc + V(0, hr[1] * 0.45, -hr[2] * 0.15), (hr[0] * 0.85, hr[1] * 0.6, hr[2] * 0.75), col=col, seg=40), ["head"], 3.0)
    ex, ez = F["eye"]
    for sx in (1, -1):
        add(G.ellipsoid("hp_brow%d" % sx, V(ex + 3.4 * F["eye_k"] * sx, hc.y + hr[1] * 0.78, ez + 2.6), (3.0, 2.2, 2.2), col=col, seg=24), ["head"], 2.0)
    # sag yanda tek kulak (kanon), yassi yaprak bicimi
    add(G.ellipsoid("hp_ear", hc + V(hr[0] * 0.95, -1, 1), (5.5, 1.4, 4.2), col=col, seg=28, rot=Quaternion(V(0, 1, 0), math.radians(-30))), ["head"], 2.0)
    # kollar
    for s, sx in (("R", 1), ("L", -1)):
        A = F["arm_r"] if s == "R" else F["arm_l"]
        r0, r1, r2 = A["r"]
        add(G.ellipsoid("hp_delt" + s, H("upper_arm." + s), (r0 * 1.35, r0 * 1.3, r0 * 1.2), col=col, seg=28), ["clavicle." + s, "upper_arm." + s, "chest"], 3.0)
        a, b_ = H("upper_arm." + s), T("upper_arm." + s); d = (b_ - a).normalized()
        add(G.tube("hp_uarm" + s, [a, a + (b_ - a) * 0.4, b_], [(r0, r0 * 0.95), (r0 * 0.92, r0 * 0.85), (r1, r1)], ref=V(0, 0, 1), ring=24, col=col), ["upper_arm." + s], 3.0)
        add(G.ellipsoid("hp_elb" + s, b_, (r1 * 1.05,) * 3, col=col, seg=24), ["upper_arm." + s, "forearm." + s], 3.0)
        if F["stump_l"] and s == "L":
            a, b_ = H("forearm." + s), T("forearm." + s); d = (b_ - a).normalized()
            add(G.tube("hp_stump", [a, a + d * 3.0, b_ + d * 1.0], [(r1, r1), (r1 * 0.95, r1 * 0.9), (r1 * 0.8, r1 * 0.75)], ref=V(1, 0, 0), ring=20, col=col, cap1=0.9),
                ["forearm." + s], 2.0)
            continue
        a, b_ = H("forearm." + s), T("forearm." + s)
        add(G.tube("hp_farm" + s, [a, a + (b_ - a) * 0.35, b_], [(r1, r1 * 0.95), (r1 * 1.05, r1 * 0.9), (r2, r2 * 0.8)], ref=V(1, 0, 0), ring=24, col=col), ["forearm." + s], 3.0)
        wr, kn = H("hand." + s), T("hand." + s)
        add(G.tube("hp_hand" + s, [wr, wr.lerp(kn, 0.5), kn], [(r2 * 1.3, r2 * 0.6), (r2 * 1.55, r2 * 0.55), (r2 * 1.5, r2 * 0.5)],
                   ref=V(1, 0, 0) if A["planted"] else V(1, 0, 0), ring=20, col=col, cap0=0.5, cap1=0.6), ["hand." + s], 2.0)
        fr = r2 * 0.34
        for i in range(4):
            n1 = "finger%d_1.%s" % (i + 1, s); n2 = "finger%d_2.%s" % (i + 1, s)
            add(G.tube("hp_" + n1, [H(n1), T(n1), T(n2)], [(fr, fr * 0.9), (fr * 0.9, fr * 0.85), (fr * 0.65, fr * 0.6)], ref=V(0, 0, 1), ring=12, sub=3, col=col, cap1=0.6),
                [n1, n2], 1.0)
        add(G.tube("hp_thumb" + s, [H("thumb_1." + s), T("thumb_1." + s), T("thumb_2." + s)], [(fr * 1.15, fr), (fr, fr * 0.9), (fr * 0.7, fr * 0.65)],
                   ref=V(0, 0, 1), ring=12, sub=3, col=col, cap0=0.6, cap1=0.6), ["thumb_1." + s, "thumb_2." + s], 1.0)
    # bacaklar
    Lg = F["legs"]; r0, r1, r2 = Lg["r"]
    for s, sx in (("R", 1), ("L", -1)):
        a, b_ = H("thigh." + s), T("thigh." + s)
        add(G.tube("hp_thigh" + s, [a + (a - b_).normalized() * 2, a.lerp(b_, 0.45), b_], [(r0, r0), (r0 * 0.9, r0 * 0.85), (r1, r1)], ref=V(1, 0, 0), ring=24, col=col), ["thigh." + s], 3.0)
        add(G.ellipsoid("hp_knee" + s, b_, (r1 * 1.05,) * 3, col=col, seg=24), ["thigh." + s, "shin." + s], 3.0)
        a, b_ = H("shin." + s), T("shin." + s)
        add(G.tube("hp_shin" + s, [a, a.lerp(b_, 0.35), b_], [(r1, r1), (r1 * 0.95, r1 * 0.9), (r2, r2)], ref=V(1, 0, 0), ring=22, col=col), ["shin." + s], 3.0)
        ank, toe = H("foot." + s), T("foot." + s)
        add(G.tube("hp_foot" + s, [ank + V(0, -r2 * 0.8, -ank.z + r2 * 0.6), ank + V(0, 0, -ank.z * 0.5 + 0.5), toe + V(0, 0, 0.3)],
                   [(r2 * 1.1, r2 * 0.6), (r2 * 1.25, r2 * 0.55), (r2 * 1.2, r2 * 0.35)], ref=V(1, 0, 0), ring=20, col=col, cap0=0.8, cap1=0.6), ["foot." + s], 2.0)
        add(G.ellipsoid("hp_ankle" + s, ank, (r2,) * 3, col=col, seg=20), ["shin." + s, "foot." + s], 2.0)
    # kuyruk kokleri
    for i, t in enumerate(TAILS):
        c = J.Curve(tail_ctrl(F, i))
        pts = [c.at(c.L * 0.06 * k / 4) for k in range(5)]
        r = F["tail_r"][0] * 1.1
        add(G.tube("hp_troot" + t, pts, [(r, r)] * 5, ref=V(1, 0, 0), ring=16, sub=2, col=col, cap0=0.8, cap1=None), ["hips", "tail_%s_01" % t], 2.0)
    return parts


def make_mesh(parts, hcol, gcol, name, tris, voxel):
    bm = bmesh.new()
    for o, _, _ in parts:
        bm.from_mesh(o.data)
    uni = G.obj_from_bm(name + "_u", bm, (), hcol)
    mr = uni.modifiers.new("rm", 'REMESH'); mr.mode = 'VOXEL'; mr.voxel_size = voxel; mr.adaptivity = 0.0
    ms = uni.modifiers.new("sm", 'SMOOTH'); ms.factor = 0.5; ms.iterations = 3
    G.apply_mods(uni)
    for v in uni.data.vertices:
        if v.co.z < 0.3:
            v.co.z = 0.3
    bvh = BVHTree.FromObject(uni, bpy.context.evaluated_depsgraph_get())
    nt = len(uni.data.polygons) * 2
    body = bpy.data.objects.new(name, uni.data.copy()); gcol.objects.link(body)
    md = body.modifiers.new("dec", 'DECIMATE'); md.ratio = min(1.0, tris / max(nt, 1)); md.use_symmetry = False
    body.modifiers.new("tri", 'TRIANGULATE')
    G.apply_mods(body)
    bmd = bmesh.new(); bmd.from_mesh(body.data)
    bmesh.ops.remove_doubles(bmd, verts=bmd.verts, dist=1e-4)
    bmesh.ops.dissolve_degenerate(bmd, edges=bmd.edges, dist=1e-4)
    bmesh.ops.triangulate(bmd, faces=bmd.faces)
    bmesh.ops.recalc_face_normals(bmd, faces=bmd.faces)
    bmd.to_mesh(body.data); bmd.free(); body.data.validate()
    for p in body.data.polygons:
        p.use_smooth = True
    bpy.data.objects.remove(uni)
    bpy.context.view_layer.objects.active = body
    for o in bpy.context.view_layer.objects:
        o.select_set(o == body)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(45), island_margin=0.002)
    bpy.ops.object.mode_set(mode='OBJECT')
    print("JF", name, "tris", len(body.data.polygons))
    return body, bvh


def paint_skin(geo, F, name, extra=None):
    """boyali 2-3 ton ten: AO golge (mor-gri), ust yuzde acik yama, seyrek koyu lif / catlak cizgileri (es yukselti egrileri), dip kiri"""
    import numpy as np
    pos, nrm, ao = geo["pos"], geo["nrm"], geo["ao"]
    valid = pos[..., 0] > -9000
    pt = SG.Painter(pos, nrm, valid)
    P, Nn = pt.P, pt.N
    nz = SG.vnoise(P, 0.07, 1) * 0.6 + SG.vnoise(P, 0.23, 2) * 0.4
    aov = ao.reshape(-1)[pt.idx]
    t_ao = np.clip((aov - 0.55) / 0.10, 0, 1)
    down = np.clip((-Nn[:, 2] - 0.4) / 0.15, 0, 1)
    sh = np.clip(t_ao * (1 - 0.75 * down), 0, 1)[:, None]
    col = np.array(F["skin"]) * (0.95 + 0.09 * nz)[:, None]
    col = col * sh + np.array(F["skin_d"]) * (1 - sh)
    top = np.clip((Nn[:, 2] - 0.55) / 0.2, 0, 1) * t_ao * (SG.vnoise(P, 0.18, 9) > 0.42)
    col = col * (1 - 0.5 * top[:, None]) + np.array(F["skin_l"]) * 0.5 * top[:, None]
    # lif / catlak: iki olcekte gurultu es-egrisi, seyrek maske
    n1 = SG.vnoise(P * np.array([1.0, 1.0, 0.35]), 0.09, 31)
    n2 = SG.vnoise(P, 0.21, 33)
    msk = SG.vnoise(P, 0.05, 35) > 0.45
    lines = ((np.abs(n1 - 0.5) < 0.010) & msk) | ((np.abs(n2 - 0.5) < 0.008) & (SG.vnoise(P, 0.07, 37) > 0.62))
    dirt = np.clip((5.0 - P[:, 2]) / 4.5, 0, 1) * (0.4 + 0.6 * SG.vnoise(P, 0.5, 4))
    col = col * (1 - 0.35 * dirt[:, None]) + np.array((0.34, 0.29, 0.24)) * 0.35 * dirt[:, None]
    col = np.where(lines[:, None], np.array(F["line"]), col)
    if extra:
        col = extra(P, Nn, col)
    img = np.zeros((SG.TEX * SG.TEX, 4), dtype=np.float32); img[:, 3] = 1
    img[:, :3] = np.array(F["skin"])
    img[pt.idx, :3] = np.clip(col, 0, 1)
    p = os.path.join(TMPB, "tex", name + ".png")
    SG.save_png(p, img.reshape(SG.TEX, SG.TEX, 4))
    return p


def face_paint(F):
    """agiz (sol yanda duz disli sirit), ucgen burun deligi, form2'de kaburga golgeleri"""
    import numpy as np
    hc = np.array(F["head_c"]); hr = F["head_r"]
    mx, mz = F["mouth"]; line = np.array(F["line"])

    def fn(P, N, col):
        x, y, z = P[:, 0], P[:, 1], P[:, 2]
        front = (y > hc[1] + hr[1] * 0.25) & (N[:, 1] > 0.05)
        # sirit: sol yanda, hafif yukari kivrik; uzerinde ve altinda duz disler (fildisi dikdortgen, koyu araliklar)
        u = (x - (mx + 1.5)) / 6.5
        inm = front & (np.abs(u) < 1.0)
        zl = mz + 1.4 * u * u - 0.6 * u
        dz = z - zl
        teeth = inm & (np.abs(dz) < 1.35) & (np.abs(dz) > 0.18)
        gap = (np.mod((x - mx) / 0.95, 1.0) < 0.16)
        ivory = np.array((0.90, 0.86, 0.72))
        col = np.where((teeth & ~gap)[:, None], ivory, col)
        col = np.where((teeth & gap)[:, None], line, col)
        edge = inm & ((np.abs(dz) <= 0.18) | (np.abs(np.abs(dz) - 1.45) < 0.12))
        col = np.where(edge[:, None], line, col)
        # ucgen burun deligi agzin ustunde
        nx, nzz = mx + 1.2, mz + 3.4
        tri = front & (z > nzz - 0.9) & (z < nzz + 0.9) & (np.abs(x - nx) < (nzz + 0.9 - z) * 0.55)
        col = np.where(tri[:, None], np.array((0.12, 0.08, 0.08)), col)
        if F is FORMS["form2"]:
            ribs = (y > 0) & (z > 55) & (z < 72) & (np.abs(x) > 2.0) & (np.abs(x) < 11.5) & (np.mod(z + np.abs(x) * 0.25, 3.0) < 0.45)
            col = np.where(ribs[:, None], col * 0.72, col)
        return col
    return fn


def eye_grid(F, body, gcol, k):
    """Rinne Sharingan (jubi.eye_tex dokusu) bas onune izdusumlu goz agi"""
    bvh = BVHTree.FromObject(body, bpy.context.evaluated_depsgraph_get())
    ex, ez = F["eye"]
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap")
    NU, NS = 28, 14
    h = bvh.ray_cast(V(ex, 400, ez), V(0, -1, 0), 800)
    p = h[0]; n = h[1].normalized()
    Up = (V(0, 0, 1) - n * n.z).normalized(); Xo = n.cross(Up).normalized() * -1
    grid = []
    for i in range(NU + 1):
        u = -J.EYE_W + 2 * J.EYE_W * i / NU
        lo, hi = J.eye_lids(u)
        colm = []
        for j in range(NS + 1):
            v = lo + (hi - lo) * j / NS
            q0 = p + Xo * u * k + Up * v * k
            hh = bvh.ray_cast(q0 + n * 6.0, -n, 12.0)
            q = (hh[0] + hh[1].normalized() * 0.08) if hh[0] is not None else q0 + n * 0.08
            colm.append((bm.verts.new(q), (0.5 + u / J.EYE_UV, 0.5 + v / J.EYE_UV)))
        grid.append(colm)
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
    J.TMP = TMPB
    o = G.obj_from_bm("Jubi_eye", bm, [G.mat_tex("M_jf_eye", J.eye_tex(), rough=0.4, glow=0.45)], gcol)
    return o, bvh


def build_tails(F, gcol, tex):
    """on uzun kuyruk, her birinin ucunda insan eli (avuc + 4 parmak + bas parmak); el kuyrugun son kemigine bagli"""
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap")
    NR = 16
    owner = []          # her kose: (kuyruk, s / L)
    r0, r1 = F["tail_r"]
    for ti, t in enumerate(TAILS):
        c = J.Curve(tail_ctrl(F, ti))
        L = c.L
        ns = int(L / 1.8) + 1
        sv = [L * 0.03 + (L * 0.97 - 0.5) * i / (ns - 1) for i in range(ns)]
        rings = []
        for s in sv:
            ce = c.at(s); Tg = c.tan(s)
            W1 = J.tail_side(Tg); N1 = Tg.cross(W1).normalized()
            k = s / L
            r = r0 + (r1 - r0) * k
            ring = []
            for j in range(NR):
                a = 2 * math.pi * j / NR
                ring.append(bm.verts.new(ce + (W1 * math.cos(a) * 1.08 + N1 * math.sin(a) * 0.92) * r * (1 + 0.04 * math.sin(a * 3 + s * 0.4))))
                owner.append((ti, k))
            rings.append(ring)
        for i in range(ns - 1):
            for j in range(NR):
                j2 = (j + 1) % NR
                f = bm.faces.new((rings[i][j], rings[i][j2], rings[i + 1][j2], rings[i + 1][j]))
                for lp, uv in zip(f.loops, ((j / NR, sv[i] / L), ((j + 1) / NR, sv[i] / L), ((j + 1) / NR, sv[i + 1] / L), (j / NR, sv[i + 1] / L))):
                    lp[uvl].uv = uv
        cv = bm.verts.new(c.at(sv[0]) - c.tan(sv[0]) * r0); owner.append((ti, 0.0))
        for j in range(NR):
            f = bm.faces.new((rings[0][(j + 1) % NR], rings[0][j], cv))
            for lp in f.loops:
                lp[uvl].uv = (j / NR, 0.0)
        # el: bilek halkasindan avuc (kapali yassi tup) + parmaklar
        end = c.at(L); Tg = c.tan(L); W1 = J.tail_side(Tg); N1 = Tg.cross(W1).normalized()
        hs = F["tail_hand"]
        bmh = bmesh.new()
        segs = []
        palm = [end - Tg * 1.0, end + Tg * hs * 0.45, end + Tg * hs * 0.9]
        segs.append((palm, [(r1 * 1.1, r1 * 0.9), (hs * 0.42, hs * 0.16), (hs * 0.40, hs * 0.14)], W1))
        for fi in range(4):
            off = (-1.5 + fi) * hs * 0.24
            b0 = end + Tg * hs * 0.88 + W1 * off
            d = (Tg + W1 * (-0.08 + 0.05 * fi) + N1 * 0.35).normalized()
            fl = hs * (0.55 if fi in (1, 2) else 0.46)
            j1 = b0 + d * fl
            j2 = j1 + (d + N1 * 0.6).normalized() * fl * 0.8
            segs.append(([b0, j1, j2], [(hs * 0.085, hs * 0.08), (hs * 0.08, hs * 0.075), (hs * 0.05, hs * 0.05)], N1))
        tb = end + Tg * hs * 0.3 - W1 * hs * 0.4
        segs.append(([tb, tb + (Tg - W1).normalized() * hs * 0.4, tb + (Tg - W1 * 0.3 + N1 * 0.4).normalized() * hs * 0.75],
                     [(hs * 0.1, hs * 0.09), (hs * 0.085, hs * 0.08), (hs * 0.055, hs * 0.05)], N1))
        for pts, rads, ref in segs:
            v0 = len(bm.verts)
            n0, n1 = J.tube_uv(bm, uvl, pts, rads, ref, "horn", ring=10, sub=3)
            for vi in range(n0, n1):
                owner.append((ti, 1.0))
        for f in bm.faces:
            pass
    # el parcalarinin UV'si 'horn' atlas sutununa dustu: kuyruk dokusunda ust bolgeye esle (ten rengi)
    for f in bm.faces:
        for lp in f.loops:
            u, v = lp[uvl].uv
    bm.normal_update()
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = G.obj_from_bm("Jubi_tails", bm, [SG.mat_img("M_jf_tail", tex)], gcol)
    for p in o.data.polygons:
        p.use_smooth = True
    print("JF tails tris", sum(len(p.vertices) - 2 for p in o.data.polygons))
    return o, owner


def skin_tails(o, arm, owner):
    gs = {}
    for t in TAILS:
        for k in range(N_TAIL):
            gs[(t, k)] = o.vertex_groups.new(name="tail_%s_%02d" % (t, k + 1))
    gh = o.vertex_groups.new(name="hips")
    for vi, (ti, kk) in enumerate(owner):
        t = TAILS[ti]
        f = kk * N_TAIL - 0.5
        k0 = int(math.floor(f)); tt = f - k0
        ws = {}
        for k, w in ((k0, 1 - tt), (k0 + 1, tt)):
            k = max(0, min(N_TAIL - 1, k)); ws[k] = ws.get(k, 0) + w
        hw = max(0.0, min(1.0, (0.06 - kk) / 0.06)) * 0.7
        for k, w in ws.items():
            if w * (1 - hw) > 0.01:
                gs[(t, k)].add([vi], w * (1 - hw), 'REPLACE')
        if hw > 0.01:
            gh.add([vi], hw, 'REPLACE')
    o.modifiers.new("Armature", 'ARMATURE').object = arm
    o.parent = arm


def build_horns(F, gcol, bvh, bdef):
    """boynuzlar: tepede tac, yuzun iki yaninda ikiser, gozun altinda iki, kulagin altinda bir (kanon); tek malzeme atlas"""
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap")
    spec = []
    hc = V(*F["head_c"]); hr = F["head_r"]; big = 1.0 if F is FORMS["form2"] else 1.5
    def surf(p, d):
        h = bvh.ray_cast(p + d * 40, -d, 80)
        return (h[0], h[1].normalized()) if h[0] is not None else (p, d)
    # tac: tepede cember (7 boynuz, arkaya egik)
    for i in range(7):
        a = math.radians(-150 + 300 * i / 6)
        d = V(math.sin(a) * 0.75, -math.cos(a) * 0.55 + 0.1, 0.9).normalized()
        p, n = surf(hc + V(0, 0, hr[2] * 0.5), d)
        ln = (6.0 + 3.0 * math.cos(a * 0.5)) * big
        spec.append(J.spike(bm, uvl, p - n * 0.4, n, V(0, -1, 0.2).normalized(), ln, 1.3 * big, bend=0.5) + ("head",))
    for sx in (1, -1):
        for dz in (2.5, -1.5):          # yuzun iki yaninda ikiser
            p, n = surf(hc + V(sx * hr[0] * 0.7, hr[1] * 0.3, dz), V(sx, 0.4, 0.2).normalized())
            spec.append(J.spike(bm, uvl, p - n * 0.3, n, V(sx * 0.3, -1, 0.3).normalized(), 4.2 * big, 1.0 * big, bend=0.6) + ("head",))
        ex, ez = F["eye"]                # gozun altinda iki
        p, n = surf(V(ex + sx * 2.2, hc.y, ez - 4.6 * F["eye_k"] / 1.25), V(sx * 0.3, 1, -0.4).normalized())
        spec.append(J.spike(bm, uvl, p - n * 0.3, n, V(sx * 0.6, 0.2, -1).normalized(), 3.0 * big, 0.8 * big, bend=0.7) + ("head",))
    p, n = surf(hc + V(hr[0] * 0.8, -1, -4.5), V(1, 0, -0.5).normalized())     # kulagin altinda bir
    spec.append(J.spike(bm, uvl, p - n * 0.3, n, V(0.4, -1, -0.3).normalized(), 4.0 * big, 1.0 * big, bend=0.6) + ("head",))
    J.TMP = TMPB
    o = G.obj_from_bm("Jubi_bone", bm, [SG.mat_img("M_jf_bone", J.bone_tex(), rough=0.75)], gcol)
    for p_ in o.data.polygons:
        p_.use_smooth = True
    return o, [(a, b, bn) for a, b, bn in spec]


# ====================================================================== animasyon (iki ayak / form2: iki ayak + sag kol)
def qx(d): return G.qx(d)
def qy(d): return G.qy(d)
def qz(d): return G.qz(d)


REST = {}
ACT = {}
LOG = {}


def pose_from(rig, F, o, t_sec):
    R, Tr, S = {}, {}, {}
    g = lambda k, d=0.0: o.get(k, d)
    R["hips"] = qz(g("yaw")) @ qx(-g("lean")) @ qy(g("roll"))
    Tr["hips"] = V(g("hx"), g("hy"), g("hz"))
    for b, w in (("spine_01", 0.3), ("spine_02", 0.35), ("chest", 0.35)):
        R[b] = qx(-g("lean2") * w + g("breathe") * w) @ qz(g("twist") * w) @ qy(g("roll2") * w)
    R["neck_01"] = qx(g("head") * 0.4) @ qz(g("head_yaw") * 0.4 + g("neck_twist"))
    R["head"] = qx(g("head") * 0.6) @ qz(g("head_yaw") * 0.6) @ qy(g("head_roll"))
    for s, sx in (("R", 1), ("L", -1)):
        R["clavicle." + s] = qy(-sx * g("shrug_" + s, g("shrug")))
        c = g("curl_" + s, g("curl", 0.0))
        for i in range(1, 5):
            ax = REST["fax"][(i, s)]
            R["finger%d_1.%s" % (i, s)] = Quaternion(ax, math.radians(-c * 0.6))
            R["finger%d_2.%s" % (i, s)] = Quaternion(ax, math.radians(-c))
        R["thumb_2." + s] = Quaternion(REST["fax"][(0, s)], math.radians(-c * 0.5))
    ty, tp, tw, tf = g("tail_yaw"), g("tail_pitch"), g("tail_wave", 2.0), g("tail_freq", 0.25)
    for i, t in enumerate(TAILS):
        sg = math.sin(math.radians(fan_deg(F, i)))
        sp = g("tail_spread") * (1 if sg >= 0 else -1) * (0.4 + 0.6 * abs(sg))
        for k in range(N_TAIL):
            ph = 2 * math.pi * (tf * t_sec) - k * 0.45 + i * 1.13
            amp = (0.3 + k / N_TAIL) * (0.3 if k == 0 else 1.0)
            R["tail_%s_%02d" % (t, k + 1)] = qz(ty / N_TAIL + tw * math.sin(ph) * amp) @ qx(-tp / N_TAIL - g("tail_curl") * k / N_TAIL + 0.5 * tw * math.cos(ph * 0.8) * amp) @ qy(sp / N_TAIL)
    for s, sx in (("R", 1), ("L", -1)):
        ft = V(g("fx_" + s), g("fy_" + s), g("fz_" + s)) + REST["foot"][s]
        rig.ik2(R, Tr, "thigh." + s, "shin." + s, ft, V(sx * 0.35, 1, 0.25))
        rig.orient(R, Tr, "foot." + s, qz(g("fyaw_" + s)) @ qx(g("fpitch_" + s)))
    for s, sx in (("R", 1), ("L", -1)):
        A = F["arm_r"] if s == "R" else F["arm_l"]
        if A["planted"]:
            ht = V(g("hdx_" + s), g("hdy_" + s), g("hdz_" + s)) + REST["hand"][s]
            rig.ik2(R, Tr, "upper_arm." + s, "forearm." + s, ht, V(sx * 1.0, -0.6, 0.8))
            rig.orient(R, Tr, "hand." + s, qz(sx * g("hyaw_" + s)) @ qx(g("hpitch_" + s)))
        else:
            # serbest kol: omuzda one / yana, dirsekte bukulme (FK)
            R["upper_arm." + s] = qx(g("arm_fwd_" + s, g("arm_fwd"))) @ qy(-sx * g("arm_out_" + s, g("arm_out")))
            R["forearm." + s] = Quaternion(REST["elax"][s], math.radians(g("elbow_" + s, g("elbow"))))
    # parmak / ayak ucu yere girmez
    for it in range(3):
        M = rig.fk(R, Tr); fixed = False
        for s in ("R", "L"):
            planted_arm = (F["arm_r"] if s == "R" else F["arm_l"])["planted"]
            for i in (range(1, 6) if planted_arm else ()):
                n1, n2, ax = (("finger%d_1.%s" % (i, s), "finger%d_2.%s" % (i, s), REST["fax"][(i, s)]) if i < 5 else ("thumb_1." + s, "thumb_2." + s, REST["fax"][(0, s)]))
                tip = rig.tail_of(M, n2); fl = REST["floor"][n2]
                if tip.z < fl - 0.02:
                    lev = max(1.0, (tip - M[n1].translation).length)
                    R[n1] = Quaternion(ax, math.asin(min(1.0, (fl - tip.z) / lev)) * 1.15) @ R.get(n1, Quaternion()); fixed = True
            toe = rig.tail_of(M, "foot." + s); fl = REST["floor"]["foot." + s]
            if toe.z < fl - 0.02:
                lev = max(1.0, (toe - M["foot." + s].translation).length)
                ax = rig.dir0["foot." + s].cross(V(0, 0, 1)).normalized()
                R["foot." + s] = Quaternion(ax, math.asin(min(1.0, (fl - toe.z) / lev)) * 1.15) @ R.get("foot." + s, Quaternion()); fixed = True
        if not fixed:
            break
    return R, Tr, S


def run_spec(rig, arm, F, name, n, fn, loop=False, release=None, notes="", planted=()):
    act = G.new_action(arm, name, n - 1 if loop else n)
    c0 = rig.clamps
    frames = []; params = []
    for f in (range(n) if loop else range(n + 1)):
        o = fn(f); params.append(o)
        frames.append(pose_from(rig, F, o, f / FPS))
    J.sim_and_key(rig, frames, loop)
    G.finish_action(arm, act, loop)
    d = {"frames": n, "sec": round(n / FPS, 3), "loop": loop, "ik_clamps": rig.clamps - c0}
    if release is not None:
        d["release_frame"] = release; d["release_k"] = round(release / n, 3)
    if notes:
        d["notes"] = notes
    drift = 0.0; low = 0.0; bmin = 1e9; lg = {"foot.R": [], "foot.L": [], "hand.R": [], "hand.L": [], "body_min_z": []}
    for (R, Tr, S), o in zip(frames, params):
        M = rig.fk(R, Tr)
        for s in ("R", "L"):
            if all(abs(o.get(k + s, 0)) < 1e-6 for k in ("fx_", "fy_", "fz_")):
                drift = max(drift, (M["foot." + s].translation - REST["foot"][s]).length)
            A = F["arm_r"] if s == "R" else F["arm_l"]
            if A["planted"] and all(abs(o.get(k + s, 0)) < 1e-6 for k in ("hdx_", "hdy_", "hdz_")):
                drift = max(drift, (M["hand." + s].translation - REST["hand"][s]).length)
            tz = rig.tail_of(M, "foot." + s).z - REST["floor"]["foot." + s]
            lg["foot." + s].append([round(M["foot." + s].translation.z - REST["foot"][s].z, 3), round(tz, 3)])
            fz = min(rig.tail_of(M, "finger%d_2.%s" % (i, s)).z - REST["floor"]["finger%d_2.%s" % (i, s)] for i in range(1, 5))
            lg["hand." + s].append([round(M["hand." + s].translation.z - REST["hand"][s].z, 3), round(fz, 3)])
            if o.get("underground"):
                continue
            low = min(low, tz)
            if A["planted"]:
                low = min(low, fz)
        bz = min((M[b] @ rig.rest[b].inverted() @ p).z for p, b in REST["low"])
        lg["body_min_z"].append(round(bz, 3))
        if not o.get("underground"):
            bmin = min(bmin, bz)
    d["ground"] = {"planted_max_drift_m": round(drift, 4), "lowest_contact_below_rest_m": round(low, 3), "body_min_z_m": round(bmin, 3)}
    ACT[name] = d; LOG[name] = lg
    return frames


def actions(F, rig, arm, form):
    """cekirdek aksiyon seti (yuruyus olculu, kaymaz). form2: iki ayak + sag kol basar; form3: iki ayak"""
    curve, ss = J.curve, J.ss
    tripod = F["arm_r"]["planted"]

    def K(keys, base=None, extra=None):
        def fn(f):
            o = {k: curve(v, f) for k, v in keys.items()}
            if base:
                for k, v in base.items():
                    o.setdefault(k, v)
            if extra:
                extra(o, f)
            return o
        return fn

    REL = {"arm_out": 12, "elbow": 18, "curl": 10} if not tripod else {"arm_out_L": 10, "elbow_L": 10, "curl": 10}

    def breath(n, amp=1.0):
        return lambda o, f: o.update({"breathe": o.get("breathe", 0) + 1.2 * amp * math.sin(2 * math.pi * f / n),
                                      "hz": o.get("hz", 0) - 0.3 * amp * (0.5 + 0.5 * math.sin(2 * math.pi * f / n))})
    # idle
    n = 120
    run_spec(rig, arm, F, "idle", n, K({"head_yaw": [(0, 0), (30, 6), (90, -6), (120, 0)], "neck_twist": [(0, 0), (60, 4), (120, 0)],
                                        "tail_wave": [(0, 2.0), (120, 2.0)]}, base=dict(REL, tail_freq=1 / 4.0), extra=breath(n)), loop=True,
             notes="ayaklar%s yerde sabit" % (" + sag el" if tripod else ""))
    run_spec(rig, arm, F, "idle_aggro", n, K({"head": [(0, -6), (120, -6)], "lean": [(0, 6), (120, 6)], "hz": [(0, -1.5), (120, -1.5)],
                                              "tail_pitch": [(0, 18), (120, 18)], "tail_spread": [(0, 10), (120, 10)], "curl": [(0, 30), (120, 30)]},
                                             base=dict(REL, tail_wave=3.4, tail_freq=0.5), extra=breath(n, 1.6)), loop=True)

    # yurume / kosu: basan uzuv dunyada sabit (kok oyunda ileri)
    def gait(name, n, a_half, stance, lift, offs, bob, lean):
        T_ = n / FPS; speed = 2 * a_half / (stance * T_)

        def fn(f):
            t = f / n; o = dict(REL)
            for key, off in offs.items():
                kind, s = key.split(".")
                p = (t - off) % 1.0
                if p < stance:
                    k = p / stance; yy = a_half - 2 * a_half * k; zz = 0.0; pit = 0.0
                else:
                    k = (p - stance) / (1 - stance); yy = -a_half + 2 * a_half * ss(k); zz = lift * math.sin(math.pi * k) ** 0.8; pit = 22 * math.sin(math.pi * k) ** 1.5
                if kind == "foot":
                    o["fy_" + s] = yy; o["fz_" + s] = zz; o["fpitch_" + s] = pit * 0.5
                else:
                    o["hdy_" + s] = yy; o["hdz_" + s] = zz; o["hpitch_" + s] = pit
            ph = 2 * math.pi * t
            o.update({"hz": -bob * (0.5 + 0.5 * math.cos(4 * math.pi * t)), "hx": 1.2 * math.sin(ph), "roll": -3 * math.sin(ph), "yaw": 4 * math.sin(ph),
                      "twist": -8 * math.sin(ph), "lean": lean, "head": -lean * 0.6, "tail_wave": 2.6, "tail_freq": 1 / T_})
            if not tripod:
                o["arm_fwd_R"] = -14 * math.sin(ph); o["arm_fwd_L"] = 14 * math.sin(ph)
            return o
        frames = run_spec(rig, arm, F, name, n, fn, loop=True)
        slip = 0.0; prev = {}
        for f, (R, Tr, S) in enumerate(frames):
            M = rig.fk(R, Tr)
            for key, off in offs.items():
                p = (f / n - off) % 1.0; st = p < stance
                wp = M[key].translation.copy()
                if key in prev and prev[key][0] and st:
                    slip = max(slip, ((wp - prev[key][1]) + V(0, speed / FPS, 0)).length)
                prev[key] = (st and ((f + 1) / n - off) % 1.0 < stance, wp)
        ACT[name]["root_speed_mps"] = round(speed, 3); ACT[name]["stance_world_slip_m_per_frame"] = round(slip, 4)
    if tripod:
        gait("walk", 90, 9.0, 0.66, 6.0, {"foot.L": 0.0, "hand.R": 0.33, "foot.R": 0.66}, 1.0, 4.0)
        gait("run", 54, 14.0, 0.5, 10.0, {"foot.L": 0.0, "foot.R": 0.5, "hand.R": 0.25}, 2.4, 10.0)
    else:
        gait("walk", 84, 11.0, 0.62, 7.0, {"foot.L": 0.0, "foot.R": 0.5}, 1.4, 3.0)
        gait("run", 44, 18.0, 0.42, 12.0, {"foot.L": 0.0, "foot.R": 0.5}, 3.0, 12.0)

    # yerinde donus: basan uzuvlar dunyada sabit, kok 45 derece doner (oyun)
    def rz(v, a):
        c, s_ = math.cos(a), math.sin(a)
        return V(c * v.x - s_ * v.y, s_ * v.x + c * v.y, v.z)
    limbs = ["foot.R", "foot.L"] + (["hand.R"] if tripod else [])
    for name, sg in (("turn_l", 1), ("turn_r", -1)):
        n = 60; psi = math.radians(45) * sg
        order = limbs if sg < 0 else limbs[::-1]
        wins = {k: (0.05 + 0.3 * i, 0.32 + 0.3 * i) for i, k in enumerate(order)}

        def fn(f, psi=psi, wins=wins, sg=sg):
            t = f / n; o = dict(REL); o.update({"head_yaw": sg * 14 * math.sin(math.pi * t), "twist": sg * 6 * math.sin(math.pi * t), "tail_yaw": -sg * 20 * math.sin(math.pi * t)})
            for key in limbs:
                kind, s = key.split(".")
                rest = REST[kind][s]
                a, b = wins[key]; k = max(0.0, min(1.0, (t - a) / (b - a))); e = ss(k)
                w = rest.lerp(rz(rest, psi), e) + V(0, 0, 5.0 * math.sin(math.pi * k))
                d = rz(w, -psi * t) - rest
                yaw = math.degrees(psi * e - psi * t)
                if kind == "foot":
                    o["fx_" + s], o["fy_" + s], o["fz_" + s] = d.x, d.y, d.z; o["fyaw_" + s] = yaw
                else:
                    o["hdx_" + s], o["hdy_" + s], o["hdz_" + s] = d.x, d.y, d.z; o["hyaw_" + s] = yaw
            return o
        frames = run_spec(rig, arm, F, name, n, fn, notes="yerinde donus: kok donusunu oyun verir (45 derece / 2 sn dogrusal); basan uzuvlar dunyada sabit")
        slip = 0.0; prev = {}
        for f, (R, Tr, S) in enumerate(frames):
            M = rig.fk(R, Tr); t = f / n
            for key in limbs:
                a, b = wins[key]
                w = rz(M[key].translation, psi * t)
                st = not (a < t < b) and not (a < (f + 1) / n < b)
                if key in prev and prev[key][0] and st:
                    slip = max(slip, (w - prev[key][1]).length)
                prev[key] = (st, w)
        ACT[name]["stance_world_slip_m_per_frame"] = round(slip, 4); ACT[name]["root_turn_deg"] = 45 * sg

    KS = lambda name, n, keys, rel=None, notes="", loop=False, base=None: run_spec(rig, arm, F, name, n, K(keys, base=dict(REL, **(base or {}))), loop=loop, release=rel, notes=notes)
    lk = 0.4 if tripod else 1.0
    KS("roar", 60, {"head": [(0, 0), (10, -10), (20, 24), (46, 20), (60, 0)], "lean": [(0, 0), (10, 6 * lk), (20, -10 * lk), (46, -8 * lk), (60, 0)],
                    "breathe": [(0, 0), (10, -3), (20, 7), (60, 0)], "tail_spread": [(0, 0), (20, 26), (46, 22), (60, 0)], "tail_pitch": [(0, 0), (20, 16), (60, 0)],
                    "tail_wave": [(0, 2), (20, 4), (60, 2)], "head_roll": [(20, 0), (26, 3), (32, -3), (38, 3), (46, 0)],
                    "arm_out": [(0, 12), (20, 40), (46, 36), (60, 12)], "elbow": [(0, 18), (20, 40), (60, 18)], "curl": [(0, 10), (20, -10), (60, 10)]},
       rel=20, notes="kukreme kare 20 (agiz acilmaz: form2/3 agzi boyali sirit, bas ve govde kukrer)")
    if tripod:
        # form2: sol kol kutuk -> vurus kuyruk elleriyle; sag kol yerde kalir
        KS("swipe_r", 40, {"tail_yaw": [(0, 0), (10, 40), (18, -70), (28, -60), (40, 0)], "tail_pitch": [(0, 0), (10, -6), (18, 30), (28, 26), (40, 0)],
                           "yaw": [(0, 0), (10, 8), (18, -12), (40, 0)], "head_yaw": [(0, 0), (10, -10), (18, 14), (40, 0)]}, rel=18,
           notes="kuyruk elleri sagdan sola supurur, temas kare 18 (sol kol kutuk oldugu icin vurus kuyruklarla)")
        KS("swipe_l", 40, {"tail_yaw": [(0, 0), (10, -40), (18, 70), (28, 60), (40, 0)], "tail_pitch": [(0, 0), (10, -6), (18, 30), (28, 26), (40, 0)],
                           "yaw": [(0, 0), (10, -8), (18, 12), (40, 0)], "arm_out_L": [(0, 10), (10, 50), (18, -10), (40, 10)]}, rel=18,
           notes="kutuk kol + kuyruk elleri soldan saga, temas kare 18")
        KS("slam", 40, {"hdz_R": [(0, 0), (12, 30), (14, 30), (18, 0), (40, 0)], "hdy_R": [(0, 0), (12, -4), (18, 6), (40, 6)], "hpitch_R": [(0, 0), (12, 50), (18, 0)],
                        "lean": [(0, 0), (12, -10), (18, 12), (40, 0)], "hz": [(0, 0), (12, 3), (18, -2.5), (40, 0)], "head": [(0, 0), (12, 14), (18, -12), (40, 0)],
                        "tail_pitch": [(0, 0), (12, -10), (18, 40), (40, 0)], "curl": [(0, 10), (12, 50), (40, 10)]}, rel=18,
           notes="sag el + kuyruk elleri yere carpar kare 18 (el sonunda 6 m onde)")
    else:
        KS("swipe_r", 36, {"arm_fwd_R": [(0, 0), (10, -30), (16, 70), (24, 60), (36, 0)], "arm_out_R": [(0, 12), (10, 70), (16, 10), (36, 12)],
                           "elbow_R": [(0, 18), (10, 60), (16, 10), (36, 18)], "yaw": [(0, 0), (10, -10), (16, 16), (36, 0)], "twist": [(0, 0), (10, -14), (16, 20), (36, 0)],
                           "curl_R": [(0, 10), (16, 50), (36, 10)]}, rel=16, notes="sag el supurmesi, temas kare 16")
        KS("swipe_l", 36, {"arm_fwd_L": [(0, 0), (10, -30), (16, 70), (24, 60), (36, 0)], "arm_out_L": [(0, 12), (10, 70), (16, 10), (36, 12)],
                           "elbow_L": [(0, 18), (10, 60), (16, 10), (36, 18)], "yaw": [(0, 0), (10, 10), (16, -16), (36, 0)], "twist": [(0, 0), (10, 14), (16, -20), (36, 0)],
                           "curl_L": [(0, 10), (16, 50), (36, 10)]}, rel=16, notes="sol el supurmesi, temas kare 16")
        KS("slam", 44, {"arm_fwd": [(0, 0), (14, 150), (18, 150), (22, 40), (44, 0)], "elbow": [(0, 18), (14, 20), (22, 10), (44, 18)], "arm_out": [(0, 12), (14, 6), (44, 12)],
                        "lean": [(0, 0), (14, -12), (22, 30), (32, 26), (44, 0)], "hz": [(0, 0), (14, 2), (22, -9), (32, -8), (44, 0)],
                        "head": [(0, 0), (14, 16), (22, -10), (44, 0)], "curl": [(0, 10), (14, 60), (44, 10)], "tail_pitch": [(0, 0), (22, 30), (44, 0)]}, rel=22,
           notes="iki yumruk bas ustunden one-asagi iner, darbe kare 22 (onde ~20 m)")
    KS("tails", 36, {"tail_pitch": [(0, 0), (10, -16), (16, 60), (20, 64), (36, 0)], "tail_yaw": [(0, 0), (10, 20), (16, -20), (36, 0)],
                     "lean": [(0, 0), (16, 6), (36, 0)], "head": [(0, 0), (16, -8), (36, 0)]}, rel=16, notes="on kuyruk eli ustten one atilip yakalar, kare 16")
    KS("hit", 24, {"lean": [(0, 0), (4, -9 * lk), (12, -3 * lk), (24, 0)], "head": [(0, 0), (4, 16), (12, 4), (24, 0)], "hy": [(0, 0), (4, -1.5), (24, 0)],
                   "tail_pitch": [(0, 0), (4, -14), (24, 0)], "head_yaw": [(0, 0), (4, -14), (24, 0)]}, rel=2)
    KS("death", 90, {"hz": [(0, 0), (20, -4), (55, -14 if not tripod else -10), (90, -15 if not tripod else -11)], "lean": [(0, 0), (20, 10), (55, 34), (90, 40)],
                     "head": [(0, 0), (10, 20), (55, -20), (90, -26)], "roll": [(0, 0), (55, 6), (90, 8)], "curl": [(0, 10), (30, 50), (90, -5)],
                     "tail_pitch": [(0, 0), (40, -20), (90, -30)], "tail_wave": [(0, 2), (60, 0.4), (90, 0)], "arm_out": [(0, 12), (90, 40)]}, rel=60,
       notes="dizlerin uzerine coker ve one devrilir; son kare tutulur")
    KS("summon", 96, {"hz": [(0, -140), (56, -8), (66, 0), (96, 0)], "underground": [(0, 1), (62, 1), (63, 0), (96, 0)],
                      "fz_R": [(0, -140), (56, -8), (66, 0), (96, 0)], "fz_L": [(0, -140), (56, -8), (66, 0), (96, 0)],
                      **({"hdz_R": [(0, -140), (56, -8), (66, 0), (96, 0)]} if tripod else {}),
                      "head": [(0, -20), (60, 0), (70, 26), (96, 0)], "tail_spread": [(0, -10), (70, 26), (96, 0)], "tail_pitch": [(0, -30), (70, 16), (96, 0)]},
       rel=70, notes="yerin altindan (z -140) yukselir, kare 66'da ayaklar yerde; kukreme kare 70 (0-62 bilerek yer alti)")
    KS("bijudama", 120, {"head": [(0, 0), (16, 12), (60, 14), (70, -4), (90, -10), (96, 6), (120, 0)], "lean": [(0, 0), (16, -6 * lk), (60, -7 * lk), (90, 10 * lk), (96, -2 * lk), (120, 0)],
                         "tail_pitch": [(0, 0), (16, 40), (64, 42), (90, 20), (96, -10), (120, 0)], "tail_curl": [(0, 0), (16, 18), (64, 20), (90, 0)],
                         "tail_spread": [(0, 0), (16, 10), (90, 22), (120, 0)], "breathe": [(0, 0), (60, 5), (90, -3), (120, 0)],
                         "arm_out": [(0, 12), (16, 30), (90, 30), (120, 12)], "elbow": [(0, 18), (16, 60), (90, 60), (120, 18)]}, rel=92,
       notes="kuyruk elleri basin ustunde chakra toplar (0-60), top 'mouth' kemiginde; atis kare 92")
    KS("cast", 30, {"head": [(0, 0), (8, 10), (11, -10), (30, 0)], "lean": [(0, 0), (8, -5), (11, 8), (30, 0)], "tail_pitch": [(0, 0), (11, 18), (30, 0)]}, rel=11)


def contacts(F, body, rig):
    names = {g.index: g.name for g in body.vertex_groups}
    low = []
    for v in body.data.vertices:
        if not v.groups:
            continue
        b = names[max(v.groups, key=lambda e: e.weight).group]
        if b.startswith(("foot", "shin", "finger", "thumb", "hand", "forearm", "tail")):
            continue
        if v.co.z < 40:
            low.append((v.co.copy(), b))
    rnd = random.Random(3); rnd.shuffle(low)
    REST["low"] = low[:300] or [(V(0, 0, 20), "hips")]


def build_form(form):
    F = FORMS[form]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene; sc.render.fps = FPS
    for d in (TMPB, OUT_GLB, os.path.join(TMPB, "tex")):
        os.makedirs(d, exist_ok=True)
    J.TMP = TMPB
    hcol = bpy.data.collections.new("jf_high"); sc.collection.children.link(hcol)
    gcol = bpy.data.collections.new("jubi_" + form); sc.collection.children.link(gcol)
    bdef = rig_def(F)
    parts = build_high(F, bdef, hcol)
    body, bvh = make_mesh(parts, hcol, gcol, "Jubi_body", F["body_tris"], F["voxel"])
    geo = SG.bake_geo(body)
    tex = paint_skin(geo, F, "jubi_%s_body" % form, extra=face_paint(F))
    body.data.materials.clear(); body.data.materials.append(SG.mat_img("M_jf_body", tex))
    ttex = J.paint_tail()
    tails, owner = build_tails(F, gcol, ttex)
    eye, _ = eye_grid(F, body, gcol, F["eye_k"])
    horns, hspec = build_horns(F, gcol, bvh, bdef)
    arm = G.build_armature(bdef, gcol); arm.name = "Jubi_rig"; arm.data.name = "Jubi_rig"
    J.jaw_frac = lambda p: 0.0           # bu bicimlerin agzi boyali sirit: cene kemigi agirliksiz
    J.skin_body(body, arm, parts, bdef)
    skin_tails(tails, arm, owner)
    J.skin_rigid(eye, arm, "head")
    J.skin_rigid(horns, arm, hspec)
    for o in list(hcol.objects):
        bpy.data.objects.remove(o)
    bpy.data.collections.remove(hcol)
    rig = SG.Rig(arm, bdef)
    REST["foot"] = {s: rig.head["foot." + s].copy() for s in "RL"}
    REST["hand"] = {s: rig.head["hand." + s].copy() for s in "RL"}
    REST["fax"] = {}
    REST["elax"] = {}
    for s in "RL":
        for i in range(1, 5):
            REST["fax"][(i, s)] = rig.dir0["finger%d_1.%s" % (i, s)].cross(V(0, 0, 1)).normalized()
        REST["fax"][(0, s)] = rig.dir0["thumb_2." + s].cross(V(0, 0, 1)).normalized()
        ua, fa = rig.dir0["upper_arm." + s], rig.dir0["forearm." + s]
        ax = ua.cross(fa)
        REST["elax"][s] = ax.normalized() if ax.length > 1e-3 else V(1, 0, 0)
    M0 = rig.fk({}, {})
    REST["floor"] = {}
    for s in "RL":
        for i in range(1, 5):
            REST["floor"]["finger%d_2.%s" % (i, s)] = rig.tail_of(M0, "finger%d_2.%s" % (i, s)).z
        REST["floor"]["thumb_2." + s] = rig.tail_of(M0, "thumb_2." + s).z
        REST["floor"]["foot." + s] = rig.tail_of(M0, "foot." + s).z
    contacts(F, body, rig)
    rt = J.tail_radius
    J.tail_radius = lambda k: F["tail_r"][0] + (F["tail_r"][1] - F["tail_r"][0]) * k + 1.0
    J.FAN[:] = [fan_deg(F, i) for i in range(10)]
    actions(F, rig, arm, form)
    J.tail_radius = rt
    for pb in arm.pose.bones:
        pb.rotation_quaternion = Quaternion(); pb.location = V(0, 0, 0); pb.scale = V(1, 1, 1)
    glb = os.path.join(OUT_GLB, "jubi_%s.glb" % form)
    lc = bpy.context.view_layer.layer_collection.children[gcol.name]
    bpy.context.view_layer.active_layer_collection = lc
    bpy.ops.export_scene.gltf(filepath=glb, export_format="GLB", use_active_collection=True, export_apply=False, export_yup=True, export_animations=True,
                              export_skins=True, export_morph=True, export_def_bones=False, export_animation_mode='ACTIONS', export_force_sampling=True,
                              export_frame_step=1, export_image_format='AUTO')
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT_GLB, "jubi_%s.blend" % form))
    tris = {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in gcol.objects if o.type == 'MESH'}
    ht = max(v.co.z for v in body.data.vertices)
    sec = {"glb": "jubi_%s.glb" % form, "title": F["title"], "height_head_top_m": round(max(v.co.z for v in body.data.vertices if abs(v.co.x - F["head_c"][0]) < 12 and v.co.y > F["head_c"][1] - 12), 2),
           "head_top_bone_m": round(arm.data.bones["head_top"].head_local.z, 2), "horn_tip_m": round(max(v.co.z for v in horns.data.vertices), 2),
           "tail_top_m": round(max(v.co.z for v in tails.data.vertices), 2), "tris": tris, "total_tris": sum(tris.values()),
           "tails": 10, "tail_tip": "her kuyrugun ucunda insan eli (tail_X_12 kemigine bagli)",
           "planted_limbs": ["foot.R", "foot.L"] + (["hand.R"] if F["arm_r"]["planted"] else []),
           "notes": ("sol kol dirsekten asagisi yok (kanon): forearm.L kisa kutuk, hand.L / parmak.L kemikleri agirliksiz isaret" if F["stump_l"] else
                     "iki ayak ustunde dik; kollar serbest (FK)") + "; jaw kemigi agirliksiz (agiz boyali sirit)",
           "actions": ACT, "bones": [b[0] for b in bdef]}
    write_section(form, sec, {"note": "her kare [ayak bilegi / bilek z farki, ayak ucu / parmak ucu z farki] (m, dinlenmeye gore), body_min_z = govde alt yuzu en alt z",
                              "actions": LOG}, F)
    print("JF_OK", form, tris, sum(tris.values()), "head_top", sec["height_head_top_m"])


def write_section(form, sec, feet, F=None):
    ip = os.path.join(OUT_GLB, "jubi_info.json")
    info = json.load(open(ip, encoding="utf8")) if os.path.exists(ip) else {}
    info.setdefault("forms", {})
    info["forms"]["form1"] = {"glb": "jubi_form1.glb (= jubi.glb, ilk bicim, kanon Juubi_NXB: arka bacaksiz, iki kolla tasinir)",
                              "height_head_top_m": info.get("height_head_top_m"), "actions": "bkz. ust duzey 'actions'"}
    info["forms"][form] = sec
    with open(ip, "w", encoding="utf8") as fh:
        json.dump(info, fh, indent=1, ensure_ascii=False)
    with open(os.path.join(OUT_GLB, "jubi_%s_feet.json" % form), "w", encoding="utf8") as fh:
        json.dump(feet, fh)


# ====================================================================== SHINJU (agac bicimi)
TREE_H = 262.0
BUD_Z = 222.0
N_ROOT = 8
N_PETAL = 12


def root_ctrl(i):
    a = 2 * math.pi * i / N_ROOT + 0.3 * math.sin(i * 2.3)
    L = 120 + 35 * math.sin(i * 1.7) ** 2
    pts = []
    for k in range(9):
        u = k / 8
        r = 22 + L * u
        z = 46 * (1 - u) ** 2.2 + 5.0 * math.sin(u * math.pi * 2.5) * (1 - u) + 1.4
        aa = a + 0.25 * math.sin(u * 3 + i)
        pts.append(V(math.cos(aa) * r, math.sin(aa) * r, z))
    return pts


def tree_bdef():
    B = [("root", V(0, 0, 0), V(0, 4, 0), None), ("hips", V(0, 0, 0), V(0, 0, 14), "root"),
         ("spine_01", V(0, 0, 14), V(0, 0, 62), "hips"), ("spine_02", V(0, 0, 62), V(0, 0, 112), "spine_01"),
         ("chest", V(0, 0, 112), V(0, 0, 160), "spine_02"), ("neck_01", V(0, 0, 160), V(0, 0, 206), "chest"),
         ("head", V(0, 0, 206), V(0, 0, BUD_Z + 14), "neck_01"), ("jaw", V(0, 0, BUD_Z - 4), V(0, 3, BUD_Z - 4), "head"),
         ("mouth", V(0, 15, BUD_Z + 4), V(0, 19, BUD_Z + 4), "head"), ("head_top", V(0, 0, TREE_H + 8), V(0, 0, TREE_H + 10), "head"),
         ("belly", V(0, 0, 20), V(0, 4, 20), "hips")]
    for i in range(N_PETAL):
        a = 2 * math.pi * (i % 6) / 6 + (math.pi / 6 if i >= 6 else 0.0)
        z0 = BUD_Z - (24 if i >= 6 else 20)
        B.append(("petal_%d" % (i + 1), V(math.cos(a) * 9, math.sin(a) * 9, z0), V(math.cos(a) * 12, math.sin(a) * 12, z0 + 30), "head"))
    for i in range(N_ROOT):
        c = J.Curve(root_ctrl(i)); prev = "hips"
        for k in range(5):
            nm = "root_%s_%02d" % ("abcdefgh"[i], k + 1)
            B.append((nm, c.at(c.L * k / 5), c.at(c.L * (k + 1) / 5), prev)); prev = nm
    return B


TREE = dict(skin=(0.46, 0.38, 0.31), skin_d=(0.29, 0.23, 0.22), skin_l=(0.58, 0.50, 0.41), line=(0.15, 0.11, 0.10))


def build_shinju():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene; sc.render.fps = FPS
    for d in (TMPB, OUT_GLB, os.path.join(TMPB, "tex")):
        os.makedirs(d, exist_ok=True)
    J.TMP = TMPB
    hcol = bpy.data.collections.new("jf_high"); sc.collection.children.link(hcol)
    gcol = bpy.data.collections.new("jubi_shinju"); sc.collection.children.link(gcol)
    bdef = tree_bdef(); bone = {b[0]: b for b in bdef}
    parts = []
    trunk = ["hips", "spine_01", "spine_02", "chest", "neck_01", "head"]
    # govde: 4 burgulu lif + ic govde, tepede tomurcuk sapina incelir (Ten-Tails_tree: dumduz, burgulu)
    # kanon (Ten-Tails_tree): COK kalin burgulu govde (dipte ~75 m), 6 orgu lifi, tepeye dogru ~22 m'ye incelir; dipte payanda kokler
    NZ = 28
    def trunk_r(u):
        return 25.0 * (1 - u) ** 1.25 + 7.0 + 16.0 * max(0.0, 1 - u / 0.12) ** 2
    core = [V(0, 0, -2 + (BUD_Z - 14) * k / NZ) for k in range(NZ + 1)]
    parts.append((G.tube("tr_core", core, [(trunk_r(k / NZ),) * 2 for k in range(NZ + 1)], ref=V(1, 0, 0), ring=36, sub=2, col=hcol, cap0=0.5, cap1=0.6), trunk, 20.0))
    for s in range(6):
        pts = []; rr = []
        for k in range(NZ + 1):
            u = k / NZ; z = -2 + (BUD_Z - 12) * u
            a = s * math.pi / 3 + u * 2 * math.pi * 1.35
            R_ = trunk_r(u) * 0.92
            pts.append(V(math.cos(a) * R_, math.sin(a) * R_, z)); w = trunk_r(u) * 0.42
            rr.append((w, w * 0.8))
        parts.append((G.tube("tr_strand%d" % s, pts, rr, ref=V(0, 0, 1), ring=20, sub=2, col=hcol, cap0=0.5, cap1=0.5), trunk, 20.0))
    for i in range(N_ROOT):
        pts = root_ctrl(i)
        rr = [((24 - 21 * (k / 8) ** 0.8), (13 - 11.5 * (k / 8) ** 0.8)) for k in range(9)]
        parts.append((G.tube("tr_root%d" % i, pts, rr, ref=V(0, 0, 1), ring=18, sub=3, col=hcol, cap0=0.5, cap1=0.6),
                      ["hips"] + ["root_%s_%02d" % ("abcdefgh"[i], k + 1) for k in range(5)], 8.0))
    body, bvh = make_mesh(parts, hcol, gcol, "Jubi_body", 52000, 0.8)
    geo = SG.bake_geo(body)

    def bark(P, N, col):
        import numpy as np
        g = SG.vnoise(P * np.array([1.0, 1.0, 0.07]), 0.25, 41)
        lines = np.abs(g - 0.5) < 0.03
        return np.where(lines[:, None], np.array(TREE["line"]), col)
    tex = paint_skin(geo, TREE, "jubi_shinju_bark", extra=bark)
    body.data.materials.clear(); body.data.materials.append(SG.mat_img("M_jf_bark", tex))
    # tomurcuk: 6 yaprak (koyu mor, acik damarli) + ic cekirdek + goz (yapraklar acilinca gorunur)
    import numpy as np
    T_ = 256
    x, y = np.meshgrid((np.arange(T_) + 0.5) / T_, (np.arange(T_) + 0.5) / T_)
    colp = np.ones((T_, T_, 3)) * np.array((0.20, 0.08, 0.26))
    colp = np.where((np.abs(np.mod(x * 12, 1.0) - 0.5) < 0.06)[..., None], np.array((0.46, 0.26, 0.56)), colp)   # boyuna acik damar
    colp = np.where((np.abs(x - 0.5) > 0.40)[..., None], colp * 0.55, colp)          # yaprak kenari koyu (tube u = cevre)
    img = np.ones((T_, T_, 4), dtype=np.float32); img[..., :3] = colp
    SG.save_png(os.path.join(TMPB, "tex", "jubi_shinju_petal.png"), img)
    m_pet = SG.mat_img("M_jf_petal", os.path.join(TMPB, "tex", "jubi_shinju_petal.png"))
    bm = bmesh.new()
    pspec = []
    # kanon (Tree v2 karti): koyu mor-siyah, sivri yaprakli tomurcuk; 12 yaprak iki halka (ic halka uzun, dis halka kisa ve disa kivrik)
    for i in range(N_PETAL):
        outer = i >= 6
        a = 2 * math.pi * (i % 6) / 6 + (math.pi / 6 if outer else 0.0)
        rad = V(math.cos(a), math.sin(a), 0)
        z0 = BUD_Z - (24 if outer else 20)
        if outer:      # dis halka: disa acilip asagi sarkan genis yapraklar (Tree v2 karti)
            pts = [rad * 9 + V(0, 0, z0), rad * 24 + V(0, 0, z0 + 12), rad * 38 + V(0, 0, z0 + 6), rad * 46 + V(0, 0, z0 - 14)]
            w = 10.0
        else:          # ic halka: yukari kapanan sivri tomurcuk
            pts = [rad * 8 + V(0, 0, z0), rad * 17 + V(0, 0, z0 + 20), rad * 13 + V(0, 0, z0 + 42), rad * 3 + V(0, 0, z0 + 62)]
            w = 11.5
        o = G.tube("pet%d" % i, pts, [(w * 0.7, 2.2), (w, 2.6), (w * 0.7, 2.0), (0.3, 0.25)], ref=V(-rad.y, rad.x, 0), ring=12, sub=4, col=hcol, cap0=0.5, cap1=None)
        n0 = len(bm.verts); bm.from_mesh(o.data); pspec.append((n0, len(bm.verts), "petal_%d" % (i + 1)))
        bpy.data.objects.remove(o)
    e = G.ellipsoid("budcore", V(0, 0, BUD_Z + 4), (10.5, 10.5, 22), col=gcol, seg=32)
    # goz: cekirdegin onunde (yerel +Y); yapraklar kapaliyken ortulu, bud_open ile gorunur (kanon)
    eye, _ = eye_grid({"eye": (0.0, BUD_Z + 4)}, e, gcol, 3.0)
    n0 = len(bm.verts); bm.from_mesh(e.data); pspec.append((n0, len(bm.verts), "head")); bpy.data.objects.remove(e)
    pet = G.obj_from_bm("Jubi_petals", bm, [m_pet], gcol)
    for p in pet.data.polygons:
        p.use_smooth = True
    # govdede kanon kizil meyveler (Tree v1 karti) + rafflesia cicekleri (koyu bordo, acik benekli); malzeme basina tek parca
    def zbone(z):
        for b, zt in (("hips", 14), ("spine_01", 62), ("spine_02", 112), ("chest", 160), ("neck_01", 206)):
            if z < zt:
                return b
        return "head"

    def surf_pt(a, z):
        d = V(math.cos(a), math.sin(a), 0)
        h = bvh.ray_cast(V(0, 0, z) + d * 200, -d, 400)
        return (h[0], h[1].normalized()) if h[0] is not None else (V(0, 0, z) + d * 20, d)
    T2 = 256
    xx, yy = np.meshgrid((np.arange(T2) + 0.5) / T2, (np.arange(T2) + 0.5) / T2)
    nzz = np.sin(xx * 37.0) * np.sin(yy * 23.0) + np.sin(xx * 11 + yy * 17) * 0.6
    fr = np.ones((T2, T2, 4), dtype=np.float32)
    fr[..., :3] = np.where((nzz > 0.55)[..., None], np.array((0.55, 0.04, 0.12)), np.array((0.82, 0.12, 0.22)))
    fr[..., :3] = np.where((yy > 0.78)[..., None] & (nzz < -0.6)[..., None], np.array((0.98, 0.55, 0.60)), fr[..., :3])
    SG.save_png(os.path.join(TMPB, "tex", "jubi_shinju_fruit.png"), fr)
    fl = np.ones((T2, T2, 4), dtype=np.float32)
    spots = (np.hypot(np.mod(xx * 9, 1) - 0.5, np.mod(yy * 9 + np.floor(xx * 9) * 0.5, 1) - 0.5) < 0.16)
    fl[..., :3] = np.where(spots[..., None], np.array((0.86, 0.76, 0.66)), np.array((0.38, 0.09, 0.10)))
    SG.save_png(os.path.join(TMPB, "tex", "jubi_shinju_flower.png"), fl)
    bmf = bmesh.new(); fspec = []
    rnd = random.Random(77)
    for k in range(5):
        a = 2 * math.pi * k / 5 * 2.0 + 0.4; z = 95 + 22 * k
        p0, n0 = surf_pt(a, z)
        r = rnd.uniform(13, 17)
        e = G.ellipsoid("fruit%d" % k, p0 + n0 * (r * 0.85) - V(0, 0, r * 0.4), (r, r, r * 0.95), col=hcol, seg=28)
        i0 = len(bmf.verts); bmf.from_mesh(e.data); fspec.append((i0, len(bmf.verts), zbone(z))); bpy.data.objects.remove(e)
    fruit = G.obj_from_bm("Jubi_fruit", bmf, [SG.mat_img("M_jf_fruit", os.path.join(TMPB, "tex", "jubi_shinju_fruit.png"), rough=0.5)], gcol)
    bmr = bmesh.new(); rspec = []
    for k in range(8):
        a = 2 * math.pi * k / 8 * 1.37 + 1.1; z = 34 + 19 * k
        p0, n0 = surf_pt(a, z)
        t1 = n0.cross(V(0, 0, 1)).normalized(); t2 = n0.cross(t1).normalized()
        sz = rnd.uniform(9.0, 12.5)
        i0 = len(bmr.verts)
        for j in range(5):
            b_ = 2 * math.pi * j / 5
            dd = t1 * math.cos(b_) + t2 * math.sin(b_)
            q = n0.to_track_quat('Z', 'Y')
            rot = dd.to_track_quat('X', 'Z')
            e = G.ellipsoid("rp", p0 + n0 * 0.8 + dd * sz * 0.9, (sz, sz * 0.62, 1.2), col=hcol, seg=16)
            for v in e.data.vertices:
                lc = v.co - (p0 + n0 * 0.8 + dd * sz * 0.9)
                # yerel eksenler: x = dd (disa), y = yanal, z = n0 (yuzey normali)
                lat = n0.cross(dd).normalized()
                v.co = (p0 + n0 * 0.8 + dd * sz * 0.9) + dd * lc.x + lat * lc.y + n0 * lc.z
            bmr.from_mesh(e.data); bpy.data.objects.remove(e)
        e = G.ellipsoid("rc", p0 + n0 * 1.6, (sz * 0.55, sz * 0.55, 2.0), col=hcol, seg=16)
        for v in e.data.vertices:
            lc = v.co - (p0 + n0 * 1.6)
            v.co = (p0 + n0 * 1.6) + t1 * lc.x + t2 * lc.y + n0 * lc.z
        bmr.from_mesh(e.data); bpy.data.objects.remove(e)
        rspec.append((i0, len(bmr.verts), zbone(z)))
    flower = G.obj_from_bm("Jubi_flowers", bmr, [SG.mat_img("M_jf_flower", os.path.join(TMPB, "tex", "jubi_shinju_flower.png"))], gcol)
    for o_ in (fruit, flower):
        for p in o_.data.polygons:
            p.use_smooth = True
    arm = G.build_armature(bdef, gcol); arm.name = "Jubi_rig"; arm.data.name = "Jubi_rig"
    J.jaw_frac = lambda p: 0.0
    J.skin_body(body, arm, parts, bdef)
    J.skin_rigid(pet, arm, pspec)
    J.skin_rigid(fruit, arm, fspec)
    J.skin_rigid(flower, arm, rspec)
    J.skin_rigid(eye, arm, "head")
    for o in list(hcol.objects):
        bpy.data.objects.remove(o)
    rig = SG.Rig(arm, bdef)
    ACT.clear(); LOG.clear()
    curve, ss = J.curve, J.ss
    roots = ["root_%s_%02d" % ("abcdefgh"[i], k + 1) for i in range(N_ROOT) for k in range(5)]
    low = [(v.co.copy(), None) for v in body.data.vertices if v.co.z < 2.0]
    names = {g.index: g.name for g in body.vertex_groups}
    lowb = []
    for v in body.data.vertices:
        if v.co.z < 3.0 and v.groups:
            lowb.append((v.co.copy(), names[max(v.groups, key=lambda e: e.weight).group]))
    random.Random(2).shuffle(lowb); lowb = lowb[:300]

    def run(name, n, fn, loop=False, rel=None, notes=""):
        act = G.new_action(arm, name, n - 1 if loop else n)
        bz = 1e9; lg = []
        for f in (range(n) if loop else range(n + 1)):
            R, Tr, S = fn(f)
            rig.key(R, Tr, f, S)
            M = rig.fk(R, Tr)
            z = min((M[b] @ rig.rest[b].inverted() @ p).z for p, b in lowb)
            lg.append(round(z, 3))
            if name != "summon":
                bz = min(bz, z)
        G.finish_action(arm, act, loop)
        d = {"frames": n, "sec": round(n / FPS, 3), "loop": loop, "ground": {"root_min_z_m": round(bz, 3) if bz < 1e8 else None}}
        if rel is not None:
            d["release_frame"] = rel; d["release_k"] = round(rel / n, 3)
        if notes:
            d["notes"] = notes
        ACT[name] = d; LOG[name] = {"root_min_z": lg}

    def pose(sway=0.0, sway2=0.0, open_=0.0, rootlift=None, scale=1.0, twist=0.0, droop=0.0, petal_breathe=0.0):
        R, Tr, S = {}, {}, {}
        for k, b in enumerate(["spine_01", "spine_02", "chest", "neck_01", "head"]):
            R[b] = qx(sway * (0.4 + 0.2 * k) + droop * 0.5 * k) @ qy(sway2 * (0.4 + 0.2 * k)) @ qz(twist / 5)
        for i in range(N_PETAL):
            a = 2 * math.pi * (i % 6) / 6 + (math.pi / 6 if i >= 6 else 0.0)
            ax = V(-math.sin(a), math.cos(a), 0)
            R["petal_%d" % (i + 1)] = Quaternion(ax, math.radians(-(open_ * (70 if i < 6 else 45) + petal_breathe)))
        if rootlift:
            for nm, ang in rootlift.items():
                i = "abcdefgh".index(nm)
                d0 = rig.dir0["root_%s_01" % nm]
                ax = d0.cross(V(0, 0, 1)).normalized()
                for k in range(5):
                    R["root_%s_%02d" % (nm, k + 1)] = Quaternion(ax, math.radians(ang[k]))
        if scale != 1.0:
            S["hips"] = V(scale, scale, scale)
        return R, Tr, S
    n = 120
    run("idle", n, lambda f: pose(sway=0.5 * math.sin(2 * math.pi * f / n), sway2=0.4 * math.sin(2 * math.pi * f / n + 1.2),
                                  petal_breathe=3 * math.sin(2 * math.pi * f / n * 2)), loop=True, notes="govde hafif salinir, tomurcuk nefes alir; kokler sabit")

    def summon(f):
        k = ss(min(1.0, f / 90)); return pose(scale=0.04 + 0.96 * k, twist=-180 * (1 - k), petal_breathe=-6 * (1 - k))
    run("summon", 120, summon, rel=90, notes="agac yerden burgulanarak buyur (olcek 0.04 -> 1, govde 180 derece cozulur), kare 90 tam boy")

    def rattack(f):
        lift = curve([(0, 0), (16, 1), (20, 1.05), (24, 0), (44, 0), (60, 0)], f)
        whip = curve([(0, 0), (16, 0), (22, 1), (30, 0.6), (44, 0.6), (60, 0)], f)
        rl = {}
        for nm in "ab":
            rl[nm] = [8 * lift, 22 * lift - 10 * whip, 26 * lift - 14 * whip, 22 * lift - 10 * whip, 14 * lift]
            rl[nm] = [max(0.0, a) for a in rl[nm]]
        return pose(rootlift=rl, sway=-1.2 * lift + 0.8 * whip)
    run("root_attack", 60, rattack, rel=22, notes="on iki kok (a, b) yerden kalkar (0-16) ve hedefe kamci gibi iner, darbe kare 22; asla yerin altina inmez")
    run("bud_open", 60, lambda f: pose(open_=curve([(0, 0), (24, 1), (60, 1)], f), sway=-1.0 * curve([(0, 0), (24, 1), (60, 1)], f)), rel=24,
        notes="tomurcuk yapraklari acilir, goz gorunur kare 24 ('mouth' kemigi = goz onu: bijudama / Mugen Tsukuyomi cikisi)")
    run("hit", 24, lambda f: pose(sway=-3 * curve([(0, 0), (4, 1), (24, 0)], f), petal_breathe=-8 * curve([(0, 0), (4, 1), (24, 0)], f)), rel=2)
    run("death", 90, lambda f: pose(droop=6 * ss(f / 70), scale=1 - 0.12 * ss(f / 90), petal_breathe=-10 * ss(f / 60)), rel=60, notes="solar: tepe egilir, yapraklar kapanir")
    for pb in arm.pose.bones:
        pb.rotation_quaternion = Quaternion(); pb.location = V(0, 0, 0); pb.scale = V(1, 1, 1)
    glb = os.path.join(OUT_GLB, "jubi_shinju.glb")
    lc = bpy.context.view_layer.layer_collection.children[gcol.name]
    bpy.context.view_layer.active_layer_collection = lc
    bpy.ops.export_scene.gltf(filepath=glb, export_format="GLB", use_active_collection=True, export_apply=False, export_yup=True, export_animations=True,
                              export_skins=True, export_morph=True, export_def_bones=False, export_animation_mode='ACTIONS', export_force_sampling=True,
                              export_frame_step=1, export_image_format='AUTO')
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT_GLB, "jubi_shinju.blend"))
    tris = {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in gcol.objects if o.type == 'MESH'}
    sec = {"glb": "jubi_shinju.glb", "title": "Jubi agac bicimi (Shinju): kokleri yere yayilmis sabit agac, tepede mor tomurcuk icinde goz",
           "height_head_top_m": round(max(v.co.z for v in pet.data.vertices), 2), "trunk_top_m": round(max(v.co.z for v in body.data.vertices), 2),
           "root_spread_radius_m": round(max(math.hypot(v.co.x, v.co.y) for v in body.data.vertices), 2), "tris": tris, "total_tris": sum(tris.values()),
           "static": "kok kemigi oynamaz, agac yerinde kokludur; yurume / donus yok",
           "contract": "root, hips (govde dibi), spine_01, spine_02, chest, neck_01 (govde), head (tomurcuk), jaw (agirliksiz isaret), mouth (goz onu, efekt cikisi), "
                       "head_top, belly (isaret); ek: petal_1..6, root_a..h_01..05. Kol / bacak / kuyruk yok (agac bicimi).",
           "actions": ACT, "bones": [b[0] for b in bdef]}
    write_section("shinju", sec, {"note": "root_min_z = yere degen kok ornekleri en alt z (m, yer 0)", "actions": LOG})
    print("JF_OK shinju", tris, sum(tris.values()))


# ====================================================================== render + sayfalar
def render(form):
    bpy.ops.wm.open_mainfile(filepath=os.path.join(OUT_GLB, "jubi_%s.blend" % form))
    sys.argv = [sys.argv[0]]
    arm = bpy.data.objects["Jubi_rig"]
    if arm.animation_data:
        for t in arm.animation_data.nla_tracks:
            t.mute = True
    J.toonify()
    sc, co = G.render_setup()
    SG.matte_ground()
    g = bpy.data.objects.get("_ground")
    if g:
        g.scale = (30, 30, 1)
    sc.render.resolution_x, sc.render.resolution_y = 960, 720
    sc.eevee.taa_render_samples = 8
    sc.camera.data.clip_end = 5000
    out = os.path.join(TMPB, "render"); os.makedirs(out, exist_ok=True)
    P = lambda n: os.path.join(out, "%s_%s.png" % (form, n))
    H = 130.0 if form == "form3" else (110.0 if form == "form2" else 280.0)
    tz = H * 0.45
    from bpy_extras.object_utils import world_to_camera_view
    labels = {}
    J.set_action(arm, "idle", 0)

    def lab(view):
        if form == "shinju":
            return
        bpy.context.view_layer.update()
        labels[view] = {t: (lambda q: [round(q.x, 4), round(1 - q.y, 4)])(world_to_camera_view(sc, sc.camera, arm.matrix_world @ arm.pose.bones["tail_%s_10" % t].tail)) for t in TAILS}
    d = H * 2.7
    G.shoot(sc, co, P("front"), (0, d, tz), (0, 0, tz), 35); lab("front")
    G.shoot(sc, co, P("side"), (d, 0, tz), (0, 0, tz), 35)
    G.shoot(sc, co, P("back"), (0.1 * d, -d, tz * 1.3), (0, 0, tz), 35); lab("back")
    G.shoot(sc, co, P("q34"), (-0.7 * d, 0.75 * d, tz * 1.4), (0, 0, tz), 35); lab("q34")
    G.shoot(sc, co, P("q34_back"), (0.7 * d, -0.7 * d, tz * 1.6), (0, 0, tz), 35); lab("q34_back")
    G.shoot(sc, co, P("top"), (0, 0.15 * d, d * 1.2), (0, 0, 0), 35); lab("top")
    hb = arm.matrix_world @ arm.pose.bones["head"].tail
    G.shoot(sc, co, P("head"), tuple(hb + V(-20, 60, 6)), tuple(hb + V(0, 0, -4)), 50)
    with open(os.path.join(out, "%s_labels.json" % form), "w") as fh:
        json.dump(labels, fh)
    acts = {"form2": ["walk", "roar", "swipe_r", "slam", "summon", "death"], "form3": ["walk", "roar", "swipe_r", "slam", "summon", "death"],
            "shinju": ["summon", "root_attack", "bud_open", "death"]}[form]
    for nm in acts:
        n = int(bpy.data.actions[nm].frame_range[1])
        for f in sorted(set([0, n // 4, n // 2, 3 * n // 4, n])):
            J.set_action(arm, nm, f)
            G.shoot(sc, co, P("a_%s_%03d" % (nm, f)), (-0.75 * d, 0.8 * d, tz * 1.2), (0, 0, tz), 35)
    if form == "shinju":
        J.set_action(arm, "idle", 0)
        G.shoot(sc, co, P("far"), (-1500, 1700, 160), (0, 0, 120), 35)
        J.set_action(arm, "bud_open", 40)
        hb = arm.matrix_world @ arm.pose.bones["head"].head
        G.shoot(sc, co, P("bud_open_close"), tuple(hb + V(-25, 70, 20)), tuple(hb + V(0, 0, 14)), 50)
    print("JF_RENDER_OK", form)


def compose():
    from PIL import Image, ImageDraw
    os.makedirs(SHOTS, exist_ok=True)
    out = os.path.join(TMPB, "render")

    def fit(p, w, h):
        im = Image.open(p).convert("RGB"); im.thumbnail((w, h))
        bg = Image.new("RGB", (w, h), (30, 30, 30)); bg.paste(im, ((w - im.width) // 2, (h - im.height) // 2))
        return bg
    REF = {"form2": FORMS["form2"]["refs"] if HAVE_BPY else ["Ten-Tails__Juubi_Revolution.png", "form2_giant.png", "form1_transformation.png"],
           "form3": ["Ten-Tails__Juubi_NXB_3rd_form.png", "form3_massive_v1.png", "form3_massive_v2.png"],
           "shinju": ["Ten-Tails__Ten-Tails_tree.png", "shinju_tree_v1.png", "shinju_tree_v2_bud.png"]}
    for form, refs in REF.items():
        if not os.path.exists(os.path.join(out, "%s_front.png" % form)):
            continue
        W, Hh = 600, 450
        views = (["front", "q34", "far", "side", "head", "bud_open_close"] if form == "shinju" else ["front", "q34", "side", "back", "head", "top"])
        sh = Image.new("RGB", (W * 3, (Hh + 24) * 3), (16, 16, 16)); d = ImageDraw.Draw(sh)
        for i, r in enumerate(refs):
            p = os.path.join(FREFS, r)
            if os.path.exists(p):
                sh.paste(fit(p, W, Hh), (i * W, 24)); d.text((i * W + 4, 4), "KAYNAK: " + r, fill=(255, 255, 0))
        for i, v in enumerate(views):
            x = (i % 3) * W; y = (1 + i // 3) * (Hh + 24)
            p = os.path.join(out, "%s_%s.png" % (form, v))
            if os.path.exists(p):
                sh.paste(fit(p, W, Hh), (x, y + 24))
            d.text((x + 4, y + 4), "MODEL %s: %s" % (form, v), fill=(255, 255, 255))
        sh.save(os.path.join(SHOTS, "jubi_%s_kaynak_model.png" % form)); print("SHEET", form)
        lp = os.path.join(out, "%s_labels.json" % form)
        if os.path.exists(lp):
            labels = json.load(open(lp))
            vs = [v for v in ("back", "top", "q34", "q34_back") if v in labels]
            W2, H2 = 900, 675
            sh = Image.new("RGB", (W2 * 2, (H2 + 30) * 2), (16, 16, 16)); d = ImageDraw.Draw(sh)
            for i, v in enumerate(vs):
                im = Image.open(os.path.join(out, "%s_%s.png" % (form, v))).convert("RGB").resize((W2, H2)); dd = ImageDraw.Draw(im)
                for k, t in enumerate(TAILS):
                    u, w_ = labels[v][t]; cx, cy = u * W2, w_ * H2
                    dd.ellipse((cx - 15, cy - 15, cx + 15, cy + 15), fill=(255, 220, 0), outline=(0, 0, 0), width=2)
                    dd.text((cx - (7 if k == 9 else 4), cy - 7), str(k + 1), fill=(0, 0, 0))
                x0 = (i % 2) * W2; y0 = (i // 2) * (H2 + 30)
                sh.paste(im, (x0, y0 + 30)); d.text((x0 + 6, y0 + 8), "%s %s: 10 KUYRUK (uclarinda el) - sari numara her kuyrugun 10. eklemi" % (form, v), fill=(255, 255, 255))
            sh.save(os.path.join(SHOTS, "jubi_%s_kuyruk_sayisi.png" % form)); print("SHEET count", form)
        fr = sorted(f for f in os.listdir(out) if f.startswith(form + "_a_"))
        if fr:
            cols = 5; rows = (len(fr) + cols - 1) // cols; W3, H3 = 384, 288
            sh = Image.new("RGB", (W3 * cols, (H3 + 20) * rows), (16, 16, 16)); d = ImageDraw.Draw(sh)
            for i, f in enumerate(fr):
                x = (i % cols) * W3; y = (i // cols) * (H3 + 20)
                sh.paste(fit(os.path.join(out, f), W3, H3), (x, y + 20)); d.text((x + 4, y + 4), f[len(form) + 3:-4], fill=(255, 255, 255))
            sh.save(os.path.join(SHOTS, "jubi_%s_aksiyonlar.png" % form)); print("SHEET acts", form)


if __name__ == "__main__":
    if not HAVE_BPY:
        compose()
    else:
        argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["build", "form2"]
        if argv[0] == "build":
            build_shinju() if argv[1] == "shinju" else build_form(argv[1])
        elif argv[0] == "render":
            render(argv[1])
