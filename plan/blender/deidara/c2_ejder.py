"""Kil ejder (Shi Tsu teknikleri): kendi tasarimimiz. Iri kut kafa, yanda yarik goz, burun sirtinda kil sirti, kafanin arkasinda
geriye yatik uc kil boynuz; govde iri ve yuvarlak; kanatlar yelpaze gibi pileli duz levha, bilekte tek kanca tirnak; dort bacak,
kalin parmakli eller; kuyruk duz incelir, ucunda yassi kurek. Ayni model kucuk olcekte gudumlu fuze (agizdan cikan kucuk ejder).
on +Y, sag +X, z yukari, metre. 60 kare/sn. blender -b --python c2_ejder.py -- c2_ejder"""
import sys, os
B0 = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(B0, '../yasli_kurbaga'))
import kit
kit.ROOT = os.path.normpath(os.path.join(B0, '../../../_tmp/dei_bl'))
kit.FPS = 60
from ortak import *
from y_uv import finish2
AD = sys.argv[-1] if len(sys.argv) > 1 and not sys.argv[-1].endswith('.py') else 'c2_ejder'
LOW = AD == 'c2_fuze'                               # agizdan cikan kucuk gudumlu ejder: ayni tasarim, az ucgen
E = lambda *L: list(L); Sn = lambda t, k=1, ph=0: math.sin(2 * math.pi * k * t + ph)

# ------------------------------------------------------------------ olculer
NB = 16                                              # kuyruk boncugu
RB = [0.98 * 0.90 ** i for i in range(NB)]
BC = []; y = -2.55; z = -0.10                        # boncuk merkezleri: geriye, hafif asagi
for i in range(NB):
    if i:
        y -= 0.80 * (RB[i - 1] + RB[i]) * 0.93; z -= 0.035
    BC.append(A(0, y - RB[i] * 0.80, z))
BJ = [A(0, -2.35, -0.05)] + [(BC[i] + BC[i + 1]) / 2 for i in range(NB - 1)] + [BC[-1] + A(0, -RB[-1], 0)]   # eklem yerleri
LE = [A(1.00, 1.30, 0.85), A(2.60, 1.20, 1.15), A(4.40, 0.90, 1.35), A(6.00, 0.45, 1.42), A(7.60, -0.20, 1.37), A(9.30, -0.95, 1.22), A(10.9, -1.85, 0.98)]
LR = [0.50, 0.44, 0.38, 0.32, 0.26, 0.16, 0.05]
TE = [A(1.00, -2.05, 0.55), A(2.60, -3.00, 0.78), A(4.60, -3.55, 0.98), A(6.40, -3.65, 1.08), A(8.00, -3.30, 1.10), A(9.60, -2.65, 1.04), A(10.9, -1.85, 0.98)]
SH = A(1.10, 1.95, -0.35); EL = A(1.55, 2.15, -1.65); WR = A(1.55, 2.80, -2.45)          # on bacak
HP = A(1.15, -1.45, -0.30); KN = A(1.75, -0.85, -1.55); AN = A(1.70, -1.65, -2.45)       # arka bacak
SEAT = A(0, 5.05, 2.50); MOUTH = A(0, 7.55, 0.98)


def bones():
    B = [("root", (0, 0, 0), (0, 1, 0), None), ("govde", (0, -1.2, 0), (0, 1.4, 0.15), "root"), ("gogus", (0, 1.4, 0.15), (0, 2.7, 0.55), "govde"),
         ("boyun1", (0, 2.7, 0.55), (0, 3.6, 1.05), "gogus"), ("boyun2", (0, 3.6, 1.05), (0, 4.5, 1.40), "boyun1"), ("bas", (0, 4.5, 1.40), (0, 7.4, 1.25), "boyun2"),
         ("cene", (0, 4.95, 0.95), (0, 7.1, 0.80), "bas"), ("binek", tuple(SEAT), tuple(SEAT + A(0, 0, .5)), "bas"), ("agiz", tuple(MOUTH), tuple(MOUTH + A(0, .6, -.05)), "bas")]
    for i in range(NB):
        B.append(("t%d" % i, tuple(BJ[i]), tuple(BJ[i + 1]), "t%d" % (i - 1) if i else "govde"))
    for S, q in sides():
        X = lambda v: tuple(A(v[0] * q, v[1], v[2]))
        B += [("kan1." + S, X(LE[0]), X(LE[2]), "gogus"), ("kan2." + S, X(LE[2]), X(LE[4]), "kan1." + S), ("kan3." + S, X(LE[4]), X(LE[6]), "kan2." + S),
              ("on1." + S, X(SH), X(EL), "gogus"), ("on2." + S, X(EL), X(WR), "on1." + S), ("oel." + S, X(WR), X(WR + A(0, .9, -.35)), "on2." + S),
              ("ark1." + S, X(HP), X(KN), "govde"), ("ark2." + S, X(KN), X(AN), "ark1." + S), ("ayak." + S, X(AN), X(AN + A(0, .9, -.3)), "ark2." + S)]
    return B


