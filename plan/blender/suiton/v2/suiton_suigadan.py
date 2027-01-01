# Suiton: Suigadan v2 (Suiton rehberi kart 039, palet J): hedefin çevresinde altı kuyudan burgulu su dişleri, merkezde açan diş çiçeği.
# kuyu: yerde dönen çentikli kuyu ağzı (yarıçap 0.8, alçak). dis: burgulu, keskin uçlu tek diş (kök 0,0,0, uç +Y 2.6 m; Godot'ta -Z ileri).
# cicek: merkezde dışa açılan 8 dişli çiçek (kök 0,0,0, yarıçap ~1.8). Çıkış: godot/data/fx_suiton_suigadan.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from s3140_yardim import *

basla(39)

# ---------------------------------------------------------------- kuyu: halka, 5 çentik (dişli ağız)
def f_kuyu(u, v):
    a = v * math.tau
    cen = 0.5 + 0.5 * math.cos(a * 5)
    r = 0.35 + 0.5 * u + 0.12 * cen * u
    z = 0.25 * math.sin(u * math.pi) * (0.6 + 0.4 * cen) - 0.05
    return (Vector((math.cos(a) * r, math.sin(a) * r, z)), 0.3, 0.8 if cen > 0.85 and 0.3 < u < 0.7 else 0.0, 1.0 - 0.5 * u)
izgara(f_kuyu, 5, 60, kapali_v=True, b=0.2).kur("kuyu")

# ---------------------------------------------------------------- dis: üç burgulu sırtlı sivri diş
yol = [Vector((0, 2.6 * i / 15, 0)) for i in range(16)]
def k_dis(u, a):
    r = 0.32 * (1 - u) ** 1.1 + 0.01
    r *= 1 + 0.3 * math.cos(a * 3 + u * 7.0)
    return (math.cos(a) * r, math.sin(a) * r)
govde(yol, k_dis, m=15, gfn=lambda u, a: 0.85 if math.cos(a * 3 + u * 7.0) > 0.8 and u > 0.2 else 0.0,
      afn=lambda u: 1.0 - 0.8 * u, rfn=lambda u: u).kur("dis")

# ---------------------------------------------------------------- cicek: 8 dış dişli açan çiçek
c = Y2()
for k in range(8):
    a = k / 8 * math.tau
    o = Vector((math.cos(a), math.sin(a), 0))
    pts = [o * (0.15 + 1.7 * (i / 8)) + Vector((0, 0, 0.9 * math.sin(i / 8 * math.pi * 0.7) + 0.3 * (i / 8))) for i in range(9)]
    c.ekle(govde(pts, lambda u, aa: (math.cos(aa) * (0.2 * (1 - u) + 0.01), math.sin(aa) * (0.13 * (1 - u) + 0.01)), m=8, uc_bas=False,
                 gfn=lambda u, aa: 0.85 if u > 0.6 else 0.0, afn=lambda u: 1.0 - 0.85 * u, rfn=lambda u: u))
yol = [Vector((0, 0, 0.6 * i / 6)) for i in range(7)]
c.ekle(govde(yol, lambda u, a: (math.cos(a) * 0.4 * math.sin((0.15 + 0.85 * u) * math.pi * 0.5 + 0.6) * (1 - 0.5 * u),
                                 math.sin(a) * 0.4 * math.sin((0.15 + 0.85 * u) * math.pi * 0.5 + 0.6) * (1 - 0.5 * u)), m=12,
             gfn=lambda u, a: 0.0, afn=lambda u: 1.0, rfn=lambda u: 0.2))
c.kur("cicek")

disa_aktar("suiton_suigadan", {"islak": islak_doku(128, 23.9)})
if "--onizle" in sys.argv:
    onizle_su("suiton_suigadan", "J", yerlesim={"kuyu": (-3, 0, 0), "dis": (0, 0, 0), "cicek": (3.5, 0, 0)},
              acilar=[("capraz", (0, -8, 4), (0.3, 0, 0.6), 8.0)])
