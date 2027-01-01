import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from govde import *
sc = scene(); set_palette((.16, .42, .62), (.98, .72, .25)); arm = armature(); R = os.path.join(OUT, "render")
S = {"T1_kafes": kafes(), "T2_cati": cati(), "T3_govde": govde(), "T4_alt": alt()}
ob = {k: v.obj(arm=None if k == "T1_kafes" else arm) for k, v in S.items()}
for w in kanat(): ob[w.name] = w.obj(arm=arm); S[w.name] = w
for k, v in S.items(): print("UCGEN", k, v.tris())
for k, o in ob.items(): outline(o, .0035 if k != "T1_kafes" else .006)
pose(arm, idle()); L = []
for nm, vis, tgt, size in (("T1", ["T1_kafes"], (0, 1.05, 0), 2.5), ("T2", ["T2_cati"], (0, 1.2, 0), 1.5), ("T3", ["T3_govde"], (0, 1.2, 0), 1.5), ("T4", ["T3_govde", "T4_alt"], (0, .85, 0), 1.9), ("T5", ["T3_govde", "T4_alt", "T5_kanat_sol", "T5_kanat_sag"], (0, 1.3, 0), 3.4)):
    for k, o in ob.items(): o.hide_render = k not in vis
    for y in (0, 35, 90, 180): p = os.path.join(R, "_g_%s_%d.png" % (nm, y)); shot(p, tgt, size, y, 5, (520, 520)); L.append(p)
sheet(L, os.path.join(R, "ortak_beden.jpg"), 4)
for p in L: os.remove(p)
