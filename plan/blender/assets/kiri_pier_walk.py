"""Kazıklı iskele / ahşap yol modülü (B-Ki2, Kiri K-1): göl seviyesinde 16 m ahşap yol (güverte sudan 0,5 m yukarıda),
çift sıra kazık 2 m arayla göl tabanından (-2,5 m) çıkar; su çizgisinde koyu ıslak bant (kazık + rıhtım duvarı).
Yolun kara ucu taş rıhtım duvarına dayanır; rıhtıma duvar boyunca 12 rıhtlı (0,16 / 0,34) taş merdiven çıkar, merdivenin
su tarafında korkuluk. İskelenin bir yanında halat korkuluk (halatlar hafif salınır), kenarda halatla asılı ahşap
usturmaçalar (tekne çarpma takozu, salınır), uçta direkte fener (salınır).
Kaynak: refs/kiri/Land_of_Water_Island.png (rıhtım + iskele), DUNYA_PLANI §4.2 K-1 (sudan 0,5 m yukarıda kazıklı yol).
Orijin = rıhtım duvarı dibinde iskele başı, su yüzeyi z=0. İskele +Y'ye uzanır.
"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import asset_kit as K
import _prop_anim as A
import _pass_helpers as PH
import _kiri_kit as KK
from mathutils import Vector

NAME = "kiri_pier_walk"
K.reset()
root = K.root(NAME)
p = KK.pal()
KK.lantern_mat_paper_glow(p)
an = KK.Anim(root, NAME)

BED = -2.5
DZ = 0.5                       # güverte üstü
W = 2.4
L = 16.0
QZ = DZ + 12 * 0.16            # rıhtım üstü 2,42
# ---------------- rıhtım duvarı (taş blok örgü) + ıslak bant + üst kenar taşı
K.courses(root, "quay", (0.5, -2.0, (BED + QZ) / 2), (14.0, 4.0, QZ - BED), p["stone"], p["stone_dk"], block=(0.9, 0.45), axis='X', seed=3)
K.box(root, "quay_solid", (0.5, -2.0, (BED + QZ) / 2), (14.0, 4.0, QZ - BED), p["stone"]).name = "quay_solid-colonly"
K.box(root, "quay_cap", (0.5, -0.2, QZ + 0.06), (14.2, 0.5, 0.12), p["stone_dk"])
K.box(root, "quay_wet", (0.5, 0.02, 0.12), (14.06, 0.06, 0.55), p["wet"])
for i, x in enumerate((-4.5, 3.0, 6.0)):
    K.cyl(root, "bollard%d" % i, (x, -0.45, QZ + 0.3), 0.16, 0.5, p["iron"], segs=10, col=True)
    K.cyl(root, "bollard_top%d" % i, (x, -0.45, QZ + 0.58), 0.21, 0.08, p["iron"], segs=10)
# ---------------- kazıklar + başlık kirişleri + boyuna kirişler
objs = []
pz_top = DZ - 0.22
for j in range(9):
    y = 0.6 + j * 2.0
    for s in (-1, 1):
        x = s * (W / 2 - 0.12)
        K.cyl(root, "pile%d_%d" % (j, s), (x, y, (BED + pz_top) / 2), 0.14, pz_top - BED, p["wood_wet"], segs=8, col=True)
        objs.append(K.cyl(root, "pwet%d_%d" % (j, s), (x, y, 0.1), 0.155, 0.45, p["wet"], segs=8, cap=False))
        objs.append(K.cyl(root, "pcap%d_%d" % (j, s), (x, y, pz_top + 0.02), 0.15, 0.04, p["iron"], segs=8))
    objs.append(K.box(root, "xbeam%d" % j, (0, y, pz_top - 0.08), (W + 0.3, 0.2, 0.16), p["wood"]))
    if j % 2 == 0 and j < 8:   # çapraz bağ (iki kazık arası)
        objs.append(PH.beam(root, "brace%d" % j, (-(W / 2 - 0.12), y, -0.3), ((W / 2 - 0.12), y, pz_top - 0.2), 0.08, 0.08, p["wood_wet"]))
KK.merge(root, "pile_bits", objs)
for s in (-1, 1):
    K.box(root, "stringer%d" % s, (s * (W / 2 - 0.12), L / 2, DZ - 0.13), (0.16, L, 0.18), p["wood"])
pl = []
n = int(L / 0.3)
for i in range(n):
    y = 0.15 + i * 0.3
    pl.append(K.box(root, "plank%d" % i, (0.0 + 0.03 * ((i * 7) % 3 - 1), y, DZ - 0.03), (W + 0.12, 0.27, 0.06), p["wood_lt"] if i % 5 else p["wood"]))
KK.merge(root, "planks", pl)
K.box(root, "deck_col", (0, L / 2, DZ - 0.05), (W + 0.12, L, 0.1), p["wood"]).name = "deck_col-colonly"
# ---------------- rıhtım merdiveni: duvar boyunca +X'te 12 rıht, su tarafında korkuluk
SY0, SY1 = 0.0, 1.3
X0 = W / 2
st = PH.empty(root, "qst", (X0, 0, 0), -math.pi / 2)        # yerel +Y = dünya +X
PH.stair_mass(st, "qstair", 12, 0.16, 0.34, -SY1, -SY0, DZ, p["stone"], fill_to=BED)
K.ramp_col(st, "qstair_ramp", -SY1, -SY0, 0.0, 12 * 0.34, DZ + 0.08, QZ + 0.02)
K.box(root, "qst_wet", (X0 + 2.04, SY1 + 0.02, 0.12), (4.08, 0.05, 0.55), p["wet"])
rp = [(X0 + 0.1, SY1 - 0.08, DZ), (X0 + 12 * 0.34, SY1 - 0.08, QZ)]
PH.rail(root, "qrail", rp, p["iron"], h=1.1, spacing=1.4, col=False)
PH.rail_col(root, "qrailc", rp, h=1.1)
# ---------------- halat korkuluk (sol kenar): direkler + sarkan halat (salınır)
posts = [Vector((-W / 2 + 0.05, 1.0 + 2.0 * i, DZ)) for i in range(8)]
for i, b in enumerate(posts):
    K.box(root, "rpost%d" % i, (b.x, b.y, DZ + 0.55), (0.12, 0.12, 1.1), p["wood"], col=True)
    K.cyl(root, "rpost_cap%d" % i, (b.x, b.y, DZ + 1.12), 0.08, 0.05, p["iron"], segs=6)
for i in range(len(posts) - 1):
    a = posts[i] + Vector((0, 0, 1.0)); b = posts[i + 1] + Vector((0, 0, 1.0))
    rope, pts = A.sag_rope(root, "hrope%d" % i, a, b, 0.22, 0.02, p["rope"], n=12, segs=5)
    # halat iki uçta direğe bağlı; orta noktası kendi ekseninde (a-b çizgisi) salınır
    rb = an.bone("hr%d" % i, a, b, roll=(0, 0, 1))
    an.binds.append(("weights", rope, (lambda q, a=a, b=b, rb=rb: {rb: 1.0})))
    def pose(f, ph, out, rb=rb, i=i):
        out[rb] = (0.0, math.radians(7) * math.sin(ph + i * 0.8), 0.0)   # kemik ekseni (Y) çevresinde
    an.pose(pose)
# ---------------- usturmaçalar (sağ kenar, halatla asılı ahşap takoz)
for i, y in enumerate((4.0, 9.0, 13.5)):
    top = Vector((W / 2 + 0.1, y, DZ - 0.05))
    o1 = PH.pipe(root, "fender_rope%d" % i, top, top + Vector((0.08, 0, -0.45)), 0.015, p["rope"], segs=4)
    o2 = K.cyl(root, "fender%d" % i, top + Vector((0.12, 0, -0.85)), 0.12, 0.75, p["wood_wet"], segs=8)
    o3 = K.cyl(root, "fender_band%d" % i, top + Vector((0.12, 0, -0.6)), 0.13, 0.05, p["rope"], segs=8, cap=False)
    an.sway("fd%d" % i, top, [KK.merge(root, "fender_%d" % i, [o1, o2, o3])], amp=(5.0, 3.0), k=(1, 2), phase=(i * 1.3, i))
# ---------------- uç direği + fener
ep = Vector((W / 2 - 0.2, L - 0.4, DZ))
K.box(root, "lamp_post", (ep.x, ep.y, DZ + 1.3), (0.14, 0.14, 2.6), p["wood"], col=True)
hook = PH.bracket(root, "lamp_arm", (ep.x, ep.y + 0.07, DZ + 2.4), (0, 1, 0), p["iron"], reach=0.5)
KK.hang_lantern(an, root, "lant", hook, p, phase=0.3)
# uç kenar kirişi
K.box(root, "end_beam", (0, L + 0.05, DZ - 0.13), (W + 0.3, 0.18, 0.2), p["wood"])
# yosun: rıhtım dibi ıslak bandın üstü
KK.moss_strip(root, "moss_q1", (-6.5, 0.06), (-1.3, 0.06), (0, 1, 0), 0.35, 0.6, 3, p["moss_dk"], n=14)
KK.moss_strip(root, "moss_q2", (X0 + 4.2, 0.06), (7.5, 0.06), (0, 1, 0), 0.35, 0.5, 5, p["moss_dk"], n=8)

KK.water_ctx("pier", -10, 10, 0.0, 22, z=0.0, bed=BED)
an.build()
KK.finish(root, NAME, an, view=(40, 22), zoom=0.55, aim=(0.5, 9, 0.8))
