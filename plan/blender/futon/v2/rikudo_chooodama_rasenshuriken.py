# Fūton rehberi 069 · Rikudō: Chōōdama Rasenshuriken — dev ana disk ve bağımsız küçük diskler (palet R + Rikudō altını #F8DA87).
# Disk XY düzleminde (Z normal), +Y uçuş yönü; birim: ana disk yarıçapı 2.6 (oyunda s = 2.4 ile).
#   disk     : dört geniş kanat, her kanat dört paralel lif (aralarında koyu boşluk); önder lif parlak ve uzun, arkadakiler kısalır
#   cekirdek : altın-beyaz bantlı göbek (r 0.5)
#   akim     : el üstünde toplanan üç eğik altın yörünge (birim yarıçap, 300° kırık yay)
#   uydu     : küçük bağımsız disk (birim yarıçap) — üç kanat, ana diskten farklı biçim; uçuşta yörüngesi uçuş yönüne yatık
#   kabuk    : çarpmada iç içe açılan boylam yayları kafesi (birim yarıçap; seyrek)
#   halka    : açılan eğik basınç halkası (birim yarıçap, kalın ön yay + iki ince kırık iz)
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/futon/v2")
from f61_70_yardim import *
from v2_kit import basla, disa_aktar

ID = "rikudo_chooodama_rasenshuriken"
basla(69)


def kol(t0, r0, r1, sup, n=24, z=0.0):
    return [V(math.cos(t0 + sup * (i / (n - 1))) * (r0 + (r1 - r0) * (i / (n - 1)) ** 0.8),
              math.sin(t0 + sup * (i / (n - 1))) * (r0 + (r1 - r0) * (i / (n - 1)) ** 0.8), z) for i in range(n)]


ds = []
for b in range(4):
    t0 = b * math.pi / 2
    for j in range(4):
        r1 = 2.6 - 0.32 * j
        ds.append(serit(kol(t0 - 0.13 * j, 0.55 + 0.04 * j, r1, 1.15 - 0.1 * j), lambda u: (0.26 if j == 0 else 0.14) * math.sin(math.pi * min(1, 0.12 + u * 0.88)) + 0.02,
                        yukari=V(0, 0, 1), kama=0.3, G=1.0 if j == 0 else 0.45, B=b / 4 + j * 0.05, uvx=1.0))
kur(birles(*ds), "disk")

ck = kure_kutle(0.5, m=20, n=12, ton=lambda la, lo: 0.66 + 0.25 * math.sin(lo * 2 + la * 3), r_fn=lambda la, lo: 0.05, puruz=0.04)
kur(ck, "cekirdek")

ak = []
for k, (rx, ry) in enumerate([(55, 0), (55, 120), (55, 240)]):
    s = serit(yay(1.0, k, k + math.radians(300), 36), lambda u: 0.07 * math.sin(math.pi * u) + 0.015, yukari=V(0, 0, 1), kama=0.3, G=0.9,
              B=k / 3, uvx=0.5)
    ak.append(donustur(s, don=(rx, 0, ry)))
kur(birles(*ak), "akim")

uy = []
for b in range(3):
    t0 = b * math.tau / 3
    uy.append(serit(kol(t0, 0.22, 1.0, 1.6, 20), lambda u: 0.18 * math.sin(math.pi * min(1, 0.15 + u * 0.85)) + 0.015, yukari=V(0, 0, 1),
                    kama=0.3, G=1.0, B=b / 3, uvx=0.5))
uy.append(serit(yay(0.3, 0, math.radians(320), 20), lambda u: 0.07, yukari=V(0, 0, 1), kama=0.4, G=0.8, B=0.5, uvx=0.25))
kur(birles(*uy), "uydu")

kb = []
for k in range(10):
    a = k * math.tau / 10
    yol = [V(math.cos(la) * math.cos(a), math.cos(la) * math.sin(a), math.sin(la)) for la in
           [-math.pi / 2 * 0.85 + math.pi * 0.85 * i / 23 for i in range(24)]]
    kb.append(serit(yol, lambda u: 0.04 * math.sin(math.pi * u) + 0.008, yukari=None, kama=0.3, G=0.85, B=k / 10, uvx=0.3))
kur(birles(*kb), "kabuk", sert=True)

hl = [serit(yay(1.0, 0, math.tau * 0.97, 60), lambda u: 0.09, yukari=V(0, 0, 1), kama=0.45, G=1.0, B=0.2, uvx=0.4)]
for j, (r, a0, a1) in enumerate([(0.9, 0.4, 2.8), (0.9, 3.4, 5.9), (0.8, 1.0, 3.2), (0.8, 4.0, 6.0)]):
    hl.append(serit(yay(r, a0, a1, 24), lambda u: 0.03, yukari=V(0, 0, 1), kama=0.3, G=0.5, B=0.5 + j * 0.1, uvx=0.3))
kur(birles(*hl), "halka", sert=True)

disa_aktar(ID)
if "--onizle" in sys.argv:
    AL = ["8F7232", "F8DA87", "FFF8E2"]
    onizle(ID, {"disk": ("akim", AL), "cekirdek": ("ton", ["FFF8E2", "F8DA87", "8F7232"]), "akim": ("akim", AL), "uydu": ("akim", AL),
                "kabuk": ("akim", ["658993", "E0FCFF", "FFFFFF"]), "halka": ("akim", AL)},
           yerlesim={"akim": (7, 0, 0), "uydu": (7, -4, 0), "kabuk": (-7, 0, 0), "halka": (-7, -4, 0)},
           acilar=[("ust", (0, -1, 20), (0, -1, 0), 20.0), ("capraz", (6, -10, 7), (0, -1, 0), 14.0)])
