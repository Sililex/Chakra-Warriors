# 094 Hayabusa Otoshi (Raiton rehberi, palet A ama FİZİKSEL: veri elementi yüzünden yıldırım YOK): belden kilitlenen baş aşağı düşüş.
# Yükseliş-dönüş-iniş yolunu çizen üç ince beyaz hava çizgisi (birim yükseklik, Godot'ta 9 m), yere çakılışta alçak katı toz çemberi
# ve pahlı kesekler. Çıkış: godot/data/fx_hayabusa_otoshi.bin   Eksen: +Y ileri, +Z yukarı.
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2")
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/raiton/v2")
from v2_kit import *
from r91_yardim import *

basla(94)

# ------------------------------------------------ 1) dönüş yolu (gerçek boy, 9 m): yerden yükselip tepede ters dönen (küçük ilmek) ve
# aynı yere inen hava çizgileri; R = yol ilerleyişi (yükselişte açılır, inişte kuyruk söner)
y = Y2()
for k, (dx, gen, g) in enumerate([(0.0, 0.035, 1.0), (0.05, 0.018, 0.4), (-0.05, 0.015, 0.2)]):
    anah = [(dx * 6, 0.0, 0.4), (dx * 6, 0.35, 4.0), (dx * 6, 0.9, 7.6), (dx * 6, 0.0, 9.6), (dx * 6, -1.1, 8.0), (dx * 6, -0.45, 4.5), (dx * 6, 0.0, 0.7)]
    pts = cr([Vector(p) for p in anah], 40)
    y.ekle(kanal(pts, gen * 4.0, g=g, faz=k * 0.3, uc=0.6, af=lambda u: 0.4 + 0.6 * u))
y.kur("iz", sert=True)

# ------------------------------------------------ 2) toz çemberi: alçak, dışa kabaran katı halka (yarıçap 1, yükseklik ~0.35), üstü loblu
random.seed(941)
t = Y2()
NA, NB = 36, 8
hl = []
for i in range(NA):
    a = i / NA * math.tau
    lob = 0.55 + 0.9 * abs(math.sin(a * 4.5 + 0.4 * math.sin(a * 2))) ** 0.7 + 0.25 * noise.noise(Vector((math.cos(a) * 2, math.sin(a) * 2, 0.3)))
    hk = []
    for j in range(NB + 1):
        b = j / NB * math.pi   # iç tabandan tepe üstünden dış tabana
        r = 1.0 + (0.12 + 0.2 * lob) * (-math.cos(b))
        z = max(0.0, math.sin(b)) ** 0.8 * 0.3 * lob
        p = Vector((math.cos(a) * r, math.sin(a) * r, z))
        hk.append(t.nokta(p, 1.0, 1.0 if 0.3 < j / NB < 0.7 else 0.0, random.random(), 0.3 + 0.7 * (0.5 + 0.5 * noise.noise(p * 3.0)), (i / NA, j / NB)))
    hl.append(hk)
for i in range(NA):
    for j in range(NB):
        t.F.append((hl[i][j], hl[(i + 1) % NA][j], hl[(i + 1) % NA][j + 1], hl[i][j + 1]))
t.kur("toz")

# ------------------------------------------------ 3) kesekler
for k in range(3):
    kesek("kesek%d" % k, [0.2, 0.15, 0.1][k], 940 + k)

disa_aktar("hayabusa_otoshi")
if "--onizle" in sys.argv:
    W = ["8C96A8", "DDE3EA", "FFFFFF"]
    T = ["49362F", "90664B", "D0A274"]
    onizle_r("hayabusa_otoshi", {"*": (T, 'k'), "iz": (W, 'e')}, yerlesim={"iz": (-2, 0, 0), "kesek0": (2.5, 0, 0), "kesek1": (3.1, 0, 0), "kesek2": (3.6, 0, 0)},
             acilar=[("yan", (0, -8, 1.2), (0, 0, 0.4), 5.0), ("capraz", (-5, -6, 4), (0, 0, 0.2), 6.0)])
