"""UZUSHIO — maske tapınağı, yarı yıkık (cities2.txt uzushio: "4 maske tapınağı ve inceleme"). Kanon:
refs/villages_small/uzushio/Uzumaki_Clan_Temple.png — Japon tapınağı, alınlıkta kırmızı girdap amblemi, çatlak taş direkler,
taş basamaklar, yıkık yan merdiven; Uzumaki_Clan_Temple_inside.png — koyu ahşap duvarda üç sıra boynuzlu oni maskesi (farklı
ifadeler), üstte üçlü girdap amblemi, altta kırmızı alev deseni.
Düzen: taş kaide 9×11, üst 1,28 (önde 8 rıhtlı taş basamak, 1,1 m korkuluk yok — 8 rıht < 12, kanonda korkuluksuz geniş
basamak; yan merdiven yıkık: kırık basamaklar yerde). Salon 7×8: ahşap direkler, beşik çatı (mahya Y), ön alınlıkta beyaz
daire üstüne kırmızı girdap. Arka iç duvar koyu ahşap: 3 sıra × 7 oni maskesi (3'ü düşmüş, yerde kırık), üstte üçlü girdap,
altta kırmızı alev dişleri. Yıkık kısım: sağ duvar çökmüş (alçak kırık taş etek + yerde tahtalar), sağ çatı yarısında delik
(kırık kaplama, açıkta kalan mertekler), bir ön direk kırık (gövdesi yerde yatar; çatı kirişini sol direk + arka taşır).
Hareket: ön kirişten sarkan yırtık perde ve çan ipi (suzu) sallanır, sarmaşık salınır.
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

NAME = "uzushio_mask_shrine"
root, P, an, cx = S.setup(NAME, 'kiyi')
S.village(P, 'uzushio')
rnd = random.Random(8)
PZ = 1.28
X0, X1, Y0, Y1 = -3.5, 3.5, -4.0, 4.0
ZE = PZ + 3.6
stone = K.mat("M_uzu_shrine_stone", (0.60, 0.57, 0.52)); stone_dk = K.mat("M_uzu_shrine_stone_dk", (0.44, 0.42, 0.39))
dwood = K.mat("M_uzu_shrine_darkwood", (0.20, 0.15, 0.12)); wood = P['wood']; red = P['red']

# ---------------------------------------------------------------- kaide + ön merdiven + yıkık yan merdiven
RK.block(root, "podium", -4.5, 4.5, -5.5, 5.5, 0.0, PZ, stone)
S.coursed(root, "pod_f", (-4.5, -5.5), (4.5, -5.5), 0.0, PZ, stone, stone_dk, out=(0, -1), bw=1.2, bh=0.42, seed=2)
S.coursed(root, "pod_r", (4.5, -5.5), (4.5, 5.5), 0.0, PZ, stone, stone_dk, out=(1, 0), bw=1.2, bh=0.42, seed=3)
K.box(root, "pod_cap", (0, 0, PZ + 0.03), (9.1, 11.1, 0.06), stone_dk)
for i in range(4):
    for j in range(5):
        K.box(root, "fl%d_%d" % (i, j), (X0 + 0.875 + i * 1.75, Y0 + 0.8 + j * 1.6, PZ + 0.07), (1.72, 1.56, 0.04), wood if (i + j) % 2 else P['wood_dk'])
s = RK.stairs(root, "front", (0.0, -5.5 - 8 * 0.34), 0, 3.0, 0.0, PZ, P, kind='stone', rails=(False, False), fill=0.0, m=stone, m_side=stone_dk)
# yıkık sol yan merdiven: kaide yanında kırık basamak blokları yerde
for k in range(5):
    K.box(root, "sidestep%d" % k, (-4.5 - 0.7 - k * 0.3 + rnd.uniform(-0.1, 0.1), 1.0 + k * 0.6, 0.12), (1.2, 0.34, 0.24), stone,
          rot=(0, rnd.uniform(-0.15, 0.15), rnd.uniform(-0.6, 0.6)), col=True)
K.box(root, "sidestep_left", (-4.5 - 0.6, 3.2, 0.32), (1.2, 1.2, 0.64), stone, col=True)

# ---------------------------------------------------------------- direkler (bir ön direk kırık) + kirişler
posts = [(X0, Y0), (0.0, Y0), (X1, Y0), (X0, 0.0), (X0, Y1), (X1, Y1)]
for i, (x, y) in enumerate(posts):
    K.box(root, "pbase%d" % i, (x, y, PZ + 0.12), (0.5, 0.5, 0.24), stone_dk)
    K.cyl(root, "post%d" % i, (x, y, (PZ + 0.24 + ZE) / 2), 0.17, ZE - PZ - 0.24, dwood, segs=8, col=True)
# kırık ön-sağ direk (X1,Y0): kütük + yerde yatan gövde
K.box(root, "pbase_b", (X1, Y0, PZ + 0.12), (0.5, 0.5, 0.24), stone_dk)
K.cyl(root, "post_stump", (X1, Y0, PZ + 0.6), 0.17, 0.72, dwood, segs=8, col=True)
posts.remove((X1, Y0))
fb = K.cyl(root, "post_fallen", (0, 0, 0), 0.17, 3.0, dwood, segs=8, col=True, axis='X')
fb.data.transform(Matrix.Translation(Vector((X1 + 0.6, Y0 - 0.4, PZ + 0.24))) @ Matrix.Rotation(-0.5, 4, 'Z'))
for (a, b) in (((X0, Y0), (X1, Y0)), ((X0, Y1), (X1, Y1)), ((X0, Y0), (X0, Y1)), ((X1, Y0 + 2.0), (X1, Y1))):
    PH.beam(root, "plate%d%d" % (int(a[0]), int(a[1] * 10 + b[1])), (a[0], a[1], ZE - 0.15), (b[0], b[1], ZE - 0.15), 0.26, 0.3, dwood)
# ön kirişin sağ ucu çökmüş direk yerine sağ duvar kalıntısı yerine çapraz payanda ile (sonradan konmuş kaba destek)
PH.beam(root, "prop_brace", (X1 + 0.7, Y0 - 1.0, PZ + 0.05), (X1 - 0.05, Y0, ZE - 0.3), 0.18, 0.18, P['wood_dk'])

# ---------------------------------------------------------------- duvarlar: arka (koyu ahşap maske duvarı), sol, sağ yıkık
RK.wall(root, "w_back", X0, X1, Y1 - 0.12, Y1 + 0.12, PZ + 0.1, ZE - 0.3, dwood)
S.boards(root, "w_back_out", (X1, Y1 + 0.12), (X0, Y1 + 0.12), PZ + 0.1, ZE - 0.3, [P['wood_dk'], dwood], (0, 1), seed=2)
RK.wall(root, "w_left", X0 - 0.12, X0 + 0.12, Y0 + 0.2, Y1, PZ + 0.1, ZE - 0.3, P['lime'], holes=[(-1.0, 1.0, PZ + 1.2, PZ + 2.4)])
S.window(root, "w_left_win", (X0, 0.0, PZ + 1.8), 2.0, 1.2, "-X", P, bars=5, frame_m=dwood, glass_m=P["mask_dk"])
S.ruin_wall(root, "w_right", (X1, Y0 + 1.6), (X1, Y1), PZ, [(0, PZ + 0.3), (1.3, PZ + 0.8), (2.6, PZ + 1.6), (4.0, PZ + 1.1), (5.4, PZ + 2.4), (6.4, PZ + 2.7)],
            0.3, P, seed=4, coat_drop=(0.1, 0.5))
for k in range(6):
    K.box(root, "board_fall%d" % k, (X1 + 1.2 + rnd.uniform(-0.4, 0.6), -1.5 + k * 0.9, 0.04), (0.24, 2.2, 0.04), P['wood_dk'],
          rot=(0, 0, rnd.uniform(-0.5, 0.5)))
S.rubble(root, "rub_r", (X1 + 1.6, 1.5), (0.9, 2.6), 14, 3, [P['core'], P['lime']], shards=[P['tile']], nshard=12)

# ---------------------------------------------------------------- maske duvarı (iç yüz y = Y1-0,12, normal -Y)
WY = Y1 - 0.13
missing = {(0, 2), (1, 5), (2, 1)}
for r_ in range(3):
    for c_ in range(7):
        if (r_, c_) in missing:
            K.cyl(root, "nail%d_%d" % (r_, c_), (-2.7 + c_ * 0.9, WY - 0.03, PZ + 2.0 - r_ * 0.56 + 0.1), 0.015, 0.06, P['iron'], segs=4, axis='Y')
            continue
        S.oni_mask(root, "mask%d_%d" % (r_, c_), (-2.7 + c_ * 0.9, WY, PZ + 2.0 - r_ * 0.56), -math.pi / 2, P, s=0.34, seed=r_ * 7 + c_)
# düşmüş maskeler yerde (yüzü yukarı)
for i, (x, y) in enumerate(((-0.9, 3.2), (1.6, 2.9), (2.3, 3.4))):
    o = S.oni_mask(root, "fmask%d" % i, (0, 0, 0), 0.0, P, s=0.34, seed=40 + i)
    for ob in o:
        ob.data.transform(Matrix.Translation(Vector((x, y, PZ + 0.1))) @ Matrix.Rotation(rnd.uniform(0, 6.28), 4, 'Z') @ Matrix.Rotation(-math.pi / 2, 4, 'Y'))
# üçlü girdap (üstte) + alev dişleri (altta)
K.cyl(root, "emb_disc", (0, WY - 0.01, ZE - 0.85), 0.5, 0.03, P['mask'], segs=20, axis='Y')
for k in range(3):
    a = math.pi / 2 + k * 2 * math.pi / 3
    S.spiral(root, "tri_sp%d" % k, (0.22 * math.cos(a), WY - 0.03, ZE - 0.85 + 0.22 * math.sin(a)), (1, 0, 0), (0, 0, 1), (0, -1, 0), 0.2, 1.6, 0.05, 0.02, red)
bm = bmesh.new()
for k in range(14):
    x = X0 + 0.25 + k * 0.5
    h = 0.25 + 0.2 * ((k * 5) % 3) / 2
    vs = [bm.verts.new((x - 0.24, WY - 0.02, PZ + 0.2)), bm.verts.new((x + 0.24, WY - 0.02, PZ + 0.2)), bm.verts.new((x + 0.06 * math.sin(k), WY - 0.02, PZ + 0.2 + h))]
    bm.faces.new(vs)
    vb = [bm.verts.new(v.co + Vector((0, -0.02, 0))) for v in vs]
    bm.faces.new(vb[::-1])
    for q in range(3):
        bm.faces.new([vs[q], vb[q], vb[(q + 1) % 3], vs[(q + 1) % 3]])
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
S.obj_from_bm(root, "flames", bm, red)
K.box(root, "flame_band", (0, WY - 0.015, PZ + 0.15), (7.0, 0.03, 0.12), P['red_dk'])

# ---------------------------------------------------------------- çatı: beşik (mahya Y); sağ yarıda delik + açık mertekler
pitch = math.radians(28); ov = 0.8
half = (X1 - X0) / 2 + ov
rise = (X1 - X0) / 2 * math.tan(pitch)
ZR = ZE + rise
slope_len = half / math.cos(pitch)
tile_m, tile_r = P['tile_dk'], P['tile']
for sd in (-1, 1):
    ang = sd * pitch
    if sd < 0:
        segs = [(Y0 - ov, Y1 + ov)]
    else:
        segs = [(Y0 - ov, -1.6), (1.4, Y1 + ov)]
    for (ya, yb) in segs:
        c = Vector((sd * half / 2, (ya + yb) / 2, ZR - (half / 2) * math.tan(pitch) + 0.12))
        K.box(root, "roof%d_%d" % (sd, int(ya)), tuple(c), (slope_len, yb - ya, 0.16), tile_m, rot=(0, ang, 0), col=True)
        for q in range(int((yb - ya) / 0.42)):   # kiremit oluk sıraları
            y = ya + 0.21 + q * 0.42
            K.box(root, "rib%d_%d_%d" % (sd, int(ya), q), (c.x, y, c.z + 0.1 * math.cos(pitch)), (slope_len, 0.12, 0.08), tile_r, rot=(0, ang, 0))
    # mertekler (tüm uzunluk, deliğin altında açıkta)
    for q in range(9):
        y = Y0 - 0.4 + q * (Y1 - Y0 + 0.8) / 8
        PH.beam(root, "raf%d_%d" % (sd, q), (sd * (X1 + ov * 0.9), y, ZE - ov * 0.9 * math.tan(pitch) - 0.05), (0, y, ZR - 0.08), 0.12, 0.14, dwood)
# delik kenarında kırık kaplama parçaları (aşağı sarkık) + içeri düşen kiremitler
for k in range(3):
    K.box(root, "hang_tile%d" % k, (1.2 + k * 0.9, -1.75, ZR - (1.2 + k * 0.9) * math.tan(pitch) - 0.25), (0.6, 0.35, 0.05), tile_r, rot=(0.7, -pitch, 0))
S.rubble(root, "rub_in", (1.6, -0.2), (1.2, 1.2), 6, 9, [P['core2']], z=PZ + 0.1, shards=[P['tile'], P['tile_dk']], nshard=24)
PH.beam(root, "ridge", (0, Y0 - ov, ZR + 0.06), (0, Y1 + ov, ZR + 0.06), 0.3, 0.3, tile_m)
# ön alınlık: koyu ahşap üçgen + beyaz daire + kırmızı girdap
bm = bmesh.new()
vs = [bm.verts.new((X0, Y0 - 0.05, ZE)), bm.verts.new((X1, Y0 - 0.05, ZE)), bm.verts.new((0, Y0 - 0.05, ZR - 0.05))]
f = bm.faces.new(vs)
r = bmesh.ops.extrude_face_region(bm, geom=[f])
bmesh.ops.translate(bm, vec=(0, 0.15, 0), verts=[g for g in r["geom"] if isinstance(g, bmesh.types.BMVert)])
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
S.obj_from_bm(root, "gable", bm, dwood)
K.cyl(root, "gable_disc", (0, Y0 - 0.08, ZE + 0.75), 0.6, 0.04, P['mask'], segs=20, axis='Y')
S.spiral(root, "gable_sp", (0, Y0 - 0.1, ZE + 0.75), (1, 0, 0), (0, 0, 1), (0, -1, 0), 0.5, 2.3, 0.08, 0.04, red)
# ---------------------------------------------------------------- canlı parçalar: yırtık perde + çan ipi
cl = S.torn_cloth(root, "curtain", 3.0, 1.1, 8, 4, P['cloth_g'], origin=(-1.6, Y0 - 0.17, ZE - 0.3), seed=6, tear=0.55)
an.sheet("curtain", cl, (-3.1, Y0 - 0.17, ZE - 0.3), (-0.1, Y0 - 0.17, ZE - 0.3), 1.1, cols=4, nseg=3, amp=12.0, k=1, lag=0.7, col_lag=0.6)
bt = Vector((1.4, Y0 - 0.2, ZE - 0.3))
bell = [K.cyl(root, "suzu", tuple(bt - Vector((0, 0, 0.25))), 0.2, 0.3, P['horn'], segs=10, r2=0.12)]
bell.append(A.tube(root, "suzu_rope", [bt - Vector((0, 0, 0.4)), bt - Vector((0, 0, 1.2)), bt - Vector((0.02, 0, 2.0))], 0.035, red, segs=5))
an.sway("suzu", tuple(bt), bell, amp=(4.0, 6.0), k=(1, 1), phase=(0.5, 1.4), length=2.0)
S.ivy(root, an, "ivy0", (X0 - 0.14, -2.6, ZE - 0.3), P, n=5, drop=0.55, out=(-1, 0), phase=0.5)
S.ivy(root, an, "ivy1", (-4.52, -4.0, PZ - 0.02), P, n=2, drop=0.5, out=(-1, 0), phase=1.5)
K.box(cx, "ground", (0, 0, -0.1), (40, 40, 0.2), K.mat("_ctx_uzu_ground", (0.55, 0.52, 0.40)))
RK.figure(cx, "fig_in", -1.0, 1.0, PZ + 0.09)
RK.figure(cx, "fig_st", -1.0, -7.0, 0.0)
RK.finish(root, NAME, an, view=(-30, 16), zoom=0.85, details=(
    ("detail_masks", (0.0, -1.6, PZ + 1.8), (0.0, Y1, PZ + 1.9), 34),
    ("detail_front", (5.0, -13.0, 3.5), (0.0, Y0, 3.0), 30),
))
