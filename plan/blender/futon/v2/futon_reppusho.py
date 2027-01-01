# Fūton: Reppūshō v2 (Fūton rehberi kart 014, palet H): iki avuç arasından kopan dar basınç halkası.
# halka: öne eğik (mercek) kalın ön yay + arkada kesik ince halka; iz: ayrı kökte dört uzun çizgi (dünyada kalır);
# cirp: alkış düzleminde birbirine kapanan iki basınç yayı; acil: temasta genişleyip çeperden dağılan altı yay.
# Eksen: +Y ileri (Godot -Z), +Z yukarı. Çıkış godot/data/fx_futon_reppusho.bin
import sys, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/futon/v2")
from f11_20_yardim import *
from v2_kit import basla, disa_aktar

basla(14)
X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
sim = lambda u: abs(2 * u - 1)          # iki uçta incelen yay

# ---------------------------------------------------------------- halka (çap ~1.5 m; Godot'ta mermi yarıçapı 0.87)
parca = []
for k in range(3):                       # kalın ön yay: üç kesik parça, aralarda boşluk
    a0 = k / 3 * math.tau + 0.25
    a1 = a0 + math.tau / 3 - 0.5
    pts = yay(V(0, 0, 0), 0.72, a0, a1, X, Z, n=13)
    parca.append(serit(pts, lambda u: 0.2 * (1 - 0.35 * sim(u)), lambda i, u, t: (pts[i] - V(0, 0, 0)).normalized() + Y * 0.55,
                       R=sim, G=lambda u, v: v, B=0.2 + k * 0.3, kama=0.12, nk=3))
for k in range(4):                       # arkada ince kesik halka (biraz küçük)
    a0 = k / 4 * math.tau + 0.9
    a1 = a0 + math.tau / 4 - 0.7
    pts = [p - Y * 0.32 for p in yay(V(0, 0, 0), 0.58, a0, a1, X, Z, n=14)]
    parca.append(serit(pts, lambda u: 0.07, lambda i, u, t: (pts[i] + Y * 0.32).normalized() + Y * 0.3,
                       R=sim, G=lambda u, v: 0.3 * v, B=0.6 + k * 0.1, nk=3))
kur(birles(*parca), "halka")

# ---------------------------------------------------------------- iz: halkanın arkasından dört çizgi (uzunluk 1 m, Godot'ta uzar)
iz = []
for k in range(4):
    a = k / 4 * math.tau + 0.4 + random.uniform(-0.2, 0.2)
    r = 0.5 + random.uniform(-0.08, 0.08)
    pts = [V(math.cos(a) * r * (1 - 0.25 * u), -u, math.sin(a) * r * (1 - 0.25 * u)) for u in [i / 9 for i in range(10)]]
    iz.append(serit(pts, lambda u: 0.06 * (1 - 0.5 * u), lambda i, u, t, a=a: V(-math.sin(a), 0, math.cos(a)),
                    G=lambda u, v: 0.2, B=k * 0.25, nk=3))
kur(birles(*iz), "iz")

# ---------------------------------------------------------------- cirp: alkış yayı (x=+0.25'te, içe bakar; Godot'ta aynalanır)
pts = yay(V(0.0, 0, 0), 0.3, -1.1, 1.1, Y, Z, n=14)
pts = [p + X * 0.18 - Y * 0.15 for p in pts]
c1 = serit(pts, lambda u: 0.09 * (1 - 0.5 * sim(u)), lambda i, u, t: X, R=sim, G=lambda u, v: 1 - v, B=0.4, kama=0.15, nk=4)
kur(c1, "cirp")

# ---------------------------------------------------------------- acil: altı yay (yarıçap 1), dışa doğru açılan mercek
ac = []
for k in range(6):
    a0 = k / 6 * math.tau + random.uniform(-0.1, 0.1)
    a1 = a0 + math.tau / 6 * random.uniform(0.55, 0.75)
    pts = yay(V(0, 0, 0), 1.0, a0, a1, X, Z, n=9)
    ac.append(serit(pts, lambda u: 0.22 * (1 - 0.4 * sim(u)), lambda i, u, t, pts=pts: pts[i].normalized() + Y * 0.8,
                    R=sim, G=lambda u, v: v, B=k / 6, kama=0.1, nk=3))
kur(birles(*ac), "acil")

disa_aktar("futon_reppusho")
if "--onizle" in sys.argv:
    onizle_f("futon_reppusho", "fH", yerlesim={"iz": (0, 0, 0), "cirp": (-2.2, 0, 0), "acil": (3.0, 0, 0)},
             acilar=[("on", (0, -10, 0.0), (0, 0, 0), 7.0), ("yan", (-10, 0.5, 1.0), (0, -0.5, 0), 5.0), ("capraz", (6, -7, 4), (0.5, 0, 0), 7.5)])
