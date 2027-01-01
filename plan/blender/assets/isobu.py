"""Isobu (Sanbi, Uc Kuyruk) - kaynaktan, sifirdan Blender modeli + iskelet + aksiyonlar. Sablon: shukaku.py (yardimcilar oradan).

Kaynaklar refs/bijuu/isobu/ (Narutopedia: Isobu, Rin_and_Isobu, Isobu's_Tailed_Beast_Ball, Isobu_captured_by_Akatsuki, Young_Isobu,
Biju_Conference, Seishin_Sekai, Biju_full_transformation, Biju_released) + vid/ (Storm Revolution Isobu hareket seti kareleri).
Ortak tasarim (kaynak kirpimlari refs/bijuu/isobu/crops):
- alcak, genis, dort ayakli dev kaplumbaga; govdeyi tamamen ortan kubbe kabuk (kaba tasli, yuvarlak cukur izleri, kenarda
  ve sirtta sivri mercan dikenleri), kabugun on agzi kemer gibi basin ustunden gecer
- kemerin altinda basin arkasinda KIRMIZI, isinsal pileli yelpaze deri (boyun yakasi) yere kadar iner
- bas kucuk, kabuk agzinin ortasinda: yuzu cevreleyen yildiz gibi yassi kemik dikenleri (tac), alindan burna inen kemik kopru,
  TEK acik goz (canavarin solu, -X): kirmizi, sari halkali siyah bebek; sag goz kemik plakayla ortulu (kapali yarik);
  genis kaplumbaga agzi, zikzak disler
- kalin, yana acik on bacaklar (kollar), omuzda dikenli yuvarlak kabarti, 4 kalin tirnak; ARKA BACAK YOK (v6, kanon:
  Isobu_captured_by_Akatsuki / Biju_full_transformation): kabugun arkasi yere iner ve surunur, kuyruklar arkadan cikar
- uc karides kuyrugu: govdeden uzun, yassi, boguMlu plakalar, kenarlarinda diken, alti ve eklemleri kirmizi; yerde uzanir
- renk: acik mor-gri tas (anime), kirmizi yaka; boyali 2-3 ton + kir (Storm toon)
Calistir:  blender -b --python plan/blender/assets/isobu.py -- build      (model + aksiyon + glb + .blend)
           blender -b --python plan/blender/assets/isobu.py -- render [views|anims]
           python plan/blender/assets/isobu.py compose                    (kaynak | model sayfalari, PIL)
Eksenler: Blender Z yukari, on +Y, sag +X -> glTF/Godot +Y yukari, on -Z. 1 birim = 1 m.
"""
import math, os, sys, random, json

ROOT_DIR = r"D:\Naruto 3D Game"
TMP = os.path.join(ROOT_DIR, "_tmp", "isobu")
OUT_GLB = os.path.join(ROOT_DIR, "_tmp", "assets", "glb", "isobu")
SHOTS = os.path.join(ROOT_DIR, "Ekran görüntüleri", "2026-12-17", "isobu")
REFS = os.path.join(ROOT_DIR, "refs", "bijuu", "isobu")
REN = os.path.join(TMP, "render")
BLEND = os.path.join(OUT_GLB, "isobu.blend")
GLB = os.path.join(OUT_GLB, "isobu.glb")
TEX = 2048
FPS = 30
N_TAIL = 10
VER = os.environ.get("ISO_VER", "v1")

# renkler (sRGB) - Biju_Conference / Seishin_Sekai / Isobu.png goz damlasi
C_BASE = (0.66, 0.65, 0.72)
C_LIGHT = (0.76, 0.75, 0.81)
C_SHADE = (0.50, 0.49, 0.57)
C_LINE = (0.27, 0.26, 0.33)
C_DIRT = (0.55, 0.52, 0.50)
C_RED = (0.70, 0.24, 0.27)
C_RED_D = (0.42, 0.11, 0.15)
C_RED_L = (0.80, 0.36, 0.38)
C_MOUTH = (0.22, 0.07, 0.09)
C_TEETH = (0.88, 0.86, 0.84)

# v4: govde yerden kalkik (LIFT), yuksek kubbe, uzun kalin bacaklar; bas HS kat buyuk (HX donusumu)
LIFT = 8.0
# kabuk (dome) olculeri
DOME_C = (0.0, -6.0, 9.0 + LIFT)
DOME_R = (26.0, 33.0, 33.0)
DOME_CUT_Z = 10.0 + LIFT
HOOD = 0.5                       # kubbe on-ust kismi one egilir (kemer basin ustune taşar)
OPEN_C = (0.0, 30.0, 9.0 + LIFT)  # on agiz (kemer) kesici: xz elips (yari x OPEN_R[0], ust z OPEN_R[2]), y'de OPEN_BACK'ten one uzanan silindir
OPEN_R = (18.5, 16.0, 26.0)
OPEN_BACK = 13.0
NECK_Z = 12.5 + LIFT             # boyun / yaka ekseni yuksekligi
# bas: asagidaki olculer v3 bas koordinatlarinda; HX() ile yeni yere / boya tasinir
HS = 1.3
HP_OLD = (0.0, 29.0, 14.0)
HP_NEW = (0.0, 30.0, 22.0)
# bas (v3 koordinat)
HEAD_C = (0.0, 33.0, 14.8)
HEAD_R = (6.0, 7.2, 5.3)
SNOUT_C = (0.0, 38.6, 13.2)
SNOUT_R = (3.7, 3.6, 2.9)
FACE_C = (0.0, 38.5, 15.6)       # tac dikenlerinin merkezi
EYE_X = 2.9
EYE_Z = 16.6
EYE_W = 1.5
EYE_H = 0.9
EYE_SIDE = -1                    # acik goz canavarin solunda (-X) (Rin_and_Isobu, Isobu.png)
MOUTH_Z = 11.9
MOUTH_HALF = 4.4
CAV_C = (0.0, 36.0, 11.9)
CAV_R = (3.3, 3.6, 0.85)

TAIL_PTS = {"a": [(5.0, -29.0, 13.0), (9.5, -39.0, 7.0), (14.0, -49.0, 3.2), (18.5, -60.0, 2.4), (22.5, -71.0, 2.3), (25.5, -81.0, 2.5), (27.5, -90.0, 3.2)],
            "b": [(0.0, -30.0, 13.0), (0.0, -41.0, 7.0), (0.0, -52.0, 3.2), (0.0, -64.0, 2.4), (0.0, -76.0, 2.3), (0.0, -87.0, 2.5), (0.0, -96.0, 3.2)],
            "c": [(-5.0, -29.0, 13.0), (-9.5, -39.0, 7.0), (-14.0, -49.0, 3.2), (-18.5, -60.0, 2.4), (-22.5, -71.0, 2.3), (-25.5, -81.0, 2.5), (-27.5, -90.0, 3.2)]}
TAILS = ("a", "b", "c")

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


def HX(p):
    """v3 bas koordinati -> v4 (buyutulmus, yukseltilmis bas)"""
    return V(HP_NEW[0] + HS * (p[0] - HP_OLD[0]), HP_NEW[1] + HS * (p[1] - HP_OLD[1]), HP_NEW[2] + HS * (p[2] - HP_OLD[2]))


def HXi(p):
    return V(HP_OLD[0] + (p[0] - HP_NEW[0]) / HS, HP_OLD[1] + (p[1] - HP_NEW[1]) / HS, HP_OLD[2] + (p[2] - HP_NEW[2]) / HS)


def hood(v):
    """kubbe on-ust kaymasi (elipsoid koselerine uygulanir)"""
    fy = min(1.0, max(0.0, (v.y - DOME_C[1]) / DOME_R[1]))
    return V(v.x, v.y + HOOD * max(0.0, v.z - DOME_C[2]) * fy, v.z)


_DOME = {}

# v6: arka bacak yok -> kabuk eteginin alt kenari onde DOME_CUT_Z, arkaya dogru egilerek inip kuyruk tabaninin altinda yere
# degiyor (Isobu_captured_by_Akatsuki / c_full_side: kabugun arkasi yerde, kuyruklar arkadan cikiyor)
SKIRT_Y0 = 16.0          # bu y'den one etek duz (DOME_CUT_Z)
SKIRT_YR = -36.0         # arka uc
SKIRT_ZR = 2.3           # arka ucta kesik yuksekligi (kenar bandi 2.6 m kalin: alti ~0.1 m)
SKIRT_P = 1.15          # v6b: alt govde omuzlardan arkaya yere inen egim (kullanici: alt govde yere yakin)


def cut_z(y):
    if y >= SKIRT_Y0:
        return DOME_CUT_Z
    k = min(1.0, (SKIRT_Y0 - y) / (SKIRT_Y0 - SKIRT_YR))
    return DOME_CUT_Z - (DOME_CUT_Z - SKIRT_ZR) * k ** SKIRT_P


def dome_rim_pt(ph, inset=0.4):
    """kubbe yuzeyinde, aci ph (x=cos, y=sin) yonunde, kesik yuksekliginde (z = cut_z(y)) nokta"""
    f = 1.0
    for _ in range(12):
        y = DOME_C[1] + (DOME_R[1] - inset) * f * math.sin(ph)
        z = cut_z(y)
        dz = (z - DOME_C[2]) / DOME_R[2]
        f = math.sqrt(max(0.05, 1.0 - dz * dz)) if dz < 0 else 1.0
    x = (DOME_R[0] - inset) * f * math.cos(ph)
    y = DOME_C[1] + (DOME_R[1] - inset) * f * math.sin(ph)
    return V(x, y, cut_z(y))


def dome_y(x, z):
    h = _DOME["bvh"].ray_cast(V(x, 200, z), V(0, -1, 0), 400)
    return h[0].y if h[0] is not None else DOME_C[1]


def dome_z(x, y):
    h = _DOME["bvh"].ray_cast(V(x, y, 200), V(0, 0, -1), 400)
    return h[0].z if h[0] is not None else 0.0


def dome_n(p):
    h = _DOME["bvh"].find_nearest(p)
    return h[1].normalized()


# ====================================================================== iskelet (dinlenme, on +Y, sag +X)
def rig_def():
    L = LIFT
    B = [("root", V(0, 0, 0), V(0, 4, 0), None),
         ("hips", V(0, -14, 12 + L), V(0, -4, 12.5 + L), "root"),
         ("spine_01", V(0, -4, 12.5 + L), V(0, 6, 13 + L), "hips"),
         ("chest", V(0, 6, 13 + L), V(0, 16, 13 + L), "spine_01"),
         ("belly", V(0, -2, 5.0 + L), V(0, 6, 5.0 + L), "hips"),
         ("neck_01", V(0, 17, 12.5 + L), V(0, 24.5, 13.0 + L + 4.0 * 0.45), "chest"),
         ("neck_02", V(0, 24.5, 13.0 + L + 4.0 * 0.45), HX((0, 29, 14.0)), "neck_01"),
         ("head", HX((0, 29, 14.0)), HX((0, 29, 20.0)), "neck_02"),
         ("jaw", HX((0, 31.5, 12.0)), HX((0, 39.5, 11.2)), "head"),
         ("mouth", HX((0, 41.5, 12.6)), HX((0, 43.5, 12.6)), "head"),        # agiz cikisi: su mermisi / bijudama
         ("head_top", HX((0, 33.0, 20.4)), HX((0, 33.0, 21.94)), "head")]      # binici (bas tepesi, tac dikenleri arasi)
    for s, sx in (("R", 1), ("L", -1)):
        def X(v):
            return V(v.x * sx, v.y, v.z)
        # on bacak: omuz kabugun on kosesinde, dirsek disa, kalin uzun kol, buyuk pati yere basar
        B += [("clavicle." + s, X(V(4.0, 15.0, 13.0 + L)), X(V(16.0, 19.0, 19.5)), "chest"),
              ("upper_arm." + s, X(V(16.0, 19.0, 19.5)), X(V(31.0, 20.5, 12.5)), "clavicle." + s),
              ("forearm." + s, X(V(31.0, 20.5, 12.5)), X(V(30.0, 24.0, 3.4)), "upper_arm." + s),
              ("hand." + s, X(V(30.0, 24.0, 3.4)), X(V(30.0, 29.0, 1.1)), "forearm." + s),
              ("toe_f." + s, X(V(30.0, 29.0, 1.1)), X(V(30.0, 32.6, 0.7)), "hand." + s)]
        # v6: Isobu'nun ARKA BACAGI YOK (kanon: yalniz iki on kol; kabugun arkasi yerde surunur, kuyruklar arkadan cikar).
        # Oyunun kemik sozlesmesi icin thigh/shin/foot/toe kemikleri kalir: kabuk arkasinin icinde kucuk "arka dayanak"
        # noktalari, hicbir koseye agirligi yok (gorunur ag yok). foot.* bas noktasi = arka etegin yere degdigi yanin ustu.
        B += [("thigh." + s, X(V(8.0, -24.0, 9.0)), X(V(10.0, -26.0, 7.0)), "hips"),
              ("shin." + s, X(V(10.0, -26.0, 7.0)), X(V(10.5, -27.0, 5.0)), "thigh." + s),
              ("foot." + s, X(V(10.5, -27.0, 5.0)), X(V(10.5, -25.5, 4.0)), "shin." + s),
              ("toe." + s, X(V(10.5, -25.5, 4.0)), X(V(10.5, -24.0, 4.0)), "foot." + s)]
    for t in TAILS:
        c = Curve(TAIL_PTS[t])
        prev = "hips"
        for k in range(N_TAIL):
            nm = "tail_%s_%02d" % (t, k + 1)
            B.append((nm, c.at(c.L * k / N_TAIL), c.at(c.L * (k + 1) / N_TAIL), prev)); prev = nm
    return B


