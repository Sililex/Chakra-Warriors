"""Chomei (Nanabi, Yedi Kuyruk) - kaynaktan, sifirdan Blender modeli + iskelet + aksiyonlar. Sablon: isobu.py / shukaku.py (yalniz altyapi).

Kaynaklar refs/bijuu/chomei/ (Narutopedia: Chomei, Chomei's_Bijudama, Chomei_being_extracted, Biju_full_transformation, Biju_released,
Tailed_Beast_Reunion, Seishin_Sekai, Young_Chomei, Fu's_Cocoon, Rinpungakure_no_Jutsu1) + vid/ (Storm Revolution + Storm 4 hareket seti).
Ortak tasarim (kaynak kirpimlari refs/bijuu/chomei/crops, piksel orani: govde eni = 2.8 x bas eni):
- ortada sovalye migferi gibi bas: onde 6 turuncu parlayan dikey yarikli siperlik (goz), ustunde kasli "^" sirt, altinda dikey
  cubuklu agiz izgarasi ve iki yanda asagi egik cene dislari
- bastan yukari uzun gergedan bocegi boynuzu: ucta iki yana kivrik catal (hilal), dibinde iki kucuk yan yuzgec
- basin iki yaninda iki dev omuz kubbesi (can gibi): ustlerinde yukari-disa kivrik boynuz, yuzeyde siralar halinde kisa koyu yariklar,
  alt-on agzi acik (ic karanlik)
- kubbelerin altindan alti ince bogumlu bocek bacagi (3 cift), uclarinda 3 kancali pence
- gogusten asagi uzun bogumlu karin: on (karin) yuzu acik bej, ust uste binen V (sevron) pullar; sirtta mavi-gri plakalar
- karin ucundan yelpaze gibi acilan 6 uzun kanat: kalin acik yesil-sari on damar, turuncu-kahve zar + koyu damar agi
  (Storm 4: dipte yesil, uca dogru turuncu) + 1 ince yesil kuyruk
- renk: mavi-gri zirh (anime gri-lavanta ile Storm 4 mavisi arasi), 2-3 ton + kir (Storm toon)
Calistir:  blender -b --python plan/blender/assets/chomei.py -- build      (model + aksiyon + glb + .blend)
           blender -b --python plan/blender/assets/chomei.py -- render [views|anims|a:ad1,ad2]
           python plan/blender/assets/chomei.py compose [model|anims]     (kaynak | model sayfalari, PIL)
Eksenler: Blender Z yukari, on +Y, sag +X -> glTF/Godot +Y yukari, on -Z. 1 birim = 1 m. Chomei her zaman ucar (havada asili durus).
"""
import math, os, sys, random, json

ROOT_DIR = r"D:\Naruto 3D Game"
TMP = os.path.join(ROOT_DIR, "_tmp", "chomei")
OUT_GLB = os.path.join(ROOT_DIR, "_tmp", "assets", "glb", "chomei")
SHOTS = os.path.join(ROOT_DIR, "Ekran görüntüleri", "2026-12-17", "chomei")
REFS = os.path.join(ROOT_DIR, "refs", "bijuu", "chomei")
REN = os.path.join(TMP, "render")
BLEND = os.path.join(OUT_GLB, "chomei.blend")
GLB = os.path.join(OUT_GLB, "chomei.glb")
TEX = 2048
FPS = 30
VER = os.environ.get("CHO_VER", "v1")

# renkler (sRGB): anime (gri-lavanta-mavi) + Storm 4 (mavi) ortasi, hafif camgobegi
C_BASE = (0.46, 0.55, 0.66)
C_LIGHT = (0.60, 0.69, 0.79)
C_SHADE = (0.33, 0.40, 0.52)
C_LINE = (0.11, 0.13, 0.20)
C_IN = (0.17, 0.19, 0.27)
C_DIRT = (0.38, 0.39, 0.40)
C_BELLY = (0.75, 0.74, 0.62)
C_BELLY_S = (0.59, 0.59, 0.50)
C_EYE = (1.0, 0.55, 0.12)
C_TEETH = (0.60, 0.67, 0.77)
C_MOUTH = (0.06, 0.06, 0.10)
C_COSTA = (0.82, 0.90, 0.55)
C_COSTA_S = (0.56, 0.72, 0.40)

# ---- olculer (m). on +Y. Bas eni 9.4 m (rx 4.7); govde (kubbe disi-disi) 27.4 m
HEAD_C = (0.0, 5.0, 36.0)
HEAD_R = (4.7, 5.0, 5.8)
VIS_Z = 37.7                     # siperlik (goz) yuksekligi
VIS_HX = 3.5                     # siperlik yari eni
VIS_HZ = 0.95
MOUTH_Z = 33.0                   # agiz cizgisi (ust izgara | alt cene)
MOUTH_HX = 2.9
DOME_C = ((7.6, -1.0, 35.0), (-7.6, -1.0, 35.0))
DOME_R = (6.2, 6.9, 5.8)
THX_C = (0.0, -1.5, 31.5)
C0 = (0.0, 0.0, 33.0)            # govde donme merkezi
ABD_PTS = [(0, -1.0, 30.5), (0, -3.0, 25.5), (0, -5.6, 20.6), (0, -9.2, 16.2), (0, -13.6, 12.7), (0, -18.6, 10.2), (0, -23.0, 9.2)]
ABD_RAD = [(5.0, 4.5), (5.4, 4.8), (5.1, 4.6), (4.4, 4.0), (3.6, 3.3), (2.7, 2.5), (1.9, 1.8)]
N_ABD = 6
TAIL_PTS = [(0, -23.0, 9.2), (0, -30.0, 7.6), (0.6, -38.0, 7.0), (2.2, -47.0, 7.2), (5.0, -56.0, 8.4), (9.0, -63.0, 10.6), (14.0, -67.5, 14.0), (18.5, -67.0, 18.5), (20.5, -62.5, 22.0)]
N_TAIL = 12
TAIL_SEG = 5.2              # kuyruk bogum boyu (m): kalin, bogumlu, kanat boyunda tek kuyruk
N_WSEG = 4
WING_ROOT = (0.0, -21.0, 9.8)
# kanat: (ad, oyun kuyruk adi, yan, yon, boy). yon dinlenmede (havada yelpaze acik)
WINGS = [("wing_a", "tail_b", 1, (0.22, -0.62, 0.75), 74.0), ("wing_b", "tail_c", 1, (0.66, -0.55, 0.52), 76.0), ("wing_c", "tail_d", 1, (0.95, 0.05, 0.30), 66.0),
         ("wing_d", "tail_e", -1, (-0.22, -0.62, 0.75), 74.0), ("wing_e", "tail_f", -1, (-0.66, -0.55, 0.52), 76.0), ("wing_f", "tail_g", -1, (-0.95, 0.05, 0.30), 66.0)]
# kanatlar ayni duzlemde degil: arkadan 16 / 52 / 72 derece, ustten 20 / 50 / 92 derece -> her acidan 6 ayri kanat + 1 kuyruk = 7
WING_WK = (1.0, 0.95, 0.85)       # ust / orta / alt kanat en carpani (alt kanat dar: zar yere sarkmasin)
FAN_N = (0.0, 0.95, 0.30)
WING_W = 8.2
# bacaklar (sag taraf, +X): kok, diz, bilek, tarsus ucu
LEGS = {"F": ("upper_arm", "forearm", "hand", [(5.2, 4.0, 31.5), (13.6, 10.2, 34.0), (16.6, 14.8, 25.0), (16.0, 17.2, 20.0)]),
        "M": ("leg_mid_upper", "leg_mid_lower", "leg_mid_foot", [(6.2, 0.5, 30.5), (15.6, 2.7, 31.2), (19.0, 5.4, 21.0), (18.5, 7.2, 16.0)]),
        "H": ("thigh", "shin", "foot", [(5.5, -3.0, 30.0), (14.2, -5.4, 27.8), (16.4, -3.2, 17.8), (15.4, -1.4, 12.8)])}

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


def wing_frame(d):
    """kanat dinlenme cercevesi: d (boy), w (en: on damardan arka kenara, asagi), n (zar normali)"""
    d = V(*d).normalized()
    w = V(*FAN_N).normalized().cross(d).normalized()
    if w.z > 0:
        w = -w
    n = d.cross(w).normalized()
    return d, w, n


def wing_width(u):
    a, b = 0.8, 0.6
    pk = (a / (a + b)) ** a * (b / (a + b)) ** b
    return 0.9 * (1 - u) ** 2 + WING_W * (max(u, 0) ** a) * (max(1 - u, 0) ** b) / pk


def wing_root(k):
    sx = WINGS[k][2]
    j = k % 3
    return V(WING_ROOT[0] + sx * (0.9 + 0.5 * j), WING_ROOT[1] - 0.4 * j, WING_ROOT[2] + 0.9 - 0.7 * j)


# ====================================================================== iskelet (dinlenme, on +Y, sag +X)
def rig_def():
    hz = HEAD_C[2]
    B = [("root", V(0, 0, 0), V(0, 4, 0), None),
         ("hips", V(0, -1.5, 29.5), V(0, -1.0, 33.0), "root"),
         ("spine_01", V(0, -1.0, 33.0), V(0, -0.5, 36.0), "hips"),
         ("spine_02", V(0, -0.5, 36.0), V(0, 0.0, 38.5), "spine_01"),
         ("chest", V(0, 0.0, 38.5), V(0, 0.5, 41.0), "spine_02"),
         ("neck_01", V(0, 1.0, 34.0), V(0, 3.5, 35.2), "spine_02"),
         ("head", V(0, 3.5, 35.2), V(0, 3.5, 41.0), "neck_01"),
         ("jaw", V(0, 4.8, 33.2), V(0, 9.8, 32.6), "head"),
         ("mouth", V(0, 10.6, 33.0), V(0, 12.6, 33.0), "head"),
         ("head_top", V(0, 5.6, hz + HEAD_R[2] - 0.15), V(0, 5.6, hz + HEAD_R[2] + 1.35), "head"),
         ("horn_tip", V(0, 3.9, 55.0), V(0, 4.0, 57.5), "head")]
    # karin zinciri (hips'ten asagi-geri); belly: karin ust-on sisme kemigi
    c = Curve(ABD_PTS)
    prev = "hips"
    for k in range(N_ABD):
        nm = "abd_%02d" % (k + 1)
        B.append((nm, c.at(c.L * k / N_ABD), c.at(c.L * (k + 1) / N_ABD), prev)); prev = nm
    B.append(("belly", c.at(c.L * 0.12) + V(0, 2.2, 0), c.at(c.L * 0.36) + V(0, 2.2, 0), "abd_01"))
    # kuyruk
    ct = Curve(TAIL_PTS)
    prev = "abd_%02d" % N_ABD
    for k in range(N_TAIL):
        nm = "tail_a_%02d" % (k + 1)
        B.append((nm, ct.at(ct.L * k / N_TAIL), ct.at(ct.L * (k + 1) / N_TAIL), prev)); prev = nm
    # kanatlar: wing_x = mentese (kendi kemigi) -> tail_y_01..04 zar zinciri (oyunun kuyruk sistemi bulsun)
    for k, (wn, tn, sx, d, L) in enumerate(WINGS):
        r0 = wing_root(k)
        dd, w, n = wing_frame(d)
        B.append((wn, r0, r0 + dd * 2.0, "abd_%02d" % N_ABD))
        prev = wn
        for j in range(N_WSEG):
            a = r0 + dd * (L * j / N_WSEG); b = r0 + dd * (L * (j + 1) / N_WSEG)
            nm = "%s_%02d" % (tn, j + 1)
            B.append((nm, a, b, prev)); prev = nm
    for s, sx in (("R", 1), ("L", -1)):
        def X(p):
            return V(p[0] * sx, p[1], p[2])
        for key, (b1, b2, b3, pts) in LEGS.items():
            B += [(b1 + "." + s, X(pts[0]), X(pts[1]), "spine_01"),
                  (b2 + "." + s, X(pts[1]), X(pts[2]), b1 + "." + s),
                  (b3 + "." + s, X(pts[2]), X(pts[3]), b2 + "." + s)]
    return B


