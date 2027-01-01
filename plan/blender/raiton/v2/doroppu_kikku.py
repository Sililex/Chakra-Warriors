# 092 Doroppu Kikku (Raiton rehberi, palet A): iki ayakla yatay uçan tekme. Her baldırın arkasında AYRI hız şeridi (topuktan geriye
# üç ince paralel çizgi, uçtan söner), iki topuk hizasında TEK geniş, yatay basık darbe halkası (giyotin tekmesinin dik açısı yok),
# yerdeyse fırlayan kesekler. Çıkış: godot/data/fx_doroppu_kikku.bin   Eksen: +Y ileri, +Z yukarı.
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2")
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/raiton/v2")
from v2_kit import *
from r91_yardim import *

basla(92)

# ------------------------------------------------ 1) hız şeridi: topuktan (0,0,0) geriye (+Y = şeridin uzandığı yön, Godot'ta topuk
# hızının tersine çevrilir) birim boy; ana çizgi + iki ince yan çizgi, hafif dalgalı, uca doğru incelir
s = Y2()
for k, (dx, dz, gen, g, boy) in enumerate([(0.0, 0.0, 0.075, 1.0, 1.0), (0.07, 0.05, 0.035, 0.45, 0.8), (-0.06, -0.04, 0.03, 0.2, 0.65)]):
    pts = []
    for i in range(14):
        u = i / 13
        pts.append(Vector((dx * (0.3 + u) + 0.02 * math.sin(u * 9 + k), u * boy, dz * (0.3 + u) + 0.025 * math.sin(u * 7 + k * 2))))
    s.ekle(kanal(pts, gen, g=g, faz=k * 0.3, uc=0.1, af=lambda u: 1.0 - 0.7 * u))
s.kur("serit", sert=True)

# ------------------------------------------------ 2) darbe halkası: ileriye (+Y) bakan, yatayda geniş (rx 1.0) dikeyde basık (rz 0.5)
# kırık ana halka + iç ince halka + yanlara (iki topuğun dışına) uzanan kısa çatallar
random.seed(921)
h = Y2()
for (rx, rz, gen, g) in [(1.0, 0.5, 0.13, 1.0), (0.72, 0.34, 0.05, 0.45)]:
    pts = []
    for i in range(37):
        a = i / 36 * math.tau
        j = random.uniform(-0.06, 0.06)
        pts.append(Vector((math.cos(a) * (rx + j), random.uniform(-0.03, 0.03), math.sin(a) * (rz + j * 0.5))))
    pts[-1] = pts[0]
    h.ekle(kanal(pts, gen, g=g, faz=random.random(), r0=0.0, r1=0.0, uc=1.0))
for k in range(8):
    a = [0.0, 0.25, -0.25, math.pi, math.pi + 0.25, math.pi - 0.25, 1.4, -1.6][k]
    p0 = Vector((math.cos(a) * 1.0, 0, math.sin(a) * 0.5))
    p1 = p0 + Vector((math.cos(a) * random.uniform(0.5, 0.9), random.uniform(-0.3, -0.1), math.sin(a) * 0.3))
    h.ekle(kanal(kirik(p0, p1, 5, 0.08), 0.06, g=0.35, faz=random.random(), r0=0.2, r1=1.0, uc=0.15))
h.kur("halka", sert=True)

# ------------------------------------------------ 3) kesekler
for k in range(3):
    kesek("kesek%d" % k, [0.16, 0.12, 0.09][k], 920 + k)

disa_aktar("doroppu_kikku")
if "--onizle" in sys.argv:
    A = ["224CB8", "4FAFFF", "CBF9FF"]
    T = ["49362F", "90664B", "D0A274"]
    onizle_r("doroppu_kikku", {"*": (A, 'e'), "kesek0": (T, 'k'), "kesek1": (T, 'k'), "kesek2": (T, 'k')},
             yerlesim={"serit": (-2.5, 0, 0), "halka": (0.5, 0, 0), "kesek0": (3, 0, 0), "kesek1": (3.6, 0, 0), "kesek2": (4.1, 0, 0)},
             acilar=[("on", (0.5, -8, 0.5), (0.5, 0, 0), 8.0), ("yan", (-8, 0.5, 1.5), (0, 0.5, 0), 6.0)])
