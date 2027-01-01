# 040 Raiton: Ikazuchi Unagi v2 (Raiton rehberi kart 040, palet D): kamçıya dönüşen elektrik yılan balığı.
# Düz modellenir (baş ucu orijinde, beden -Y boyunca 26 m); oyun gölgelendiricisi her kare bedeni el → hedef eğrisine büker
# (arkadan dalga, uçta geniş yay, hedefi saran halkalar). Uzunluk boyunca halka sıklığı sabit, bölme yok (eğri zaten yumuşak).
# Parçalar: govde (koyu kapalı form: oval kısa baş, dar boyun, ince uzun beden), damar (sırt + iki yan kırık akım çizgisi),
# bas_damar (baş damarları + çene çizgisi), kopma (bağ çözülürken dışa kopan kısa lifler). Çıkış: godot/data/fx_raiton_ikazuchi_unagi.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r3140_yardim import *

basla(40)
BOY = 26.0


def kesit(s):
    """baştan uzaklık s (m) -> (rx, rz): oval kısa baş, dar boyun, ince beden; kuyruğa doğru yavaşça incelir"""
    if s < 0.05:
        k = (s / 0.05) ** 0.5
        return 0.04 + 0.03 * k, 0.03 + 0.025 * k
    if s < 0.36:                      # baş: oval, en geniş 0.2 m'de
        k = math.sin(math.pi * (s - 0.02) / 0.40)
        return 0.06 + 0.055 * k, 0.05 + 0.035 * k
    if s < 0.55:                      # boyun daralır
        k = (s - 0.36) / 0.19
        return 0.075 - 0.03 * k, 0.06 - 0.022 * k
    if s < 1.1:                       # beden kalınlaşır
        k = (s - 0.55) / 0.55
        return 0.045 + 0.015 * k, 0.038 + 0.012 * k
    k = min(1.0, (s - 1.1) / (BOY - 1.1))
    return 0.06 - 0.03 * k, 0.05 - 0.025 * k


# ---------------------------------------------------------------- gövde: halka halka, baş ucu kapalı
g = Y()
m = 12
ss = [0.0, 0.012, 0.03, 0.05]
while ss[-1] < 1.2:
    ss.append(ss[-1] + 0.04)
while ss[-1] < BOY:
    ss.append(ss[-1] + 0.12)
halka = []
for s in ss:
    rx, rz = kesit(s)
    hk = []
    for j in range(m):
        a = j / m * math.tau
        sirt = 0.8 if math.sin(a) > 0.5 else 0.3
        # alt çene çizgisi: başta yanlarda hafif çukur (ağız hattı)
        cuk = 1.0
        if 0.05 < s < 0.3 and abs(math.sin(a)) < 0.25:
            cuk = 0.9
        hk.append(g.nokta(V(math.cos(a) * rx * cuk, -s, math.sin(a) * rz), 0.5, sirt, 0.0, 1.0, (s / BOY, j / m)))
    halka.append(hk)
for i in range(len(ss) - 1):
    for j in range(m):
        g.F.append((halka[i][j], halka[i][(j + 1) % m], halka[i + 1][(j + 1) % m], halka[i + 1][j]))
uc = g.nokta(V(0, 0.012, 0), 0.5, 0.3, 0.0, 1.0, (0.0, 0.5))
for j in range(m):
    g.F.append((halka[0][(j + 1) % m], halka[0][j], uc))
ob = g.kur("govde", sert=True)

# ---------------------------------------------------------------- damar: sırtta kalın kırık çizgi + iki yanda ince (G düşük); s boyunca
rnd = random.Random(41)
d = Y()
for (aci, G, gen, kaba, ad_t) in ((math.pi / 2, 1.0, 0.03, 0.35, 1), (0.15, 0.35, 0.016, 0.5, 2), (math.pi - 0.15, 0.35, 0.016, 0.5, 3)):
    pts = []
    s = 0.45
    while s < BOY:
        rx, rz = kesit(s)
        sap = rnd.uniform(-kaba, kaba)
        a = aci + sap * 0.6
        pts.append(V(math.cos(a) * (rx + 0.006), -s, math.sin(a) * (rz + 0.006)))
        s += rnd.uniform(0.09, 0.16)
    d.ekle(kanal(pts, lambda u, g0=gen: g0, G=G, B=ad_t * 0.3, A=lambda u: 1.0, eksen=None))
d.kur("damar", sert=True)

# baş damarları: gözden buruna iki kısa çatal, ağız hattı, alında tek kırık
bd = Y()
for sx in (-1, 1):
    bd.ekle(kanal(simsek_yol(V(sx * 0.07, -0.36, 0.05), V(sx * 0.03, -0.03, 0.035), 3, 0.15, 50 + sx), lambda u: 0.018 * (1 - 0.6 * u) + 0.003, G=0.6, B=0.2))
    bd.ekle(kanal(simsek_yol(V(sx * 0.09, -0.30, -0.005), V(sx * 0.05, -0.04, -0.01), 3, 0.08, 60 + sx), lambda u: 0.012, G=0.4, B=0.5))
bd.ekle(kanal(simsek_yol(V(0, -0.5, 0.06), V(0, -0.08, 0.055), 3, 0.15, 70), lambda u: 0.022 * (1 - 0.5 * u) + 0.004, G=1.0, B=0.0))
bd.kur("bas_damar", sert=True)

# kopma: halkadan dışa kopan kısa lifler (oyunda hedefin çevresine konur, -Z ileri değil: yatay daire)
ko = Y()
for k in range(16):
    a = k / 16 * math.tau + rnd.uniform(-0.15, 0.15)
    p0 = V(math.cos(a) * 0.42, math.sin(a) * 0.42, rnd.uniform(-0.25, 0.25))
    p1 = p0 + V(math.cos(a), math.sin(a), rnd.uniform(-0.4, 0.6)).normalized() * rnd.uniform(0.35, 0.8)
    ko.ekle(kanal(simsek_yol(p0, p1, 3, 0.3, 80 + k), lambda u: 0.03 * (1 - 0.8 * u) + 0.004, G=0.6 if k % 4 == 0 else 0.2, B=rnd.random()))
ko.kur("kopma", sert=True)

disa_aktar("raiton_ikazuchi_unagi")

if "--onizle" in sys.argv:
    # önizleme: düz bedeni kısa bir yaya bük (Blender'da yalnız görünüş için)
    for ad in ("govde", "damar", "bas_damar"):
        o = bpy.data.objects[ad]
        for vx in o.data.vertices:
            s = -vx.co.y
            if s > 3.0:
                vx.co = V(0, -3.0, 0) + (vx.co - V(0, -s, 0)) * 0.0 + V(0, -3.0 - (s - 3.0) * 0.0, 0)
            else:
                a = s / 3.0 * 2.2
                c = V(math.sin(a) * 0.9, -s * 0.55, (1 - math.cos(a)) * 0.0)
                vx.co = c + V(vx.co.x, 0, vx.co.z)
    G3 = ["2C78C8", "15468C", "0A2048"]
    onizle_r("raiton_ikazuchi_unagi", simsek={"damar": "D", "bas_damar": "D", "kopma": "D"}, govde={"govde": G3},
             yerlesim={"kopma": V(3, 0, 0)},
             acilar=[("ust", (0.8, -0.8, 6), (0.8, -0.8, 0), 3.6), ("bas", (1.2, 0.5, 0.6), (0.0, -0.2, 0.0), 0.9)])
