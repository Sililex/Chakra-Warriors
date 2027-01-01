# Fūton: Kaze no Yaiba v2 (Fūton rehberi kart 042, palet B): elde GÖRÜNMEZ rüzgâr kılıcı, tek dev biçme (200°, 7 m).
# kilic      : elden uzanan ince kama bıçak (2.4 m); oyunda yalnız arkasını kırar (renk yok)
# kilic_kenar: bıçağın iki kenarında incecik akan çizgi (kılıç yalnız kenarından sezilir)
# yay_bant   : dev kavis (yarıçap 4.3-7 m, -100°..+100°, soldan sağa); oyunda yalnız kırılma, R = savuruş ilerleyişi
# yay_dudak  : kavsin DIŞ dudağında tek ince keskin çizgi (R = ilerleyiş)
# kesit      : gerçek isabette hedef hattında bir an açılıp kapanan uzun yarık
# Eksen: Blender +Y = karakterin önü, +Z yukarı. Çıkış: godot/data/fx_kazahana_kaze_no_yaiba.bin
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/futon/v2")
from f41_yardim import *

basla(42)
ID = "kazahana_kaze_no_yaiba"
UST = lambda u, p, t: (0, 0, 1)

# ---------------------------------------------------------------- kılıç: kabzadan (0.12) uca (2.4), hafif eğri, ince kama
pts = [Vector((0.06 * math.sin(i / 23 * math.pi) , 0.12 + 2.28 * i / 23, 0)) for i in range(24)]
y = Yap()
serit(y, pts, lambda u: 0.02 + 0.17 * (1 - u) ** 0.6 * min(1.0, u * 12 + 0.3), UST, G=0.5, B=0.5, sirt=0.35, kesit=5, r0=0.1, r1=0.1)
kur(y, "kilic")
y = Yap()
for s in (-1, 1):
    e = [Vector((p.x + s * (0.085 * (1 - i / 23) ** 0.6), p.y, 0.01)) for i, p in enumerate(pts)]
    serit(y, e, lambda u: 0.014 * (1 - 0.6 * u), UST, G=0.8, B=0.5, sirt=0.1, kesit=3)
kur(y, "kilic_kenar")

# ---------------------------------------------------------------- dev kavis
a0, a1 = math.radians(-100), math.radians(100)
N = 44
def kavis(R, n):
    return [Vector((math.sin(a0 + (a1 - a0) * i / (n - 1)) * R, math.cos(a0 + (a1 - a0) * i / (n - 1)) * R, 0.0)) for i in range(n)]

y = Yap()
orta = kavis(5.65, N)
serit(y, orta, lambda u: 2.7 * (0.35 + 0.65 * math.sin(min(1.0, u * 1.15) * math.pi * 0.5)), UST, G=0.5, B=0.5, sirt=0.08, kesit=5)
kur(y, "yay_bant")
y = Yap()
serit(y, kavis(7.0, N), lambda u: 0.05 + 0.1 * math.sin(min(1.0, u * 1.1) * math.pi * 0.5), UST, G=lambda u, v: 0.4 + 0.6 * u, B=0.5, sirt=0.12, kesit=3)
# dudağın gerisinde ikinci, kısa ve kesik ince çizgi (dudağı kalınlaştırmadan derinlik)
serit(y, kavis(6.72, N)[N // 3:], lambda u: 0.015 + 0.035 * math.sin(u * math.pi), UST, G=0.3, B=0.8, sirt=0.1, kesit=3, r0=0.33, r1=1.0)
kur(y, "yay_dudak")

# ---------------------------------------------------------------- kesit: X boyunca 2.6 m, ortası 0.22 m mercek; düzlem karakterden hedefe bakar
pts = [Vector((-1.3 + 2.6 * i / 19, 0, 0)) for i in range(20)]
y = Yap()
serit(y, pts, lambda u: 0.01 + 0.21 * math.sin(u * math.pi) ** 1.5, lambda u, p, t: (0, 1, 0), G=lambda u, v: math.sin(u * math.pi), B=0.5, sirt=0.06, kesit=5, r0=0.1, r1=0.1)
kur(y, "kesit")

disa_aktar(ID)
if "--onizle" in sys.argv:
    onizle2(ID, "fB", yerlesim={"kilic": (-3, -6, 0), "kilic_kenar": (-3, -6, 0.02), "kesit": (3, -6, 0)},
            acilar=[("ust", (0, 1, 20), (0, 1.5, 0), 17.0), ("omuz", (0.6, -2.5, 2.2), (0, 6, 0), 16.0)])