# ====================================================================== yuksek parcalar
def spike(name, base, d, L, w, th, col, ref=None, bend=None, sink=1.2, ring=12):
    """yassi kemik / mercan dikeni: genis taban, sivri uc, hafif kavisli"""
    d = d.normalized()
    bend = bend if bend is not None else V(0, 0, 0)
    ref = ref if ref is not None else (d.cross(V(0, 0, 1)) if abs(d.z) < 0.95 else V(1, 0, 0))
    pts = [base - d * sink, base + d * (L * 0.35) + bend * 0.15, base + d * (L * 0.7) + bend * 0.55, base + d * L + bend]
    rads = [(w, th), (w * 0.72, th * 0.75), (w * 0.38, th * 0.45), (0.06, 0.06)]
    return G.tube(name, pts, rads, ref=ref, ring=ring, sub=3, col=col, cap0=0.6, cap1=0.2)


def build_high(bdef, col):
    bone = {b[0]: b for b in bdef}
    H = lambda n: bone[n][1]
    T = lambda n: bone[n][2]
    parts = []
    rnd = random.Random(7)

    def add(o, bones, fall=3.0):
        parts.append((o, bones, fall))
        return o
    tub = G.tube; ell = G.ellipsoid
    # --- kabuk kubbesi: yuksek elipsoid, on-ustu one egik (kemer basin ustune), alti sacakta kesik, onu kemer agzi
    dome = ell("hp_dome", V(*DOME_C), DOME_R, col=col, seg=112)
    for v in dome.data.vertices:
        v.co = hood(v.co)
    dpre = bpy.data.objects.new("_dome_pre", dome.data.copy()); col.objects.link(dpre)
    _DOME["bvh"] = BVHTree.FromPolygons([v.co.copy() for v in dpre.data.vertices], [p.vertices[:] for p in dpre.data.polygons])
    bpy.data.objects.remove(dpre)
    # v6: etek kesicisi: duz kutu yerine yz profilli prizma (onde DOME_CUT_Z, arkada yere inen egri)
    bmx = bmesh.new()
    prof = [V(0, 60.0, -40.0)]
    for i in range(41):
        y = 60.0 - 110.0 * i / 40
        prof.append(V(0, y, cut_z(y)))
    prof.append(V(0, -50.0, -40.0))
    vl = [bmx.verts.new(V(-80, p.y, p.z)) for p in prof]; vr = [bmx.verts.new(V(80, p.y, p.z)) for p in prof]
    nP = len(prof)
    for i in range(nP):
        j = (i + 1) % nP
        bmx.faces.new((vl[i], vl[j], vr[j], vr[i]))
    bmx.faces.new(vl[::-1]); bmx.faces.new(vr)
    bmesh.ops.recalc_face_normals(bmx, faces=bmx.faces)
    box = G.obj_from_bm("_skirt_cut", bmx, (), col)
    # kemer agzi: xz elipsli silindir (y ekseni), OPEN_BACK'ten one
    bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=1.0, depth=1.0, location=(0, OPEN_BACK + 40.0, OPEN_C[2]),
                                        rotation=(math.pi / 2, 0, 0))
    cut = bpy.context.object; cut.scale = (OPEN_R[0], OPEN_R[2], 80.0)
    for c_ in (box, cut):
        md = dome.modifiers.new("b", 'BOOLEAN'); md.object = c_; md.operation = 'DIFFERENCE'; md.solver = 'EXACT'
        G.apply_mods(dome)
        bpy.data.objects.remove(c_)
    add(dome, ["spine_01"], 3.0)
    # sacak kenari: kalin yuvarlak bant (alt cevre, on agiz koselerinden arkaya)
    rim = []
    a0 = math.degrees(math.acos(min(0.99, (OPEN_R[0] - 0.5) / DOME_R[0])))
    for i in range(49):
        ph = math.radians(a0 - (360 - 2 * a0) * i / 48)
        rim.append(dome_rim_pt(ph) + V(0, 0, 0.6))          # v6: etek arkaya dogru yere iner
    add(tub("hp_rim", rim, [(3.4, 2.6)] * len(rim), ref=V(0, 0, 1), ring=22, sub=2, col=col, cap0=0.8, cap1=0.8), ["spine_01"], 3.0)
    # kemer (on agiz kenari): kalin kemik bant, basin ustunden gecer (Isobu.png: dikenli kalin seritle cevrili agiz)
    arch = []
    for i in range(33):
        th = math.pi * i / 32
        x = OPEN_R[0] * 1.0 * math.cos(th); z = OPEN_C[2] + OPEN_R[2] * 1.0 * math.sin(th)
        z = max(z, DOME_CUT_Z + 0.6)
        y = dome_y(x, z) - 1.2
        arch.append(V(x, y, z))
    add(tub("hp_arch", arch, [(3.8, 3.2)] * len(arch), ref=V(0, 1, 0), ring=22, sub=2, col=col, cap0=0.8, cap1=0.8), ["spine_01"], 3.0)
    # buyuk koni dikenler: sacak bandi boyunca disa-yukari, kemer boyunca disa-one; sirtta seyrek birkac buyuk diken
    for i in range(2, len(rim) - 2, 3):
        p = rim[i]; outv = V(p.x, (p.y - DOME_C[1]) * 0.8, 0).normalized()
        d = (outv + V(0, 0, 0.55)).normalized()
        L = rnd.uniform(6.0, 9.0)
        add(spike("hp_rsp%d" % i, p + outv * 1.6 + V(0, 0, 0.8), d, L, 2.5, 2.1, col, ref=V(0, 0, 1), bend=V(0, 0, 1.2), ring=14), ["spine_01"], 2.0)
    for i in range(2, len(arch) - 1, 3):
        p = arch[i]; outv = V(p.x, 0, p.z - OPEN_C[2]).normalized()
        d = (outv + V(0, 0.35, 0.25)).normalized()
        L = rnd.uniform(7.5, 10.5) * (1.1 if 8 <= i <= 24 else 0.85)
        add(spike("hp_asp%d" % i, p + outv * 2.0, d, L, 2.6, 2.0, col, ref=V(0, 1, 0).cross(d), bend=V(0, -0.8, 1.2), ring=14), ["spine_01"], 2.0)
    # sirt: seyrek buyuk dikenler (Isobu_destroying_Konoha siluetinde sirt cizgisi boyunca)
    for k, (x, y) in enumerate(((0, 4), (0, -8), (0, -20), (0, -30), (-11, -2), (11, -2), (-13, -16), (13, -16), (-16, 8), (16, 8))):
        x += rnd.uniform(-1.5, 1.5); y += rnd.uniform(-1.5, 1.5)
        z = dome_z(x, y)
        n = dome_n(V(x, y, z))
        d = (n + V(0, -0.3, 0.25)).normalized()
        add(spike("hp_tsp%d" % k, V(x, y, z) - n * 0.4, d, rnd.uniform(6.0, 9.0) * (1.1 if x == 0 else 0.85), 2.4, 2.0, col, bend=V(0, -1.0, 0.5), ring=14),
            ["spine_01"], 2.0)
    # birkac yuvarlak yumru (Isobu.png omuz / kabuk kenari)
    for k in range(10):
        for _ in range(60):
            x = rnd.uniform(-23, 23); y = rnd.uniform(-36, 14)
            z = dome_z(x, y)
            if DOME_CUT_Z + 4 < z < DOME_C[2] + 20 and not (abs(x) < 19 and y > 8):
                break
        n = dome_n(V(x, y, z))
        r = rnd.uniform(1.8, 2.8)
        add(ell("hp_bump%d" % k, V(x, y, z) + n * (r * 0.1), (r, r, r * 0.5), col=col, seg=16,
                rot=V(0, 0, 1).rotation_difference(n)), ["spine_01"], 2.0)
    # karin (plastron)
    bel = ell("hp_belly", V(0, -6, 8.6 + LIFT), (22.0, 29.0, 6.8), col=col, seg=48)
    for v in bel.data.vertices:          # v6: karin plakasi arkaya dogru etekle birlikte iner (arka yerde surunur)
        v.co.z -= (DOME_CUT_Z - cut_z(v.co.y)) * 1.0
        v.co.z = max(v.co.z, 0.5 + 0.08 * max(0.0, v.co.z - 0.5))     # karin alti yere yaslanir, girmez (duz taban)
    add(bel, ["hips", "spine_01", "belly"], 4.0)
    # kirmizi yaka: basin arkasinda dev pileli yelpaze; kemer agzini doldurur (onden kemer bicimli kirmizi), yere iner
    nr = 128; ns = 10
    bm = bmesh.new(); rings = []
    for j in range(ns + 1):
        u = j / ns
        r0 = 5.8 + 24.0 * u ** 1.05
        ring = []
        for i in range(nr):
            a = 2 * math.pi * i / nr
            pl = math.sin(22 * a)
            r = r0 * (1 + 0.035 * u * pl)
            # v6 (kullanici: "alt govdeye, yukari degil"): zar yalniz boyundan ASAGI; ust yari boyun halkasina toplanir
            sa = math.sin(a)
            fu = 1.0 if sa <= -0.15 else (0.0 if sa >= 0.35 else 1.0 - S.ss((sa + 0.15) / 0.5))
            r = 5.6 + (r - 5.6) * fu
            x = r * math.cos(a); z = NECK_Z + r * sa
            ex = x / (OPEN_R[0] - 1.0); ez = (z - OPEN_C[2]) / (OPEN_R[2] - 1.0)
            if z > OPEN_C[2] and ex * ex + ez * ez > 1.0:
                kk = 1.0 / math.sqrt(ex * ex + ez * ez)
                x = x * kk; z = OPEN_C[2] + (z - OPEN_C[2]) * kk
            if z <= OPEN_C[2]:
                # alt yari: yuvarlak yelpaze kenari (Seishin_Sekai: alt kenar yere yakin genis yay)
                bx = (x / (OPEN_R[0] + 2.5)); bz = (z - OPEN_C[2]) / (OPEN_C[2] - 3.4)     # v6: altta kollar arasina yayilir
                if bx * bx + bz * bz > 1.0:
                    kk = 1.0 / math.sqrt(bx * bx + bz * bz)
                    x = x * kk; z = OPEN_C[2] + (z - OPEN_C[2]) * kk
            z = max(z, 3.4)                                   # v6: zar kollar arasindan yere yakin iner (Isobu.png, Seishin_Sekai)
            y = 29.5 - 4.0 * u ** 1.2 + 0.7 * u * pl          # sig canak + pile kivrimi
            if z < OPEN_C[2]:                                 # v6: alt yari one-asagi sarkan etli onluk (gogus ustunden yere)
                dn = (OPEN_C[2] - z) / (OPEN_C[2] - 3.4)
                y += 2.2 * math.sin(math.pi * min(1.0, dn)) * u
            hh = _DOME["bvh"].ray_cast(V(x, 200, z), V(0, -1, 0), 400)
            if hh[0] is not None:
                y = min(y, hh[0].y - 1.8 - 0.4 * (1 - u))      # ust kisim kemer bandinin arkasinda kalir
            ring.append(bm.verts.new(V(x, y, z)))
        rings.append(ring)
    for j in range(ns):
        for i in range(nr):
            i2 = (i + 1) % nr
            bm.faces.new((rings[j][i], rings[j][i2], rings[j + 1][i2], rings[j + 1][i]))
    # arka yuz: ust yari (kemer icinde) 1.6 m kalinlik; v6 alt yari arkaya gogus / karin icine kadar uzanir -> zar govdeye
    # bagli, kollar arasinda yere sarkan kapali etli kese (ayri yelpaze / havada kenar yok)
    back = []
    for i in range(nr):
        v = rings[-1][i].co
        w = min(1.0, max(0.0, (OPEN_C[2] + 2.0 - v.z) / 6.0))
        yb = (v.y - 1.6) * (1 - w) + 14.0 * w
        back.append(bm.verts.new(V(v.x * (1 - 0.15 * w), yb, v.z + 1.5 * w)))
    for i in range(nr):
        i2 = (i + 1) % nr
        bm.faces.new((rings[-1][i], rings[-1][i2], back[i2], back[i]))
    cf = bm.verts.new(V(0, 29.9, NECK_Z))
    for i in range(nr):
        bm.faces.new((rings[0][(i + 1) % nr], rings[0][i], cf))
    cb = bm.verts.new(V(0, 15.0, NECK_Z))
    for i in range(nr):
        bm.faces.new((back[i], back[(i + 1) % nr], cb))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    add(G.obj_from_bm("hp_frill", bm, (), col), ["chest", "neck_01"], 4.0)
    # v6 kemer agzinin ust yarisi (bas ustu): kirmizi yelpaze kalkti -> geride gri govde duvari (kabuk ici gorunmesin)
    bmw = bmesh.new(); nw = 48; rw = []
    for j in range(7):
        u = j / 6
        row = []
        for i in range(nw + 1):
            th = math.pi * i / nw
            x = (OPEN_R[0] + 1.5) * u * math.cos(th); z = NECK_Z - 2.0 + (OPEN_R[2] + 6.0) * u * math.sin(th)
            row.append(bmw.verts.new(V(x, 17.0 - 1.5 * u, z)))
        rw.append(row)
    for j in range(6):
        for i in range(nw):
            bmw.faces.new((rw[j][i], rw[j][i + 1], rw[j + 1][i + 1], rw[j + 1][i]))
    bmesh.ops.solidify(bmw, geom=bmw.faces[:], thickness=1.5)
    bmesh.ops.recalc_face_normals(bmw, faces=bmw.faces)
    add(G.obj_from_bm("hp_archwall", bmw, (), col), ["chest", "spine_01"], 4.0)
    # boyun (govdeden yeni bas yerine)
    hn = HX((0, 30, 14.2))
    add(tub("hp_neck", [V(0, 15, NECK_Z), V(0, 21, NECK_Z + 1.0), V(0, 26, (NECK_Z + hn.z) * 0.5 + 0.6), hn],
            [(6.6, 6.4), (6.2, 6.0), (5.9, 5.7), (5.8, 5.6)], ring=32, col=col), ["chest", "neck_01", "neck_02", "head"], 2.5)
    # ---- bas: v3 koordinatinda kurulur, sonra HX ile buyutulup tasinir (koseli plakali yuz, buyuk tac)
    n_before = len(parts)
    add(ell("hp_head", V(*HEAD_C), (HEAD_R[0], HEAD_R[1], HEAD_R[2] * 0.9), col=col, seg=48), ["head"], 3.0)
    # koseli alin plakasi: yassi genis kemik (yuvarlak kafayi koselestirir)
    add(ell("hp_brow_plate", V(0, 35.6, 18.6), (5.6, 3.6, 1.5), col=col, seg=24, rot=Quaternion(V(1, 0, 0), 0.55)), ["head"], 3.0)
    add(ell("hp_snout", V(*SNOUT_C), SNOUT_R, col=col, seg=40), ["head"], 3.0)
    add(ell("hp_chin", V(0, 37.6, 10.8), (3.4, 3.4, 1.6), col=col, seg=32), ["jaw"], 3.0)
    add(ell("hp_jowl", V(0, 33.0, 11.0), (4.5, 4.2, 2.1), col=col, seg=32), ["jaw", "head", "neck_02"], 2.0)
    for sx in (1, -1):
        add(ell("hp_cheek%d" % sx, V(4.0 * sx, 35.0, 13.6), (2.4, 2.8, 2.0), col=col, seg=28), ["head"], 3.0)
        # yanak plakasi: koseli elmacik kemigi
        add(ell("hp_zyg%d" % sx, V(5.7 * sx, 35.4, 13.6), (1.5, 2.6, 0.8), col=col, seg=20, rot=Quaternion(V(0, 1, 0), 0.5 * sx)), ["head"], 3.0)
        # kas sirti: goz ustunde, ice-asagi egik (ofkeli)
        add(ell("hp_brow%d" % sx, V(EYE_X * sx, 37.6, EYE_Z + 1.65), (2.5, 1.5, 0.8), col=col, seg=24,
                rot=Quaternion(V(0, 1, 0), -0.5 * sx)), ["head"], 3.0)
    # burun koprusu: alindan buruna inen kemik cubuk (Rin_and_Isobu)
    add(tub("hp_bridge", [V(0, 36.0, 21.0), V(0, 39.6, 18.6), V(0, 41.2, 15.8), V(0, 41.9, 13.9)],
            [(1.1, 0.85), (1.0, 0.9), (0.85, 0.8), (0.65, 0.6)], ref=V(1, 0, 0), ring=16, sub=3, col=col, cap0=0.6, cap1=0.5), ["head"], 3.0)
    # tac: yuzu cevreleyen yildiz dikenler (Rin_and_Isobu: uzun, yassi, disa-geri)
    fc = V(*FACE_C)
    crown = [(90, 8.5, 1.3), (62, 10.0, 1.4), (118, 10.0, 1.4), (35, 11.0, 1.4), (145, 11.0, 1.4), (12, 9.5, 1.3), (168, 9.5, 1.3),
             (76, 6.0, 1.0), (104, 6.0, 1.0), (48, 6.5, 1.0), (132, 6.5, 1.0), (-8, 7.0, 1.1), (188, 7.0, 1.1)]
    for k, (ang, L, w) in enumerate(crown):
        a = math.radians(ang)
        dr = V(math.cos(a), 0, math.sin(a))
        base = fc + V(dr.x * 4.2, -2.6 - 1.2 * abs(dr.x), dr.z * 3.4)
        d = (dr + V(0, -0.38, 0)).normalized()
        add(spike("hp_crown%d" % k, base, d, L, w * 1.3, w * 0.5, col, ref=d.cross(V(0, 1, 0)), bend=V(0, -0.9, 0.5 * dr.z), sink=2.0, ring=8), ["head"], 2.0)
    # yan / alt yuz dikenleri (sakal gibi asagi-disa; ceneye bagli)
    for k, (ang, L) in enumerate(((-12, 8.5), (192, 8.5), (-35, 8.5), (215, 8.5), (-58, 7.5), (238, 7.5), (-80, 6.0), (260, 6.0), (-95, 5.0))):
        a = math.radians(ang)
        dr = V(math.cos(a), 0, math.sin(a))
        base = V(dr.x * 4.6, 35.8 - 0.4 * abs(dr.x), 11.6 + dr.z * 2.2)
        d = (dr + V(0, 0.15, -0.1)).normalized()
        jaw_side = ang < -30 or ang > 210
        add(spike("hp_beard%d" % k, base, d, L, 1.4, 0.6, col, ref=d.cross(V(0, 1, 0)), bend=V(0, 0.6, -0.4), sink=1.6, ring=8),
            ["jaw"] if jaw_side else ["head", "jaw"], 2.0)
    # yuz maskesi: yuzun ustune capraz yatan kemik plakalar
    for sx_ in (1, -1):
        for (bx, bz, dx, dz, L, w) in ((5.6, 21.5, -0.55, -0.8, 7.5, 1.2), (6.8, 18.6, -0.75, -0.6, 5.8, 1.0), (2.0, 10.0, 0.5, 0.75, 4.4, 0.85),
                                       (5.2, 10.4, 0.85, 0.35, 5.0, 0.9)):
            if sx_ == EYE_SIDE and bz > 15 and bx < 6.0:
                continue           # acik gozun ustune plaka koyma (goz gorunsun)
            if sx_ == EYE_SIDE and bz > 15:
                bz = bz + 1.6; dz = -0.25
            base = V(sx_ * bx, 0, bz); base.y = 36.5 + 1.6 * (1 - abs(bx) / 7.0) + (1.2 if bz > 15 else 2.6)
            d = V(sx_ * dx, 0.55, dz).normalized()
            add(spike("hp_mask%d_%d" % (int(bx * 10), sx_), base, d, L, w, 0.5, col, ref=d.cross(V(0, 1, 0)), bend=V(0, 0.9, 0), sink=0.8, ring=8),
                ["head"] if bz > 12 else ["jaw"], 2.0)
    sx = -EYE_SIDE
    add(spike("hp_lidplate", V(EYE_X * sx * 0.3, 40.2, EYE_Z + 2.4), V(sx * 1.0, -0.25, -0.75), 7.0, 1.5, 0.7, col, ref=V(0, 1, 0).cross(V(sx, 0, -0.75)),
              bend=V(sx * 0.6, -0.5, -0.4), sink=0.6), ["head"], 2.0)
    sx = EYE_SIDE
    add(spike("hp_browspike", V(EYE_X * sx * 1.7, 37.8, EYE_Z + 2.0), V(-sx * 1.0, 0.35, -0.32), 4.0, 0.9, 0.5, col,
              ref=V(0, 1, 0).cross(V(-sx, 0, -0.3)), sink=0.6), ["head"], 2.0)
    for o, _, _ in parts[n_before:]:
        for v in o.data.vertices:
            v.co = HX(v.co)
    # omuz kabartilari (anime: dikenli yuvarlak omuz, kabugun on kosesinde)
    for s, sx in (("R", 1), ("L", -1)):
        c_ = V(19.5 * sx, 21.0, 19.0)
        add(ell("hp_shoulder" + s, c_, (7.6, 7.2, 7.0), col=col, seg=32), ["clavicle." + s, "upper_arm." + s], 3.0)
        for k, dd in enumerate((V(sx * 0.55, 0.55, 0.65), V(sx * 0.95, 0.2, 0.25))):
            add(spike("hp_shsp%d%s" % (k, s), c_ + dd.normalized() * 6.2, dd, 6.5 - 1.2 * k, 2.2, 1.9, col, bend=V(0, -0.6, 0.8)), ["clavicle." + s, "upper_arm." + s], 2.0)
        a, b_ = H("upper_arm." + s), T("upper_arm." + s); d = (b_ - a).normalized()
        add(tub("hp_uarm" + s, [a - d * 1.0, a + d * 6.0, b_ + d * 0.8], [(6.6, 6.4), (6.2, 6.0), (5.6, 5.5)], ref=V(0, 1, 0), ring=28, col=col),
            ["upper_arm." + s], 3.0)
        add(ell("hp_elbow" + s, b_ + V(sx * 1.2, -0.6, 0.3), (5.4, 5.2, 5.2), col=col, seg=24), ["upper_arm." + s, "forearm." + s], 2.5)
        a, b_ = H("forearm." + s), T("forearm." + s); d = (b_ - a).normalized()
        add(tub("hp_farm" + s, [a - d * 0.9, a + d * 3.5, b_ + d * 0.4], [(5.8, 5.6), (5.4, 5.2), (4.9, 4.7)], ref=V(1, 0, 0), ring=28, col=col),
            ["forearm." + s], 2.5)
        # on ayak: genis pati + 4 kalin tirnak (Isobu.png, Seishin_Sekai)
        px = H("hand." + s).x; hy = H("hand." + s).y
        add(ell("hp_fpaw" + s, V(px, hy + 2.6, 2.55), (5.8, 5.6, 2.4), col=col, seg=32), ["hand." + s, "toe_f." + s], 1.5)
        add(tub("hp_wrist" + s, [V(px, hy - 0.4, 4.6), V(px, hy + 1.0, 2.6)], [(4.9, 4.8), (5.2, 4.2)], ref=V(1, 0, 0), ring=24, col=col), ["hand." + s], 1.0)
        for i, ox in enumerate((-4.2, -1.4, 1.4, 4.2)):
            bx = px + ox * sx
            y0 = hy + 4.8 - 0.35 * abs(ox)
            pts = [V(bx, y0, 1.9), V(bx + ox * 0.12 * sx, y0 + 2.4, 1.6), V(bx + ox * 0.2 * sx, y0 + 4.6, 0.8), V(bx + ox * 0.25 * sx, y0 + 6.0, 0.15)]
            add(tub("hp_ftoe%d%s" % (i, s), pts, [(1.55, 1.35), (1.35, 1.15), (0.75, 0.6), (0.08, 0.07)], ref=V(1, 0, 0), ring=14, sub=3, col=col, cap1=0.2),
                ["toe_f." + s], 1.0)
        # v6: arka bacak YOK (kanon) - arka bacak agi uretilmez
    # kuyruk kokleri (kabuk altindan cikar; kuyruk agina gecis)
    for t in TAILS:
        c = Curve(TAIL_PTS[t])
        pts = [c.at(0.0) + V(0, 7, 2.0), c.at(0.0), c.at(4.0)]
        add(tub("hp_troot_" + t, pts, [(4.8, 3.4), (4.5, 3.0), (4.3, 2.6)], ref=V(1, 0, 0), ring=24, col=col),
            ["hips", "tail_%s_01" % t], 2.0)
    return parts


