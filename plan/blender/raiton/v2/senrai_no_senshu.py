# 099 Senrai no Senshu (Raiton rehberi, palet L altın): sennin enerjisiyle yoğunlaşan tek delici el.
# 1) topla: açık elin çevresinden (r 0.55) avuca (r 0.04) içe yürüyen ince altın çizgiler (R: 0 dışta, 1 avuçta)
# 2) kol: dirsekten parmak ucunun 0.35 ötesine; dört çizgi kökte ayrık, uca doğru TEK beyaz uca birleşir (mızrak el)
# 3) delis: temas yönünde dar delme izi (birim boy)   4) cember: çevresinde tek soluk çember (yarıçap 1, ileri bakan)
# Tek vuruştan sonra kalan aktif mızrak yok. Çıkış: godot/data/fx_senrai_no_senshu.bin   Eksen: +Y ileri, +Z yukarı.
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2")
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/raiton/v2")
from v2_kit import *
from r91_yardim import *

basla(99)

# ------------------------------------------------ 1) toplanan çizgiler
t = Y2()
for k in range(9):
    a = k / 9 * math.tau + random.uniform(-0.2, 0.2)
    e = random.uniform(-0.6, 0.6)
    d = Vector((math.cos(a) * math.cos(e), math.sin(e) * 0.8, math.sin(a) * math.cos(e)))
    pts = kirik(d * random.uniform(0.45, 0.6), d * 0.04, 7, 0.05)
    t.ekle(kanal(pts, 0.022 if k % 3 == 0 else 0.013, g=0.7 if k % 3 == 0 else 0.2, faz=random.random(), uc=1.6, kok=0.6))
t.kur("topla", sert=True)

# ------------------------------------------------ 2) kol boyunca birleşen çizgiler: kök (y=0) dirsek, y=1 parmak ucu, y=1.35 tek uç
k_ = Y2()
for k in range(4):
    a = k / 4 * math.tau + 0.4
    anah = [Vector((math.cos(a) * 0.08, 0.0, math.sin(a) * 0.08)), Vector((math.cos(a + 0.5) * 0.07, 0.45, math.sin(a + 0.5) * 0.07)),
            Vector((math.cos(a + 0.9) * 0.05, 0.85, math.sin(a + 0.9) * 0.04)), Vector((0, 1.1, 0)), Vector((0, 1.35, 0))]
    pts = cr(anah, 18)
    pts = [p + Vector((random.uniform(-0.012, 0.012), 0, random.uniform(-0.012, 0.012))) * (1 - i / 17) for i, p in enumerate(pts)]
    k_.ekle(kanal(pts, 0.028, g=0.6, faz=k / 4, uc=0.25))
k_.ekle(kanal([Vector((0, 0.95, 0)), Vector((0, 1.15, 0)), Vector((0, 1.4, 0))], 0.07, g=1.0, faz=0.0, r0=0.8, r1=1.0, uc=0.05))
k_.kur("kol", sert=True)

# ------------------------------------------------ 3) delme izi: ince uzun diken + iki kısa yan tel (dar)
d_ = Y2()
d_.ekle(kanal([Vector((0, u / 12, 0)) for u in range(13)], 0.12, g=1.0, faz=0.0, uc=0.02, kok=0.6))
for k in range(2):
    d_.ekle(kanal(kirik(Vector((0, 0.05, 0)), Vector(((k * 2 - 1) * 0.06, 0.75, 0.03)), 8, 0.025), 0.03, g=0.3, faz=k * 0.5, uc=0.1))
d_.kur("delis", sert=True)

# ------------------------------------------------ 4) tek soluk çember (XZ düzlemi, +Y'ye bakar)
c_ = Y2()
pts = [Vector((math.cos(i / 48 * math.tau), 0, math.sin(i / 48 * math.tau))) for i in range(49)]
c_.ekle(kanal(pts, 0.05, g=0.35, faz=0.0, r0=0.0, r1=0.0, uc=1.0))
c_.kur("cember", sert=True)

disa_aktar("senrai_no_senshu")
if "--onizle" in sys.argv:
    L = ["B87117", "FFD647", "FFF6D0"]
    onizle_r("senrai_no_senshu", {"*": (L, 'e')}, yerlesim={"topla": (-2, 0, 0), "kol": (-0.6, 0, 0), "delis": (1, 0, 0), "cember": (2.8, 0, 0)},
             acilar=[("yan", (0.4, -6, 1.2), (0.4, 0.5, 0.2), 5.5), ("capraz", (-3, -4, 3), (0.4, 0.5, 0), 5.5)])
