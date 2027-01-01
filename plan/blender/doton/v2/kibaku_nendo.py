# Kibaku Nendo v2 (Doton rehberi kart 081, palet K): avuçta hareket kazanan küçük kil kuşlar (kırlangıç biçimi, ince uzun kanat,
# çatal kuyruk; Shī Wan'ın tombul serçesi değil). Parçalar (dönme noktası orijinde): govde (ileri +Y), kanat_r / kanat_s (kök orijinde,
# iki boğumlu: dirsekte geri kırık), avuc (avuç kıvrımından çıkan kil topağı: kıvrık dil), pat (kanat açıklığında yassı kabaran top),
# tuy0-1 (süzülen kil tüyü), duman.
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kil_yardim import *

basla(81)
ID = "kibaku_nendo"
kr = kil_renk(alt_koyu=0.35, tohum=7.0)
mb("govde", [
    elips((0, 0.02, 0), 0.11, (0.85, 1.9, 0.8)),            # ince gövde
    top((0, 0.22, 0.04), 0.085),                            # baş
    elips((0, 0.32, 0.03), 0.03, (0.5, 1.5, 0.45)),         # sivri gaga
    caps((0.0, -0.18, 0.02), (0.08, -0.44, 0.04), 0.03),    # çatal kuyruk sağ
    caps((0.0, -0.18, 0.02), (-0.08, -0.44, 0.04), 0.03),   # çatal kuyruk sol
], res=0.02, colfn=kr, azalt_oran=0.08)
kn = mb("kanat_r", [elips((0.04 + 0.07 * i, -0.006 * i * i, 0), 0.075 - 0.004 * i, (1.3, 1.0 - 0.06 * i, 0.24), k=4.0) for i in range(8)],
        res=0.016, colfn=kil_renk(alt_koyu=0.3, tohum=8.0), azalt_oran=0.12)
ayna_x_ob(kn, "kanat_s")
# avuç kıvrımından çıkan kil: kısa kıvrık dil + topak (ilk evresi)
mb("avuc", [top((0, 0, 0), 0.08), elips((0.02, 0.06, 0.05), 0.05, (0.8, 1.4, 0.7)), top((0.0, 0.11, 0.1), 0.04)],
   res=0.015, colfn=kil_renk(alt_koyu=0.3, tohum=9.0), azalt_oran=0.12)
# kanat açıklığında yassı patlama (X boyunca uzun)
patlama("pat", 1.0, loblar=11, basik=(1.7, 0.75, 0.7), tohum=12, lob_d=(0.6, 1.0), azalt_oran=0.16)
for i in range(2):
    mb("tuy%d" % i, [elips((0, 0, 0), 0.06, (0.5, 1.8, 0.12)), elips((0, 0.08 + 0.02 * i, 0.01), 0.035, (0.45, 1.4, 0.1))],
       res=0.012, colfn=kil_renk(alt_koyu=0.2, tohum=10.0 + i), azalt_oran=0.15)
mb("duman", [top((0, 0, 0), 0.5), top((0.4, 0.0, 0.15), 0.38), top((-0.42, 0.05, 0.1), 0.36), top((0.1, 0.1, 0.45), 0.33), top((-0.15, -0.1, 0.4), 0.3)],
   res=0.09, colfn=lambda co, no: (0.8 + 0.2 * no.z, 0.2, 0.5, max(0.05, min(1.0, 0.4 + co.z * 0.6 + 0.3 * noise.noise(co * 3)))), azalt_oran=0.08)

disa_aktar(ID, {"kurum": kurum_dokusu(96, 11, koyu=0.06, ic=0.5, isin=4)})
if "--onizle" in sys.argv:
    onizle_isik(ID, renkler={"pat": "PAT", "duman": "DUMAN"}, varsayilan="K",
                yerlesim={"govde": (0, 0, 0), "kanat_r": (0.08, 0, 0.03), "kanat_s": (-0.08, 0, 0.03), "avuc": (-1.0, 0, 0),
                          "tuy0": (0.8, 0, 0), "tuy1": (1.0, 0, 0), "pat": (-3.0, 1.5, 0.3), "duman": (3.0, 1.5, 0.3)},
                acilar=[("capraz", (-2.4, 3, 2.2), (0.0, 0, 0.0), 2.6), ("ust", (0.0, -0.3, 6), (0.0, 0, 0), 2.6), ("genel", (-3, 6, 3), (0, 0, 0.2), 8.0)])