def cyl(a, b, r):
    """yassi uclu silindir sdf"""
    a = np.asarray(a, float); b = np.asarray(b, float); ba = b - a; bb = ba @ ba

    def fn(P):
        pa = P - a; pb = pa @ ba; x = np.linalg.norm(pa * bb - ba * pb[..., None], axis=-1) - r * bb; yv = np.abs(pb - bb * 0.5) - bb * 0.5
        x2 = x * x; y2 = yv * yv * bb; d = np.where(np.maximum(x, yv) < 0, -np.minimum(x2, y2), np.where(x > 0, x2, 0) + np.where(yv > 0, y2, 0))
        return np.sign(d) * np.sqrt(np.abs(d)) / bb
    m = r + 0.05
    return fn, np.minimum(a, b) - m, np.maximum(a, b) + m


def sculpt():
    s = Sculpt()
    s.ell((0, -0.45, -0.05), (1.45, 2.55, 1.22), "govde", ["govde"], k=.5)
    s.ell((0, 1.45, 0.18), (1.32, 1.45, 1.15), "govde", ["gogus", "govde"], k=.6)
    s.ell((0, -1.9, -0.15), (1.05, 1.0, 0.92), "govde", ["govde"], k=.5)
    s.tube([(0, 2.2, 0.35), (0, 3.1, 0.78), (0, 3.9, 1.18), (0, 4.75, 1.45)], [(1.0, .92), (.86, .80), (.76, .72), (.72, .70)], "boyun", ["boyun1", "boyun2"], k=.35, up=(0, 0, 1))
    s.ell((0, 5.15, 1.68), (1.15, 1.30, 0.86), "bas", ["bas"], k=.3)                                    # kafatasi: iri, kut
    s.tube([(0, 5.55, 1.62), (0, 6.45, 1.52), (0, 7.15, 1.36), (0, 7.62, 1.18), (0, 7.80, 1.02)], [(.98, .66), (.86, .58), (.72, .50), (.58, .42), (.46, .34)], "bas", ["bas"], k=.22)   # kut kama burun
    hd = [q for q in s.pr if q["tag"] == "bas"]

    def yuzey(p0, d):                                                                                       # bas yuzeyine isin
        p0 = A(*p0); d = unit(A(*d))
        for k in range(400):
            q = p0 + d * k * .01; v = 1e3
            for h in hd:
                v = smin(np.array([v]), h["fn"](q[None])[:1], h["k"])[0]
            if v < 0:
                return q
        return p0
    for i in range(3):                                                                                      # kafanin arkasinda geriye yatik uc boynuz
        x0 = (i - 1) * .42; a = yuzey((x0, 4.75 + .12 * abs(i - 1), 3.5), (0, 0, -1)) - A(0, 0, .10)
        s.tube([tuple(a), tuple(a + A(x0 * .25, -.45, .30)), tuple(a + A(x0 * .45, -.95, .42))], [(.15, .20), (.10, .13), (.03, .04)], "boynuz", ["bas"], k=.08)
    for S, q in sides():
        e = yuzey((q * 2.0, 5.95, 1.92), (-q, 0, 0)); s.ell(tuple(e + A(q * .03, 0, 0)), (.16, .27, .075), "", [], k=.03, op="sub")       # yarik goz
    tp = [yuzey((0, y_, 3.0), (0, 0, -1)) for y_ in (5.6, 6.3, 7.0, 7.5)]
    s.tube([tuple(p_ + A(0, 0, -.02)) for p_ in tp], [(.09, .07), (.08, .07), (.07, .06), (.04, .04)], "sirt", ["bas"], k=.05)          # burun sirti
    s.custom(lambda P: np.maximum(P[..., 2] - 1.02, 4.97 - P[..., 1]), (-1.5, 4.97, -.6), (1.5, 8.3, 1.02), "", [], k=.05, op="sub")   # ust cene tabani
    for S, q in sides():
        X = lambda v: tuple(A(v[0] * q, v[1], v[2]))
        s.tube([X(SH + A(-.25, -.1, .35)), X(SH), X((SH + EL) / 2), X(EL)], [.62, .55, .48, .42], "bacak", ["on1." + S, "gogus"], k=.3)
        s.tube([X(EL), X((EL + WR) / 2), X(WR)], [.42, .37, .32], "bacak", ["on2." + S], k=.12)
        s.ell(X(WR + A(0, .25, -.12)), (.42, .48, .26), "el", ["oel." + S], k=.12)
        for a_, L in ((-38, .80), (-12, .95), (14, .95), (40, .78)):                                        # dort kalin parmak
            r = math.radians(a_); d = A(math.sin(r) * q, math.cos(r), -.45); o = A(q, 1, 1) * (WR + A(0, .35, -.15) + A(math.sin(r) * .22, 0, 0))
            s.tube([tuple(o), tuple(o + d * L * .55), tuple(o + d * L)], [.17, .15, .14], "el", ["oel." + S], k=.07); s.ell(tuple(o + d * L), (.15, .16, .14), "el", ["oel." + S], k=.05)
        s.tube([X(HP + A(-.35, 0, .4)), X(HP), X((HP + KN) / 2), X(KN)], [.85, .74, .62, .50], "bacak", ["ark1." + S, "govde"], k=.35)
        s.tube([X(KN), X((KN + AN) / 2), X(AN)], [.50, .42, .34], "bacak", ["ark2." + S], k=.12)
        s.ell(X(AN + A(0, .25, -.15)), (.40, .50, .24), "el", ["ayak." + S], k=.12)
        for a_, L in ((-26, .75), (0, .90), (26, .75)):
            r = math.radians(a_); d = A(math.sin(r) * q, math.cos(r), -.25); o = AN + A(0, .38, -.2)
            o = A(o[0] * q, o[1], o[2]); s.tube([tuple(o), tuple(o + d * L * .55), tuple(o + d * L)], [.17, .15, .13], "el", ["ayak." + S], k=.07); s.ell(tuple(o + d * L), (.14, .15, .12), "el", ["ayak." + S], k=.05)
    s.tube([tuple(BJ[0] + A(0, .6, 0))] + [tuple(c) for c in BC], [RB[0] * .92] + [r * .78 for r in RB], "kuyruk", ["t%d" % i for i in range(NB)], k=.10)   # duz incelen kuyruk
    s.ell(tuple(BC[-1] + A(0, -.55, 0)), (.62, .70, .11), "kurek", ["t%d" % (NB - 1)], k=.06)                                                     # yassi kurek uc
    return s


