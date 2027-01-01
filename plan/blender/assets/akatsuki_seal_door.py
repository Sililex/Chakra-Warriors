"""Akatsuki sığınağı girişi: mühürlü kaya kapı (Gōfū Kekkai / Beş Mühür Bariyeri).
Kaynaklar (refs/akatsuki/hideout, naruto.fandom api.php ile indirildi 2026-12-16):
  Five-Seal_Barrier.PNG       : kızıl-kahve, katman katman kaya yüzünde beyaz kâğıt, çift kırmızı çerçeve, ortada kırmızı 禁
  Deidara_opening_passage.PNG : mağara ağzı nehir kenarında, yağmurlu; ağzın üstünde sarkan bitki, içerisi karanlık
  Kazekage_Rescue_Team.png    : Rüzgâr-Nehir sınırı kızıl kayalık, düz taşlık zemin
  Sealing_Tag_Barrier_1/2.png : bariyerin diğer dört mührü kapıdan uzakta ayrı noktalara yapıştırılmış küçük kâğıtlar
Ortak tasarım: kızıl-kahve tabakalı kaya yarı (24 m geniş, 15 m yüksek), ağız 6,4 x 6,8 m; ağzı DEV yuvarlak kaya kapatır
(yassı ön yüz, 2,2 m kare 禁 mührü). Kaya ayrı düğüm 'seal_boulder' (oyun mühür bozulunca kaydırır / kırar: alt nesneleri
kaya + mühür). Ağzın arkasında 7 m tünel (sığınağa iç mekân geçişi), sonunda karanlık. Önde düz taş sahanlık + dağınık kaya;
bariyerin 4 küçük mührü: iki yan kaya yüzünde, iki öndeki tek kayada. Ağız üstünden sarkan sarmaşık (salınır).
Orijin = kaya kapının önündeki zemin ortası, ön -Y (glb +Z), taban z=0.
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _vbld as V
import bpy, bmesh
from mathutils import Vector
from _vbld import K, A, PH, KK, RK, S1, S2, IK

NAME = "akatsuki_seal_door"
root, P, an, cx = V.setup(NAME, 'tani', group="akatsuki")
M = K.mat
rock = M("M_aka_rock_red", (0.56, 0.38, 0.30)); rock2 = M("M_aka_rock_red_dark", (0.42, 0.28, 0.23))
rock3 = M("M_aka_rock_red_light", (0.66, 0.48, 0.38))
dark = M("M_interior_dark", (0.03, 0.03, 0.04), rough=1.0)
paper = M("M_paper_seal", (0.95, 0.93, 0.86)); red = M("M_seal_red", (0.74, 0.12, 0.10), rough=0.8)
moss = M("M_moss", (0.32, 0.42, 0.22))
rnd = random.Random(16)

# ---------------------------------------------------------------- kaya yarı (ağız çevresinde çerçeve kütleler, tabakalı)
MX, MZ = 3.2, 6.8          # ağız yarı eni, yüksekliği
Y_FACE = 1.6
SEG = ((-13.0, -8.2, 10.4, 6.5), (-8.6, -MX - 0.2, 14.4, 9.0), (MX + 0.2, 8.0, 15.4, 9.0), (7.6, 12.8, 11.2, 7.0))
for i, (x0, x1, ztop, dep) in enumerate(SEG):
    S2.strata_cliff(root, "cliff%d" % i, x0, x1, Y_FACE + (0.8 if i in (0, 3) else 0.0), Y_FACE + dep, -0.6, ztop, [rock, rock2, rock3, rock],
                    seed=3 + i, jag=(i == 0, i == 3, True, True), out=1.2, layer_h=(1.0, 1.9), fallen=3)
    for k in range(2):     # tepede yuvarlanmış kaya başları (silüet kutu gibi düz kalmasın)
        S2.rock_mass(root, "crown%d_%d" % (i, k), (x0 + (x1 - x0) * (0.3 + 0.4 * k), Y_FACE + dep * (0.35 + 0.3 * k), ztop + 0.3),
                     (rnd.uniform(2.6, 4.0), rnd.uniform(2.8, 4.2), rnd.uniform(1.6, 2.8)), rock3 if k else rock, seed=20 + i * 3 + k, sub=2,
                     rough=0.22, bottom=ztop - 0.8)
S2.strata_cliff(root, "lintel", -MX - 1.0, MX + 1.0, Y_FACE + 0.2, Y_FACE + 9.0, MZ, 15.0, [rock2, rock, rock3], seed=9,
                jag=(False, False, True, True), out=0.9, layer_h=(0.9, 1.6), fallen=0)
S2.rock_mass(root, "lintel_crown", (0.0, Y_FACE + 4.5, 15.3), (6.0, 5.0, 2.4), rock, seed=31, sub=2, rough=0.2, bottom=14.4)
# tünelin arkası kapalı (arkadan bakınca delik yok)
RK.block(root, "back_plug", -MX - 0.4, MX + 0.4, Y_FACE + 7.9, Y_FACE + 9.0, -0.4, MZ + 0.4, rock2)
# ağız kemeri: kırık kenar taşları (ağzın iç yüzü)
for i in range(9):
    a = math.pi * i / 8
    x = math.cos(a) * (MX + 0.15); z = 0.6 + math.sin(a) * (MZ - 0.6)
    S2.rock_mass(root, "arch%d" % i, (x, Y_FACE + 0.3, z), (1.5, 1.6, 1.4), rock2 if i % 2 else rock, seed=40 + i, sub=1, rough=0.25)
# tünel (arkaya 7 m): kaba duvar + tavan + taban, sonunda karanlık perde
TL = 7.0
for s in (-1, 1):
    S2.rock_mass(root, "tun_w%d" % s, (s * (MX + 0.6), Y_FACE + 0.8 + TL / 2, MZ / 2), (1.6, TL + 1.0, MZ + 0.8), rock2, seed=60 + s, sub=2, rough=0.12)
S2.rock_mass(root, "tun_top", (0, Y_FACE + 0.8 + TL / 2, MZ + 0.5), (2 * MX + 2.0, TL + 1.0, 1.6), rock2, seed=63, sub=2, rough=0.12)
RK.block(root, "tun_floor", -MX, MX, Y_FACE - 0.4, Y_FACE + TL + 1.0, -0.4, 0.0, rock2)
K.box(root, "tun_end", (0, Y_FACE + TL + 0.8, MZ / 2), (2 * MX + 1.0, 0.1, MZ + 1.0), dark)
# önde taş sahanlık + yassı döşeme taşları
RK.block(root, "ledge", -9.0, 9.0, -6.0, Y_FACE + 0.2, -0.6, 0.0, rock3)
for i in range(26):
    x = rnd.uniform(-8, 8); y = rnd.uniform(-5.5, 0.6)
    if abs(x) < 3.0 and y > -2.5:
        continue
    K.box(root, "flag%d" % i, (x, y, 0.03), (rnd.uniform(0.6, 1.4), rnd.uniform(0.5, 1.1), 0.08), rock if i % 3 else rock2,
          rot=(0, 0, rnd.uniform(-0.4, 0.4)))
S2.rubble(root, "rubble_l", (-6.5, -0.5, 0.0), 2.4, 10, 5, [rock, rock2], z=0.0, size=(0.2, 0.7))
S2.rubble(root, "rubble_r", (7.0, 0.0, 0.0), 2.2, 9, 6, [rock, rock3], z=0.0, size=(0.2, 0.6))

# ---------------------------------------------------------------- mühürlü kaya (ayrı düğüm)
BY, BZ, BR = Y_FACE - 0.2, 3.5, 3.6
g = PH.empty(root, "seal_boulder", (0, BY, 0.0), 0.0)
bm = bmesh.new()
bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.0)
ph = [rnd.uniform(0, 6.28) for _ in range(4)]
YF = -2.05                                   # yassı ön yüz (mühür buraya)
for v in bm.verts:
    p = v.co.copy()
    d = 1.0 + 0.07 * math.sin(3.3 * p.x + ph[0]) * math.sin(2.9 * p.z + ph[1]) + 0.04 * math.sin(7.0 * p.y + ph[2])
    q = Vector((p.x * BR * d, p.y * 2.4 * d, p.z * BR * 0.98 * d))
    if q.y < YF:
        q.y = YF + (q.y - YF) * 0.06
    v.co = q + Vector((0, 0, BZ))
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
K.mesh_obj(g, "boulder", bm, rock, col=True)
# yosun lekesi (üst yüzde, yağmur yönü)
S2.rock_mass(g, "boulder_moss", (0.6, 0.2, BZ + BR * 0.9), (2.6, 2.4, 0.5), moss, seed=71, sub=1, rough=0.2, col=False)
# 禁 mührü: kâğıt + çift kırmızı çerçeve + kanji (kayanın yassı ön yüzü)
ty = YF - 0.03
TW = 2.2
K.box(g, "tag", (0, ty, BZ + 0.2), (TW, 0.02, TW), paper)
for k, (w, t) in enumerate(((TW - 0.12, 0.07), (TW - 0.34, 0.03))):
    for s in (-1, 1):
        K.box(g, "tag_fv%d%d" % (k, s), (s * w / 2, ty - 0.015, BZ + 0.2), (t, 0.012, w), red)
        K.box(g, "tag_fh%d%d" % (k, s), (0, ty - 0.015, BZ + 0.2 + s * w / 2), (w + t, 0.012, t), red)
IK.kanji(g, "tag_kanji", "禁", (0, ty - 0.02, BZ + 0.18), 1.45, red, depth=0.008)
# kâğıdın kalkık köşesi (rüzgârla hafif kıvrık, durağan)
K.box(g, "tag_curl", (TW / 2 - 0.12, ty - 0.06, BZ + 0.2 - TW / 2 + 0.12), (0.3, 0.02, 0.3), paper, rot=(0.5, 0.2, 0.6))

# ---------------------------------------------------------------- bariyerin diğer 4 mührü (küçük kâğıtlar)
def small_tag(nm, c, yaw, tilt=0.0):
    e = PH.empty(root, nm, c, yaw)
    K.box(e, nm + "_p", (0, -0.01, 0), (0.42, 0.015, 0.62), paper, rot=(tilt, 0, 0))
    for s in (-1, 1):
        K.box(e, nm + "_fv%d" % s, (s * 0.18, -0.02, 0), (0.025, 0.01, 0.55), red)
        K.box(e, nm + "_fh%d" % s, (0, -0.02, s * 0.26), (0.38, 0.01, 0.025), red)
    IK.kanji(e, nm + "_k", "禁", (0, -0.028, 0), 0.3, red, depth=0.005)


small_tag("seal2", (-7.6, Y_FACE - 0.85, 2.4), math.radians(12))
small_tag("seal3", (8.1, Y_FACE - 0.9, 2.1), math.radians(-14))
S2.rock_mass(root, "post_rock_l", (-5.5, -4.2, 1.0), (1.9, 1.6, 2.4), rock, seed=81, sub=2, rough=0.18, bottom=-0.3)
S2.rock_mass(root, "post_rock_r", (5.8, -3.6, 0.9), (1.7, 1.5, 2.1), rock3, seed=82, sub=2, rough=0.18, bottom=-0.3)
small_tag("seal4", (-5.5, -5.05, 1.25), math.radians(5))
small_tag("seal5", (5.8, -4.32, 1.1), math.radians(-8))

# ---------------------------------------------------------------- sarkan bitki (ağzın üstü) + yosun
for i, x in enumerate((-2.4, -0.9, 0.7, 2.2)):
    S2.ivy(root, an, "ivy%d" % i, (x, Y_FACE - 0.55, MZ + 0.35), P, n=5 + (i % 2) * 2, drop=0.45, out=(0, -1), phase=i * 1.1, m=P['leaf'])
for i in range(5):
    S2.rock_mass(root, "moss%d" % i, (rnd.uniform(-11, 11), Y_FACE - 0.6, rnd.uniform(0.0, 0.3)), (rnd.uniform(1.0, 2.0), 0.9, 0.35), moss,
                 seed=90 + i, sub=1, rough=0.2, col=False)

# ---------------------------------------------------------------- bitiş: kaya düğümü birleştirilmez
keep = [o.name for o in g.children_recursive] + [o.name for o in root.children_recursive if o.name.startswith("seal")]
RK.consolidate(root, keep=keep, an=an)
door = (0.0, BY - 2.4, 0.0)
RK.figure(cx, "fig", 1.6, -2.0, 0.0)
sys.argv.append("--fast")
t = RK.finish(root, NAME, an, view=(25, 14), merge=False, details=(
    ("arka", (-14.0, -22.0, 9.0), (0.0, 1.0, 5.0), 30),
    ("yakin", (2.2, -6.0, 3.0), (0.0, BY - 2.0, 3.4), 30),
), check_frames=())
V.info(root, NAME, (0.0, -0.5, 0.0), "tris=%d tas_dugumu=seal_boulder (kaya+muhur) gecis_tunel_ucu_glb_z=%.1f" % (t, -(Y_FACE + TL)))
