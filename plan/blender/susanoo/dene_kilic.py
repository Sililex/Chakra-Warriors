import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from silah import *
R = os.path.join(OUT, "render"); L = []
for n, f in (("A", eskiz_a), ("B", eskiz_b), ("C", eskiz_c), ("son", kilic)):
    scene(); set_palette((.18, .4, .66), (.98, .74, .28)); r = f(); r = [r] if isinstance(r, P) else [x[0] for x in r]; print(n, sum(p.tris() for p in r))
    for p in r: outline(p.obj(), .005)
    for y in (90, 60):
        q = os.path.join(R, "kilic_eskiz_%s%s.png" % (n, "" if y == 90 else "_b"))
        shot(q, (0, -.02, .82), .75 if y == 90 else .95, y, 0, (1200, 360)); L.append(q)
sheet(L, os.path.join(R, "kilic_eskizler.jpg"), 2)
for q in L:
    if q.endswith("_b.png") or "son" in q: os.remove(q)
