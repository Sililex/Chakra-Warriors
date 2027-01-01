"""Kazıklı balık pazarı (Kiri K-1): göl üstünde 14 x 9 m ahşap platform (güverte sudan 0,5 m yukarıda, kazıklar göl
tabanına iner, su çizgisinde ıslak bant). 4 tezgâh: ahşap tezgâh + 4 direkli bez tente (ön saçağı rüzgârda dalgalanır),
tezgâhta buz kasaları (gerçek buz blokları + üstünde balıklar), hasır balık sepetleri; tezgâh arkasında iplere asılı
kurutulmuş balıklar (salınır), direkler arası asılı ağ (salınır), fenerler. Platformun kara tarafı rıhtım iskelesine
(kiri_pier_walk ile aynı 0,5 m kot) bağlanır; su tarafında kayık yanaşma kazığı ve halat halkası.
Kaynak: DUNYA_PLANI §4.3 (balık pazarı K-1 kazıklı çarşı), refs/kiri/Land_of_Water_Island.png (göl kıyısı), Kiri
göl/balıkçılık teması. Orijin = platformun kara kenarı ortası, su seviyesi z=0; pazar +Y'ye uzanır.
"""
import sys, os, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
import asset_kit as K
import _prop_anim as A
import _pass_helpers as PH
import _kiri_kit as KK
from mathutils import Vector, Matrix

NAME = "kiri_fish_market"
K.reset()
root = K.root(NAME)
p = KK.pal()
KK.lantern_mat_paper_glow(p)
an = KK.Anim(root, NAME)
rnd = random.Random(5)

BED = -2.5
DZ = 0.5
X0, X1, Y0, Y1 = -7.0, 7.0, 0.0, 9.0
m_ice = K.mat("M_ice", (0.78, 0.92, 0.96), rough=0.15)
m_fish = K.mat("M_fish", (0.62, 0.68, 0.74), rough=0.35, metal=0.3)
m_fish2 = K.mat("M_fish_red", (0.78, 0.40, 0.32), rough=0.4)
m_fishd = K.mat("M_fish_dry", (0.62, 0.48, 0.30), rough=0.8)
m_straw = K.mat("M_straw", (0.72, 0.60, 0.38), rough=0.95)
m_tent = [p["cloth_blue"], p["cloth_w"], p["cloth_teal"], K.mat("M_cloth_indigo", (0.22, 0.26, 0.42), rough=0.95)]
# ---------------- kazıklar + kirişler + döşeme
bits = []
for i, x in enumerate([X0 + 0.3 + j * 2.24 for j in range(7)]):
    for j, y in enumerate([Y0 + 0.3 + q * 2.1 for q in range(5)]):
        K.cyl(root, "pile%d_%d" % (i, j), (x, y, (BED + DZ - 0.3) / 2), 0.15, DZ - 0.3 - BED, p["wood_wet"], segs=8, col=True)
        bits.append(K.cyl(root, "pwet%d_%d" % (i, j), (x, y, 0.1), 0.165, 0.45, p["wet"], segs=8, cap=False))
    bits.append(K.box(root, "joist%d" % i, (x, (Y0 + Y1) / 2, DZ - 0.25), (0.2, Y1 - Y0, 0.16), p["wood"]))
KK.merge(root, "pile_bits", bits)
pl = []
for i in range(int((Y1 - Y0) / 0.3)):
    y = Y0 + 0.15 + i * 0.3
    pl.append(K.box(root, "plank%d" % i, (0.02 * ((i * 5) % 3 - 1), y, DZ - 0.04), (X1 - X0 + 0.1, 0.28, 0.07), p["wood_lt"] if i % 4 else p["wood"]))
KK.merge(root, "planks", pl)
K.box(root, "deck_col", ((X0 + X1) / 2, (Y0 + Y1) / 2, DZ - 0.05), (X1 - X0, Y1 - Y0, 0.1), p["wood"]).name = "deck_col-colonly"
for s, y in ((0, Y0), (1, Y1)):
    K.box(root, "edge%d" % s, ((X0 + X1) / 2, y, DZ - 0.15), (X1 - X0 + 0.2, 0.18, 0.25), p["wood"])
# ---------------- yardımcı geometri
def fish(nm, c, L, yaw, mat, tilt=0.0):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=8, v_segments=5, radius=0.5)
    bmesh.ops.scale(bm, vec=(L, L * 0.24, L * 0.13), verts=bm.verts)
    tail = [bm.verts.new(v) for v in ((-L * 0.48, 0, 0), (-L * 0.72, L * 0.14, 0.0), (-L * 0.72, -L * 0.14, 0.0))]
    bm.faces.new(tail)
    bmesh.ops.solidify(bm, geom=[f for f in bm.faces if len(f.verts) == 3 and tail[0] in f.verts], thickness=0.01)
    bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=Matrix.Rotation(tilt, 3, 'X') @ Matrix.Rotation(yaw, 3, 'Z'), verts=bm.verts)
    bmesh.ops.translate(bm, vec=Vector(c), verts=bm.verts)
    return K.mesh_obj(root, nm, bm, mat, smooth=True)
