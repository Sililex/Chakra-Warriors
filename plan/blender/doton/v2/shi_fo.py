# Shī Fō (C4 Karura) v2 (Doton rehberi kart 079, palet K): kullananın önünde şişen soluk dev kil kopya; kenarlarından LİF LİF ayrılıp
# gözle zor görülen zerre bulutuna dağılır. Parçalar: dev (insan biçimli soluk kil dev, boy 2 m, taban orijinde, ileri +Y).
# A kanalı = çözülme sırası: uzuv uçları ve dış kenar önce, gövde ekseni en son; dikey lif gürültüsü (A'da ince dikey şeritler) çözülmeyi
# lif lif yapar. Zerreler ve kurbandaki pullar oyunda tekniğin kendi ince parçacıklarıyla.
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kil_yardim import *

basla(79)
ID = "shi_fo"
el = [
    elips((0, 0, 1.12), 0.22, (1.0, 0.75, 1.5)),        # gövde
    elips((0, 0, 0.8), 0.2, (1.1, 0.8, 0.8)),           # kalça
    top((0, 0.02, 1.68), 0.16),                         # baş
    elips((0, -0.06, 1.72), 0.15, (1.0, 1.0, 0.8)),     # saç topuzu / ense
    caps((0.0, 0.0, 1.45), (0.0, 0.0, 1.55), 0.07),     # boyun
    caps((0.24, 0, 1.38), (0.52, 0.06, 1.05), 0.075),   # sağ kol (yana açık)
    caps((0.52, 0.06, 1.05), (0.72, 0.2, 0.8), 0.065),
    top((0.75, 0.22, 0.76), 0.08),
    caps((-0.24, 0, 1.38), (-0.52, 0.06, 1.05), 0.075),
    caps((-0.52, 0.06, 1.05), (-0.72, 0.2, 0.8), 0.065),
    top((-0.75, 0.22, 0.76), 0.08),
    caps((0.12, 0, 0.7), (0.16, 0.04, 0.36), 0.09),     # bacaklar
    caps((0.16, 0.04, 0.36), (0.17, 0.0, 0.05), 0.075),
    caps((-0.12, 0, 0.7), (-0.16, 0.04, 0.36), 0.09),
    caps((-0.16, 0.04, 0.36), (-0.17, 0.0, 0.05), 0.075),
]


def dev_renk(co, no):
    eksen = math.hypot(co.x, co.y * 1.3)
    uc = min(1.0, eksen / 0.8 + max(0.0, co.z - 1.6) * 1.5 + max(0.0, 0.5 - co.z) * 0.6)
    lif = noise.noise(Vector((co.x * 14.0, co.y * 14.0, co.z * 1.2)))          # dikey lifler
    a = 1.0 - uc * 0.8 + 0.22 * lif
    r = 1.0 - 0.45 * max(0.0, -no.z) ** 2
    return (r, 0.2, 0.5 + 0.5 * lif, max(0.02, min(1.0, a)))


mb("dev", el, res=0.035, colfn=dev_renk, azalt_oran=0.14)
disa_aktar(ID, {})
if "--onizle" in sys.argv:
    onizle_isik(ID, varsayilan="K", acilar=[("on", (0, 6, 1.0), (0, 0, 1.0), 2.4), ("capraz", (-4, 4, 2.5), (0, 0, 1.0), 2.4)])
