# Fūton: Shinkū Renpa v2 (Fūton rehberi kart 019, palet B): başın savruluşuyla farklı düzlemlerde ağız bıçakları.
# bicak: ince kama kesitli hilal (öne dışbükey, uçlar incelir; arkada daha ince ikinci hilal); her mermi Godot'ta kendi
# eğiminde (düzlem bakışa göre). iz: hilal uçlarından geriye iki ince çizgi (ayrı kök, dünyada sabit);
# kesik: temas yüzeyinde eğik çizik. Eksen: +Y ileri (Godot -Z), +Z yukarı. Çıkış godot/data/fx_futon_shinku_renpa.bin
import sys, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/futon/v2")
from f11_20_yardim import *
from v2_kit import basla, disa_aktar

basla(19)
X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
sim = lambda u: abs(2 * u - 1)

# ---------------------------------------------------------------- bicak: yatay hilal (genişlik ~1.5 m), merkez -0.35 m geride
b = []
for k, (r, gen, geri, acik) in enumerate([(0.8, 0.2, 0.0, 1.15), (0.7, 0.08, -0.28, 0.95)]):
    pts = yay(V(0, -r * 0.55 + geri, 0), r, math.pi / 2 - acik, math.pi / 2 + acik, X, Y, n=17)
    b.append(serit(pts, lambda u, gen=gen: gen * (1 - sim(u) ** 1.6 * 0.85), lambda i, u, t, pts=pts, r=r, geri=geri: (pts[i] - V(0, -r * 0.55 + geri, 0)).normalized(),
                   R=lambda u: sim(u) ** 1.3, G=lambda u, v: v, B=0.3 + 0.4 * k, kama=0.18, nk=3))
kur(birles(*b), "bicak")

# ---------------------------------------------------------------- iz: hilal uçlarından geri iki çizgi (boy 1 m, Godot'ta uzar)
iz = []
for s in (-1, 1):
    x0 = s * 0.8 * math.sin(1.15) * 0.9
    pts = [V(x0 * (1 - 0.15 * u), -0.1 - u, 0) for u in [i / 9 for i in range(10)]]
    iz.append(serit(pts, lambda u: 0.05 * (1 - 0.6 * u), lambda i, u, t: Z, G=lambda u, v: 0.3, B=0.5 + s * 0.2, nk=3))
pts = [V(0, -0.45 - 0.8 * u, 0) for u in [i / 7 for i in range(8)]]
iz.append(serit(pts, lambda u: 0.04, lambda i, u, t: Z, G=lambda u, v: 0.2, B=0.1, nk=3))
kur(birles(*iz), "iz")

# ---------------------------------------------------------------- kesik: yüzeyde eğik çizik (X boyunca 1.3 m, yüzey normali -Y)
pts = [V(-0.65 + 1.3 * u, 0, 0.04 * math.sin(u * math.pi)) for u in [i / 12 for i in range(13)]]
k1 = serit(pts, lambda u: 0.09 * (1 - sim(u) ** 2), lambda i, u, t: Z, R=lambda u: sim(u), G=lambda u, v: 0.9, B=0.5, kama=0.0, nk=3)
pts2 = [V(-0.4 + 0.8 * u, 0.02, 0.12 + 0.03 * math.sin(u * math.pi)) for u in [i / 8 for i in range(9)]]
k2 = serit(pts2, lambda u: 0.04 * (1 - sim(u) ** 2), lambda i, u, t: Z, R=lambda u: sim(u), G=lambda u, v: 0.5, B=0.2, nk=3)
kur(birles(k1, k2), "kesik")

disa_aktar("futon_shinku_renpa")
if "--onizle" in sys.argv:
    onizle_f("futon_shinku_renpa", "fB", yerlesim={"kesik": (2.5, 0, 0)},
             acilar=[("ust", (0.8, -0.5, 8), (0.8, -0.5, 0), 5.0), ("on", (0.8, -8, 0.6), (0.8, 0, 0), 4.0), ("capraz", (4, -5, 3), (0.5, -0.5, 0), 5.0)])