def basket(nm, c, r, h):
    o = [A.lathe(root, nm + "_b", [(r * 0.8, 0), (r, h * 0.9), (r * 1.05, h), (r * 0.95, h), (r * 0.85, h * 0.15), (0.0, h * 0.15)], m_straw, segs=12, center=c, cap=True)]
    for q in range(3):
        o.append(K.cyl(root, "%s_w%d" % (nm, q), (c[0], c[1], c[2] + h * (0.3 + 0.25 * q)), r * (0.86 + 0.14 * (0.3 + 0.25 * q)) + 0.01, 0.03, p["wood"], segs=12, cap=False))
    for q in range(4):
        o.append(fish(nm + "_f%d" % q, (c[0] + rnd.uniform(-r, r) * 0.4, c[1] + rnd.uniform(-r, r) * 0.4, c[2] + h * 0.9 + 0.03 * q), r * 1.2, rnd.uniform(0, 6.28), m_fish if q % 2 else m_fish2, tilt=0.2))
    return o
# ---------------- tezgâhlar
STALLS = [(-4.5, 2.6, 0), (0.5, 2.6, 1), (-4.5, 6.8, 2), (2.6, 6.8, 3)]
TW, TD = 3.4, 1.0
for si, (cx, cy, mi) in enumerate(STALLS):
    o = []
    o.append(K.box(root, "s%d_top" % si, (cx, cy, DZ + 0.88), (TW, TD, 0.08), p["wood"]))
    o.append(K.box(root, "s%d_front" % si, (cx, cy - TD / 2 + 0.03, DZ + 0.45), (TW, 0.05, 0.8), p["wood_lt"]))
    o.append(K.box(root, "s%d_shelf" % si, (cx, cy, DZ + 0.2), (TW - 0.1, TD - 0.1, 0.05), p["wood"]))
    KK.merge(root, "stall%d_body" % si, o)
    K.box(root, "s%d_col" % si, (cx, cy, DZ + 0.46), (TW, TD, 0.92), p["wood"]).name = "s%d_col-colonly" % si
    # buz kasaları + buz + balık
    ice = []
    for q, dx in enumerate((-1.0, 0.1, 1.1)):
        c = Vector((cx + dx, cy - 0.05, DZ + 0.92))
        ice.append(K.box(root, "s%d_crate%d" % (si, q), c + Vector((0, 0, 0.1)), (0.9, 0.7, 0.2), p["wood_lt"]))
        for b in range(6):
            ice.append(K.box(root, "s%d_ice%d_%d" % (si, q, b), c + Vector((rnd.uniform(-0.3, 0.3), rnd.uniform(-0.22, 0.22), 0.22)), (0.18, 0.16, 0.08), m_ice,
                             rot=(rnd.uniform(-0.3, 0.3), rnd.uniform(-0.3, 0.3), rnd.uniform(0, 3))))
        for f in range(3):
            ice.append(fish("s%d_fish%d_%d" % (si, q, f), c + Vector((rnd.uniform(-0.2, 0.2), -0.2 + f * 0.2, 0.3)), 0.55, rnd.uniform(-0.3, 0.3), m_fish if (f + si) % 3 else m_fish2))
    KK.merge(root, "stall%d_goods" % si, ice)
    KK.merge(root, "stall%d_baskets" % si, basket("s%d_bk0" % si, (cx - TW / 2 - 0.4, cy - 0.7, DZ), 0.3, 0.4) + basket("s%d_bk1" % si, (cx + TW / 2 + 0.35, cy - 0.6, DZ), 0.26, 0.34))
    # tente: 4 direk + çatı bezi (arka sabit, ön saçak dalgalanır)
    TH = 2.5
    posts = []
    for sx in (-1, 1):
        for sy, h in ((-1, TH - 0.25), (1, TH)):
            posts.append(K.box(root, "s%d_post%d%d" % (si, sx, sy), (cx + sx * (TW / 2 + 0.05), cy + sy * 0.75, DZ + h / 2), (0.08, 0.08, h), p["wood"], col=True))
    for sy, h in ((-1, TH - 0.25), (1, TH)):
        posts.append(K.box(root, "s%d_beam%d" % (si, sy), (cx, cy + sy * 0.75, DZ + h), (TW + 0.25, 0.08, 0.08), p["wood"]))
    KK.merge(root, "stall%d_frame" % si, posts)
    roof = A.cloth(root, "s%d_tent" % si, TW + 0.4, 1.6, 8, 4, [m_tent[mi]], origin=(0, 0, 0), thick=0.01)
    # bezi arka kirişten öne eğimli serer (yerel -Z = öne aşağı)
    roof.rotation_euler = (math.radians(-81), 0, 0)
    roof.location = (cx, cy + 0.8, DZ + TH + 0.05)
    bpy.context.view_layer.update()
    flap = A.cloth(root, "s%d_flap" % si, TW + 0.4, 0.35, 8, 3, [m_tent[mi]], origin=(cx, cy - 0.78, DZ + TH - 0.2), thick=0.01)
    an.sheet("tf%d" % si, flap, (cx - TW / 2 - 0.2, cy - 0.78, DZ + TH - 0.2), (cx + TW / 2 + 0.2, cy - 0.78, DZ + TH - 0.2), 0.35, cols=3, nseg=2, amp=10.0, k=2, lag=0.6, col_lag=0.9)
    # arka kirişte kurutulan balıklar (iple asılı, her biri salınır)
    for f in range(4):
        x = cx - TW / 2 + 0.5 + f * (TW - 1.0) / 3
        top = (x, cy + 0.75, DZ + TH - 0.05)
        cord = PH.pipe(root, "s%d_dc%d" % (si, f), top, (x, cy + 0.75, DZ + TH - 0.35), 0.006, p["rope"], segs=4)
        fo = fish("s%d_dry%d" % (si, f), (0, 0, 0), 0.5, 0.0, m_fishd)
        fo.rotation_euler = (0, math.pi / 2, 0); fo.location = (x, cy + 0.75, DZ + TH - 0.62)
        bpy.context.view_layer.update()
        an.sway("dry%d_%d" % (si, f), top, [KK.merge(root, "dryfish%d_%d" % (si, f), [cord, fo])], amp=(8.0, 5.0), k=(1, 2), phase=(f * 1.3 + si, f))
