# Fūton rehberi kart 052 · Senpō: Fūton Rasenshuriken — uçuşta büyüyen sennin diski (palet R + sennin turuncusu).
# Disk Blender XY düzleminde (oyunda yatay, mermi yönüne 0.5 rad eğik), +Y = uçuş yönü. 1.0 ölçekte çap ~2.9 m.
#   cekirdek : dolu chakra kütlesi (bantlı); üç farklı eğim düzleminde açık akış kuşakları (B tonu kuşaklarda yüksek)
#   kanat    : dört kanat; önder kenar uzun ve keskin (tek ön kenar), arka kenar basamaklı / parçalı, kökten uca incelir
#   cevre    : kısa kesintili çevre çizgileri (yüksek hızda tek tek kanat kaybolunca okunan halka)
#   sennin   : üç turuncu doğa sarmalı (hazırlıkta avuç / baş üstü çevresinde içe sarar, uçuşta diski izler)
#   kure     : temas: üç eğik düzlemde dönen ince kesik yaylarından oluşan küre (dolu kubbe değil, arası boş)
#   katman   : temas: dikey açılan altı kesik katman (yere dik hilaller)
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/futon/v2")
from f51_yardim import *   # noqa
import math, random
from mathutils import Vector, Matrix

ID = "senpo_futon_rasenshuriken"
basla(52)

# --- cekirdek: hafif yassı küre, üç eğik kuşak
y = Yap()
m, nn = 24, 14
R0 = 0.33
eks = [Vector((0, 0, 1)), Vector((0.8, 0, 0.6)).normalized(), Vector((-0.4, 0.75, 0.5)).normalized()]
hal = []
for i in range(nn + 1):
    th = i / nn * math.pi
    s = []
    for j in range(m):
        ph = j / m * math.tau
        d = Vector((math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph), math.cos(th)))
        kus = max(max(0.0, 1.0 - abs(d.dot(e)) / 0.16) for e in eks)
        r = R0 * (1.0 + 0.05 * kus) * (1.0 - 0.12 * d.z * d.z)
        s.append(y.nokta(d * r, 0.0, (j / m), 0.55 + 0.4 * kus, (j / m, i / nn)))
    hal.append(s)
for i in range(nn):
    for j in range(m):
        y.F.append((hal[i][j], hal[i][(j + 1) % m], hal[i + 1][(j + 1) % m], hal[i + 1][j]))
kur(y, "cekirdek")

# --- kanat: dört kanat, dönüş yönü +açı; kanat geriye (dönüşün tersine) süpürülür
ks = []
for q in range(4):
    a0 = q * math.tau / 4
    yol = []
    for i in range(30):
        u = i / 29
        a = a0 - u * 1.25
        r = 0.36 + 1.12 * u
        yol.append(Vector((math.cos(a) * r, math.sin(a) * r, 0.03 * math.sin(u * 3.1) * (1 if q % 2 else -1))))
    def gen(u, q=q):
        bas = 0.62 * (1.0 - u) ** 0.8 + 0.05
        # arka kenar basamaklı: dişler
        dis = 0.78 + 0.22 * (1.0 if (int(u * 9 + q) % 2) else 0.0) * (0.3 + u)
        return bas * dis
    # genişlik yönü: disk düzleminde, dönüş yönüne (ön kenar dışa-öne)
    yonf = lambda i, u, t, yol=yol: Vector((0, 0, 1)).cross(t).normalized() * -1.0
    ks.append(serit(yol, gen, yon=yonf, kal=0.035, G=1.0, B=q * 0.25, A=lambda u: 1.0 - 0.6 * u, tek=True))
kur(birlestir(*ks), "kanat")

