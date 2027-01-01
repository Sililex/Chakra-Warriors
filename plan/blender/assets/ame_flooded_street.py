"""K-1 su altında kalmış sığ sokak parçası (12 x 6 m): eski taş döşeme z=-0,3, üstünde 0,3 m durgun-dalgalı su (yürünür).
Kaynak: refs/ame/Kakashi_at_Amegakure.png (ıslak, birikintili taş döşeme, derzler), Jiraiya_infiltrates.png (gölün
yükselip alt katları basması), Team_25 (ıslak alçak duvar). Plan §7 K-1 "kanallar + su altında kalmış eski sokaklar (sığ,
yürünebilir)". İki yanda yarı batık eski yapı cepheleri: kuzeyde suya gömülü iki kapı eşiği (eşik taşı suyun altında,
kapılar tahta perdeyle kapatılmış), güneyde sudan çıkan 3 rıhtlı taş basamak + yükseltilmiş kapı (eşik z=+0,18), yarı batık
taş bitme direkleri, demir sokak lambası (kafes lamba). Hareket: su yüzeyi dalgası (döşenebilir), duvar süzgecinden suya
akan su + halka, yüzen tahta ve kova dalgayla iner-kalkar, lamba salınır, saçaktan damla. Orijin: sokak ortası, su z=0."""
import sys, os, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import asset_kit as K
import _prop_anim as A
import _pass_helpers as PH
import _kiri_kit as KK
import _ame_kit as AK
from mathutils import Vector, Matrix

NAME = "ame_flooded_street"
K.reset()
root = K.root(NAME)
p = AK.pal()
an = KK.Anim(root, NAME)
rnd = random.Random(9)
LX, Y0, Y1 = 6.0, -3.0, 3.0
ZP = -0.3
# ---- taş döşeme (gerçek taşlar, hafif oynamış) + çarpışma
st = []
row = 0
y = Y0 + 0.02
while y < Y1 - 0.05:
    h_ = rnd.uniform(0.35, 0.5)
    x = -LX - (rnd.uniform(0, 0.3) if row % 2 else 0)
    while x < LX:
        w = rnd.uniform(0.45, 0.75)
        xa, xb = max(x, -LX), min(x + w, LX)
        if xb - xa > 0.08:
            st.append(K.box(root, "pv%d_%d" % (row, int(x * 10)), ((xa + xb) / 2, y + h_ / 2, ZP - 0.04 + rnd.uniform(-0.015, 0.012)),
                            (xb - xa - 0.025, h_ - 0.025, 0.08), p["stone_old"], rot=(rnd.uniform(-0.02, 0.02), rnd.uniform(-0.02, 0.02), 0)))
        x += w
    y += h_; row += 1
KK.merge(root, "paving", st)
K.box(root, "bed", (0, 0, ZP - 0.25), (2 * LX, Y1 - Y0, 0.34), p["stone_dk"])
K.box(root, "pave_walk", (0, 0, ZP - 0.04), (2 * LX, Y1 - Y0, 0.08), p["stone_old"]).name = "pave_walk-colonly"
# ---- su yüzeyi
h = AK.wave_surface(an, root, "water", -LX, LX, Y0 + 0.15, Y1 - 0.15, 0.0, p["lake"], ng=(24, 12), nb=(6, 3),
                    waves=[(0.02, 1, 0, 1, 0.0), (0.014, 0, 1, 2, 1.1), (0.01, 2, 1, 3, 2.3)])
