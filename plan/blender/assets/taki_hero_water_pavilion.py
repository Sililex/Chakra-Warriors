"""TAKI simge yapısı: KAHRAMAN SUYU KÖŞKÜ — cities2: "7 kahraman suyu köşkü"; DUNYA_PLANI 8.2: gölün ortasında dev ağaç,
Kahraman Suyu kaynağı. Kaynak: refs/villages_small/taki (Takigakure.png: göl içinde kökleri suya inen dev ağaç; The_Heroes_Water:
ip bağlı cam su kabakları; Head Residence: gül kiremit, yeşil halat).
Mantık: su ağacın KÖKÜNDEN gelir -> içe aktarılan dev kökün ucu köşkün içine iner, kök ucundan kahraman suyu damlar -> taş kurna
(su yüzü ayrı düzlem) -> kurnanın oluk ağzından taşan su taş kanalla adacığın kenarına -> göle dökülür. Köşk 5 x 5, 4 dikme,
gül kiremit kırma çatı (piramit), etrafında shimenawa + shide, içeride mühürlü su kabağı rafı. Kıyıdan adacığa 1,5 m ahşap
köprü (yürünür, korkuluklu). Göl yüzü (asset parçası) hafif dalgalı.
Hareket: kök ucundan damlalar, kanal + döküntü akışı, göl dalgası, shide kâğıtları, asılı su kabakları.
"""
import sys, os, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
from mathutils import Vector
import asset_kit as K
import _prop_anim as A
import _pass_helpers as PH
import _kiri_kit as KK
import _rural_kit as RK
import _small_kit as S

NAME = "taki_hero_water_pavilion"
K.reset()
root = K.root(NAME)
P = S.pal('taki')
d = K.mat("M_water_drop", (0.62, 0.86, 0.94), rough=0.05)
d.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.85
d.surface_render_method = 'BLENDED'
P['drop'] = d
glass = K.mat("M_glass_gourd", (0.80, 0.90, 0.95), rough=0.05)
glass.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.6
glass.surface_render_method = 'BLENDED'
an = KK.Anim(root, NAME)
cx = RK.ctx(NAME)

# ---------------------------------------------------------------- göl çanağı + yüzey (dalgalı) ; adacık
LX0, LX1, LY0, LY1 = -9.0, 9.0, -2.0, 12.0
WZ = -0.35
RK.block(root, "lake_bed", LX0, LX1, LY0, LY1, -1.6, -1.4, P['stone_dk'])
for nm, a0, a1, b0, b1 in (("s", LX0 - 1.5, LX1 + 1.5, LY0 - 3.0, LY0), ("l", LX0 - 1.5, LX0, LY0, LY1), ("r", LX1, LX1 + 1.5, LY0, LY1), ("b", LX0 - 1.5, LX1 + 1.5, LY1, LY1 + 1.5)):
    RK.block(root, "shore_" + nm, a0, a1, b0, b1, -1.6, 0.0, P['stone'] if nm != "s" else P['gravel'])
bm = bmesh.new(); nx, ny = 12, 10
vs = [[bm.verts.new((LX0 + (LX1 - LX0) * i / nx, LY0 + (LY1 - LY0) * j / ny, WZ)) for i in range(nx + 1)] for j in range(ny + 1)]
for j in range(ny):
    for i in range(nx):
        bm.faces.new([vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i]])
lake = K.mesh_obj(root, "lake", bm, P['water'])
RK.ripple(an, "rp", lake, LX0, LX1, LY0, LY1, WZ, nx=4, ny=3, amp=0.02, k=1)
IX0, IX1, IY0, IY1 = -3.6, 3.6, 2.0, 9.2
ZI = 0.3
RK.block(root, "island", IX0, IX1, IY0, IY1, -1.6, ZI, P['stone'])
for nm, a, b, o in (("f", (IX0, IY0), (IX1, IY0), (0, -1)), ("l", (IX0, IY0), (IX0, IY1), (-1, 0)), ("r", (IX1, IY0), (IX1, IY1), (1, 0))):
    RK.stone_face(root, "if" + nm, a, b, WZ - 0.4, ZI, P['stone'], P['stone_dk'], out=o, seed=len(nm) + ord(nm), bw=0.9, bh=0.35)
