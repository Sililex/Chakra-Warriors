"""NAMI — deniz feneri (cities2.txt nami: "6 fener, 7 dalgakıran"). Kanon: Great_Naruto_Bridge.png (refs/villages_small/nami)
— kasaba burnundaki iskele ucunda beyaz, ince silindir fener kulesi, tepesi koyu başlıklı.
Düzen: su 0, taban -3. Dalgakıran ucunda 5 m yarıçaplı taş baş (üst 2,4; ön yarısı kayalık mahmuz), kuleye bağlanan 3 m
genişlikte iskele kolu (-Y, modülün dalgakırana bağlandığı yer). Kule: beyaz sıvalı silindir r 1,5, 2,4 -> 13,0; dışında
kuleye gömülü konsol taş basamaklı helezon merdiven (r 1,5..2,6; rıht 0,153, basış 0,34 yürüme çizgisinde, her 12 rıhtta
2,4 m düz sahanlık; dış kenarda 1,1 m korkuluk), galeri (r 2,9, korkuluklu) -> ışık odası (cam silindir r 1,1, koyu
metal kubbe, havalandırma topu), galeriden ışık odasına kapı. Işık odasında dönen mercek davulu (iki karşılıklı parlak
mercek yüzü, emissive) -> fener ışığı döner (4 sn'de 1 tur). Kule dibinde kapı, tepe (kubbe) kanondaki gibi koyu, gövde düz beyaz.
Hareket: mercek davulu döner, galerideki rüzgâr flaması dalgalanır, kaya mahmuzunda köpük.
"""
import sys, os, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
from mathutils import Vector, Matrix
import asset_kit as K
import _prop_anim as A
import _pass_helpers as PH
import _kiri_kit as KK
import _rural_kit as RK
import _small_kit2 as S

NAME = "nami_lighthouse"
root, P, an, cx = S.setup(NAME, 'kiyi')
S.village(P, 'nami')
BED = -3.0
HZ = 2.4                     # baş üstü
RT = 1.5                     # kule yarıçapı
ZG = 12.5                    # galeri döşemesi
cc, ccd = P['concrete'], P['concrete_dk']
white = P['white']; red = P['patch']

# ---------------------------------------------------------------- dalgakıran başı (taş tambur) + kaya mahmuzu + iskele kolu
KK.drum(root, "head", 0, 0, 5.0, BED, HZ, ccd, segs=28, col=True)
K.cyl(root, "head_cap", (0, 0, HZ + 0.02), 5.0, 0.04, cc, segs=28)
S.colonly(root, "head_walk", (0, 0, HZ - 0.1), (7.0, 7.0, 0.2))
for k in range(28):          # taş blok kuşakları (derz) — dış yüzde kabarık bloklar
    a = 2 * math.pi * (k + 0.5) / 28
    for r_ in range(3):
        z = -0.6 + r_ * 1.0
        aa = a + (0.5 * 2 * math.pi / 28 if r_ % 2 else 0)
        K.box(root, "hb%d_%d" % (k, r_), (5.03 * math.cos(aa), 5.03 * math.sin(aa), z + 0.45), (0.12, 1.05, 0.9), cc if (k + r_) % 3 else ccd, rot=(0, 0, aa))
K.cyl(root, "moss_ring", (0, 0, 0.05), 5.12, 0.35, P['moss'], segs=28, cap=False)
rnd = random.Random(3)
for i in range(10):          # deniz yönünde kaya mahmuzu (dalga kırar)
    a = math.radians(30 + i * 12)
    r = 5.6 + rnd.uniform(0, 1.6)
    S.rock_mass(root, "rip%d" % i, (r * math.cos(a), r * math.sin(a), -0.4), (2.2, 1.8, 2.6), ccd if i % 2 else P['stone'], seed=i, sub=1, rough=0.2, bottom=BED)
    if i % 3 == 0:
        S.foam_ring(root, an, "foam%d" % i, r * math.cos(a), r * math.sin(a), 1.0, P, k=2, phase=i * 0.9, amp=0.06)
