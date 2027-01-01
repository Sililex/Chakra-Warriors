# 032 Raiton: Raigen Raikōchū v2 (Raiton rehberi kart 032, palet F): sahte yıldırım arkasında çift görüntü.
# mercek: el önünde açılan küçük ışık merceği (iç içe keskin halkalar + 6 kısa ışın; -Z ileri bakar);
# sahte: yapanın yanında gökten inen soluk çift konturlu sahte yıldırım (iki paralel kırık hat, 9 m);
# goz: her hedefe özel görüş katmanı: göz hizasında yatay soluk yay demeti (iki kopya kayık durur, çözülünce birleşir).
# Çıkış: godot/data/fx_raiton_raigen_raikochu.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r3140_yardim import *

basla(32)
rnd = random.Random(32)
m = Y()
for k, r in enumerate((0.09, 0.17, 0.26)):
    m.ekle(kanal(halka_yol(V(0, 0, 0), r, 24 + 6 * k, 0.03, 320 + k, eksen="y"), lambda u, k=k: 0.03 - 0.008 * k, G=1.0 - 0.3 * k, B=k * 0.3))
for k in range(6):
    a = k / 6 * math.tau
    m.ekle(kanal([V(math.cos(a) * 0.29, 0, math.sin(a) * 0.29), V(math.cos(a) * 0.5, 0, math.sin(a) * 0.5)], lambda u: 0.02 * (1 - u) + 0.003, G=0.4, B=0.6))
m.kur("mercek", sert=True)
s = Y()
om = simsek_yol(V(0, 0, 9.0), V(0, 0, 0), 5, 0.12, 330)
s.ekle(kanal(om, lambda u: 0.09 * (0.6 + 0.4 * u), G=1.0, B=0.0))
s.ekle(kanal([p + V(0.16, 0.05, 0) for p in om], lambda u: 0.035, G=0.3, B=0.5))   # ikinci soluk kontur, yarım adım kayık
s.ekle(dallar(om, 5, 1.4, 0.3, G=0.3, gen0=0.04, tohum=331))
s.kur("sahte", sert=True)
g = Y()
for k in range(5):
    a0 = rnd.uniform(-0.5, 0.5)
    pts = halka_yol(V(0, 0, 0), 0.32 + 0.04 * k, 22, 0.05, 340 + k, z=(k - 2) * 0.035, aci0=a0 - 1.3, aci1=a0 + 1.3)
    g.ekle(kanal(pts, lambda u: 0.022 * math.sin(math.pi * u) + 0.003, G=0.6 if k == 2 else 0.2, B=k / 5))
g.kur("goz", sert=True)
disa_aktar("raiton_raigen_raikochu")
if "--onizle" in sys.argv:
    onizle_sira("raiton_raigen_raikochu", "F", yukseklik=1.0)
