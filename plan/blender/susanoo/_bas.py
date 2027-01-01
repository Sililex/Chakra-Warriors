import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from ruh_ciz import *; from ruh_a import *
sc = temizle(); H = Alan((-1.3, -1.6, -1.9), (1.3, 1.6, 1.5), .022); bas(H); hc = H.f - bulanik(H.f, 4) + bas_golge(H); o = agla(H, H.f, "b", 4.4, {"oyuk": hc * 2.2, "tur": .3})
E = Alan((-.8, -.4, 0), (.8, .4, 1.2), .02); 
for sx in (1, -1): E.elp((sx * .255, -.03, .52), (.125, .022, .07), .01, x=(1, sx * .48, -.5 * sx))
e = agla(E, E.f, "e", 4.4, {}); M = Alan((-.8, -1.3, -.4), (.8, -.2, 1.0), .03); M.elp((0, -.68, .42), (.24, .07, .16), .02); m = agla(M, M.f, "m", 4.4, {}); T = [o, e, m]; R = []
for yer in ((0, -13, -1.5), (7, -11, -3), (13, -2, 0)):
    kamera(yer, (0, -.5, -1.2), 42, (1000, 1200)); d = veri([o], T); g = [veri([e], T), veri([m], T)]; g[1]["pay"] = .02; g[1]["ic"] = .75; bg = np.empty((1200, 1000, 3), np.float32); bg[:] = (.25, .42, .7); b = dict(d); b["m"] = np.zeros_like(d["m"]); R.append(kucult(boya(bg, d, b, g, ((.08, .62, .6), (1.0, .8, .25)), yer, 4.4, 0, False, kal=2, taban=-9)[0], 2))
yaz(np.concatenate(R, 1), YON + "/_bas.png")
