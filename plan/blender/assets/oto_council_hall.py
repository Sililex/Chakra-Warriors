"""OTO yönetim binası (jenerik lider salonu; kanon kişi yok). Köy tarifi: yüzeyde az bina, asıl kent yer altında (cities2 /
DUNYA_PLANI 8.3); soluk kerpiç, bakır, bazalt, mor bez, duvar dibi ışık. Kaynak: refs/villages_small/oto (Otogakure_Hideout:
toprağa oturan giriş, Southern/Eastern Hideout: kemerli taş kapı, mor-gri loş iç).
Düzen: yüzeyde 12 x 8 soluk kerpiç köşk, yeşillenmiş BAKIR kırma çatı; önünde batık meclis avlusu (10 x 5, -2,4) — güneyden
15 rıhtlı (8 + 2,4 m sahanlık + 7; 0,16) taş merdivenle inilir; avlunun kuzey duvarında köşkün ALTINDAKİ meclis odasına açılan
bazalt kemerli kapı (mor perde, iki yanında ışık şeridi). Avlu kenarında 1,1 m korkuluk. Merdiven başında ses köyünün işareti
olarak ahşap çerçevede asılı bronz gong (rüzgârla salınır) ve tokmağı. Köşke yüzeyden ayrı kapı (kuzey).
Hareket: gong + tokmak salınır, mor perde, iki dikey mor sancak.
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

NAME = "oto_council_hall"
K.reset()
root = K.root(NAME)
P = S.pal('oto')
P['roof'] = P['oxide']
an = KK.Anim(root, NAME)
cx = RK.ctx(NAME)

ZC = -3.2
CX0, CX1, CY0, CY1 = -5.0, 5.0, -1.0, 4.0
# ---------------------------------------------------------------- batık avlu
RK.block(root, "court", CX0 - 0.5, CX1 + 0.5, CY0 - 0.5, CY1 + 0.5, ZC - 0.3, ZC, P['basalt_lt'])
for nm, a0, a1, b0, b1 in (("w", CX0 - 0.5, CX0, CY0, CY1), ("e", CX1, CX1 + 0.5, CY0, CY1)):
    RK.block(root, "cw_" + nm, a0, a1, b0, b1, ZC, 0.0, P['basalt'])
SW = 1.8
RK.block(root, "cw_sl", CX0 - 0.5, -SW / 2, CY0 - 0.5, CY0, ZC, 0.0, P['basalt'])
RK.block(root, "cw_sr", SW / 2, CX1 + 0.5, CY0 - 0.5, CY0, ZC, 0.0, P['basalt'])
# kuzey duvar (köşkün temeli) + kemerli kapı
door_w, door_h = 1.8, 2.2
RK.wall(root, "cw_n", CX0 - 0.5, CX1 + 0.5, CY1, CY1 + 0.6, ZC, 0.0, P['basalt'], holes=[(-door_w / 2, door_w / 2, ZC, ZC + door_h)])
for k in range(11):
    a = math.pi * k / 10
    K.box(root, "vous%d" % k, (1.25 * math.cos(a), CY1 - 0.05, ZC + door_h - 0.3 + 1.0 * math.sin(a) * 0.8 + 0.3), (0.34, 0.16, 0.4), P['basalt_lt'], rot=(0, -(a - math.pi / 2), 0))
cur = A.cloth(root, "dcur", door_w, door_h - 0.1, 5, 4, [P['purple']], origin=(0.0, CY1 - 0.1, ZC + door_h - 0.05), thick=0.006)
an.sheet("dcur", cur, (-door_w / 2, CY1 - 0.1, ZC + door_h - 0.05), (door_w / 2, CY1 - 0.1, ZC + door_h - 0.05), door_h - 0.1, cols=3, nseg=3, amp=4.0, k=1, lag=0.5)
S.threshold(root, "thr", 0.0, CY1 - 0.05, ZC + 0.12, door_w, P, ground=ZC + 0.12, m=P['basalt'])
for s in (-1, 1):
    PH.beam(root, "glow%d" % s, (s * 1.3, CY1 - 0.04, ZC + 0.08), (s * 4.6, CY1 - 0.04, ZC + 0.08), 0.03, 0.03, P['glow_low'])
    fl = A.cloth(root, "ban%d" % s, 0.9, 1.9, 2, 4, [P['purple']], origin=(s * 3.0, CY1 - 0.06, -0.3), thick=0.006)
    an.sheet("ban%d" % s, fl, (s * 3.0 - 0.45, CY1 - 0.06, -0.3), (s * 3.0 + 0.45, CY1 - 0.06, -0.3), 1.9, cols=2, nseg=3, amp=3.0, k=1, lag=0.5, col_lag=0.5 + s)
    PH.beam(root, "ban_rod%d" % s, (s * 3.0 - 0.55, CY1 - 0.06, -0.28), (s * 3.0 + 0.55, CY1 - 0.06, -0.28), 0.04, 0.04, P['wood_dk'])
# basamaklı oturma sekileri (avlu yanları: meclis toplanır)
for s in (-1, 1):
    for k in range(2):
        RK.block(root, "seat%d_%d" % (s, k), s * (CX1 - 0.4 - k * 0.6) - 0.3, s * (CX1 - 0.4 - k * 0.6) + 0.3, CY0 + 0.3, CY1 - 0.6, ZC, ZC + 0.45 * (2 - k), P['basalt_lt'])
# ---------------------------------------------------------------- iniş merdiveni (güneyden)
st = RK.stairs(root, "st", (0.0, CY0), 180, SW - 0.1, ZC, 0.0, P, kind='stone', rails=(True, True), fill=ZC - 0.3, m=P['basalt_lt'], m_side=P['basalt'])
print("STAIR", st['end'])
ys = st['end'][1]
for s in (-1, 1):
    RK.block(root, "stw%d" % s, s * SW / 2 - (0.4 if s < 0 else 0.0), s * SW / 2 + (0.4 if s > 0 else 0.0), ys, CY0, ZC, 0.0, P['basalt'])
# avlu korkuluğu (zemin kotunda)
RK.rail(root, "crl_a", [(-SW / 2 - 0.2, ys, 0.0), (-SW / 2 - 0.2, CY0 - 0.25, 0.0), (CX0 - 0.25, CY0 - 0.25, 0.0), (CX0 - 0.25, CY1 + 0.3, 0.0)], P, h=1.1, m=P['wood_dk'])
RK.rail(root, "crl_b", [(SW / 2 + 0.2, ys, 0.0), (SW / 2 + 0.2, CY0 - 0.25, 0.0), (CX1 + 0.25, CY0 - 0.25, 0.0), (CX1 + 0.25, CY1 + 0.3, 0.0)], P, h=1.1, m=P['wood_dk'])
# ---------------------------------------------------------------- yüzey köşkü 12 x 8 (avlunun kuzeyi, meclis odasının üstü)
HX0, HX1, HY0, HY1 = -6.0, 6.0, CY1 + 0.6, CY1 + 8.6
ZW = 3.6
RK.block(root, "hall_floor", HX0, HX1, HY0, HY1, -0.4, 0.3, P['adobe_dk'])
RK.wall(root, "hf", HX0, HX1, HY0, HY0 + 0.45, 0.3, ZW, P['adobe'], holes=[(-4.2, -3.0, 1.4, 2.4), (-1.0, 1.0, 1.4, 2.4), (3.0, 4.2, 1.4, 2.4)])
RK.wall(root, "hb", HX0, HX1, HY1 - 0.45, HY1, 0.0, ZW, P['adobe'], holes=[(-0.65, 0.65, 0.3, 2.4)])
RK.block(root, "hl", HX0, HX0 + 0.45, HY0, HY1, 0.0, ZW, P['adobe'])
RK.block(root, "hr", HX1 - 0.45, HX1, HY0, HY1, 0.0, ZW, P['adobe'])
for i, (x, w_) in enumerate(((-3.6, 1.2), (0.0, 2.0), (3.6, 1.2))):
    S.window(root, "hw%d" % i, 'X', x, HY0, 1.4, w_, 1.0, P, glass=P['wood_dk'], bars=int(w_ / 0.25), out=-1)
RK.door_frame(root, "hdf", 0.0, HY1 - 0.22, 0.3, 1.3, 2.1, P, t=0.45)
S.threshold(root, "hthr", 0.0, HY1 + 0.14, 0.3, 1.3, P, out=1, ground=0.0)
for i in range(7):
    K.box(root, "pil%d" % i, (HX0 + 0.2 + i * 1.93, HY0 - 0.06, ZW / 2), (0.3, 0.14, ZW), P['adobe_dk'])
PR = 26
S.hip_roof(root, "hroof", HX0, HX1, HY0, HY1, ZW + 0.3, PR, 0.9, P['oxide'], th=0.18)
S.tile_rows(root, "htr", HX0, HX1, HY0, HY1, ZW + 0.3, PR, 0.9, P['copper'], th=0.18, step=0.6, w=0.06)
zt = S.hip_ridges(root, "hrg", HX0, HX1, HY0, HY1, ZW + 0.3, PR, 0.9, P['copper'], th=0.18, w=0.22)
for i, x in enumerate((-3.0, 3.0)):     # bakır menfezler (meclis odasının havası)
    PH.pipe(root, "vent%d" % i, (x, HY1 + 0.35, -0.2), (x, HY1 + 0.35, ZW + 1.6), 0.15, P['copper'], segs=10)
    A.lathe(root, "vcap%d" % i, [(0.0, 0.0), (0.4, 0.0), (0.26, 0.13), (0.03, 0.28), (0.0, 0.29)], P['copper'], segs=10, center=(x, HY1 + 0.35, ZW + 1.7))
# ---------------------------------------------------------------- meclis odası (köşkün altında, kemerli kapının ardı)
MX0, MX1, MY0, MY1 = -5.0, 5.0, CY1 + 0.6, HY1 - 0.6
RK.block(root, "m_floor", MX0 - 0.5, MX1 + 0.5, MY0, MY1 + 0.5, ZC - 0.3, ZC, P['basalt_lt'])
RK.block(root, "m_wl", MX0 - 0.5, MX0, MY0, MY1 + 0.5, ZC, -0.4, P['basalt'])
RK.block(root, "m_wr", MX1, MX1 + 0.5, MY0, MY1 + 0.5, ZC, -0.4, P['basalt'])
RK.block(root, "m_wb", MX0, MX1, MY1, MY1 + 0.5, ZC, -0.4, P['basalt'])
RK.block(root, "m_ceil", MX0 - 0.5, MX1 + 0.5, MY0, MY1 + 0.5, -0.4, -0.2, P['basalt_lt'])
for s in (-1, 1):
    PH.beam(root, "m_glow%d" % s, (s * (MX1 - 0.05), MY0 + 0.3, ZC + 0.07), (s * (MX1 - 0.05), MY1 - 0.1, ZC + 0.07), 0.03, 0.03, P['glow_low'])
RK.block(root, "m_table", -2.5, 2.5, MY0 + 2.5, MY0 + 4.0, ZC, ZC + 0.4, P['basalt_lt'])
for s in (-1, 1):
    RK.block(root, "m_bench%d" % s, -2.5, 2.5, MY0 + 3.25 + s * 1.3 - 0.25, MY0 + 3.25 + s * 1.3 + 0.25, ZC, ZC + 0.25, P['wood_dk'])
# ---------------------------------------------------------------- gong (merdiven başında, batı)
GX, GY = -3.0, ys - 0.6
for s in (-1, 1):
    K.box(root, "gpost%d" % s, (GX + s * 0.9, GY, 1.3), (0.2, 0.2, 2.6), P['wood_dk'], col=True)
    K.box(root, "gfoot%d" % s, (GX + s * 0.9, GY, 0.1), (0.5, 0.5, 0.2), P['stone_dk'])
PH.beam(root, "gbeam", (GX - 1.15, GY, 2.55), (GX + 1.15, GY, 2.55), 0.22, 0.24, P['wood_dk'])
K.box(root, "groof", (GX, GY, 2.85), (2.7, 0.9, 0.12), P['oxide'])
gong = [K.cyl(root, "gong", (GX, GY, 1.55), 0.55, 0.06, P['bronze'], segs=24, axis='Y'),
        K.cyl(root, "gong_boss", (GX, GY - 0.05, 1.55), 0.14, 0.06, P['bronze'], segs=12, axis='Y'),
        K.cyl(root, "gong_rim", (GX, GY, 1.55), 0.58, 0.1, P['iron'], segs=24, axis='Y', cap=False)]
for s in (-1, 1):
    gong.append(PH.pipe(root, "gcord%d" % s, (GX + s * 0.35, GY, 2.43), (GX + s * 0.3, GY, 2.05), 0.012, P['rope'], segs=4))
g = A.merge(root, "gong_all", gong)
an.sway("gong", (GX, GY, 2.43), [g], amp=(3.0, 0.8), k=(1, 1), phase=(0.0, 0.5), length=0.4)
mal = [PH.pipe(root, "mal_c", (GX + 0.75, GY, 2.43), (GX + 0.75, GY, 1.5), 0.01, P['rope'], segs=4),
       PH.pipe(root, "mal_h", (GX + 0.75, GY, 1.5), (GX + 0.75, GY, 1.05), 0.03, P['wood'], segs=6),
       K.cyl(root, "mal_k", (GX + 0.75, GY, 1.02), 0.09, 0.16, P['cloth_a'], segs=8)]
m = A.merge(root, "mallet", mal)
an.sway("mallet", (GX + 0.75, GY, 2.43), [m], amp=(5.0, 2.0), k=(1, 1), phase=(1.1, 0.0), length=0.4)
S.plant(root, NAME, "flora_tarla_seti_A", (8.5, 2.0, 0.0), rot=math.pi / 2)

RK.figure(cx, "fig_court", 2.0, 1.0, ZC)
RK.figure(cx, "fig_top", 2.0, ys - 1.0, 0.0)
PH.ground_at(-4.0)
S.ctx_ground(cx, -40, 40, -40, 40, [(CX0 - 0.5, CX1 + 0.5, CY0 - 0.5, CY1 + 0.6), (-SW / 2 - 0.4, SW / 2 + 0.4, ys, CY0 - 0.5)])
RK.finish(root, NAME, an, view=(25, 30), zoom=0.85, details=(
    ("detail_court", (3.2, -0.4, ZC + 1.7), (0.0, CY1, ZC + 1.6), 26),
))
