"""TAKI prop: ŞELALE KENAR SUYU OLUĞU + SU TOKMAĞI — DUNYA_PLANI 8.2 (köy dev şelalenin arkasında). Şelalenin ana gövdesi
oyunun waterfalls sistemi; bu prop yalnız yapıya bağlı küçük akış: kaya basamağının dudağından taşan şelale kenar suyu
(ince su perdesi) -> taş çanak -> eğimli ahşap oluk (sehpalı) -> ağzından bambu su tokmağının (battari) kepçesine düşer ->
kepçe dolunca kol devrilir, su alttaki taş yalağa boşalır, kol geri düşerken tokmak ucu taş havana vurur (pirinç dövme).
Yalak taşınca küçük taş kanalla yere akar. Hepsi tek 4 sn döngü: 0-2,4 sn dolma (kol yavaşça eğilir), 2,4-2,8 devrilme +
boşalma, 2,8-3,3 geri dönüş + vuruş.
Hareket: kenar suyu perdesi + oluk akışı (köpük çizgileri), ağızdan düşen su, kol devrilmesi, kepçedeki su (dolup boşalır).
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
import _small_kit as S

NAME = "taki_falls_flume"
K.reset()
root = K.root(NAME)
P = S.pal('taki')
an = KK.Anim(root, NAME)
cx = RK.ctx(NAME)
N = KK.N

# ---------------------------------------------------------------- kaya basamağı (şelale kenarı) + dudak
RK.block(root, "cliff", -3.0, 3.0, 3.0, 6.0, 0.0, 3.4, P['stone_dk'])
RK.stone_face(root, "cf", (-3.0, 3.0), (3.0, 3.0), 0.0, 3.4, P['stone'], P['stone_dk'], out=(0, -1), seed=4, bw=1.1, bh=0.55)
RK.block(root, "lip", -0.7, 0.7, 2.8, 3.1, 3.2, 3.45, P['stone'])
K.box(root, "lip_moss", (0.0, 2.85, 3.3), (1.3, 0.08, 0.12), P['moss'])
K.box(root, "pool_top", (0.0, 4.4, 3.41), (1.8, 2.6, 0.03), P['water'])      # basamak üstündeki sığ şelale kenar suyu
# kenar suyu perdesi: kaya üstünden dudaktan çanağa
fall = [(0.0, 5.2, 3.43), (0.0, 3.1, 3.43), (0.0, 2.75, 3.3), (0.0, 2.62, 2.8), (0.0, 2.55, 2.45)]
S.flow(an, "fall", fall, P, w=0.9, lanes=(-0.6, -0.2, 0.2, 0.6), per_lane=3, k=2, side=(1, 0, 0), th=0.03)
# taş çanak (perdenin altında)
K.cyl(root, "bowl", (0.0, 2.35, 2.2), 0.55, 0.5, P['stone'], segs=14)
K.cyl(root, "bowl_w", (0.0, 2.35, 2.44), 0.45, 0.03, P['water'], segs=14)
K.cyl(root, "bowl_ped", (0.0, 2.35, 1.0), 0.3, 1.95, P['stone_dk'], segs=10, col=True)
# ---------------------------------------------------------------- eğimli ahşap oluk (çanaktan güneye)
A0 = Vector((0.0, 1.9, 2.25)); A1 = Vector((0.0, -1.2, 1.75))
PH.beam(root, "flume_bed", A0 - Vector((0, 0, 0.12)), A1 - Vector((0, 0, 0.12)), 0.42, 0.06, P['wood'])
for s in (-1, 1):
    PH.beam(root, "flume_side%d" % s, A0 + Vector((s * 0.19, 0, 0.0)), A1 + Vector((s * 0.19, 0, 0.0)), 0.05, 0.25, P['wood'])
for i, t in enumerate((0.15, 0.85)):
    q = A0.lerp(A1, t)
    for s in (-1, 1):
        PH.beam(root, "trestle%d_%d" % (i, s), (s * 0.5, q.y, 0.0), (s * 0.18, q.y, q.z - 0.15), 0.1, 0.1, P['wood_dk'], col=True)
    PH.beam(root, "tr_x%d" % i, (-0.45, q.y, q.z - 0.18), (0.45, q.y, q.z - 0.18), 0.1, 0.1, P['wood_dk'])
S.flow(an, "fl", [tuple(A0 + Vector((0, 0.2, -0.02))), tuple(A1 + Vector((0, 0, -0.02)))], P, w=0.3, lanes=(-0.4, 0.3), per_lane=4, k=3, side=(1, 0, 0), th=0.025)
# ağızdan düşen su (kepçeye) — sürekli ince akış
S.flow(an, "pour", [tuple(A1 + Vector((0, -0.05, -0.04))), tuple(A1 + Vector((0, -0.12, -0.25))), (0.0, -1.32, 1.12)], P, w=0.12, lanes=(0.0,), per_lane=4, k=4, side=(1, 0, 0), th=0.03, length=0.16)
# ---------------------------------------------------------------- su tokmağı (battari): kol Y boyunca, pivot ortada
PV = Vector((0.0, -2.3, 1.0))
for s in (-1, 1):
    K.box(root, "piv_post%d" % s, (s * 0.25, PV.y, 0.55), (0.12, 0.16, 1.1), P['wood_dk'], col=True)
PH.pipe(root, "axle", (-0.32, PV.y, PV.z), (0.32, PV.y, PV.z), 0.03, P['iron'], segs=6)
arm = []
arm.append(PH.beam(root, "arm", (0.0, PV.y + 1.05, PV.z), (0.0, PV.y - 1.25, PV.z), 0.14, 0.14, P['wood']))
# kepçe (kolun +Y ucu, oluk ağzının altında) — açık kutu
BYc = PV.y + 1.05
arm.append(K.box(root, "scoop_b", (0.0, BYc, PV.z + 0.02), (0.36, 0.5, 0.04), P['wood_dk']))
for s in (-1, 1):
    arm.append(K.box(root, "scoop_s%d" % s, (s * 0.17, BYc, PV.z + 0.14), (0.04, 0.5, 0.26), P['wood_dk']))
arm.append(K.box(root, "scoop_back", (0.0, BYc - 0.23, PV.z + 0.14), (0.36, 0.04, 0.26), P['wood_dk']))
# tokmak (kolun -Y ucu): dik ağır kafa
HY = PV.y - 1.2
arm.append(K.box(root, "hammer", (0.0, HY, PV.z - 0.25), (0.22, 0.22, 0.6), P['wood_dk']))
arm_o = A.merge(root, "battari_arm", arm)
an.rigid("arm", tuple(PV), [arm_o], tail=tuple(PV + Vector((0, 0.3, 0))), roll=(0, 0, 1))
# kepçedeki su: kolla birlikte döner + dolup boşalır (ayrı kemik, kolun çocuğu)
bm = bmesh.new()
bmesh.ops.create_cube(bm, size=1.0)
bmesh.ops.scale(bm, vec=(0.3, 0.44, 0.2), verts=bm.verts)
bmesh.ops.translate(bm, vec=(0.0, BYc + 0.02, PV.z + 0.14), verts=bm.verts)
wfill = K.mesh_obj(root, "scoop_water", bm, P['water'])
an.rigid("fill", (0.0, BYc, PV.z + 0.04), [wfill], parent="arm", tail=(0.0, BYc + 0.3, PV.z + 0.04), roll=(0, 0, 1))
# havan (tokmağın altında) + yalak (kepçenin devrildiği yer)
A.lathe(root, "mortar", [(0.0, 0.0), (0.32, 0.0), (0.34, 0.45), (0.2, 0.45), (0.16, 0.25), (0.0, 0.25)], P['stone'], segs=12, center=(0.0, HY, 0.0), col=True)
TY = BYc + 0.15
RK.block(root, "trough", -0.6, 0.6, TY - 0.4, TY + 0.4, 0.0, 0.45, P['stone'])
K.box(root, "trough_w", (0.0, TY, 0.465), (1.0, 0.6, 0.03), P['water'])
S.channel(root, "out", [(0.6, TY, 0.3), (2.6, TY - 0.6, 0.1)], P, w=0.16, d=0.12)
S.flow(an, "outfl", [(0.55, TY, 0.38), (0.75, TY, 0.3), (2.6, TY - 0.6, 0.12)], P, w=0.14, lanes=(0.0,), per_lane=3, k=2, side=(0, 0, 1), th=0.02)

T_FILL, T_TIP, T_BACK = 2.4, 2.8, 3.3
def arm_angle(tt):
    if tt < T_FILL:
        return -math.radians(6.0) * (tt / T_FILL) ** 1.5
    if tt < T_TIP:
        u = (tt - T_FILL) / (T_TIP - T_FILL)
        return -math.radians(6.0 + 26.0 * (1 - (1 - u) ** 2))
    if tt < T_BACK:
        u = (tt - T_TIP) / (T_BACK - T_TIP)
        a = -math.radians(32.0) * (1 - u * u)
        return a + math.radians(2.0) * math.sin(math.pi * u) * (u > 0.9)
    u = (tt - T_BACK) / (4.0 - T_BACK)
    return math.radians(1.5) * math.sin(math.pi * 2 * u) * (1 - u)      # vuruş sekmesi, 4 sn'de 0
def pose(f, ph, out):
    tt = 4.0 * (f % N) / N
    out["arm"] = (arm_angle(tt), 0.0, 0.0)
    if tt < T_FILL:
        sc = 0.1 + 0.9 * (tt / T_FILL)
    elif tt < T_TIP + 0.15:
        sc = max(0.05, 1.0 - (tt - T_FILL) / (T_TIP + 0.15 - T_FILL))
    else:
        sc = 0.05 + 0.05 * (tt - T_TIP - 0.15) / (4.0 - T_TIP - 0.15)
    out["fill"] = {'rot': (0.0, 0.0, 0.0), 'loc': (0.0, 0.0, 0.0)}
    pb_scale = (1.0, 1.0, sc)
    out["fill"] = {'mat': Matrix.Translation((0.0, BYc, PV.z + 0.04)), 'scale': (1.0, 1.0, max(0.05, sc))}
an.pose(pose)
S.plant(root, NAME, "flora_egrelti_A", (-2.2, 1.6, 0.0), scale=0.9)
S.plant(root, NAME, "flora_yosun_A", (2.0, 2.2, 0.0), scale=0.8)

RK.figure(cx, "fig", 1.6, -2.0, 0.0)
RK.finish(root, NAME, an, view=(55, 18), zoom=0.8, check_frames=(0, 150, 160, 180), details=(
    ("detail_battari", (4.5, -4.5, 2.2), (0.0, -1.5, 1.0), 32),
))