# ====================================================================== agiz
def mouth_path(bvh, n=17):
    """genis kaplumbaga agzi: burun ucunun altindan bas yanina (kose hafif asagi = ofkeli). (nokta, normal)"""
    pts = []
    for i in range(n):
        u = -1 + 2 * i / (n - 1)
        a = abs(u)
        y_ = 41.6 - 6.8 * a ** 1.5
        z_ = MOUTH_Z - 0.5 * a ** 2
        x_ = u * MOUTH_HALF
        o = HX(V(x_ * 2.4, y_ + 7.0 * (1 - a), z_ + 0.3))
        tq = HX(V(x_, y_, z_))
        d = (tq - o)
        if d.length < 1e-3:
            d = V(0, -1, 0)
        d.normalize()
        hit = bvh.ray_cast(o, d, 60)
        p = hit[0] if hit[0] is not None else tq
        nrm = hit[1] if hit[1] is not None else -d
        pts.append((p.copy(), nrm.copy()))
    return pts


def make_body(parts, hcol, gcol):
    bm = bmesh.new()
    for o, _, _ in parts:
        bm.from_mesh(o.data)
    uni = G.obj_from_bm("iso_union", bm, (), hcol)
    mr = uni.modifiers.new("rm", 'REMESH'); mr.mode = 'VOXEL'; mr.voxel_size = 0.22; mr.adaptivity = 0.0
    ms = uni.modifiers.new("sm", 'SMOOTH'); ms.factor = 0.5; ms.iterations = 3
    G.apply_mods(uni)
    print('ISO remesh tris', len(uni.data.polygons))
    bvh_pre = BVHTree.FromObject(uni, bpy.context.evaluated_depsgraph_get())
    pc = bpy.data.objects.new('_precut', uni.data.copy()); hcol.objects.link(pc)
    mp = mouth_path(bvh_pre)
    cpts = [p - nr * 0.9 * HS for p, nr in mp]
    rads = []
    for i in range(len(mp)):
        a = abs(-1 + 2 * i / (len(mp) - 1))
        rads.append((HS * max(0.16, 0.34 * (1 - a ** 3)), 2.2 * HS))
    cut = G.tube("cut_mouth", cpts, rads, ref=V(0, 0, 1), ring=24, sub=3, col=hcol, cap0=0.9, cap1=0.9)
    bmc = bmesh.new(); bmc.from_mesh(cut.data)
    cav = G.ellipsoid("cut_cav", HX(CAV_C), tuple(r * HS for r in CAV_R), seg=40, col=hcol)
    bmc.from_mesh(cav.data); bpy.data.objects.remove(cav)
    # goz cukurlari (iki yanda; acik goz badem cukur, kapali gozde sig yarik)
    for sx in (1, -1):
        o_ = HX(V(EYE_X * sx * 1.2, 60, EYE_Z)); t_ = HX(V(EYE_X * sx, 30, EYE_Z))
        h = bvh_pre.ray_cast(o_, (t_ - o_).normalized(), 120)
        p, n = h[0], h[1].normalized()
        Xo = (V(sx, 0, 0) - n * n.x * sx).normalized()
        Up = n.cross(Xo) * sx
        tl = math.radians(-14)          # ic kose asagi, dis kose yukari
        X2 = (Xo * math.cos(tl) - Up * math.sin(tl)).normalized()
        Zt = X2.cross(n).normalized()
        rot = Matrix((X2, n, Zt)).transposed().to_quaternion()
        r = (1.68, 0.55, 0.95) if sx == EYE_SIDE else (1.3, 0.25, 0.32)
        r = tuple(q * HS for q in r)
        e = G.ellipsoid("cut_eye", p + n * 0.15 * HS, r, col=hcol, seg=32, rot=rot)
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
    body = bpy.data.objects.new("Isobu_body", uni.data.copy()); gcol.objects.link(body)
    vgd = body.vertex_groups.new(name="dec")
    cl = [p - nr * 0.9 * HS for p, nr in mp]
    for v in body.data.vertices:
        c = v.co; co_ = HXi(c)
        if co_.y < 30.0 or co_.z > 19.0 or co_.z < 8.0:
            vgd.add([v.index], 1.0, 'REPLACE'); continue
        dmin = min((c - q).length for q in cl)
        vgd.add([v.index], 0.0 if dmin < 2.4 * HS else 1.0, 'REPLACE')
    md = body.modifiers.new("dec", 'DECIMATE'); md.ratio = 80000.0 / nt; md.use_symmetry = False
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
    print("ISO body tris", len(body.data.polygons))
    return body, bvh_pre


