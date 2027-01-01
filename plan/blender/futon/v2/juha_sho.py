# Jūha Shō v2 (Fūton rehberi kart 028, palet V): avuçla yön verilen yakın hortum.
# Avuç sarmalı: avucun önünde düz, dışa açılan 1.5 turluk spiral (avucun çizdiği yol). Hortum: kısa dik eksen; iç iki sargı dar ve
# hızlı, dış üç sargı geniş ve yavaş (Godot'ta ayrı hızlar), ortada geniş görüş boşluğu; tabanda kapanan halka, tepeden yana kopan
# uçlar. Yarık: yol boyunca yerde kalan üç tırmık izi. Dönüş yönü hepsinde aynı (+Z çevresinde saat yönü tersi).
# Çıkış: godot/data/fx_juha_sho.bin
import sys, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2")
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/futon/v2")
from v2_kit import basla, disa_aktar, Yap
from f21_30_yardim import *

basla(28)
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))

# 1) avuç sarmalı: XZ düzleminde (öne bakan yüz), merkezden dışa (R = u), 1.5 tur, yönü +Y çevresinde tersine (Godot'ta aynı yön)
y = Yap()
for k in range(2):
    pts = []
    for i in range(30):
        u = i / 29
        a = k * math.pi + u * 1.5 * math.tau
        r = 0.08 + 0.55 * u
        pts.append(Vector((math.cos(a) * r, 0.25 * u, math.sin(a) * r)))
    y.ekle(serit(pts, lambda u: 0.13 * (1 - u) ** 0.5 + 0.015, yan=lambda i, u, t: Vector((pts[i].x, 0, pts[i].z)).normalized(), r=lambda u: u, g=0.8, kama=0.15))
y.kur("acil")


def sargi(n_kol, r0, r1, H, tur, gen, g, ad):
    y = Yap()
    for k in range(n_kol):
        pts = []
        for i in range(32):
            u = i / 31
            a = k * math.tau / n_kol + u * tur * math.tau
            r = r0 + (r1 - r0) * u ** 1.3
            pts.append(Vector((math.cos(a) * r, math.sin(a) * r, H * u)))
        y.ekle(serit(pts, lambda u: gen * (0.5 + 0.5 * math.sin(math.pi * min(1, u * 1.3)) ** 0.5) * (1 - u ** 3) + 0.01,
                     yan=lambda i, u, t: Z, r=lambda u: u ** 1.5, g=g, kama=0.2, uv_boy=2.0))
    y.kur(ad)


sargi(2, 0.25, 0.75, 2.6, 1.6, 0.16, 0.9, "hortum_ic")
sargi(3, 0.55, 1.45, 3.1, 1.1, 0.24, 0.4, "hortum_dis")

# 2) tabana kapanan halka + tepeden yana kopan uçlar (aynı yönde)
y = Yap()
pts = yay((0, 0, 0.12), 0.7, 0, math.radians(300), 28, "z")
y.ekle(serit(pts, lambda u: 0.22 * math.sin(math.pi * u) ** 0.5 + 0.02, yan=lambda i, u, t: Z, r=lambda u: abs(2 * u - 1), g=0.6, kama=0.2))
for k in range(3):
    a0 = k * math.tau / 3
    pts = [Vector((math.cos(a0 + u * 0.9) * (1.45 + 1.3 * u), math.sin(a0 + u * 0.9) * (1.45 + 1.3 * u), 3.0 - 0.9 * u * u)) for u in [i / 13 for i in range(14)]]
    y.ekle(serit(pts, lambda u: 0.15 * (1 - u) ** 0.5 + 0.01, yan=lambda i, u, t: Z, r=lambda u: u, g=0.5, kama=0.15))
y.kur("taban")

# 3) yerde kalan üç tırmık izi (yol boyunca, +Y ileri, 0..22 m; yerde yatar)
y = Yap()
for k in range(3):
    x0 = (k - 1) * 0.7
    pts = [Vector((x0 + 0.25 * math.sin(u * 9 + k), 22.0 * u, 0.0)) for u in [i / 29 for i in range(30)]]
    y.ekle(serit(pts, lambda u: 0.2 * math.sin(math.pi * u) ** 0.4 + 0.02, yan=lambda i, u, t: t.cross(Z), r=lambda u: abs(2 * u - 1), g=0.05, kama=-0.1, uv_boy=4.0))
y.kur("yarik")

disa_aktar("juha_sho")
if "--onizle" in sys.argv:
    onizle_f("juha_sho", "fV", yerlesim={"acil": (-3, 0, 1.2), "yarik": (4, -6, 0)},
             acilar=[("yan", (0, -12, 1.6), (0, 0, 1.6), 7.0), ("capraz", (8, -8, 7), (0, 0, 1.2), 9.0), ("ust", (0, 0, 14), (0, 0.01, 0), 9.0)])
