# Suiton: Suijun v2 (Suiton rehberi kart 009): avuçtan itilen su topu önde açılıp DÖNEN dikey girdap kalkanı olur.
# kalkan: yarıçap 1.6 disk, merkezden dışa sarmal 5 kol (kalın, köpük sırtlı) + öne kıvrık kalın dudak halkası; merkez çukur (Y = ileri yüz, disk XZ düzleminde).
#   A: dıştan içe (çöküşte dudak önce gider). top: avuçtaki sarmal top. yut: diskte içe çöken küçük huni (+Y ileri açık).
#   cokus: diskin yere boşaldığı yassı sıçrama (yerde, +Y ileri yelpaze).
import sys, os, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v2_kit import basla, disa_aktar
from s001_yardim import *
import bpy
from mathutils import Vector, noise

basla(99)
random.seed(9)
R = 1.6

# kalkan: taban disk (merkez çukur) + sarmal kollar + dudak
kl = Y2()
NA, NR = 48, 10
ix = []
for j in range(NR + 1):
    r = R * j / NR
    row = []
    for i in range(NA):
        a = i / NA * math.tau
        y = -0.35 * (1 - j / NR) ** 2      # merkez çukur (arkaya)
        sar = math.sin(a * 5 - r * 3.2)
        g = 0.75 if sar > 0.86 else 0.0
        row.append(kl.n((math.cos(a) * r, y + 0.05 * sar, math.sin(a) * r), r / R, g, (i % 6) / 6, 1.0 - 0.9 * r / R, (r / R, i / NA)))
    ix.append(row)
for j in range(NR):
    for i in range(NA):
        i2 = (i + 1) % NA
        kl.F.append((ix[j][i], ix[j][i2], ix[j + 1][i2], ix[j + 1][i]))
# arka yüz
ar = []
for j in range(NR + 1):
    r = R * j / NR
    ar.append([kl.n((math.cos(i / NA * math.tau) * r, -0.35 * (1 - j / NR) ** 2 - 0.12, math.sin(i / NA * math.tau) * r), r / R, 0.0, 0.5, 1.0 - 0.9 * r / R, (r / R, i / NA)) for i in range(NA)])
for j in range(NR):
    for i in range(NA):
        i2 = (i + 1) % NA
        kl.F.append((ar[j][i], ar[j + 1][i], ar[j + 1][i2], ar[j][i2]))
# sarmal kollar
for k in range(5):
    a0 = k / 5 * math.tau
    yol = [Vector((math.cos(a0 + u * 2.4) * (0.15 + R * 0.85 * u), 0.08 + 0.1 * u, math.sin(a0 + u * 2.4) * (0.15 + R * 0.85 * u))) for u in [i / 24 for i in range(25)]]
    kl.ekle(serit_tup(yol, lambda u: (0.06 + 0.14 * u, 0.05 + 0.08 * u), m=6, yukari=Vector((0, 1, 0)),
                      kanal=lambda u, j, p: (u, 0.85 if j in (0, 1) else 0.2, u, 1.0 - 0.85 * u)))
# dudak: öne kıvrık kalın halka
dd = []
for i in range(NA + 1):
    a = i / NA * math.tau
    rr = R * (1.0 + 0.012 * math.sin(a * 11))
    dd.append([Vector((math.cos(a) * (rr + 0.15 * math.cos(b)), 0.12 + 0.2 * math.sin(b), math.sin(a) * (rr + 0.15 * math.cos(b)))) for b in [j / 8 * math.tau for j in range(8)]])
kl.ekle(halkali(dd, lambda i, j, p: (1.0, 0.85 if j in (1, 2, 3) else 0.15, (i % 6) / 6, 0.05), kapa_on=False, kapa_arka=False))
kl.kur("kalkan")

# top
tp = Y2()
hk = [[Vector((math.cos(i / 16 * math.tau) * 0.35 * math.sin(j / 10 * math.pi), -0.35 * math.cos(j / 10 * math.pi), math.sin(i / 16 * math.tau) * 0.35 * math.sin(j / 10 * math.pi)))
       for i in range(16)] for j in range(1, 10)]
tp.ekle(halkali(hk, lambda i, j, p: (0.5, 0.8 if math.sin(j * 1.2 + i * 0.8) > 0.8 else 0.0, 0.5, 0.9)))
tp.kur("top")

# yut: içe çöken huni (+Y ileri açık)
yt = Y2()
hk = []
for j in range(7):
    v = j / 6
    hk.append([Vector((math.cos(i / 14 * math.tau) * (0.1 + 0.55 * v), -0.45 * (1 - v) ** 1.5, math.sin(i / 14 * math.tau) * (0.1 + 0.55 * v))) for i in range(14)])
yt.ekle(halkali(hk, lambda i, j, p: (j / 6, 0.85 if j >= 5 else 0.1, 0.5, 1.0 - 0.6 * j / 6), kapa_on=True, kapa_arka=False))
yt.kur("yut")

# cokus: yerde yelpaze
ck = Y2()
for k in range(9):
    a = (k / 8 - 0.5) * math.radians(120)
    d = Vector((math.sin(a), math.cos(a), 0)); yan = Vector((math.cos(a), -math.sin(a), 0))
    boy = random.uniform(0.7, 1.2)
    ck.ekle(yaprak(d * 0.2 + yan * 0.2, d * 0.2 - yan * 0.2, d * 2.2 * boy + Vector((0, 0, 0.35)), kal=0.08, n=5, m=6, kivir=Vector((0, 0, 0.25)),
                   kanal=lambda u, v, p: (u, 0.85 if u > 0.7 else 0.15, 0.5, 1.0 - 0.8 * u)))
ck.kur("cokus")
disa_aktar("suiton_suijun", {})

if "--onizle" in sys.argv:
    sc = bpy.context.scene
    ob = {o.name: o for o in sc.objects}
    ob["kalkan"].location = (0, 2.0, 1.1)
    ob["top"].location = (-2.0, 1.0, 1.2)
    ob["yut"].location = (0.6, 2.2, 1.4)
    ob["cokus"].location = (3.5, 2.0, 0)

    def poz(t):
        for o in sc.objects:
            if o.type == 'MESH' and o.data.materials:
                sonum_ayarla(o, 0.0)
        if t is not None:
            ob["kalkan"].rotation_euler = (0, t * 6.0, 0)

    acilar = [("on", (0.5, 9.0, 2.0), (0.5, 1.5, 1.1), 40, None), ("yan", (8.0, 1.5, 2.0), (0.5, 1.5, 1.1), 40, None),
              ("omuz", (0.6, -4.0, 2.2), (0.3, 2.0, 1.1), 45, None), ("tepe", (0.5, 1.5, 12), (0.5, 1.5, 0), None, 7.0)]
    onizle_tam("suiton_suijun", {"kalkan": "W", "top": "W", "yut": "W", "cokus": "W"}, acilar, poz=poz,
               seridler=[("donus", 0.0, ((4.0, 7.0, 2.4), (0, 2, 1.1), 40, None))], olcek=(-1.2, 0.0, 0))
