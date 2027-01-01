"""B-I3 Iwa maden girişi (K-1): tabakalı kaya yamacına oyulmuş kemerli galeri ağzı, ahşap çatkı (kapı kasası):
taş ayak taşlarına oturan iki dikme + başlık kirişi (uçları kayaya gömülü) + kayaya yaslanan eğik payandalar; içeride
1,9 m arayla 4 iç çatkı (dikme + kiriş + köşe payandası). Ray hattı (0,6 m açıklık, traversler) dışarıdan galerinin
derinine girer; vagon rayın üstünde yavaşça ileri-geri gider (tekerlekler dönerek), içinde cevher. Girişin iki yanında
kaya yığınları + cevher yığını. Başlık kirişinde 鉱 levhası, çatkıda salınan fener, içeride fener.
Kaynak: DUNYA_PLANI §6.2-6.4 (K-1 maden galerileri, raylı vagon hattı, ahşap çatkı), refs/iwa/Iwagakure_no_Sato.png
(kahverengi-gri tabakalı kaya). Orijin = ray ekseninde galeri ağzı önü zemin; galeri +Y'ye girer."""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mathutils import Vector, Matrix
import _iwa_kit as I
import _kiri_kit as KK
import _kumo_kit as U
import _prop_anim as A
import asset_kit as K
import big_kit as BK

KK.N = 480     # 8 sn döngü (vagon yavaş)
NAME = "iwa_mine_entrance"
root, G = I.setup(NAME)
p = I.pal()
TW, TH, TD = 3.6, 4.0, 14.0      # galeri genişlik / kemer tepesi / derinlik
I.rock_block(G, p, 18.0, 8.5, 17.0, seed=51, y0=-0.6, rough=1.4)
rock = I.rock_objs(G.flush())
cut = I.Cutter()
cut.arch_y(0.0, 0.0, TW, TH, -4.0, TD)
cut.box((0.0, -2.0, 2.4), (5.4, 4.4, 4.8))     # çatkı yuvası: dikmeler serbest durur, kiriş uçları kayaya
I.carve(rock, cut)
dark = I.mats_door(p)["dark"]
G.box(dark, (0, TD - 0.1, TH / 2), (TW + 0.2, 0.2, TH + 0.2))           # galeri dibi karanlık
G.box(p["dirt"], (0, TD / 2 - 3.0, 0.02), (TW, TD + 6.0, 0.04), col=True) # galeri tabanı
G.box(p["dirt"], (0, -8.0, 0.01), (5.0, 10.0, 0.02))                      # dış yol

# ray hattı
RG = 0.3
for k in range(int((TD + 12.0) / 0.6)):
    y = -12.0 + 0.3 + k * 0.6
    G.box(p["wood"], (0, y, 0.06), (1.3, 0.2, 0.12))
for sx in (-1, 1):
    G.box(p["iron"], (sx * RG, (TD - 12.0) / 2 - 0.3, 0.16), (0.06, TD + 11.4, 0.08))
    G.box(p["iron"], (sx * RG, (TD - 12.0) / 2 - 0.3, 0.125), (0.14, TD + 11.4, 0.02))
G.box(p["wood"], (0, -12.2, 0.35), (1.5, 0.25, 0.5), col=True)            # ray sonu tamponu

# ahşap çatkı: ağız
PX = 2.15
for sx in (-1, 1):
    G.box(p["carve_dk"], (sx * PX, -0.5, 0.2), (0.7, 0.7, 0.4), col=True)                 # ayak taşı
    G.box(p["wood"], (sx * PX, -0.5, 2.3), (0.32, 0.32, 3.8), col=True)                    # dikme
    BK.Geo.seg_box(G, p["wood"], (sx * PX, -0.5, 3.3), (sx * 3.9, 0.9, 5.4), 0.24, 0.24)  # payanda -> kaya
    BK.Geo.seg_box(G, p["wood"], (sx * (PX - 0.1), -0.5, 3.6), (sx * 1.2, -0.5, 4.2), 0.2, 0.2)   # köşe payandası
G.box(p["wood"], (0, -0.5, 4.36), (6.6, 0.4, 0.42), col=True)                              # başlık kirişi (uçlar kayada)
G.box(p["wood"], (0, -0.5, 4.75), (6.6, 0.3, 0.3))
# levha 鉱
G.box(p["plank"], (0, -0.75, 5.35), (1.3, 0.08, 0.9))
kj = U.kanji(root, "sign_kou", "鉱", (0, -0.8, 5.35), 0.75, 0.04, p["black"])
# iç çatkılar
for k in range(4):
    y = 1.6 + k * 1.9
    for sx in (-1, 1):
        G.box(p["wood"], (sx * 1.55, y, 1.55), (0.24, 0.24, 3.1), col=True)
        BK.Geo.seg_box(G, p["wood"], (sx * 1.55, y, 2.6), (sx * 1.0, y, 3.05), 0.16, 0.16)
    G.box(p["wood"], (0, y, 3.2), (3.4, 0.28, 0.28), col=True)
    G.box(p["plank"], (0, y + 0.95, 3.38), (3.2, 1.7, 0.06))     # tavan tahtaları
