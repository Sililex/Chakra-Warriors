# 097 Senpō: Ranton Kōga (Raiton rehberi, palet V): ellerde doğan kıvrımlı mor ışık hüzmeleri (Raiton çatalı değil, pürüzsüz lazer eğrisi).
# 1) huzme: birim boy düz, sık bölümlü pürüzsüz hüzme (Godot'taki kendi gölgelendiricisi R boyunca sin ile büker) + çevresinde akan
#    üç ince ışık lifi (G düşük); su püskürtüsü yok.
# 2) odak: avuçta beyaz-mor yıldız odak (dört uzun, dört kısa ışın)   3) yildiz: hedefte yanıp sönen küçük yıldızlar (3 adet, ayrık)
# Çıkış: godot/data/fx_senpo_ranton_koga.bin   Eksen: +Y ileri, +Z yukarı.
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2")
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/raiton/v2")
from v2_kit import *
from r91_yardim import *

basla(97)

# ------------------------------------------------ 1) hüzme
h = Y2()
N = 48
yol = [Vector((0, i / (N - 1), 0)) for i in range(N)]
h.ekle(kanal(yol, 0.24, g=1.0, faz=0.0, uc=0.55, kok=0.7))
for k in range(3):
    a0 = k / 3 * math.tau
    pts = [Vector((math.cos(a0 + u * 9.0) * 0.12, u, math.sin(a0 + u * 9.0) * 0.12)) for u in [i / (N - 1) for i in range(N)]]
    h.ekle(kanal(pts, 0.035, g=0.15, faz=k / 3, uc=0.6))
h.kur("huzme", sert=True)

# ------------------------------------------------ 2) avuç odağı: kameraya bakan düzlem değil, üç eksende çapraz ışınlar (her açıdan yıldız)
o = Y2()
for ax in range(3):
    for k in range(4):
        a = k / 4 * math.tau + ax * 0.4
        L = 0.42 if k % 2 == 0 else 0.22
        d = Vector((math.cos(a), math.sin(a), 0)) if ax == 0 else (Vector((math.cos(a), 0, math.sin(a))) if ax == 1 else Vector((0, math.cos(a), math.sin(a))))
        o.ekle(kanal([d * 0.0, d * L * 0.5, d * L], 0.07, g=1.0 if k % 2 == 0 else 0.5, faz=ax / 3, uc=0.05, capraz=False))
o.kur("odak", sert=True)

# ------------------------------------------------ 3) hedef yıldızları: üç küçük dört kollu yıldız, farklı yerlerde
s = Y2()
random.seed(973)
for k in range(3):
    c0 = Vector((random.uniform(-0.35, 0.35), random.uniform(-0.2, 0.2), random.uniform(-0.3, 0.4)))
    r = random.uniform(0.18, 0.32)
    for a in range(4):
        d = Vector((math.cos(a * math.pi / 2 + 0.3 * k), 0, math.sin(a * math.pi / 2 + 0.3 * k)))
        s.ekle(kanal([c0, c0 + d * r * 0.5, c0 + d * r], 0.07, g=1.0, faz=k / 3, uc=0.05, af=lambda u, k=k: 0.4 + 0.3 * k))
s.kur("yildiz", sert=True)

disa_aktar("senpo_ranton_koga")
if "--onizle" in sys.argv:
    V = ["482184", "AC61FF", "F5DFFF"]
    onizle_r("senpo_ranton_koga", {"*": (V, 'e')}, yerlesim={"huzme": (-1.2, -0.5, 0), "odak": (0.5, 0, 0), "yildiz": (1.6, 0, 0)},
             acilar=[("on", (0, -6, 0.5), (0, 0, 0), 3.6), ("capraz", (-3, -4, 3), (0, 0, 0), 3.6)])