# ====================================================================== yuksek parcalar
def spike(name, base, d, L, w, th, col, ref=None, bend=None, sink=1.0, ring=12):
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
    tub = G.tube; ell = G.ellipsoid

    def add(o, bones, fall=3.0):
        parts.append((o, bones, fall))
        return o
    hc = V(*HEAD_C)
    # --- bas (migfer): yukari sivrilen yumurta, onu basik, alti hafif dar (bascinet)
    head = ell("hp_head", hc, HEAD_R, col=col, seg=64)
    for v in head.data.vertices:
        p = v.co - hc
        up = max(0.0, p.z) / HEAD_R[2]
        k = 1.0 - 0.22 * up ** 1.6                      # tepeye dogru daralir (sivri migfer)
        p.x *= k; p.y *= 1.0 - 0.10 * up ** 1.4
        if p.y > 2.6:
            p.y = 2.6 + (p.y - 2.6) * 0.55              # on yuz basik (siperlik yuzeyi)
        if p.z < -2.0:
            p.x *= 1.0 - 0.18 * min(1.0, (-p.z - 2.0) / 3.5)
        v.co = hc + p
    add(head, ["head"], 3.0)
    # kas cikintisi: siperligin ustunde, ortada asagi inen "^" (ofkeli bakis: ortada alcak)
    for sx in (1, -1):
        add(tub("hp_brow%d" % sx, [V(0.0, 8.45, VIS_Z + 1.12), V(sx * 1.8, 8.25, VIS_Z + 1.28), V(sx * 3.4, 7.5, VIS_Z + 1.38), V(sx * 4.3, 6.2, VIS_Z + 1.2)],
                [(0.42, 0.34), (0.45, 0.36), (0.42, 0.34), (0.32, 0.28)], ref=V(0, 0, 1), ring=14, sub=3, col=col, cap0=0.5, cap1=0.5), ["head"], 3.0)
        # "^" sirtlari: boynuz dibinden siperlik koselerine
        add(tub("hp_crest%d" % sx, [V(0, 6.2, 41.6), V(sx * 1.4, 7.6, 40.4), V(sx * 2.9, 8.2, 39.3)],
                [(0.45, 0.35), (0.42, 0.33), (0.35, 0.28)], ref=V(0, 1, 0), ring=12, sub=3, col=col, cap0=0.5, cap1=0.5), ["head"], 3.0)
    # orta dikey sirt (alindan boynuza)
    add(tub("hp_ridge", [V(0, 8.4, VIS_Z + 1.2), V(0, 7.4, 40.4), V(0, 5.6, 42.2), V(0, 3.6, 43.2)],
            [(0.5, 0.45), (0.55, 0.5), (0.8, 0.7), (1.2, 1.0)], ref=V(1, 0, 0), ring=14, sub=3, col=col, cap0=0.5, cap1=0.5), ["head"], 3.0)
    # burun plakasi (siperlik alti) + agiz izgarasi plakasi (ust) + alt cene (jaw)
    add(ell("hp_nose", V(0, 8.0, 35.0), (2.6, 1.5, 1.4), col=col, seg=24), ["head"], 3.0)
    add(ell("hp_jawplate", V(0, 7.6, 31.7), (3.1, 2.4, 1.6), col=col, seg=28), ["jaw"], 2.0)
    add(ell("hp_chin", V(0, 6.0, 30.6), (2.6, 2.6, 1.3), col=col, seg=24), ["jaw"], 2.0)
    for sx in (1, -1):
        # cene dislari (mandibula): alt yanlardan asagi-ice kivrik
        add(tub("hp_mand%d" % sx, [V(sx * 2.7, 7.4, 31.6), V(sx * 2.6, 8.6, 29.9), V(sx * 1.9, 9.1, 28.4), V(sx * 1.0, 8.7, 27.6)],
                [(0.75, 0.6), (0.6, 0.5), (0.38, 0.32), (0.06, 0.06)], ref=V(1, 0, 0), ring=12, sub=3, col=col, cap0=0.5, cap1=0.2), ["jaw"], 2.0)
        # yanak / kulak plakasi (migfer yanlari)
        add(ell("hp_cheek%d" % sx, V(sx * 4.0, 4.6, 34.0), (1.4, 3.0, 2.6), col=col, seg=24), ["head"], 3.0)
    # boyun: migfer altindan gogse
    add(tub("hp_neck", [V(0, 0.0, 32.0), V(0, 2.4, 33.0), V(0, 4.0, 33.6)], [(3.6, 3.2), (3.4, 3.0), (3.0, 2.8)], ring=24, col=col),
        ["spine_02", "neck_01", "head"], 2.5)
    # --- boynuz: genis dip, yukari hafif geri sonra one, ucta hilal catal; dipte iki yan yuzgec
    add(tub("hp_horn", [V(0, 3.4, 40.8), V(0, 2.8, 45.5), V(0, 3.0, 50.0), V(0, 3.7, 54.0), V(0, 3.9, 55.2)],
            [(2.2, 2.0), (1.55, 1.5), (1.2, 1.15), (1.0, 0.95), (0.95, 0.9)], ref=V(1, 0, 0), ring=20, sub=4, col=col, cap0=0.5, cap1=0.4), ["head"], 3.0)
    for sx in (1, -1):
        add(tub("hp_fork%d" % sx, [V(0, 3.8, 54.4), V(sx * 1.5, 3.95, 55.9), V(sx * 2.9, 4.1, 56.6), V(sx * 3.7, 4.0, 58.2), V(sx * 3.6, 3.9, 59.6)],
                [(0.95, 0.85), (0.8, 0.75), (0.6, 0.58), (0.38, 0.38), (0.08, 0.08)], ref=V(0, 1, 0), ring=14, sub=3, col=col, cap0=0.5, cap1=0.2), ["head"], 3.0)
        add(spike("hp_fin%d" % sx, V(sx * 1.2, 2.9, 44.4), V(sx * 1.0, -0.15, 0.55), 2.8, 0.75, 0.45, col, ref=V(0, 1, 0), bend=V(0, 0, 0.6), sink=0.6, ring=10),
            ["head"], 3.0)
    # --- omuz kubbeleri: kalin kabuk (dis - ic), alt-on-dis agzi acik; tepede boynuz
    for i, sx in enumerate((1, -1)):
        dc = V(*DOME_C[i])
        bm = bmesh.new()
        for scale_, flip in ((1.0, False), (0.84, True)):
            tmp = bmesh.new()
            bmesh.ops.create_uvsphere(tmp, u_segments=72, v_segments=36, radius=1.0)
            for v in tmp.verts:
                p = v.co
                q = V(p.x * DOME_R[0] * scale_, p.y * DOME_R[1] * scale_, p.z * DOME_R[2] * scale_)
                # can bicimi: alt kenar disa acilir, tepe biraz sivri
                if q.z < 0:
                    fl = 1.0 + 0.10 * min(1.0, -q.z / DOME_R[2])
                    q.x *= fl; q.y *= fl
                else:
                    q.x *= 1.0 - 0.10 * (q.z / DOME_R[2]) ** 2; q.y *= 1.0 - 0.10 * (q.z / DOME_R[2]) ** 2
                v.co = dc + q
            if flip:
                for f in tmp.faces:
                    f.normal_flip()
            me = bpy.data.meshes.new("_t"); tmp.to_mesh(me); tmp.free()
            bm.from_mesh(me); bpy.data.meshes.remove(me)
        o = G.obj_from_bm("hp_dome%d" % sx, bm, (), col)
        # alt-on-dis agiz: duzlemle kes
        nc = V(sx * 0.42, 0.50, -0.76).normalized()
        bpy.ops.mesh.primitive_cube_add(size=1, location=dc + nc * (0.30 * DOME_R[0] + 30.0))
        cb = bpy.context.object; cb.scale = (60, 60, 60)
        cb.rotation_euler = V(0, 0, 1).rotation_difference(nc).to_euler()
        md = o.modifiers.new("b", 'BOOLEAN'); md.object = cb; md.operation = 'DIFFERENCE'; md.solver = 'EXACT'
        G.apply_mods(o)
        bpy.data.objects.remove(cb)
        add(o, ["chest", "spine_02"], 3.0)
        # agiz kenari kalin bant (kesik kenari yuvarlatir)
        # kubbe boynuzu: tepe-dis, yukari-disa, uc ice kivrik
        hb = dc + V(sx * 2.6, -0.6, DOME_R[2] * 0.86)
        add(tub("hp_dhorn%d" % sx, [hb - V(0, 0, 1.2), hb + V(sx * 1.2, -0.3, 2.6), hb + V(sx * 1.9, -0.5, 5.2), hb + V(sx * 1.4, -0.4, 7.4), hb + V(sx * 0.6, -0.2, 8.4)],
                [(1.7, 1.5), (1.25, 1.15), (0.8, 0.75), (0.4, 0.4), (0.07, 0.07)], ref=V(0, 1, 0), ring=14, sub=3, col=col, cap0=0.5, cap1=0.2),
            ["chest"], 3.0)
    # --- gogus / orta govde (kubbelerin arasi ve alti), sirt plakasi
    add(ell("hp_thorax", V(*THX_C), (6.0, 6.4, 5.0), col=col, seg=48), ["spine_01", "hips", "spine_02"], 3.0)
    add(ell("hp_back", V(0, -4.0, 36.0), (5.2, 4.2, 5.0), col=col, seg=40), ["spine_02", "chest"], 3.0)
    add(ell("hp_vent", V(0, 2.5, 29.8), (3.6, 3.0, 2.4), col=col, seg=32), ["spine_01", "hips"], 3.0)
    # --- karin: bogumlu (her bogum onde kalin, arkaya incelir - ust uste binen plakalar)
    c = Curve(ABD_PTS)
    seg_len = c.L / 10.0
    pts = []; rads = []
    ns = 60
    for i in range(ns + 1):
        s = c.L * i / ns
        k = s / c.L
        j = min(len(ABD_RAD) - 2, int(k * (len(ABD_RAD) - 1)))
        t = k * (len(ABD_RAD) - 1) - j
        rx = ABD_RAD[j][0] * (1 - t) + ABD_RAD[j + 1][0] * t
        ry = ABD_RAD[j][1] * (1 - t) + ABD_RAD[j + 1][1] * t
        ph = (s / seg_len) % 1.0
        pl = 1.0 + 0.07 * (1 - ph) ** 1.5 - 0.04 * (ph > 0.93)
        pts.append(c.at(s)); rads.append((rx * pl, ry * pl))
    abd = G.tube("hp_abd", pts, rads, ref=V(1, 0, 0), ring=40, sub=1, col=col, cap0=0.6, cap1=0.8)
    add(abd, ["hips"] + ["abd_%02d" % (k + 1) for k in range(N_ABD)], 2.0)
    # --- bacaklar: bogumlu ince bocek bacagi + eklem topuzlari + 3 kancali pence
    for s, sx in (("R", 1), ("L", -1)):
        for key, (b1, b2, b3, _) in LEGS.items():
            n1, n2, n3 = b1 + "." + s, b2 + "." + s, b3 + "." + s
            a, b_ = H(n1), T(n1); d = (b_ - a).normalized()
            add(ell("hp_coxa%s%s" % (key, s), a, (1.6, 1.6, 1.5), col=col, seg=20), [n1, "spine_01"], 1.5)
            add(tub("hp_fem%s%s" % (key, s), [a - d * 0.4, a + (b_ - a) * 0.5, b_ + d * 0.2], [(0.82, 0.74), (0.72, 0.64), (0.62, 0.56)], ref=V(0, 0, 1), ring=14, col=col),
                [n1], 2.0)
            add(ell("hp_knee%s%s" % (key, s), b_, (0.9, 0.9, 0.9), col=col, seg=18), [n1, n2], 1.0)
            a, b_ = H(n2), T(n2); d = (b_ - a).normalized()
            add(tub("hp_tib%s%s" % (key, s), [a, a + (b_ - a) * 0.5, b_ + d * 0.1], [(0.62, 0.58), (0.54, 0.5), (0.46, 0.42)], ref=V(1, 0, 0), ring=12, col=col),
                [n2], 2.0)
            add(ell("hp_ank%s%s" % (key, s), b_, (0.62, 0.62, 0.62), col=col, seg=16), [n2, n3], 1.0)
            a, b_ = H(n3), T(n3); d = (b_ - a).normalized()
            # tarsus: iki kisa bogum
            mid = a + (b_ - a) * 0.5
            add(tub("hp_tar1%s%s" % (key, s), [a, mid], [(0.48, 0.45), (0.4, 0.37)], ref=V(1, 0, 0), ring=10, sub=2, col=col, cap0=0.6, cap1=0.6), [n3], 1.0)
            add(tub("hp_tar2%s%s" % (key, s), [mid + d * 0.15, b_], [(0.42, 0.39), (0.34, 0.32)], ref=V(1, 0, 0), ring=10, sub=2, col=col, cap0=0.6, cap1=0.6), [n3], 1.0)
            # 3 kancali pence: ileri-asagi kivrik (anime: uzun ince kancalar)
            fw = V(0, 1, 0) - d * d.y; fw = fw.normalized() if fw.length > 1e-3 else V(0, 1, 0)
            side = d.cross(fw).normalized()
            for ci, (sa, ln) in enumerate(((-0.55, 4.6), (0.0, 5.6), (0.55, 4.4))):
                dd = (d * 0.75 + side * sa * 0.6 + fw * 0.35).normalized()
                hook = (fw * 0.9 - d * 0.3).normalized()
                p0 = b_ - d * 0.1
                pp = [p0, p0 + dd * ln * 0.45, p0 + dd * ln * 0.85 + hook * 0.6, p0 + dd * ln * 0.95 + hook * 1.6]
                add(tub("hp_claw%d%s%s" % (ci, key, s), pp, [(0.32, 0.28), (0.26, 0.23), (0.16, 0.14), (0.04, 0.04)], ref=side, ring=8, sub=3, col=col,
                        cap0=0.5, cap1=0.2), [n3], 1.0)
    return parts


