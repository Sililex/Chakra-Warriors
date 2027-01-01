"""B-I1 Iwa oyma ev A (tek kat): tabakalı kaya kütlesine oyulmuş düz cephe, kemerli içe giren ahşap kapı + kapıyı saran
taş kemer, iki yanda çerçevesiz küçük koyu pencere, üstte iki tavan arası penceresi; önünde 0,96 m yüksek döşeli seki
(6 rıhtlı merdivenle zemine iner), sekinin kenarında kaynaktaki kemerli açıklıklı taş korkuluk.
Kaynak: refs/iwa/Tsuchikage__guards.png (kayaya oyulmuş kemerli koyu kapı, kemerli korkuluk), Iwagakure_no_Sato.png (küçük
koyu dikdörtgen pencereler, kahverengi-gri kaya), cw02 cities2 Iwa fişi (kırmızı yatay katman, içe giren ahşap kapı).
Hareket: kapı perdesi (noren) dalgalanır, kapı yanındaki dirsekte fener salınır.
Orijin = merdiven dibi önündeki zemin ortası; cephe −Y'ye bakar."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mathutils import Vector
import _iwa_kit as I
import _kiri_kit as KK

NAME = "iwa_carved_house_a"
root, G = I.setup(NAME)
p = I.pal()
W, H, D = 14.0, 9.0, 8.0
FY = 0.7                  # oyulmuş cephe düzlemi
L = 0.96                  # seki kotu (6 x 0,16)
SY = -2.4                 # seki ön kenarı
X0, X1 = -4.6, 4.6        # cephe genişliği

# yamaç: cephe yamacın içine oyulur, üstte kaya eğimli / kademeli geriye çekilir, yanlar alçalıp zemine kaynar
PROF = [(FY - 1.7, 0.0), (FY - 0.15, L + 5.75), (FY + 1.0, L + 6.2), (FY + 1.5, L + 7.3), (FY + 3.0, L + 7.9),
        (FY + 3.6, L + 9.2), (FY + 5.5, L + 9.7), (FY + 7.2, L + 8.6), (FY + 7.8, L + 6.8), (FY + 9.5, L + 5.6),
        (FY + 10.2, L + 3.2), (FY + 12.0, 0.0)]
rock = [I.hillside(root, "hill", p, -10.0, 10.0, FY - 2.6, FY + 12.5, PROF, (X0 - 0.7, X1 + 0.7), seed=11)]
cut = I.Cutter()
I.facade(G, p, cut, X0, X1, L, L + 5.4, FY, cornices=(L + 3.25,))
I.entry(G, p, cut, 0.0, FY, L)
for u in (-2.6, 2.6):
    I.window(G, p, cut, u, FY, L + 1.1, w=0.75, h=0.95)
for u in (-1.5, 1.5):
    I.window(G, p, cut, u, FY, L + 3.9, w=0.6, h=0.6)
# cephe kemeri (kapı + iki pencereyi saran büyük yarım yuvarlak silme)
I.arch_mold(G, p["carve_dk"], 0.0, FY - 0.05, L + 0.4, 7.4, 4.95, r=0.16)
I.carve(rock, cut)

# seki: kaya tabanından çıkan dolu taş platform + döşeme
G.box(p["carve"], (0, (SY + FY) / 2, (L - 0.06) / 2), (X1 - X0 + 2.0, FY - SY, L - 0.06), col=True)
G.box(p["pave"], (0, (SY + FY) / 2, L - 0.03), (X1 - X0 + 2.0, FY - SY, 0.06), col=True)
# merdiven: zeminden sekiye (+Y), 6 rıht
n = 6
I.flight(G, root, p, "st", (0, SY - n * I.TREAD, 0.0), (0, 1, 0), n, 2.0)
for sx in (-1, 1):
    I.slope_wall(G, root, p, "stw%d" % (sx > 0), (sx * 1.12, SY - n * I.TREAD, 0.0), (sx * 1.12, SY, L - 0.16))
# seki korkulukları (merdiven varışında açıklık)
xa = (X1 - X0 + 2.0) / 2
I.arcade_rail(G, root, p, "rl", (-xa + 0.1, SY + 0.11, L), (-1.25, SY + 0.11, L))
I.arcade_rail(G, root, p, "rr", (1.25, SY + 0.11, L), (xa - 0.1, SY + 0.11, L))
for sx in (-1, 1):
    I.arcade_rail(G, root, p, "rs%d" % (sx > 0), (sx * (xa - 0.11), SY + 0.1, L), (sx * (xa - 0.11), -0.7, L))
G.flush()

an = KK.Anim(root, NAME)
I.noren(an, root, p, "noren", (0.0, FY + 0.38, L + 2.15), w=1.3, h=0.8)
I.wall_lantern(an, root, p, "lamp", (1.35, FY - 0.02, L + 2.5), (0, -1, 0), phase=0.7)
an.build()
I.finish(root, NAME, an, view=(25, 12), zoom=0.85)