def eye_frame(bvh):
    sx = EYE_SIDE
    o = HX(V(EYE_X * sx * 1.2, 60, EYE_Z))
    hit = bvh.ray_cast(o, (HX(V(EYE_X * sx, 30, EYE_Z)) - o).normalized(), 120)
    c, n = hit[0], hit[1].normalized()
    Xo = (V(sx, 0, 0) - n * n.x * sx).normalized()
    Up = n.cross(Xo) * sx
    tl = math.radians(-14)
    X2 = (Xo * math.cos(tl) - Up * math.sin(tl)).normalized()
    U2 = n.cross(X2) * sx
    return c, n, X2, U2, sx


# ====================================================================== boyama
def paint_body(geo, bdef, eyef, mp, parts=None):
    import numpy as np
    pos, nrm, ao = geo["pos"], geo["nrm"], geo["ao"]
    valid = pos[..., 0] > -9000
    pt = S.Painter(pos, nrm, valid)
    P, Nn = pt.P, pt.N
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    xa = np.abs(x)
    rnd = random.Random(11)
    vnoise = S.vnoise
    # bas bolgesi v3 bas koordinatinda (HX tersine)
    hp0, hp1 = np.array(HP_OLD), np.array(HP_NEW)
    Po = hp0[None, :] + (P - hp1[None, :]) / HS
    xo, yo, zo = Po[:, 0], Po[:, 1], Po[:, 2]
    head_zone = (yo > 29.0) & (np.abs(xo) < 13) & (zo > 3.0) & (zo < 32)
    r_ax = np.hypot(x, z - NECK_Z)
    # kirmizi: yaka yelpazesi ve boyun parcalarinin yuzeyine yakin her nokta (parca agindan)
    po = {o.name: o for o, _, _ in parts}
    def near(o, idx, tol):
        bv = BVHTree.FromPolygons([v.co.copy() for v in o.data.vertices], [q.vertices[:] for q in o.data.polygons])
        out = np.zeros(len(P), dtype=bool)
        for i in idx:
            r = bv.find_nearest(P[i], tol)
            if r[0] is not None:
                out[i] = True
        return out
    cand = np.nonzero((y > OPEN_BACK - 4) & (xa < OPEN_R[0] + 2) & ~head_zone)[0]
    frill = near(po["hp_frill"], cand, 0.9)
    cand2 = np.nonzero((y > 12) & (xa < 9) & ~head_zone & ~frill)[0]
    neck_red = near(po["hp_neck"], cand2, 0.9) & (Nn[:, 1] < 0.8)
    # v6 (Isobu.png): kabuk kemerinin altindaki tum on / alt govde koyu kirmizi pileli yumusak et: gogus + karin
    cand3 = np.nonzero(~head_zone & ~frill & ~neck_red)[0]
    belly_red = near(po["hp_belly"], cand3, 0.9)
    shell_near = near(po["hp_dome"], np.nonzero(belly_red)[0], 1.2) | near(po["hp_rim"], np.nonzero(belly_red)[0], 1.0)
    belly_red &= ~shell_near
    red = frill | neck_red | belly_red
    # --- taban: gri tas, 2 ton bulut, kir
    base = np.array(C_BASE)[None, :].repeat(len(P), 0)
    nz = vnoise(P, 0.09, 1) * 0.6 + vnoise(P, 0.31, 2) * 0.4
    tone = np.clip((nz - 0.5) * 6 + 0.5, 0, 1)
    base = base * (1 - 0.35 * tone[:, None]) + np.array(C_LIGHT) * 0.35 * tone[:, None]
    base *= (0.97 + 0.05 * vnoise(P, 2.7, 3))[:, None]
    under = np.clip((-Nn[:, 2] - 0.15) / 0.3, 0, 1) * (z > 2.5)
    base = base * (1 - 0.55 * under[:, None]) + np.array(C_SHADE) * 0.55 * under[:, None]
    dirt = np.clip((4.0 - z) / 3.5, 0, 1) * (0.5 + 0.5 * vnoise(P, 0.5, 4))
    base = base * (1 - dirt[:, None] * 0.45) + np.array(C_DIRT) * dirt[:, None] * 0.45
    # --- kirmizi yaka: isinsal pileler (2 ton + koyu pile cizgisi), merkez boyun ekseni
    ang = np.arctan2(z - NECK_Z, x)
    pl = np.sin(ang * 22 + 0.15 * np.sin(r_ax * 0.4))
    # karin: pileler boyundan asagi-arkaya, govde boyunca uzanir (enine x'e gore sik cizgiler)
    pl = np.where(belly_red, np.sin(x * 1.15 + 0.5 * np.sin(y * 0.12)), pl)
    rc = np.where((pl > 0)[:, None], np.array(C_RED), np.array(C_RED) * 0.86)
    linep = np.abs(pl) < 0.11
    rc = np.where(linep[:, None], np.array(C_RED_D), rc)
    rc = np.where(((r_ax > 6.0) & (np.abs(pl) > 0.85) & (pl > 0) & ~belly_red)[:, None], np.array(C_RED_L), rc)
    rc = np.where(belly_red[:, None], rc * 0.8, rc)        # alt govde daha koyu kirmizi (Isobu.png)
    # boyun: enine kirisikler
    nk = neck_red & ~frill
    rc = np.where((nk & (np.abs(np.sin(y * 1.6)) < 0.14))[:, None], np.array(C_RED_D), rc)
    col = np.where(red[:, None], rc, base)
    # --- cukur halkalari (anime kabuk / kol: yuvarlak oyuk izleri) + catlak cizgileri
    okc = ~red & ~head_zone & (z > 2.2)
    cand = np.nonzero(okc)[0]
    rng = np.random.default_rng(3); rng.shuffle(cand)
    seeds = []
    for ci in cand[:40000]:
        p = P[ci]
        if all(np.sum((P[q] - p) ** 2) > 15.0 ** 2 for q in seeds):
            seeds.append(ci)
        if len(seeds) > 34:
            break
    print("ISO dimples", len(seeds))
    for ci in seeds:
        r0 = rnd.uniform(1.0, 2.0)
        circ = [(r0 * math.cos(2 * math.pi * k / 20), r0 * math.sin(2 * math.pi * k / 20) * 0.85) for k in range(21)]
        arc = [(r0 * 0.75 * math.cos(math.pi * (0.15 + 0.7 * k / 10)), -0.15 * r0 + r0 * 0.6 * math.sin(math.pi * (0.15 + 0.7 * k / 10))) for k in range(11)]
        pt.stamp(P[ci], Nn[ci], (0, 0, 1), [(circ, 0.11)], [], depth=1.2, taper=0.0)
        pt.stamp(P[ci], Nn[ci], (0, 0, 1), [(arc, 0.07)], [], depth=1.2, field="dark", taper=0.6)
    for k in range(36):
        ci = cand[rng.integers(len(cand))]
        L = rnd.uniform(1.5, 3.5)
        ln = [(0.0, 0.0)]
        a = rnd.uniform(0, 6.28)
        for j in range(5):
            a += rnd.uniform(-0.7, 0.7)
            ln.append((ln[-1][0] + math.cos(a) * L / 5, ln[-1][1] + math.sin(a) * L / 5))
        pt.stamp(P[ci], Nn[ci], (0, 0, 1), [(ln, 0.08)], [], depth=1.2, taper=0.8)
    mk = np.clip(pt.mark, 0, 1)[:, None] * okc[:, None]
    col = col * (1 - mk) + np.array(C_LINE) * mk
    dk = np.clip(pt.dark, 0, 1)[:, None] * okc[:, None]
    col = col * (1 - 0.35 * dk) + np.array(C_SHADE) * 0.35 * dk
    # --- yuz: kapali goz yarigi, burun delikleri, goz alti kirisikleri
    fline = np.zeros(len(P))
    hidx = np.nonzero(head_zone & (Nn[:, 1] > 0.05))[0]
    hx, hz_ = xo[hidx], zo[hidx]

    def fstroke(pl_, w):
        dist, hw = S.poly_dist(hx, hz_, pl_, lambda t: w * np.sin(np.pi * np.clip(t, 0, 1)) ** 0.5 + 0.015)
        out = np.zeros(len(P))
        out[hidx] = np.clip((hw - dist) / 0.05 + 0.5, 0, 1)
        return out
    sx = -EYE_SIDE
    slit = [(sx * (EYE_X - 1.2), EYE_Z - 0.35), (sx * (EYE_X - 0.3), EYE_Z - 0.05), (sx * (EYE_X + 0.6), EYE_Z + 0.2), (sx * (EYE_X + 1.3), EYE_Z + 0.45)]
    fline = np.maximum(fline, fstroke(slit, 0.17))
    sx = EYE_SIDE
    for dz, w in ((-1.05, 0.07), (-1.5, 0.05)):
        wr = [(sx * (EYE_X - 1.0), EYE_Z + dz + 0.1), (sx * EYE_X, EYE_Z + dz - 0.05), (sx * (EYE_X + 1.1), EYE_Z + dz + 0.25)]
        fline = np.maximum(fline, fstroke(wr, w))
    # ofkeli kas kirisigi: acik gozun ustunde ice-asagi kalin koyu cizgi + burun ustu hirlama kirisikleri
    brow = [(sx * (EYE_X - 1.7), EYE_Z + 0.25), (sx * (EYE_X - 0.6), EYE_Z + 0.85), (sx * (EYE_X + 0.7), EYE_Z + 1.25), (sx * (EYE_X + 1.6), EYE_Z + 1.55)]
    fline = np.maximum(fline, fstroke(brow, 0.24))
    for dz, wd_ in ((15.05, 1.1), (15.55, 0.9), (16.05, 0.7)):
        ln_ = [(-wd_, dz + 0.12), (-wd_ * 0.4, dz - 0.05), (0.0, dz + 0.05), (wd_ * 0.4, dz - 0.05), (wd_, dz + 0.12)]
        fline = np.maximum(fline, fstroke(ln_, 0.06) * (yo > 39.0))
    nose_z = 14.0
    for sxx in (1, -1):
        d_ = np.hypot((xo - sxx * 0.9) / 0.32, (zo - nose_z) / 0.2)
        fline = np.maximum(fline, ((d_ < 1.0) & (yo > 40.5) & (Nn[:, 1] > 0.3)).astype(float))
    fl = np.clip(fline, 0, 1)[:, None]
    col = col * (1 - fl) + np.array(C_LINE) * 0.6 * fl
    # --- AO: 2 ton golge + kivrimlarda murekkep
    aov = ao.reshape(-1)[pt.idx]
    t = np.clip((aov - 0.55) / 0.12, 0, 1)
    col = col * (0.80 + 0.20 * t)[:, None]
    ink = np.clip((0.33 - aov) / 0.08, 0, 1)[:, None]
    col = col * (1 - 0.6 * ink) + np.array(C_LINE) * 0.6 * ink
    img = np.zeros((TEX * TEX, 4), dtype=np.float32); img[:, 3] = 1
    img[:, :3] = np.array(C_BASE)
    img[pt.idx, :3] = np.clip(col, 0, 1)
    p = os.path.join(TMP, "tex", "isobu_body.png")
    S.save_png(p, img.reshape(TEX, TEX, 4))
    return p


