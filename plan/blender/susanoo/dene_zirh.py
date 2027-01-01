import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from zirh2 import *
PALS = [((.16, .42, .62), (.98, .72, .25)), ((.2, .5, .42), (.95, .6, .3)), ((.45, .58, .16), (.95, .85, .5)), ((.42, .44, .5), (.9, .45, .25)), ((.62, .3, .26), (.95, .82, .55)), ((.72, .56, .22), (.3, .55, .5)), ((.3, .62, .85), (.95, .97, 1)),
        ((.85, .36, .42), (.98, .93, .85)), ((.36, .26, .6), (.95, .7, .3)), ((.9, .36, .16), (.98, .9, .72)), ((.42, .3, .2), (.5, .8, .3)), ((.18, .5, .52), (.82, .55, .3)), ((.8, .22, .3), (.99, .8, .35))]
if __name__ == "__main__":
    ids = [int(x) for x in sys.argv[sys.argv.index("--") + 1].split(",")]; R = os.path.join(OUT, "render"); L = []
    for i in ids:
        sc = scene(); set_palette(*PALS[i]); arm = armature()
        B = {q.name: q.obj(arm=arm) for q in (govde(), alt())}; Zs = zirh(i)
        for z in Zs: B[z.name] = z.obj(arm=arm)
        print("UCGEN", i, [z.tris() for z in Zs])
        for o in B.values(): outline(o, .0035)
        pose(arm, idle())
        for nm, vis, y, tgt, size in (("a", (3,), 20, (0, 1.2, 0), 1.6), ("b", (3, 4), 0, (0, .95, 0), 2.1), ("c", (3, 4, 5), 35, (0, 1.05, 0), 2.4), ("d", (3, 4, 5), 180, (0, 1.05, 0), 2.4)):
            for n, o in B.items(): o.hide_render = int(n[1]) not in vis if n[0] == "T" else int(n.split("_")[1][1]) not in vis
            p = os.path.join(R, "_z%d%s.png" % (i, nm)); shot(p, tgt, size, y, 6, (560, 640)); L.append(p)
    sheet(L, os.path.join(R, "zirh_%s.jpg" % "_".join(map(str, ids))), 4)
    for p in L: os.remove(p)
