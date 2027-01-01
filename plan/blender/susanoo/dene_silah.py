import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from silah2 import *; from dene_zirh import PALS
R = os.path.join(OUT, "render"); L = []
for n, (ad, s, l) in enumerate(list(SILAH.values())):
    f = l if ad in ("Boynuz Yay", "Kaplumbağa Kapısı") else s
    if not f: continue
    scene(); set_palette(*PALS[n % 13]); ps = [x[0] for x in f()]; print("UCGEN", ad, sum(p.tris() for p in ps))
    for p in ps: outline(p.obj(), .005)
    zs = [v[2] for p in ps for v in p.v]; ys = [v[1] for p in ps for v in p.v]; c = ((0, (min(ys) + max(ys)) / 2, (min(zs) + max(zs)) / 2)); sz = max((max(zs) - min(zs)) / 1.9, max(ys) - min(ys)) * 1.1
    for y, pt_ in ((90, 0), (50, 25)): q = os.path.join(R, "_s%d_%d.png" % (n, y)); shot(q, c, sz, y, pt_, (560, 290)); L.append(q)
sheet(L, os.path.join(R, "silahlar.jpg"), 4); [os.remove(q) for q in L]
