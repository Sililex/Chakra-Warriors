# Doton: Sando no Jutsu v2 (Doton rehberi kart 021, palet S): karşılıklı iki büyük kaya duvarı.
# Takım (Blender +X = duvarın İÇ yüzü (hedefe bakar), +Y = duvarın boyu, +Z yukarı; taban z=0, 0.7 m gömülü etek):
#   tas_duvar_0-1 : iki dik duvar (4.2 x 0.9 x 3.4 m); iç yüz düz ve temiz, yatay tortu katları (S: ön cephede yatay tortu),
#                   dış yüz ve yanlar kırık (kopmuş damar pahları), tepe kırık silüet. İkisi aynı boyda (kapanış karesi aynı).
#   temel         : hazırlıkta duvarın altında yükselen uzun alçak toprak sırtı (pürüzsüz; zemine yatırılır)
#   tas_kiymik_0-2: birleşim çizgisinden fışkıran ufak kıymıklar
# Çıkış: godot/data/fx_doton_sando_no_jutsu.bin
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/doton/v2")
from d17_24_ortak import *

ID = "doton_sando_no_jutsu"
basla(21)
L, T, H, G0 = 4.2, 0.9, 3.4, 0.7

DUVAR = [
    [((0, 1.4, H), (0.1, 0.55, 1.0)), ((0, -0.9, H), (-0.05, -0.35, 1.0)), ((0, 0.3, H + 0.05), (0.2, 0.05, 1.0)),
     ((-T / 2, 0, H - 0.6), (-0.8, 0, 0.6)), ((-T / 2, L / 2, 1.5), (-0.6, 0.8, 0.0)), ((-T / 2, -L / 2, 0.8), (-0.7, -0.7, 0.1)),
     ((T / 2, L / 2, H - 0.3), (0.35, 0.6, 0.7)), ((-T / 2, 0.5, 2.2), (-1, 0.12, 0.25)), ((0, 0, -G0), (0, 0, -1))],
    [((0, -1.2, H), (-0.05, -0.6, 1.0)), ((0, 1.0, H), (0.05, 0.4, 1.0)), ((0, -0.2, H + 0.08), (0.15, -0.1, 1.0)),
     ((-T / 2, 0, H - 0.5), (-0.8, 0, 0.55)), ((-T / 2, -L / 2, 1.8), (-0.6, -0.8, 0.0)), ((-T / 2, L / 2, 0.9), (-0.7, 0.7, 0.05)),
     ((T / 2, -L / 2, H - 0.35), (0.35, -0.6, 0.7)), ((-T / 2, -0.6, 1.6), (-1, -0.1, 0.2)), ((0, 0, -G0), (0, 0, -1))],
]
for k, kes in enumerate(DUVAR):
    # yan kenar kesikleri boydan: iç yüze yakın dikey pah (kopmuş damar)
    blok("tas_duvar_%d" % k, (T, L, H + G0), kes, pah=0.07, merkez=(0, 0, (H + G0) / 2 - G0),
         R=lambda p: max(0.06, min(1.0, (p.z + 0.2) / 0.6)),
         A=lambda p: 1.0 - 0.8 * max(0.0, p.z) / H,
         tortu=[0.45 + 0.08 * k, 1.05, 1.75 - 0.1 * k, 2.5], tortu_kal=0.045)

# ---------------------------------------------------------------- temel: uzun alçak toprak sırtı (u = boy, v = enine)
def temel_fn(u, v):
    y = (u - 0.5) * (L + 0.6)
    x = (v - 0.5) * 1.8
    uc = math.sin(math.pi * u) ** 0.35
    z = 0.38 * uc * math.exp(-(x / 0.55) ** 2) * (1 + 0.15 * noise.noise(Vector((u * 7, v * 3, 0.2)))) - 0.04
    return Vector((x, y, z))


izgara_yuzey("temel", 26, 10, temel_fn, lambda u, v, p: (0.15 + min(0.85, p.z * 3.0), 0.85 if p.z > 0.3 else 0.3, 0.5, 0.4 + p.z))

for k in range(3):
    b = (0.2 + 0.05 * k, 0.15, 0.12 + 0.03 * k)
    blok("tas_kiymik_%d" % k, b, kesim_rastgele(3, b, (0.15, 0.35), 210 + k), pah=0.015,
         R=lambda p: 0.3 + 0.7 * min(1, max(0, p.z + 0.07) / 0.12), A=lambda p: 0.5)

yaz_say(ID)
disa_aktar(ID)

if "--onizle" in sys.argv:
    # kapanmış an: iki duvar iç yüzleri birleşim çizgisinde
    kopya("tas_duvar_0", (-T / 2 - 0.03, 0, 0), (0, 0, 0), yeni="dA")
    kopya("tas_duvar_1", (T / 2 + 0.03, 0, 0), (0, 0, 180), yeni="dB")
    bpy.data.objects["tas_duvar_0"].location = (40, 0, 0)
    bpy.data.objects["tas_duvar_1"].location = (40, 0, 0)
    kopya("temel", (-3.5, 0, 0), yeni="tA"); kopya("temel", (3.5, 0, 0), yeni="tB")
    bpy.data.objects["temel"].location = (40, 0, 0)
    onizle_d(ID, "dS", acilar=[("capraz", (8, -9, 6), (0, 0, 1.4), 9.0), ("omuz", (0.6, -11, 2.4), (0, 0, 1.5), 8.0),
                               ("on", (11, 0, 1.8), (0, 0, 1.5), 8.0), ("ust", (0, 0, 14), (0, 0.01, 0), 10.0)])