# ====================================================================== govde birlesimi + agiz / siperlik kesigi
def face_ray(bvh, x, z, y0=30.0):
    h = bvh.ray_cast(V(x, y0, z), V(0, -1, 0), 60)
    return (h[0], h[1].normalized()) if h[0] is not None else (None, None)


def make_body(parts, hcol, gcol):
    bm = bmesh.new()
    for o, _, _ in parts:
        bm.from_mesh(o.data)
    uni = G.obj_from_bm("cho_union", bm, (), hcol)
    mr = uni.modifiers.new("rm", 'REMESH'); mr.mode = 'VOXEL'; mr.voxel_size = 0.17; mr.adaptivity = 0.0
    ms = uni.modifiers.new("sm", 'SMOOTH'); ms.factor = 0.5; ms.iterations = 2
    G.apply_mods(uni)
    print('CHO remesh tris', len(uni.data.polygons))
    bvh_pre = BVHTree.FromObject(uni, bpy.context.evaluated_depsgraph_get())
    pc = bpy.data.objects.new('_precut', uni.data.copy()); hcol.objects.link(pc)
    # kesiciler: siperlik oyugu (yuzeyi izleyen yatay tup) + agiz yarigi + agiz bosluk
    bmc = bmesh.new()
    vis = []
    for i in range(15):
        x = -VIS_HX + 2 * VIS_HX * i / 14
        p, n = face_ray(bvh_pre, x, VIS_Z)
        vis.append(p - n * 0.55)
    cut = G.tube("cut_vis", vis, [(VIS_HZ, 1.25)] * len(vis), ref=V(0, 0, 1), ring=20, sub=2, col=hcol, cap0=0.9, cap1=0.9)
    bmc.from_mesh(cut.data); bpy.data.objects.remove(cut)
    mth = []
    for i in range(13):
        x = -MOUTH_HX + 2 * MOUTH_HX * i / 12
        p, n = face_ray(bvh_pre, x, MOUTH_Z)
        mth.append(p - n * 1.0)
    rads = [(0.30 * (1 - abs(-1 + 2 * i / 12) ** 4) + 0.08, 2.2) for i in range(13)]
    cut = G.tube("cut_mouth", mth, rads, ref=V(0, 0, 1), ring=16, sub=2, col=hcol, cap0=0.9, cap1=0.9)
    bmc.from_mesh(cut.data); bpy.data.objects.remove(cut)
    cav = G.ellipsoid("cut_cav", V(0, 6.6, MOUTH_Z), (MOUTH_HX - 0.2, 2.4, 0.75), seg=32, col=hcol)
    bmc.from_mesh(cav.data); bpy.data.objects.remove(cav)
    cut = G.obj_from_bm("cut_all", bmc, (), hcol)
    mc = cut.modifiers.new('rm', 'REMESH'); mc.mode = 'VOXEL'; mc.voxel_size = 0.08
    G.apply_mods(cut)
    md = uni.modifiers.new("b", 'BOOLEAN'); md.object = cut; md.operation = 'DIFFERENCE'; md.solver = 'EXACT'
    G.apply_mods(uni)
    bpy.data.objects.remove(cut)
    bmn = bmesh.new(); bmn.from_mesh(uni.data)
    bmesh.ops.recalc_face_normals(bmn, faces=bmn.faces); bmn.to_mesh(uni.data); bmn.free()
    nt = sum(len(p.vertices) - 2 for p in uni.data.polygons)
    body = bpy.data.objects.new("Chomei_body", uni.data.copy()); gcol.objects.link(body)
    # yuz (siperlik, agiz, pence) ayrintisi korunur
    vgd = body.vertex_groups.new(name="dec")
    for v in body.data.vertices:
        c = v.co
        face = c.y > 5.5 and 27.0 < c.z < 41.0 and abs(c.x) < 5.5
        vgd.add([v.index], 0.0 if face else 1.0, 'REPLACE')
    md = body.modifiers.new("dec", 'DECIMATE'); md.ratio = 78000.0 / nt; md.use_symmetry = False
    md.vertex_group = "dec"; md.vertex_group_factor = 1000.0
    body.modifiers.new("tri", 'TRIANGULATE')
    G.apply_mods(body)
    body.vertex_groups.remove(body.vertex_groups["dec"])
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
    print("CHO body tris", len(body.data.polygons))
    return body, bvh_pre


