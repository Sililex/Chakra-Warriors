# Uchihagaeshi v2 (Fūton rehberi kart 011, palet P → yelpazenin kendi modeli oyunda; hava katmanı V tonlarında).
# cukur: gunbai yüzünün önünde içe çökük hava yastığı (dört kesik halka, içbükey çanak; yüzü +Y), Godot'ta halkalar kenardan merkeze yürür.
# yansima: geri dönen mermide karşı doğrultuda açılan yay demeti (yalnız gerçek yansıtma olayında).
# savurus: son savuruşta yere yakın, öne açılan geniş cephe (üç katman) + savrulan çizgiler (yarıçap 1, Godot'ta 6 m * güç).
# Eksen: +Y ileri (Godot -Z), +Z yukarı. Çıkış godot/data/fx_uchihagaeshi.bin
import sys, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/futon/v2")
from f11_20_yardim import *
from v2_kit import basla, disa_aktar

basla(11)
X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
sim = lambda u: abs(2 * u - 1)
O0 = V(0, 0, 0)

# ---------------------------------------------------------------- cukur: dört ayrı halka (ayrı nesne: her biri kendi ölçeğinde yürür)
for h in range(3):
    cs = []
    n_p = 3 + h % 2
    for k in range(n_p):
        a0 = k / n_p * math.tau + h * 0.7
        a1 = a0 + math.tau / n_p * 0.72
        pts = yay(O0, 1.0, a0, a1, X, Z, n=14)
        cs.append(serit(pts, lambda u: 0.13 * (1 - 0.5 * sim(u)), lambda i, u, t, pts=pts: pts[i].normalized() - Y * 0.45,
                        R=sim, G=lambda u, v: 1 - v, B=h / 3 + k * 0.05, kama=0.12, nk=3))
    kur(birles(*cs), "cukur%d" % h)

# ---------------------------------------------------------------- yansima: üç yay, kökten (geri) öne genişleyerek açılır
ys = []
for k in range(3):
    r = 0.45 + 0.35 * k
    pts = yay(V(0, -r * 0.6, 0), r, math.pi / 2 - 1.0, math.pi / 2 + 1.0, X, Y, n=14)
    pts = [p + Y * 0.45 * k for p in pts]
    ys.append(serit(pts, lambda u, k=k: (0.14 - 0.03 * k) * (1 - 0.8 * sim(u) ** 1.5), lambda i, u, t, pts=pts, r=r, k=k: (pts[i] - V(0, -r * 0.6 + 0.45 * k, 0)).normalized(),
                    R=lambda u: sim(u) ** 1.3, G=lambda u, v: v, B=k / 3, kama=0.16, nk=3))
kur(birles(*ys), "yansima")

# ---------------------------------------------------------------- savurus: yere yakın geniş cephe (yarıçap 1, ±70°) + çizgiler
sv = []
for k, (r, gen, z) in enumerate([(1.0, 0.11, 0.12), (0.86, 0.07, 0.2), (0.72, 0.05, 0.08)]):
    pts = yay(V(0, 0, z), r, math.pi / 2 - 1.2, math.pi / 2 + 1.2, X, Y, n=22, yukseklik=lambda u: 0.06 * math.sin(u * math.pi))
    sv.append(serit(pts, lambda u, gen=gen: gen * (1 - 0.75 * sim(u) ** 1.4), lambda i, u, t, pts=pts, z=z: (pts[i] - V(0, 0, pts[i].z)).normalized() * 0.6 + Z * 0.8,
                    R=lambda u: sim(u) ** 1.2, G=lambda u, v: v, B=0.2 + 0.3 * k, kama=0.15, nk=3))
for k in range(7):
    a = math.radians(-55 + 110 * k / 6) + random.uniform(-0.05, 0.05)
    d = V(math.sin(a), math.cos(a), 0)
    zz = random.uniform(0.05, 0.4)
    pts = [d * (0.15 + 0.75 * u) + Z * zz * (1 - 0.5 * u) for u in [i / 9 for i in range(10)]]
    sv.append(serit(pts, lambda u: 0.025 * (1 - 0.5 * u), lambda i, u, t: Z, G=lambda u, v: 0.4, B=k / 7, nk=3))
kur(birles(*sv), "savurus")

disa_aktar("uchihagaeshi")
if "--onizle" in sys.argv:
    onizle_f("uchihagaeshi", "fV", yerlesim={"cukur1": (0, 0.0, 0), "cukur2": (0, 0.0, 0), "yansima": (-3, 0, 0), "savurus": (3.2, -0.6, 0)},
             acilar=[("on", (0, -9, 0.3), (0, 0, 0), 9.0), ("ust", (0, 0, 9), (0, 0.3, 0), 9.0), ("capraz", (5, -6, 4), (0.5, 0, 0), 9.0)])
