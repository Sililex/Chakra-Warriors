"""Akatsuki gizlenme kampı (dış, yol dışı orman / kaya dibi): iki kişilik takım (kanon: üyeler ikili gezer) geçici kampı.
Kaynaklar: refs/akatsuki (Akatsuki__Hidan_and_Kakuzu, Akatsuki__Jūzō_And_Itachi, Itachi_Joins_Akatsuki: siyah pelerin kırmızı bulut,
hasır kasa şapka önü beyaz şeritli + çan; yağmurlu / karanlık orman) + Deidara_opening_passage (yağmur, kaya, sarkan bitki).
Düzen: kaya duvara yaslı koyu kanvas eğik çadır (A tipi, iki yatak rulosu), önünde taş halkalı kamp ateşi + üç ayak + demlik,
oturma kütükleri, iki direk arasına gerilmiş gizleme bezi (ağaç-yaprak lekeli, rüzgârda dalgalanır), şapka direği (iki kasa şapka,
şeritler sallanır), katlı pelerin, rulo sandığı. Ateş: kor + 3 alev dili (yalnız bu kampın kendi geometrisi, salınır).
Orijin = kamp ateşinin önü (yoldan giriş), ön -Y (glb +Z), taban z=0.
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _vbld as V
import bpy
from _vbld import K, A, PH, KK, RK, S1, S2, IK
import _aka_kit as AK

NAME = "akatsuki_camp"
root, P, an, cx = V.setup(NAME, 'tani', group="akatsuki")
Q = AK.mats()
M = K.mat
canvas = M("M_canvas_tent_dark", (0.28, 0.27, 0.26)); canvas2 = M("M_canvas_tent_patch", (0.36, 0.33, 0.28))
camo = M("M_cloth_camo", (0.30, 0.38, 0.26)); camo2 = M("M_cloth_camo_dark", (0.20, 0.26, 0.18))
rock = M("M_aka_rock_red", (0.56, 0.38, 0.30)); rock2 = M("M_aka_rock_red_dark", (0.42, 0.28, 0.23))
soil = P['soil']
rnd = random.Random(12)

# zemin: sıkışmış toprak + kaya duvar (arkada)
K.cyl(root, "trampled", (0.0, 2.2, 0.01), 4.6, 0.02, soil, segs=20)       # çiğnenmiş toprak (oyunda arazi zemini altta)
S2.strata_cliff(root, "wall", -7.5, 7.5, 6.0, 9.5, -0.4, 4.6, [rock, rock2, rock], seed=3, jag=(True, True, True, False), out=1.0,
                layer_h=(0.7, 1.4), fallen=3)
for k, (x, y, sz) in enumerate(((-5.6, 5.6, (3.4, 2.6, 2.6)), (6.0, 5.4, (3.0, 2.4, 2.0)), (-1.0, 8.6, (4.0, 3.0, 2.4)))):
    S2.rock_mass(root, "wall_r%d" % k, (x, y, sz[2] / 2 + (4.4 if k == 2 else 0.0)), sz, rock2 if k else rock, seed=4 + k, sub=2, rough=0.2,
                 bottom=(4.2 if k == 2 else -0.3))

# ---------------------------------------------------------------- çadır (A tipi, kaya duvara yaslı): sırt Y boyunca
TX, TY0, TY1, TH, TWh = -2.6, 2.2, 5.4, 1.9, 1.5
ang = math.atan2(TH, TWh)
L = math.hypot(TH, TWh) + 0.1
for s in (-1, 1):
    K.box(root, "tent_s%d" % s, (TX + s * TWh / 2, (TY0 + TY1) / 2, TH / 2), (L, TY1 - TY0, 0.03), canvas, col=True, rot=(0, s * ang, 0))
    K.box(root, "tent_patch%d" % s, (TX + s * (TWh / 2 + 0.03), (TY0 + TY1) / 2 + 0.6 * s, TH / 2 + 0.2), (0.6, 0.8, 0.02), canvas2,
          rot=(0, s * ang, 0))
PH.beam(root, "ridge", (TX, TY0 - 0.25, TH + 0.04), (TX, TY1 + 0.2, TH + 0.04), 0.06, 0.06, Q['wood'])
for y in (TY0 - 0.2, TY1 + 0.15):
    K.box(root, "tpole%d" % int(y * 10), (TX, y, TH / 2), (0.06, 0.06, TH + 0.05), Q['wood'], col=True)
for s in (-1, 1):            # gergi ipleri + kazık
    for y in (TY0 - 0.2, TY1 + 0.15):
        A.pipe(root, "guy%d_%d" % (s, int(y * 10)), (TX, y, TH), (TX + s * 2.0, y + (-0.6 if y < 3 else 0.6), 0.05), 0.008, P['rope'], segs=4)
        K.box(root, "peg%d_%d" % (s, int(y * 10)), (TX + s * 2.0, y + (-0.6 if y < 3 else 0.6), 0.08), (0.04, 0.04, 0.2), Q['wood'])
for k, x in enumerate((TX - 0.42, TX + 0.42)):   # yatak ruloları
    K.box(root, "bedroll%d" % k, (x, (TY0 + TY1) / 2, 0.06), (0.62, 1.9, 0.1), Q['futon'])
    K.cyl(root, "bedroll_r%d" % k, (x, TY1 - 0.35, 0.16), 0.13, 0.6, Q['black'], segs=10, axis='X')

# ---------------------------------------------------------------- kamp ateşi + üç ayak + demlik
FX, FY = 0.6, 1.2
for i in range(10):
    a = 2 * math.pi * i / 10
    S2.rock_mass(root, "ring%d" % i, (FX + math.cos(a) * 0.62, FY + math.sin(a) * 0.62, 0.1), (0.3, 0.28, 0.24), rock2, seed=20 + i, sub=1, rough=0.25,
                 col=False)
RK.colonly_box(root, "fire_c", (FX, FY, 0.2), (1.4, 1.4, 0.4))
K.cyl(root, "ash", (FX, FY, 0.03), 0.5, 0.04, P['ash'], segs=12)
for i in range(4):
    a = i * math.pi / 2 + 0.4
    RK.log(root, "flog%d" % i, (FX + math.cos(a) * 0.45, FY + math.sin(a) * 0.45, 0.08), (FX + math.cos(a) * 0.05, FY + math.sin(a) * 0.05, 0.22),
           0.06, P['char'], col=False, segs=6)
K.cyl(root, "embers", (FX, FY, 0.09), 0.3, 0.06, Q['ember'], segs=10)
for k in range(3):
    a = k * 2.1
    fo = K.cyl(root, "flame%d" % k, (FX + math.cos(a) * 0.08, FY + math.sin(a) * 0.08, 0.38 - k * 0.04), 0.1 - k * 0.015, 0.55 - k * 0.1, Q['flame'],
               segs=6, r2=0.005)
    an.sway("flame%d" % k, (FX + math.cos(a) * 0.08, FY + math.sin(a) * 0.08, 0.12), [fo], amp=(9.0, 7.0), k=(2, 3), phase=(k * 1.4, k * 0.7),
            length=0.2)
for i in range(3):
    a = i * 2 * math.pi / 3 + 0.3
    A.pipe(root, "tri%d" % i, (FX + math.cos(a) * 0.75, FY + math.sin(a) * 0.75, 0.0), (FX, FY, 1.35), 0.025, Q['wood'], segs=5)
A.pipe(root, "hook", (FX, FY, 1.35), (FX, FY, 0.85), 0.006, Q['iron'], segs=4)
pot = A.lathe(root, "kettle", [(0.0, 0.0), (0.16, 0.0), (0.19, 0.1), (0.16, 0.22), (0.06, 0.26), (0.0, 0.27)], Q['iron'], segs=12, center=(FX, FY, 0.58))
an.sway("kettle", (FX, FY, 1.35), [pot], amp=(1.5, 1.2), k=(1, 1), length=0.5)
# oturma kütükleri
for k, (x, y, yaw) in enumerate(((FX - 1.6, FY + 0.2, 1.4), (FX + 1.5, FY + 0.6, -1.2))):
    RK.log(root, "seat%d" % k, (x - math.cos(yaw) * 0.6, y - math.sin(yaw) * 0.6, 0.22), (x + math.cos(yaw) * 0.6, y + math.sin(yaw) * 0.6, 0.22),
           0.22, Q['wood_l'], col=True, segs=8, end_m=Q['wood'])

# ---------------------------------------------------------------- gizleme bezi (iki direk arası, dalgalanır)
BX0, BX1, BY, BZ = 1.8, 5.6, 3.6, 2.3
for k, x in enumerate((BX0, BX1)):
    K.cyl(root, "cpole%d" % k, (x, BY, BZ / 2), 0.05, BZ + 0.1, Q['wood'], segs=6, col=True)
A.sag_rope(root, "c_rope", (BX0, BY, BZ), (BX1, BY, BZ), 0.06, 0.012, P['rope'])
o = A.cloth(root, "camo", BX1 - BX0 - 0.2, 1.9, 6, 4, [camo, camo2], mat_fn=lambda u, v: 1 if (math.sin(u * 13) + math.cos(v * 9 + u * 4)) > 0.6 else 0,
            origin=((BX0 + BX1) / 2, BY, BZ - 0.05), thick=0.008)
an.sheet("camo", o, (BX0 + 0.1, BY, BZ - 0.05), (BX1 - 0.1, BY, BZ - 0.05), 1.9, cols=4, nseg=3, amp=7.0, k=1, lag=0.5, col_lag=0.4)
RK.colonly_box(root, "camo_c", ((BX0 + BX1) / 2, BY, 1.25), (BX1 - BX0, 0.12, 1.9))
# arkasında: rulo sandığı + katlı pelerin
K.box(root, "chest", (3.6, 4.6, 0.25), (0.9, 0.5, 0.5), Q['wood_l'], col=True)
K.box(root, "cloak_fold", (3.6, 4.6, 0.55), (0.7, 0.4, 0.1), Q['black'])
AK.cloud(root, "cloak_fold_cl", (3.6, 4.39, 0.55), 0.06, Q['red'], Q['white'])

# ---------------------------------------------------------------- şapka direği: iki kasa şapka, şeritler sallanır
HX, HY = -0.6, 3.2
K.cyl(root, "hatpole", (HX, HY, 0.9), 0.05, 1.8, Q['wood'], segs=6, col=True)
PH.beam(root, "hatarm", (HX - 0.5, HY, 1.62), (HX + 0.5, HY, 1.62), 0.05, 0.05, Q['wood'])
for k, dx in enumerate((-0.45, 0.45)):
    parts, strips, bell = AK.kasa_hat(root, "hat%d" % k, (HX + dx, HY, 1.6), Q, r=0.34)
    for j, st in enumerate(strips):
        top = (st.location.x, st.location.y, 1.6)
        an.sway("hat%d_st%d" % (k, j), top, [st], amp=(6.0, 3.0), k=(1, 1), phase=(j * 0.6 + k, j * 0.4), length=0.3)
    an.sway("hat%d_bell" % k, (bell.location.x, bell.location.y, 1.6), [bell], amp=(5.0, 4.0), k=(1, 1), phase=(k * 2.0, k), length=0.06)

# yaprak / dal döküntüsü + çalı
S2.rubble(root, "stones", (-4.5, 0.5, 0.0), 2.0, 8, 31, [rock, rock2], size=(0.15, 0.5))
RK.bush(root, "bush0", (-5.8, 2.8, 0.0), 0.7, P, seed=2)
RK.bush(root, "bush1", (5.4, 1.8, 0.0), 0.6, P, seed=3)

RK.figure(cx, "fig", 1.6, -0.8, 0.0)
sys.argv.append("--fast")
t = RK.finish(root, NAME, an, view=(25, 20), details=(
    ("arka", (-9.0, 12.0, 6.0), (0.0, 2.5, 1.0), 28),
    ("yakin", (2.6, -2.4, 1.6), (0.0, 2.2, 0.9), 30),
), check_frames=())
V.info(root, NAME, (0.0, -0.5, 0.0), "tris=%d ates=(%.1f,0,%.1f)" % (t, FX, -FY))