# iskele kolu (dalgakırana bağlanan uç, -Y)
RK.block(root, "arm", -1.5, 1.5, -11.0, -4.6, BED, HZ, ccd)
K.box(root, "arm_top", (0, -7.8, HZ + 0.02), (3.0, 6.4, 0.04), cc)
S.colonly(root, "arm_walk", (0, -7.8, HZ - 0.1), (3.0, 6.4, 0.2))
for s_ in (-1, 1):
    S.coursed(root, "arm_f%d" % s_, (s_ * 1.5, -11.0), (s_ * 1.5, -4.8), -0.8, HZ, cc, ccd, out=(s_, 0), bw=1.4, bh=0.6, seed=3 + s_)
    K.box(root, "arm_moss%d" % s_, (s_ * 1.52, -7.9, 0.05), (0.04, 6.2, 0.3), P['moss'])
# baş korkuluğu (merdiven başlangıcı ve iskele kolu ağzı açık)
pts = []
for k in range(23):
    a = math.radians(-60 + k * 12.5)
    pts.append((4.85 * math.cos(a), 4.85 * math.sin(a), HZ))
RK.rail(root, "head_rl", pts, P, m=P['iron'], spacing=1.6)

# ---------------------------------------------------------------- kule (beyaz silindir) + kapı + kırmızı kuşak
KK.drum(root, "tower", 0, 0, RT, HZ, ZG, white, segs=24, col=True)
K.cyl(root, "plinth", (0, 0, HZ + 0.3), RT + 0.15, 0.6, cc, segs=24)
S.door(root, "door", (0.0, -RT - 0.02, HZ), 0.95, 2.05, '-Y', P, leaf_m=P['blue3'])
for i, (a, z) in enumerate(((150, 5.4), (300, 8.2), (60, 10.4))):
    aa = math.radians(a)
    K.box(root, "slot%d" % i, ((RT + 0.01) * math.cos(aa), (RT + 0.01) * math.sin(aa), z), (0.06, 0.35, 0.8), P['glass'], rot=(0, 0, aa))

# ---------------------------------------------------------------- helezon merdiven (baş -> galeri), kapının sağından başlar
a_end, n, R = S.helix_stair(root, "hx", 0, 0, RT, RT + 1.1, HZ, ZG, math.radians(-60), P, m=cc, m_side=ccd, post_m=P['iron'])

# ---------------------------------------------------------------- galeri + ışık odası
KK.ring(root, "gallery", 0, 0, RT - 0.1, 2.9, ZG - 0.25, ZG, cc, segs=28)
S.colonly(root, "gallery_walk", (0, 0, ZG - 0.1), (5.6, 5.6, 0.2))
for k in range(14):          # galeri konsolları
    a = 2 * math.pi * k / 14
    PH.beam(root, "gcons%d" % k, (RT * math.cos(a), RT * math.sin(a), ZG - 1.1), (2.7 * math.cos(a), 2.7 * math.sin(a), ZG - 0.28), 0.14, 0.16, ccd)
# galeri korkuluğu (merdiven ağzı açık: a_end çevresinde 1,2 m boşluk)
gap = 1.2 / 2.8
pts = []
for k in range(41):
    a = a_end + gap / 2 + (2 * math.pi - gap) * k / 40
    pts.append((2.82 * math.cos(a), 2.82 * math.sin(a), ZG))
RK.rail(root, "gal_rl", pts, P, m=P['iron'], spacing=1.4)
# ışık odası: alt duvar (r 1,15, ZG..ZG+0,9) + cam silindir + dikmeler + kubbe
LZ0, LZ1 = ZG, ZG + 2.6
KK.drum(root, "lroom_base", 0, 0, 1.15, LZ0, LZ0 + 0.9, white, segs=16, col=True)
glass = K.mat("M_lighthouse_glass", (0.70, 0.86, 0.92), rough=0.05)
glass.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.35
glass.surface_render_method = 'BLENDED'
K.cyl(root, "lroom_glass", (0, 0, LZ0 + 0.9 + 0.85), 1.08, 1.7, glass, segs=16, cap=False)
S.colonly(root, "lroom_c", (0, 0, LZ0 + 1.3), (2.2, 2.2, 2.6))
for k in range(8):
    a = 2 * math.pi * (k + 0.5) / 8
    K.box(root, "mull%d" % k, (1.1 * math.cos(a), 1.1 * math.sin(a), LZ0 + 1.75), (0.07, 0.07, 1.7), P['iron'], rot=(0, 0, a))
