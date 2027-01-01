# 036 Raiton: Kangekiha v2 (Raiton rehberi kart 036, palet E): geniş ve alçak elektrik cephesi.
# cephe: yarıçapı 1 m, ±30° yelpaze yayı boyunca alçak kırık ön çizgi (oyun yarıçapı 2 → 18 m büyütür; kalınlık sabit kalsın diye
# ölçek x/z'de, y'de değil; bu yüzden cephe ve art yalnız dik şerit: yatay genişlik ölçekle şişmez). art: cephenin arkasında kalan seyrek ince iz lifleri; catal: temas yerinde yükselen kısa dik çatallar;
# el: iki avuç arasından yana açılan yatay damarlar. Çıkış: godot/data/fx_raiton_kangekiha.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r3140_yardim import *

basla(36)
rnd = random.Random(36)
Y30 = math.radians(30)
def yay(r, n, kaba, tohum, z=0.0, a0=-Y30, a1=Y30):
    pts = []
    rr = random.Random(tohum)
    for i in range(n + 1):
        a = a0 + (a1 - a0) * i / n
        q = r * (1 + rr.uniform(-kaba, kaba))
        pts.append(V(math.sin(a) * q, math.cos(a) * q, z + rr.uniform(-0.12, 0.12)))
    return pts
c = Y()   # ön çizgi: yatay yayda kırık (oyunda ölçek r ile büyür; dikey kırıklar m cinsinden sabit)
c.ekle(kanal(yay(1.0, 40, 0.025, 1, 0.0), lambda u: 0.09, G=1.0, B=0.0, eksen=V(0, 0, 1), R=(0.0, 1.0), kollar=1))
c.ekle(kanal(yay(0.985, 34, 0.03, 2, 0.45, -Y30 * 0.85, Y30 * 0.85), lambda u: 0.05, G=0.5, B=0.3, eksen=V(0, 0, 1), kollar=1))
c.ekle(kanal(yay(0.99, 30, 0.035, 3, -0.3, -Y30 * 0.95, Y30 * 0.9), lambda u: 0.035, G=0.3, B=0.6, eksen=V(0, 0, 1), kollar=1))
c.kur("cephe", sert=True)
a = Y()   # art iz: cepheden geriye uzanan seyrek ince lifler (yarıçapa göre 0.75..1)
for k in range(14):
    an = rnd.uniform(-Y30, Y30)
    p0 = V(math.sin(an), math.cos(an), rnd.uniform(-0.2, 0.3))
    p1 = p0 * 0.72 + V(rnd.uniform(-0.03, 0.03), 0, rnd.uniform(-0.2, 0.2))
    a.ekle(kanal(simsek_yol(p0, p1, 3, 0.15, 360 + k), lambda u: 0.03 * (1 - 0.7 * u) + 0.004, G=0.15, B=rnd.random(), eksen=V(0, 0, 1), kollar=1))
a.kur("art", sert=True)
f = Y()   # dik çatallar (1.6 m)
for k in range(3):
    p1 = V(rnd.uniform(-0.3, 0.3), rnd.uniform(-0.3, 0.3), 1.6)
    om = simsek_yol(V(0, 0, 0), p1, 4, 0.2, 370 + k)
    f.ekle(kanal(om, lambda u: 0.06 * (1 - 0.7 * u) + 0.006, G=1.0 if k == 0 else 0.45, B=k / 3))
    f.ekle(dallar(om, 2, 0.4, 0.3, G=0.2, gen0=0.025, tohum=380 + k))
f.kur("catal", sert=True)
e = Y()   # ellerin arasından yana açılan yatay damarlar
for sx in (-1, 1):
    for k in range(3):
        e.ekle(kanal(simsek_yol(V(0, 0, 0), V(sx * rnd.uniform(0.6, 0.9), rnd.uniform(0.0, 0.2), (k - 1) * 0.12), 3, 0.2, 390 + k + sx * 5),
                     lambda u: 0.025 * (1 - 0.6 * u) + 0.004, G=0.8 if k == 1 else 0.3, B=rnd.random()))
e.kur("el", sert=True)
disa_aktar("raiton_kangekiha", {"yanik": (256, lichtenberg(256, 36, kol=5, dal=2, uzun=0.45))})
if "--onizle" in sys.argv:
    onizle_sira("raiton_kangekiha", "E", yukseklik=0.5)
