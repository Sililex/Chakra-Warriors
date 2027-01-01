# Suiton: Suiben v2 (Suiton rehberi kart 060): elden tek yayla uzayan ince su kırbacı. Palet J.
# Kırbaç oyunda her kare kökten uca yürüyen eğriye dizilen parçalardan kurulur (kemik örnekleri gibi):
# parca: boy 1 (+Y), yarıçap 1 (oyunda ölçeklenir), uçları yuvarlak, hafif boğumlu, üstte kesik açık şerit
# uc: incelen son parça (sivri); sak: şaklama anı: ince ışınsal su dikenleri + küçük taç (yarıçap ~0.6)
# Bağ / elektrik görüntüsü YOK (Hōzuki sürümü ayrı). Eksen: +Y ileri (Godot -Z), +Z yukarı. Çıkış: godot/data/fx_suiton_suiben.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from s51_yardim import *

basla(60)

p = tup([Vector((0, -0.08 + 1.16 * i / 6, 0)) for i in range(7)], lambda u: (1.0 - 0.12 * u + 0.06 * math.sin(u * math.pi * 2), 0.92 - 0.1 * u), m=8, bas=1.0, evre=0.2)
kanal(p, G=lambda q, r, uv: 0.7 if (abs(uv[1] - 0.25) < 0.06 and math.sin(r * 9) > -0.2) else 0.05, B=0.2, A=1.0)
kur(p, "parca")

u_ = tup([Vector((0, 1.3 * i / 8, 0.05 * math.sin(i * 0.8))) for i in range(9)], lambda u: ((1 - u) ** 0.8 + 0.02, (1 - u) ** 0.8 * 0.9 + 0.02), m=8, bas=1.0, evre=0.6)
kanal(u_, G=lambda q, r, uv: 0.8 if r > 0.75 else 0.05, B=0.6, A=lambda q, r, uv: 1.0 - 0.8 * r)
kur(u_, "uc")

S = []
for k in range(9):
    a = k / 9 * math.tau + random.uniform(-0.2, 0.2)
    boy = random.uniform(0.35, 0.7)
    yon = Vector((math.cos(a), random.uniform(-0.15, 0.25), math.sin(a))).normalized()
    pts = [yon * boy * i / 5 + Vector((0, 0.05 * (i / 5) ** 2, 0)) for i in range(6)]
    t = tup(pts, lambda u: (0.035 * (1 - u) ** 0.7 + 0.003, 0.035 * (1 - u) ** 0.7 + 0.003), m=5, bas=1.0, evre=k / 9)
    kanal(t, G=lambda q, r, uv: 0.85 if r > 0.6 else 0.1, B=k / 9, A=lambda q, r, uv: 1.0 - 0.9 * r)
    S.append(t)
tc = yildiz_tabak(6, 0.05, 0.18, 0.015, cukur=0.06, sivri=0.7, halka=2, evre=0.4, seg=4)
kanal(tc, G=lambda q, r, uv: 0.8 if r > 0.6 else 0.1, B=0.4, A=lambda q, r, uv: 1.0 - 0.8 * r)
S.append(tc)
kur(birlestir(*S), "sak")

print("UCGEN (bölmeden önce)", ucgen_say())
disa_aktar("suiton_suiben")
if "--onizle" in sys.argv:
    bpy.data.objects["parca"].scale = (0.15, 1, 0.15)
    bpy.data.objects["uc"].scale = (0.1, 1, 0.1)
    onizle_su("suiton_suiben", "J", yerlesim={"parca": (-1, 0, 0), "uc": (-0.5, 0, 0), "sak": (0.8, 0.5, 0)},
              acilar=[("capraz", (-2.5, -2.5, 1.8), (0, 0.5, 0), 3.0), ("on", (0, -4, 0.3), (0, 0.5, 0), 3.0)])
