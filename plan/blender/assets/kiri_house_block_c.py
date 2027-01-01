"""Kiri ev bloğu C (B-Ki1 varyantı): uzun 2 katlı gri-mavi sıva sıra ev, koyu yeşil kiremit beşik çatı (30°, yürünür),
çatının sağ ucuna yığılmış 3. kat kutu oda (düz dam, yeşil harpuşta) + önünde metal balkon ve çamaşır; arka sol köşede
ince tuğla merdiven kulesi (taçlı). Yandaki ayaklı su kulesinden çıkan 30 cm boru ön cephe boyunca kelepçeli gider ve
sağ uçta duvara girer (iki ucu bağlı); boruya bağlı vanalı çeşme kolu taş yalağın üstünde açık ağızla biter, yalağa damlar.
Kaynak: refs/kiri/Kirigakure.png + Kirivillage.png (dik bloklar, yeşil/mavi kiremit, kule), DUNYA_PLANI §4.4 B-Ki1.
Orijin = ön kapı önü, cephe -Y.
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

NAME = "kiri_house_block_c"
K.reset()
root = K.root(NAME)
p = KK.pal()
KK.lantern_mat_paper_glow(p)
an = KK.Anim(root, NAME)
dr = KK.Drips(an, p)

FH = 3.2
X0, X1, Y0, Y1 = -4.0, 8.0, 0.0, 5.5
BZ = 2 * FH
UX0 = 4.0                                   # üst kutu oda x başlangıcı
K.box(root, "block", ((X0 + X1) / 2, (Y0 + Y1) / 2, BZ / 2), (X1 - X0, Y1 - Y0, BZ), p["plaster"], col=True)
K.box(root, "plinth", ((X0 + X1) / 2, (Y0 + Y1) / 2, 0.2), (X1 - X0 + 0.16, Y1 - Y0 + 0.16, 0.4), p["stone_dk"], col=True)
K.box(root, "band", ((X0 + X1) / 2, (Y0 + Y1) / 2, FH), (X1 - X0 + 0.12, Y1 - Y0 + 0.12, 0.18), p["plaster_dk"])
K.box(root, "eave", ((X0 + X1) / 2, (Y0 + Y1) / 2, BZ - 0.1), (X1 - X0 + 0.2, Y1 - Y0 + 0.2, 0.2), p["plaster_dk"])
KK.box_windows(root, "win_f", 'X', Y0, -1, (-2.6, 2.0, 3.6, 6.4), (1.6, FH + 1.6), 1.1, 0.9, p)
KK.box_windows(root, "win_f2", 'X', Y0, -1, (-1.0, 0.6), (FH + 1.6,), 0.9, 0.9, p)
KK.box_windows(root, "win_b", 'X', Y1, 1, (-1.0, 2.0, 5.0), (1.6, FH + 1.6), 1.0, 0.9, p)
KK.box_windows(root, "win_r", 'Y', X1, 1, (1.5, 4.0), (1.6, FH + 1.6, 2 * FH + 1.6), 0.9, 0.9, p)
KK.door(root, "door", 0.0, Y0, 0.0, 0.0, p, w=1.2)
KK.door(root, "door2", 5.0, Y0, 0.0, 0.0, p, w=1.0)
# ---------------- beşik çatı (X0..UX0), mahya X boyunca, 30°
ov = 0.45
yc = (Y0 + Y1) / 2
half = (Y1 - Y0) / 2 + ov
rise = half * math.tan(math.radians(30))
L = half / math.cos(math.radians(30))
for s in (-1, 1):
    c = ((X0 - ov + UX0) / 2, yc + s * half / 2, BZ + rise / 2 - 0.02)
    K.box(root, "roof%d" % s, c, (UX0 - X0 + ov, L, 0.16), p["roof"], col=True, rot=(-s * math.radians(30), 0, 0))
PH.pipe(root, "ridge", (X0 - ov, yc, BZ + rise + 0.06), (UX0, yc, BZ + rise + 0.06), 0.11, p["roof"], segs=8)
K.side_prism(root, "gable", [(Y0, BZ), (Y1, BZ), (yc, BZ + rise - 0.1)], X0, X0 + 0.25, p["plaster"], col=True)
# mahya altı kiremit sıraları (gerçek çıtalar): her yüzeyde 6 yatay sıra
rows = []
for s in (-1, 1):
    for i in range(1, 7):
        t = i / 7
        y = yc + s * half * t
        z = BZ + rise * (1 - t) + 0.1
        rows.append(K.box(root, "trow%d_%d" % (s, i), ((X0 - ov + UX0) / 2, y, z), (UX0 - X0 + ov, 0.06, 0.05), p["roof"], rot=(-s * math.radians(30), 0, 0)))
KK.merge(root, "roof_rows", rows)
# ---------------- üst kutu oda (3. kat) + düz dam + balkon + çamaşır
UZ = BZ + FH
K.box(root, "upper", ((UX0 + X1) / 2, (Y0 + Y1) / 2, (BZ + UZ) / 2), (X1 - UX0, Y1 - Y0, UZ - BZ), p["plaster"], col=True)
for nm, c, sz in (("f", ((UX0 + X1) / 2, Y0 + 0.12, UZ + 0.3), (X1 - UX0, 0.24, 0.6)), ("b", ((UX0 + X1) / 2, Y1 - 0.12, UZ + 0.3), (X1 - UX0, 0.24, 0.6)),
                  ("l", (UX0 + 0.12, yc, UZ + 0.3), (0.24, Y1 - Y0, 0.6)), ("r", (X1 - 0.12, yc, UZ + 0.3), (0.24, Y1 - Y0, 0.6))):
    K.box(root, "upar_" + nm, c, sz, p["plaster_dk"], col=True)
    K.box(root, "ucope_" + nm, (c[0], c[1], UZ + 0.66), (sz[0] + 0.2, sz[1] + 0.2, 0.12), p["roof"])
KK.box_windows(root, "uwin_l", 'Y', UX0, -1, (1.4, 4.0), (BZ + 1.6,), 0.9, 0.8, p)
KK.box_windows(root, "uwin_f", 'X', Y0, -1, (7.2,), (BZ + 1.6,), 0.9, 0.9, p)
BZb = BZ + 0.1
KK.balcony(root, "balc", (UX0 + 0.3, Y0), (6.6, Y0), (0, -1, 0), BZb, 1.2, p)
KK.door(root, "bdoor", 5.0, Y0, BZb, 0.0, p, w=0.9, h=2.1)
ly = Y0 - 1.0
for x in (UX0 + 0.4, 6.5):
    PH.pipe(root, "lpole%d" % int(x * 10), (x, ly, BZb + 1.1), (x, ly, BZb + 2.0), 0.025, p["iron"], segs=6)
A.sag_rope(root, "lrope", (UX0 + 0.4, ly, BZb + 1.98), (6.5, ly, BZb + 1.98), 0.07, 0.008, p["rope"], n=14, segs=5)
for i, (x, w, h, m) in enumerate(((UX0 + 1.0, 0.7, 0.8, p["cloth_blue"]), (UX0 + 1.9, 0.6, 0.6, p["cloth_w"]))):
    zt_ = BZb + 1.98 - 0.07 * 0.8 - 0.01
    cl = A.cloth(root, "laundry%d" % i, w, h, 6, 6, [m], origin=(x, ly, zt_), thick=0.008)
    an.sheet("ln%d" % i, cl, (x - w / 2, ly, zt_), (x + w / 2, ly, zt_), h, cols=2, nseg=3, amp=8.0, k=1 + i, lag=0.7)
# ---------------- merdiven kulesi (arka sol köşe)
SX, SY, SR, SZ = X0 + 0.4, Y1 - 0.2, 1.7, 10.2
KK.drum(root, "stower", SX, SY, SR, 0.0, SZ, p["brick"])
cr, fz = KK.tile_crown(root, "s_crown", SX, SY, SR, SZ, p, over=0.4, rise=0.6, inner=0.35, segs=20)
KK.bushes(root, "s_garden", SX, SY, fz, 0.6, 3, 21, p, size=(0.6, 0.9))
KK.slit_windows(root, "s_win", SX, SY, SR, [1.4 + 1.1 * i for i in range(8)], 1, 0.5, 0.5, p, a0=math.radians(200))
KK.slit_windows(root, "s_win2", SX, SY, SR, [2.0 + 1.1 * i for i in range(7)], 1, 0.5, 0.5, p, a0=math.radians(125))
KK.door(root, "sdoor", SX + SR * math.cos(math.radians(160)), SY + SR * math.sin(math.radians(160)), 0.0, math.radians(160) + math.pi / 2, p, w=0.9)
# ---------------- ayaklı su kulesi + ana boru
WX, WY = X0 - 3.0, -1.2
WZ = 4.8
for k in range(4):
    a = math.pi / 4 + k * math.pi / 2
    b = Vector((WX + 1.1 * math.cos(a), WY + 1.1 * math.sin(a), 0))
    t = Vector((WX + 0.7 * math.cos(a), WY + 0.7 * math.sin(a), WZ))
    PH.pipe(root, "wleg%d" % k, b, t, 0.09, p["iron"], segs=8, col=True)
    K.box(root, "wfoot%d" % k, (b.x, b.y, 0.15), (0.45, 0.45, 0.3), p["stone_dk"], col=True)
for z in (1.6, 3.2):
    sq = [Vector((WX + (1.1 - 0.4 * z / WZ) * math.cos(math.pi / 4 + k * math.pi / 2), WY + (1.1 - 0.4 * z / WZ) * math.sin(math.pi / 4 + k * math.pi / 2), z)) for k in range(4)]
    for k in range(4):
        PH.beam(root, "wtie%d_%d" % (int(z * 10), k), sq[k], sq[(k + 1) % 4], 0.07, 0.07, p["iron"])
zb, zt = KK.tank(root, "wtank", WX, WY, WZ, 1.15, 1.8, p, legs=0.25)
pz = 3.65
main = [(WX, WY, zb - 0.05), (WX, WY, pz), (WX, Y0 - 0.4, pz), (X1 - 0.6, Y0 - 0.4, pz), (X1 - 0.6, Y0 + 0.1, pz)]
KK.elbow_pipe(root, "pipe_main", main, 0.15, p)
PH.pipe(root, "pm_collar", (X1 - 0.6, Y0 - 0.12, pz), (X1 - 0.6, Y0 + 0.05, pz), 0.23, p["stone_dk"], segs=12)
for x in (-2.0, 1.0, 4.0, 6.8):
    KK.wall_bracket(root, "pm_br%d" % int(x * 10), (x, Y0, pz), (0, -1, 0), 0.15, p)
# çeşme kolu: ana borudan T, vana, aşağı, açık ağız; taş yalak
TXs = 2.6
tap = [(TXs, Y0 - 0.4, pz - 0.15), (TXs, Y0 - 0.4, 1.35), (TXs, Y0 - 0.75, 1.2)]
KK.elbow_pipe(root, "pipe_tap", tap, 0.06, p, bend=0.15)
K.cyl(root, "tap_tee", (TXs, Y0 - 0.4, pz - 0.12), 0.17, 0.2, p["iron"], segs=10)
K.cyl(root, "valve", (TXs + 0.0, Y0 - 0.48, 2.4), 0.16, 0.03, p["red"], segs=10, axis='Y')
K.cyl(root, "valve_stem", (TXs, Y0 - 0.45, 2.4), 0.03, 0.12, p["iron"], segs=6, axis='Y')
mouth = (TXs, Y0 - 0.80, 1.17)
K.box(root, "trough", (TXs, Y0 - 0.85, 0.35), (1.3, 0.7, 0.7), p["stone"], col=True)
K.box(root, "trough_water", (TXs, Y0 - 0.85, 0.62), (1.1, 0.5, 0.02), p["water"])
dr.add(mouth, 0.63, n=3, k=4, phase=0.0, r=0.025)
# kapı fenerleri
for i, x in enumerate((-0.95, 0.95)):
    hook = PH.bracket(root, "lbr%d" % i, (x, Y0, 2.75), (0, -1, 0), p["iron"], reach=0.45)
    KK.hang_lantern(an, root, "lant%d" % i, hook, p, phase=0.4 + i * 1.7)
# ---------------- yosun
KK.moss_strip(root, "moss_f", (X0, Y0 - 0.08), (-0.8, Y0 - 0.08), (0, -1, 0), 0.0, 1.0, 3, p["moss"])
KK.moss_strip(root, "moss_f2", (0.8, Y0 - 0.08), (X1, Y0 - 0.08), (0, -1, 0), 0.0, 0.9, 6, p["moss_dk"])
KK.moss_strip(root, "moss_r", (X1 + 0.08, Y0), (X1 + 0.08, Y1), (1, 0, 0), 0.0, 1.3, 8, p["moss"])
KK.moss_strip(root, "moss_b", (X0 + 1.5, Y1 + 0.08), (X1, Y1 + 0.08), (0, 1, 0), 0.0, 1.5, 2, p["moss"])
KK.moss_skirt(root, "moss_s", SX, SY, SR + 0.02, 0.0, 1.2, 4, p["moss_dk"], segs=24)
K.box(root, "trough_moss", (TXs, Y0 - 0.85, 0.06), (1.34, 0.74, 0.12), p["moss_dk"])

an.build()
KK.finish(root, NAME, an, view=(25, 12), zoom=0.7)
