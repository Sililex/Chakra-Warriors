"""Orta şelale: 30 m düşüş, 10 m perde, öne kavisli dudak; dudağın ortasındaki kaya suyu ikiye böler (iki perde + aradan
görünen ıslak kaya). Kaynak: Naruto animesi orman şelaleleri (beyaz / açık camgöbeği dikey bantlı perde, dipte köpük
kaynaması ve serpinti, çevrede koyu ıslak kaya, üstte yosun).
Mantık: dere platodan (+Y) gelir, bölücü kaya akışın ortasında, iki perde aynı havuza düşer; köpük ve serpinti
çarpma yerinde; havuz -Y yönündeki oluktan dere olarak çıkar. Çarpışma: uçurum, havuz zemini, kayalar (-col).
  blender -b --python water_fall_m.py
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import asset_kit as K
import _nature as N
import _water_kit as W

NAME = "water_fall_m"
s = 2.2
WL = -0.5
K.reset()
root = K.root(NAME)
M = W.Mats()
cl = W.Cliff([{'y': 0.0, 'z': 30.5, 'w': 10.0, 'rec': 3.5, 'cd': 2.0}], z0=-3.2, back=16.0, X=26.0, s=s, seed=11,
             wing=(7.5, 0.05), bulge=2.5, amp=2.4, step=1.1)
cl.pool_wl = WL
cl.build(root, M)
TH = 3.5
yimp = cl.yshift(0) - TH - 0.3
W.pool(root, M, "pool", cl, yc=yimp - 1.0, rx=14.0, ry=10.0, depth=3.0, wl=WL, X=26.0, y0=-26.0, y1=cl.back_end() + 4.0,
       s=s, outlet_w=3.5, step=1.0, seed=11, rocks=18)
W.channel_water(root, M, "channel_water", cl, 0, 16.0, 0.3 * s, s, nx=8, ny=10)
W.bank_rocks(root, M, "bank_rock", cl, 0, 1.5, 14.0, 8, seed=12)
# bölücü kaya: dudağın ortasında, su yüzünden ~2 m yükselir
wz = cl.water_z(0)
N.rock_obj(root, "split_rock", (3.6, 4.4, 5.2), 77, (0, cl.yshift(0) + 0.4, wz - 1.6), 0.4, M.boulder, M.moss,
           tile=3.0, sink=0.2, moss_dot=0.6)
for sg in (-1, 1):
    x0, x1 = (1.3, 5.5) if sg > 0 else (-5.5, -1.3)
    W.fall_sheet(root, M, "fall_%s" % ("r" if sg > 0 else "l"), cl, 0, x0, x1, WL - 0.5, TH, spread=0.16, ncol=12, nrow=22,
                 fold=0.14, seed=3 + sg)
W.strands(root, M, "strand", cl, 0, [-5.9, -1.1, 1.15, 5.9], WL - 0.4, TH, 0.6, seed=7)
W.foam_ring(root, M, "foam", (0, yimp, 0), 7.5, 4.6, WL, s, n_ang=36, seed=2)
W.mist(root, M, "mist", (0, yimp - 0.5, WL), 7.0, 4.5, 10.0, s, n=6, seed=4)
W.lower_preview_ground(-4.0)
W.export_loop(root, NAME, M, closeups=(("close", (0, yimp, 4.0), (14.0, -26.0, 5.0), 35),
                                       ("lip", (0, 0, 28.0), (10.0, -24.0, 4.0), 35)))
