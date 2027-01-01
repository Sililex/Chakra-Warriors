"""B-I2 Iwa tabakalı kaya kulesi C: 120 m yüksek kule (K3-K4 köprü ağının ana ayağı), yan omuzda düz sahanlık (ana zirve sivri/kırık), eski not: tepede ~r 5 m düz alan (gözetleme / kule).
Kaynak: refs/iwa/Iwagakure_no_Sato.png (kahverengi-gri, köşeli, yatay katmanlı sivri kayalar; tepelerine yapılar oturur),
Tsuchikage__guards.png (dik kaya yüzü dikey yarıklı). Sert tabakalar dışa çıkıntı (raf), yumuşaklar içe oyuk; ara ara
kırmızımsı bant (cw02 cities2: kırmızı yatay katman). Çarpışma = kendi şekli (tek -col mesh, raflar tırmanma tutamağı).
Orijin = taban merkezi (taban -4 m'ye gömülü)."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _iwa_kit as I

NAME = "iwa_rock_spire_c"
root, G = I.setup(NAME)
p = I.pal()
objs, shelf, sz = I.spire_cluster(root, "spire", 120.0, 22.0, 47, p, segs=14)
print("SHELF", tuple(round(x, 2) for x in shelf), round(sz, 2))
I.finish(root, NAME, None, view=(30, 10))