# ====================================================================== boyama (govde)
def paint_body(geo):
    import numpy as np
    pos, nrm, ao = geo["pos"], geo["nrm"], geo["ao"]
    valid = pos[..., 0] > -9000
    pt = S.Painter(pos, nrm, valid)
    P, Nn = pt.P, pt.N
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    xa = np.abs(x)
    vnoise = S.vnoise
    rnd = random.Random(17)
    hc = np.array(HEAD_C)
    eh = np.sqrt(((x - hc[0]) / HEAD_R[0]) ** 2 + ((y - hc[1]) / HEAD_R[1]) ** 2 + ((z - hc[2]) / HEAD_R[2]) ** 2)
    head_zone = ((eh < 1.35) & (z > 27.0) & (y > 1.5)) | ((z > 40.5) & (xa < 4.5) & (y > -1.0) & (y < 9.0))
    # kubbeler (yerel koordinat)
    dsx = np.where(x >= 0, 1.0, -1.0)
    dcx = DOME_C[0][0] * dsx
    lx, ly, lz = (x - dcx) / DOME_R[0], (y - DOME_C[0][1]) / DOME_R[1], (z - DOME_C[0][2]) / DOME_R[2]
    dr = np.sqrt(lx ** 2 + ly ** 2 + lz ** 2)
    dome = (dr < 1.25) & (dr > 0.6) & (xa > 2.5) & ~head_zone & (z > 28.0)
    dome_in = dome & (dr < 0.95)
    # karin: egriye uzaklik
    c = Curve(ABD_PTS, sub=12)
    CP = np.array([[q.x, q.y, q.z] for q in c.P]); CS = np.array(c.S)
    best = np.full(len(P), 1e9); bs = np.zeros(len(P)); bi = np.zeros(len(P), dtype=int); foot = np.zeros((len(P), 3))
    for i in range(len(CP) - 1):
        a_, d_ = CP[i], CP[i + 1] - CP[i]
        l2 = float(d_ @ d_)
        t_ = np.clip((P - a_) @ d_ / l2, 0, 1)
        q_ = a_ + t_[:, None] * d_
        dd = np.sum((P - q_) ** 2, axis=1)
        m = dd < best
        best = np.where(m, dd, best); bs = np.where(m, CS[i] + t_ * math.sqrt(l2), bs); bi = np.where(m, i, bi)
        foot = np.where(m[:, None], q_, foot)
    best = np.sqrt(best)
    TG = np.zeros_like(CP)
    TG[:-1] = CP[1:] - CP[:-1]; TG[-1] = CP[-1] - CP[-2]
    TG /= np.linalg.norm(TG, axis=1, keepdims=True)
    tg = TG[bi]
    # karin on yuzu: egrinin yz duzleminde ileri (+y) dik
    fwd = np.stack([np.zeros(len(P)), tg[:, 2], -tg[:, 1]], 1)
    fwd *= np.where(fwd[:, 1:2] < 0, -1.0, 1.0)
    abd = (best < 6.8) & (z < 30.5) & ~head_zone & ~dome & (y < 2.0)
    rel = P - foot
    lat = np.abs(rel[:, 0])
    front_d = np.sum(rel * fwd, 1)
    ventral = abd & (front_d > 0.15 * np.maximum(1.0, lat))
    legs = ~abd & ~dome & ~head_zone & ((xa > 6.8) | (z < 27.0))
    # --- taban 2 ton + kir
    base = np.array(C_BASE)[None, :].repeat(len(P), 0)
    nz = vnoise(P, 0.11, 1) * 0.6 + vnoise(P, 0.37, 2) * 0.4
    tone = np.clip((nz - 0.5) * 6 + 0.5, 0, 1)
    base = base * (1 - 0.35 * tone[:, None]) + np.array(C_LIGHT) * 0.35 * tone[:, None]
    base *= (0.97 + 0.05 * vnoise(P, 2.9, 3))[:, None]
    under = np.clip((-Nn[:, 2] - 0.2) / 0.3, 0, 1)
    base = base * (1 - 0.5 * under[:, None]) + np.array(C_SHADE) * 0.5 * under[:, None]
    # kir: yagmur izi (asagi uzayan lekeler) + sacak alti koyulugu
    streak = np.clip((vnoise(np.stack([x * 1.6, y * 1.6, z * 0.18], 1), 1.0, 7) - 0.62) * 4, 0, 1) * (Nn[:, 2] < 0.6)
    base = base * (1 - 0.22 * streak[:, None]) + np.array(C_DIRT) * 0.22 * streak[:, None]
    spot = np.clip((vnoise(P, 1.3, 9) - 0.78) * 6, 0, 1)
    base = base * (1 - 0.3 * spot[:, None]) + np.array(C_DIRT) * 0.3 * spot[:, None]
    col = base.copy()
    # --- kubbe ici koyu
    col = np.where(dome_in[:, None], np.array(C_IN) * (0.9 + 0.2 * nz)[:, None], col)
    # --- karin on yuzu: bej sevron pullar
    seg_len = c.L / 10.0
    ph = (bs / seg_len) % 1.0
    wid = np.maximum(lat / np.maximum(1.0, best), 0)
    chev = (ph - 0.62 + 0.50 * np.clip(lat / 4.2, 0, 1)) % 1.0
    bel = np.array(C_BELLY)[None, :] * (0.96 + 0.06 * vnoise(P, 0.8, 5))[:, None]
    bel = np.where((chev > 0.70)[:, None], np.array(C_BELLY_S)[None, :] * np.ones_like(bel), bel)      # plakanin alt kenari golge (2 ton)
    col = np.where(ventral[:, None], bel, col)
    chev_line = ventral & ((chev < 0.03) | (chev > 0.975))
    col = np.where(chev_line[:, None], np.array(C_LINE) * 1.4, col)
    # karin sirti: bogum cizgileri
    ring_line = abd & ~ventral & ((ph < 0.04) | (ph > 0.965))
    col = np.where(ring_line[:, None], np.array(C_LINE), col)
    side_line = abd & (np.abs(front_d - 0.15 * np.maximum(1.0, lat)) < 0.12)
    col = np.where(side_line[:, None], np.array(C_LINE) * 1.2, col)
    # --- kubbe yariklari: enlem siralari boyunca kisa dikey koyu cizgiler (anime)
    lon = np.arctan2(ly, lx * dsx)                   # dis yana 0
    lat_ = np.arcsin(np.clip(lz / np.maximum(dr, 1e-6), -1, 1))
    slot = np.zeros(len(P), dtype=bool)
    for row, (la, n_, hl) in enumerate(((0.62, 11, 0.13), (0.22, 15, 0.16), (-0.15, 17, 0.14))):
        cc = (lon * n_ / (2 * np.pi) + 0.25 * row) % 1.0
        slot |= dome & ~dome_in & (np.abs(lat_ - la) < hl) & (np.abs(cc - 0.5) < 0.07)
    col = np.where(slot[:, None], np.array(C_LINE) * 1.1, col)
    # kubbe kenar bandi (agiz kenari): kesik duzlemine yakin dis yuzey bir ton koyu + cizgi
    nc = np.stack([dsx * 0.42, np.full(len(P), 0.5), np.full(len(P), -0.76)], 1)
    nc /= np.linalg.norm(nc, axis=1, keepdims=True)
    cutd = np.sum(np.stack([x - dcx, y - DOME_C[0][1], z - DOME_C[0][2]], 1) * nc, 1) - 0.30 * DOME_R[0]
    rim = dome & ~dome_in & (cutd > -1.2)
    col = np.where(rim[:, None], col * 0.84, col)
    col = np.where((dome & ~dome_in & (np.abs(cutd + 1.2) < 0.1))[:, None], np.array(C_LINE), col)
    # --- bas: migfer alt dikisi, yan havalandirma yariklari, boynuz bogum cizgileri, cene cizgileri
    fline = np.zeros(len(P))
    hidx = np.nonzero(head_zone)[0]
    hx, hy, hz_ = x[hidx], y[hidx], z[hidx]

    def stroke(u, v, pl_, w, mask=None):
        dist, hw = S.poly_dist(u, v, pl_, lambda t: w * np.sin(np.pi * np.clip(t, 0, 1)) ** 0.35 + 0.012)
        out = np.zeros(len(P))
        val = np.clip((hw - dist) / 0.05 + 0.5, 0, 1)
        if mask is not None:
            val = val * mask
        out[hidx] = val
        return out
    fr = (Nn[hidx, 1] > 0.15).astype(float)
    sd = (np.abs(Nn[hidx, 0]) > 0.45).astype(float)
    # siperlik cercevesi (koyu kalin kenar) + "^" sirt cizgileri + orta dikey cizgi
    frame = [(-VIS_HX - 0.3, VIS_Z - VIS_HZ - 0.25), (-VIS_HX - 0.3, VIS_Z + VIS_HZ + 0.2), (VIS_HX + 0.3, VIS_Z + VIS_HZ + 0.2), (VIS_HX + 0.3, VIS_Z - VIS_HZ - 0.25),
             (-VIS_HX - 0.3, VIS_Z - VIS_HZ - 0.25)]
    fline = np.maximum(fline, stroke(hx, hz_, frame, 0.14, fr))
    for sx in (1, -1):
        fline = np.maximum(fline, stroke(hx, hz_, [(0, 41.8), (sx * 1.5, 40.4), (sx * 3.1, VIS_Z + VIS_HZ + 0.3)], 0.10, fr))
        # yan havalandirma yariklari (migfer yanlari, 3 kisa)
        for k in range(3):
            yy = 3.2 + 1.3 * k
            fline = np.maximum(fline, stroke(hy, hz_, [(yy, 36.2), (yy - 0.25, 38.4)], 0.16, sd * (np.sign(hx) == sx)))
    fline = np.maximum(fline, stroke(hx, hz_, [(0, MOUTH_Z + 0.4), (0, 35.9)], 0.07, fr))
    # agiz izgarasi alt plakasi: dikey cizgiler (ust cubuklar disten ayri parca)
    for k in range(-3, 4):
        fline = np.maximum(fline, stroke(hx, hz_, [(k * 0.72, 31.0), (k * 0.72, 32.2)], 0.06, fr * (hy > 6.0)))
    # migfer alt kenari dikisi
    fline = np.maximum(fline, stroke(hx, hz_, [(-4.6, 31.6), (-3.0, 30.0), (0, 29.5), (3.0, 30.0), (4.6, 31.6)], 0.08, fr))
    # boynuz bogumlari
    horn = head_zone & (z > 43.0)
    hr = horn & ((np.abs(z - 44.2) < 0.12) | (np.abs(z - 53.6) < 0.12))
    col = np.where(hr[:, None], np.array(C_LINE) * 1.3, col)
    fl = np.clip(fline, 0, 1)[:, None]
    col = col * (1 - fl) + np.array(C_LINE) * fl
    # boynuz ve kubbe boynuzu ucuna dogru acik ton (anime: parlak uc)
    tip = np.clip((z - 47.0) / 10.0, 0, 1) * head_zone
    col = col * (1 - 0.25 * tip[:, None]) + np.array(C_LIGHT) * 0.25 * tip[:, None]
    # --- bacak eklemleri koyu halka
    if True:
        bd = rig_def(); bone = {b[0]: b for b in bd}
        for s in ("R", "L"):
            for key, (b1, b2, b3, _) in LEGS.items():
                for bn in (b2 + "." + s, b3 + "." + s):
                    h_ = np.array(bone[bn][1])
                    dj = np.sqrt(np.sum((P - h_) ** 2, 1))
                    col = np.where((legs & (np.abs(dj - 1.25) < 0.12))[:, None], np.array(C_LINE), col)
    # --- AO: 2 ton golge + kivrimlarda murekkep
    aov = ao.reshape(-1)[pt.idx]
    t = np.clip((aov - 0.55) / 0.12, 0, 1)
    col = col * (0.80 + 0.20 * t)[:, None]
    ink = np.clip((0.33 - aov) / 0.08, 0, 1)[:, None]
    col = col * (1 - 0.6 * ink) + np.array(C_LINE) * 0.6 * ink
    img = np.zeros((TEX * TEX, 4), dtype=np.float32); img[:, 3] = 1
    img[:, :3] = np.array(C_BASE)
    img[pt.idx, :3] = np.clip(col, 0, 1)
    p = os.path.join(TMP, "tex", "chomei_body.png")
    S.save_png(p, img.reshape(TEX, TEX, 4))
    return p


# ====================================================================== kanatlar (saydam zar) + damar / kuyruk (opak)
NU_W, NV_W = 30, 8


def wing_point(k, u, v, extra=0.0):
    wn, tn, sx, d, L = WINGS[k]
    dd, w, n = wing_frame(d)
    r0 = wing_root(k)
    W = wing_width(u) * WING_WK[k % 3] * (1 + 0.035 * math.sin(u * 37 + k) * v)
    p = r0 + dd * (L * u) + w * (W * v - 0.05 * L * math.sin(math.pi * u) * (1 - v) * 0.6)
    p = p + n * (0.9 * math.sin(math.pi * u) * math.sin(math.pi * v) + extra)     # hafif kubbe (zar gergin)
    return p


def build_wings(gcol):
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap")
    info = []           # (k, u) her kose
    for k in range(len(WINGS)):
        grid = []
        for j in range(NV_W + 1):
            row = []
            for i in range(NU_W + 1):
                u = i / NU_W; v = j / NV_W
                u_ = u ** 0.85
                row.append(bm.verts.new(wing_point(k, u_, v))); info.append((k, u_))
            grid.append(row)
        flip = WINGS[k][2] < 0
        for j in range(NV_W):
            for i in range(NU_W):
                q = (grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i])
                uvs = [(i / NU_W, j / NV_W), ((i + 1) / NU_W, j / NV_W), ((i + 1) / NU_W, (j + 1) / NV_W), (i / NU_W, (j + 1) / NV_W)]
                f = bm.faces.new(q)
                for lp, uv in zip(f.loops, uvs):
                    lp[uvl].uv = (uv[0] ** 0.85 * 0.98 + 0.01, uv[1] * 0.98 + 0.01)
                f.smooth = True
    bm.normal_update()
    o = G.obj_from_bm("Chomei_wings", bm, (), gcol)
    m = S.mat_img("M_chomei_wings", paint_wing())
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    img_n = [n for n in nt.nodes if n.type == 'TEX_IMAGE'][0]
    nt.links.new(img_n.outputs["Alpha"], b.inputs["Alpha"])
    m.blend_method = 'BLEND'
    try:
        m.surface_render_method = 'BLENDED'
    except Exception:
        pass
    m.use_backface_culling = False
    o.data.materials.append(m)
    print("CHO wings tris", sum(len(p.vertices) - 2 for p in o.data.polygons))
    return o, info


def paint_wing():
    """kanat zari: u = boy (0 dip, 1 uc), v = en (0 on damar, 1 arka kenar). Dipte yesil-sari, ortada turuncu, uca dogru kahve;
    koyu kahve damar agi (on damardan arka kenara capraz ana damarlar + hucre ara damarlari); kenar koyu serit"""
    import numpy as np
    TW, TH = 2048, 512
    vv, uu = np.meshgrid((np.arange(TH) + 0.5) / TH, (np.arange(TW) + 0.5) / TW, indexing='ij')
    nz = S.vnoise(np.stack([uu * 9, vv * 3, np.zeros_like(uu)], -1).reshape(-1, 3), 1.0, 3).reshape(TH, TW)
    g_root = np.array((0.70, 0.76, 0.42)); g_mid = np.array((0.80, 0.50, 0.20)); g_tip = np.array((0.62, 0.31, 0.12))
    t1 = np.clip((uu - 0.08) / 0.32, 0, 1)[..., None]
    t2 = np.clip((uu - 0.45) / 0.5, 0, 1)[..., None]
    col = g_root * (1 - t1) + g_mid * t1
    col = col * (1 - t2) + g_tip * t2
    # on damara yakin acik serit (anime: zar on kenarda acik), 2 ton
    band = (vv < 0.22 + 0.05 * np.sin(uu * 20))[..., None]
    col = np.where(band, col * 1.12 + 0.03, col)
    col = col * (0.95 + 0.08 * nz)[..., None]
    alpha = np.full((TH, TW), 0.80)
    # ana damarlar: on damardan arka kenara capraz egri (yaprak gibi), uca dogru egik
    vein = np.zeros((TH, TW))
    for i in range(9):
        u0 = 0.06 + 0.105 * i
        cu = u0 + 0.22 * vv ** 1.3 + 0.015 * np.sin(vv * 9 + i)
        vein = np.maximum(vein, np.clip(1 - np.abs(uu - cu) / (0.0022 + 0.002 * (1 - vv)), 0, 1))
    # boyuna ikinci damar (ortadan)
    for vm, amp in ((0.42, 0.03), (0.70, 0.04)):
        cv = vm + amp * np.sin(uu * 13)
        vein = np.maximum(vein, np.clip(1 - np.abs(vv - cv) / 0.006, 0, 1) * (uu > 0.12))
    # hucre ara damarlari (kucuk catlak agi)
    cell = S.vnoise(np.stack([uu * 60, vv * 14, np.zeros_like(uu)], -1).reshape(-1, 3), 1.0, 11).reshape(TH, TW)
    vein = np.maximum(vein, np.clip(1 - np.abs(cell - 0.5) / 0.012, 0, 1) * 0.85 * (uu > 0.15))
    vcol = np.array((0.36, 0.20, 0.10))
    col = col * (1 - vein[..., None]) + vcol * vein[..., None]
    alpha = np.maximum(alpha, vein)
    # arka kenar koyu serit + on damar kenari
    edge = (vv > 0.95)
    col = np.where(edge[..., None], vcol * 1.1, col)
    alpha = np.where(edge, 1.0, alpha)
    col = np.where((vv < 0.03)[..., None], np.array(C_COSTA_S), col)
    alpha = np.where(vv < 0.03, 1.0, alpha)
    img = np.ones((TH, TW, 4), dtype=np.float32); img[..., :3] = np.clip(col, 0, 1); img[..., 3] = alpha
    p = os.path.join(TMP, "tex", "chomei_wing.png")
    S.save_png(p, img)
    return p


