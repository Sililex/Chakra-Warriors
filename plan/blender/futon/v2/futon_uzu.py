# Fūton rehberi 067 · Fūton: Uzukaze — hedef altında küçük çekim gözü (palet V). Kök yerde, +Z yukarı.
#   taban : ayak hizasında merkeze kıvrılan altı yassı sarmal kol (r 2.4 -> 0.2)
#   goz   : taban ortasında koyulaşan yassı göz (r 0.7, koyu V tonları)
#   sarmal: hedefin çevresinde kısa sıkı spiral: üç şerit, r 0.9 -> 0.55, 3.2 m, 1.8 tur (geniş yürüyen tayfun değil)
#   yassi : iniş anında yassılaşan sarmalın yerdeki kesik halkası (birim yarıçap)
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/futon/v2")
from f61_70_yardim import *
from v2_kit import basla, disa_aktar

ID = "futon_uzu"
basla(67)

tb = []
for k in range(6):
    a0 = k * math.tau / 6
    yol = []
    for i in range(18):
        u = i / 17
        r = 2.4 * (1 - u) ** 1.1 + 0.2
        a = a0 + 2.2 * u
        yol.append(V(math.cos(a) * r, math.sin(a) * r, 0.04 + 0.04 * u))
    tb.append(serit(yol, lambda u: 0.3 * (1 - u) + 0.05, yukari=V(0, 0, 1), kama=0.25, G=0.8, B=k / 6, uvx=0.9))
kur(birles(*tb), "taban")

gz = kure_kutle(0.7, m=20, n=8, ton=lambda la, lo: 0.3 + 0.18 * math.sin(lo * 2 - la * 6), r_fn=lambda la, lo: 0.05, basik=0.08)
kur(gz, "goz")

sr = []
for k in range(3):
    yol = sarmal(0.9, 0.55, 0.05, 3.2, k * math.tau / 3, 1.8, 40, eks="z")
    sr.append(serit(yol, lambda u: 0.32 * (1 - 0.5 * u) + 0.04, yukari=None, kama=0.3, G=0.9, B=k / 3, uvx=1.0))
kur(birles(*sr), "sarmal")

ys = []
for k in range(10):
    a0 = k * math.tau / 10
    ys.append(serit(yay(1.0, a0, a0 + math.radians(26), 8, z=0.05), lambda u: 0.12, yukari=V(0, 0, 1), kama=0.4, G=0.9, B=k / 10, uvx=0.4))
kur(birles(*ys), "yassi")

disa_aktar(ID)
if "--onizle" in sys.argv:
    VP = ["4D727F", "94C3C4", "DBF4F1"]
    onizle(ID, {"taban": ("akim", VP), "goz": ("ton", ["94C3C4", "4D727F", "2B3F47"]), "sarmal": ("akim", VP), "yassi": ("akim", VP)},
           yerlesim={"yassi": (5, 0, 0)},
           acilar=[("yan", (7, -9, 2.5), (1.5, 0, 1.2), 8.0), ("ust", (1.5, 0, 12), (1.5, 0, 0), 9.0)])
