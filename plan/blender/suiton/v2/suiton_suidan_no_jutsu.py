# Suiton: Suidan no Jutsu v2 (Suiton rehberi kart 038, palet J): kısa boyunlu tek ağız mermisi.
# cekirdek: yumurta biçimli küçük çekirdek (boy 0.55, burun +Y). kuyruk: hızla kopan kısa kuyruk (ayrı kök, çekirdeğin arkası 0,0,0'dan -Y).
# agiz: dudak hizasında öne sivrilen dar damla (kök 0,0,0). yelpaze: temasta yelpaze biçimli dağılma (kök temas noktası, +Y ileri, açı ±50°).
# Çıkış: godot/data/fx_suiton_suidan_no_jutsu.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from s3140_yardim import *

basla(38)

yol = [Vector((0, 0.28 - 0.55 * i / 11, 0)) for i in range(12)]
govde(yol, lambda u, a: (math.cos(a) * 0.17 * math.sin(min(1.0, 0.06 + u) * math.pi) ** 0.55 * (1.0 + 0.25 * (u - 0.5)),
                         math.sin(a) * 0.15 * math.sin(min(1.0, 0.06 + u) * math.pi) ** 0.55 * (1.0 + 0.25 * (u - 0.5))),
      m=12, gfn=lambda u, a: 0.85 if u < 0.16 else 0.0, afn=lambda u: 1.0 - 0.4 * u, rfn=lambda u: 0.05 + 0.2 * u).kur("cekirdek")

ky = Y2()
for k in range(3):
    a0 = k / 3 * math.tau
    pts = [Vector((math.cos(a0) * 0.06 * (i / 7) + 0.04 * math.sin(i * 0.9 + k), -0.75 * i / 7, math.sin(a0) * 0.05 * (i / 7))) for i in range(8)]
    ky.ekle(govde(pts, lambda u, a: (math.cos(a) * (0.1 * (1 - u) + 0.008), math.sin(a) * (0.08 * (1 - u) + 0.008)), m=8, uc_bas=False,
                  gfn=lambda u, a: 0.8 if u > 0.55 else 0.0, afn=lambda u: 1.0 - 0.9 * u, rfn=lambda u: u))
ky.kur("kuyruk")

yol = [Vector((0, 0.3 * i / 7, 0)) for i in range(8)]
govde(yol, lambda u, a: (math.cos(a) * 0.07 * (1 - u ** 1.5) + 0.004, math.sin(a) * 0.06 * (1 - u ** 1.5) + 0.004), m=10,
      gfn=lambda u, a: 0.8 if u > 0.6 else 0.0, afn=lambda u: 1.0 - 0.6 * u, rfn=lambda u: u).kur("agiz")

def f_yel(u, v):
    a = math.radians((v * 2 - 1) * 50)
    dil = 0.5 + 0.5 * math.cos((v * 2 - 1) * 9)
    r = 0.15 + 1.5 * u * (0.75 + 0.25 * dil)
    z = 0.9 * math.sin(u * math.pi * 0.75) * (0.6 + 0.4 * dil) * (1 - 0.5 * abs(v * 2 - 1))
    return (Vector((math.sin(a) * r, math.cos(a) * r, z)), u, 0.85 if u > 0.6 and dil > 0.4 else 0.0, 1.0 - 0.85 * u)
kat(izgara(f_yel, 8, 16, b=0.5), 0.05).kur("yelpaze")

disa_aktar("suiton_suidan_no_jutsu", {"islak": islak_doku(128, 19.7, uzun=1.6)})
if "--onizle" in sys.argv:
    onizle_su("suiton_suidan_no_jutsu", "J", yerlesim={"kuyruk": (0, -0.27, 0), "agiz": (1.2, 0, 0), "yelpaze": (3.2, 0, -0.3)},
              acilar=[("yan", (1.5, -7, 0.8), (1.5, 0, 0.1), 5.0), ("capraz", (-2, -3, 2.5), (1, 0, 0), 5.0)])
