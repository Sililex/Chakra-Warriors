# Fūton rehberi kart 076 · Senpō: Sumisan Rasenshuriken (palet R + mürekkep #181B31): siyah mürekkep lifleriyle örülen kesici disk.
# Birim: kanat yarıçapı 1 (oyunda ~1.3 m). Blender +Y = önü, disk XY düzleminde. Mürekkep parçaları kütle gölgelendiricisiyle (parlak bant = ıslak parıltı).
#   cekirdek : koyu mürekkep kütlesi, sarmal parıltı bantları
#   kanat    : dört kalın mürekkep kanadı (lif demeti); iç kenarlarında biriken mürekkep cepleri (kanat başına 3 kabarcık)
#   lif      : kanatlar arasında ince açık rüzgâr lifleri (sarmalın içine kat edilen koyu sıvı çizgilerini ayırır)
#   damla    : kanat ucundan kopan ince damla (önü yuvarlak, arkası incelen; boy 1)
#   lob      : yere yapışan loblu mürekkep lekesi (yassı, 6 lob, kenarı yuvarlak; yarıçap 1)
#   sicrama  : isabette dışa kıvrılarak saçılan 7 kalın mürekkep dili (kök merkezde)
import sys, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/futon/v2")
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2")
from v2_kit import basla, disa_aktar, tup, Yap
from f71_yardim import *
from mathutils import Vector

ID = "senpo_sumisan_rasenshuriken"
basla(76)
Z = Vector((0, 0, 1))

kur(kure(0.27, 12, 20, sekil=lambda d: 1.0 + 0.07 * math.sin(math.atan2(d.y, d.x) * 3 + d.z * 5),
         rfn=lambda d: 0.03, bfn=lambda d: 0.3 + 0.28 * math.sin(math.atan2(d.y, d.x) * 2 + d.z * 6), gfn=lambda d: 0.4, olc=(1, 1, 0.8)), "cekirdek")

# kalın kanatlar: tüp (yassı kesit), kökte kalın, uca incelen; iç kenarda cepler
kan = Yap()
for w in range(4):
    th0 = w * math.tau / 4
    yol = []
    for i in range(14):
        u = i / 13
        rr = 0.22 + 0.8 * u
        a = th0 - 0.85 * u ** 1.5
        yol.append(Vector((math.cos(a) * rr, math.sin(a) * rr, 0.03 * math.sin(math.pi * u))))
    t = tup(yol, lambda u: (0.09 * (1.0 - 0.8 * u) + 0.01, 0.09 * (1.0 - 0.8 * u) + 0.01), m=8, bas=0.35, ton=0.32, evre=random.random())
    t.R = [r * 0.4 for r in t.R]
    kan.ekle(t)
    for q, u in enumerate((0.45, 0.65, 0.82)):    # mürekkep cepleri (iç kenar = dönüşe göre arka)
        rr = 0.22 + 0.8 * u
        a = th0 - 0.85 * u ** 1.5 + 0.09
        m = Vector((math.cos(a) * rr, math.sin(a) * rr, 0.0))
        kb = kure(0.05 - 0.01 * q, 6, 10, rfn=lambda d: 0.05, bfn=lambda d: 0.25 + 0.5 * max(0.0, d.z), gfn=lambda d: 0.5, olc=(1, 1, 0.6))
        tasi(kb, m)
        kan.ekle(kb)
kur(kan, "kanat")

lif = []
for w in range(4):
    th0 = w * math.tau / 4 + math.pi / 4
    pts = []
    for i in range(14):
        u = i / 13
        rr = 0.25 + 0.6 * u
        a = th0 - 0.9 * u ** 1.4
        pts.append(Vector((math.cos(a) * rr, math.sin(a) * rr, 0.0)))
    lif.append(serit(pts, lambda u: 0.022 * (1.0 - 0.6 * u) + 0.004, lambda i, u, t: Z, kama=0.3, g=lambda u: 1.0, b=random.random(), uv_boy=2.0))
kur(birlestir(*lif), "lif")

# damla: +Y önde yuvarlak, -Y'ye incelen
yol = [Vector((0, 0.5 - u, 0)) for u in [i / 9 for i in range(10)]]
d = tup(yol, lambda u: (0.32 * math.sin(math.pi * min(1.0, 0.12 + u * 1.6)) ** 0.6 * (1.0 - u) ** 0.6 + 0.02,) * 2, m=10, bas=1.0, ton=0.4, evre=0.2)
d.R = [r * 0.3 for r in d.R]
kur(d, "damla")

# lob: yassı loblu leke
y = Yap()
N, M = 48, 6
merk = y.nokta(Vector((0, 0, 0.11)), 0.05, 0.4, 0.55, (0.5, 0.5))
halka = []
for j in range(1, M + 1):
    s = j / M
    sat = []
    for i in range(N):
        a = math.tau * i / N
        rr = (0.75 + 0.22 * math.sin(a * 6 + 0.7) + 0.08 * math.sin(a * 11)) * s
        h = 0.11 * (1.0 - s ** 3) + 0.005
        sat.append(y.nokta(Vector((math.cos(a) * rr, math.sin(a) * rr, h)), 0.05 + 0.1 * s, 0.4, 0.55 - 0.35 * s, (0.5 + 0.5 * math.cos(a) * s, 0.5 + 0.5 * math.sin(a) * s)))
    halka.append(sat)
for i in range(N):
    y.F.append((merk, halka[0][i], halka[0][(i + 1) % N]))
for j in range(M - 1):
    for i in range(N):
        y.F.append((halka[j][i], halka[j + 1][i], halka[j + 1][(i + 1) % N], halka[j][(i + 1) % N]))
kur(y, "lob")

# sıçrama dilleri
sc = Yap()
for k in range(7):
    a = k * math.tau / 7 + random.uniform(-0.2, 0.2)
    yon = Vector((math.cos(a), math.sin(a), 0))
    yol = [yon * (0.1 + 0.9 * u) + Z * (0.45 * math.sin(math.pi * u * 0.9)) + yon.cross(Z) * 0.15 * u * u for u in [i / 11 for i in range(12)]]
    t = tup(yol, lambda u: (0.08 * (1.0 - 0.7 * u) + 0.012, 0.08 * (1.0 - 0.7 * u) + 0.012), m=8, bas=0.8, ton=0.35, evre=random.random())
    sc.ekle(t)
kur(sc, "sicrama")

disa_aktar(ID)
if "--onizle" in sys.argv:
    bpy.data.objects["damla"].location.x -= 1.8
    bpy.data.objects["lob"].location.x += 2.6
    bpy.data.objects["sicrama"].location.x -= 3.0
    onizle(ID, [("capraz", (-4, -5, 4), (0, 0, 0), 8.0), ("ust", (0, -0.01, 10), (0, 0, 0), 8.0)],
           renkler={"cekirdek": "MUR", "kanat": "MUR", "damla": "MUR", "lob": "MUR", "sicrama": "MUR"})
