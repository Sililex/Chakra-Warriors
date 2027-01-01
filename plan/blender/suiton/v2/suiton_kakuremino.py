# 087 Suiton: Kakuremino: birikintiye yatay erime ve çıkışta saldırı (Suiton rehberi, palet W).
# Parçalar: erime (beden boyunda su silueti; oyunda yere katlanıp yayılır, tepeden çözülür), birikinti (sakin, ince kenarlı gizlenme
# birikintisi), kabarma (çıkıştan hemen önce birden kabaran yüzey), cik (saldırı yönüne (+Y) devrilen asimetrik taç; arkası kısa).
import sys, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/suiton/v2")
from s081_yardim import *

ID = "suiton_kakuremino"
basla(87)

# erime: ayaktan başa su silueti (gövde, omuz, baş çıkıntısı); taban geniş
prof = [(0.0, 0.34), (0.15, 0.27), (0.5, 0.22), (0.9, 0.27), (1.25, 0.29), (1.4, 0.2), (1.48, 0.1), (1.56, 0.12), (1.66, 0.11), (1.74, 0.04)]
y = Yap()
m = 20
hal = []
for i, (zz, r) in enumerate(prof):
    hk = []
    for j in range(m):
        a = j / m * math.tau
        rx = r * (1.25 if 0.8 < zz < 1.35 else 1.0)
        p = Vector((math.cos(a) * rx, math.sin(a) * r * 0.75, zz))
        p += Vector((noise.noise(p * 3.0), noise.noise(p * 3.0 + Vector((2, 0, 0))), 0)) * 0.03
        hk.append(y.nokta(p, zz / 1.74, 0.0, 0.5, (j / m, zz / 1.74)))
    hal.append(hk)
for i in range(len(prof) - 1):
    for j in range(m):
        y.F.append((hal[i][j], hal[i][(j + 1) % m], hal[i + 1][(j + 1) % m], hal[i + 1][j]))
tp = y.nokta((0, 0, 1.76), 1.0, 0.0, 0.5, (0.5, 1.0))
for j in range(m):
    y.F.append((hal[-1][j], hal[-1][(j + 1) % m], tp))
g_ver(y, lambda v, r: 0.0)
a_ver(y, lambda v, r: 1.0 - 0.85 * r + 0.08 * noise.noise(v * 5))
kur(y, "erime")

# birikinti: sakin yüzey, hafif kabarık kenar, kıyıda ince kesik köpük
b = disk(0.9, halka=5, dilim=32, kenar=lambda a: 1.0 + 0.07 * math.sin(a * 4 + 0.5) + 0.04 * math.sin(a * 9),
         yuk=lambda x, yy, rr: 0.02 + 0.012 * math.sin(rr * math.pi) - 0.02 * rr ** 6)
g_ver(b, lambda v, r: 0.7 if r > 0.9 else 0.0)
a_ver(b, lambda v, r: 1.0 - 0.7 * r)
kur(b, "birikinti")

# kabarma: alçak, hafif asimetrik kubbe (ön tarafı yüksek)
k = disk(0.8, halka=6, dilim=28, kenar=lambda a: 1.0 + 0.05 * math.sin(a * 5),
         yuk=lambda x, yy, rr: 0.38 * (1 - rr * rr) ** 1.5 * (1.0 + 0.25 * yy / 0.8))
g_ver(k, lambda v, r: 0.75 if r > 0.85 else 0.0)
a_ver(k, lambda v, r: 1.0 - 0.5 * r)
kur(k, "kabarma")

# cik: asimetrik taç — önde uzun, öne devrilen diller; arkada kısa, geri dökülen; ortada kalkan sütun
y = Yap()
for i in range(11):
    a = i / 11 * math.tau + random.uniform(-0.12, 0.12)
    o = Vector((math.cos(a), math.sin(a), 0))
    on = max(0.0, o.y)
    boy = 0.55 + 1.1 * on + random.uniform(-0.1, 0.1)
    yon = o * (0.5 + 0.3 * on) + Vector((0, 0.4 * on, 1.0))
    t = dil(o * 0.45, yon, boy, 0.11 + 0.04 * on, kalin=0.4, kivril=o * 0.25 + Vector((0, 0.35 * on, -0.2 * (1 - on))),
            n=6, m=4, evre=i / 11)
    y.ekle(t)
sut = tup([Vector((0, 0.05 * u, 1.3 * u)) for u in [i / 6 for i in range(7)]], lambda u: (0.28 * (1 - 0.6 * u), 0.26 * (1 - 0.6 * u)), m=8, evre=0.3)
y.ekle(sut)
g_ver(y, lambda v, r: 0.85 if r > 0.72 else 0.0)
a_ver(y, lambda v, r: 1.0 - 0.85 * r)
kur(y, "cik")

disa_aktar(ID)

if "--onizle" in sys.argv:
    yer = {"erime": (0, 0, 0), "birikinti": (2.2, 0, 0), "kabarma": (4.2, 0, 0), "cik": (6.4, 0, 0)}
    tur = {"erime": ("su", "W"), "birikinti": ("su", "W"), "kabarma": ("su", "W"), "cik": ("su", "W")}
    onizle(ID, tur, [("on", (3.2, -10.0, 2.2), (3.2, 0, 0.7), 35), ("yan", (11.0, 1.5, 1.6), (4.0, 0.5, 0.7), 35)], yer)