def build_limbs(gcol):
    """opak: her kanadin kalin on damari (costa) + dipteki sap; tek ince yesil kuyruk. UV: u = cevre, v = [0,0.75) damarlar, [0.75,1) kuyruk"""
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap")
    info = []           # ("w", k, u) / ("t", s)
    NR = 10
    for k in range(len(WINGS)):
        wn, tn, sx, d, L = WINGS[k]
        dd, w, n = wing_frame(d)
        ns = 34
        rings = []
        for i in range(ns + 1):
            u = -0.06 + 1.10 * i / ns
            uc = min(max(u, 0.0), 1.0)
            if u < 0:
                c = wing_root(k) + dd * (L * u)
            else:
                c = wing_point(k, min(u, 1.0), 0.0) + dd * (L * max(0.0, u - 1.0))
            r = 0.62 * (1 - 0.8 * uc ** 1.2) + 0.06
            if u > 1.0:
                r = 0.12 * (1 - (u - 1.0) / 0.04) + 0.03
            ring = []
            for j in range(NR):
                th = 2 * math.pi * j / NR
                p = c + w * (r * math.cos(th)) + n * (r * 0.85 * math.sin(th))
                ring.append(bm.verts.new(p)); info.append(("w", k, uc))
            rings.append(ring)
        for i in range(ns):
            for j in range(NR):
                j2 = (j + 1) % NR
                f = bm.faces.new((rings[i][j], rings[i][j2], rings[i + 1][j2], rings[i + 1][j]))
                for lp, uv in zip(f.loops, ((j / NR, 0.74 * i / ns), ((j + 1) / NR, 0.74 * i / ns), ((j + 1) / NR, 0.74 * (i + 1) / ns), (j / NR, 0.74 * (i + 1) / ns))):
                    lp[uvl].uv = uv
        for end in (0, ns):
            cv = bm.verts.new(sum((v.co for v in rings[end]), V(0, 0, 0)) / NR); info.append(("w", k, 0.0 if end == 0 else 1.0))
            for j in range(NR):
                j2 = (j + 1) % NR
                f = bm.faces.new((rings[end][j2], rings[end][j], cv) if end == 0 else (rings[end][j], rings[end][j2], cv))
                for lp in f.loops:
                    lp[uvl].uv = (j / NR, 0.0 if end == 0 else 0.74)
    # kuyruk: yassi, ortasi sirtli, bogumlu, ucta yaprak gibi genisler
    ct = Curve(TAIL_PTS)
    ns = 140; NRT = 16
    rings = []
    for i in range(ns + 1):
        s = ct.L * i / ns; kk = s / ct.L
        Tg = ct.tan(s)
        side = Tg.cross(V(0, 0, 1)); side = side.normalized() if side.length > 1e-3 else V(1, 0, 0)
        up = side.cross(Tg).normalized()
        wdt = 3.0 * (1 - 0.62 * kk) + 0.15
        hgt = 2.6 * (1 - 0.62 * kk) + 0.12
        ph = (s / TAIL_SEG) % 1.0
        pl = 1.0 + 0.16 * math.sin(math.pi * ph) ** 0.7
        if kk > 0.985:
            wdt *= max(0.05, (1 - kk) / 0.015); hgt *= max(0.05, (1 - kk) / 0.015)
        ring = []
        for j in range(NRT):
            th = 2 * math.pi * j / NRT
            cs, sn = math.cos(th), math.sin(th)
            ridge = 0.18 * max(0.0, 1 - abs(cs) * 3) if sn > 0 else 0.0
            p = ct.at(s) + side * (wdt * pl * cs) + up * (hgt * pl * (sn + ridge))
            ring.append(bm.verts.new(p)); info.append(("t", s))
        rings.append(ring)
    for i in range(ns):
        for j in range(NRT):
            j2 = (j + 1) % NRT
            f = bm.faces.new((rings[i][j], rings[i][j2], rings[i + 1][j2], rings[i + 1][j]))
            v0 = 0.76 + 0.23 * i / ns; v1 = 0.76 + 0.23 * (i + 1) / ns
            for lp, uv in zip(f.loops, ((j / NRT, v0), ((j + 1) / NRT, v0), ((j + 1) / NRT, v1), (j / NRT, v1))):
                lp[uvl].uv = uv
    cv = bm.verts.new(ct.at(0) - ct.tan(0) * 0.8); info.append(("t", 0.0))
    for j in range(NRT):
        f = bm.faces.new((rings[0][(j + 1) % NRT], rings[0][j], cv))
        for lp in f.loops:
            lp[uvl].uv = (j / NRT, 0.76)
    tv = bm.verts.new(ct.at(ct.L) + ct.tan(ct.L) * 0.3); info.append(("t", ct.L))
    for j in range(NRT):
        f = bm.faces.new((rings[-1][j], rings[-1][(j + 1) % NRT], tv))
        for lp in f.loops:
            lp[uvl].uv = (j / NRT, 0.99)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = G.obj_from_bm("Chomei_limbs", bm, (), gcol)
    for p in o.data.polygons:
        p.use_smooth = True
    o.data.materials.append(S.mat_img("M_chomei_limbs", paint_limbs()))
    print("CHO limbs tris", sum(len(p.vertices) - 2 for p in o.data.polygons))
    return o, info


def paint_limbs():
    import numpy as np
    T_ = 512
    vv, uu = np.meshgrid((np.arange(T_) + 0.5) / T_, (np.arange(T_) + 0.5) / T_, indexing='ij')
    th = 2 * math.pi * uu
    sn = np.sin(th)
    nz = S.vnoise(np.stack([uu * 8, vv * 40, np.zeros_like(uu)], -1).reshape(-1, 3), 1.0, 4).reshape(T_, T_)
    # damarlar: acik yesil-sari ust, yesil alt (2 ton), ince boyuna parlak cizgi
    col = np.where((sn > -0.2)[..., None], np.array(C_COSTA), np.array(C_COSTA_S))
    col = np.where((np.abs(sn - 0.85) < 0.06)[..., None], np.array((0.92, 0.97, 0.72)), col)
    col = col * (0.95 + 0.07 * nz)[..., None]
    # kuyruk bolgesi
    tail = vv >= 0.75
    tcol = np.where((sn > -0.15)[..., None], np.array((0.50, 0.66, 0.42)), np.array((0.36, 0.50, 0.32)))
    k = (vv - 0.76) / 0.23
    joint = np.abs((((vv - 0.76) / 0.23 * Curve(TAIL_PTS).L / TAIL_SEG) % 1.0) - 0.5) > 0.44
    tcol = np.where(joint[..., None], np.array((0.20, 0.28, 0.18)), tcol)
    tcol = np.where((np.abs(sn - 1.0) < 0.05)[..., None], np.array((0.66, 0.80, 0.52)), tcol)
    tcol = tcol * (0.94 + 0.08 * nz)[..., None]
    col = np.where(tail[..., None], tcol, col)
    img = np.ones((T_, T_, 4), dtype=np.float32); img[..., :3] = np.clip(col, 0, 1)
    p = os.path.join(TMP, "tex", "chomei_limbs.png")
    S.save_png(p, img)
    return p


# ====================================================================== siperlik gozleri, agiz izgarasi, agiz ici
def tex_eye():
    """siperlik: siyah zemin, 6 dikey turuncu parlayan yarik (ortada ayrik), yariklarin ustu koyu (ofkeli golge)"""
    import numpy as np
    TW, TH = 512, 128
    vv, uu = np.meshgrid((np.arange(TH) + 0.5) / TH, (np.arange(TW) + 0.5) / TW, indexing='ij')
    col = np.ones((TH, TW, 3)) * np.array((0.03, 0.03, 0.05))
    xs = [0.075, 0.18, 0.285, 0.39, 0.61, 0.715, 0.82, 0.925]
    for i, c_ in enumerate(xs):
        hw = 0.027
        top = 0.86 - 0.10 * abs(c_ - 0.5) * 2        # ortadakiler uzun, yandakiler kisa (kas golgesi)
        m = (np.abs(uu - c_) < hw) & (vv > 0.16) & (vv < top)
        g = np.clip(1 - np.abs(uu - c_) / hw, 0, 1)
        cc = np.array(C_EYE) * (0.75 + 0.25 * g)[..., None] + np.array((0.25, 0.25, 0.1)) * (g > 0.6)[..., None]
        col = np.where(m[..., None], cc, col)
    # yariklarin ustu: koyu kas golgesi (alt yari parlak, ust uc kararir)
    col = col * np.where(vv > 0.68, 0.55, 1.0)[..., None]
    img = np.ones((TH, TW, 4), dtype=np.float32); img[..., :3] = np.clip(col, 0, 1)
    p = os.path.join(TMP, "tex", "chomei_eye.png")
    S.save_png(p, img)
    return p


def build_face_parts(gcol, body):
    out = []
    bvh = BVHTree.FromObject(body, bpy.context.evaluated_depsgraph_get())
    # siperlik plakasi: oyuk tabanina yapisik izgara
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap")
    nu, nv = 24, 6
    grid = []
    for j in range(nv + 1):
        row = []
        for i in range(nu + 1):
            u = -1 + 2 * i / nu; v = -1 + 2 * j / nv
            x = u * (VIS_HX - 0.05); z_ = VIS_Z + v * (VIS_HZ - 0.08) * (1 - 0.15 * abs(u) ** 4)
            h = bvh.ray_cast(V(x, 30, z_), V(0, -1, 0), 60)
            q = (h[0] + h[1].normalized() * 0.05) if h[0] is not None else V(x, 8.0, z_)
            row.append((bm.verts.new(q), (0.5 + 0.5 * u * 0.99, 0.5 + 0.5 * v * 0.98)))
        grid.append(row)
    for j in range(nv):
        for i in range(nu):
            quad = (grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i])
            f = bm.faces.new([e[0] for e in quad])
            for lp, e in zip(f.loops, quad):
                lp[uvl].uv = e[1]
            f.normal_update()
            if f.normal.y < 0:
                f.normal_flip()
            f.smooth = True
    eo = G.obj_from_bm("Chomei_eye", bm, [G.mat_tex("M_chomei_eye", tex_eye(), rough=0.5, glow=1.6)], gcol)
    out.append((eo, "head"))
    # agiz izgarasi: ust dudakta asagi, alt dudakta yukari dikey cubuklar (sovalye migferi agzi)
    bm = bmesh.new(); vg = []
    n_ = 9
    for up_ in (True, False):
        for i in range(n_):
            x = -MOUTH_HX * 0.86 + 2 * MOUTH_HX * 0.86 * i / (n_ - 1)
            z0 = MOUTH_Z + (0.45 if up_ else -0.45)
            h = bvh.ray_cast(V(x, 30, z0), V(0, -1, 0), 60)
            if h[0] is None:
                continue
            p = h[0] - V(0, 0.55, 0)
            ln = (0.95 if up_ else 1.25) * (1 - 0.25 * abs(x) / MOUTH_HX)
            hw = 0.17
            n0 = len(bm.verts)
            sgn = -1 if up_ else 1
            vs = [bm.verts.new(p + V(-hw, 0, 0)), bm.verts.new(p + V(hw, 0, 0)), bm.verts.new(p + V(hw, 0.55, 0)), bm.verts.new(p + V(-hw, 0.55, 0))]
            tp = [bm.verts.new(p + V(-hw * 0.7, 0.1, sgn * ln)), bm.verts.new(p + V(hw * 0.7, 0.1, sgn * ln)), bm.verts.new(p + V(hw * 0.6, 0.45, sgn * ln)),
                  bm.verts.new(p + V(-hw * 0.6, 0.45, sgn * ln))]
            for a in range(4):
                b = (a + 1) % 4
                bm.faces.new((vs[a], vs[b], tp[b], tp[a]))
            bm.faces.new(tp[::-1] if not up_ else tp); bm.faces.new(vs if not up_ else vs[::-1])
            vg.append((n0, len(bm.verts), "head" if up_ else "jaw"))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    teeth = G.obj_from_bm("Chomei_teeth", bm, [G.mat_flat("M_chomei_teeth", C_TEETH, 0.8)], gcol)
    out.append((teeth, vg))
    mi = G.ellipsoid("Chomei_mouth", V(0, 6.3, MOUTH_Z), (MOUTH_HX - 0.15, 2.3, 1.1), mat=G.mat_flat("M_chomei_mouth", C_MOUTH, 1.0), col=gcol, seg=28)
    for p_ in mi.data.polygons:
        p_.use_smooth = True
    out.append((mi, "MOUTH_SPLIT"))
    return out


