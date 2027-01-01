"""Küçük şelale: 8 m düşüş, 3 m perde. Dere platodan (+Y) gelir, kayalık dudaktan dökülür, çanak havuza düşer,
havuz -Y yönündeki oluktan dere olarak çıkar (stream_rocks / river modüllerine bağlanır).
Kaynak: Naruto animesi şelaleleri — beyaz / açık camgöbeği dikey bantlı perde, dipte köpük halkası ve serpinti,
çevrede koyu ıslak kaya, üstte yosun.
Mantık: su kanaldan dudağa akar (kanal suyu -> perde aynı yükseklikte birleşir), dudak altı oyuk (şelale arkası),
perde suya girdiği yerde köpük kaynar, serpinti yukarı süzülür; ıslak kaya yalnız perde yanında ve su çizgisinde.
Çarpışma: uçurum + havuz zemini + kıyı taşları (-col); su / köpük / serpinti çarpışmasız.
  blender -b --python water_fall_s.py
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import asset_kit as K
import _water_kit as W

NAME = "water_fall_s"
s = 1.0
WL = -0.3
K.reset()
root = K.root(NAME)
M = W.Mats()
cl = W.Cliff([{'y': 0.0, 'z': 8.3, 'w': 3.0, 'rec': 1.0, 'cd': 0.8}], z0=-1.4, back=8.0, X=10.0, s=s, seed=3,
             wing=(2.8, 0.09), bulge=0.45, amp=1.15, step=0.5)
cl.pool_wl = WL
cl.build(root, M)
W.pool(root, M, "pool", cl, yc=-1.6, rx=5.2, ry=3.8, depth=1.3, wl=WL, X=10.0, y0=-9.0, y1=cl.back_end() + 3.0, s=s, outlet_w=1.4,
       step=0.45, seed=3, rocks=13)
W.channel_water(root, M, "channel_water", cl, 0, 8.0, 0.25, s)
W.bank_rocks(root, M, "lip_rock", cl, 0, 0.3, 6.5, 6, seed=8)
TH = 1.3
W.fall_sheet(root, M, "fall", cl, 0, -1.65, 1.65, WL - 0.3, TH, spread=0.14, ncol=10, nrow=16, fold=0.12, seed=1)
W.strands(root, M, "strand", cl, 0, [-1.9, 1.85], WL - 0.2, TH, 0.25, seed=5)
W.foam_ring(root, M, "foam", (0, -TH - 0.1, 0), 2.5, 1.7, WL, s, seed=2)
W.mist(root, M, "mist", (0, -TH - 0.2, WL), 2.6, 1.8, 3.2, s, n=4, seed=4)
W.lower_preview_ground(-2.0)
W.export_loop(root, NAME, M, closeups=(("close", (0, -1.5, 1.0), (4.5, -8.5, 2.2), 35),))
