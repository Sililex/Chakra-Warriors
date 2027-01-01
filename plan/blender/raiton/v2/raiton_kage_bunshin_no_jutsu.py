# 034 Raiton: Kage Bunshin no Jutsu v2 (Raiton rehberi kart 034, palet E): dokunulduğunda boşalan gölge klon.
# inis: klonun yerine gökten inen tek yıldırım (10 m); eklem: eklemlerde ara sıra görünen çok ince ışık (küçük kırık yıldız);
# bosal: klon çözülürken gövde boyunca dikine boşalma + yere yatan dış kollar; kopru: temas noktasından saldırgana atlayan tek kısa
# köprü (birim boy, -Z ileri). Çıkış: godot/data/fx_raiton_kage_bunshin_no_jutsu.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r3140_yardim import *

basla(34)
rnd = random.Random(34)
i = Y()
om = simsek_yol(V(0, 0, 10.0), V(0, 0, 0), 5, 0.1, 340)
i.ekle(kanal(om, lambda u: 0.12 * (0.5 + 0.5 * u), G=1.0, B=0.0))
i.ekle(dallar(om, 5, 1.5, 0.3, G=0.35, gen0=0.05, tohum=341, alt_dal=1))
i.kur("inis", sert=True)
e = Y()
for k in range(5):
    a = rnd.uniform(0, math.tau); b = rnd.uniform(-1, 1)
    e.ekle(kanal(simsek_yol(V(0, 0, 0), V(math.cos(a) * 0.12, math.sin(a) * 0.12, b * 0.1), 2, 0.3, 350 + k), lambda u: 0.006 * (1 - 0.6 * u) + 0.0015, G=0.1, B=rnd.random()))
e.kur("eklem", sert=True)
b = Y()
dik = simsek_yol(V(0, 0, 0.1), V(0, 0, 2.2), 4, 0.15, 360)
b.ekle(kanal(dik, lambda u: 0.08 * (1 - 0.5 * u), G=1.0, B=0.0))
b.ekle(dallar(dik, 6, 0.7, 0.35, G=0.45, gen0=0.04, tohum=361, alt_dal=1))
for k in range(6):
    a = k / 6 * math.tau + rnd.uniform(-0.3, 0.3)
    yol = simsek_yol(V(0, 0, 0.04), V(math.cos(a), math.sin(a), 0) * rnd.uniform(2.0, 3.2) + V(0, 0, 0.04), 4, 0.25, 370 + k, yan=V(0, 0, 1))
    b.ekle(kanal([V(p.x, p.y, 0.04) for p in yol], lambda u: 0.06 * (1 - 0.75 * u) + 0.005, G=0.7, B=k / 6))
b.kur("bosal", sert=True)
k = Y()
k.ekle(kanal(simsek_yol(V(0, 0, 0), V(0, 1, 0), 4, 0.12, 380), lambda u: 0.05 * (1 - 0.4 * u), G=1.0, B=0.0))
k.kur("kopru", sert=True)
disa_aktar("raiton_kage_bunshin_no_jutsu", {"yanik": (256, lichtenberg(256, 34, kol=7, dal=3))})
if "--onizle" in sys.argv:
    onizle_sira("raiton_kage_bunshin_no_jutsu", "E", yukseklik=1.5)