# ====================================================================== kuyruklar (karides: yassi bogumlu plakalar + kenar dikenleri)
SEG = 3.4
NRT = 28


def tail_rad(k):
    """k = s/L -> (yari en, yari yukseklik)"""
    w = 4.4 * (1 - 0.78 * k ** 1.3) + 0.25
    h = 2.3 * (1 - 0.7 * k ** 1.2) + 0.15
    return w, h


def tail_frame(c, s):
    T = c.tan(s)
    side = T.cross(V(0, 0, 1)).normalized()
    up = side.cross(T).normalized()
    return T, side, up


def build_tails(gcol):
    import numpy as np
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap")
    info = []           # (tail, s) her kose icin (deri)
    for ti, t in enumerate(TAILS):
        c = Curve(TAIL_PTS[t])
        L = c.L
        ds = 0.5
        ns = int(L / ds) + 1
        rings = []
        for si in range(ns):
            s = L * si / (ns - 1)
            k = s / L
            T, side, up = tail_frame(c, s)
            w, h = tail_rad(k)
            ph = (s / SEG) % 1.0
            plate = 1.0 + 0.13 * (1 - ph) ** 1.5 - 0.05 * (ph < 0.08)       # her plaka onde kalin, arkaya incelir (ust uste)
            ring = []
            for j in range(NRT):
                th = 2 * math.pi * j / NRT
                cs, sn = math.cos(th), math.sin(th)
                flat = 0.78 if sn < 0 else 1.0
                p = c.at(s) + side * (w * plate * cs) + up * (h * plate * sn * flat)
                # sirt omurgasi
                if sn > 0:
                    p = p + up * (0.35 * h * max(0.0, cs * 0 + 1 - abs(cs) * 3.0) * plate)
                v = bm.verts.new(p); ring.append(v); info.append((t, s))
            rings.append((ring, s))
        for si in range(ns - 1):
            (r0, s0), (r1, s1) = rings[si], rings[si + 1]
            for j in range(NRT):
                j2 = (j + 1) % NRT
                f = bm.faces.new((r0[j], r0[j2], r1[j2], r1[j]))
                u0, u1 = j / NRT, (j + 1) / NRT
                v0, v1 = (ti + s0 / L) / 3, (ti + s1 / L) / 3
                for lp, uv in zip(f.loops, ((u0, v0), (u1, v0), (u1, v1), (u0, v1))):
                    lp[uvl].uv = uv
        tipv = bm.verts.new(c.at(L) + c.tan(L) * 1.6); info.append((t, L))
        for j in range(NRT):
            f = bm.faces.new((rings[-1][0][j], rings[-1][0][(j + 1) % NRT], tipv))
            for lp in f.loops:
                lp[uvl].uv = (j / NRT, (ti + 0.999) / 3)
        cv = bm.verts.new(c.at(0) - c.tan(0) * 1.0); info.append((t, 0.0))
        for j in range(NRT):
            f = bm.faces.new((rings[0][0][(j + 1) % NRT], rings[0][0][j], cv))
            for lp in f.loops:
                lp[uvl].uv = (j / NRT, ti / 3)
        # kenar dikenleri: her plakanin arka ucunda iki yana geriye-disa (Isobu_captured, Storm)
        sk = SEG * 1.0
        while sk < L - 2.0:
            k = sk / L
            T, side, up = tail_frame(c, sk)
            w, h = tail_rad(k)
            for sg in (1, -1):
                base = c.at(sk) + side * (w * 1.05 * sg)
                d = (side * sg * 0.75 - T * 0.65).normalized()
                ln = 1.2 + 2.0 * (1 - k)
                wd = 0.55 + 0.6 * (1 - k)
                tip = base + d * ln
                nb = len(bm.verts)
                b0 = bm.verts.new(base - T * wd + up * 0.25); b1 = bm.verts.new(base + T * wd + up * 0.25)
                b2 = bm.verts.new(base - up * 0.3); tp = bm.verts.new(tip)
                for _ in range(4):
                    info.append((t, sk))
                vv = (0.5 * (1 + 0.0), (ti + k) / 3)
                for fv in ((b0, b1, tp), (b1, b2, tp), (b2, b0, tp)):
                    f = bm.faces.new(fv)
                    for lp in f.loops:
                        lp[uvl].uv = (0.25, (ti + k) / 3)       # ust yuz rengi (gri)
            # sirt dikeni (kucuk, her iki plakada bir)
            if int(sk / SEG) % 2 == 0 and k < 0.85:
                base = c.at(sk) + up * (h * 1.35)
                tip = base + (up * 0.9 - T * 0.6).normalized() * (1.0 + 1.4 * (1 - k))
                b0 = bm.verts.new(base - T * 0.6 + side * 0.4); b1 = bm.verts.new(base - T * 0.6 - side * 0.4); b2 = bm.verts.new(base + T * 0.7)
                tp = bm.verts.new(tip)
                for _ in range(4):
                    info.append((t, sk))
                for fv in ((b0, b2, tp), (b2, b1, tp), (b1, b0, tp)):
                    f = bm.faces.new(fv)
                    for lp in f.loops:
                        lp[uvl].uv = (0.25, (ti + k) / 3)
            sk += SEG
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = G.obj_from_bm("Isobu_tails", bm, (), gcol)
    for p in o.data.polygons:
        p.use_smooth = True
    o.data.materials.append(S.mat_img("M_isobu_tails", paint_tails()))
    print("ISO tails tris", sum(len(p.vertices) - 2 for p in o.data.polygons))
    return o, info


def paint_tails():
    import numpy as np
    T_ = 1024
    vv, uu = np.meshgrid((np.arange(T_) + 0.5) / T_, (np.arange(T_) + 0.5) / T_, indexing='ij')
    th = 2 * math.pi * uu
    ti = np.floor(vv * 3); k = vv * 3 - ti
    Ls = np.array([Curve(TAIL_PTS[t]).L for t in TAILS])
    s = k * Ls[np.clip(ti.astype(int), 0, 2)]
    ph = (s / SEG) % 1.0
    sn = np.sin(th)
    P3 = np.stack([th * 3, s, ti * 10], -1).reshape(-1, 3)
    nz = S.vnoise(P3, 0.25, 5).reshape(T_, T_)
    top = np.array(C_BASE)[None, None, :] * (0.94 + 0.1 * nz)[..., None]
    col = np.where((sn > -0.25)[..., None], top, np.array(C_RED))
    # yan kenar gecisi: kirmizi ince bant (Storm)
    col = np.where((np.abs(sn + 0.25) < 0.12)[..., None], np.array(C_RED_D), col)
    # plaka eklemleri: koyu cizgi + kirmizi ara deri (Isobu_captured)
    joint = ph > 0.9
    col = np.where((joint & (sn > -0.25))[..., None], np.array(C_RED) * 0.9, col)
    col = np.where((np.abs(ph - 0.9) < 0.025)[..., None], np.array(C_LINE), col)
    # plaka ustu golge: plakanin arka yarisi bir ton koyu (2 ton)
    col = np.where(((ph > 0.55) & (ph <= 0.9) & (sn > -0.25))[..., None], col * 0.86, col)
    # sirtta cukur noktalar
    dots = (np.abs(((th - math.pi / 2) * 2.2) % 1.0 - 0.5) < 0.08) & (np.abs(ph - 0.35) < 0.06) & (sn > 0.4)
    col = np.where(dots[..., None], np.array(C_LINE) * 1.3, col)
    img = np.ones((T_, T_, 4), dtype=np.float32); img[..., :3] = np.clip(col, 0, 1)
    p = os.path.join(TMP, "tex", "isobu_tails.png")
    S.save_png(p, img)
    return p


def skin_tails(o, arm, info):
    curves = {t: Curve(TAIL_PTS[t]) for t in TAILS}
    gs = {}
    gh = o.vertex_groups.new(name="hips")
    for t in TAILS:
        for k in range(N_TAIL):
            nm = "tail_%s_%02d" % (t, k + 1)
            gs[nm] = o.vertex_groups.new(name=nm)
    for i, (t, s) in enumerate(info):
        L = curves[t].L
        seg = L / N_TAIL
        f = s / seg - 0.5
        k0 = int(math.floor(f)); tt = f - k0
        ws = {}
        for k, w in ((k0, 1 - tt), (k0 + 1, tt)):
            k = max(0, min(N_TAIL - 1, k))
            ws[k] = ws.get(k, 0) + w
        hipw = max(0.0, min(1.0, (2.5 - s) / 3.0))
        for k, w in ws.items():
            if w * (1 - hipw) > 0.01:
                gs["tail_%s_%02d" % (t, k + 1)].add([i], w * (1 - hipw), 'REPLACE')
        if hipw > 0.01:
            gh.add([i], hipw, 'REPLACE')
    md = o.modifiers.new("Armature", 'ARMATURE'); md.object = arm
    o.parent = arm


# ====================================================================== goz, disler, agiz ici
def tex_eye():
    """acik goz (Isobu.png, Isobu's_Tailed_Beast_Ball, Storm): kirmizi goz, koyu kirmizi halka, sari halka, siyah bebek; kalin ust kapak"""
    import numpy as np
    T_ = 256
    vv, uu = np.meshgrid((np.arange(T_) + 0.5) / T_ * 2 - 1, (np.arange(T_) + 0.5) / T_ * 2 - 1, indexing='ij')
    r = np.hypot(uu * 1.0 - 0.05, (vv + 0.05) * 1.15)
    col = np.ones((T_, T_, 3)) * np.array([0.78, 0.12, 0.12])
    col = np.where((r < 0.62)[..., None], np.array([0.86, 0.20, 0.16]), col)
    col = np.where((np.abs(r - 0.62) < 0.035)[..., None], np.array([0.35, 0.04, 0.05]), col)
    col = np.where((np.abs(r - 0.44) < 0.025)[..., None], np.array([0.45, 0.06, 0.07]), col)
    col = np.where((r < 0.27)[..., None], np.array([0.98, 0.84, 0.22]), col)
    col = np.where((r < 0.17)[..., None], np.array([0.03, 0.02, 0.02]), col)
    hl = np.hypot(uu + 0.25, vv - 0.28) < 0.07
    col = np.where(hl[..., None], np.array([1.0, 0.92, 0.85]), col)
    # kapaklar: ust kalin siyah, alt ince
    col = np.where((vv > 0.72 - 0.25 * (uu + 1) / 2 * 0)[..., None] & (vv > 0.62 + 0.18 * (uu + 1) / 2)[..., None], np.array([0.02, 0.02, 0.03]), col)
    col = np.where((vv < -0.88)[..., None], np.array([0.05, 0.03, 0.04]), col)
    col = np.where((np.abs(uu) > 0.94)[..., None], np.array([0.03, 0.02, 0.03]), col)
    sh = np.clip((vv - 0.45) / 0.35, 0, 1)[..., None] * 0.4
    col = col * (1 - sh)
    img = np.ones((T_, T_, 4), dtype=np.float32); img[..., :3] = col
    p = os.path.join(TMP, "tex", "isobu_eye.png")
    S.save_png(p, img)
    return p


