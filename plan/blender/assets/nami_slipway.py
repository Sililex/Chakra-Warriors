"""NAMI — tekne çekek rampası (cities2.txt nami: "3 tekne çekekleri"; CW04 waves bölgesi: "Dalgalar • Tersane rampası ... Kızak
boyunca açık yol"). Kanon: Dalga Ülkesi yoksul balıkçı kasabası, ahşap tekneler (refs/villages_small/nami).
Düzen: rıhtım 1,5 (karada çakıl), su 0, taban -2,5. Rampa 5,6 m geniş, 1:7 eğim: y +6 (1,5) -> y -10,1 (-0,8) suya girer.
Rampada iki ahşap kızak rayı + traversler; üst yarıda kızak beşiği (V takozlar) üstünde çekilmiş balıkçı teknesi, burnundan
ırgata gergin halat; ırgat (el çarkı) rampa başında. İki yanda alçak taş istinat duvarı, sağ duvar üstü 1,4 m yaya yolu
(rıhtım kotunda) + suya inen demir merdiven; rampa dibinde köpük şeridi; sol yanda kazıklı iskeleye bağlı sandal.
Hareket: dalga köpüğü rampada iner çıkar, çekilmiş teknenin örtüsü rüzgârda kabarır, sandal yüzer, ırgat halatındaki işaret bezi.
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

NAME = "nami_slipway"
root, P, an, cx = S.setup(NAME, 'kiyi')
S.village(P, 'nami')
BED, QZ = -2.5, 1.5
RW = 5.6
Y_TOP, Y_BOT = 6.0, -10.1
Z_BOT = -0.8
slope = (QZ - Z_BOT) / (Y_TOP - Y_BOT)
zat = lambda y: Z_BOT + (y - Y_BOT) * slope
cc, ccd = P['concrete'], P['concrete_dk']

# ---------------------------------------------------------------- rıhtım (karada) + rampa kütlesi
RK.block(root, "quay", -10.0, 10.0, Y_TOP, Y_TOP + 6.0, BED, QZ, ccd)
K.box(root, "quay_top", (0, Y_TOP + 3.0, QZ + 0.02), (20.0, 6.0, 0.04), P['gravel'])
S.colonly(root, "quay_walk", (0, Y_TOP + 3.0, QZ - 0.1), (20.0, 6.0, 0.2))
K.side_prism(root, "ramp", [(Y_BOT, Z_BOT), (Y_TOP, QZ), (Y_TOP, BED), (Y_BOT, BED)], -RW / 2, RW / 2, cc)
K.ramp_col(root, "ramp_r", -RW / 2, RW / 2, Y_BOT, Y_TOP, Z_BOT, QZ, thick=0.5)
for i in range(16):        # traversler + iki ray (ray üstü ince, yürünür)
    y = Y_BOT + 0.4 + (Y_TOP - Y_BOT - 0.8) * i / 15
    K.box(root, "sleeper%d" % i, (0, y, zat(y) + 0.06), (RW - 0.6, 0.2, 0.12), P['wood_dk'], rot=(math.atan(slope), 0, 0))
for s_ in (-1, 1):
    PH.beam(root, "skid%d" % s_, (s_ * 0.9, Y_BOT, Z_BOT + 0.17), (s_ * 0.9, Y_TOP, QZ + 0.17), 0.16, 0.1, P['wood'])
# yan istinat duvarları (rampa boyunca, üstü rıhtım kotu) + sağda yaya yolu
for s_ in (-1, 1):
    x0, x1 = (s_ * RW / 2, s_ * (RW / 2 + 0.6)) if s_ > 0 else (s_ * (RW / 2 + 0.6), s_ * RW / 2)
    RK.block(root, "sidewall%d" % s_, min(x0, x1), max(x0, x1), Y_BOT + 3.0, Y_TOP, BED, QZ + 0.3, ccd)
RK.block(root, "pier_r", RW / 2 + 0.6, RW / 2 + 2.0, Y_BOT + 3.0, Y_TOP, BED, QZ, ccd)
K.box(root, "pier_r_top", (RW / 2 + 1.3, (Y_BOT + 3.0 + Y_TOP) / 2, QZ + 0.02), (1.4, Y_TOP - Y_BOT - 3.0, 0.04), cc)
S.colonly(root, "pier_r_walk", (RW / 2 + 1.3, (Y_BOT + 3.0 + Y_TOP) / 2, QZ - 0.1), (1.4, Y_TOP - Y_BOT - 3.0, 0.2))
S.coursed(root, "pier_face", (RW / 2 + 2.0, Y_BOT + 3.0), (RW / 2 + 2.0, Y_TOP), -0.8, QZ, cc, ccd, out=(1, 0), bw=1.5, bh=0.55, seed=6)
S.coursed(root, "pier_end", (RW / 2 + 0.6, Y_BOT + 3.0), (RW / 2 + 2.0, Y_BOT + 3.0), -0.8, QZ, cc, ccd, out=(0, -1), bw=1.0, bh=0.55, seed=7)
K.box(root, "moss_band", (RW / 2 + 2.02, (Y_BOT + 3.0 + Y_TOP) / 2, 0.05), (0.04, Y_TOP - Y_BOT - 3.0, 0.3), P['moss'])
# yaya yolu korkuluğu (rampa tarafı açık kenar)
RK.rail(root, "pier_rl", [(RW / 2 + 0.66, Y_BOT + 3.1, QZ + 0.3), (RW / 2 + 0.66, Y_TOP, QZ + 0.3)], P, m=P['wood_dk'])
# demir merdiven: yaya yolu dış yüzünden suya (iniş)
for k in range(8):
    z = QZ - 0.25 - k * 0.3
    K.box(root, "ladder_r%d" % k, (RW / 2 + 2.12, -1.0, z), (0.05, 0.5, 0.04), P['iron'])
for s_ in (-1, 1):
    PH.beam(root, "ladder_s%d" % s_, (RW / 2 + 2.12, -1.0 + s_ * 0.27, -0.9), (RW / 2 + 2.12, -1.0 + s_ * 0.27, QZ + 0.9), 0.05, 0.05, P['iron'])
# babalar
for i, (x, y) in enumerate(((RW / 2 + 1.7, Y_BOT + 3.4), (RW / 2 + 1.7, 0.5), (-RW / 2 - 0.3, Y_BOT + 3.4))):
    K.cyl(root, "bollard%d" % i, (x, y, QZ + 0.12 + (0.3 if x < 0 else 0)), 0.12, 0.24, P['iron'], segs=8, col=True)

# ---------------------------------------------------------------- kızak beşiği + çekilmiş tekne + ırgat
by = 1.0
for i, y in enumerate((by - 1.8, by + 1.6)):
    for s_ in (-1, 1):
        K.box(root, "chock%d_%d" % (i, s_), (s_ * 0.55, y, zat(y) + 0.42), (0.3, 0.5, 0.55), P['wood_dk'], rot=(math.atan(slope), s_ * 0.35, 0))
    K.box(root, "cradle%d" % i, (0, y, zat(y) + 0.24), (2.2, 0.5, 0.2), P['wood'], rot=(math.atan(slope), 0, 0))
boat = S.fishing_boat(root, "hauled", (0.0, by), 0.0, P, length=6.6, beam=2.0, z=zat(by) + 0.42)
# teknenin eğimle hizalanması: tüm parçaları (beşik eğimi) döndür
piv = Vector((0, by, zat(by) + 0.42))
Mrot = Matrix.Translation(piv) @ Matrix.Rotation(math.atan(slope), 4, 'X') @ Matrix.Translation(-piv)
for o in boat:
    o.data.transform(Mrot)
S.colonly(root, "hauled_c", (0, by, zat(by) + 1.2), (2.0, 6.4, 1.6), rot=(math.atan(slope), 0, 0))
# örtü (kamara arkasında yük ambarı üstü branda) — kabarır
tarp_m = K.mat("M_nami_tarp", (0.36, 0.52, 0.48), rough=0.95)
ty = by + 1.6; tz = zat(ty) + 0.42 + 1.12 + 0.18
bm = bmesh.new()
nu, nv = 8, 6
vs = [[bm.verts.new((-0.95 + 1.9 * i / nu, ty - 1.3 + 2.6 * j / nv, tz + 0.18 * math.sin(math.pi * i / nu) + (j / nv - 0.5) * 2.6 * slope)) for i in range(nu + 1)] for j in range(nv + 1)]
for j in range(nv):
    for i in range(nu):
        bm.faces.new([vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i]])
bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=0.012)
tarp = S.obj_from_bm(root, "tarp", bm, tarp_m)
RK.billow(an, "tarp", tarp, [(0, ty - 0.6, tz + 0.18), (0, ty + 0.6, tz + 0.2)], (0, 0, 1), 0.8, amp=0.07, k=1,
          edge_fn=lambda p: max(0.0, min(1.0, (0.95 - abs(p.x)) / 0.4)))
# ırgat (rampa başı, rıhtımda) + gergin halat teknenin baş babasına
wy = Y_TOP + 1.6
for s_ in (-1, 1):
    K.box(root, "winch_p%d" % s_, (s_ * 0.7, wy, QZ + 0.55), (0.16, 0.5, 1.1), P['wood_dk'], col=True)
K.cyl(root, "winch_drum", (0, wy, QZ + 0.85), 0.2, 1.24, P['wood'], segs=10, axis='X')
K.cyl(root, "winch_rope", (0, wy, QZ + 0.85), 0.23, 0.6, P['rope'], segs=10, axis='X')
for s_ in (-1, 1):
    PH.beam(root, "winch_crank%d" % s_, (s_ * 0.8, wy, QZ + 0.85), (s_ * 0.8, wy, QZ + 0.45), 0.05, 0.05, P['iron'])
bow = Vector((0, by + 3.25, zat(by + 3.25) + 1.85))
PH.pipe(root, "haul_rope", bow, (0, wy - 0.22, QZ + 0.85), 0.022, P['rope'], segs=6)
# halattaki uyarı bezi
flag_top = bow.lerp(Vector((0, wy - 0.22, QZ + 0.85)), 0.5)
fl = A.cloth(root, "rope_flag", 0.3, 0.35, 2, 3, [P['red']], origin=tuple(flag_top), thick=0.006)
an.sheet("rope_flag", fl, flag_top - Vector((0.15, 0, 0)), flag_top + Vector((0.15, 0, 0)), 0.35, cols=2, nseg=2, amp=16.0, k=2, lag=0.7, col_lag=0.5)

# ---------------------------------------------------------------- dalga köpüğü (rampa üstünde su çizgisi boyunca iner-çıkar)
yw = Y_BOT + (0 - Z_BOT) / slope
bm = bmesh.new()
for k in range(9):
    x = -RW / 2 + 0.3 + (RW - 0.6) * k / 8
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(Vector((x, yw + 0.15 * math.sin(k * 1.7), 0.03))) @
                          Matrix.Rotation(math.atan(slope), 4, 'X') @ Matrix.Diagonal(Vector((0.75, 0.35 + 0.15 * (k % 2), 0.025, 1))))
foam = S.obj_from_bm(root, "slip_foam", bm, P['foam'])
an.rigid("slip_foam", Vector((0, yw, 0.0)), [foam])
fp = Vector((0, yw, 0.0))
d = Vector((0, 1, slope)).normalized()


def foam_pose(f, ph, out):
    w = math.sin(2 * ph)
    out["slip_foam"] = {'mat': Matrix.Translation(fp + d * (0.55 * w)), 'scale': (1.0, 1.0 + 0.3 * w, 1.0)}
an.pose(foam_pose)

# ---------------------------------------------------------------- sol: kazıklı küçük iskele + bağlı sandal
LX0, LX1 = -RW / 2 - 0.6 - 1.4, -RW / 2 - 0.6
S.deck(root, "jetty", LX0, LX1, Y_BOT + 3.0, Y_TOP, QZ, [P['wood'], P['wood_lt'], P['wood_dk']], along='X', step=0.3, seed=4)
for j in range(5):
    y = Y_BOT + 3.2 + (Y_TOP - Y_BOT - 3.4) * j / 4
    S.pile(root, "jpile%d" % j, LX0 + 0.15, y, QZ - 0.12, BED, 0.12, P['pile'], moss=P['moss'])
    if j in (0, 2):
        S.foam_ring(root, an, "jfoam%d" % j, LX0 + 0.15, y, 0.22, P, phase=j)
S.small_boat(root, an, "dinghy", (LX0 - 1.3, -2.5), 0.08, P, length=3.8, phase=0.7)
A.sag_rope(root, "dinghy_rope", (LX0 - 1.25, -0.75, 0.3), (LX0 + 0.15, -0.6, QZ - 0.3), 0.2, 0.015, P['rope'], n=8)

RK.water_plane(cx, -24, 24, -24, Y_TOP, z=0.0, bed=BED)
K.box(cx, "shore", (0, Y_TOP + 18.0, (BED + QZ) / 2), (60, 24.0, QZ - BED), K.mat("_ctx_shore", (0.66, 0.64, 0.58)))
RK.figure(cx, "fig_ramp", 1.9, -3.0, zat(-3.0))
RK.figure(cx, "fig_pier", RW / 2 + 1.3, -2.0, QZ)
RK.figure(cx, "fig_winch", 1.2, wy, QZ)
RK.finish(root, NAME, an, view=(35, 20), zoom=0.8, details=(
    ("detail_boat", (7.5, -6.0, 4.5), (0.0, by, 1.5), 30),
    ("detail_ramp_water", (-4.0, -16.0, 2.5), (0.0, -6.0, -0.2), 30),
))