K.box(root, "moss_lip", (0, IY0 - 0.02, WZ + 0.05), (IX1 - IX0, 0.06, 0.1), P['moss'])
# ---------------------------------------------------------------- kıyıdan köprü (ahşap, 1,5 m)
BY0, BY1 = LY0, IY0
for i in range(int((BY1 - BY0) / 0.3)):
    K.box(root, "bplank%d" % i, (0.0, BY0 + 0.15 + i * 0.3, ZI * ((i + 0.5) * 0.3 / (BY1 - BY0)) - 0.04), (1.6, 0.28, 0.08), P['wood'])
K.ramp_col(root, "bridge_walk", -0.8, 0.8, BY0, BY1, 0.0, ZI, thick=0.2)
for s in (-1, 1):
    PH.beam(root, "bstr%d" % s, (s * 0.75, BY0, -0.1), (s * 0.75, BY1, ZI - 0.12), 0.12, 0.2, P['wood_dk'])
    for yy in (BY0 + 0.6, BY1 - 0.6):
        K.box(root, "bpile%d_%d" % (s, int(yy * 10)), (s * 0.75, yy, -0.8), (0.18, 0.18, 1.6), P['wood_dk'])
    RK.rail(root, "brl%d" % s, [(s * 0.75, BY0, 0.0), (s * 0.75, BY1, ZI)], P, h=1.1)
# ---------------------------------------------------------------- köşk 5 x 5
KX0, KX1, KY0, KY1 = -2.5, 2.5, 3.5, 8.5
ZE = ZI + 2.9
K.box(root, "kdeck", (0, (KY0 + KY1) / 2, ZI + 0.075), (KX1 - KX0 + 0.4, KY1 - KY0 + 0.4, 0.15), P['wood_lt'], col=True)
for i, (x, y) in enumerate(((KX0, KY0), (KX1, KY0), (KX0, KY1), (KX1, KY1))):
    K.cyl(root, "kfoot%d" % i, (x, y, ZI + 0.25), 0.24, 0.2, P['stone_dk'], segs=8)
    RK.frame_post(root, "kpost%d" % i, x, y, ZI + 0.15, ZE, P, s=0.24)
for nm, a, b in (("f", (KX0, KY0), (KX1, KY0)), ("b", (KX0, KY1), (KX1, KY1)), ("l", (KX0, KY0), (KX0, KY1)), ("r", (KX1, KY0), (KX1, KY1))):
    PH.beam(root, "ktie" + nm, (a[0], a[1], ZE - 0.12), (b[0], b[1], ZE - 0.12), 0.2, 0.24, P['wood_dk'])
