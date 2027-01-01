# 098 Senpō: Inton Raiha (Raiton rehberi, palet V koyu): iki parmaktan çıkan karanlık mor fırtına.
# 1) gerilim: iki parmak ucu arasında kısa koyu mor gerilim yayı (8 cm)
# 2) yelpaze: kökten öne ±30° içinde 7 ana dal (18 m), aralarında boşluk; ana dallarda yan çatallar, uçlar soluk ince lif
#    (360° Nagashi gibi çevreye yayılmaz; sınır = gerçek 35° / 18 m alan)
# 3) sarma: isabet alan eklemi saran kısa mor kıvrımlar   4) kesekler
# Çıkış: godot/data/fx_senpo_inton_raiha.bin   Eksen: +Y ileri, +Z yukarı.
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2")
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/raiton/v2")
from v2_kit import *
from r91_yardim import *

basla(98)

# ------------------------------------------------ 1) gerilim yayı (X boyunca, -0.04 → +0.04), hafif yukarı kavisli
g = Y2()
for k in range(2):
    pts = kirik(Vector((-0.045, 0, 0)), Vector((0.045, 0, 0)), 6, 0.012)
    pts = [p + Vector((0, 0, 0.02 * math.sin(i / 5 * math.pi))) for i, p in enumerate(pts)]
    g.ekle(kanal(pts, 0.012 if k == 0 else 0.006, g=1.0 if k == 0 else 0.3, faz=k * 0.5, uc=1.0))
g.kur("gerilim", sert=True)

# ------------------------------------------------ 2) yelpaze
random.seed(981)
y = Y2()
ACILAR = [-28, -19, -9, 0, 9, 18, 27]
for k, a in enumerate(ACILAR):
    a = math.radians(a + random.uniform(-2.5, 2.5))
    L = random.uniform(15.5, 18.0)
    uc = Vector((math.sin(a) * L, math.cos(a) * L, random.uniform(-0.6, 0.6)))
    ana = kirik(Vector((0, 0.15, 0)), uc, 22, 0.55)
    ana[0] = Vector((0, 0, 0))
    faz = random.random()
    y.ekle(kanal(ana, 0.3, g=1.0, faz=faz, uc=0.15, af=lambda u: 1.0 - 0.5 * u))
    y.ekle(dallar(ana, 4, 3.2, 0.22, 0.12, g=0.45, u0=0.2, u1=0.85, n=6, af=lambda u: 0.7))
    y.ekle(dallar(ana, 5, 1.4, 0.3, 0.045, g=0.0, u0=0.1, u1=0.95, n=5, af=lambda u: 0.5))
y.kur("yelpaze", sert=True)

# ------------------------------------------------ 3) eklem sarması: dikey eksen çevresinde iki kırık sarmal kıvrım (yarıçap ~0.25)
s = Y2()
for k in range(2):
    pts = []
    for i in range(18):
        u = i / 17
        a = k * math.pi + u * math.tau * 1.25
        r = 0.25 + random.uniform(-0.03, 0.03)
        pts.append(Vector((math.cos(a) * r, math.sin(a) * r, (u - 0.5) * 0.5 + random.uniform(-0.03, 0.03))))
    s.ekle(kanal(pts, 0.045, g=0.8, faz=k * 0.5, uc=0.3))
s.kur("sarma", sert=True)

for k in range(3):
    kesek("kesek%d" % k, [0.2, 0.15, 0.11][k], 980 + k)

disa_aktar("senpo_inton_raiha")
if "--onizle" in sys.argv:
    V = ["2A1150", "8A4AE0", "F5DFFF"]
    T = ["49362F", "90664B", "D0A274"]
    onizle_r("senpo_inton_raiha", {"*": (V, 'e'), "kesek0": (T, 'k'), "kesek1": (T, 'k'), "kesek2": (T, 'k')},
             yerlesim={"gerilim": (-6, 2, 0), "sarma": (-6, 6, 0), "kesek0": (8, 2, 0), "kesek1": (8, 3, 0), "kesek2": (8, 4, 0)},
             acilar=[("ust", (0, 9, 20), (0, 9, 0), 22.0), ("arkadan", (0, -4, 2.5), (0, 8, 0.5), 14.0)])