def build_face_parts(gcol, body, mp):
    out = []
    bvh = BVHTree.FromObject(body, bpy.context.evaluated_depsgraph_get())
    c, n, X2, U2, sx = eye_frame(bvh)
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap")
    nu, nv = 18, 10
    grid = []
    for j in range(nv + 1):
        row = []
        for i in range(nu + 1):
            u = -1 + 2 * i / nu; v = -1 + 2 * j / nv
            env = max(0.0, 1 - u * u) ** 0.6
            # ofkeli: ust kapak ice-asagi capraz (ic kose = u<0 tarafi burun), alt kapak duz
            top = HS * EYE_H * env * (0.30 + 0.70 * (u + 1) / 2)
            bot = HS * EYE_H * 0.7 * env
            yv = v * top if v >= 0 else v * bot
            q0 = c + X2 * (u * EYE_W * HS) + U2 * yv
            hh = bvh.ray_cast(q0 + n * 1.0, -n, 2.2)          # kas dikeni ustte kalir: kisa isin, yalniz goz cukuru yuzeyi
            q = (hh[0] + hh[1].normalized() * 0.07) if hh[0] is not None else q0 + n * 0.07
            vt = bm.verts.new(q)
            row.append((vt, (0.5 + 0.5 * u * 0.98, 0.5 + 0.5 * v * 0.98)))
        grid.append(row)
    for j in range(nv):
        for i in range(nu):
            quad = (grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i])
            try:
                f = bm.faces.new([e[0] for e in quad])
            except ValueError:
                continue
            for lp, e in zip(f.loops, quad):
                lp[uvl].uv = e[1]
            f.normal_update()
            if f.normal.dot(n) < 0:
                f.normal_flip()
            f.smooth = True
    eo = G.obj_from_bm("Isobu_eye", bm, [G.mat_tex("M_isobu_eye", tex_eye(), rough=0.4, glow=0.35)], gcol)
    out.append((eo, "head"))
    # disler: zikzak sivri (ust asagi, alt yukari), yari ic ice
    bm = bmesh.new(); vg = []
    M = len(mp)
    for i in range(1, M - 1):
        p, nr = mp[i]
        u = -1 + 2 * i / (M - 1)
        a = abs(u)
        if a > 0.86:
            continue
        inward = (-nr).normalized()
        side = inward.cross(V(0, 0, 1)).normalized()
        for up_, ln in ((True, HS * (1.35 - 0.4 * a)), (False, HS * (1.1 - 0.3 * a))):
            if (i % 2 == 0) != up_:
                continue
            n0 = len(bm.verts)
            root = p + inward * 0.45 * HS + V(0, 0, (0.32 if up_ else -0.32) * HS)
            tipd = V(0, 0, -1 if up_ else 1)
            wd = 0.4 * HS
            a0 = bm.verts.new(root - side * wd); a1 = bm.verts.new(root + side * wd)
            a2 = bm.verts.new(root + inward * 0.4 * HS)
            tp = bm.verts.new(root + tipd * (ln + 0.3 * HS) - inward * 0.05)
            for fv in ((a0, a1, tp), (a1, a2, tp), (a2, a0, tp), (a0, a2, a1)):
                bm.faces.new(fv)
            vg.append((n0, len(bm.verts), "head" if up_ else "jaw"))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    teeth = G.obj_from_bm("Isobu_teeth", bm, [G.mat_flat("M_isobu_teeth", C_TEETH, 0.8)], gcol)
    out.append((teeth, vg))
    mi = G.ellipsoid("Isobu_mouth", HX((CAV_C[0], CAV_C[1] - 0.3, CAV_C[2])), (CAV_R[0] * 0.95 * HS, CAV_R[1] * 0.95 * HS, CAV_R[2] * 1.3 * HS),
                     mat=G.mat_flat("M_isobu_mouth", C_MOUTH, 1.0), col=gcol, seg=28)
    for p_ in mi.data.polygons:
        p_.use_smooth = True
    out.append((mi, "MOUTH_SPLIT"))
    return out


# ====================================================================== deri
_KD = {}


def jaw_frac(p, mp):
    p = HXi(p)
    if abs(p.x) > MOUTH_HALF + 1.6 or p.y < 31.0 or p.z < 7.0 or p.z > 14.5:
        return None
    if "kd" not in _KD:
        from mathutils.kdtree import KDTree
        pts = []
        for i in range(len(mp) - 1):
            a, na = mp[i]; b, nb = mp[i + 1]
            a = HXi(a); b = HXi(b)
            for k in range(6):
                q = a.lerp(b, k / 6)
                for dd in (0.0, 0.8, 1.6, 2.4, 3.2):
                    pts.append(q - na.lerp(nb, k / 6) * dd)
        kd = KDTree(len(pts))
        for i, q in enumerate(pts):
            kd.insert(q, i)
        kd.balance()
        _KD["kd"] = kd
    q, _, d = _KD["kd"].find(p)
    t = min(1.0, max(0.0, (q.z - p.z + 0.05) / 0.25))
    side = min(1.0, max(0.0, (MOUTH_HALF + 1.6 - abs(p.x)) / 1.6))
    back = min(1.0, max(0.0, (p.y - 31.0) / 2.0))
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
            ds = [(0, ["spine_01"], 3)]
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
        j = jaw_frac(p, mp)
        if j is not None:
            hw = acc.get("head", 0.0) + acc.get("jaw", 0.0)
            if hw > 0:
                acc["jaw"] = hw * j; acc["head"] = hw * (1 - j)
        top = sorted(acc.items(), key=lambda x: -x[1])[:4]
        s_ = sum(w for _, w in top)
        for b, w in top:
            if w / s_ > 0.01:
                vg[b].add([v.index], w / s_, 'REPLACE')
    md = body.modifiers.new("Armature", 'ARMATURE'); md.object = arm
    body.parent = arm


def skin_rigid(o, arm, spec):
    if spec == "MOUTH_SPLIT":
        gh = o.vertex_groups.new(name="head"); gj = o.vertex_groups.new(name="jaw")
        for v in o.data.vertices:
            t = min(1.0, max(0.0, (MOUTH_Z + 0.3 - HXi(v.co).z) / 0.6))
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


# ====================================================================== animasyon cekirdegi (dort ayak; parametreler isobu_actions.py)
REST = {}
TAIL_WRAP_W = (0.28, 0.3, 0.26, 0.1, 0.0, 0.0, 0.0, 0.0, 0.03, 0.03)   # v6 takla: kuyruk kabuk arkasindan donup karin altina yatar
REAR_TOL = 0.15          # arka etegin yere girme payi (m)


def pose_from(rig, o, t_sec):
    qx, qy, qz = S.qx, S.qy, S.qz
    R, Tr, Sc = {}, {}, {}
    g = lambda k, d=0.0: o.get(k, d)
    if g("free") > 0.5:
        # serbest (takla / ziplama / donus / cagirma): eski anlam - kalca basi etrafinda donus, hz tum govdeyi tasir
        q = qz(g("yaw")) @ qx(g("pitch")) @ qy(g("roll"))
        T = V(g("hx"), g("hy"), g("hz"))
    else:
        # v6 arka bacak yok: govde ARKA ETEK temas noktasi (PC) etrafinda doner; hz = on govdenin (omuz cizgisi) yukselip
        # alcalmasi (PC etrafinda burun egimi) -> arka yerde kalir, on kollar tasir
        PC = REST["rear_pc"]; lev = REST["rear_lev"]
        dp = math.degrees(math.asin(max(-0.9, min(0.9, g("hz") / lev))))
        q = qz(g("yaw")) @ qx(g("pitch") + dp) @ qy(g("roll"))
        h = rig.head["hips"]
        T = V(g("hx"), g("hy"), 0.0) + (PC - h) - q @ (PC - h)
    if g("noclamp") < 0.5 and "rear_pts" in REST:
        # arka etek yere en fazla REAR_TOL girer (yaninda / arkasinda donus egimi olursa govde o kadar kalkar)
        h = rig.head["hips"]; sp = rig.head["spine_01"]
        qs = qx(g("bend") * 0.3) @ qz(g("side") * 0.3)      # kabuk spine_01'e bagli: onun egimi de arka etegi oynatir
        dfc = 0.0
        for p in REST["rear_pts"]:
            zh = (h + q @ (p - h) + T).z
            zs = (h + q @ (sp + qs @ (p - sp) - h) + T).z
            dfc = max(dfc, p.z - REAR_TOL - min(zh, zs))
        T = T + V(0, 0, dfc)
    R["hips"] = q
    Tr["hips"] = T
    R["spine_01"] = qx(g("bend") * 0.3) @ qz(g("side") * 0.3)
    R["chest"] = qx(g("bend") * 0.3 + g("breathe") * 0.4) @ qz(g("side") * 0.3)
    bl = 1.0 + g("belly")
    Sc["belly"] = V(bl, bl, bl)
    rt = g("retract")        # 0..1: bas kabuga cekilir
    nk = g("neck"); ny = g("neck_yaw")
    R["neck_01"] = qx(nk * 0.5 - 6 * rt) @ qz(ny * 0.5)
    R["neck_02"] = qx(nk * 0.5 + 6 * rt) @ qz(ny * 0.5)
    if rt > 0:          # v6: retract 1..2 = takla icin bas kabugun icine derin cekilir
        # v6 duzeltme: Tr armatur uzayinda -> govde (kalca+omurga+gogus) donusuyle cevir; yoksa takla / ters donuste
        # (180 derece) bas kabuga girecegine ONE firliyordu
        Tr["neck_01"] = (R["hips"] @ R["spine_01"] @ R["chest"]) @ V(0, -9.0 * rt, -0.6 * rt)
    R["head"] = qx(g("head")) @ qz(g("head_yaw")) @ qy(g("head_roll"))
    R["jaw"] = qx(-g("jaw", 0.0))
    # kuyruklar: taban + yayilma + dalga (ikincil hareket benzetimi sonra)
    for t, sgn, ph0 in (("a", 1, 0.0), ("b", 0, 2.1), ("c", -1, 4.2)):
        ty = g("tail_yaw") + sgn * g("tail_spread"); tp = g("tail_pitch") + g("tp_" + t); tw_, tf = g("tail_wave", 3.0), g("tail_freq", 0.25)
        for k in range(N_TAIL):
            ph = 2 * math.pi * (tf * t_sec) - k * 0.6 + ph0
            R["tail_%s_%02d" % (t, k + 1)] = qz(ty / N_TAIL * (1.6 if k < 4 else 0.6) + tw_ * math.sin(ph) * (0.3 + k / N_TAIL)) @ \
                qx(-tp / N_TAIL * (1.6 if k < 4 else 0.6) - g("tail_curl") * (k / N_TAIL) - g("tail_bend") / N_TAIL - g("tail_wrap") * TAIL_WRAP_W[k] + 0.35 * tw_ * math.cos(ph * 0.7) * (k / N_TAIL))
    fol = g("follow")
    hip_off = V(g("hx"), g("hy"), g("hz")) * fol
    for s, sx in (("R", 1), ("L", -1)):
        R["clavicle." + s] = qy(-sx * g("shrug"))
        if g("fik_" + s, 1.0) > 0.5:
            tgt = REST["wrist." + s] + V(g("fx_" + s), g("fy_" + s), g("fz_" + s)) + hip_off
            # yere girme yok: bilek, pati egimi / parmak kivrimi ucu yerin altina indirmeyecek kadar yukarida (anahtar egrisi tasmasi dahil)
            tgt.z = max(tgt.z, REST["wrist." + s].z + clearance(rig, True, s, g("fp_" + s), g("ftoe_" + s)))
            rig.ik2(R, Tr, "upper_arm." + s, "forearm." + s, tgt, V(sx * 1.0, -0.2, 0.25))
            rig.orient(R, Tr, "hand." + s, qz(sx * g("fyaw_" + s)) @ qx(g("fp_" + s)))
        else:
            R["upper_arm." + s] = qx(g("ua_" + s)) @ qz(sx * g("uaz_" + s)) @ qy(sx * g("uay_" + s))
            R["forearm." + s] = qx(g("fa_" + s))
            R["hand." + s] = qx(g("fp_" + s))
        R["toe_f." + s] = qx(g("ftoe_" + s))
        # v6: arka "bacak" kemikleri yalniz sozlesme icin (agirliksiz, kabuk icinde): dinlenmede kalir, kalcayi izler
        for b in ("thigh.", "shin.", "foot.", "toe."):
            R[b + s] = Quaternion()
    return R, Tr, Sc


def chains():
    st, dm = TAIL_STIFF.get("v", (0.16, 0.85))
    return [(["tail_%s_%02d" % (t, k + 1) for k in range(N_TAIL)], st, dm) for t in TAILS]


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
                    # yere girmesin (kuyruklar yerde uzanir / surunur). v6: govde arka etek etrafinda burun kaldirinca kuyruk
                    # tabani asagi doner -> kuyruk her zaman yere yatar (summon gibi yer altindan cikista kapali)
                    if TAIL_STIFF.get("ground", True):
                        gz = TAIL_STIFF["gz"][f] if "gz" in TAIL_STIFF else 2.0
                        if pts[i].z < gz:
                            pts[i].z = gz
                    elif pts[i].z < 1.2 and des[i].z >= 1.0:
                        pts[i].z = max(pts[i].z, min(des[i].z, 2.0))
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
GEO = {}
FEET = (("RF", "hand.R", "toe_f.R"), ("LF", "hand.L", "toe_f.L"))      # v6: yalniz on kollar (arka bacak yok)
TAIL_STIFF = {}
FEET_LOG = {}
REAR_LOG = {}


def foot_heights(rig, frames):
    out = {k: [] for k, _, _ in FEET}
    for R, Tr, Sc in frames:
        M = rig.fk(R, Tr)
        for k, b, tb in FEET:
            ball = M[b] @ V(0, rig.len[b], 0)
            tip = M[tb] @ V(0, rig.len[tb], 0)
            out[k].append((round(ball.z - REST["ball_z." + b], 3), round(tip.z - REST["tip_z." + tb], 3)))
    return out


def rear_min(rig, frames):
    """her karede arka etek orneklerinin (kalca ile) en alt z'si (m, yer = 0)"""
    h = rig.head["hips"]; out = []
    for R, Tr, Sc in frames:
        q = R.get("hips", Quaternion()); T = Tr.get("hips", V(0, 0, 0))
        out.append(round(min((h + q @ (p - h) + T).z for p in REST["rear_pts"]), 3))
    return out