def tup(Pp, pts, rads, tag, w, ring=10, n=14, up=(0, 0, 1), shape=None):
    P, T, l = tube_mesh(pts, rads, ring, n, up=up, shape=shape); Pp.add(P, T, tag, w(P) if callable(w) else w, l)


def kanat_w(P, q):
    """kanat agirligi: aciklik boyunca kemik payi + kokte govdeye baglanma"""
    x = np.abs(P[:, 0]); b1 = sstep(5.0, 3.8, x); b3 = sstep(7.0, 8.2, x); b2 = 1 - b1 - b3; S = "R" if q > 0 else "L"
    kok = sstep(2.0, 1.15, x); on = sstep(-1.0, 0.6, P[:, 1])
    return {"kan1." + S: b1 * (1 - kok) + 1e-4, "kan2." + S: b2 * (1 - kok), "kan3." + S: b3 * (1 - kok), "gogus": kok * on, "govde": kok * (1 - on)}


def kanat(Pp, S, q):
    X = lambda v: A(v[0] * q, v[1], v[2])
    NS = 28 if LOW else 60; le = spline(np.hstack([np.array([X(v) for v in LE]), np.array(LR)[:, None]]), NS)
    P, T, l = tube_mesh([tuple(v) for v in le[:, :3]], [(r, r * .82) for r in le[:, 3]], 8 if LOW else 12, NS, up=(0, 0, 1)); Pp.add(P, T, "kemik", kanat_w(P, q), l)
    i = int(.62 * NS); c = le[i, :3]; r = le[i, 3]; up = unit(A(0, .9, .5))                                     # bilekte tek kanca tirnak
    P, T, l = tube_mesh([tuple(c), tuple(c + up * r * 1.6), tuple(c + up * r * 2.6 + A(0, 0, -.25))], [r * .55, r * .35, r * .06], 8, 6, up=(1, 0, 0))
    Pp.add(P, T, "tirnak", kanat_w(P, q), l)
    NU, NV = (28, 5) if LOW else (56, 9)
    te = spline(np.array([X(v) for v in TE]), NU); lep = spline(np.array([X(v) for v in LE]), NU); NL = 6
    G = []; loc = []
    for s_ in (0, 1):
        for j in range(NV + 1):
            v = j / NV
            for i in range(NU + 1):
                u = i / NU; f = (u * NL) % 1.0
                a = lep[i] + A(0, -.05, -.06); b = te[i]; m = a + (b - a) * v; m[2] -= .20 * math.sin(math.pi * v) * (1 - u) ** .7
                m[2] += .10 * v * math.cos(2 * math.pi * f) * (1 - u * .5)                                       # yelpaze pilesi
                th = (.11 * (1 - u) + .04) * (1 - .55 * v); m[2] += th / 2 if s_ == 0 else -th / 2
                G.append(m); loc.append((u, v, s_))
    G = np.array(G); F = []; M = (NU + 1) * (NV + 1); idx = lambda s_, j, i: s_ * M + j * (NU + 1) + i
    for s_ in (0, 1):
        for j in range(NV):
            for i in range(NU):
                a, b, c, d = idx(s_, j, i), idx(s_, j, i + 1), idx(s_, j + 1, i + 1), idx(s_, j + 1, i); f2 = [(a, b, c), (a, c, d)]; F += f2 if s_ == 0 else [x[::-1] for x in f2]
    for i in range(NU):                                                                                  # kenarlar (kapali levha, tutarli sarim)
        for j in (0, NV):
            a, b = idx(0, j, i), idx(0, j, i + 1); a2, b2 = idx(1, j, i), idx(1, j, i + 1); F += [(b, a, a2), (b, a2, b2)] if j == 0 else [(a, b, b2), (a, b2, a2)]
    for j in range(NV):
        for i in (0, NU):
            a, b = idx(0, j, i), idx(0, j + 1, i); a2, b2 = idx(1, j, i), idx(1, j + 1, i); F += [(a, b, b2), (a, b2, a2)] if i == 0 else [(b, a, a2), (b, a2, b2)]
    F = np.array(F); Pp.add(G, fix_wind(G, F), "zar", kanat_w(G, q), np.array(loc))


