# 033 Raiton: Shiden v2 (Raiton rehberi kart 033, palet V): uzun menzilli mor şimşek akımı.
# Kanal 4 m'lik dört ayrı kırık parçadan döşenir (mesafe kısalınca parça sayısı azalır, damarlar sıkışmaz); parça uçları eksende buluşur.
# lif: ana kanalın çevresinde ileri süzülen ince pembe lifler; topla: parmaklardan avuç önüne yürüyen leylak damarlar;
# tarama: hedef yüzeyini tarayan mor yan kollar (yarım küre). Çıkış: godot/data/fx_raiton_shiden.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r3140_yardim import *

basla(33)
rnd = random.Random(33)
for k in range(4):   # geniş kırılan ana kanal: büyük kırık + birkaç kısa çatal
    p = Y()
    om = simsek_yol(V(0, 0, 0), V(0, 4, 0), 4, 0.16, 330 + k)
    p.ekle(kanal(om, lambda u: 0.14 - 0.02 * math.sin(u * math.pi), G=1.0, B=k * 0.25))
    p.ekle(dallar(om, 3, 0.9, 0.35, G=0.4, gen0=0.06, tohum=340 + k, aralik=(0.15, 0.85)))
    p.kur("parca%d" % k, sert=True)
lf = Y()
for k in range(6):   # ana kanalı saran ince lifler (sarmal + kırık)
    pts = []
    a0 = rnd.uniform(0, math.tau)
    for i in range(25):
        u = i / 24
        a = a0 + u * math.tau * rnd.uniform(0.6, 1.2)
        r = 0.18 + 0.08 * math.sin(u * 9 + k)
        pts.append(V(math.cos(a) * r + rnd.uniform(-0.03, 0.03), u * 4.0, math.sin(a) * r + rnd.uniform(-0.03, 0.03)))
    lf.ekle(kanal(pts, lambda u: 0.022, G=0.0, B=rnd.random()))
lf.kur("lif", sert=True)
tp = Y()
for k in range(5):   # beş parmak ucundan avuç önündeki odağa
    x = (k - 2) * 0.03
    p0 = V(x, -0.02, 0.06 + 0.01 * abs(k - 2))
    tp.ekle(kanal(simsek_yol(p0, V(0, 0.16, 0.0), 2, 0.25, 350 + k), lambda u: 0.012 * (0.5 + 0.5 * u) + 0.002, G=0.5, B=k / 5))
for k in range(7):
    a = k / 7 * math.tau
    tp.ekle(kanal(simsek_yol(V(math.cos(a) * 0.12, 0.16, math.sin(a) * 0.12), V(0, 0.18, 0), 2, 0.3, 360 + k), lambda u: 0.008, G=0.1, B=rnd.random()))
tp.kur("topla", sert=True)
ta = Y()
for k in range(9):   # yarım küre üzerinde geriye (gelişe karşı) tarayan kollar
    a = k / 9 * math.tau + rnd.uniform(-0.2, 0.2)
    pts = []
    for i in range(9):
        e = i / 8 * 1.3
        r = 0.55
        pts.append(V(math.cos(a + 0.1 * i) * math.sin(e) * r, -math.cos(e) * r + 0.55, math.sin(a + 0.1 * i) * math.sin(e) * r))
    pts = simsek_yol(pts[0], pts[-1], 0, 0, 0) if False else pts
    ta.ekle(kanal([p + V(rnd.uniform(-0.03, 0.03), 0, rnd.uniform(-0.03, 0.03)) for p in pts], lambda u: 0.05 * (1 - 0.8 * u) + 0.005, G=0.6 if k % 3 == 0 else 0.3, B=k / 9))
ta.kur("tarama", sert=True)
disa_aktar("raiton_shiden", {"yanik": (256, lichtenberg(256, 33, kol=6, dal=3, koyu=(0.07, 0.03, 0.1), kenar=(0.22, 0.14, 0.3)))})
if "--onizle" in sys.argv:
    onizle_sira("raiton_shiden", "V")
