"""Büyük şelale: toplam 90 m düşüş, 3 kademe (2 ara sekiye düşüp oradan yeniden dökülür), altta 40 m genişliğe yayılan
perde. Kaynak: Naruto animesi büyük şelaleleri (Taki / Son Vadi tarzı: beyaz / camgöbeği dikey bantlı geniş perdeler,
her kademede köpük kaynaması, dipte yükselen serpinti, kat kat koyu ıslak kaya, sekilerde yosun).
Mantık: plato deresi 1. dudaktan sekiye (sığ ara havuz) düşer, seki suyu 2. dudağa akıp yeniden dökülür; her çarpmada
köpük + serpinti; alt havuz -Y oluğundan nehir olarak çıkar. Kademeler aşağı doğru öne basar (perde boşluğa düşer,
duvara değmez). Çarpışma: uçurum (sekiler yürünebilir), havuz zemini, kayalar (-col).
  blender -b --python water_fall_l.py
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import asset_kit as K
import _water_kit as W

NAME = "water_fall_l"
s = 4.5
WL = -1.0
K.reset()
root = K.root(NAME)
M = W.Mats()
TIERS = [{'y': 0.0, 'z': 90.5, 'w': 22.0, 'rec': 6.0, 'cd': 4.0},
         {'y': -22.0, 'z': 54.0, 'w': 30.0, 'rec': 5.0, 'cd': 4.0},
         {'y': -42.0, 'z': 24.0, 'w': 36.0, 'rec': 5.0, 'cd': 3.5}]
cl = W.Cliff(TIERS, z0=-6.0, back=30.0, X=70.0, s=s, seed=21, wing=(24.0, 0.02), bulge=3.0, amp=4.5, step=2.4)
cl.pool_wl = WL
cl.build(root, M)
THS = [7.0, 6.0, 6.0]
ends = [cl.water_z(1) - 0.6 * s * 0.3, cl.water_z(2) - 0.6 * s * 0.3, WL - 1.0]
imps = []
for i, t in enumerate(TIERS):
    hw = t['w'] * 0.55
    W.fall_sheet(root, M, "fall%d" % i, cl, i, -hw, hw, ends[i], THS[i], spread=0.10, ncol=24, nrow=26, fold=0.14, seed=3 + i)
    W.strands(root, M, "strand%d" % i, cl, i, [-hw - 1.2 * s * 0.3, hw + 1.0 * s * 0.3], ends[i], THS[i], 2.2, seed=9 + i)
    yi = cl.yshift(0) + t['y'] - THS[i] - 0.4
    imps.append(yi)
    zw = cl.water_z(i + 1) if i + 1 < len(TIERS) else WL
    W.foam_ring(root, M, "foam%d" % i, (0, yi, 0), hw * 1.15, 6.0 + 2 * i, zw, s, n_ang=44, seed=2 + i)
    if i + 1 < len(TIERS):
        W.mist(root, M, "mist%d" % i, (0, yi - 1.0, zw), hw * 0.9, 5.0, 12.0, s, n=5, seed=4 + i)
# kanal / seki suları
W.channel_water(root, M, "channel_water0", cl, 0, 30.0, 0.3 * s, s, nx=10, ny=10)
for i in (1, 2):
    up = TIERS[i - 1]
    W.channel_water(root, M, "ledge_water%d" % i, cl, i, up['y'] + up['rec'] * 0.6, TIERS[i]['y'] + 0.3 * s, s, nx=12, ny=10)
for i, t in enumerate(TIERS):
    W.bank_rocks(root, M, "bank_rock%d" % i, cl, i, t['y'] + 1.0, t['y'] + (22.0 if i == 0 else 12.0), 6, seed=30 + i, size=(0.6, 1.1))
yp = imps[-1] - 3.0
W.pool(root, M, "pool", cl, yc=yp, rx=34.0, ry=20.0, depth=5.0, wl=WL, X=70.0, y0=yp - 36.0, y1=cl.back_end() + 4.0, s=s,
       outlet_w=9.0, step=2.5, seed=21, rocks=22)
W.mist(root, M, "mist_base", (0, imps[-1] - 2.0, WL), 18.0, 9.0, 30.0, s, n=8, seed=8)
W.lower_preview_ground(-8.0)
W.export_loop(root, NAME, M, closeups=(("close", (0, imps[-1], 8.0), (40.0, -70.0, 14.0), 35),
                                       ("ledge", (0, imps[0], 60.0), (38.0, -60.0, 12.0), 35)))