def run_spec(rig, arm, name, n, fn, loop=False, release=None, notes="", tail_stiff=None, tail_ground=True):
    act = G.new_action(arm, name, n - 1 if loop else n)
    frames = []; gzs = []
    gfx = GEO.get("ground_fix", {}).get(name, {})
    for f in (range(n) if loop else range(n + 1)):
        o = fn(f)
        gzs.append(o.get("tail_gz", 2.0))       # kuyruk yer siniri (takla gecisinde yuksek: dikey kuyruk ucu yere girmesin)
        # v6 olculen yere girme duzeltmesi (_tmp/isobu/v6/gfix.py, ag olcumu): serbestte tum govde, digerlerinde on govde kalkar
        gz = gfx.get(str(f), 0.0)
        if gz:
            o["hz"] = o.get("hz", 0.0) + gz
        frames.append(pose_from(rig, o, f / FPS))
    TAIL_STIFF["v"] = tail_stiff or (0.16, 0.85)
    TAIL_STIFF["ground"] = tail_ground; TAIL_STIFF["gz"] = gzs
    c0 = rig.clamps
    sim_and_key(rig, frames, loop)
    TAIL_STIFF.pop("v", None); TAIL_STIFF.pop("ground", None); TAIL_STIFF.pop("gz", None)
    G.finish_action(arm, act, loop)
    ACT_INFO[name] = {"frames": n, "sec": round(n / FPS, 3), "loop": loop}
    if release is not None:
        ACT_INFO[name]["release_frame"] = release
        ACT_INFO[name]["release_k"] = round(release / n, 3)
    if notes:
        ACT_INFO[name]["notes"] = notes
    ACT_INFO[name]["ik_clamps"] = rig.clamps - c0
    fh = foot_heights(rig, frames)
    ACT_INFO[name]["min_foot_z_m"] = round(min(min(a, b) for k in fh for a, b in fh[k]), 3)
    rm = rear_min(rig, frames)
    ACT_INFO[name]["rear_min_z_m"] = min(rm); ACT_INFO[name]["rear_max_z_m"] = max(rm)
    REAR_LOG[name] = rm
    FEET_LOG[name] = fh
    # kok sabit: root kemigi hic oynamaz (oyun kok hareketini verir)
    return frames, fh


def breath_fn(n, amp=1.0, cycles=1):
    def fn(f):
        b = math.sin(2 * math.pi * cycles * f / n)
        return {"breathe": 1.2 * amp * b, "hz": -0.18 * amp * (0.5 + 0.5 * b), "head": -1.0 * amp * b, "belly": 0.015 * amp * (0.5 + 0.5 * b)}
    return fn


def front(s, x, y, z, p=0.0):
    return {"fx_" + s: x, "fy_" + s: y, "fz_" + s: z, "fp_" + s: p}


def clearance(rig, fr, s, pt_, curl=0.0):
    qx = S.qx
    chain = ["hand." + s, "toe_f." + s] if fr else ["foot." + s, "toe." + s]
    q = qx(pt_)
    acc = V(0, 0, 0); rot = V(0, 0, 0); need = 0.0
    for b in chain:
        seg = rig.dir0[b] * rig.len[b]
        seg_r = q @ (qx(curl) @ seg) if b.startswith("toe") else q @ seg
        acc = acc + seg; rot = rot + seg_r
        need = max(need, acc.z - rot.z)
    return need


def gait(rig, arm, rep, name, n, a_half, stance, offs, lift_f, extra):
    """v6 iki kollu surunme: yalniz on kollar basar (offs: {"FR": faz, "FL": faz}); basan pati dunyada sabit (kok oyunda
    sabit hizla ileri = pati yerelde sabit hizla geri kayar). Arka etek + kuyruklar yerde surunur. extra(o, t, ph) govde
    hareketini verir; ph = her kol icin (faz 0..1, basma mi) bilgisi."""
    ss = S.ss
    T_ = n / FPS
    speed = 2 * a_half / (stance * T_)
    targets = []

    def fn(f):
        t = f / n
        o = {}
        tg = {}
        phs = {}
        for key, off in offs.items():
            s = key[1]
            p = (t - off) % 1.0
            if p < stance:
                k = p / stance
                yy = a_half - 2 * a_half * k; zz = 0.0; pt_ = 0.0
                phs[key] = ("st", k)
            else:
                k = (p - stance) / (1 - stance)
                yy = -a_half + 2 * a_half * ss(k)
                zz = lift_f * math.sin(math.pi * k) ** 0.8
                pt_ = -40 * math.sin(math.pi * min(1, k * 1.5)) if k < 0.66 else 8 * math.sin(math.pi * (k - 0.66) / 0.34)
                curl = -20 * math.sin(math.pi * min(1, k * 1.5)) if k < 0.66 else 0.0
                o["ftoe_" + s] = curl
                zz = max(zz, clearance(rig, True, s, pt_, curl) + 1.1 * math.sin(math.pi * k))   # pati hacmi yere degmesin
                phs[key] = ("sw", k)
            o.update(front(s, 0, yy, zz, pt_))
            tg[key] = REST["wrist." + s] + V(0, yy, zz)
        targets.append(tg)
        extra(o, t, phs)
        return o
    frames, fh = run_spec(rig, arm, name, n, fn, loop=True)
    err = 0.0; slip = 0.0; hst = 0.0
    prev = {}
    boneof = {"FR": "hand.R", "FL": "hand.L"}
    fkey = {"FR": "RF", "FL": "LF"}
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
    rep[name] = {"frames": n, "speed_mps": round(speed, 3), "stance_wrist_ik_err_m": round(err, 4),
                 "stance_world_slip_m_per_frame": round(slip, 4), "stance_paw_height_max_m": round(hst, 4),
                 "swing_paw_height_max_m": {k: round(max(a for a, b in v), 3) for k, v in fh.items()},
                 "min_paw_height_m": round(min(min(a, b) for v in fh.values() for a, b in v), 3),
                 "rear_min_z_m": ACT_INFO[name]["rear_min_z_m"], "rear_max_z_m": ACT_INFO[name]["rear_max_z_m"]}
    ACT_INFO[name]["root_speed_mps"] = round(speed, 3)
    ACT_INFO[name]["foot_slip"] = rep[name]
    FEET_LOG[name] = fh


def turn(rig, arm, rep, name, sgn):
    """yerinde donus: kok donusunu oyun verir (45 derece / 1.8 sn dogrusal) - basan ayaklar dunyada sabit"""
    ss = S.ss
    n = 54
    PSI = math.radians(45) * sgn
    # v6: yalniz iki on kol: donus yonundeki kol once; her kol 3 adim (adimlar ust uste binmez: biri hep basili)
    order = ["FR", "FL"] if sgn > 0 else ["FL", "FR"]
    wins = {k: [(0.02 + 0.16 * (i + 2 * j), 0.17 + 0.16 * (i + 2 * j)) for j in range(3)] for i, k in enumerate(order)}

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
        o = {"head_yaw": 14 * sgn * math.sin(math.pi * t), "neck_yaw": 10 * sgn * math.sin(math.pi * t), "side": 3 * sgn * math.sin(math.pi * t),
             "tail_wave": 4, "tail_freq": 0.6, "tail_yaw": -16 * sgn * math.sin(math.pi * t), "free": 1.0}
        ys = []
        for key in wins:
            s = key[1]; fr = key[0] == "F"
            rest = REST["wrist." + s]
            ph_ = phase(key, t)
            if ph_[0] == "st":
                pl = ph_[1]
                loc = rz(rest, pl - psi); yaw_ = pl - psi
            else:
                k, pl, a = ph_[1], ph_[2], ph_[3]
                l0 = rz(rest, pl - PSI * a)
                e = ss(k)
                loc = l0.lerp(rest, e) + V(0, 0, 3.4 * math.sin(math.pi * k))
                yaw_ = (pl - PSI * a) * (1 - e)
                o["fp_" + s] = -18 * math.sin(math.pi * k)
            ys.append(yaw_)
            d = loc - rest
            sx = 1 if s == "R" else -1
            o["fx_" + s] = d.x; o["fy_" + s] = d.y; o["fz_" + s] = d.z; o["fyaw_" + s] = math.degrees(yaw_) * sx
        # govde ayaklarin ortalama acisini izler (kok donerken kabuk adim adim doner; bacak boyu yetsin): donus kok ekseninde
        yb = sum(ys) / len(ys)
        o["yaw"] = math.degrees(yb)
        q = S.qz(o["yaw"]); h = rig.head["hips"]; Cp = V(0, 0, h.z)
        tr = Cp - h - q @ (Cp - h)
        o["hx"] = tr.x; o["hy"] = tr.y
        return o
    frames, fh = run_spec(rig, arm, name, n, fn, notes="yerinde donus: kok donusunu oyun verir (45 derece / 1.8 sn dogrusal); basan ayaklar dunyada sabit")
    slip = 0.0; prev = {}
    for f, (R, Tr, Sc) in enumerate(frames):
        M = rig.fk(R, Tr); psi = PSI * f / n
        for key in wins:
            bn = "hand." + key[1]
            w = rz(M[bn] @ V(0, rig.len[bn], 0), psi)
            st = phase(key, f / n)[0] == "st" and phase(key, (f + 1) / n)[0] == "st"
            if key in prev and prev[key][0] and st:
                slip = max(slip, (w - prev[key][1]).length)
            prev[key] = (st, w)
    rep[name] = {"stance_world_slip_m_per_frame": round(slip, 4), "rear_min_z_m": ACT_INFO[name]["rear_min_z_m"]}
    ACT_INFO[name]["foot_slip"] = rep[name]
    FEET_LOG[name] = fh


def KS(rig, arm, name, n, keys, release=None, notes="", breath=0.5, loop=False, **kw):
    fn = S.merge(breath_fn(n, breath), S.K(keys))
    return run_spec(rig, arm, name, n, fn, loop=loop, release=release, notes=notes, **kw)