# ---------------- direkler arası asılı ağ (su tarafı) + yüzer şamandıralar
NX0, NX1 = 4.0, 6.6
for x in (NX0, NX1):
    K.box(root, "npost%d" % int(x * 10), (x, Y1 - 0.25, DZ + 1.3), (0.12, 0.12, 2.6), p["wood"], col=True)
PH.pipe(root, "nbar", (NX0, Y1 - 0.25, DZ + 2.5), (NX1, Y1 - 0.25, DZ + 2.5), 0.04, p["wood"], segs=6)
net = A.cloth(root, "net", NX1 - NX0 - 0.2, 1.9, 24, 18, [p["net"]], origin=((NX0 + NX1) / 2, Y1 - 0.25, DZ + 2.46), thick=0.01,
              mat_fn=lambda u, v: -1 if (int(u * 24) % 2 == 1 and int(v * 18) % 2 == 1 and 0.04 < u < 0.96 and v < 0.94) else 0)
an.sheet("net", net, (NX0 + 0.1, Y1 - 0.25, DZ + 2.46), (NX1 - 0.1, Y1 - 0.25, DZ + 2.46), 1.9, cols=3, nseg=3, amp=7.0, k=1, lag=0.6)
# ---------------- fenerler (tente kirişlerinde)
for si, (cx, cy, mi) in enumerate(STALLS):
    KK.hang_lantern(an, root, "lant%d" % si, (cx + TW / 2 - 0.1, cy - 0.75, DZ + 2.5 - 0.27), p, r=0.14, h=0.36, phase=si * 1.4)
# ---------------- yanaşma kazığı + halat halkası (su tarafı)
K.cyl(root, "moor", (-6.2, Y1 + 0.5, (BED + DZ + 0.8) / 2), 0.18, DZ + 0.8 - BED, p["wood_wet"], segs=8, col=True)
K.cyl(root, "moor_wet", (-6.2, Y1 + 0.5, 0.1), 0.195, 0.45, p["wet"], segs=8, cap=False)
bpy.ops.mesh.primitive_torus_add(major_radius=0.24, minor_radius=0.03, major_segments=12, minor_segments=4, location=(-6.2, Y1 + 0.5, DZ + 0.5))
t = bpy.context.object
for c_ in t.users_collection:
    c_.objects.unlink(t)
t.name = "moor_rope"; t.data.materials.append(p["rope"]); K._link(t, root)

KK.water_ctx("fishm", -12, 12, -3, 14, z=0.0, bed=BED)
an.build()
KK.finish(root, NAME, an, view=(30, 24), zoom=0.6, aim=(0, 4.5, 1.2))
