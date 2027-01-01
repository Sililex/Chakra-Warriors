# Doton: Sazareishi (Doton rehberi kart 014, palet T): avuçtan saçılan küçük çakıl kümesi.
#   cakil0..3 : farklı köşeleri öne bakan sivri küçük çakıllar (0.07-0.13 m; ön = Blender +Y = Godot -Z)
#   iz        : çakılın arkasında kısa, incelen açık renk iz (yalnız yakında)
#   nokta     : çarptığı yüzeyde açılıp kaybolan küçük kuru nokta (yüzeye yatık, düzensiz kenarlı)
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/doton/v2")
from d0916_yardim import *

basla(1414)

for i, (b, ks) in enumerate([((0.07, 0.13, 0.06), 7), ((0.09, 0.1, 0.07), 8), ((0.06, 0.12, 0.08), 6), ((0.08, 0.09, 0.05), 9)]):
    k = kaya_bm(b, kesik=ks, pah=0.008, tohum=140 + i, kes_min=0.22, kes_max=0.36, alt_duz=False)
    kaya_nesne("cakil%d" % i, k)

# iz: arkaya (-Y) incelen yassı şerit + ortada sırt (açık renk, R = 1)
y = Yap()
n = 10
for i in range(n + 1):
    u = i / n
    w = 0.028 * (1 - u) ** 0.8
    yy = -0.04 - 0.45 * u
    y.nokta((-w, yy, 0), 1.0, 0.9, 0.0, (0, u))
    y.nokta((0, yy, w * 0.6), 1.0, 0.9, 0.0, (0.5, u))
    y.nokta((w, yy, 0), 1.0, 0.9, 0.0, (1, u))
    y.nokta((0, yy, -w * 0.6), 1.0, 0.9, 0.0, (0.75, u))
for i in range(n):
    a = i * 4
    for j in range(4):
        y.F.append((a + j, a + (j + 1) % 4, a + 4 + (j + 1) % 4, a + 4 + j))
izA = [1.0 - (i // 4) / n for i in range(len(y.V))]   # uçtan geriye çözülür
yap_nesne("iz", y, A=izA)

# nokta: düzensiz kenarlı yassı leke, ortası koyu küçük çukur, dış halka açık toz
y = Yap()
m = 16
mer = y.nokta((0, 0, 0.004), 0.02, 0.3, 0.0, (0.5, 0.5))
ic, dis = [], []
for j in range(m):
    a = j / m * math.tau
    r1 = 0.05 * (1 + 0.25 * math.sin(a * 3 + 1))
    r2 = 0.13 * (1 + 0.3 * noise.noise(Vector((math.cos(a) * 2, math.sin(a) * 2, 0.7))))
    ic.append(y.nokta((math.cos(a) * r1, math.sin(a) * r1, 0.008), 0.1, 0.3, 0.0, (0.5 + 0.2 * math.cos(a), 0.5 + 0.2 * math.sin(a))))
    dis.append(y.nokta((math.cos(a) * r2, math.sin(a) * r2, 0.002), 1.0, 0.9, 0.0, (0.5 + 0.5 * math.cos(a), 0.5 + 0.5 * math.sin(a))))
for j in range(m):
    y.F.append((mer, ic[j], ic[(j + 1) % m]))
    y.F.append((ic[j], dis[j], dis[(j + 1) % m], ic[(j + 1) % m]))
nA = [1.0] + [0.6 + 0.4 * random.random() for _ in range(m)] + [0.1 + 0.4 * random.random() for _ in range(m)]
# yap sırası: mer, sonra ic/dis dönüşümlü eklendi → A dizisini köşe sırasına göre kur
nA = []
for i in range(len(y.V)):
    nA.append(1.0 if i == 0 else (0.7 + 0.3 * random.random() if y.R[i] < 0.5 else 0.15 + 0.4 * random.random()))
yap_nesne("nokta", y, A=nA)

disa_aktar("doton_sazareishi")

if "--onizle" in sys.argv:
    for i in range(4):
        bpy.data.objects["cakil%d" % i].location = (-0.3 + i * 0.2, 0, 0.3)
        if i == 1:
            o = bpy.data.objects["iz"]
            o.location = (-0.1, 0, 0.3)
    bpy.data.objects["nokta"].location = (0.0, -0.45, 0.0)
    onizle_d("doton_sazareishi", "T", [
        ("on", (0.0, -1.6, 0.8), (0.0, 0, 0.2), -30),
        ("yan", (1.6, 0, 0.3), (0.0, 0, 0.25), 1.2),
        ("omuz", (-0.4, 0.9, 0.7), (0.0, -0.2, 0.2), -24),
        ("ust", (0.0, -0.1, 2.5), (0.0, -0.1, 0), 1.4)])
