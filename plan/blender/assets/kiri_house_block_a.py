"""Kiri ev bloğu A (B-Ki1): 3 katlı gri-mavi sıvalı dik blok + yanına binmiş 4 katlı tuğla silindir kule + blok çatısında
çatı odası ve su deposu (üst üste yığılmış kütle). Silindirde yeşil kiremit taç + çatı bahçesi, yarık pencereler.
Depodan çıkan 30 cm'lik ana boru dirseklerle blok çatısından ön cepheye iner ve silindirin duvarına girer (iki ucu bağlı).
Depo taşma borusu yan duvardan sarkar, ağzından 8,6 m aşağıdaki ızgaraya damlar; silindir yağmur borusu dipteki
ızgaranın üstünde açık ağızla biter, damlar. Ön cephede metal balkon + çamaşır ipi (çamaşırlar salınır).
Kaynak: köyler/Current_Kirigakure.webp, refs/kiri/Kirigakure.png (silindir kuleler, kiremit taç, çatı bahçesi, yarık pencere),
DUNYA_PLANI §4.4 B-Ki1. Orijin = blok ön kapısının önü (zemin), cephe -Y.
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

NAME = "kiri_house_block_a"
K.reset()
root = K.root(NAME)
p = KK.pal()
KK.lantern_mat_paper_glow(p)
an = KK.Anim(root, NAME)
dr = KK.Drips(an, p)

FH = 3.2
BX0, BX1, BY0, BY1 = -3.0, 5.0, 0.0, 6.0
BZ = 3 * FH                               # blok çatı kotu 9,6
CX, CY, CR = 6.5, 3.6, 3.4                # silindir
CZ = 13.6
# ---------------- blok
K.box(root, "block", ((BX0 + BX1) / 2, (BY0 + BY1) / 2, BZ / 2), (BX1 - BX0, BY1 - BY0, BZ), p["plaster"], col=True)
for i, z in enumerate((FH, 2 * FH)):
    K.box(root, "band%d" % i, ((BX0 + BX1) / 2 - 0.05, (BY0 + BY1) / 2 - 0.05, z), (BX1 - BX0 + 0.12, BY1 - BY0 + 0.12, 0.18), p["plaster_dk"])
K.box(root, "plinth", ((BX0 + BX1) / 2, (BY0 + BY1) / 2, 0.2), (BX1 - BX0 + 0.16, BY1 - BY0 + 0.16, 0.4), p["stone_dk"], col=True)
# parapet + yeşil kiremit harpuşta
par = []
for nm, c, s in (("f", ((BX0 + BX1) / 2, BY0 + 0.12, BZ + 0.3), (BX1 - BX0, 0.24, 0.6)),
                 ("b", ((BX0 + BX1) / 2, BY1 - 0.12, BZ + 0.3), (BX1 - BX0, 0.24, 0.6)),
                 ("l", (BX0 + 0.12, (BY0 + BY1) / 2, BZ + 0.3), (0.24, BY1 - BY0, 0.6))):
    K.box(root, "par_" + nm, c, s, p["plaster_dk"], col=True)
    K.box(root, "cope_" + nm, (c[0], c[1], BZ + 0.66), (s[0] + 0.2, s[1] + 0.2, 0.12), p["roof"])
KK.box_windows(root, "win_f", 'X', BY0, -1, (-2.0, 2.2, 3.8), (FH * 1 + 1.6, FH * 2 + 1.6), 1.1, 0.9, p)
KK.box_windows(root, "win_f0", 'X', BY0, -1, (-2.0, 2.2), (1.6,), 1.0, 0.8, p)
KK.box_windows(root, "win_l", 'Y', BX0, -1, (1.5, 4.5), (1.6, FH + 1.6, 2 * FH + 1.6), 0.9, 0.9, p)
KK.box_windows(root, "win_b", 'X', BY1, 1, (-1.5, 1.5), (FH + 1.6, 2 * FH + 1.6), 1.0, 0.9, p)
KK.door(root, "door", 0.0, BY0, 0.0, 0.0, p)
# çatı odası (blok çatısına yığılmış) + depo
PX0, PX1, PY0, PY1, PZ = -2.8, 0.4, 2.4, 5.8, BZ + 2.8
K.box(root, "pent", ((PX0 + PX1) / 2, (PY0 + PY1) / 2, (BZ + PZ) / 2), (PX1 - PX0, PY1 - PY0, PZ - BZ), p["plaster"], col=True)
K.box(root, "pent_cope", ((PX0 + PX1) / 2, (PY0 + PY1) / 2, PZ + 0.06), (PX1 - PX0 + 0.3, PY1 - PY0 + 0.3, 0.12), p["roof"], col=True)
KK.door(root, "pdoor", -1.2, PY0, BZ, 0.0, p, w=0.9, h=2.1)
KK.box_windows(root, "pwin", 'Y', PX1, 1, (4.4,), (BZ + 1.6,), 0.9, 0.7, p)
TX, TY = -1.2, 4.1
zb, zt = KK.tank(root, "tank", TX, TY, PZ + 0.12, 0.85, 1.4, p, legs=0.7)
# ---------------- silindir kule (bloğa binmiş)
KK.drum(root, "tower", CX, CY, CR, 0.0, CZ, p["brick"])
KK.ring(root, "tw_plinth", CX, CY, CR - 0.05, CR + 0.1, 0.0, 0.45, p["stone_dk"], col=True)
KK.ring(root, "tw_band", CX, CY, CR - 0.05, CR + 0.08, 2 * FH + 0.4, 2 * FH + 0.65, p["iron"])
crown, fz = KK.tile_crown(root, "tw_crown", CX, CY, CR, CZ, p)
KK.bushes(root, "tw_garden", CX, CY, fz, 1.9, 9, 3, p)
def skip(a):
    d = (a - math.pi + math.pi) % (2 * math.pi) - math.pi          # bloğa bakan yüz (-X) + boru yeri
    return abs(d) < 0.85 or abs((a + math.pi) % (2 * math.pi) - math.pi) < 0.2
KK.slit_windows(root, "tw_win", CX, CY, CR, [1.7 + 1.6 * i for i in range(8)], 14, 0.85, 0.32, p, a0=0.11, skip=skip)
KK.door(root, "tdoor", CX + CR * math.cos(-1.2) , CY + CR * math.sin(-1.2), 0.0, -1.2 + math.pi / 2, p, w=1.0)
# ---------------- ana boru (depo -> çatı odası -> blok çatısı -> ön cephe -> silindir duvarı)
PR = 0.15
pz = PZ + 0.12 + 0.7 + 0.35
main = [(TX + 0.85, TY, pz), (PX1 + 0.35, TY, pz), (PX1 + 0.35, TY, BZ + 0.45), (2.4, TY, BZ + 0.45), (2.4, TY, BZ + 0.95),
        (2.4, BY0 - 0.35, BZ + 0.95), (2.4, BY0 - 0.35, 2.3), (4.3, BY0 - 0.35, 2.3), (4.3, 1.55, 2.3)]
KK.elbow_pipe(root, "pipe_main", main, PR, p)
for z in (3.5, 5.5, 7.5):
    KK.wall_bracket(root, "pm_br%d" % int(z), (2.4, BY0, z), (0, -1, 0), PR, p)
# silindir duvarına giriş bileziği
PH.pipe(root, "pm_collar", (4.3, 1.35, 2.3), (4.3, 1.75, 2.3), PR * 1.5, p["stone_dk"], segs=12)
# depo taşma borusu: yan duvarın dışına sarkar, ağızdan damlar
oz = zb + 1.4 * 0.85
over = [(TX - 0.8, TY, oz), (BX0 - 0.35, TY, oz), (BX0 - 0.35, TY, 8.6)]
KK.elbow_pipe(root, "pipe_over", over, 0.06, p, mat=p["iron"])
for z in (9.0, 11.0):
    KK.wall_bracket(root, "po_br%d" % int(z), (BX0, TY, z), (-1, 0, 0), 0.06, p)
K.box(root, "grate_o", (BX0 - 0.35, TY, 0.02), (0.5, 0.5, 0.04), p["iron"])
dr.add((BX0 - 0.35, TY, 8.6 - 0.02), 0.04, n=2, k=1, phase=0.1)
# silindir yağmur borusu: taç oluğundan iner, dipte ızgaranın üstünde açık ağız
ga = 0.0
gx, gy = CX + (CR + 0.25) * math.cos(ga), CY + (CR + 0.25) * math.sin(ga)
rain = [(CX + (CR + 0.25) * math.cos(ga), CY, CZ - 0.05), (gx, gy, 0.75), (gx + 0.35, gy, 0.55)]
KK.elbow_pipe(root, "pipe_rain", rain, 0.09, p, bend=0.25)
for z in (3.0, 6.0, 9.0, 12.0):
    KK.wall_bracket(root, "pr_br%d" % int(z), (CX + CR, CY, z), (1, 0, 0), 0.09, p)
K.box(root, "grate_r", (gx + 0.42, gy, 0.02), (0.5, 0.5, 0.04), p["iron"])
dr.add((gx + 0.42, gy, 0.47), 0.04, n=2, k=3, phase=0.3)
# ---------------- metal balkon + çamaşır
BZb = FH + 0.15
c = KK.balcony(root, "balc", (-2.8, BY0), (1.0, BY0), (0, -1, 0), BZb, 1.3, p)
KK.door(root, "bdoor", -1.9, BY0, BZb, 0.0, p, w=0.9, h=2.1)
ly = BY0 - 1.1
for x in (-2.7, 0.9):
    PH.pipe(root, "lpole%d" % int(x * 10), (x, ly, BZb + 1.1), (x, ly, BZb + 2.0), 0.025, p["iron"], segs=6)
rope, rpts = A.sag_rope(root, "lrope", (-2.7, ly, BZb + 1.98), (0.9, ly, BZb + 1.98), 0.08, 0.008, p["rope"], n=16, segs=5)
def rz(x):
    t = (x + 2.7) / 3.6
    return BZb + 1.98 - 0.08 * 4 * t * (1 - t)
for i, (x, w, h, m) in enumerate(((-2.0, 0.9, 0.75, p["cloth_w"]), (-0.9, 0.6, 0.55, p["cloth_blue"]), (0.15, 0.7, 0.85, p["cloth_teal"]))):
    zt_ = rz(x) - 0.01
    cl = A.cloth(root, "laundry%d" % i, w, h, 6, 6, [m], origin=(x, ly, zt_), thick=0.008)
    an.sheet("ln%d" % i, cl, (x - w / 2, ly, zt_), (x + w / 2, ly, zt_), h, cols=2, nseg=3, amp=9.0 - i, k=1 + (i % 2), lag=0.7)
# kapı üstü fener (duvar dirseği)
hook = PH.bracket(root, "lbr", (0.95, BY0, 2.75), (0, -1, 0), p["iron"], reach=0.5)
KK.hang_lantern(an, root, "lant", hook, p, phase=0.6)
# ---------------- yosun (alt kısımlar)
KK.moss_skirt(root, "moss_t", CX, CY, CR + 0.1, 0.0, 1.3, 2, p["moss"])
KK.moss_strip(root, "moss_f1", (BX0, BY0 - 0.08), (-0.8, BY0 - 0.08), (0, -1, 0), 0.0, 1.0, 4, p["moss"])
KK.moss_strip(root, "moss_f2", (0.8, BY0 - 0.08), (3.2, BY0 - 0.08), (0, -1, 0), 0.0, 0.8, 7, p["moss_dk"])
KK.moss_strip(root, "moss_l", (BX0 - 0.08, BY0), (BX0 - 0.08, BY1), (-1, 0, 0), 0.0, 1.4, 9, p["moss"])
KK.moss_strip(root, "moss_b", (BX0, BY1 + 0.08), (3.4, BY1 + 0.08), (0, 1, 0), 0.0, 1.1, 5, p["moss_dk"])
# KK.moss_strip(root, "moss_par", (BX0 - 0.1, BY0 - 0.1), (BX0 - 0.1, BY1 + 0.1), (-1, 0, 0), BZ - 0.6, 0.5, 11, p["moss_dk"])

an.build()
KK.finish(root, NAME, an, view=(30, 15), zoom=0.75)