# ---- kuzey cephe (y=+3): eski taş yapı, iki batık kapı eşiği
fac = []
for side, yw in ((1, Y1), (-1, Y0)):
    hh = [4.2, 3.6, 4.6, 3.1]
    for k in range(4):
        x0 = -LX + 3.0 * k
        K.box(root, "wall%d_%d" % (side, k), (x0 + 1.5, yw + side * 0.3, (ZP - 0.5 + hh[k]) / 2), (3.0, 0.6, hh[k] - ZP + 0.5), p["stone_old"], col=True)
        fac.append(K.box(root, "cope%d_%d" % (side, k), (x0 + 1.5, yw + side * 0.3, hh[k] + 0.06), (3.04, 0.7, 0.12), p["stone_dk"]))
    fac.append(K.box(root, "wet%d" % side, (0, yw - side * 0.005, 0.25), (2 * LX, 0.02, 1.1), p["wet"]))
    KK.moss_strip(root, "moss%d" % side, (-LX, yw - side * 0.02), (LX, yw - side * 0.02), (0, -side, 0), ZP, 0.9, 4 + side, p["moss_dk"], n=16)
for k, x in enumerate((-3.2, 3.8)):
    # batık eşik: kapı boşluğu (koyu iç) + tahta perde + suyun altındaki eşik taşı
    fac.append(K.box(root, "dhole%d" % k, (x, Y1 - 0.02, 0.85), (1.2, 0.08, 2.3), p["win_dark"]))
    for j in range(5):
        fac.append(K.box(root, "board%d_%d" % (k, j), (x, Y1 - 0.08, 0.1 + j * 0.42), (1.3 + rnd.uniform(-0.1, 0.1), 0.04, 0.32), p["wood_wet"], rot=(0, rnd.uniform(-0.06, 0.06), 0)))
    fac.append(K.box(root, "dframe%d" % k, (x, Y1 - 0.06, 2.06), (1.5, 0.14, 0.18), p["stone_dk"]))
    for s in (-1, 1):
        fac.append(K.box(root, "djamb%d_%d" % (k, s), (x + s * 0.68, Y1 - 0.06, 0.88), (0.16, 0.14, 2.36), p["stone_dk"]))
    K.box(root, "sill%d" % k, (x, Y1 - 0.25, ZP + 0.07), (1.5, 0.5, 0.14), p["stone_dk"], col=True)
# güney: sudan çıkan 3 rıhtlı basamak + yükseltilmiş kapı
SX = 1.0
for j in range(3):      # j=0 en alt / en dış basamak; bloklar duvara yaslı
    K.box(root, "step%d" % j, (SX, Y0 + 0.17 * (3 - j), ZP + 0.08 * (j + 1)), (1.8, 0.34 * (3 - j), 0.16 * (j + 1)), p["stone_dk"])
K.ramp_col(root, "step_ramp", SX - 0.9, SX + 0.9, Y0 + 1.02, Y0 + 0.01, ZP, ZP + 0.48)
fac.append(K.box(root, "sdoor", (SX, Y0 + 0.02, ZP + 0.48 + 1.1), (1.1, 0.08, 2.2), p["wood_wet"]))
fac.append(K.box(root, "sdframe", (SX, Y0 + 0.05, ZP + 0.48 + 2.28), (1.5, 0.14, 0.18), p["stone_dk"]))
fac.append(K.box(root, "swin", (-3.5, Y0 + 0.02, 1.9), (0.9, 0.08, 0.7), p["win_cold"]))
for s in (-0.25, 0.0, 0.25):
    fac.append(K.box(root, "swb%d" % int(s * 10), (-3.5 + s, Y0 + 0.07, 1.9), (0.04, 0.04, 0.74), p["iron"]))
fac.append(K.box(root, "swsill", (-3.5, Y0 + 0.1, 1.5), (1.1, 0.2, 0.1), p["stone_dk"]))
# bitme direkleri (yarı batık) + demir lamba direği
for k, x in enumerate((-4.5, -1.2, 4.6)):
    fac.append(K.cyl(root, "bol%d" % k, (x, -1.9 + (k % 2) * 0.2, ZP + 0.35), 0.16, 0.7, p["stone_dk"], segs=8, r2=0.13))
    PH.pipe(root, "bolc%d" % k, (x, -1.9 + (k % 2) * 0.2, ZP), (x, -1.9 + (k % 2) * 0.2, ZP + 0.7), 0.16, p["stone_dk"], segs=6).name = "bolc%d-colonly" % k
