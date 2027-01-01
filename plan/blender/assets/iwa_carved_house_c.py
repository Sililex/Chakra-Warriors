"""B-I1 Iwa oyma ev C (üst üste iki ev, merdivenle): yamaç sekisi. Alt ev zemin sekisinde (0,96 m, 6 rıhtlı merdiven),
üst ev kaya basamağının 4,8 m'lik terasında (kaya tabakası orada 4,6 m geri çekilir). Bağlantı: alt sekiden cephe önünde
+X yönünde 12 rıhtlı kol → 2,4 m sahanlık → kayaya OYULMUŞ yarıkta +Y yönünde 12 rıhtlı ikinci kol → üst teras.
Merdiven yanları eğik taş korkuluk, teraslar kemerli korkuluk. Kaynak: refs/iwa/Iwagakure_no_Sato.png (yamaçta kat kat
oyma yapılar), Tsuchikage__guards.png (oyma kapı, kemerli korkuluk), DUNYA_PLANI §6.2 K1-K2 yamaç evleri (oyma, sekiler).
Hareket: iki kapı perdesi + iki fener. Orijin = alt merdiven dibi önündeki zemin; cephe −Y'ye bakar."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mathutils import Vector
import _iwa_kit as I
import _kiri_kit as KK

NAME = "iwa_carved_house_c"
root, G = I.setup(NAME)
p = I.pal()
W, H, D = 22.0, 12.0, 12.0
XC = 1.5                    # kaya kütlesi merkezi x
L = 0.96; U = L + 24 * 0.16 # 4.80
SY = -2.4
FY = 0.7
SET = 4.6                   # üst kat geri çekilme
FYU = SET + 1.1             # üst ev cephesi
T = I.TREAD

# yamaç: alt ev ön yüze, üst ev geri çekilmiş ikinci basamağa oyulur; arada düz kaya terası (U); yanlar zemine kaynar
PROF = [(FY - 1.7, 0.0), (-0.7, U), (FYU - 1.4, U + 0.01), (FYU - 0.12, U + 5.6), (FYU + 1.2, U + 6.1),
        (FYU + 1.7, U + 7.0), (FYU + 3.5, U + 7.4), (FYU + 5.0, U + 6.0), (FYU + 6.0, U + 3.4), (FYU + 8.0, 0.0)]
rock = [I.hillside(root, "hill", p, -12.0, 15.0, FY - 2.6, FYU + 8.5, PROF, (-7.4, 11.0), seed=37)]
cut = I.Cutter()
# alt ev (x -2.5 merkez)
LX = -2.5
I.facade(G, p, cut, LX - 4.0, LX + 4.0, L, U - 0.6, FY, cornices=(L + 3.1,))
I.entry(G, p, cut, LX, FY, L)
for u in (-2.4, 2.4):
    I.window(G, p, cut, LX + u, FY, L + 1.1, w=0.7, h=0.9)
# üst ev (x 0 merkez)
I.facade(G, p, cut, -4.2, 4.2, U, U + 5.2, FYU, cornices=(U + 3.2,))
I.entry(G, p, cut, 0.0, FYU, U)
for u in (-2.5, 2.5):
    I.window(G, p, cut, u, FYU, U + 1.1, w=0.75, h=0.95)
for u in (-1.4, 1.4):
    I.window(G, p, cut, u, FYU, U + 3.8, w=0.55, h=0.55, sill=False)
# merdiven yarığı (ikinci kol kayaya oyulur) + sahanlık üstü
SX0, SX1 = 7.6, 10.0                   # sahanlık / ikinci kol x aralığı
cut.box(((SX0 + SX1) / 2, 1.2, (2.85 + U + 3.0) / 2), (SX1 - SX0 - 0.1, 8.0, U + 3.0 - 2.85))
# kol 1 + sahanlık önündeki kaya çıkıntısını tıraşla (baş yüksekliği)
cut.box(((3.4 + SX1 + 0.2) / 2, -2.2, (0.96 + U) / 2 + 0.05), (SX1 + 0.2 - 3.4, 4.0, U - 0.96 + 0.1))
I.carve(rock, cut)

# alt seki + zemin merdiveni
SXL0, SXL1 = LX - 5.0, 3.6
G.box(p["carve"], ((SXL0 + SXL1) / 2, (SY + FY) / 2, (L - 0.06) / 2), (SXL1 - SXL0, FY - SY, L - 0.06), col=True)
G.box(p["pave"], ((SXL0 + SXL1) / 2, (SY + FY) / 2, L - 0.03), (SXL1 - SXL0, FY - SY, 0.06), col=True)
n = 6
I.flight(G, root, p, "st0", (LX, SY - n * T, 0.0), (0, 1, 0), n, 2.0)
for sx in (-1, 1):
    I.slope_wall(G, root, p, "st0w%d" % (sx > 0), (LX + sx * 1.12, SY - n * T, 0.0), (LX + sx * 1.12, SY, L - 0.16))
I.arcade_rail(G, root, p, "rl0", (SXL0 + 0.1, SY + 0.11, L), (LX - 1.25, SY + 0.11, L))
I.arcade_rail(G, root, p, "rl1", (LX + 1.25, SY + 0.11, L), (SXL1 - 0.1, SY + 0.11, L))
I.arcade_rail(G, root, p, "rl2", (SXL0 + 0.11, SY + 0.1, L), (SXL0 + 0.11, -0.7, L))
# kol 1: +X, alt sekiden sahanlığa (cephe önünde, dolu gövde)
w1 = 1.6
y1 = SY + w1 / 2
top1, z1 = I.flight(G, root, p, "st1", (SXL1, y1, L), (1, 0, 0), 12, w1, fill_to=0.0)
I.slope_wall(G, root, p, "st1w", (SXL1, SY + 0.11, L), (SXL1 + 12 * T, SY + 0.11, z1 - 0.16))
# sahanlık 2,4 x 2,4 (kol 1 sonu = SX0)
G.box(p["carve"], ((SX0 + SX1) / 2, (SY - 0.0 + 0.0) + 1.2, z1 / 2 - 0.03), (SX1 - SX0, 2.4, z1 - 0.06), col=True)
G.box(p["pave"], ((SX0 + SX1) / 2, SY + 1.2, z1 - 0.03), (SX1 - SX0, 2.4, 0.06), col=True)
I.arcade_rail(G, root, p, "ld0", (SX0 + 0.1, SY + 0.11, z1), (SX1 - 0.1, SY + 0.11, z1))
I.arcade_rail(G, root, p, "ld1", (SX1 - 0.11, SY + 0.1, z1), (SX1 - 0.11, SY + 2.4, z1))
# kol 2: +Y, kayaya oyulmuş yarıkta (yanlar kaya duvarı)
top2, z2 = I.flight(G, root, p, "st2", ((SX0 + SX1) / 2, SY + 2.4, z1), (0, 1, 0), 12, SX1 - SX0 - 0.2, fill_to=z1 - 0.4)
print("STAIR", round(z1, 2), round(z2, 2), tuple(round(c, 2) for c in top2))
# üst teras döşemesi (kaya basamağının üstü) + ön korkuluk
TY0, TY1 = -0.6, FYU
G.box(p["pave"], (0.6, (TY0 + TY1) / 2, U + 0.0), (11.6, TY1 - TY0, 0.08), col=True)
G.box(p["pave"], ((SX0 + SX1) / 2, (SY + 2.4 + 12 * T + TY1) / 2, U), (SX1 - SX0 - 0.1, TY1 - (SY + 2.4 + 12 * T), 0.08), col=True)
I.arcade_rail(G, root, p, "tu", (-5.2, TY0 + 0.15, U), (SX0 - 0.15, TY0 + 0.15, U))
I.arcade_rail(G, root, p, "tus", (-5.2, TY0 + 0.15, U), (-5.2, TY1 - 0.3, U))
G.flush()

an = KK.Anim(root, NAME)
I.noren(an, root, p, "noren0", (LX, FY + 0.38, L + 2.15), w=1.3, h=0.8)
I.noren(an, root, p, "noren1", (0.0, FYU + 0.38, U + 2.15), w=1.3, h=0.8, mats_=[p["cloth_blue"], p["cloth_w"]])
I.wall_lantern(an, root, p, "lamp0", (LX + 1.35, FY - 0.02, L + 2.5), (0, -1, 0), phase=0.7)
I.wall_lantern(an, root, p, "lamp1", (-1.35, FYU - 0.02, U + 2.5), (0, -1, 0), phase=2.1)
an.build()
I.finish(root, NAME, an, view=(28, 18), zoom=0.85)
import _suna_kit as S
S.extra_shot(NAME, "stair", (12.0, -9.0, 13.0), (8.8, 1.5, 3.5), lens=30)