def cene(Pp):
    pts = [(0, 4.95, 0.78), (0, 5.75, 0.74), (0, 6.60, 0.76), (0, 7.30, 0.80), (0, 7.62, 0.86)]
    tup(Pp, pts, [(.86, .32), (.80, .30), (.66, .27), (.46, .22), (.20, .12)], "cene", "cene", 10 if LOW else 16, 12 if LOW else 26)


def pose_fn(rig):
    def pose(o, ts=0.):
        p = Pose(rig); g = lambda k, d=0.: o.get(k, d)
        p.Tr["govde"] = V(0, g("hy"), g("hz")); p.D["govde"] = qz(g("yaw")) @ qx(g("pitch")) @ qy(g("roll")); p.D["gogus"] = qx(g("gp"))
        p.D["boyun1"] = qx(g("np1")) @ qz(g("ny") * .5); p.D["boyun2"] = qx(g("np2")) @ qz(g("ny") * .5); p.D["bas"] = qx(g("hp")) @ qz(g("hyaw")); p.D["cene"] = qx(-g("jaw"))
        for i in range(NB):
            ph = 2 * math.pi * g("kf") - i * .48; w = .35 + .65 * i / NB
            p.D["t%d" % i] = qz(g("kz") * math.sin(ph) * w + g("kyan") * (i > 2)) @ qx(g("kx") + g("kw") * math.sin(ph + 1.3) * w)
        for S, q in sides():
            p.D["kan1." + S] = qz(-q * g("sup")) @ qy(-q * g("kan")); p.D["kan2." + S] = qz(-q * g("sup2")) @ qy(-q * g("kan2")); p.D["kan3." + S] = qz(-q * g("sup3")) @ qy(-q * g("kan3"))
            p.D["on1." + S] = qx(g("onx")) @ qy(-q * g("ony")); p.D["on2." + S] = qx(g("on2x")); p.D["oel." + S] = qx(g("elx"))
            p.D["ark1." + S] = qx(g("arx")) @ qy(-q * g("ary")); p.D["ark2." + S] = qx(g("ar2x")); p.D["ayak." + S] = qx(g("ayx"))
        return p
    return pose


