# Suiton: Hahonryū v2 (Suiton rehberi kart 046): avuçtan kopan içi oyuk yatay sarmal (palet J).
# dis: iki kalın şeritli dış sargı (yarıçap 0.75, 3 m, ~1.4 tur; içi boş, kuyruğa incelir; ön kenarı köpüklü)
# ic: üç ince, sık burgulu iç çizgi (yarıçap 0.28); bilek: bileği saran, zıt yükseklikte iki açık yay
# leke: yerde yöne uzamış ıslak iz. Çıkış: godot/data/fx_suiton_hahonryu.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from s41_yardim import *

basla(46)


def sarmal(n_kol, R, on, arka, tur, gen, kal, m, g_on=0.8, inc=0.25, cozul=0.8):
    y = Y()
    for k in range(n_kol):
        a0 = k / n_kol * math.tau
        pts = []
        N = 34
        for i in range(N):
            u = i / (N - 1)
            yy = on + (arka - on) * u
            a = a0 + u * tur * math.tau
            r = R * (1.0 - inc * u)
            pts.append(Vector((math.cos(a) * r, yy, math.sin(a) * r)))

        def gfn(u, s):
            return g_on if (u < 0.12 or (abs(s) > 0.75 and u < 0.5)) else 0.0
        y.ekle(serit(pts, lambda u: gen * min(1.0, u * 12 + 0.3) * (1 - u) ** 0.7 + 0.01, kal=kal, ton=0.5, g_fn=gfn,
                     a_fn=lambda u: 1.0 - cozul * u, yukari=Vector((0, 1, 0)), m=m))
    return y

sarmal(2, 0.75, 0.6, -2.4, 1.4, 0.2, 0.06, 3).kur("dis")
sarmal(3, 0.28, 0.8, -1.6, 3.0, 0.05, 0.02, 2, g_on=0.85, inc=0.1).kur("ic")

# bilek: iki açık yay, biri üstte biri altta, ters yönlerde
b = Y()
for k, (z0, ters) in enumerate([(0.12, 1), (-0.12, -1)]):
    pts = []
    for i in range(16):
        u = i / 15
        a = ters * u * math.radians(290) + k * 2.0
        pts.append(Vector((math.cos(a) * 0.24, math.sin(a) * 0.24 * 0.4 - 0.05, z0 + math.sin(a) * 0.05)))
    b.ekle(serit(pts, lambda u: 0.05 * math.sin(u * math.pi) ** 0.6 + 0.008, kal=0.025, ton=0.5,
                 g_fn=lambda u, s: 0.8 if u > 0.8 else 0.0, a_fn=lambda u: 1.0 - 0.7 * u, yukari=Vector((0, 0, 1)), m=3))
b.kur("bilek")


def leke(u, v):
    a = v * math.tau
    R = 1.0 + 0.12 * noise.noise(Vector((math.cos(a) * 1.6, math.sin(a) * 1.6, 0.9)))
    r = R * max(u, 0.02)
    p = Vector((math.cos(a) * r * 0.55, math.sin(a) * r, 0.02))
    return p, u, (0.7 if u > 0.92 else 0.0), 0.5, 1.0 - 0.8 * u
yuzey(leke, 4, 24, kutup=False).kur("leke")

disa_aktar("suiton_hahonryu")
if "--onizle" in sys.argv:
    onizle_su("suiton_hahonryu", "J", yerlesim={"bilek": (2.2, 0, 0), "leke": (-2.5, -1, -1)},
              acilar=[("capraz", (-5, 4, 3), (0, -0.8, 0), 6.0), ("on", (0.3, 8, 0.4), (0, 0, 0), 3.5)])