PK = 38
S.hip_roof(root, "kroof", KX0, KX1, KY0, KY1, ZE + 0.2, PK, 0.9, P['roof'], th=0.22)
S.tile_rows(root, "ktr", KX0, KX1, KY0, KY1, ZE + 0.2, PK, 0.9, P['roof_rib'], th=0.22, step=0.45)
zt = S.hip_ridges(root, "krg", KX0, KX1, KY0, KY1, ZE + 0.2, PK, 0.9, P['roof_rib'], th=0.22, w=0.26)
K.cyl(root, "kfin", (0, (KY0 + KY1) / 2, zt + 0.35), 0.12, 0.7, P['bronze'], segs=8, r2=0.03)
# shimenawa (ön yüz, dikmeler arası) + shide
S.shide_rope(an, root, "shime", (KX0, KY0 - 0.15, ZE - 0.3), (KX1, KY0 - 0.15, ZE - 0.3), 0.35, P, n_shide=4, m_rope=P['rope'], r=0.07)
# ---------------------------------------------------------------- su: kök ucu -> damla -> kurna -> kanal -> göl
h, objs = RK.import_prop(root, NAME, "flora_dev_kok_A", (0.0, 10.4, -0.6), rot_z=0.0, scale=0.62, drop=("flora_dev_kok_A_lod1",))
BX, BYc = 0.0, 7.2
K.cyl(root, "kurna", (BX, BYc, ZI + 0.45), 0.6, 0.6, P['stone'], segs=14, col=True)
K.cyl(root, "kurna_w", (BX, BYc, ZI + 0.71), 0.48, 0.03, P['water'], segs=14)
# kökten sarkan ince kök ipliği: ucu kurnanın üstünde (damlama noktası)
tip = Vector((BX + 0.1, BYc + 0.1, ZI + 2.2))
PH.pipe(root, "rootlet", (0.5, 9.9, 2.8), tuple(tip), 0.08, P['bark'], segs=6)
dr = KK.Drips(an, P, name="drip")
dr.add(tuple(tip + Vector((0, 0, -0.06))), ZI + 0.73, n=2, k=2, phase=0.0, r=0.035)
# kurna ağzı -> kanal (adacık önü) -> göle döküntü
mouth = (BX, BYc - 0.62, ZI + 0.66)
pts = [mouth, (BX, BYc - 0.72, ZI + 0.2), (BX, BYc - 1.2, ZI + 0.12), (1.6, 3.0, ZI + 0.08), (1.6, IY0 + 0.15, ZI + 0.06),
       (1.6, IY0 - 0.1, ZI - 0.05), (1.6, IY0 - 0.25, WZ + 0.02)]
K.box(root, "spout", (BX, BYc - 0.62, ZI + 0.66), (0.22, 0.3, 0.08), P['stone_dk'])
S.channel(root, "ch", [(BX, BYc - 1.0, ZI + 0.12), (1.6, 3.0, ZI + 0.08), (1.6, IY0 + 0.05, ZI + 0.06)], P, w=0.26, d=0.16)
S.flow(an, "fl", pts, P, w=0.22, lanes=(-0.4, 0.4), per_lane=5, k=2, side=(1, 0, 0), th=0.03)
# su kabağı rafı (mühürlü kahraman suyu kapları) + iki asılı kap
K.box(root, "shelf", (KX0 + 0.45, 6.0, ZI + 1.1), (0.4, 1.8, 0.06), P['wood_dk'], col=True)
for s in (-1, 1):
    K.box(root, "shelf_l%d" % s, (KX0 + 0.45, 6.0 + s * 0.85, ZI + 0.6), (0.36, 0.06, 1.0), P['wood_dk'])
def gourd(name, c):
    return A.lathe(root, name, [(0.0, 0.0), (0.11, 0.04), (0.13, 0.11), (0.06, 0.2), (0.08, 0.26), (0.05, 0.31), (0.025, 0.36)], glass, segs=10, center=c)
for i in range(3):
    gourd("gshelf%d" % i, (KX0 + 0.45, 5.4 + i * 0.6, ZI + 1.13))
for i, x in enumerate((KX1 - 0.6, KX1 - 1.3)):
    top = (x, KY0 + 0.1, ZE - 0.25)
    g = A.merge(root, "ghang%d" % i, [PH.pipe(root, "gh_c%d" % i, top, (top[0], top[1], top[2] - 0.5), 0.008, P['rope_g'], segs=4), gourd("gh%d" % i, (top[0], top[1], top[2] - 0.86))])
    an.sway("gh%d" % i, top, [g], amp=(5.0, 3.0), k=(1, 1), phase=(i * 1.6, i * 0.4), length=0.3)
S.plant(root, NAME, "flora_saz_A", (-7.5, 10.5, 0.0), scale=1.0)
S.plant(root, NAME, "flora_saz_B", (7.6, 0.0, 0.0), scale=0.9)

PH.ground_at(-1.62)
RK.figure(cx, "fig", 1.4, 5.0, ZI + 0.15)
RK.figure(cx, "fig_shore", -2.0, -3.5, 0.0)
RK.finish(root, NAME, an, view=(32, 22), zoom=0.85, details=(
    ("detail_water", (4.5, 0.5, 2.6), (0.4, 6.6, 1.1), 30),
))