# ====================================================================== deri
def jaw_w(p):
    """bas / cene paylasimi: agiz cizgisinin alti ve onu cene"""
    if p.y < 3.0 or p.z > MOUTH_Z + 0.6 or p.z < 26.5 or abs(p.x) > MOUTH_HX + 1.2:
        return None
    t = min(1.0, max(0.0, (MOUTH_Z + 0.15 - p.z) / 0.3))
    side = min(1.0, max(0.0, (MOUTH_HX + 1.2 - abs(p.x)) / 1.2))
    back = min(1.0, max(0.0, (p.y - 3.0) / 2.5))
    return t * side * back


def skin_body(body, arm, parts, bdef):
    bone = {b[0]: b for b in bdef}
    bv = []
    for o, bones, fall in parts:
        bv.append((BVHTree.FromPolygons([v.co for v in o.data.vertices], [p.vertices for p in o.data.polygons]), bones, fall))
    vg = {}
    for v in body.data.vertices:
        p = v.co
        ds = []
        for b_, bones, fall in bv:
            r = b_.find_nearest(p, 5.0)
            if r[0] is not None:
                ds.append((r[3], bones, fall))
        if not ds:
            ds = [(0, ["spine_01"], 3)]
        dmin = min(d for d, _, _ in ds)
        acc = {}
        for d, bones, fall in ds:
            if d - dmin > 1.5:
                continue
            wp = math.exp(-(d - dmin) / 0.35)
            if len(bones) == 1:
                sub = {bones[0]: 1.0}
            else:
                bd = [(S.seg_dist(p, bone[b][1], bone[b][2]), b) for b in bones]
                bmn = min(x for x, _ in bd)
                sub = {b: math.exp(-(x - bmn) / fall) for x, b in bd}
                s_ = sum(sub.values()); sub = {k: w / s_ for k, w in sub.items()}
            for b, w in sub.items():
                acc[b] = acc.get(b, 0.0) + wp * w
        j = jaw_w(p)
        if j is not None:
            hw = acc.get("head", 0.0) + acc.get("jaw", 0.0)
            if hw > 0:
                acc["jaw"] = hw * j; acc["head"] = hw * (1 - j)
        # belly: karin ust on yuzu sisme payi
        if "abd_01" in acc or "abd_02" in acc:
            bh, bt = bone["belly"][1], bone["belly"][2]
            db = S.seg_dist(p, bh, bt)
            if db < 4.5:
                wb = 0.6 * (1 - db / 4.5)
                tot = sum(acc.values())
                acc = {k: w * (1 - wb) for k, w in acc.items()}
                acc["belly"] = tot * wb
        top = sorted(acc.items(), key=lambda x: -x[1])[:4]
        s_ = sum(w for _, w in top)
        for b, w in top:
            if w / s_ > 0.01:
                if b not in vg:
                    vg[b] = body.vertex_groups.new(name=b)
                vg[b].add([v.index], w / s_, 'REPLACE')
    md = body.modifiers.new("Armature", 'ARMATURE'); md.object = arm
    body.parent = arm


def skin_wings(o, arm, info):
    gs = {}
    for k, (wn, tn, sx, d, L) in enumerate(WINGS):
        gs[wn] = o.vertex_groups.new(name=wn)
        for j in range(N_WSEG):
            nm = "%s_%02d" % (tn, j + 1)
            gs[nm] = o.vertex_groups.new(name=nm)
    for i, rec in enumerate(info):
        k, u = rec[-2], rec[-1]
        wn, tn = WINGS[k][0], WINGS[k][1]
        f = u * N_WSEG - 0.5
        k0 = int(math.floor(f)); tt = f - k0
        ws = {}
        for kk, w in ((k0, 1 - tt), (k0 + 1, tt)):
            kk = max(0, min(N_WSEG - 1, kk))
            ws[kk] = ws.get(kk, 0) + w
        hw = max(0.0, min(1.0, (0.06 - u) / 0.06))
        for kk, w in ws.items():
            if w * (1 - hw) > 0.01:
                gs["%s_%02d" % (tn, kk + 1)].add([i], w * (1 - hw), 'REPLACE')
        if hw > 0.01:
            gs[wn].add([i], hw, 'REPLACE')
    md = o.modifiers.new("Armature", 'ARMATURE'); md.object = arm
    o.parent = arm


def skin_limbs(o, arm, info):
    ct = Curve(TAIL_PTS)
    gs = {}

    def g(n):
        if n not in gs:
            gs[n] = o.vertex_groups.new(name=n)
        return gs[n]
    for i, rec in enumerate(info):
        if rec[0] == "w":
            k, u = rec[1], rec[2]
            wn, tn = WINGS[k][0], WINGS[k][1]
            f = u * N_WSEG - 0.5
            k0 = int(math.floor(f)); tt = f - k0
            ws = {}
            for kk, w in ((k0, 1 - tt), (k0 + 1, tt)):
                kk = max(0, min(N_WSEG - 1, kk))
                ws[kk] = ws.get(kk, 0) + w
            hw = max(0.0, min(1.0, (0.06 - u) / 0.06))
            for kk, w in ws.items():
                if w * (1 - hw) > 0.01:
                    g("%s_%02d" % (tn, kk + 1)).add([i], w * (1 - hw), 'REPLACE')
            if hw > 0.01:
                g(wn).add([i], hw, 'REPLACE')
        else:
            s = rec[1]
            seg = ct.L / N_TAIL
            f = s / seg - 0.5
            k0 = int(math.floor(f)); tt = f - k0
            ws = {}
            for kk, w in ((k0, 1 - tt), (k0 + 1, tt)):
                kk = max(0, min(N_TAIL - 1, kk))
                ws[kk] = ws.get(kk, 0) + w
            aw = max(0.0, min(1.0, (1.5 - s) / 2.0))
            for kk, w in ws.items():
                if w * (1 - aw) > 0.01:
                    g("tail_a_%02d" % (kk + 1)).add([i], w * (1 - aw), 'REPLACE')
            if aw > 0.01:
                g("abd_%02d" % N_ABD).add([i], aw, 'REPLACE')
    md = o.modifiers.new("Armature", 'ARMATURE'); md.object = arm
    o.parent = arm


def skin_rigid(o, arm, spec):
    if spec == "MOUTH_SPLIT":
        gh = o.vertex_groups.new(name="head"); gj = o.vertex_groups.new(name="jaw")
        for v in o.data.vertices:
            t = min(1.0, max(0.0, (MOUTH_Z + 0.3 - v.co.z) / 0.6))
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


# ====================================================================== animasyon cekirdegi (parametreler chomei_actions.py)
REST = {}


def qa(axis, deg):
    return Quaternion(axis, math.radians(deg))


def pose_from(rig, o, t_sec):
    qx, qy, qz = S.qx, S.qy, S.qz
    R, Tr, Sc = {}, {}, {}
    g = lambda k, d=0.0: o.get(k, d)
    # govde: C0 cevresinde don (kalca basi yerine), hx/hy/hz oteleme
    q = qz(g("yaw")) @ qx(g("pitch")) @ qy(g("roll"))
    R["hips"] = q
    h = rig.head["hips"]; Cc = V(*C0)
    Tr["hips"] = Cc - h - q @ (Cc - h) + V(g("hx"), g("hy"), g("hz"))
    R["spine_01"] = qx(g("bend") * 0.5) @ qz(g("side") * 0.5)
    R["spine_02"] = qx(g("bend") * 0.5 + g("breathe") * 0.3) @ qz(g("side") * 0.5)
    R["chest"] = qx(g("breathe") * 0.3) @ qy(g("shrug"))
    R["neck_01"] = qx(g("neck")) @ qz(g("neck_yaw"))
    R["head"] = qx(g("head")) @ qz(g("head_yaw")) @ qy(g("head_roll"))
    R["jaw"] = qx(-g("jaw", 0.0))
    bl = 1.0 + g("belly")
    Sc["belly"] = V(bl, bl, bl)
    # karin: kivrilma (+ one-alta), yan, dalga
    aw, af = g("abd_wave"), g("abd_freq", 0.5)
    for k in range(N_ABD):
        ph = 2 * math.pi * af * t_sec - k * 0.7
        R["abd_%02d" % (k + 1)] = qx(g("abd_curl") / N_ABD + aw * 0.3 * math.sin(ph)) @ qz(g("abd_side") / N_ABD + aw * 0.5 * math.cos(ph))
    # kuyruk (ikincil hareket sonra)
    tw_, tf = g("tail_wave", 3.0), g("tail_freq", 0.4)
    for k in range(N_TAIL):
        ph = 2 * math.pi * tf * t_sec - k * 0.55
        R["tail_a_%02d" % (k + 1)] = qz(g("tail_yaw") / N_TAIL + tw_ * math.sin(ph) * (0.3 + k / N_TAIL)) @ \
            qx(g("tail_pitch") / N_TAIL - g("tail_curl") * k / N_TAIL + 0.4 * tw_ * math.cos(ph * 0.8) * (k / N_TAIL))
    # kanatlar: cirpma (en ekseni w etrafinda), yelpaze acikligi (zar normali etrafinda), katlama / one sarma
    bf = g("beat_freq", 2.0); ba = g("beat_amp", 14.0)
    phi = 2 * math.pi * bf * t_sec + g("beat_ph")
    for k, (wn, tn, sx, d, L) in enumerate(WINGS):
        dd, w, n = wing_frame(d)
        lag = 0.35 * (k % 3)
        beat = ba * math.sin(phi - lag) + g("wing_sweep") + g("ws_" + "RL"[0 if sx > 0 else 1])
        spread = g("wing_spread") * (1.0 - 0.45 * (k % 3)) * (-1 if k % 3 == 2 else 1)
        Rw = qa(w, beat) @ qa(n, sx * spread)
        fo = g("wing_fold")
        if fo > 0:
            dfold = V(sx * (0.20 + 0.10 * (k % 3)), -0.95, 0.30 - 0.18 * (k % 3)).normalized()
            Rw = Quaternion().slerp(dd.rotation_difference(dfold), min(1.0, fo)) @ Rw
        wf = g("wing_wrap")
        if wf > 0:
            dwrap = V(sx * (0.62 - 0.12 * (k % 3)), 0.55, 0.56 - 0.38 * (k % 3)).normalized()
            Rw = Quaternion().slerp(dd.rotation_difference(dwrap), min(1.0, wf)) @ Rw
        R[wn] = Rw
        flex = g("wing_flex", 1.0)
        for j in range(N_WSEG):
            fl = -0.22 * ba * math.cos(phi - lag - 0.5 * j) * flex * (j + 1) / N_WSEG + g("wing_curl") * (j + 1) / N_WSEG
            R["%s_%02d" % (tn, j + 1)] = qa(w, fl)
    # bacaklar: FK (kaldir / ileri-geri / diz / tarsus) ya da yer temasi icin IK
    for s, sx in (("R", 1), ("L", -1)):
        for key, (b1, b2, b3, pts) in LEGS.items():
            n1, n2, n3 = b1 + "." + s, b2 + "." + s, b3 + "." + s
            fdir = rig.dir0[n1]
            ax = fdir.cross(V(0, 0, 1)).normalized()            # kaldirma / diz ekseni (sag/sol ayni yonde kaldirir)
            if sx < 0:
                ax = -ax
            pre = key + "_" + s
            gl = lambda nm, dflt=0.0: g(nm + key, dflt) + g(nm + pre, 0.0)
            tuck = g("tuck")
            lift = gl("lift_") + 25 * tuck
            swing = gl("swing_") - 8 * tuck
            knee = gl("knee_") + 50 * tuck
            tar = gl("tar_") + 40 * tuck + 25 * g("grab")
            if g("ik_" + pre, 0.0) > 0.5:
                tgt = V(g("gx_" + pre), g("gy_" + pre), g("gz_" + pre))
                rig.ik2(R, Tr, n1, n2, tgt, V(sx * 1.0, 0.2, 1.0))
                rig.orient(R, Tr, n3, rig.dir0[n3].rotation_difference(V(sx * 0.05, 0.55, -1.0).normalized()))
            else:
                R[n1] = qz(sx * swing) @ qa(ax, lift)
                R[n2] = qa(ax, -knee)
                R[n3] = qa(ax, -tar)
    return R, Tr, Sc


