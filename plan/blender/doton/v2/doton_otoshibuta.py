# Doton: Otoshibuta v2 (Doton rehberi kart 060): tepeden kapanan geniş toprak kapak. Palet S.
# Ezme yarıçapı 4.6 m (oyundaki vuruş) -> kapak dudağı 4.9 m: geniş, DÜZENLİ, kalın dış dudak (Ganseki Atsu'nun düzensiz kayasından ayrı).
# Katlar: dudak (z 0-0.6, alt yüzü koyu kök), gövde (r 4.45, z 0.5-1.15, ana yüz), üst (r 4.0, z 1.05-1.35, ışık alan sırt).
# Altı düz ve koyu: düşerken gölge halkasıyla okunur. Parçalar: tas_kapak, golge (zemindeki gölge halkası), halka (çarpınca çevrede
# kabaran gevşek toprak), tas_parca0..1 (kapaktan dökülen kırıntılar). Çıkış: godot/data/fx_doton_otoshibuta.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from d57_yardim import *

basla(60)


def daire(r, n, sap=0.025, tohum=0.0):
    return [(math.cos(i / n * math.tau) * r * (1 + sap * math.sin(i * 2.7 + tohum)), math.sin(i / n * math.tau) * r * (1 + sap * math.sin(i * 2.7 + tohum)))
            for i in range(n)]


def disk(r, n, z0, z1, pah, ust, alt, kat, tohum):
    p = prizma(daire(r, n, tohum=tohum), z1 - z0, pah, ust, alt, kat=kat)
    p.don(rot=(90, 0, 0), kay=(0, 0, (z0 + z1) / 2))   # kalınlık Z
    return p


k = Duz()
k.ekle(disk(4.9, 26, 0.0, 0.6, 0.12, (0.7, 0.3), (0.04, 0.1), [(0.45, 0.1, 0.2), (1.0, 0.65, 0.35)], 0.3))
k.ekle(disk(4.45, 24, 0.5, 1.15, 0.1, (0.8, 0.4), (0.3, 0.3), [(1.0, 0.7, 0.35)], 1.1))
k.ekle(disk(4.0, 22, 1.05, 1.35, 0.12, (1.0, 0.66), (0.5, 0.3), [(1.0, 0.85, 0.5)], 2.0))
k.kur("tas_kapak")

# ---- golge: dudağın zemine düşen gölge halkası (koyu), iç kısmı da koyu ama dudak altı en koyu
g = Duz()
n = 26
dis = daire(5.05, n, tohum=0.3)
ic = daire(3.9, n, tohum=0.3)
for i in range(n):
    j = (i + 1) % n
    g.yuz([(dis[i][0], dis[i][1], 0.03), (dis[j][0], dis[j][1], 0.03), (ic[j][0], ic[j][1], 0.03), (ic[i][0], ic[i][1], 0.03)], 0.02, 0.1)
g.yuz([(x, y, 0.025) for x, y in ic], 0.12, 0.1)
from d57_yardim import _yuzey_yukari
_yuzey_yukari(g)
g.kur("tas_golge")

# ---- halka: çarpınca kapağın çevresinde kabaran gevşek toprak (yumuşak loblu halka), A dıştan içe
h = Yum()
N = 36
prof = [(4.6, -0.1, 0.3, 1.0), (4.95, 0.28, 0.9, 0.9), (5.4, 0.36, 1.0, 0.7), (5.9, 0.12, 0.7, 0.4), (6.3, -0.08, 0.2, 0.15)]
rings = []
for (r, z, R, A) in prof:
    hk = []
    for j in range(N):
        a = j / N * math.tau
        kk = 1 + 0.05 * math.sin(a * 7 + 0.4) + 0.04 * noise.noise(Vector((math.cos(a) * 2, math.sin(a) * 2, 0.6)))
        zz = z * (1 + 0.35 * math.sin(a * 5 + 1.0)) if z > 0 else z
        hk.append(h.nokta((math.cos(a) * r * kk, math.sin(a) * r * kk, zz), R, 0.75 if R >= 1.0 else 0.3, 0.5, A))
    rings.append(hk)
for i in range(len(rings) - 1):
    for j in range(N):
        h.F.append((rings[i][j], rings[i + 1][j], rings[i + 1][(j + 1) % N], rings[i][(j + 1) % N]))
_yuzey_yukari(h)
h.kur("halka")

# ---- tas_parca: dudaktan dökülen kırıntılar
for q in range(2):
    random.seed(6000 + q)
    ol = [(math.cos(a) * random.uniform(0.12, 0.2), math.sin(a) * random.uniform(0.1, 0.17)) for a in [i / 5 * math.tau + 0.2 for i in range(5)]]
    p = prizma(ol, 0.16, 0.035, (1.0, 0.7), (0.08, 0.2), kat=[(1.0, 0.6, 0.3)])
    p.kur("tas_parca%d" % q)

disa_aktar("doton_otoshibuta")
if "--onizle" in sys.argv:
    yer = {"tas_kapak": (0, 0, 3.0), "tas_golge": (0, 0, 0), "halka": (13, 0, 0), "tas_parca0": (8, -4, 0.3), "tas_parca1": (8.6, -4, 0.3)}
    onizle_d("doton_otoshibuta", "S", yerlesim=yer, acilar=[
        ("ust", (4, 0, 25), (4, 0.001, 0), 22.0),
        ("yan", (4, -25, 2.0), (4, 0, 2.0), 22.0),
        ("alt", (0, -12, 0.3), (0, 0, 2.5), 13.0),
        ("capraz", (-10, -14, 10), (2, 0, 1.0), 20.0),
    ])
