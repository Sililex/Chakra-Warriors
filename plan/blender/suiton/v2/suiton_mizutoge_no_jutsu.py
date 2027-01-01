# Suiton: Mizutoge no Jutsu v2 (Suiton rehberi kart 035, palet J): merkezde bir kalın mızrak ve çevresinde altı diken.
# diken: 4.2 m oluklu basınç mızrağı (5 sırt, kökte geniş yaka, uç keskin; kök 0,0,0). lif: uçta açılan ince su lifleri (diken ucunda;
# kök 0,0,0 = uç noktası). yildiz: tabanın altındaki dar yıldız yarığı (6 kollu, ıslak). Çıkış: godot/data/fx_suiton_mizutoge_no_jutsu.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from s3140_yardim import *

basla(35)
H = 4.2

# ---------------------------------------------------------------- diken: oluklu gövde, hafif burgu, kökte yaka
yol = [Vector((0.04 * math.sin(i * 0.5), 0.0, H * i / 17)) for i in range(18)]
def k_diken(u, a):
    r = 0.5 * (1 - u) ** 1.15 + 0.012
    r *= 1.0 + 0.16 * math.cos(a * 5 + u * 3.0)          # 5 sırt, yukarı doğru hafif burgu
    r += 0.35 * max(0.0, 1 - u / 0.12) ** 2               # kök yakası
    return (math.cos(a) * r, math.sin(a) * r)
dk = govde(yol, k_diken, m=20, uc_bas=False,
           gfn=lambda u, a: 0.85 if (math.cos(a * 5 + u * 3.0) > 0.82 and u > 0.15) or u < 0.05 else 0.0,
           afn=lambda u: 1.0 - 0.85 * u, rfn=lambda u: 0.05 + 0.25 * u)
dk.kur("diken")

# ---------------------------------------------------------------- lif: uçta yukarıda açılan 7 ince lif
lf = Y2()
for k in range(7):
    a = k / 7 * math.tau + random.uniform(-0.2, 0.2)
    o = Vector((math.cos(a), math.sin(a), 0))
    boy = random.uniform(0.7, 1.2)
    pts = [o * (0.6 * boy * (i / 7) ** 1.2) + Vector((0, 0, boy * math.sin(i / 7 * math.pi * 0.6))) for i in range(8)]
    lf.ekle(govde(pts, lambda u, aa: (math.cos(aa) * 0.055 * (1 - u) + 0.006, math.sin(aa) * 0.055 * (1 - u) + 0.006), m=6, uc_bas=False,
                  gfn=lambda u, aa: 0.9 if u > 0.45 else 0.3, afn=lambda u: 0.9 - 0.8 * u, rfn=lambda u: u))
lf.kur("sert_lif")

# ---------------------------------------------------------------- yildiz: 6 kollu dar yarık (yarıçap 2.4, yere yapışık alçak su)
def f_yil(u, v):
    a = v * math.tau
    kol = abs(math.cos(a * 3)) ** 10
    r = 2.4 * u * (0.18 + 0.82 * kol)
    z = 0.06 * math.sin(u * math.pi) + 0.01
    return (Vector((math.cos(a) * r, math.sin(a) * r, z)), u, 0.75 if u > 0.85 and kol > 0.5 else 0.0, 1.0 - 0.8 * u)
izgara(f_yil, 5, 54, kapali_v=True, b=0.3).kur("yildiz")

disa_aktar("suiton_mizutoge_no_jutsu", {"islak": islak_doku(160, 11.3)})
if "--onizle" in sys.argv:
    onizle_su("suiton_mizutoge_no_jutsu", "J", yerlesim={"sert_lif": (0, 0, H), "yildiz": (5, 0, 0)},
              acilar=[("yan", (2.5, -12, 2.5), (2.5, 0, 2.2), 7.0), ("ust", (5, -0.5, 10), (5, 0, 0), 6.0)])