def chains():
    return [(["tail_a_%02d" % (k + 1) for k in range(N_TAIL)], 0.18, 0.82)]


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
                    if pts[i].z < 1.4:
                        pts[i].z = 1.4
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
CLEAR_LOG = {}
GEO = {}


def probe_points(rig, M):
    """yer acikligi icin olcum noktalari (dunya): pence uclari, karin alti, kuyruk, kanat uc / arka kenari"""
    out = {}
    for s in ("R", "L"):
        for key, (b1, b2, b3, _) in LEGS.items():
            n3 = b3 + "." + s
            tip = M[n3] @ V(0, rig.len[n3] + 3.2, 0)          # kanca ucu tarsus ucundan ~3 m otede
            out["claw_" + key + s] = min(tip.z, (M[n3] @ V(0, rig.len[n3], 0)).z - 0.5)
    for k in range(N_ABD):
        b = "abd_%02d" % (k + 1)
        r = ABD_RAD[k + 1][1] + 0.3
        out[b] = min((M[b] @ V(0, 0, 0)).z, (M[b] @ V(0, rig.len[b], 0)).z) - r
    for k in range(N_TAIL):
        b = "tail_a_%02d" % (k + 1)
        out[b] = (M[b] @ V(0, rig.len[b], 0)).z - 0.9
    for k, (wn, tn, sx, d, L) in enumerate(WINGS):
        dd, w, n = wing_frame(d)
        zmin = 1e9
        for j in range(N_WSEG):
            b = "%s_%02d" % (tn, j + 1)
            u = (j + 1) / N_WSEG
            Q = (M[b] @ rig.rest[b].inverted()).to_quaternion()
            tl = M[b] @ V(0, rig.len[b], 0)
            for vv in (0.0, 1.0):
                pt = tl + Q @ (w * (wing_width(min(u, 0.999)) * WING_WK[k % 3] * vv))
                zmin = min(zmin, pt.z)
            mid = M[b] @ V(0, rig.len[b] * 0.5, 0)
            zmin = min(zmin, (mid + Q @ (w * wing_width(u - 0.5 / N_WSEG) * WING_WK[k % 3])).z)
        out[wn] = zmin
    return out


def run_spec(rig, arm, name, n, fn, loop=False, release=None, notes="", contact=False):
    """contact: yere degen hareket (pence / karin yere: min 0 olmali, alti olmamali). Digerleri: havada, en dusuk nokta >= 0.6 m.
    Yere girme olculur ve kalca yukseltilerek (kare kare) duzeltilir."""
    act = G.new_action(arm, name, n - 1 if loop else n)
    frames = []
    fs = list(range(n)) if loop else list(range(n + 1))
    opts = [fn(f) for f in fs]
    floor_ = 0.0 if contact else 0.6
    for it in range(0 if contact == "below" else 3):
        lifts = []
        for f, o in zip(fs, opts):
            R, Tr, Sc = pose_from(rig, o, f / FPS)
            M = rig.fk(R, Tr)
            pp = probe_points(rig, M)
            lifts.append(max(0.0, floor_ - min(pp.values())))
        if max(lifts) < 0.02:
            break
        # yumusat (komsu karelerin en buyugu) ve uygula
        sm = [max(lifts[max(0, i - 3):i + 4]) for i in range(len(lifts))]
        for o, l in zip(opts, sm):
            if l > 0:
                o["hz"] = o.get("hz", 0.0) + l
                for s in ("R", "L"):
                    for key in LEGS:
                        if o.get("ik_%s_%s" % (key, s), 0) > 0.5:
                            o["gz_%s_%s" % (key, s)] = o.get("gz_%s_%s" % (key, s), 0.0) + l
    frames = [pose_from(rig, o, f / FPS) for f, o in zip(fs, opts)]
    sim_and_key(rig, frames, loop)
    G.finish_action(arm, act, loop)
    ACT_INFO[name] = {"frames": n, "sec": round(n / FPS, 3), "loop": loop}
    if release is not None:
        ACT_INFO[name]["release_frame"] = release
        ACT_INFO[name]["release_k"] = round(release / n, 3)
    if notes:
        ACT_INFO[name]["notes"] = notes
    mins = []
    for R, Tr, Sc in frames:
        M = rig.fk(R, Tr)
        pp = probe_points(rig, M)
        mins.append(round(min(pp.values()), 3))
    ACT_INFO[name]["min_clearance_m"] = min(mins)
    ACT_INFO[name]["contact"] = contact
    CLEAR_LOG[name] = mins
    return frames


def KS(rig, arm, name, n, keys, release=None, notes="", base=None, loop=False, contact=False):
    """anahtarli aksiyon: base(f) (havada asili durus: kanat cirpma, nefes) + anahtar egrileri"""
    kf = S.K(keys)

    def fn(f):
        o = dict(base(f)) if base else {}
        for k_, v in kf(f).items():
            if k_ in ("beat_freq", "beat_amp", "tail_freq", "abd_freq", "tail_wave", "flex"):
                o[k_] = v
            else:
                o[k_] = o.get(k_, 0.0) + v
        return o
    return run_spec(rig, arm, name, n, fn, loop=loop, release=release, notes=notes, contact=contact)


def make_actions(arm, bdef):
    rig = S.Rig(arm, bdef)
    import importlib
    import chomei_actions
    importlib.reload(chomei_actions)
    rep = {}
    chomei_actions.ACTIONS(sys.modules[__name__], rig, arm, rep)
    with open(os.path.join(OUT_GLB, "chomei_feet.json"), "w", encoding="utf8") as fh_:
        json.dump({"note": "Chomei ucar: ayaklar yere basmaz (yurume / kosu = ucus). Her kare en dusuk noktanin (pence ucu, karin alti, kuyruk, "
                           "kanat uc / arka kenari) yerden yuksekligi (m). Havadaki aksiyonlarda >= 0.6, yere degen aksiyonlarda (contact) >= 0.",
                   "contact_actions": [k for k, v in ACT_INFO.items() if v.get("contact")], "actions": CLEAR_LOG}, fh_)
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
    hcol = bpy.data.collections.new("cho_high"); sc.collection.children.link(hcol)
    gcol = bpy.data.collections.new("chomei"); sc.collection.children.link(gcol)
    bdef = rig_def()
    import numpy as np
    gb = os.path.join(TMP, 'geo.blend'); gz = os.path.join(TMP, 'geo_maps.npz')
    if os.environ.get('CHO_REUSE') and os.path.exists(gb) and os.path.exists(gz):
        bpy.ops.wm.open_mainfile(filepath=gb)
        sc = bpy.context.scene; sc.render.fps = FPS
        hcol = bpy.data.collections["cho_high"]; gcol = bpy.data.collections["chomei"]
        for o in list(hcol.objects):
            if o.name != '_precut':
                bpy.data.objects.remove(o)
        parts = build_high(bdef, hcol)
        body = bpy.data.objects["Chomei_body"]
        d = np.load(gz); geo = {k: d[k] for k in d.files}
    else:
        parts = build_high(bdef, hcol)
        print("CHO parts", len(parts))
        body, bvh_pre = make_body(parts, hcol, gcol)
        bpy.ops.wm.save_as_mainfile(filepath=gb)
        geo = S.bake_geo(body)
        np.savez(gz, **geo)
    sc = bpy.context.scene
    tex = paint_body(geo)
    body.data.materials.clear(); body.data.materials.append(S.mat_img("M_chomei_body", tex))
    wings, winfo = build_wings(gcol)
    limbs, linfo = build_limbs(gcol)
    face = build_face_parts(gcol, body)
    arm = G.build_armature(bdef, gcol)
    arm.name = "Chomei_rig"; arm.data.name = "Chomei_rig"
    skin_body(body, arm, parts, bdef)
    skin_wings(wings, arm, winfo)
    skin_limbs(limbs, arm, linfo)
    for o, spec in face:
        skin_rigid(o, arm, spec)
    for o in list(hcol.objects):
        bpy.data.objects.remove(o)
    bpy.data.collections.remove(hcol)
    if os.environ.get('CHO_STOP') == 'model':
        bpy.ops.wm.save_as_mainfile(filepath=BLEND)
        print("CHO_MODEL_OK")
        return
    rep = make_actions(arm, bdef)
    export(gcol)
    bpy.ops.wm.save_as_mainfile(filepath=BLEND)
    tris = {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in gcol.objects if o.type == 'MESH'}
    zh = max(v.co.z for v in body.data.vertices if abs(v.co.x) < 4 and 2 < v.co.y < 10 and v.co.z < 44.5)
    zs = max(v.co.z for v in body.data.vertices)
    write_info(bdef, tris, zh, zs, rep, body, wings, limbs)
    print("CHO_OK", GLB, tris, "total", sum(tris.values()))


def write_info(bdef, tris, zh, zs, rep, body, wings, limbs):
    allz = [v.co.z for o in (body, wings, limbs) for v in o.data.vertices]
    info = {"height_head_top_m": round(zh, 2), "head_top_bone_m": round([b for b in bdef if b[0] == "head_top"][0][1].z, 2),
            "horn_tip_m": round(zs, 2), "lowest_point_rest_m": round(min(allz), 2), "version": VER,
            "hover": "Chomei her zaman ucar: dinlenme pozu havada asili (en alt nokta yerden %.1f m). root kemigi hic oynamaz; "
                     "walk/run = ucus (root_speed_mps oneri hizi)." % min(allz),
            "length_m": round(max(v.co.y for v in body.data.vertices) - min(v.co.y for v in limbs.data.vertices), 1),
            "wingspan_m": round(max(v.co.x for v in wings.data.vertices) - min(v.co.x for v in wings.data.vertices), 1),
            "axes": "Blender Z up / +Y front / +X right -> glTF +Y up / -Z front", "tris": tris, "total_tris": sum(tris.values()),
            "wings": {"note": "6 kanat: wing_a..f = mentese kemigi (kendi), altinda zar zinciri tail_b..tail_g_01..04 (oyunun kuyruk sistemi). "
                              "Kuyruk = tail_a_01..12 (karin ucundan). a/b/c sag ust/orta/alt, d/e/f sol ust/orta/alt.",
                      "map": {w[0]: w[1] for w in WINGS}, "segments": N_WSEG, "length_m": {w[0]: w[4] for w in WINGS}},
            "legs": {"front": "upper_arm/forearm/hand .R/.L", "middle": "leg_mid_upper/leg_mid_lower/leg_mid_foot .R/.L", "hind": "thigh/shin/foot .R/.L"},
            "abdomen": ["abd_%02d" % (k + 1) for k in range(N_ABD)],
            "actions": ACT_INFO, "anim_report": rep,
            "attach": {"mouth": "mouth", "rider_head_top": "head_top", "jaw": "jaw", "horn_tip": "horn_tip", "chest": "chest", "hips": "hips",
                       "belly": "belly", "abdomen_tip": "abd_%02d" % N_ABD, "claw_front_R": "hand.R", "claw_front_L": "hand.L",
                       "claw_mid_R": "leg_mid_foot.R", "claw_mid_L": "leg_mid_foot.L", "claw_hind_R": "foot.R", "claw_hind_L": "foot.L",
                       "tail_tip": "tail_a_%02d" % N_TAIL, "wing_roots": "wing_a..wing_f",
                       "wing_tips": ["%s_%02d" % (w[1], N_WSEG) for w in WINGS]},
            "bones": [b[0] for b in bdef]}
    with open(os.path.join(OUT_GLB, "chomei_info.json"), "w", encoding="utf8") as fh:
        json.dump(info, fh, indent=1, ensure_ascii=False)


