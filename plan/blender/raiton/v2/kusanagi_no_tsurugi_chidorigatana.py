# 039 Kusanagi no Tsurugi: Chidorigatana v2 (Raiton rehberi kart 039, palet J): metal kenarında sürekli Chidori akımı.
# kilic: kabzadan (0) balçağa (0.21) geçen akım + ağız boyunca düz çizgi (0.21 → 1.08, oyundaki Kusanagi ölçüsü) + sırtta gezinen
# küçük dallar (çelik boyu uzatılmaz); itis: hamlede kılıç ucundan öne fışkıran dar akım (birim boy; oyun 7.5 m'ye gerer);
# centik: gerçek temas yerinde ince elektrik çentiği. Çıkış: godot/data/fx_kusanagi_no_tsurugi_chidorigatana.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r3140_yardim import *

basla(39)
rnd = random.Random(39)
k = Y()
k.ekle(kanal(simsek_yol(V(0, 0.0, 0), V(0, 0.21, 0), 2, 0.2, 390), lambda u: 0.012, G=0.6, B=0.0, R=(0.0, 0.2)))
k.ekle(kanal([V(0, 0.21, -0.012), V(0, 1.08, -0.006)], lambda u: 0.01, G=1.0, B=0.1, R=(0.2, 1.0), kollar=2))
sirt = [V(0, 0.21 + 0.87 * i / 24, 0.014 + rnd.uniform(-0.006, 0.01)) for i in range(25)]
k.ekle(kanal(sirt, lambda u: 0.009, G=0.4, B=0.4, R=(0.2, 1.0)))
for i in range(7):
    y0 = 0.28 + i * 0.11
    p0 = V(0, y0, 0.016)
    k.ekle(kanal(simsek_yol(p0, p0 + V(rnd.uniform(-0.05, 0.05), rnd.uniform(0.02, 0.08), rnd.uniform(0.04, 0.09)), 2, 0.35, 391 + i), lambda u: 0.007, G=0.0, B=rnd.random(), R=(0.2 + i * 0.1, 0.3 + i * 0.1)))
k.kur("kilic", sert=True)
t = Y()
om = simsek_yol(V(0, 0, 0), V(0, 1, 0), 4, 0.03, 395)
t.ekle(kanal(om, lambda u: 0.012 * (1 - 0.5 * u) + 0.002, G=1.0, B=0.0, kollar=2))
t.kur("itis", sert=True)
c = Y()
c.ekle(kanal([V(-0.18, 0, 0.0), V(0, 0, 0.02), V(0.18, 0, 0.0)], lambda u: 0.03 * math.sin(math.pi * u) + 0.004, G=1.0, B=0.0))
for s in (-1, 1):
    c.ekle(kanal(simsek_yol(V(0, 0, 0.02), V(s * 0.12, -0.08, 0.2), 2, 0.3, 396 + s), lambda u: 0.015 * (1 - u) + 0.003, G=0.4, B=0.5))
c.kur("centik", sert=True)
disa_aktar("kusanagi_no_tsurugi_chidorigatana")
if "--onizle" in sys.argv:
    onizle_sira("kusanagi_no_tsurugi_chidorigatana", "J", yukseklik=0.5)
