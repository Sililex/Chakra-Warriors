"""KUSA simge yapısı: ŞİFALI OT TERASI + KURUTMA SUNDURMASI — cities2: "Batı yarısı şifalı ot terasları ... 7'de kurutma
sundurması. 6'da ince bambu rüzgâr perdesi." Kanon: Kusagakure hastane köyü (refs/villages_small/kusa: 医 kulesi).
Düzen: üç ot sekisi (+0,8 / +1,6 / +2,4; her biri 16 m geniş, taş istinat), batıda (x -6,5) her kotta 5 rıhtlı (0,16 / 0,34)
taş merdiven, korkuluklu. En üst sekide kaya dibinden çıkan kaynak gözü (taş kurna) -> açık taş oluk sekiler boyunca doğuya
-> her istinadın doğu ucunda taş ağızdan bir alt sekiye dökülür -> en altta toplama havuzu (sulama mantığı). Üst sekinin
batısında açık kurutma sundurması (saz beşik çatı, üç bambu çıta, asılı ot demetleri); arkada (kuzey) ince bambu rüzgâr perdesi.
Hareket: ot demetleri salınır, rüzgâr perdesi sudareleri dalgalanır, oluk / döküntü suyu akar, ot kümeleri (flora) sallanır.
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

NAME = "kusa_herb_terrace"
K.reset()
root = K.root(NAME)
P = S.pal('kusa')
an = KK.Anim(root, NAME)
cx = RK.ctx(NAME)

XA, XB = -8.0, 8.0
LV = [(0.8, 2.0, 6.0), (1.6, 6.0, 10.0), (2.4, 10.0, 16.0)]   # (kot, ön y, arka y)
# ---------------------------------------------------------------- seki kütleleri + istinat taşı
RK.block(root, "t0", XA, XB, -3.0, 2.0, 0.0, 0.04, P['gravel'])
for i, (z, ya, yb) in enumerate(LV):
    RK.block(root, "t%d" % (i + 1), XA, XB, ya, yb, 0.0, z, P['soil'])
    RK.stone_face(root, "sf%d" % i, (XA, ya), (XB, ya), z - 0.8 if i else 0.0, z, P['stone'], P['stone_dk'], out=(0, -1), seed=i + 1, bw=0.9, bh=0.4)
    RK.stone_face(root, "sfw%d" % i, (XA, ya), (XA, yb), 0.0, z, P['stone'], P['stone_dk'], out=(-1, 0), seed=i + 7, bw=0.9, bh=0.4)
    RK.stone_face(root, "sfe%d" % i, (XB, ya), (XB, yb), 0.0, z, P['stone'], P['stone_dk'], out=(1, 0), seed=i + 11, bw=0.9, bh=0.4)
    K.box(root, "cap%d" % i, (0.0, ya + 0.15, z + 0.04), (XB - XA, 0.32, 0.08), P['stone_dk'])
# ---------------------------------------------------------------- merdivenler (batı, x -6,5): her kotta 5 rıht
SX = -6.5
for i, (z, ya, yb) in enumerate(LV):
    zl = 0.0 if i == 0 else LV[i - 1][0]
    RK.stairs(root, "st%d" % i, (SX, ya - 5 * 0.34), 0, 1.4, zl, z, P, kind='stone', rails=(True, True))
# ---------------------------------------------------------------- set kenarı alçak bambu çiti (düşme kenarı; merdiven ve su ağzı açık)
FH = 0.75


def bamboo_fence(tag, a, b, z):
    a = Vector((a[0], a[1], z)); b = Vector((b[0], b[1], z))
    L = (b - a).length
    n = max(1, int(L / 1.1))
    for q in range(n + 1):
        p = a.lerp(b, q / n)
        K.cyl(root, "%s_p%d" % (tag, q), (p.x, p.y, z + FH / 2), 0.045, FH, P['bamboo'], segs=6)
    for hh in (0.3, FH - 0.05):
        PH.pipe(root, "%s_r%d" % (tag, int(hh * 100)), (a.x, a.y, z + hh), (b.x, b.y, z + hh), 0.028, P['bamboo'], segs=6)
    PH.rail_col(root, tag + "_col", [tuple(a), tuple(b)], h=FH)


for i, (z, ya, yb) in enumerate(LV):
    yf = ya + 0.22
    gaps = sorted([(SX - 0.85, SX + 0.85), (7.3 - 0.35, 7.3 + 0.35)])
    xs = [XA + 0.12]
    for g0, g1 in gaps:
        xs += [g0, g1]
    xs.append(XB - 0.12)
    for k_ in range(0, len(xs), 2):
        if xs[k_ + 1] - xs[k_] > 0.3:
            bamboo_fence("fen%d_%d" % (i, k_), (xs[k_], yf), (xs[k_ + 1], yf), z)
    y_back = yb - 0.15 if i == 2 else yb
    bamboo_fence("fenw%d" % i, (XA + 0.12, yf), (XA + 0.12, y_back), z)
    bamboo_fence("fene%d" % i, (XB - 0.12, yf), (XB - 0.12, y_back), z)
# ---------------------------------------------------------------- ot yatakları (toprak sırtları + içe aktarılan otlar)
rnd = random.Random(5)
flor = ["flora_sari_ot_A", "flora_egrelti_B", "flora_sari_ot_B", "flora_egrelti_A", "flora_kuru_ot_A"]
k = 0
for i, (z, ya, yb) in enumerate(LV[:2]):
    for r in range(2):
        y = ya + 1.0 + r * 1.7
        RK.block(root, "bed%d_%d" % (i, r), -4.8, 5.6, y - 0.45, y + 0.45, z, z + 0.18, P['soil'], col=False)
        for c in range(3):
            x = -3.4 + c * 3.5 + rnd.uniform(-0.4, 0.4)
            if (i + r + c) % 2 == 0:
                S.plant(root, NAME, flor[k % len(flor)], (x, y, z + 0.18), rot=rnd.uniform(0, 6), scale=0.55)
                k += 1
            else:   # sıra sıra küçük ot tutamları (kendi alçak kümelerim değil: taşlarla işaretli fide çukurları)
                for q in range(4):
                    K.cyl(root, "pit%d_%d_%d_%d" % (i, r, c, q), (x - 0.9 + q * 0.6, y, z + 0.2), 0.16, 0.04, P['moss'], segs=6)
# ---------------------------------------------------------------- su: kaynak gözü -> oluk -> döküntüler -> havuz
SPX, SPY = 6.0, 14.6
z3 = LV[2][0]
RK.rock(root, "src_rock", (SPX + 0.4, SPY + 0.9, z3), 1.1, P['stone_dk'], seed=31, flat=0.9)
K.cyl(root, "basin", (SPX, SPY, z3 + 0.25), 0.75, 0.5, P['stone'], segs=14, col=True)
K.cyl(root, "basin_w", (SPX, SPY, z3 + 0.46), 0.62, 0.04, P['water'], segs=14)
WZ = [z + 0.1 for z, _, _ in LV]
pts = [(SPX + 0.65, SPY - 0.2, WZ[2] + 0.3), (7.3, SPY - 0.2, WZ[2]), (7.3, LV[2][1] + 0.2, WZ[2]), (7.3, LV[2][1] - 0.15, WZ[2] - 0.05),
       (7.3, LV[2][1] - 0.32, WZ[1] + 0.02), (7.3, LV[1][1] + 0.2, WZ[1]), (7.3, LV[1][1] - 0.15, WZ[1] - 0.05),
       (7.3, LV[1][1] - 0.32, WZ[0] + 0.02), (7.3, LV[0][1] + 0.2, WZ[0]), (7.3, LV[0][1] - 0.15, WZ[0] - 0.05),
       (7.3, LV[0][1] - 0.32, 0.12), (7.3, -0.6, 0.1)]
S.flow(an, "fl", pts, P, w=0.3, lanes=(-0.5, 0.0, 0.5), per_lane=6, k=2, side=(1, 0, 0), th=0.03)
for i, (z, ya, yb) in enumerate(LV):
    y_end = SPY - 0.2 if i == 2 else yb
    S.channel(root, "ch%d" % i, [(7.3, y_end + (0.0 if i == 2 else -0.2), WZ[i]), (7.3, ya + 0.05, WZ[i])], P, w=0.34, d=0.2)
    K.box(root, "lip%d" % i, (7.3, ya - 0.08, WZ[i] - 0.08), (0.6, 0.3, 0.1), P['stone_dk'])     # taş ağız
S.channel(root, "ch_top", [(SPX + 0.6, SPY - 0.2, WZ[2]), (7.3, SPY - 0.2, WZ[2])], P, w=0.34, d=0.2)
# toplama havuzu (en alt)
K.cyl(root, "pond_rim", (7.0, -1.2, 0.15), 1.25, 0.3, P['stone'], segs=16, col=True)
K.cyl(root, "pond_w", (7.0, -1.2, 0.27), 1.1, 0.04, P['water'], segs=16)
RK.import_prop(root, NAME, "npc_bucket", (6.0, -2.2, 0.04))
# ---------------------------------------------------------------- kurutma sundurması (üst seki batısı)
DX0, DX1, DY0, DY1 = -5.2, 1.6, 11.0, 15.0
for i, (x, y) in enumerate(((DX0, DY0), (DX1, DY0), (DX0, DY1), (DX1, DY1), ((DX0 + DX1) / 2, DY0), ((DX0 + DX1) / 2, DY1))):
    RK.frame_post(root, "dp%d" % i, x, y, z3, z3 + 2.7, P, s=0.18)
RK.roof(root, "droof", DX0, DX1, DY0, DY1, z3 + 2.7, P, axis='X', pitch=32, ov=0.6, kind='thatch')
for s, yy in ((0, DY0), (1, DY1)):
    PH.beam(root, "dtie%d" % s, (DX0, yy, z3 + 2.6), (DX1, yy, z3 + 2.6), 0.14, 0.18, P['wood_dk'])
bundles = 0
for r in range(3):
    y = DY0 + 1.0 + r * 1.0
    PH.beam(root, "dbar%d" % r, (DX0, y, z3 + 2.25), (DX1, y, z3 + 2.25), 0.06, 0.06, P['bamboo'])
    for j in range(6):
        x = DX0 + 0.6 + j * 1.1 + (0.3 if r % 2 else 0.0)
        hb = S.herb_bundle(root, "hb%d_%d" % (r, j), (x, y, z3 + 2.22), P, m=[P['herb'], P['herb2'], P['moss']][(r + j) % 3], L=0.5)
        an.sway("hb%d_%d" % (r, j), (x, y, z3 + 2.22), [hb], amp=(5.0, 4.0), k=(1, 1), phase=(r * 0.9 + j * 0.7, j * 1.1), length=0.3)
# altında ayıklama tezgâhı + sepetler
K.box(root, "bench", (-1.8, DY0 + 0.7, z3 + 0.8), (3.0, 0.6, 0.08), P['wood'], col=True)
for s in (-1, 1):
    K.box(root, "bench_l%d" % s, (-1.8 + s * 1.3, DY0 + 0.7, z3 + 0.4), (0.08, 0.5, 0.8), P['wood_dk'])
RK.import_prop(root, NAME, "npc_harvest_basket", (-3.6, DY0 + 0.6, z3))
# ---------------------------------------------------------------- ince bambu rüzgâr perdesi (kuzey kenar)
for i in range(9):
    x = XA + 0.3 + i * 1.9
    K.cyl(root, "wsp%d" % i, (x, 15.75, z3 + 1.25), 0.05, 2.5, P['bamboo'], segs=6, col=True)
for i in range(8):
    a = XA + 0.3 + i * 1.9 + 0.08; b = a + 1.74
    if a > 5.0:
        continue   # kaynak kayası arkasında perde yok
    S.sudare(an, root, "ws%d" % i, (a, 15.72, z3 + 2.35), (b, 15.72, z3 + 2.35), 1.9, P, phase=i * 0.8, amp=4.0)
RK.colonly_box(root, "ws_c", (-1.5, 15.75, z3 + 1.25), (13.0, 0.12, 2.5))

RK.figure(cx, "fig0", -4.0, 0.0, 0.0)
RK.figure(cx, "fig2", -6.0, 12.0, z3)
RK.figure(cx, "fig1", 0.0, 4.6, 0.8)
RK.finish(root, NAME, an, view=(35, 28), zoom=0.8, details=(
    ("detail_water", (12.0, -4.0, 4.0), (7.3, 6.0, 1.2), 30),
    ("detail_shed", (-10.0, 6.0, 5.0), (-2.0, 13.0, 3.6), 32),
))