# ====================================================================== RENDER
def toonify():
    for m in bpy.data.materials:
        if not m.use_nodes or m.name.startswith("_"):
            continue
        nt = m.node_tree; N = nt.nodes; L = nt.links
        b = N.get("Principled BSDF"); out = N.get("Material Output")
        if b is None or out is None:
            continue
        src = None; asrc = None
        for l in nt.links:
            if l.to_socket == b.inputs["Base Color"]:
                src = l.from_socket
            if l.to_socket == b.inputs["Alpha"]:
                asrc = l.from_socket
        glow = b.inputs["Emission Strength"].default_value
        dif = N.new("ShaderNodeBsdfDiffuse")
        s2r = N.new("ShaderNodeShaderToRGB"); L.new(dif.outputs[0], s2r.inputs[0])
        ramp = N.new("ShaderNodeValToRGB")
        ramp.color_ramp.interpolation = 'CONSTANT'
        ramp.color_ramp.elements[0].position = 0.0; ramp.color_ramp.elements[0].color = (0.60, 0.62, 0.72, 1)
        ramp.color_ramp.elements[1].position = 0.2; ramp.color_ramp.elements[1].color = (1, 1, 1, 1)
        L.new(s2r.outputs[0], ramp.inputs[0])
        mx = N.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1
        if src:
            L.new(src, mx.inputs[6])
        else:
            mx.inputs[6].default_value = b.inputs["Base Color"].default_value
        if glow > 0.5:
            mx.inputs[7].default_value = (1.6, 1.6, 1.6, 1)
        else:
            L.new(ramp.outputs[0], mx.inputs[7])
        em = N.new("ShaderNodeEmission"); L.new(mx.outputs[2], em.inputs[0])
        if asrc is not None:
            tr = N.new("ShaderNodeBsdfTransparent"); ms = N.new("ShaderNodeMixShader")
            L.new(asrc, ms.inputs[0]); L.new(tr.outputs[0], ms.inputs[1]); L.new(em.outputs[0], ms.inputs[2])
            L.new(ms.outputs[0], out.inputs[0])
        else:
            L.new(em.outputs[0], out.inputs[0])
    ol = bpy.data.materials.new("_outline"); ol.use_nodes = True; ol.use_backface_culling = True
    nt = ol.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs[0].default_value = (0.02, 0.025, 0.04, 1)
    nt.links.new(em.outputs[0], nt.nodes["Material Output"].inputs[0])
    for o in bpy.data.objects:
        if o.type != 'MESH' or o.name.startswith("_") or o.name in ("Chomei_mouth", "Chomei_eye", "Chomei_wings"):
            continue
        th = 0.10 if o.name == "Chomei_body" else 0.05
        o.data.materials.append(ol)
        sm = o.modifiers.new("ol", 'SOLIDIFY'); sm.thickness = th; sm.offset = 1; sm.use_flip_normals = True
        sm.material_offset = len(o.data.materials) - 1; sm.use_rim = False
    w = bpy.data.objects.get("Chomei_wings")
    if w:
        w.visible_shadow = False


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


CAMS = {"front": ((0, 150, 30), (0, 0, 30), 30), "side": ((-160, 6, 32), (0, -12, 28), 30), "back": ((70, -150, 60), (0, -14, 30), 30),
        "q34": ((-112, 110, 50), (0, -6, 30), 30), "q34_low": ((-80, 92, 8), (0, 0, 32), 28), "top": ((0, -12, 190), (0, -14, 10), 30),
        "belly": ((-26, 46, 12), (0, -6, 19), 35), "back_count": ((0, -190, 40), (0, -30, 30), 28), "top_count": ((0, -40, 240), (0, -30, 10), 28),
        "q34_back": ((-130, -150, 70), (0, -30, 26), 28), "anim": ((-112, 110, 50), (0, -6, 30), 28), "anim_side": ((-160, 10, 34), (0, -10, 28), 28)}


def render(only=None):
    rel = {}
    try:
        _inf = json.load(open(os.path.join(OUT_GLB, "chomei_info.json"), encoding="utf8"))
        for _k, _v in _inf.get("actions", {}).items():
            if _v.get("release_frame") is not None:
                rel[_k] = int(_v["release_frame"])
    except Exception as _e:
        print("no info", _e)
    bpy.ops.wm.open_mainfile(filepath=BLEND)
    os.makedirs(REN, exist_ok=True)
    arm = bpy.data.objects["Chomei_rig"]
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
        for nm in ("front", "side", "back", "q34", "q34_low", "top", "belly"):
            loc, tgt, lens = CAMS[nm]
            shoot(sc, co, P(nm), loc, tgt, lens)
        from bpy_extras.object_utils import world_to_camera_view
        labels = {}
        for nm in ("back_count", "top_count", "q34_back"):
            loc, tgt, lens = CAMS[nm]
            co.location = V(*loc); co.rotation_euler = (V(*tgt) - co.location).to_track_quat('-Z', 'Y').to_euler(); co.data.lens = lens
            bpy.context.view_layer.update()
            pts = []
            for i, (bn, lab) in enumerate([("tail_%s_03" % c, "kanat") for c in "bcdefg"] + [("tail_a_09", "kuyruk")]):
                q = world_to_camera_view(sc, co, bone_w(arm, bn, True))
                pts.append([i + 1, lab, round(q.x, 4), round(1 - q.y, 4)])
            labels[nm] = pts
            shoot(sc, co, P(nm), loc, tgt, lens)
        json.dump(labels, open(os.path.join(REN, "count_labels.json"), "w"), indent=1)
        hc = bone_w(arm, "head") + V(0, 2.0, 2.0)
        shoot(sc, co, P("head_front"), tuple(hc + V(0, 34, 2)), tuple(hc + V(0, 0, 1.5)), 40)
        shoot(sc, co, P("head_34"), tuple(hc + V(-24, 24, 5)), tuple(hc + V(0, 0, 1.5)), 40)
        shoot(sc, co, P("head_side"), tuple(hc + V(-34, 2, 3)), tuple(hc + V(0, 0, 1.5)), 40)
        shoot(sc, co, P("head_low"), tuple(hc + V(-8, 26, -10)), tuple(hc + V(0, 0, 2)), 40)
        if "roar" in bpy.data.actions:
            set_action(arm, "roar", rel.get("roar", 20) + 4)
            hm = bone_w(arm, "mouth")
            shoot(sc, co, P("mouth_open"), tuple(hm + V(-10, 24, 3)), tuple(hm + V(0, -2, 0)), 45)
        set_action(arm, None, 0)
        ec = V(0, 8.5, VIS_Z)
        shoot(sc, co, P("eye_close"), tuple(ec + V(-4, 16, 1)), tuple(ec), 45)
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
                side = name in ("walk", "run", "leap", "charge", "slam", "stomp", "death", "kneel", "summon", "sk_gekito_yokaku", "sk_mushikui", "sk_hane_flight", "hit")
                loc, tgt, lens = CAMS["anim_side" if side else "anim"]
                shoot(sc, co, P("a_%s_%03d" % (name, f)), loc, tgt, lens)
    print("CHO_RENDER_OK")


# ====================================================================== sayfalar (PIL)
def compose():
    from PIL import Image, ImageDraw
    os.makedirs(SHOTS, exist_ok=True)
    ip = os.path.join(OUT_GLB, "chomei_info.json")
    info = json.load(open(ip, encoding="utf8")) if os.path.exists(ip) else {"actions": {}}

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
        sheet("chomei_%s_karsilastirma_govde" % VER, [
            (F("Chomei.png"), R("q34_low"), "onden-alttan: migfer + boynuz, iki kubbe, 6 bacak, karin, yelpaze kanatlar (Chomei)", "alttan 3/4"),
            (F("crops/c_fullt.png"), R("front"), "onden: kubbe boynuzlari, catal boynuz, sevron karin (Biju_full_transformation)", "onden"),
            (F("vid/hi/s4_55.5.png"), R("q34"), "Storm 4: mavi govde, dipte yesil uca turuncu kanatlar", "3/4"),
            (F("crops/c_extract_face.png"), R("side"), "yan: sivri migfer, kubbe arkada, uzun bacaklar (Chomei_being_extracted)", "yan"),
            (F("crops/c_reunion_side.png"), R("back"), "karin / kuyruk: bej sevron pullar (Tailed_Beast_Reunion)", "arka 3/4"),
        ])
        sheet("chomei_%s_karsilastirma_yuz" % VER, [
            (F("crops/c_front_head.png"), R("head_front"), "onden: 6 turuncu yarikli siperlik, ^ sirt, agiz izgarasi (Chomei)", "bas onden"),
            (F("crops/c_fullt.png"), R("head_34"), "3/4: cene dislari asagi, boynuz dibi (Biju_full_transformation)", "bas 3/4"),
            (F("crops/c_extract_face.png"), R("head_side"), "yan: migfer profili", "bas yan"),
            (F("Chōmei's_Bijūdama.png"), R("eye_close"), "siperlik yakin: turuncu yariklar (Chomei's_Bijudama)", "goz yakin"),
            (F("crops/c_fullt.png"), R("mouth_open"), "agiz izgarasi", "kukreme agiz"),
        ])
        lp = os.path.join(REN, "count_labels.json")
        if os.path.exists(lp):
            from PIL import ImageFont
            labs = json.load(open(lp))
            try:
                fnt = ImageFont.truetype("arialbd.ttf", 34); fs_ = ImageFont.truetype("arial.ttf", 22)
            except Exception:
                fnt = fs_ = None
            W_, H_ = 960, 720
            panels = [(F("Chomei.png"), "KAYNAK (Chomei): 6 kanat karin ucundan yelpaze + 1 yesil kuyruk", None),
                      (F("Tailed_Beast_Reunion.png"), "KAYNAK (Tailed_Beast_Reunion): 6 kanat-kuyruk + karin", None)]
            for nm, t_ in (("back_count", "MODEL %s arkadan" % VER), ("top_count", "MODEL %s ustten" % VER), ("q34_back", "MODEL %s arka 3/4" % VER)):
                panels.append((R(nm), t_ + ": 1-6 kanat (tail_b..tail_g), 7 kuyruk (tail_a) = 7 KUYRUK", labs.get(nm)))
            sh = Image.new("RGB", (W_ * 2, (H_ + 34) * 3), (16, 16, 16)); d = ImageDraw.Draw(sh)
            for i, (pth, txt, pts) in enumerate(panels):
                x = (i % 2) * W_; y = (i // 2) * (H_ + 34)
                d.text((x + 6, y + 6), txt, fill=(255, 255, 0), font=fs_)
                if os.path.exists(pth):
                    sh.paste(fit(pth, W_, H_), (x, y + 34))
                for (num, lab, u, v) in (pts or []):
                    px, py = x + u * W_, y + 34 + v * H_
                    col_ = (255, 70, 70) if lab == "kuyruk" else (255, 255, 255)
                    d.ellipse((px - 22, py - 22, px + 22, py + 22), fill=(0, 0, 0), outline=col_, width=3)
                    d.text((px - 10, py - 19), str(num), fill=col_, font=fnt)
            save(sh, "chomei_%s_yedi_kuyruk" % VER)
        grid("chomei_%s_acilar" % VER, [(R(n), n) for n in ("front", "side", "back", "q34", "q34_low", "top", "head_front", "head_34", "head_side",
                                                             "head_low", "eye_close", "mouth_open")])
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
            grid("chomei_aksiyon_%02d" % (i // 4 + 1), files, cols=7, w=340, h=255)


if __name__ == "__main__":
    if not HAVE_BPY:
        compose()
    else:
        argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["build"]
        if argv[0] == "build":
            build()
        elif argv[0] == "render":
            render(argv[1] if len(argv) > 1 else None)
