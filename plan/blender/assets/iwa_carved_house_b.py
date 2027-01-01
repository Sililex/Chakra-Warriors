"""B-I1 Iwa oyma ev B (iki kat): kayaya oyulmuş iki katlı düz cephe. Zemin katta kemerli içe giren kapı + iki pencere,
kat silmesi; üst katta taş konsollara oturan oyma balkon (kemerli korkuluk), balkon kapısı + iki pencere, en üstte küçük
tavan arası pencereleri. Önde 0,96 m seki + 6 rıhtlı merdiven. Kaynak: refs/iwa/Tsuchikage__guards.png, Iwagakure_no_Sato.png,
cw02 cities2 Iwa fişi ("4'ün üst katı geri çekilir": üst kat cephesi 0,5 m geride).
Hareket: kapı perdesi, fener, balkon korkuluğuna asılı kırmızı bez (kurusun diye) dalgalanır.
Orijin = merdiven dibi önündeki zemin ortası; cephe −Y'ye bakar."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mathutils import Vector, Matrix
import _iwa_kit as I
import _kiri_kit as KK
import _prop_anim as A

NAME = "iwa_carved_house_b"
root, G = I.setup(NAME)
p = I.pal()
W, H, D = 15.0, 13.0, 8.0
FY = 0.7; FY2 = 1.2       # zemin kat / üst kat cephe düzlemi (üst kat geri çekilir)
L = 0.96; U = L + 3.6     # seki kotu, üst kat döşemesi
SY = -2.4
X0, X1 = -5.0, 5.0

# yamaç: iki kat cephe yamaca oyulur, üstte kaya kademeli geriye çekilir, yanlar alçalıp zemine kaynar
PROF = [(FY - 1.8, 0.0), (FY2 - 0.12, U + 5.4), (FY2 + 1.0, U + 5.9), (FY2 + 1.5, U + 7.0), (FY2 + 3.2, U + 7.5),
        (FY2 + 3.8, U + 8.4), (FY2 + 5.8, U + 8.6), (FY2 + 7.4, U + 7.0), (FY2 + 8.0, U + 5.2), (FY2 + 9.8, U + 3.6),
        (FY2 + 12.0, 0.0)]
rock = [I.hillside(root, "hill", p, -10.5, 10.5, FY - 2.7, FY2 + 12.5, PROF, (X0 - 0.7, X1 + 0.7), seed=23)]
cut = I.Cutter()
I.facade(G, p, cut, X0, X1, L, U, FY, cornices=(U - 0.15,))
I.facade(G, p, cut, X0 + 0.6, X1 - 0.6, U - 0.2, U + 5.0, FY2, plinth=False, cornices=(U + 3.3,))
I.entry(G, p, cut, 0.0, FY, L)
for u in (-2.8, 2.8):
    I.window(G, p, cut, u, FY, L + 1.1, w=0.75, h=0.95)
I.entry(G, p, cut, 0.0, FY2, U, w=1.1, h=2.2)
for u in (-2.6, 2.6):
    I.window(G, p, cut, u, FY2, U + 1.0, w=0.75, h=1.0)
for u in (-1.6, 0.0, 1.6):
    I.window(G, p, cut, u, FY2, U + 3.75, w=0.5, h=0.55, sill=False)
I.carve(rock, cut)

# seki + merdiven
G.box(p["carve"], (0, (SY + FY) / 2, (L - 0.06) / 2), (X1 - X0 + 2.0, FY - SY, L - 0.06), col=True)
G.box(p["pave"], (0, (SY + FY) / 2, L - 0.03), (X1 - X0 + 2.0, FY - SY, 0.06), col=True)
n = 6
I.flight(G, root, p, "st", (0, SY - n * I.TREAD, 0.0), (0, 1, 0), n, 2.0)
for sx in (-1, 1):
    I.slope_wall(G, root, p, "stw%d" % (sx > 0), (sx * 1.12, SY - n * I.TREAD, 0.0), (sx * 1.12, SY, L - 0.16))
xa = (X1 - X0 + 2.0) / 2
I.arcade_rail(G, root, p, "rl", (-xa + 0.1, SY + 0.11, L), (-1.25, SY + 0.11, L))
I.arcade_rail(G, root, p, "rr", (1.25, SY + 0.11, L), (xa - 0.1, SY + 0.11, L))
for sx in (-1, 1):
    I.arcade_rail(G, root, p, "rs%d" % (sx > 0), (sx * (xa - 0.11), SY + 0.1, L), (sx * (xa - 0.11), -0.7, L))

# balkon: kayaya gömülü dolu taş döşeme + altında 4 konsol
BY = -1.3; BX = 3.6
G.box(p["carve"], (0, (BY + FY2) / 2, U - 0.2), (2 * BX, FY2 - BY, 0.4), col=True)
G.box(p["pave"], (0, (BY + FY2) / 2, U - 0.02), (2 * BX - 0.1, FY2 - BY - 0.05, 0.04), col=True)
for k in range(4):
    x = -BX + 0.4 + k * (2 * BX - 0.8) / 3
    G.yprism(p["carve_dk"], [(x - 0.2, U - 0.4), (x + 0.2, U - 0.4), (x + 0.2, U - 1.5), (x - 0.2, U - 1.5)], FY - 0.02, FY + 0.01)
    G.xprism(p["carve_dk"], [(FY, U - 1.6), (FY, U - 0.4), (BY + 0.15, U - 0.4), (BY + 0.15, U - 0.65)], x - 0.18, x + 0.18, col=True)
I.arcade_rail(G, root, p, "bf", (-BX + 0.1, BY + 0.11, U), (BX - 0.1, BY + 0.11, U))
for sx in (-1, 1):
    I.arcade_rail(G, root, p, "bs%d" % (sx > 0), (sx * (BX - 0.11), BY + 0.1, U), (sx * (BX - 0.11), FY2 - 0.1, U))
G.flush()

an = KK.Anim(root, NAME)
I.noren(an, root, p, "noren", (0.0, FY + 0.38, L + 2.15), w=1.3, h=0.8)
I.wall_lantern(an, root, p, "lamp", (1.35, FY - 0.02, L + 2.5), (0, -1, 0), phase=0.7)
# balkon korkuluğunun başlığına atılmış bez: üst kenar korkuluk üstünde, dışa sarkar
top = Vector((-1.6, BY - 0.02, U + 1.12))
o = A.cloth(root, "towel", 1.4, 1.0, 10, 8, [p["iwa_red"], p["ochre"]], mat_fn=lambda u, v: 1 if v > 0.85 else 0, origin=(0, 0, 0), thick=0.008)
o.data.transform(Matrix.Translation(top))
an.sheet("towel", o, top + Vector((-0.7, 0, 0)), top + Vector((0.7, 0, 0)), 1.0, cols=3, nseg=3, amp=6.0, k=1, lag=0.5, side=0.25)
an.build()
I.finish(root, NAME, an, view=(25, 12), zoom=0.85)