K.cyl(root, "lroom_ring", (0, 0, LZ1 + 0.02), 1.25, 0.12, P['iron'], segs=16)
dome = A.lathe(root, "dome", [(1.3, LZ1 + 0.08), (1.1, LZ1 + 0.45), (0.7, LZ1 + 0.85), (0.25, LZ1 + 1.05), (0.0, LZ1 + 1.1)], K.mat("M_lighthouse_cap_dark", (0.16, 0.17, 0.19), rough=0.5, metal=0.4), segs=16)
K.cyl(root, "vent", (0, 0, LZ1 + 1.25), 0.18, 0.3, P['iron'], segs=8)
bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=8, v_segments=6, radius=0.2, matrix=Matrix.Translation((0, 0, LZ1 + 1.55)))
S.obj_from_bm(root, "vent_ball", bm, P['iron'], smooth=True)
# ışık odası kapısı (galeriden) — demir çerçeveli alçak kapı
ad = a_end + math.pi * 0.15
K.box(root, "ldoor", (1.17 * math.cos(ad), 1.17 * math.sin(ad), LZ0 + 0.85), (0.08, 0.75, 1.7), P['blue3'], rot=(0, 0, ad))
K.box(root, "ldoor_fr", (1.2 * math.cos(ad), 1.2 * math.sin(ad), LZ0 + 0.85), (0.06, 0.9, 1.82), P['iron'], rot=(0, 0, ad))

# ---------------------------------------------------------------- dönen mercek davulu (emissive mercekler)
lens_m = K.mat("M_lighthouse_lens", (1.0, 0.95, 0.75), emit=(1.0, 0.92, 0.6))
lens_m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 6.0
LC = LZ0 + 1.7
objs = [K.cyl(root, "lens_drum", (0, 0, LC), 0.42, 0.9, P['bronze'], segs=12),
        K.cyl(root, "lens_ped", (0, 0, LZ0 + 0.95), 0.12, 0.4, P['iron'], segs=8)]
for s_ in (-1, 1):
    objs.append(K.cyl(root, "lens%d" % s_, (s_ * 0.44, 0, LC), 0.34, 0.08, lens_m, segs=14, axis='X'))
    for rr in (0.22, 0.32):   # Fresnel halkaları
        objs.append(K.cyl(root, "lensr%d_%d" % (s_, int(rr * 100)), (s_ * 0.49, 0, LC), rr, 0.03, P['bronze'], segs=14, axis='X', cap=False))
S.rotate_z(an, "lens_rot", (0, 0, LC), objs[:1] + objs[2:], turns=1)
K.box(root, "lamp_core", (0, 0, LZ0 + 1.25), (0.2, 0.2, 0.2), P['warm'])

# ---------------------------------------------------------------- galeri flaması (direk + bayrak)
fpx, fpy = -2.6 * math.cos(a_end), -2.6 * math.sin(a_end)
K.box(root, "flag_pole", (fpx, fpy, ZG + 1.6), (0.07, 0.07, 3.2), P['iron'], col=True)
PH.beam(root, "flag_arm", (fpx, fpy, ZG + 3.1), (fpx + 0.45, fpy, ZG + 3.1), 0.04, 0.04, P['iron'])
fl = A.cloth(root, "flag", 0.35, 1.0, 2, 5, [P['patch']], origin=(fpx + 0.25, fpy, ZG + 3.08), thick=0.006)
an.sheet("flag", fl, (fpx + 0.075, fpy, ZG + 3.08), (fpx + 0.425, fpy, ZG + 3.08), 1.0, cols=2, nseg=4, amp=14.0, k=2, lag=0.8, col_lag=0.3)

RK.water_plane(cx, -40, 40, -40, 40, z=0.0, bed=BED)
RK.figure(cx, "fig_head", 2.5, -3.0, HZ)
RK.figure(cx, "fig_gal", 2.2 * math.cos(a_end + 0.6), 2.2 * math.sin(a_end + 0.6), ZG)
RK.finish(root, NAME, an, view=(35, 14), zoom=0.85, details=(
    ("detail_lantern", (5.0, -6.5, ZG + 3.5), (0.0, 0.0, ZG + 1.4), 30),
    ("detail_stair", (8.0, -9.0, 6.0), (0.0, 0.0, 6.0), 32),
))
