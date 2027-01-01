# 095 Shunrai: Konbinēshon Taggu (Raiton rehberi, palet J): klonla kesişen iki çapraz geçiş.
# Geçiş izi: önce ince çelik kenar (koyu sırt + parlak ağız), çevresinde kırık akım lifleri; birim boy (Godot'ta hat boyuna ölçeklenir),
# iki geçiş ayrı eğik düzlemde (Godot'ta ±20° döndürülür). Hedefte X kesiği: ortası kalın, uçlara doğru incelip önce uçlardan söner.
# Çıkış: godot/data/fx_shunrai_konbineshon.bin   Eksen: +Y ileri, +Z yukarı.
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2")
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/raiton/v2")
from v2_kit import *
from r91_yardim import *

basla(95)

# ------------------------------------------------ 1) geçiş izi: yassı çelik ağız (yatay serit, ortası parlak) + iki kırık akım çizgisi
y = Y2()
N = 30
yol = [Vector((-0.11 * math.sin(u * math.pi), u, 0.0)) for u in [i / (N - 1) for i in range(N)]]
y.ekle(serit(yol, lambda u: 0.22 * math.sin(u * math.pi) ** 0.6 + 0.01, lambda i, u: (1, 0, 0), g=1.0, af=lambda u: 0.3 + 0.7 * u))
for k in range(3):
    pts = []
    for i in range(22):
        u = i / 21
        pts.append(Vector((random.uniform(-0.12, 0.12) * math.sin(u * math.pi), u, random.uniform(-0.1, 0.1) * math.sin(u * math.pi))))
    pts[0] = Vector((0, 0, 0)); pts[-1] = Vector((0, 1, 0))
    y.ekle(kanal(pts, 0.03 if k == 0 else 0.016, g=0.45 if k == 0 else 0.1, faz=random.random(), uc=0.5, af=lambda u: 0.3 + 0.7 * u))
y.kur("iz", sert=True)

# ------------------------------------------------ 2) X kesiği (hedefe bakan düzlem XZ): iki hilal vuruş, uçlar ince
x = Y2()
for k, aci in enumerate([38, -38]):
    M = don(y=aci)
    pts = [M @ Vector(((u - 0.5) * 1.6, 0.0, 0.08 * math.sin(u * math.pi) * (1 if k else -1))) for u in [i / 23 for i in range(24)]]
    x.ekle(serit(pts, lambda u: 0.16 * math.sin(u * math.pi) ** 0.8 + 0.005, lambda i, u, M=M: M @ Vector((0, 0, 1)), g=1.0, faz=k * 0.5,
                 af=lambda u: 0.25 + 0.75 * math.sin(u * math.pi)))
    x.ekle(kanal(kirik(pts[2], pts[-3], 9, 0.03), 0.025, g=0.2, faz=random.random(), uc=1.0, af=lambda u: 0.25 + 0.75 * math.sin(u * math.pi)))
x.tasi(kay=(0, 0, 0))
x.kur("x", sert=True)

disa_aktar("shunrai_konbineshon")
if "--onizle" in sys.argv:
    J = ["335978", "6AD4FF", "EDFAFF"]
    onizle_r("shunrai_konbineshon", {"*": (J, 'e')}, yerlesim={"iz": (-1.5, -0.5, 0), "x": (1.2, 0, 0)},
             acilar=[("on", (0, -6, 0.3), (0, 0, 0), 3.5), ("ust", (0, 0, 6), (0, 0, 0), 3.5)])