def make_actions(arm, bdef):
    rig = S.Rig(arm, bdef)
    for s in ("R", "L"):
        REST["wrist." + s] = rig.head["hand." + s].copy()
    # v6 arka etek temas ornekleri (govde aginin dinlenme koselerinden, build icinde GEO'ya yazilir)
    REST["rear_pts"] = [V(*p) for p in GEO["rear_pts"]]
    REST["rear_pc"] = V(*GEO["rear_pc"])
    REST["rear_lev"] = rig.head["upper_arm.R"].y - REST["rear_pc"].y
    for k, b, tb in FEET:
        REST["ball_z." + b] = (rig.head[b] + rig.dir0[b] * rig.len[b]).z
        REST["tip_z." + tb] = (rig.head[tb] + rig.dir0[tb] * rig.len[tb]).z
    import importlib
    import isobu_actions
    importlib.reload(isobu_actions)
    rep = {}
    isobu_actions.ACTIONS(sys.modules[__name__], rig, arm, rep)
    with open(os.path.join(OUT_GLB, "isobu_feet.json"), "w", encoding="utf8") as fh_:
        json.dump({"note": "her kare [pati topu, parmak ucu] yerden yukseklik farki (m, dinlenmeye gore); basan ayakta 0 olmali",
                   "actions": FEET_LOG}, fh_)
    rep["ik_clamps"] = rig.clamps
    for pb in arm.pose.bones:
        pb.rotation_quaternion = Quaternion(); pb.location = V(0, 0, 0); pb.scale = V(1, 1, 1)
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
    hcol = bpy.data.collections.new("iso_high"); sc.collection.children.link(hcol)
    gcol = bpy.data.collections.new("isobu"); sc.collection.children.link(gcol)
    bdef = rig_def()
    import numpy as np
    gb = os.path.join(TMP, 'geo.blend'); gz = os.path.join(TMP, 'geo_maps.npz')
    if os.environ.get('ISO_REUSE') and os.path.exists(gb) and os.path.exists(gz):
        bpy.ops.wm.open_mainfile(filepath=gb)
        sc = bpy.context.scene; sc.render.fps = FPS
        hcol = bpy.data.collections["iso_high"]; gcol = bpy.data.collections["isobu"]
        for o in list(hcol.objects):
            if o.name != '_precut':
                bpy.data.objects.remove(o)
        parts = build_high(bdef, hcol)
        body = bpy.data.objects["Isobu_body"]
        bvh_pre = BVHTree.FromObject(bpy.data.objects['_precut'], bpy.context.evaluated_depsgraph_get())
        d = np.load(gz); geo = {k: d[k] for k in d.files}
    else:
        parts = build_high(bdef, hcol)
        print("ISO parts", len(parts))
        body, bvh_pre = make_body(parts, hcol, gcol)
        bpy.ops.wm.save_as_mainfile(filepath=gb)
        geo = S.bake_geo(body)
        np.savez(gz, **geo)
    mp = mouth_path(bvh_pre)
    tex = paint_body(geo, bdef, None, mp, parts)
    body.data.materials.clear(); body.data.materials.append(S.mat_img("M_isobu_body", tex))
    tails, tinfo = build_tails(gcol)
    face = build_face_parts(gcol, body, mp)
    arm = G.build_armature(bdef, gcol)
    arm.name = "Isobu_rig"; arm.data.name = "Isobu_rig"
    skin_body(body, arm, parts, bdef, mp)
    skin_tails(tails, arm, tinfo)
    for o, spec in face:
        skin_rigid(o, arm, spec)
    for o in list(hcol.objects):
        bpy.data.objects.remove(o)
    bpy.data.collections.remove(hcol)
    if os.environ.get('ISO_STOP') == 'model':
        bpy.ops.wm.save_as_mainfile(filepath=BLEND)
        print("ISO_MODEL_OK")
        return
    # kabuk olculeri (takla / ters inis aksiyonlari icin)
    c0 = V(0, -6, 14 + LIFT)
    zs_ = max(v.co.z for v in body.data.vertices if v.co.y < 20)
    rr_ = max(math.hypot(v.co.y - c0.y, v.co.z - c0.z) for v in body.data.vertices if v.co.z > DOME_CUT_Z - 4 and -48 < v.co.y < 32 and abs(v.co.x) < 32)
    # v6 arka etek temas ornekleri: govdenin arka yarisindaki en alt koseler (yer temasi / surunme olcumu)
    rv = [v.co.copy() for v in body.data.vertices if v.co.y < -8.0]
    zmin_r = min(p.z for p in rv)
    cand = sorted([p for p in rv if p.z < zmin_r + 2.5], key=lambda p: p.z)
    pts_ = []
    for p in cand:
        if all((p - q).length > 2.5 for q in pts_):
            pts_.append(p)
        if len(pts_) >= 48:
            break
    ctr = [p for p in rv if abs(p.x) < 4.0]
    pc_ = min(ctr, key=lambda p: p.z)
    GEO.update({"rear_pts": [[round(c, 3) for c in p] for p in pts_], "rear_pc": [0.0, round(pc_.y, 3), round(pc_.z, 3)], "rear_rest_min_z": round(zmin_r, 3)})
    print("ISO REAR", len(pts_), "zmin", round(zmin_r, 3), "pc", GEO["rear_pc"], "min_all", round(min(v.co.z for v in body.data.vertices), 3))
    GEO.update({"lift": LIFT, "rim_z": DOME_CUT_Z, "mouth_front": [round(c, 2) for c in HX((0, 43.5, 12.0))], "shell_top": zs_, "roll_r": rr_, "roll_lift": round(rr_ - c0.z + 0.3, 2), "chodan_land": round(zs_ - 2 * c0.z - 2.9, 2)})
    gf = os.path.join(TMP, "ground_fix.json")
    if os.path.exists(gf):
        GEO["ground_fix"] = json.load(open(gf, encoding="utf8"))
    print("ISO GEO", {k: v for k, v in GEO.items() if k != "ground_fix"}, "ground_fix" in GEO)
    rep = make_actions(arm, bdef)
    export(gcol)
    bpy.ops.wm.save_as_mainfile(filepath=BLEND)
    tris = {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in gcol.objects if o.type == 'MESH'}
    zh = max(v.co.z for v in body.data.vertices if abs(v.co.x) < 6 and v.co.y > 30)
    zs = max(v.co.z for v in body.data.vertices)
    info = {"height_head_top_m": round(zh, 2), "head_top_bone_m": round(bdef[[b[0] for b in bdef].index("head_top")][1].z, 2), "shell_top_m": round(zs, 2),
            "version": VER, "geo": GEO,
            "length_m": round(max(v.co.y for v in body.data.vertices) - min(v.co.y for v in tails.data.vertices), 1),
            "width_m": round(2 * max(abs(v.co.x) for v in body.data.vertices), 1),
            "axes": "Blender Z up / +Y front / +X right -> glTF +Y up / -Z front", "tris": tris, "total_tris": sum(tris.values()),
            "tail_len_m": {t: round(Curve(TAIL_PTS[t]).L, 2) for t in TAILS},
            "eye": "tek acik goz canavarin solunda (-X); sag goz (+X) kemik plakayla ortulu",
            "actions": ACT_INFO, "anim_report": rep,
            "attach": {"mouth": "mouth", "rider_head_top": "head_top", "jaw": "jaw", "paw_front_R": "hand.R", "paw_front_L": "hand.L",
                       "rear_support_R": "foot.R (v6: arka bacak yok; agirliksiz kemik, kabuk arkasi icinde)",
                       "rear_support_L": "foot.L (v6: arka bacak yok; agirliksiz kemik, kabuk arkasi icinde)", "belly": "belly", "chest": "chest", "hips": "hips",
                       "tail_a_tip": "tail_a_%02d" % N_TAIL, "tail_b_tip": "tail_b_%02d" % N_TAIL, "tail_c_tip": "tail_c_%02d" % N_TAIL},
            "bones": [b[0] for b in bdef]}
    with open(os.path.join(OUT_GLB, "isobu_info.json"), "w", encoding="utf8") as fh:
        json.dump(info, fh, indent=1, ensure_ascii=False)
    print("ISO_OK", GLB, tris, "total", sum(tris.values()))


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
        ramp.color_ramp.elements[0].position = 0.0; ramp.color_ramp.elements[0].color = (0.62, 0.60, 0.70, 1)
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
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs[0].default_value = (0.03, 0.025, 0.04, 1)
    nt.links.new(em.outputs[0], nt.nodes["Material Output"].inputs[0])
    for o in bpy.data.objects:
        if o.type != 'MESH' or o.name.startswith("_") or o.name in ("Isobu_mouth", "Isobu_eye"):
            continue
        th = 0.12 if o.name in ("Isobu_body", "Isobu_tails") else 0.04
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


def render(only=None):
    rel = {}
    try:
        _inf = json.load(open(os.path.join(OUT_GLB, "isobu_info.json"), encoding="utf8"))
        for _k, _v in _inf.get("actions", {}).items():
            if _v.get("release_frame") is not None:
                rel[_k] = int(_v["release_frame"])
    except Exception as _e:
        print("no info", _e)
    bpy.ops.wm.open_mainfile(filepath=BLEND)
    os.makedirs(REN, exist_ok=True)
    arm = bpy.data.objects["Isobu_rig"]
    if arm.animation_data:
        for t in arm.animation_data.nla_tracks:
            t.mute = True
    toonify()
    sc, co = G.render_setup()
    S.matte_ground()
    sc.render.resolution_x, sc.render.resolution_y = (960, 720)
    sc.eevee.taa_render_samples = 8
    P = lambda n: os.path.join(REN, n + ".png")
    shoot = G.shoot
    has_idle = "idle" in bpy.data.actions
    if only in (None, "views"):
        set_action(arm, "idle" if has_idle else None, 0)
        shoot(sc, co, P("front"), (0, 190, 30), (0, 0, 23), 35)
        shoot(sc, co, P("side"), (180, 0, 36), (0, -20, 20), 35)
        shoot(sc, co, P("back"), (60, -195, 66), (0, -20, 20), 35)
        shoot(sc, co, P("q34"), (-125, 135, 58), (0, -5, 22), 35)
        shoot(sc, co, P("q34_low"), (-82, 108, 10), (0, 10, 24), 30)
        shoot(sc, co, P("top"), (0, -10, 210), (0, -20, 0), 35)
        shoot(sc, co, P("under_q34"), (-62, 92, 5), (0, 4, 24), 26)          # v6: Isobu.png gibi alttan 3/4 (kirmizi alt govde)
        hc = bone_w(arm, "head_top") + V(0, 4, -5) * HS
        shoot(sc, co, P("head_front"), tuple(hc + V(0, 42, 0) * HS), tuple(hc), 50)
        shoot(sc, co, P("head_34"), tuple(hc + V(-28, 30, 6) * HS), tuple(hc), 50)
        shoot(sc, co, P("head_side"), tuple(hc + V(-40, 4, 3) * HS), tuple(hc + V(0, 0, 0)), 50)
        shoot(sc, co, P("head_low"), tuple(hc + V(-10, 32, -10) * HS), tuple(hc + V(0, 0, 1)), 45)
        if "roar" in bpy.data.actions:
            set_action(arm, "roar", rel.get("roar", 18) + 4)
            hm = bone_w(arm, "mouth")
            shoot(sc, co, P("mouth_open_close"), tuple(hm + V(-12, 32, 6) * HS), tuple(hm), 50)
        set_action(arm, None, 0)
        ec = bone_w(arm, "head_top") + V(EYE_X * EYE_SIDE, 5.0, EYE_Z - 20.4) * HS
        shoot(sc, co, P("eye_close"), tuple(ec + V(EYE_SIDE * 5, 12, 1.5) * HS), tuple(ec), 50)
    if only in (None, "anims") or (only and only.startswith("a:")):
        names = sorted(bpy.data.actions.keys())
        if only and only.startswith("a:"):
            names = only[2:].split(",")
        for name in names:
            act = bpy.data.actions[name]
            n = int(act.frame_range[1])
            fr = sorted(set([0, n // 5, 2 * n // 5, 3 * n // 5, 4 * n // 5, n]))
            ri = rel.get(name)
            if ri is not None and ri not in fr:
                fr = sorted(set(fr + [ri]))
            for f in fr:
                set_action(arm, name, f)
                if name in ("sk_shell_roll", "sk_chodan_koro", "leap", "summon"):
                    shoot(sc, co, P("a_%s_%03d" % (name, f)), (250, 50, 62), (0, -6, 34), 35)
                elif name in ("walk", "run", "stomp", "turn_l", "turn_r", "hit", "sk_kagenade"):
                    shoot(sc, co, P("a_%s_%03d" % (name, f)), (175, 40, 42), (0, -10, 22), 35)
                else:
                    shoot(sc, co, P("a_%s_%03d" % (name, f)), (-125, 135, 58), (0, -5, 22), 35)
    print("ISO_RENDER_OK")


# ====================================================================== sayfalar (PIL)
def compose():
    from PIL import Image, ImageDraw
    os.makedirs(SHOTS, exist_ok=True)
    info = json.load(open(os.path.join(OUT_GLB, "isobu_info.json"), encoding="utf8")) if os.path.exists(os.path.join(OUT_GLB, "isobu_info.json")) else {"actions": {}}

    def fit(p, w, h):
        im = Image.open(p).convert("RGB"); im.thumbnail((w, h))
        bg = Image.new("RGB", (w, h), (30, 30, 30)); bg.paste(im, ((w - im.width) // 2, (h - im.height) // 2))
        return bg

    def save(sh, name):
        out = os.path.join(SHOTS, name + ".png")
        sh.save(out)
        print("SHEET", out)

    def sheet(name, pairs, w=900, h=560):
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
    which = sys.argv[2] if len(sys.argv) > 2 else "all"
    if which in ("all", "model"):
        sheet("isobu_%s_karsilastirma_govde" % VER, [
            (F("crops/c_seishin_front.png"), R("front"), "onden: kemer kabuk, kirmizi pileli yaka, yana acik kalin on bacaklar (Seishin_Sekai)", "onden"),
            (F("vid/hi/rev_40.png"), R("q34_low"), "Storm onden-alt: dikenli kenar, yaka, dikenli bas (Storm Revolution)", "alt aci"),
            (F("crops/c_full_side.png"), R("side"), "yan: kubbe kabuk, yaka yelpazesi (Biju_full_transformation)", "yan"),
            (F("Isobu.png"), R("under_q34"), "alttan 3/4: kabuk kemeri altinda koyu kirmizi pileli gogus-karin, yanlardan iki kol (Isobu)", "alttan 3/4"),
            (F("Isobu_captured_by_Akatsuki.png"), R("q34"), "arka bacak YOK: kabuk arkasi yerde, kuyruklar arkadan (Isobu_captured_by_Akatsuki)", "3/4"),
            (F("vid/hi/rev_31.png"), R("back"), "arka: uc yassi bogumlu kuyruk yerde (Storm)", "arka 3/4"),
        ])
        sheet("isobu_%s_karsilastirma_yuz" % VER, [
            (F("Rin_and_Isobu.png"), R("head_front"), "onden: yildiz kemik tac, burun koprusu, tek acik goz, kapali sag goz", "bas onden"),
            (F("Isobu's_Tailed_Beast_Ball.png"), R("head_34"), "3/4: tac dikenleri, goz (Isobu's_Tailed_Beast_Ball)", "bas 3/4"),
            (F("crops/c_full_side.png"), R("head_side"), "yan: dikenli bas yakanin onunde", "bas yan"),
            (F("Isobu.png"), R("eye_close"), "goz: kirmizi, sari halka, siyah bebek (Isobu)", "goz yakin"),
            (F("crops/c_released.png"), R("mouth_open_close"), "agiz / cene dikenleri (Biju_released)", "kukreme agiz"),
        ])
        grid("isobu_%s_acilar" % VER, [(R(n), n) for n in ("front", "side", "back", "q34", "q34_low", "under_q34", "top", "head_front", "head_34", "head_side",
                                                             "head_low", "eye_close", "mouth_open_close")])
    if which in ("all", "anims"):
        names = sorted(info["actions"].keys())
        import glob as _g
        for i in range(0, len(names), 4):
            files = []
            for nm in names[i:i + 4]:
                a = info["actions"][nm]
                n = a["frames"]
                fr = sorted(int(os.path.basename(q)[len("a_%s_" % nm):-4]) for q in _g.glob(R("a_%s_[0-9][0-9][0-9]" % nm)))
                for f in fr:
                    files.append((R("a_%s_%03d" % (nm, f)), "%s kare %d/%d%s" % (nm, f, n, "  <- cikis %d" % a["release_frame"] if a.get("release_frame") is not None else "")))
            grid("isobu_%s_aksiyon_%02d" % (VER, i // 4 + 1), files, cols=7, w=340, h=255)


if __name__ == "__main__":
    if not HAVE_BPY:
        compose()
    else:
        argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["build"]
        if argv[0] == "build":
            build()
        elif argv[0] == "render":
            render(argv[1] if len(argv) > 1 else None)
