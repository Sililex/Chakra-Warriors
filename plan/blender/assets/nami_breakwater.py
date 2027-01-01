"""NAMI — dalgakıran modülü (cities2.txt nami: "7 dalgakıran", fener 6'ya uzanır). Tekrarlanan düz parça: X boyunca 16 m,
iki ucu düz kesik (yan yana dizilince kesintisiz; fener başı nami_lighthouse ucuna bağlanır, -Y deniz yönü aynı).
Kesit (Y): deniz (-Y) yanında kaya zırh şevi (y -9,5 -> -1,7; taban -3 -> 2,0), üstte beton dalga perdesi (y -1,7..-1,0,
üst 3,4 = yürüyüşten 1,2 m), yürüyüş taç döşemesi (y -1,0..2,6; 2,2), liman (+Y) yanında düşey kesme taş rıhtım yüzü
(taban -3'e), babalar, rıhtım yüzünde demir merdiven, ortada liman feneri direği + can simidi.
Hareket: zırh taşlarına vuran dalga köpüğü şevde iner-çıkar (3 ayrı dalga), can simidi askısında sallanır, direk feneri sallanır.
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

NAME = "nami_breakwater"
root, P, an, cx = S.setup(NAME, 'kiyi')
S.village(P, 'nami')
L = 8.0
BED = -3.0
WZ = 2.2
cc, ccd = P['concrete'], P['concrete_dk']

# ---------------------------------------------------------------- çekirdek kütle (kesit prizması) + taç + perde + rıhtım yüzü
K.side_prism(root, "core", [(-9.5, BED), (-1.7, 2.0), (-1.7, BED)], -L, L, ccd, col=True)
RK.block(root, "crown", -L, L, -1.7, 2.6, BED, WZ, ccd)
for i in range(8):
    x0 = -L + i * 2.0
    K.box(root, "slab%d" % i, (x0 + 1.0, 0.8, WZ + 0.02), (1.96, 3.56, 0.05), cc if i % 2 else P['concrete'])
S.colonly(root, "walk", (0, 0.8, WZ - 0.1), (2 * L, 3.6, 0.2))
RK.block(root, "parapet", -L, L, -1.7, -1.0, WZ, WZ + 1.2, cc)
K.box(root, "parapet_cap", (0, -1.32, WZ + 1.25), (2 * L, 0.85, 0.1), ccd)
for i in range(9):   # genleşme derzleri
    K.box(root, "pj%d" % i, (-L + i * 2.0, -1.0, WZ + 0.6), (0.05, 0.03, 1.2), ccd)
S.coursed(root, "quay_face", (-L, 2.6), (L, 2.6), -1.2, WZ, cc, ccd, out=(0, 1), bw=1.6, bh=0.6, seed=4)
K.box(root, "quay_moss", (0, 2.63, 0.05), (2 * L, 0.04, 0.35), P['moss'])
K.box(root, "curb", (0, 2.45, WZ + 0.08), (2 * L, 0.3, 0.16), ccd)
for i, x in enumerate((-5.0, 3.0)):
    K.cyl(root, "bollard%d" % i, (x, 2.1, WZ + 0.2), 0.14, 0.4, P['iron'], segs=8, col=True)
    K.cyl(root, "bollard_t%d" % i, (x, 2.1, WZ + 0.42), 0.19, 0.06, P['iron'], segs=8)
for k in range(9):           # demir merdiven (rıhtım yüzünde, sudan çıkış)
    K.box(root, "lad%d" % k, (6.0, 2.72, WZ - 0.25 - k * 0.3), (0.5, 0.05, 0.04), P['iron'])
for s_ in (-1, 1):
    PH.beam(root, "lads%d" % s_, (6.0 + s_ * 0.27, 2.72, -0.9), (6.0 + s_ * 0.27, 2.72, WZ + 0.9), 0.05, 0.05, P['iron'])

# ---------------------------------------------------------------- kaya zırh şevi (taşlar şeve oturur; havada taş yok)
rnd = random.Random(9)
sl = (2.0 - BED) / (9.5 - 1.7)
k = 0
for row in range(6):
    t = (row + 0.5) / 6
    y = -1.9 - t * 7.4
    zs = 2.0 - (-1.7 - y) * sl
    x = -L + rnd.uniform(0.3, 0.9)
    while x < L - 0.6:
        w = rnd.uniform(1.4, 2.0)
        sz = (min(w, L - x + 0.3), rnd.uniform(1.2, 1.7), rnd.uniform(0.9, 1.3))
        S.rock_mass(root, "armour%d" % k, (x + sz[0] / 2, y + rnd.uniform(-0.2, 0.2), zs + sz[2] * 0.15), sz, ccd if k % 3 else P['stone'],
                    seed=k, sub=1, rough=0.15, col=False)
        x += w * 0.95; k += 1
# köpük: su çizgisinde (z 0) şev boyunca üç dalga, şev yukarı-aşağı kayar
yw = -1.7 - (2.0 - 0.0) / sl
d = Vector((0, 1, sl)).normalized()
for w in range(3):
    bm = bmesh.new()
    for q in range(6):
        x = -L + (w * 2 * L / 3) + 0.5 + q * (2 * L / 3 - 1.0) / 5
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(Vector((x, yw + 0.2 * math.sin(q * 2.1 + w), 0.35))) @
                              Matrix.Rotation(math.atan(sl), 4, 'X') @ Matrix.Diagonal(Vector((rnd.uniform(0.8, 1.3), 0.6, 0.05, 1))))
    fo = S.obj_from_bm(root, "foam%d" % w, bm, P['foam'])
    fp = Vector((0, yw, 0.0))
    an.rigid("foam%d" % w, fp, [fo])

    def pose(f, ph, out, w=w, fp=fp):
        v = math.sin(2 * ph + w * 2.1)
        out["foam%d" % w] = {'mat': Matrix.Translation(fp + d * (0.7 * v)), 'scale': (1.0, 1.0 + 0.5 * max(0.0, v), 1.0 + 0.5 * max(0.0, v))}
    an.pose(pose)

# ---------------------------------------------------------------- liman lamba direği + can simidi askısı
K.box(root, "lp_base", (-1.0, 1.9, WZ + 0.15), (0.45, 0.45, 0.3), ccd, col=True)
K.cyl(root, "lp_post", (-1.0, 1.9, WZ + 1.9), 0.08, 3.4, P['iron'], segs=8, col=True)
PH.beam(root, "lp_arm", (-1.0, 1.9, WZ + 3.5), (-1.0, 2.6, WZ + 3.5), 0.06, 0.06, P['iron'])
S.lantern(an, root, "lp_lan", (-1.0, 2.55, WZ + 3.47), P, r=0.16, h=0.4)
K.box(root, "ring_post", (1.5, -0.7, WZ + 0.7), (0.12, 0.12, 1.4), P['wood_dk'], col=True)
ring = A.lathe(root, "lifering", [(0.2, 0.0), (0.3, -0.05), (0.38, 0.0), (0.3, 0.05), (0.2, 0.0)], P['patch'], segs=12, center=(0, 0, 0), cap=False)
ring.rotation_euler = (math.pi / 2, 0, 0); ring.location = (1.5, -0.6, WZ + 0.95)
bpy.context.view_layer.update()
K.box(root, "ring_hook", (1.5, -0.62, WZ + 1.33), (0.04, 0.1, 0.04), P['iron'])
an.sway("lifering", (1.5, -0.6, WZ + 1.33), [ring], amp=(5.0, 3.0), k=(1, 1), phase=(0.4, 1.0), length=0.4)

RK.water_plane(cx, -30, 30, -30, 30, z=0.0, bed=BED)
RK.figure(cx, "fig_walk", 0.0, 0.5, WZ)
RK.figure(cx, "fig_wall", 4.5, -0.5, WZ)
RK.finish(root, NAME, an, view=(-30, 22), zoom=0.8, details=(
    ("detail_sea", (-6.0, -16.0, 4.0), (0.0, -4.0, 0.5), 30),
    ("detail_harbour", (4.0, 10.0, 4.0), (2.0, 2.0, 1.5), 30),
))