LPX, LPY = 2.8, -2.3
fac.append(K.cyl(root, "lpbase", (LPX, LPY, ZP + 0.25), 0.18, 0.5, p["iron"], segs=8))
fac.append(PH.pipe(root, "lpost", (LPX, LPY, ZP), (LPX, LPY, 3.6), 0.07, p["iron"], segs=8))
hook = PH.bracket(root, "lbr", (LPX, LPY, 3.5), (0, 1, 0), p["iron"], reach=0.7)
AK.cage_lamp(an, root, "lamp", hook, p, cord=0.25)
PH.pipe(root, "lpc", (LPX, LPY, ZP), (LPX, LPY, 3.6), 0.09, p["iron"], segs=6).name = "lpc-colonly"
# duvar süzgeci -> suya akan su
F = AK.Face((0, Y1), (0, -1))
mouth = F.at(-0.5, 0.45, 1.4)
AK.elbow(root, "drain", [F.at(-0.5, 0.0, 2.6), F.at(-0.5, 0.2, 2.6), F.at(-0.5, 0.2, 1.7), F.at(-0.5, 0.45, 1.4)], 0.1, p, mat=p["apipe_dk"], bend=0.2, segs=8)
pts = AK.arc_pts(mouth + Vector((0, -0.02, -0.03)), (0, -1), 1.1, 0.0, n=8)
AK.pour(an, root, "drain_w", pts, 0.13, 0.04, p, side=(1, 0, 0), nb=3, per_lane=3, k=5, slen=0.18, swid=0.025, lanes=[(-0.03, 1.0), (0.03, 0.9)])
AK.splash(an, root, "drain_s", (pts[-1].x, pts[-1].y, 0.012), p, n=3, k=2, r=0.15)
# saçak damlası (kuzey duvar tepe taşından)
dr = KK.Drips(an, p)
dr.add((4.2, Y1 - 0.04, 3.04), 0.0, n=2, k=1, r=0.028)
dr.add((-5.0, Y1 - 0.04, 3.04 + 1.1), 0.0, n=2, k=1, phase=0.4, r=0.028)
KK.merge(root, "facades", fac)
# ---- yüzen tahta + kova (dalgayla iner-kalkar, hafif yalpa)
fl = []
for nm, c, mk in (("plank", Vector((-1.8, 0.6, 0.0)), "p"), ("bucket", Vector((2.0, 1.2, 0.0)), "b")):
    if mk == "p":
        o = K.box(root, "fx_" + nm, c + Vector((0, 0, 0.0)), (1.1, 0.2, 0.05), p["wood_wet"], rot=(0, 0, 0.4))
    else:
        o = KK.merge(root, "fx_" + nm, [K.cyl(root, nm + "_b", c + Vector((0, 0, 0.05)), 0.16, 0.26, p["tin_rust"], segs=10, r2=0.19, cap=False),
                                         K.cyl(root, nm + "_f", c + Vector((0, 0, -0.07)), 0.16, 0.02, p["tin_rust"], segs=10)])
    an.rigid(nm, c, [o], tail=c + Vector((0, 0.3, 0)), roll=(0, 0, 1))
    fl.append((nm, c))


def pose_f(f, ph, out):
    for i, (nm, c) in enumerate(fl):
        z = h(c.x, c.y, ph)
        rx = 0.08 * math.sin(2 * ph + i); ry = 0.06 * math.sin(ph + 1.3 * i)
        out[nm] = {'mat': Matrix.Translation(c + Vector((0, 0, z))) @ Matrix.Rotation(rx, 4, 'X') @ Matrix.Rotation(ry, 4, 'Y')}


an.pose(pose_f)
PH.ground_at(-0.62)
_of = K.finish
K.finish = lambda r, n, video=True, views=((30, 50), (-150, 42), (0, 75)), res=(1280, 720): _of(r, n, video=video, views=views, res=res)
an.build()
KK.finish(root, NAME, an, check_frames=(0, 60, 120, 180), view=(20, 30), zoom=0.75)
