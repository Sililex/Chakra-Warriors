# Suiton: Gōsuiwan no Jutsu v2 (Suiton rehberi kart 052): ön kola yürüyen su kütlesi ve ağır yumruk. Palet J.
# lif: omuzdan bileğe sarmal yürüyen 4 su damarı (boy 1 m, oyunda omuz→el arasına gerilir; A ile omuzdan bileğe açılır)
# yelpaze: yumrukta sıkışan suyun parmak aralarından yatay yelpaze gibi fışkırması (6 yassı jet, eşit değil)
# tac: gerçek temasta yumruk ekseninde geriye kıvrılan kalın taç (yalnız isabette; ıskada çıkmaz)
# Eksen: +Y ileri (Godot -Z), +Z yukarı. Çıkış: godot/data/fx_suiton_gosuiwan_no_jutsu.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from s51_yardim import *

basla(52)

# ---------------------------------------------------------------- 1) lif: 4 sarmal damar, kökte kalın (pazı), bilekte ince; arada kısa düğümler
L = []
for k in range(4):
    a0 = k / 4 * math.tau + random.uniform(-0.3, 0.3)
    don = random.uniform(1.3, 1.9) * math.pi * (1 if k % 2 == 0 else 0.8)
    pts = []
    for i in range(16):
        u = i / 15
        th = a0 + don * u
        r = (0.085 - 0.03 * u) * (1.0 + 0.12 * math.sin(u * 9 + k))
        pts.append(Vector((math.cos(th) * r, u * 1.0, math.sin(th) * r)))
    kal = random.uniform(0.017, 0.024)
    t = tup(pts, lambda u, kal=kal: (kal * (1.0 + 0.6 * max(0.0, math.sin(u * 7.0 + 1.0)) ** 4) * (1 - 0.35 * u) + 0.003, kal * (1 - 0.35 * u) + 0.003),
            m=5, bas=0.55, evre=k * 0.25)
    kanal(t, G=lambda p, r, uv, k=k: 0.7 if math.sin(r * 21 + k * 1.7) > 0.93 else 0.05, B=k * 0.25, A=lambda p, r, uv: 1.0 - r)
    L.append(t)
kur(birlestir(*L), "lif")

# ---------------------------------------------------------------- 2) yelpaze: 6 yassı jet, ±40° yatay yayılım, farklı boy; uçlar köpüklü ve kesik
Y = []
acilar = [-40, -24, -9, 6, 21, 37]
for k, ad in enumerate(acilar):
    a = math.radians(ad + random.uniform(-4, 4))
    boy = random.uniform(1.0, 1.65)
    yon = Vector((math.sin(a), math.cos(a), random.uniform(-0.06, 0.12))).normalized()
    p0 = Vector(((k - 2.5) * 0.022, 0.05, random.uniform(-0.02, 0.02)))
    pts = [p0 + yon * boy * (i / 9) + Vector((0, 0, -0.18 * (i / 9) ** 2)) for i in range(10)]
    w = random.uniform(0.05, 0.075)
    t = tup(pts, lambda u, w=w: (w * (0.35 + 1.6 * u) * (1 - u) ** 0.7 + 0.004, w * 0.45 * (1 - u) ** 0.5 + 0.003), m=6, bas=1.0, evre=k / 6)
    kanal(t, G=lambda p, r, uv: 0.9 if r > 0.72 else (0.62 if (r > 0.4 and abs(math.cos(uv[1] * math.tau)) > 0.85) else 0.08),
          B=k / 6, A=lambda p, r, uv: 1.0 - 0.95 * r)
    Y.append(t)
kur(birlestir(*Y), "yelpaze")

# ---------------------------------------------------------------- 3) tac: yumruk ekseninde 9 kalın yaprak, dışa açılıp geriye kıvrılır + kök halkası
T = []
for k in range(9):
    a = k / 9 * math.tau + random.uniform(-0.15, 0.15)
    rad = Vector((math.cos(a), 0, math.sin(a)))
    boy = random.uniform(0.45, 0.7)
    pts = []
    for i in range(9):
        u = i / 8
        pts.append(rad * (0.16 + boy * u) + Vector((0, 0.12 * u - 0.5 * boy * u ** 2.2, 0)))
    t = tup(pts, lambda u: (0.07 * (1 - u) ** 0.8 + 0.005, 0.07 * (1 - u) ** 0.8 + 0.005), m=5, bas=0.45, evre=k / 9, dondur=0.0)
    kanal(t, G=lambda p, r, uv: 0.9 if r > 0.7 else 0.1, B=k / 9, A=lambda p, r, uv: 1.0 - 0.9 * r)
    T.append(t)
cem = [Vector((math.cos(i / 20 * math.tau) * 0.17, 0.0, math.sin(i / 20 * math.tau) * 0.17)) for i in range(21)]
h = tup(cem, lambda u: (0.06, 0.06), m=6, bas=0.6, kapa_bas=False)
kanal(h, G=0.1, B=0.5, A=0.95)
T.append(h)
kur(birlestir(*T), "tac")

print("UCGEN (bölmeden önce)", ucgen_say())
disa_aktar("suiton_gosuiwan_no_jutsu")
if "--onizle" in sys.argv:
    onizle_su("suiton_gosuiwan_no_jutsu", "J", yerlesim={"lif": (-1.5, 0, 0), "yelpaze": (0, 0, 0), "tac": (2.2, 0, 0)},
              acilar=[("ust", (0.3, 0.6, 6), (0.3, 0.6, 0), 4.5), ("capraz", (-3.0, -2.5, 2.2), (0.3, 0.4, 0), 4.5),
                      ("on", (0.3, 5, 0.6), (0.3, 0, 0), 4.5)])