# --- cevre: kısa kesik çizgiler (12 parça)
cs = []
for q in range(12):
    a0 = q * math.tau / 12 + random.uniform(-0.1, 0.1)
    yol = [Vector((math.cos(a0 + u * 0.32) * 1.52, math.sin(a0 + u * 0.32) * 1.52, 0.02 * math.sin(q))) for u in [k / 9 for k in range(10)]]
    cs.append(serit(yol, lambda u: 0.12 * (1.0 - 0.5 * u) + 0.015, yon=lambda i, u, t: Vector((0, 0, 1)), kal=0.01, G=0.8, B=q / 12, tek=False))
kur(birlestir(*cs), "cevre")

# --- sennin: üç turuncu sarmal (r 1.9 → 0.35, içe sarar), uçuşta diskin çevresinde
ss = []
for q in range(3):
    yol = []
    for i in range(36):
        u = i / 35
        a = q * math.tau / 3 + u * math.tau * 1.15
        r = 1.95 - 1.6 * u ** 0.8
        yol.append(Vector((math.cos(a) * r, math.sin(a) * r, 0.5 * math.sin(u * math.pi * 2 + q) * (1 - u))))
    ss.append(serit(yol, lambda u: 0.24 * (1.0 - 0.55 * u) + 0.03, yon=lambda i, u, t: Vector((0, 0, 1)), kal=0.02, G=1.0, B=q / 3,
                    A=lambda u: 0.6 + 0.4 * u, tek=False))
kur(birlestir(*ss), "sennin")

# --- kure: üç eğik düzlemde yay parçaları (birim yarıçap)
ku = []
for e_i, e in enumerate([Vector((0, 0, 1)), Vector((1, 0, 0.35)).normalized(), Vector((-0.5, 0.85, 0.3)).normalized()]):
    x = e.cross(Vector((0, 1, 0)) if abs(e.y) < 0.9 else Vector((1, 0, 0))).normalized()
    z = e.cross(x).normalized()
    for q in range(5):
        a0 = q * math.tau / 5 + e_i * 0.4
        yol = []
        for i in range(12):
            u = i / 11
            a = a0 + u * 0.95
            yol.append((x * math.cos(a) + z * math.sin(a)) * (1.0 + 0.03 * math.sin(u * 7)))
        ku.append(serit(yol, lambda u: 0.11 * (1.0 - 0.7 * u) + 0.02, yon=lambda i, u, t, e=e: e, kal=0.015, G=1.0, B=(q + e_i) / 8,
                        A=lambda u: 1.0 - 0.6 * u, tek=True))
kur(birlestir(*ku), "kure")

# --- katman: dikey hilaller (yerel merkez, birim boy)
kt = []
for q in range(6):
    a = q * math.tau / 6
    d = Vector((math.cos(a), math.sin(a), 0))
    yol = []
    for i in range(20):
        u = i / 19
        yol.append(d * (0.25 + 0.75 * math.sin(u * math.pi * 0.9)) + Vector((0, 0, -0.35 + 1.35 * u)))
    kt.append(serit(yol, lambda u: 0.22 * math.sin(math.pi * min(1, u * 1.1)) + 0.02, yon=lambda i, u, t, d=d: d.cross(Vector((0, 0, 1))),
                    kal=0.02, G=1.0, B=q / 6, A=lambda u: 1.0 - 0.5 * u, tek=True))
kur(birlestir(*kt), "katman")

disa_aktar(ID)

if "--onizle" in sys.argv:
    R6 = ["236AA3", "65CCED", "E0FCFF"]
    for ad, p in {"kure": (5, 0, 0), "katman": (9, 0, 0)}.items():
        bpy.data.objects[ad].location = p
    onizle3(ID, {"cekirdek": R6, "kanat": R6, "cevre": R6, "sennin": ["8A4A1E", "F6AA55", "FFE9C8"], "kure": R6, "katman": R6},
            [("ust", (4.5, 0, 20), (4.5, 0, 0), 12.5), ("capraz", (-2, -8, 5), (3.5, 0, 0), 11.0), ("yakin", (0, -4, 3.5), (0, 0, 0), 4.2)],
            zemin=-1.5, kutle_adlari=("cekirdek",))
