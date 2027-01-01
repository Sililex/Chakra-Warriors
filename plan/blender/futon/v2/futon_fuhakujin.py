# Fūton: Fūhakujin v2 (Fūton rehberi kart 025, palet B): kabza kavrayışında görünmez hava kılıcı.
# Kılıç gövdesi oyunda yalnız KIRILMA ile görünür (renk yok); bu mesh onun şekli: kabzadan uca incelen uzun ince kama, ön ağzı
# düz, sırtı hafif kavisli. Darbe anında aynı şeklin yalnız ince ağız çizgisi bir an parlar. Kabza: parmakların arasında dönen
# iki kısa akım. Kesik: yalnız gerçek isabette hedefte tek ince çizgi. Çıkış: godot/data/fx_futon_fuhakujin.bin
import sys, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2")
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/futon/v2")
from v2_kit import basla, disa_aktar, Yap
from f21_30_yardim import *

basla(25)
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
BOY = 2.6

# 1) kılıç: kabzadan (y 0.12) uca (y BOY); genişlik Z boyunca (ön ağız +Z), kalınlık X'te ince kama
pts = [Vector((0.0, 0.12 + (BOY - 0.12) * u, 0.025 * math.sin(u * math.pi))) for u in [i / 23 for i in range(24)]]
serit(pts, lambda u: 0.17 * (1 - u ** 2.2) + 0.012, yan=lambda i, u, t: Z, r=lambda u: u, g=1.0, kama=0.12).kur("kilic")

# 2) ağız çizgisi: kılıcın yalnız ön kenarı (darbede bir an belirir)
pts = [Vector((0.0, 0.14 + (BOY - 0.14) * u, 0.075 * (1 - u ** 2.2) + 0.025 * math.sin(u * math.pi))) for u in [i / 23 for i in range(24)]]
serit(pts, lambda u: 0.035 * (1 - u) ** 0.4 + 0.006, yan=lambda i, u, t: Z, r=lambda u: u, g=1.0, kama=0.05).kur("agiz")

# 3) kabza: yumruğun çevresinde dönen iki kısa kesik akım (sap ekseni Y)
y = Yap()
for k in range(2):
    pts = [Vector((math.cos(a) * 0.09, -0.08 + 0.22 * (i / 15), math.sin(a) * 0.09)) for i, a in enumerate([k * math.pi + 3.8 * j / 15 for j in range(16)])]
    y.ekle(serit(pts, lambda u: 0.035 * math.sin(math.pi * u) + 0.004, yan=lambda i, u, t: Y, r=lambda u: abs(2 * u - 1), g=0.6, kama=0.1))
y.kur("kabza")

# 4) kesik: tek ince, hafif kavisli çizgi (hedefte; XZ düzleminde, Godot'ta bakana dik)
pts = [Vector((-0.75 + 1.5 * u, 0.0, 0.12 * math.sin(u * math.pi))) for u in [i / 17 for i in range(18)]]
serit(pts, lambda u: 0.07 * (1 - abs(2 * u - 1)) ** 0.5 + 0.005, yan=lambda i, u, t: Z, r=lambda u: abs(2 * u - 1) ** 1.5, g=0.9, kama=0.05).kur("kesik")

disa_aktar("futon_fuhakujin")
if "--onizle" in sys.argv:
    onizle_f("futon_fuhakujin", "fB", yerlesim={"agiz": (0.4, 0, 0), "kabza": (-0.4, 0, 0), "kesik": (0, 0, -0.6)},
             acilar=[("yan", (6, 1.3, 0.2), (0, 1.3, 0.2), 3.2)])