# kaya yığınları + cevher
I.boulders(G, p, -5.2, -3.0, 9, 2.6, 1.6, 3, m_list=[p['irock'], p['irock_dk']])
I.boulders(G, p, 5.6, -3.5, 12, 3.0, 1.8, 7, m_list=[p['irock'], p['irock_dk'], p['irock_red']])
I.boulders(G, p, 3.2, -9.0, 7, 1.4, 0.7, 9, m_list=[p["ore"], p["irock_dk"]])
I.boulders(G, p, -3.0, -10.0, 5, 1.0, 0.6, 13, m_list=[p['irock_dk']])
G.flush()

an = KK.Anim(root, NAME)
# vagon (ray üstü): gövde + bantlar + cevher + 4 tekerlek
VY0, VA = -3.4, 3.2            # ileri-geri: y = VY0 + VA sin(ph)  -> -6.6 .. -0.2 (ağız)
WR = 0.2; AZ = 0.2 + WR
wg = BK.Geo(root)
BZ = 0.5
wg.box(p["plank"], (0, VY0, BZ + 0.05), (1.0, 1.4, 0.1))
for sx in (-1, 1):
    wg.box(p["plank"], (sx * 0.5, VY0, BZ + 0.38), (0.08, 1.4, 0.66))
    wg.box(p["plank"], (0, VY0 + sx * 0.7, BZ + 0.38), (1.08, 0.08, 0.66))
for zz in (BZ + 0.15, BZ + 0.62):
    wg.box(p["iron"], (0, VY0, zz), (1.12, 1.52, 0.06))
for sx in (-1, 1):
    wg.box(p["iron"], (sx * 0.3, VY0, AZ + 0.06), (0.08, 1.1, 0.12))       # aks yatağı
import random
rnd = random.Random(4)
for i in range(9):
    c = Vector((rnd.uniform(-0.3, 0.3), VY0 + rnd.uniform(-0.5, 0.5), BZ + 0.62 + rnd.uniform(0, 0.12)))
    wg.hull(p["ore"] if i % 2 else p["irock_dk"], [c + Vector((rnd.uniform(-0.2, 0.2), rnd.uniform(-0.2, 0.2), rnd.uniform(-0.12, 0.15))) for _ in range(8)])
body = wg.flush()
cart = an.rigid("cart", (0, VY0, AZ), body)
wheels = []
for i, (sx, sy) in enumerate([(-1, -1), (1, -1), (-1, 1), (1, 1)]):
    c = (sx * RG, VY0 + sy * 0.42, AZ)
    w = K.cyl(root, "wheel%d" % i, c, WR, 0.07, p["iron"], segs=14, axis='X')
    sp = K.box(root, "spoke%d" % i, (c[0] + sx * 0.04, c[1], c[2]), (0.02, WR * 1.7, 0.05), p["iron"])
    fl = K.cyl(root, "flange%d" % i, (c[0] - sx * 0.045, c[1], c[2]), WR + 0.03, 0.02, p["iron"], segs=14, axis='X')
    an.rigid("wh%d" % i, c, [A.merge(root, "wheelm%d" % i, [w, sp, fl])], parent="cart")
    wheels.append("wh%d" % i)
def pose(f, ph, out):
    dy = VA * math.sin(ph)
    out["cart"] = {'loc': (0.0, dy, 0.0)}
    for w in wheels:
        out[w] = {'rot': (-dy / WR, 0.0, 0.0)}
an.pose(pose)
I.wall_lantern(an, root, p, "lamp0", (1.0, -0.72, 4.05), (0, -1, 0), phase=0.4)
KK.hang_lantern(an, root, "lamp1", (0.0, 5.4, 3.0), p, r=0.14, h=0.36, phase=1.7)
an.build()
I.bone_col(an, root, "cart_body", "cart", (0, VY0, BZ + 0.38), (1.12, 1.52, 0.76), p["plank"])   # vagon gövdesi çarpışması
I.finish(root, NAME, an, view=(28, 16), zoom=0.8, check_frames=(0, 120, 240, 360))
import _suna_kit as S
S.extra_shot(NAME, "portal", (5.5, -11.0, 3.2), (0.0, -1.0, 1.8), lens=28)
