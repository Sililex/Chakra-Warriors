# 038 Jigokuzuki: Ippon Nukite v2 (Raiton rehberi kart 038, palet A): tek işaret parmağına sıkışmış mızrak ucu.
# igne: tek ince beyaz odak (önkol ekseninde 0.55 m iğne) + çevresine sarılan kılcal teller (sarmal, ince lif);
# delis: çarpışmada ucu izleyen, öne taşan delme çizgisi (3 m, kökte dar çentik); cizgi: atılış izi (birim boy, dünyada kalır).
# Çıkış: godot/data/fx_jigokuzuki_ippon_nukite.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r3140_yardim import *

basla(38)
rnd = random.Random(38)
g = Y()
g.ekle(kanal([V(0, 0, 0), V(0, 0.55, 0)], lambda u: 0.03 * (1 - u) ** 0.6 + 0.003, G=1.0, B=0.0))
for k in range(4):
    pts = []
    a0 = k / 4 * math.tau
    for i in range(31):
        u = i / 30
        a = a0 + u * math.tau * 3.0
        r = 0.045 * (1 - u) + 0.008
        pts.append(V(math.cos(a) * r + rnd.uniform(-0.004, 0.004), u * 0.6, math.sin(a) * r))
    g.ekle(kanal(pts, lambda u: 0.008, G=0.0, B=k / 4))
g.kur("igne", sert=True)
d = Y()
om = [V(0, 0, 0), V(0, 3.0, 0)]
d.ekle(kanal(om, lambda u: 0.06 * (1 - u) ** 0.5 + 0.004, G=1.0, B=0.0))
for k in range(5):
    p0 = V(0, rnd.uniform(0.0, 0.6), 0)
    a = rnd.uniform(0, math.tau)
    d.ekle(kanal(simsek_yol(p0, p0 + V(math.cos(a) * 0.35, rnd.uniform(0.3, 0.9), math.sin(a) * 0.35), 3, 0.25, 380 + k), lambda u: 0.02 * (1 - 0.8 * u) + 0.003, G=0.3, B=k / 5))
d.kur("delis", sert=True)
c = Y()
c.ekle(kanal([V(0, 0, 0), V(0, 1, 0)], lambda u: 0.016, G=0.9, B=0.0, A=lambda u: 0.2 + 0.8 * u))
c.kur("cizgi", sert=True)
disa_aktar("jigokuzuki_ippon_nukite")
if "--onizle" in sys.argv:
    onizle_sira("jigokuzuki_ippon_nukite", "A", yukseklik=0.5)
