import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from yuz import *; from dene_zirh import PALS
ids = [int(x) for x in sys.argv[sys.argv.index("--") + 1].split(",")]; R = os.path.join(OUT, "render"); L = []
for i in ids:
    scene(); set_palette(*PALS[i]); arm = armature(); g = govde().obj(arm=arm); ob = [p.obj(arm=arm) for p in yuz(i)]; print("UCGEN", i, [len(o.data.polygons) for o in ob])
    for o in ob + [g]: outline(o, .0025)
    pose(arm, idle())
    for y, vis in ((0, 1), (35, 2), (90, 2), (180, 2), (25, 3)):
        for k, o in enumerate(ob): o.hide_render = k >= vis
        p = os.path.join(R, "_y%d_%d.png" % (i, y)); shot(p, (0, 1.78, .04), 1.0, y, 4, (440, 440)); L.append(p)
sheet(L, os.path.join(R, "yuz_%s.jpg" % "_".join(map(str, ids))), 5)
for p in L: os.remove(p)