def ucus(t, a=1.0):
    """kanat cirpma dongusu (t 0..1): asagi vurusta govde kalkar, uc gecikir, kuyruk dalgalanir"""
    return dict(kan=10 + 34 * a * Sn(t), kan2=4 + 14 * a * Sn(t, 1, -.9), kan3=3 + 22 * a * Sn(t, 1, -1.5), sup=8, sup2=6 + 6 * a * Sn(t, 1, -1.2), sup3=6,
                hz=-.24 * a * Sn(t, 1, -.3), pitch=2 * Sn(t, 1, -1), np1=-6 + 3 * Sn(t, 1, -1.6), np2=-4 + 2 * Sn(t, 1, -2), hp=8 + 2 * Sn(t, 1, -2.2), jaw=2 + 1.5 * Sn(t, 1, -2.5),
                kf=t, kz=5, kw=3, kx=-.4, onx=22 + 3 * Sn(t, 1, -1), on2x=-12, elx=18, arx=-48 + 3 * Sn(t, 1, -1.4), ar2x=-14, ayx=-34)


def hareket(rig):
    pose = pose_fn(rig); N = 72

    def K(nm, n, rel, base, notes="", **k):
        rig.keyed(pose, nm, n, k, rel, notes=notes, base=base)
    rig.clip("fly", N, lambda f: pose(ucus(f / N)), True, notes="havada kanat cirpma, 1.2 sn")
    rig.clip("glide", 120, lambda f: pose(dict(ucus(f / 120, .18), sup=12, roll=3 * Sn(f / 120), kz=7, kw=2, np1=-5, hp=7)), True, notes="hizli suzulme")
    dal = lambda t: dict(kan=2, kan2=-8, kan3=-6 + 4 * Sn(t, 2), sup=50, sup2=30, sup3=20, np1=-16, np2=-10, hp=10 + 2 * Sn(t, 2), jaw=4, kf=t * 2, kz=2.5, kw=1.5, kx=.8,
                         onx=-62, on2x=72, elx=40, arx=-72, ar2x=-8, ayx=-40)
    rig.clip("dive", 30, lambda f: pose(dal(f / 30)), True, notes="kanatlar geriye katli dalis")
    K("spit", 60, 24, lambda f: ucus(f / N), notes="bas geri cekilir, agiz acilir, 24. karede tukurur (gudumlu ejder)",
      hp=E((0, 0), (16, 20), (24, -22), (36, -18), (60, 0)), np1=E((0, 0), (16, -10), (24, 8), (40, 4), (60, 0)), jaw=E((0, 0), (14, 6), (22, 36), (38, 30), (54, 0)), pitch=E((0, 0), (16, 3), (26, -2), (60, 0)))
    bob = [(30 + 18 * k) for k in range(6)]
    K("kus", 150, 30, lambda f: ucus(f / N, .8), notes="bas asagi, agiz acik, 30. kareden 18 karede bir mayin dokulur (kibaku jirai)",
      np1=E((0, 0), (20, -22), (130, -22), (150, 0)), hp=[(0, 0), (20, -18)] + sum([[(b - 6, -26), (b, -8)] for b in bob], []) + [(130, -18), (150, 0)],
      jaw=[(0, 0), (16, 10)] + sum([[(b - 6, 22), (b, 40)] for b in bob], []) + [(132, 30), (148, 0)])
    K("dogus", 60, None, lambda f: ucus(f / N), notes="kil topundan acilis: katli kanatlar acilir, boyun kalkar, kukreme",
      sup=E((0, 62), (34, 0), (60, 0)), sup2=E((0, 58), (34, 0), (60, 0)), kan=E((0, -30), (30, 10), (60, 0)), np1=E((0, -34), (30, 10), (44, 6), (60, 0)), hp=E((0, -20), (30, 16), (44, 14), (60, 0)),
      jaw=E((0, 0), (28, 4), (36, 34), (50, 30), (60, 0)), kx=E((0, -14), (36, 0), (60, 0)), kyan=E((0, 22), (40, 0), (60, 0)), onx=E((0, -60), (34, 0), (60, 0)), arx=E((0, 30), (34, 0), (60, 0)))
    rig.clip("idle", 120, lambda f: pose(dict(ucus(f / 120, .5), kz=6)), True, notes="yavas suzulme (fly ile ayni duzen, yarim genlik)")


