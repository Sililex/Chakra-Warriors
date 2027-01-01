"""Kırsal kit: DOCK (iskele) — kit.csv: kotlar 0,4 / 1,4 / 3,6 (mutlak su üstü; su = 0); "Basamak suya bakar, rampa kara
yönünde, üstte ağ terası." Model: "3,6x14 kazık iskele, 4 m aks; 5 m baş, açık ağ rafı ve yan iniş."
Kot noktaları: L0 (0, -9, 0,4) baştaki su basamağının alt sahanlığı; L1 (0, -1, 1,4) iskele tabliyesi; L2 (-5, 8, 3,6) kıyıda ağ terası.
Düzen: tabliye 3,6 m x 14 m (y -7,2..6,8), kazık sıraları 4 m aksla (y -7, -3, 1, 5), uçta 5 m genişlik baş; baştan suya inen
7 rıhtlı (0,143) basamak + 0,4 sahanlığı; sağda yan iniş (0,4 alçak iskele + 7 rıht); solda kayık halatla babaya bağlı
(kiri_harbor_boat, kendi rıhtım parçası çıkarıldı); kıyıda taş rıhtım, sağda kara yönüne çıkan kayık kızağı (rampa 1:6),
arkada 14 rıhtlı (7 + 2,4 sahanlık + 7) merdivenle 3,6 m ağ terası, terasta açık ağ rafı (asılı ağlar rüzgârda dalgalanır).
Kazıklar su altında göl tabanına (-2,5) iner. Varyant: kiyi (temel) / kaya (taş baş keson, arduvaz) / kar (dik çatı, kar).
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

V = RK.variant('kiyi')
NAME = RK.asset_name("dock", V, 'kiyi')
K.reset()
root = K.root(NAME)
P = RK.pal(V)
an = KK.Anim(root, NAME)
cx = RK.ctx(NAME)
ROCK, SNOW = V == 'kaya', V == 'kar'

Z0, Z1, Z2 = 0.4, 1.4, 3.6
BED = -2.5
DT = 0.1                       # kalas kalınlığı
mw, mwd = P['wood'], P['wood_dk']


def piles(tag, xs, y, z_top, r=0.15):
    for i, x in enumerate(xs):
        K.cyl(root, "%s_p%d" % (tag, i), (x, y, (BED + z_top) / 2), r, z_top - BED, mwd, segs=6, col=True)
        K.cyl(root, "%s_w%d" % (tag, i), (x, y, 0.05), r + 0.012, 0.3, P['moss'], segs=6, cap=False)   # su çizgisinde yosun bandı
    PH.beam(root, "%s_cap" % tag, (xs[0] - 0.25, y, z_top - 0.1), (xs[-1] + 0.25, y, z_top - 0.1), 0.24, 0.2, mwd)


def deck(tag, x0, x1, y0, y1, z, step=0.42):
    """Kalas döşeme (X boyunca kalaslar) + altında iki kiriş; tek ayrı çarpışma levhası."""
    n = max(1, int((y1 - y0) / step))
    for i in range(n):
        yy = y0 + (y1 - y0) * (i + 0.5) / n
        K.box(root, "%s_pl%d" % (tag, i), ((x0 + x1) / 2 + (0.03 if i % 3 == 0 else 0), yy, z - DT / 2), (x1 - x0, (y1 - y0) / n - 0.025, DT), mw if i % 4 else P['wood_lt'])
    for s in (-1, 1):
        PH.beam(root, "%s_str%d" % (tag, s), ((x0 + x1) / 2 + s * (x1 - x0) * 0.35, y0, z - DT - 0.11), ((x0 + x1) / 2 + s * (x1 - x0) * 0.35, y1, z - DT - 0.11), 0.16, 0.22, mwd)
    RK.colonly_box(root, "%s_walk" % tag, ((x0 + x1) / 2, (y0 + y1) / 2, z - 0.1), (x1 - x0, y1 - y0, 0.2))


# ---------------------------------------------------------------- tabliye 3,6 x 14 + 5 m baş
DX = 1.8
deck("deck", -DX, DX, -3.2, 6.8, Z1)
if ROCK:
    # baş: taş keson (göl tabanından 1,4'e örgü blok), üstü taş döşeme
    RK.block(root, "head", -2.5, 2.5, -7.2, -3.2, BED, Z1, P['stone_dk'])
    for nm, a, b, o, sd in (("hf_f", (-2.5, -7.2), (2.5, -7.2), (0, -1), 1), ("hf_l", (-2.5, -7.2), (-2.5, -3.2), (-1, 0), 2),
                            ("hf_r", (2.5, -7.2), (2.5, -3.2), (1, 0), 3)):
        RK.stone_face(root, nm, a, b, -0.6, Z1, P['stone'], P['stone_dk'], out=o, seed=sd, bw=1.0, bh=0.5)
else:
    deck("head", -2.5, 2.5, -7.2, -3.2, Z1)
    piles("bh0", (-2.2, 0.0, 2.2), -7.0, Z1 - DT - 0.2)
    piles("bh1", (-2.2, 0.0, 2.2), -3.4, Z1 - DT - 0.2)
for k, y in enumerate((-3.0, 1.0, 5.0)):
    piles("b%d" % k, (-1.55, 1.55), y, Z1 - DT - 0.2)
# korkuluk yok (balıkçı iskelesi, kayığa iniş) — yalnız kenarda ayak bağı kirişi + babalar
for s in (-1, 1):
    PH.beam(root, "curb%d" % s, (s * (DX - 0.06), -3.1, Z1 + 0.06), (s * (DX - 0.06), 6.7, Z1 + 0.06), 0.12, 0.12, mwd)
for i, (x, y) in enumerate(((-1.35, -1.6), (2.2, -6.9), (-2.2, -6.9), (1.35, 4.4))):
    K.cyl(root, "bollard%d" % i, (x, y, Z1 + 0.11), 0.11, 0.22, P['iron'], segs=8, col=True)
    K.cyl(root, "bollard%d_t" % i, (x, y, Z1 + 0.24), 0.15, 0.05, P['iron'], segs=8)

# ---------------------------------------------------------------- suya bakan basamak (baştan -Y, 7 rıht) + 0,4 sahanlık
sF = RK.stairs(root, "st_water", (0.0, -7.2 - 7 * 0.34), 0, 2.0, Z0, Z1, P, kind='wood', rails=(False, False), fill=Z0)
yb = -7.2 - 7 * 0.34
deck("lowF", -1.4, 1.4, yb - 1.1, yb, Z0)
piles("lf", (-1.2, 1.2), yb - 0.9, Z0 - DT - 0.2, r=0.12)
piles("lf2", (-1.2, 1.2), yb + 0.1, Z0 - DT - 0.2, r=0.12)
for j in range(4):
    PH.beam(root, "st_water_post%d" % j, (-1.05 + 0.7 * j, yb + 0.3, BED), (-1.05 + 0.7 * j, yb + 0.3, Z0 - 0.05), 0.12, 0.12, mwd)
# ---------------------------------------------------------------- yan iniş (sağ, 0,4 alçak iskele + 7 rıht)
deck("lowS", DX, DX + 1.4, -2.2, 1.0, Z0)
piles("ls0", (DX + 0.2, DX + 1.2), -2.0, Z0 - DT - 0.2, r=0.12)
piles("ls1", (DX + 0.2, DX + 1.2), 0.8, Z0 - DT - 0.2, r=0.12)
RK.stairs(root, "st_side", (DX + 0.7, 1.0), 0, 1.3, Z0, Z1, P, kind='wood', rails=(False, True), fill=Z0)
deck("topS", DX, DX + 1.4, 1.0 + 7 * 0.34, 4.6, Z1)
piles("ts", (DX + 0.2, DX + 1.2), 4.3, Z1 - DT - 0.2, r=0.12)

# ---------------------------------------------------------------- kıyı: taş rıhtım (1,4) + kayık kızağı (rampa, kara yönünde)
QY0, QY1, QX0, QX1 = 6.8, 14.5, -8.2, 8.0
RK.block(root, "quay", QX0, QX1, QY0, QY1, BED, Z1, P['stone_dk'])
RK.stone_face(root, "qf", (QX0, QY0), (-DX, QY0), -0.6, Z1, P['stone'], P['stone_dk'], out=(0, -1), seed=7, bw=1.7, bh=0.65)
RK.stone_face(root, "qf2", (DX + 1.4, QY0), (3.9, QY0), -0.6, Z1, P['stone'], P['stone_dk'], out=(0, -1), seed=8, bw=1.7, bh=0.65)
RK.stone_face(root, "qf3", (QX0, QY0), (QX0, QY1), -0.6, Z1, P['stone'], P['stone_dk'], out=(-1, 0), seed=9, bw=1.8, bh=0.7)
K.box(root, "quay_top", ((QX0 + QX1) / 2, (QY0 + QY1) / 2, Z1 + 0.01), (QX1 - QX0, QY1 - QY0, 0.02), P['gravel'])
# kızak: 1:6, y 6,8 -> -2,8 ; kotu 1,4 -> -0,2 (suya girer)
SX0, SX1 = 4.1, 6.9
sl_y0, sl_y1, sl_z0 = -2.8, QY0, -0.2
bm = bmesh.new()
pts = [(sl_y0, sl_z0), (sl_y1, Z1), (sl_y1, BED), (sl_y0, BED)]
K.side_prism(root, "slip", pts, SX0, SX1, P['stone'])
K.ramp_col(root, "slip_r", SX0, SX1, sl_y0, sl_y1, sl_z0, Z1, thick=0.4)
for i in range(14):   # traversler + iki ray
    t = i / 13
    y = sl_y0 + (sl_y1 - sl_y0) * t; z = sl_z0 + (Z1 - sl_z0) * t
    K.box(root, "sleeper%d" % i, ((SX0 + SX1) / 2, y, z + 0.05), (SX1 - SX0 - 0.3, 0.18, 0.1), mwd)
for s in (-1, 1):
    PH.beam(root, "slrail%d" % s, ((SX0 + SX1) / 2 + s * 0.6, sl_y0, sl_z0 + 0.14), ((SX0 + SX1) / 2 + s * 0.6, sl_y1, Z1 + 0.14), 0.12, 0.08, mw)
# kızak başında ırgat (vinç)
for s in (-1, 1):
    K.box(root, "winch_p%d" % s, ((SX0 + SX1) / 2 + s * 0.6, QY0 + 1.2, Z1 + 0.45), (0.14, 0.14, 0.9), mwd, col=True)
K.cyl(root, "winch_drum", ((SX0 + SX1) / 2, QY0 + 1.2, Z1 + 0.75), 0.16, 1.1, mw, segs=10, axis='X')
K.cyl(root, "winch_rope", ((SX0 + SX1) / 2, QY0 + 1.2, Z1 + 0.75), 0.18, 0.5, P['rope'], segs=10, axis='X')

# ---------------------------------------------------------------- ağ terası (3,6) + merdiven (7 + 2,4 + 7, -X yönünde)
NX0, NX1, NY0, NY1 = -7.9, -3.6, 8.4, 12.8
s2 = RK.stairs(root, "st_net", (-2.6 + 2 * 7 * 0.34 + 2.4, 11.0), 90, 1.3, Z1, Z2, P, kind='wood', rails=(True, True), fill=Z1)
end = s2['end']
deck("nt", NX0, NX1, NY0, NY1, Z2)
deck("ntlink", NX1, end[0] + 0.05, 10.35, 11.65, Z2)
for i, (x, y) in enumerate(((NX0 + 0.2, NY0 + 0.2), (NX1 - 0.2, NY0 + 0.2), (NX0 + 0.2, NY1 - 0.2), (NX1 - 0.2, NY1 - 0.2), ((NX0 + NX1) / 2, NY0 + 0.2), ((NX0 + NX1) / 2, NY1 - 0.2))):
    K.box(root, "ntleg%d" % i, (x, y, (Z1 + Z2) / 2 - 0.1), (0.2, 0.2, Z2 - Z1 - 0.2), mwd, col=True)
for s in (-1, 1):
    PH.beam(root, "ntbr%d" % s, (NX0 + 0.2, NY0 + 0.2 if s < 0 else NY1 - 0.2, Z1), (NX1 - 0.2, NY0 + 0.2 if s < 0 else NY1 - 0.2, Z2 - 0.3), 0.1, 0.1, mwd)
RK.rail(root, "nt_rl", [(NX1 - 0.06, NY0 + 0.06, Z2), (NX0 + 0.06, NY0 + 0.06, Z2), (NX0 + 0.06, NY1 - 0.06, Z2), (NX1 - 0.06, NY1 - 0.06, Z2), (NX1 - 0.06, 11.65, Z2)], P)
RK.rail(root, "nt_rl2", [(NX1 - 0.06, 10.35, Z2), (NX1 - 0.06, NY0 + 0.06, Z2)], P)
RK.rail(root, "ntl_rl", [(NX1, 10.41, Z2), (end[0], 10.41, Z2)], P)
RK.rail(root, "ntl_rl2", [(NX1, 11.59, Z2), (end[0], 11.59, Z2)], P)
# açık ağ rafı: iki çatal direk + üst sırık, üç asılı ağ (dalgalanır) + şamandıralar; arka yarıda küçük saçak
RX0, RX1, RY = NX0 + 0.5, NX1 - 0.5, (NY0 + NY1) / 2
for i, x in enumerate((RX0, RX1)):
    K.box(root, "rack_p%d" % i, (x, RY, Z2 + 1.25), (0.14, 0.14, 2.5), mwd, col=True)
PH.pipe(root, "rack_bar", (RX0 - 0.2, RY, Z2 + 2.42), (RX1 + 0.2, RY, Z2 + 2.42), 0.05, mw, segs=6)
for i in range(3):
    xa = RX0 + 0.15 + i * (RX1 - RX0 - 0.3) / 3; xb = xa + (RX1 - RX0 - 0.3) / 3 - 0.08
    net = A.cloth(root, "net%d" % i, xb - xa, 1.9, 6, 8, [P['net']], origin=((xa + xb) / 2, RY, Z2 + 2.38), thick=0.0)
    md = net.modifiers.new("wf", 'WIREFRAME'); md.thickness = 0.014
    bpy.context.view_layer.objects.active = net
    bpy.ops.object.modifier_apply(modifier="wf")
    an.sheet("net%d" % i, net, (xa, RY, Z2 + 2.38), (xb, RY, Z2 + 2.38), 1.9, cols=2, nseg=3, amp=7.0, k=1, lag=0.5, col_lag=0.8 + i)
    fl = K.cyl(root, "float%d" % i, ((xa + xb) / 2, RY - 0.03, Z2 + 0.55), 0.07, 0.12, P['clay'] if V != 'kiyi' else P['cloth_c'], segs=8, axis='Y')
    an.sway("fl%d" % i, ((xa + xb) / 2, RY, Z2 + 2.38), [fl], amp=(5.0, 2.0), k=(1, 1), phase=(i * 0.8, 0.0), length=0.4)
# saçak (terasın arka yarısı), iklime göre
pitch = 48 if SNOW else (18 if ROCK else 27)
for i, (x, y) in enumerate(((NX0 + 0.2, NY1 - 0.2), (NX1 - 0.2, NY1 - 0.2))):
    K.box(root, "eave_p%d" % i, (x, y, Z2 + 1.3), (0.16, 0.16, 2.6), mwd, col=True)
RK.roof(root, "nt_roof", NX0 + 0.2, NX1 - 0.2, RY + 0.4, NY1 - 0.1, Z2 + 2.6, P, axis='X', pitch=pitch, ov=0.3, kind='slate' if ROCK else 'tile')
# kayık (bitmiş prop): rıhtım parçası atılır, halat sol babaya (-1,35, -1,6)
RK.import_prop(root, NAME, "kiri_harbor_boat", (-4.1, 1.0, 0.0), rot_z=math.radians(-90), drop=("quay", "qmoss", "bollard"))
# ıslak bant + yosun (kazık su çizgisi zaten); kıyıda halat yumağı + sepet
K.cyl(root, "coil", (-0.9, 5.8, Z1 + 0.06), 0.28, 0.12, P['rope'], segs=12)
A.lathe(root, "basket", [(0.2, 0.0), (0.28, 0.35), (0.3, 0.38), (0.0, 0.05)], P['thatch'], segs=10, center=(0.9, 6.1, Z1))
if SNOW:
    K.box(root, "q_snow", (-5.0, 13.6, Z1 + 0.06), (6.0, 1.6, 0.1), P['snow'])
    K.box(root, "q_snow2", (2.0, 14.0, Z1 + 0.06), (8.0, 0.9, 0.1), P['snow'])
    for i in range(6):
        RK.rock(root, "pile_snow%d" % i, (-1.55 if i % 2 else 1.55, -3.0 + 4.0 * (i // 2), Z1 - 0.28), 0.18, P['snow'], seed=i, flat=0.5, col=False)

RK.water_plane(cx, -14, 14, -14, QY0, z=0.0, bed=BED)
RK.figure(cx, "fig_low", 0.0, yb - 0.6, Z0)
RK.figure(cx, "fig_deck", 0.6, -1.0, Z1)
RK.figure(cx, "fig_net", -5.0, 9.2, Z2)
RK.figure(cx, "fig_slip", 5.5, 9.0, Z1)
RK.finish(root, NAME, an, view=(40, 24), zoom=0.8, details=(
    ("detail_head", (7.5, -15.0, 4.0), (0.0, -6.0, 0.8), 30),
    ("detail_net", (2.0, 2.0, 7.5), (-5.5, 10.5, 3.8), 30),
))
