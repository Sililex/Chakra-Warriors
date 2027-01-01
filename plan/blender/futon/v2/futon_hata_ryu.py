# Fūton rehberi kart 059 · Fūton: Hataryū — sancak gibi ileri dalgalanan hava şeritleri (palet D). Katı kumaş / direk YOK.
# +Y = ileri (22 m), +Z yukarı, kök atanın önünde (bel hizası, oyunda +1 m).
#   ust : beş uzun dalgalı şerit, kökleri yan yana farklı yükseklikte; uca doğru bayrak gibi genişler (0.35 → 1.5 m) — üst yüz (açık)
#   alt : aynı şeritlerin alt yüzü (biraz aşağıda, koyu palet) → üst / alt ton ayrı
#   kivrim : yakalanan hedefte ucun aşağı kıvrılıp tozu zemine bastırması (yerel: kök üstte, uç zeminde)
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/futon/v2")
from f51_yardim import *   # noqa
import math
from mathutils import Vector

ID = "futon_hata_ryu"
basla(59)

us, al = [], []
for q in range(5):
    off = (q - 2) * 1.1
    ph = q * 1.7
    z0 = [0.4, 0.9, 0.1, 0.7, 0.3][q]
    yol = []
    for i in range(44):
        u = i / 43
        yol.append(Vector((off + math.sin(u * 10 + ph) * 0.9 * u ** 0.5, u * 22.0, z0 + math.cos(u * 7 + ph) * 0.5 * u ** 0.6 + 0.3 * u)))
    gen = lambda u: (0.35 + 1.4 * u * u) * (0.85 + 0.15 * math.sin(u * 23.0))
    # genişlik yönü: yatay (yan) + dalgaya göre hafif eğik
    yon = lambda i, u, t, ph=ph: Vector((math.cos(u * 10 + ph) * 0.35, 0, 1)).cross(t).normalized()
    us.append(serit(yol, gen, yon=yon, kal=0.04, G=1.0, B=q / 5, A=lambda u: 1.0 - 0.5 * u, tek=False, R=lambda u: u * 0.75))
    yol2 = [p + Vector((0, 0, -0.07)) for p in yol]
    al.append(serit(yol2, lambda u: gen(u) * 0.92, yon=yon, kal=0.0, G=0.2, B=q / 5, A=lambda u: 1.0 - 0.5 * u, tek=False, R=lambda u: u * 0.75))
kur(birlestir(*us), "ust")
kur(birlestir(*al), "alt")

yol = []
for i in range(26):
    u = i / 25
    yol.append(Vector((0.3 * math.sin(u * 3), 1.6 * math.sin(u * math.pi * 0.6), 2.2 * (1 - u) ** 1.3 + 0.05)))
kur(serit(yol, lambda u: 0.5 + 0.9 * u, yon=lambda i, u, t: Vector((1, 0, 0)), kal=0.04, G=1.0, B=0.4, A=lambda u: 1.0 - 0.4 * u,
          tek=False, R=lambda u: u * 0.7), "kivrim")

disa_aktar(ID)

if "--onizle" in sys.argv:
    bpy.data.objects["kivrim"].location = (7, 4, -1)
    onizle3(ID, {"ust": ["4B8589", "A6DFCF", "E4FFF5"], "alt": ["2E5A5E", "5E9E98", "A6DFCF"], "kivrim": ["4B8589", "A6DFCF", "E4FFF5"]},
            [("ust", (0, 11, 30), (0, 11, 0), 26.0), ("capraz", (-12, -8, 7), (0, 9, 0.5), 18.0), ("yan", (-25, 11, 1), (0, 11, 1), 24.0)], zemin=-1.0)