def paint(M, d, sc):
    t = M.t; P, N, loc, tag = t["P"], t["N"], t["loc"], t["tag"]; x, y, z = P.T
    v = light_val(t, .05, .8); w = lambda m, q, c: np.where(np.asarray(m)[:, None], q, c)
    BEYAZ = [C(h) for h in ("#959bab", "#bcc1cc", "#dfe1e4", "#f8f6f0")]
    c = tones(v, BEYAZ, (.40, .58, .78), .02)
    oy = M.texel(M.oy); c = w(oy < -.01, C("#1b1b21"), c); c = w((oy < .03) & (oy >= -.01), C("#5d616c"), c)   # delikler + kenar cizgisi
    cu = t["curv"]; c = w((cu < -.18) & np.isin(tag, ["kuyruk", "govde", "bacak", "el", "boyun", "bas", "sirt", "kurek"]), mix(c, C("#7c818c"), .75), c)          # boncuk / kivrim cizgisi
    ag = (tag == "bas") & (y > 5.0) & (z < 1.12) & (N[:, 2] < -.2); c = w(ag, C("#3a2f33"), c)                 # agiz ici (ust)
    ci = (tag == "cene") & (loc[:, 1] > .1) & (loc[:, 1] < .4) & (N[:, 2] > .55); c = w(ci, C("#3a2f33"), c)  # agiz ici (alt)
    lip = (tag == "bas") & (y > 5.2) & (np.abs(z - 1.045) < .025) & (np.abs(N[:, 2]) < .8); c = w(lip, C("#4a4e58"), c)                 # duz dudak olugu
    zr = tag == "zar"; u, vv = loc[:, 0], loc[:, 1]; f = (u * 6) % 1.0
    c = w(zr & (vv > .10) & ((f < .025) | (f > .975) | (np.abs(f - .5) < .012)), C("#8e939e"), c)                             # pile sirtlari / oluklari
    c = w(zr & (np.abs(vv - .07) < .012), C("#8e939e"), c)
    c = w(np.isin(tag, ["boynuz", "tirnak"]), mix(c, C("#c3c6cd"), .5), c)
    img = M.save_tex(AD + "_renk", c, os.path.join(d, "tex")); M.obj.data.materials.append(mat_tex("M_" + AD, img))


def build():
    reset(); d = outdir(AD); B = bones(); sc = sculpt()
    P, T = sculpt_to_mesh(sc, .075, 2600 if LOW else 9000, disp=lambda P, N: .012 * (fbm(P, 1.6, 2, 3) - .5), dens=lambda P: .35 + .65 * sstep(4.6, 5.4, P[:, 1]) + .3 * (np.abs(P[:, 0]) > 1.2) * (P[:, 2] < -1.6))
    W, tags = skin_sculpt(sc, P, T, B, soft=.20, it=5); oy, _ = oyma_alani(sc, P)
    M = Model(AD, B); M.add(P, T, W, tags); Pp = Parts()
    for S, q in sides():
        kanat(Pp, S, q)
    cene(Pp); M.add_parts(Pp)
    M.oy = np.concatenate([oy, np.full(len(M.P) - len(oy), 2.0)])
    finish2(M, 1024 if LOW else 2048, [((0, 6.0, 1.5), 1.6, .8)], np.zeros(len(M.P)), tur=2)
    paint(M, d, sc); arm = build_arm(AD + "_rig", B); M.Wn = bind(M.obj, arm, M.W, M.bn); rig = Rig(arm, B); hareket(rig)
    finalize(AD, M, rig, arm, d, None, {"ozgun_tasarim": True, "kaynak": "kendi tasarimimiz (kil ejder)", "binek_m": [float(v) for v in SEAT], "agiz_m": [float(v) for v in MOUTH], "fps_gercek": 60})


build()
