"""Chikushodo (Pain'in Hayvan Yolu): dev ciyan, dev kerevit (Haran Bansho kopugu), matkap gagali dev kus. KANON, anime referansindan (refs/summons_pain/<ad>/).
ciyan: lacivert-kursun tombul bogumlar, turuncu bogumlu bacaklar ve yassi turuncu bas, kiskac cene, basta alici, altinda kara zehir disi.
kerevit: koyu bordo dikenli yuvarlak kabuk, bej bogumlu karin, uzun antenler, sapli gozler, dev kiskaclar, disli agiz ve altinda kara alici sivri, yelpaze kuyruk.
kus: gri pejmurde tuylu dev kus, haki burgulu matkap gaga ve gaga dibinde boynuz, boynunda kara tasma ve alici, haki halkali bacaklar.
Hepsinde Rinnegan gozleri. on +Y. blender -b --python pain3.py -- <ad>"""
import sys, os
B0 = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(B0, '../yasli_kurbaga'))
import kit
kit.ROOT = os.path.normpath(os.path.join(B0, '../../../_tmp/kuchiyose/pain'))
from ortak import *
from y_uv import finish2
AD = sys.argv[-1]; T_ = {'ciyan': 'andon', 'kerevit': 'tokaku', 'kus': 'kirimomi'}[AD]; LEGY = (1.3, .2, -.9, -2.0); E = lambda *L: list(L); Sn = lambda t, k=1, ph=0: math.sin(2 * math.pi * k * t + ph); Z0 = [(0, 0), (1, 0)]
BOY = {'andon': 3.0, 'tokaku': 4.0, 'kirimomi': 7.0}[T_]; OL = BOY / {'andon': 6., 'tokaku': 10., 'kirimomi': 14.}[T_]
NS = 11                                            # andon bogum sayisi
SEG = [A(0, 5.0 - i * 1.75, 1.55 + (2.6 * max(0, 1 - i / 2.2) ** 1.4)) for i in range(NS + 1)]


def tup(Pp, pts, rads, tag, b, ring=10, n=14, shape=None, up=(0, 0, 1), twist=0.):
    P, T, l = tube_mesh(pts, rads, ring, n, up=up, shape=shape, twist=twist); Pp.add(P, T, tag, b, l)


def bones():
    B = [("root", (0, 0, 0), (0, 2, 0), None)]; q2 = lambda n, h, t, p: [(n + "." + S, (q * h[0], h[1], h[2]), (q * t[0], t[1], t[2]), p + ("." + S if p.endswith("#") else "")) for S, q in sides()]
    if T_ == 'andon':
        B += [("hips", (0, 0, 1.5), (0, 1, 1.5), "root")]; pr = "hips"
        for i in range(5, -1, -1): B.append(("s%d" % i, tuple(SEG[i + 1]), tuple(SEG[i]), "s%d" % (i + 1) if i < 5 else "hips"))
        for i in range(6, NS): B.append(("s%d" % i, tuple(SEG[i]), tuple(SEG[i + 1]), "s%d" % (i - 1) if i > 6 else "hips"))
        h = SEG[0]; B += [("head", tuple(h), tuple(h + A(0, 1.6, -.2)), "s0"), ("jaw", tuple(h + A(0, .8, -.5)), tuple(h + A(0, 1.9, -.9)), "head"), ("head_top", tuple(h + A(0, .4, .9)), tuple(h + A(0, .4, 1.6)), "head")]
        for S, q in sides():
            B += [("kis." + S, tuple(h + A(q * .5, 1.2, -.4)), tuple(h + A(q * .3, 2.4, -.8)), "head"), ("ant." + S, tuple(h + A(q * .4, .9, .6)), tuple(h + A(q * 1.5, 2.6, 1.9)), "head")]
            for i in range(1, NS): c = (SEG[i] + SEG[min(i + 1, NS)]) / 2; B.append(("b%d.%s" % (i, S), tuple(c + A(q * .8, 0, -.2)), (q * 2.5, c[1], c[2] + .1), "s%d" % i))
    elif T_ == 'tokaku':
        B += [("hips", (0, -.6, 3.0), (0, .8, 3.0), "root"), ("kule", (0, -2.2, 3.1), (0, -4.6, 2.5), "hips"), ("head", (0, 1.9, 3.2), (0, 3.4, 3.4), "hips"), ("jaw", (0, 2.9, 2.7), (0, 3.7, 2.4), "head"), ("head_top", (0, .1, 4.9), (0, .1, 5.9), "hips")]
        for S, q in sides():
            B += [("sap." + S, (q * .6, 2.9, 3.6), (q * .95, 3.4, 5.0), "head"), ("kol1." + S, (q * 1.7, 1.6, 2.8), (q * 3.3, 2.7, 3.3), "hips"), ("kol2." + S, (q * 3.3, 2.7, 3.3), (q * 3.0, 4.3, 3.1), "kol1." + S), ("parmak." + S, (q * 2.75, 4.9, 3.5), (q * 2.2, 6.6, 3.7), "kol2." + S)]
            for i, y in enumerate(LEGY): B += [("u%d.%s" % (i, S), (q * 1.8, y, 2.7), (q * 3.5, y * 1.35, 4.0), "hips"), ("a%d.%s" % (i, S), (q * 3.5, y * 1.35, 4.0), (q * 4.5, y * 1.7, .1), "u%d.%s" % (i, S))]
    else:
        B += [("hips", (0, -1.2, 7.4), (0, -3.0, 7.0), "root"), ("chest", (0, -1.2, 7.4), (0, 1.4, 8.2), "hips"), ("neck_01", (0, 1.4, 8.4), (0, 2.6, 10.4), "chest"), ("neck_02", (0, 2.6, 10.4), (0, 2.4, 12.2), "neck_01"), ("head", (0, 2.4, 12.2), (0, 3.8, 12.5), "neck_02"), ("jaw", (0, 3.1, 12.1), (0, 4.4, 11.9), "head"), ("head_top", (0, 2.6, 13.3), (0, 2.6, 14.), "head"), ("gaga", (0, 3.6, 12.4), (0, 8.2, 12.1), "head"), ("kuyruk", (0, -3.0, 7.0), (0, -6.0, 6.0), "hips")]
        for S, q in sides(): B += [("kan1." + S, (q * 1.3, .9, 8.6), (q * 4.2, .6, 9.0), "chest"), ("kan2." + S, (q * 4.2, .6, 9.0), (q * 7.6, -.4, 9.0), "kan1." + S), ("kan3." + S, (q * 7.6, -.4, 9.0), (q * 10.6, -1.8, 8.8), "kan2." + S), ("ust." + S, (q * .9, -.9, 6.9), (q * 1.0, -1.5, 4.0), "hips"), ("alt." + S, (q * 1.0, -1.5, 4.0), (q * 1.0, -.7, .5), "ust." + S), ("ayak." + S, (q * 1.0, -.7, .5), (q * 1.0, .4, .1), "alt." + S)]
    return B


def sculpt():
    c = Sculpt()
    if T_ == 'andon':                          # ciyan: tombul yuvarlak bogumlar (kenarlarinda kivrim izi), yassi genis turuncu bas
        for i in range(NS):
            a, b = SEG[i], SEG[i + 1]; r = 1.2 if i < 8 else 1.2 - .22 * (i - 7); c.ell((a + b) / 2, (r * 1.08, 1.0, r * .86), "bogum", ["s%d" % i], k=.1)
        c.tube([tuple(q) for q in SEG[:NS]], [.7] * NS, 'bogum', ['s%d' % i for i in range(NS)], k=.15, n=30)
        h = SEG[0]; c.ell(h + A(0, .7, .1), (1.45, 1.15, .72), "kafa", ["head"], k=.25); c.ell(h + A(0, 1.45, -.12), (1.05, .6, .5), "kafa", ["head"], k=.3)
    elif T_ == 'tokaku':                       # kerevit: yuvarlak dikenli kabuk, onde bas, arkada asagi kivrilan bogumlu kuyruk
        c.ell((0, -.2, 3.2), (2.5, 2.9, 1.75), "govde", ["hips"], k=.4); c.ell((0, 2.2, 3.1), (1.35, 1.3, 1.0), "kafa", ["head"], k=.5)
        for i, (y, z, rx, rz) in enumerate(((-2.4, 3.0, 1.7, 1.15), (-3.5, 2.75, 1.45, .95), (-4.5, 2.35, 1.2, .78), (-5.3, 1.9, .9, .6), (-5.9, 1.5, .62, .42))):
            c.ell((0, y, z), (rx, .62, rz), "kuyruk", ["kule"], k=.12)
        for S, q in sides():
            for nm, pts, r, t in (("kol1", [(q * 1.5, 1.4, 2.8), (q * 2.6, 2.0, 3.3), (q * 3.3, 2.7, 3.3)], [.6, .62, .55], "kol"), ("kol2", [(q * 3.3, 2.7, 3.3), (q * 3.15, 3.6, 3.2), (q * 2.95, 4.5, 3.1)], [.55, .8, 1.15], "kiskac")): c.tube(pts, r, t, [nm + "." + S], k=.25)
            c.tube([(q * 3.1, 4.6, 2.9), (q * 3.1, 5.8, 2.6), (q * 2.5, 7.0, 2.8)], [1.0, .62, .10], "kiskac", ["kol2." + S], k=.3)
            c.tube([(q * .6, 2.9, 3.5), (q * .8, 3.2, 4.3), (q * .95, 3.4, 5.0)], [.24, .2, .26], "sap", ["sap." + S], k=.15, up=(0, 1, 0))
            for i, y in enumerate(LEGY): c.tube([(q * 1.6, y, 2.6), (q * 2.7, y * 1.2, 3.7), (q * 3.5, y * 1.35, 4.0)], [.42, .36, .32], "bacak", ["u%d.%s" % (i, S)], k=.2); c.tube([(q * 3.5, y * 1.35, 4.0), (q * 4.2, y * 1.55, 2.2), (q * 4.5, y * 1.7, .15)], [.32, .26, .09], "bacak", ["a%d.%s" % (i, S)], k=.15)
    else:                                      # kus: iri govde, kalin boyun, buyuk bas
        c.ell((0, -.6, 7.5), (1.6, 2.6, 1.7), "govde", ["hips", "chest"], k=.5); c.ell((0, .9, 8.0), (1.45, 1.45, 1.45), "govde", ["chest"], k=.6)
        c.tube([(0, 1.2, 8.3), (0, 2.5, 9.4), (0, 2.7, 10.8), (0, 2.45, 12.2)], [1.05, .78, .62, .68], "boyun", ["neck_01", "neck_02"], k=.4, up=(0, 1, .15)); c.ell((0, 2.75, 12.45), (.92, 1.15, .9), "kafa", ["head"], k=.3)
        for S, q in sides():
            c.tube([(q * 1.0, .9, 8.5), (q * 2.6, .8, 8.9), (q * 4.2, .6, 9.0)], [.6, .46, .36], "kol", ["kan1." + S], k=.3); c.tube([(q * 4.2, .6, 9.), (q * 7.6, -.4, 9.0), (q * 9.6, -1.4, 8.85)], [.36, .26, .14], "kol", ["kan2." + S, "kan3." + S], k=.15)
            c.tube([(q * .9, -.8, 7.0), (q * 1.0, -1.2, 5.6), (q * 1.0, -1.5, 4.1)], [.85, .55, .3], "but", ["ust." + S], k=.4, up=(0, 1, 0)); c.tube([(q * 1., -1.5, 4.0), (q * 1., -1.1, 2.2), (q * 1., -.7, .45)], [.3, .24, .25], "bacak", ["alt." + S], k=.1, up=(0, 1, 0))
            for a in (-30, 0, 30, 180): d = A(math.sin(math.radians(a)), math.cos(math.radians(a)), 0); c.tube([A(q, -.7, .35), A(q, -.7, .2) + d * .8, A(q, -.7, .08) + d * (1.5 if a != 180 else 1.1)], [.2, .15, .06], "bacak", ["ayak." + S], k=.08)
    return c


def goz(Pp, ey, r, lk, b): eye_part(Pp, ey, r, lk, b); lid_part(Pp, ey, r, lk, b, "kapak", a0=.75)


def cubuk(Pp, at, d, L, r, b):
    """chakra alicisi: bedene gomulu kara cubuk, ucta hafif kalin bas"""
    d = unit(A(*d)); at = A(*at); tup(Pp, [at - d * L * .35, at, at + d * L * .72, at + d * L * .8, at + d * L], [r, r, r, r * 1.22, r * 1.2], "cubuk", b, 12, 10, up=(0, 0, 1) if abs(d[2]) < .9 else (0, 1, 0))


def parcalar(Pp):
    rg = np.random.default_rng(5)
    if T_ == 'andon':
        for i in range(1, NS):
            a, b = SEG[i], SEG[i + 1]; c = (a + b) / 2
            for S, q in sides():               # kalin, bogumlu turuncu bacak; ucta kivrik pence
                s = c + A(q * 1.0, 0, -.1); yz = .05 if i > 1 else s[2] - 1.0
                tup(Pp, [s, s + A(q * 1.05, .1, .6), A(s[0] + q * 1.85, s[1] + .1, (s[2] + yz) / 2 + .55), A(s[0] + q * 2.05, s[1] + .05, yz + .55), A(s[0] + q * 1.85, s[1] + .25, yz + .12), A(s[0] + q * 1.62, s[1] + .35, yz)], [.30, .28, .24, .2, .12, .02], "bacak", "b%d.%s" % (i, S), 9, 18)
        h = SEG[0]
        for S, q in sides():
            tup(Pp, [h + A(q * .7, 1.3, -.4), h + A(q * 1.35, 2.0, -.7), h + A(q * 1.05, 2.7, -.95), h + A(q * .45, 3.0, -1.05)], [.32, .3, .2, .02], "kiskac", "kis." + S, 9, 12); goz(Pp, h + A(q * .78, 1.45, .34), .27, unit(A(q * .55, .8, .15)), "head")
            tup(Pp, [h + A(q * .55, 1.6, -.45), h + A(q * .62, 1.75, -1.3), h + A(q * .58, 1.9, -2.2), h + A(q * .5, 2.0, -2.6)], [(.26, .18), (.22, .14), (.12, .08), (.01, .01)], "fang", "jaw", 8, 10)     # basin altinda sarkan kara zehir disi
            e = SEG[NS]; tup(Pp, [e + A(q * .2, .3, 0), e + A(q * .7, -.9, .3), e + A(q * 1.3, -2.1, .1)], [.2, .14, .02], "bacak", "s%d" % (NS - 1), 7, 9)
        cubuk(Pp, h + A(0, .4, .62), (0, -.05, 1), 1.0, .36, "head")
    elif T_ == 'tokaku':
        for i in range(46):                    # kabuk ustunde geriye yatik dikenler
            a = rg.uniform(-1.25, 1.25); b = rg.uniform(-1.1, 1.2); n = unit(A(math.sin(a) * math.cos(b) / 2.5, math.sin(b) / 2.9, math.cos(a) * math.cos(b) / 1.75)); o = A(0, -.2, 3.2) + A(math.sin(a) * math.cos(b) * 2.5, math.sin(b) * 2.9, math.cos(a) * math.cos(b) * 1.75) * .97
            if o[2] < 3.4: continue
            L = rg.uniform(.45, .9); tup(Pp, [o - n * .1, o + n * L * .5 + A(0, -.25, 0) * L, o + n * L + A(0, -.6, 0) * L], [.2, .12, .01], "diken", "hips", 6, 4)
        for k in range(5): a = (k - 2) * .45; P, T, l = blade(1.5, .55, 5, .05, .2, .08); Pp.add(place(P, A(math.sin(a) * .3, -6.1, 1.4), A(math.sin(a), -1, -.25), A(0, -.2, 1)), T, "yelpaze", "kule", l)
        for S, q in sides():
            tup(Pp, [(q * 2.8, 4.6, 3.75), (q * 2.6, 5.8, 4.2), (q * 2.3, 7.0, 3.35)], [(.62, .55), (.46, .42), (.05, .05)], "kiskac2", "parmak." + S, 10, 10); goz(Pp, A(q * .98, 3.45, 5.2), .3, unit(A(q * .3, .9, .1)), "sap." + S)
            tup(Pp, [(q * .35, 3.3, 3.5), (q * 1.0, 5.0, 4.6), (q * 2.2, 7.5, 5.6), (q * 3.6, 10.5, 5.9), (q * 4.6, 13.0, 5.4)], [.14, .1, .08, .05, .02], "anten", "head", 6, 24)
            tup(Pp, [(q * .2, 3.4, 3.3), (q * .6, 4.6, 3.9), (q * 1.0, 5.6, 4.0)], [.09, .07, .02], "anten", "head", 6, 8)
            for k in range(4): tup(Pp, [(q * (.18 + .22 * k), 3.25, 2.55), (q * (.2 + .24 * k), 3.5, 2.05), (q * (.16 + .22 * k), 3.42, 1.7)], [.13, .1, .02], "dis", "jaw", 6, 6)
        tup(Pp, [(.3, 3.0, 2.3), (.35, 3.4, 1.3), (.25, 3.9, .4), (.05, 4.4, -.1)], [(.36, .28), (.3, .24), (.18, .14), (.01, .01)], "cubuk", "jaw", 10, 14)       # cenenin altinda kara alici sivri
        cubuk(Pp, (-.6, .2, 4.85), (-.1, -.25, 1), 1.0, .3, "hips"); cubuk(Pp, (.9, -1.4, 4.7), (.2, -.3, 1), .9, .27, "hips")
    else:
        sp = lambda u, a: 1 + .30 * max(0, math.cos(2 * (a - u * 15.))) ** 2 * (1 - u * .5); tup(Pp, [(0, 3.4, 12.42), (0, 4.6, 12.42), (0, 6.4, 12.25), (0, 8.6, 12.0)], [.62, .55, .38, .02], "gaga", "gaga", 20, 46, sp)
        tup(Pp, [(0, 3.3, 12.9), (0, 3.6, 13.6), (0, 4.0, 14.3), (0, 4.5, 14.7)], [(.32, .42), (.26, .3), (.14, .16), (.01, .01)], "boynuzk", "head", 10, 12)      # gaga dibinden yukari kalkan boynuz
        for i in range(40): a = rg.uniform(-1.6, 1.6); y = rg.uniform(1.6, 3.0); z = rg.uniform(12.0, 13.2); n = unit(A(math.sin(a), -.3, math.cos(a) + .3)); P, T, l = blade(rg.uniform(.7, 1.2), .25, 4, -.1, .3, .05); Pp.add(place(P, A(math.sin(a) * .85, y, z), A(n[0] * .4, -.9, .2), n), T, "ortu", "head", l)
        for i in range(70): a = rg.uniform(-2.6, 2.6); y = rg.uniform(1.6, 2.8); z = rg.uniform(9.2, 11.6); n = unit(A(math.sin(a), .3, math.cos(a))); P, T, l = blade(rg.uniform(.8, 1.3), .3, 4, -.1, .3, .05); Pp.add(place(P, A(math.sin(a) * .7, y, z), A(n[0] * .4, -.3, -.8) + n * .3, n), T, "ortu", "neck_01" if z < 10.4 else "neck_02", l)
        for i in range(9): a = (i - 4) * .17; P, T, l = blade(4.2 - abs(i - 4) * .25, .55, 6, -.05, .15, .06); Pp.add(place(P, A(math.sin(a) * .8, -2.6, 7.3), A(math.sin(a), -1, -.32), A(0, -.2, 1)), T, "kuyruk", "kuyruk", l)
        tup(Pp, [(1.12 * math.cos(t), 1.8 - .65 * 1.12 * math.sin(t), 8.95 + .76 * 1.12 * math.sin(t)) for t in np.linspace(0, math.tau, 17)], [.24] * 17, "tasma", "neck_01", 8, 40)
        cubuk(Pp, (0, .75, 9.3), (0, -.55, 1), 1.3, .34, "neck_01")
        for S, q in sides():
            goz(Pp, A(q * .68, 3.15, 12.7), .26, unit(A(q * .85, .5, .05)), "head")
            for i in range(19):                    # el ve kol telekleri
                u = i / 18; x = 1.6 + 8.2 * u; y = np.interp(x, [1.6, 4.2, 7.6, 9.8], [.7, .5, -.5, -1.5]); L = 3.0 + 2.3 * u ** 1.3; yon = unit(A(q * (.05 + 1.05 * u ** 2), -1, -.03)); b = "kan1." if x < 4.2 else ("kan2." if x < 7.6 else "kan3.")
                P, T, l = blade(L, .48, 6, -.04, .12, .05, lambda v: min(1, v * 5 + .3) * (1 - max(0, v - .8) * 3.4) * (1 - .18 * max(0, math.sin(v * 17)) ** 4)); Pp.add(place(P, A(q * x, y, 8.95 - .01 * i), yon, A(0, 0, 1)), T, "telek", b + S, l)
                P, T, l = blade(L * .5, .5, 5, -.05, .16, .05); Pp.add(place(P, A(q * x, y + .15, 9.14 - .01 * i), yon, A(0, 0, 1)), T, "ortu", b + S, l)
        for i in range(90): a = rg.uniform(-2.6, 2.6); y = rg.uniform(-.6, 1.8); n = A(math.sin(a), .3, math.cos(a)); P, T, l = blade(rg.uniform(.9, 1.4), .32, 4, -.1, .3, .05); Pp.add(place(P, A(math.sin(a) * 1.3, y, 7.95 + math.cos(a) * 1.35), A(n[0] * .4, -.8, -.35) + n * .3, n), T, "ortu", "chest", l)


def pose_fn(rig):
    T0 = {k: v.copy() for k, v in rig.Tl.items()}
    def pose(o, ts=0.):
        p = Pose(rig); g = lambda k, d=0.: o.get(k, d); p.Tr["hips"] = V(g("hx"), g("hy"), g("hz")); p.D["hips"] = qz(g("yaw")) @ qx(g("pitch")) @ qy(g("roll")); t = g("faz", ts)
        if T_ == 'andon':
            for i in range(NS):
                s = 1 if i > 5 else -1; am = g("dal", 5.); p.D["s%d" % i] = qz(am * math.sin(t * 2 * math.pi - i * .75)) @ qx((g("kalk") if i < 3 else 0) + (g("kuy") if i > 8 else 0))
                if i:
                    for S, q in sides(): w = 2 * math.pi * t - i * .8 + (0 if q > 0 else math.pi); sw = g("adim"); p.D["b%d.%s" % (i, S)] = qz(q * sw * math.sin(w) + (1 - min(1, sw / 10)) * 3 * math.sin(ts * 2 + i)) @ qy(-q * max(0, math.cos(w)) * sw * .55)
            p.D["head"] = qx(g("hp")) @ qz(g("hyaw"))
            for S, q in sides(): p.D["kis." + S] = qz(-q * g("ac")); p.D["ant." + S] = qz(q * (6 * math.sin(ts * 3 + q) + g("ant"))) @ qx(5 * math.sin(ts * 2.3 + q))
        elif T_ == 'tokaku':
            p.D["kule"] = qx(g("kp") - .25 * g("pitch")) @ qy(g("kr")); p.D["head"] = qx(g("hp")) @ qz(g("hyaw")); p.D["jaw"] = qx(8 * math.sin(ts * 5) - g("jaw"))
            for S, q in sides():
                p.D["sap." + S] = qx(5 * math.sin(ts * 2 + q) + g("sap")) @ qy(q * 4 * math.sin(ts * 1.3)); p.D["kol1." + S] = qz(q * g("ka" + S)) @ qx(g("kh" + S)); p.D["kol2." + S] = qz(q * g("kb" + S)) @ qx(g("kh" + S) * .3); p.D["parmak." + S] = qx(g("ac" + S, 8.))
                for i in range(4): d = g("f%d%s" % (i, S), (0, 0, 0)); p.ik2("u%d.%s" % (i, S), "a%d.%s" % (i, S), T0["a%d.%s" % (i, S)] + V(d), (q * .5, 0, 1))
        else:
            p.D["chest"] = qx(g("bend")); p.D["neck_01"] = qx(g("np")) @ qz(g("ny")); p.D["neck_02"] = qx(g("np2")); p.D["head"] = qx(g("hp") - .0 * g("np")) @ qz(g("hyaw")); p.D["gaga"] = Quaternion((0, .998, -.06), math.radians(g("bur"))); p.D["kuyruk"] = qx(g("kuy")) @ qz(g("tz"))
            kt = g("katla")
            for S, q in sides(): k = g("kan"); p.D["kan1." + S] = qz(q * -62 * kt) @ qy(-q * (k - 46 * kt)); p.D["kan2." + S] = qz(q * 118 * kt) @ qy(-q * g("kan2", k * .5)); p.D["kan3." + S] = qz(q * -128 * kt) @ qy(-q * g("kan3", k * .4))
            for S, q in sides():
                d = g("f" + S, (0, 0, 0, 0))
                if g("uc") > .5: p.D["ust." + S] = qx(-55); p.D["alt." + S] = qx(-28); p.D["ayak." + S] = qx(-60)
                else: p.ik2("ust." + S, "alt." + S, V(q * 1.0, -.7, .5) + V(d[:3]), (0, -1, .1)); p.orient("ayak." + S, qx(d[3]))
        return p
    return pose


def hareket(rig):
    pose = pose_fn(rig); sp = {}
    def K(nm, n, rel=None, base=None, **k): rig.keyed(pose, nm, n, {a: v for a, v in k.items() if a[:2] != "f_"}, rel, base=lambda f: {**(base(f) if base else {}), **{"f" + a[2:]: tuple(curve(c, f) for c in v) for a, v in k.items() if a[:2] == "f_"}})
    if T_ == 'andon':
        ad = lambda n, sw, dl: (lambda f: pose(dict(faz=f / n, adim=sw, dal=dl, hp=3 * Sn(f / n)), f / FPS)); rig.clip("idle", 120, lambda f: pose(dict(faz=f / 120, adim=0, dal=3, hp=4 * Sn(f / 120, 2), kalk=2 * Sn(f / 120), ac=6 + 6 * Sn(f / 120, 2)), f * math.tau / 120), True)
        rig.clip("idle_aggro", 60, lambda f: pose(dict(faz=f / 60, adim=0, dal=5, kalk=7 + 2 * Sn(f / 60), hp=-14, ac=24 + 8 * Sn(f / 60, 3)), f * math.tau / 60), True); rig.clip("walk", 30, ad(30, 20, 6), True, speed=2 * 1.75 * math.sin(math.radians(20)) / (.5 * 1.)); rig.clip("run", 16, ad(16, 28, 9), True, speed=2 * 1.75 * math.sin(math.radians(28)) / (.5 * 16 / 30))
        bz = lambda f: dict(faz=0, dal=3)
        K("attack_a", 32, 13, bz, kalk=E((0, 0), (9, 11), (13, -9), (18, -7), (32, 0)), hy=E((0, 0), (9, -1), (13, 2.0), (18, 1.7), (32, 0)), hp=E((0, 0), (9, -20), (13, 10), (32, 0)), ac=E((0, 6), (9, 46), (13, -8), (32, 6)))
        K("attack_b", 36, 18, bz, kuy=E((0, 0), (11, 24), (18, -4), (36, 0)), yaw=E((0, 0), (11, -22), (18, 40), (25, 34), (36, 0)), dal=E((0, 0), (11, 9), (18, -8), (36, 0)), ac=E((0, 6), (36, 6)))
        K("hit", 18, None, bz, hy=E((0, 0), (4, -.9), (18, 0)), kalk=E((0, 0), (4, 8), (18, 0)), ac=E((0, 6), (4, 30), (18, 6))); K("roar", 46, 16, bz, kalk=E((0, 0), (9, -5), (16, 15), (36, 13), (46, 0)), hp=E((0, 0), (16, -30), (36, -26), (46, 0)), ac=E((0, 6), (16, 50), (36, 44), (46, 6)))
        rig.clip("stun", 60, lambda f: pose(dict(dal=4, faz=f / 60, kalk=-6 + 2 * Sn(f / 60), hyaw=16 * Sn(f / 60), ac=20), f * math.tau / 60), True); K("summon", 36, None, bz, hz=E((0, -3.6), (8, .9), (14, 0), (36, 0)), kalk=E((0, 16), (10, 14), (20, -3), (36, 0)), ac=E((0, 40), (20, 30), (36, 6)))
        K("death", 60, None, bz, kalk=E((0, 0), (10, 14), (26, -9), (60, -9)), roll=E((0, 0), (14, 10), (34, 14), (60, 14)), dal=E((0, 0), (30, 12), (60, 13)), hz=E((0, 0), (20, 0), (34, -.5), (60, -.5)), ac=E((0, 6), (12, 40), (40, 24), (60, 24)))
        K("sk_ozel", 60, 30, bz, hz=E((0, 0), (8, .3), (18, -5.5), (24, -5.5), (30, 1.6), (38, .2), (60, 0)), pitch=E((0, 0), (8, 6), (18, -24), (24, 26), (30, 24), (44, 0), (60, 0)), kalk=E((0, 0), (18, -10), (24, 10), (32, 14), (60, 0)), ac=E((0, 6), (24, 10), (29, 50), (33, -6), (60, 6)))
    elif T_ == 'tokaku':
        def yur(n, a):
            def fn(f):
                t = f / n; o = dict(hz=.08 * Sn(t, 2), roll=1.6 * Sn(t), kr=2.4 * Sn(t, 1, -.7), khR=4, khL=4)
                for i in range(4):
                    for S, q in sides(): dy, dz, _, _ = gait_foot(t, (i * .5 + (.5 if q > 0 else 0)) % 1, .55, a, .7); o["f%d%s" % (i, S)] = (0, dy, dz)
                return pose(o, f * math.tau / n)
            return fn
        rig.clip("walk", 30, yur(30, .8), True, speed=1.6 / .55); rig.clip("run", 15, yur(15, 1.0), True, speed=2.0 / (.55 * .5)); rig.clip("idle", 120, lambda f: pose(dict(hz=.06 * Sn(f / 120, 2), kr=1.2 * Sn(f / 120), khR=3 * Sn(f / 120, 2), khL=3 * Sn(f / 120, 2, 1), acR=8 + 6 * Sn(f / 120, 3), acL=8 + 6 * Sn(f / 120, 2)), f * math.tau / 120), True)
        rig.clip("idle_aggro", 60, lambda f: pose(dict(hz=.35 + .07 * Sn(f / 60, 2), kaR=14, kaL=14, khR=24 + 4 * Sn(f / 60), khL=24 + 4 * Sn(f / 60, 1, 2), acR=26 + 10 * Sn(f / 60, 3), acL=26 + 10 * Sn(f / 60, 3, 2), kr=2 * Sn(f / 60)), f * math.tau / 60), True)
        K("attack_a", 32, 13, None, khR=E((0, 0), (9, 34), (13, -6), (32, 0)), kaR=E((0, 0), (9, -30), (13, 24), (20, 20), (32, 0)), acR=E((0, 0), (9, 36), (13, -12), (32, 0)), yaw=E((0, 0), (9, -12), (13, 16), (32, 0)), hy=E((0, 0), (9, -.5), (13, 1.2), (32, 0)), kr=E((0, 0), (13, -5), (18, 3), (32, 0)))
        K("attack_b", 40, 20, None, khR=E((0, 0), (14, 58), (20, -16), (28, -12), (40, 0)), khL=E((0, 0), (14, 58), (20, -16), (28, -12), (40, 0)), hz=E((0, 0), (14, .9), (20, -.8), (28, -.5), (40, 0)), kp=E((0, 0), (14, 4), (20, -6), (27, 2), (40, 0)))
        K("hit", 18, None, None, hy=E((0, 0), (4, -.7), (18, 0)), kp=E((0, 0), (4, 8), (10, -4), (18, 0)), sap=E((0, 0), (4, -40), (18, 0))); K("roar", 46, 16, None, khR=E((0, 0), (16, 60), (36, 56), (46, 0)), khL=E((0, 0), (16, 60), (36, 56), (46, 0)), acR=E((0, 0), (16, 34), (21, 0), (26, 34), (31, 0), (36, 30), (46, 0)), acL=E((0, 0), (16, 34), (21, 0), (26, 34), (31, 0), (36, 30), (46, 0)), hz=E((0, 0), (16, .9), (36, .8), (46, 0)))
        rig.clip("stun", 60, lambda f: pose(dict(hz=-.9, roll=4 * Sn(f / 60), kr=6 * Sn(f / 60, 1, 1), khR=-14, khL=-14, sap=-25), f * math.tau / 60), True); K("summon", 36, None, None, hz=E((0, 3), (8, 0), (12, -1.2), (20, .2), (36, 0)), kp=E((0, 0), (12, -5), (18, 4), (36, 0)), **{"f_%d%s" % (i, S): (Z0, Z0, E((0, 3), (8, 0), (9, 0))) for i in range(3) for S in "RL"})
        K("death", 60, None, None, hz=E((0, 0), (10, .4), (26, -1.5), (60, -1.5)), roll=E((0, 0), (26, 9), (60, 10)), kr=E((0, 0), (26, 7), (32, 4), (60, 5)), khR=E((0, 0), (10, 30), (28, -26), (60, -26)), khL=E((0, 0), (10, 30), (28, -22), (60, -22)), sap=E((0, 0), (30, -60), (60, -60)))
        K("sk_ozel", 60, 18, None, hp=E((0, 0), (12, -14), (18, 10), (44, 8), (60, 0)), jaw=E((0, 0), (12, 0), (18, 34), (44, 30), (54, 0)), hz=E((0, 0), (12, .6), (18, -.4), (44, -.3), (60, 0)), pitch=E((0, 0), (12, 8), (18, -3), (60, 0)), kaR=E((0, 0), (18, -24), (44, -22), (60, 0)), kaL=E((0, 0), (18, -24), (44, -22), (60, 0)))
    else:
        yer = dict(katla=1.); U = dict(uc=1.)
        rig.clip("idle", 120, lambda f: pose(dict(yer, hz=.08 * Sn(f / 120, 2), np=3 * Sn(f / 120, 1), hp=4 * Sn(f / 120, 2), hyaw=16 * Sn(f / 120), kuy=3 * Sn(f / 120, 2)), f * math.tau / 120), True); rig.clip("idle_aggro", 60, lambda f: pose(dict(katla=.55 + .05 * Sn(f / 60, 2), hz=-.5, np=-14 + 3 * Sn(f / 60, 2), np2=10, bur=360 * f / 60, kuy=8), f * math.tau / 60), True)
        def yur(n, a, l):
            def fn(f):
                t = f / n; o = dict(yer, hz=.15 * Sn(t, 2) - .2, np=5 * Sn(t, 2, .8), hp=-4 * Sn(t, 2, .8))
                for S, of in (("R", 0), ("L", .5)): dy, dz, pt, _ = gait_foot(t, of, .58, a, l); o["f" + S] = (0, dy, dz, pt * 1.6)
                return pose(o, f * math.tau / n)
            return fn
        rig.clip("walk", 36, yur(36, 1.7, 1.6), True, speed=3.4 / (.58 * 1.2)); rig.clip("run", 20, yur(20, 2.1, 2.2), True, speed=4.2 / (.58 * 2 / 3))
        rig.clip("fly", 30, lambda f: pose(dict(U, kan=6 + 34 * Sn(f / 30), kan2=20 * Sn(f / 30, 1, -.8), kan3=24 * Sn(f / 30, 1, -1.4), hz=-.5 * Sn(f / 30, 1, -.5), pitch=-4, np=-22, np2=-24, hp=34, kuy=5 * Sn(f / 30, 1, -1)), f * math.tau / 30), True)
        K("attack_a", 32, 13, lambda f: yer, np=E((0, 0), (8, 22), (10, 24), (13, -44), (18, -38), (32, 0)), np2=E((0, 0), (9, 16), (13, -30), (32, 0)), hp=E((0, 0), (9, -20), (13, 36), (32, 0)), bur=E((0, 0), (8, 90), (20, 900), (32, 1080)), hy=E((0, 0), (9, -.5), (13, .8), (32, 0)))
        K("attack_b", 36, 18, None, katla=E((0, 1), (8, 0), (28, 0), (36, 1)), kan=E((0, 0), (12, 46), (18, -30), (26, -12), (36, 0)), hz=E((0, 0), (12, .3), (18, -.4), (36, 0)), np=E((0, 0), (12, 8), (18, -12), (36, 0)))
        K("hit", 18, None, lambda f: yer, hy=E((0, 0), (4, -.7), (18, 0)), np=E((0, 0), (4, 18), (18, 0)), hyaw=E((0, 0), (4, 20), (18, 0))); K("roar", 46, 16, None, katla=E((0, 1), (14, 0), (36, 0), (46, 1)), kan=E((0, 0), (16, 34), (36, 28), (46, 0)), np=E((0, 0), (9, -10), (16, 16), (36, 14), (46, 0)), hp=E((0, 0), (16, 12), (36, 10), (46, 0)), bur=E((0, 0), (46, 720)))
        rig.clip("stun", 60, lambda f: pose(dict(katla=.75, hz=-.8, np=-26, hyaw=22 * Sn(f / 60), roll=4 * Sn(f / 60), kuy=-8), f * math.tau / 60), True); K("summon", 36, None, None, hz=E((0, 5), (11, 0), (14, -1.2), (36, 0)), katla=E((0, 0), (14, 0), (28, 1), (36, 1)), kan=E((0, 40), (9, -10), (16, 16), (28, 0), (36, 0)), **{"f_" + S: (Z0, Z0, E((0, 5), (10, 0), (11, 0)), Z0) for S in "RL"})
        K("death", 60, None, None, hz=E((0, 0), (10, -.6), (28, -5.6), (60, -5.6)), roll=E((0, 0), (28, 16), (60, 18)), katla=E((0, 1), (10, .4), (30, .7), (60, .7)), np=E((0, 0), (10, 10), (30, -60), (60, -64)), np2=E((0, 0), (30, -26), (60, -28)), hp=E((0, 0), (30, 40), (60, 44)))
        K("sk_ozel", 54, 24, lambda f: U, pitch=E((0, 0), (12, 22), (18, -34), (34, -30), (54, 0)), np=E((0, -22), (12, -10), (20, -44), (36, -44), (54, -22)), np2=E((0, -24), (20, -30), (54, -24)), hp=E((0, 34), (20, 60), (36, 60), (54, 34)), kan=E((0, 6), (10, 44), (17, -14), (36, -12), (46, 30), (54, 6)), katla=E((0, 0), (18, .35), (36, .35), (44, 0), (54, 0)), bur=E((0, 0), (12, 200), (40, 3240), (54, 3600)))


def rinnegan(loc):
    """mor halkali goz: acik eflatun zemin, dort koyu halka, ortada nokta"""
    a, ex, ez = loc.T; w = lambda m, q, c: np.where(np.asarray(m)[:, None], q, c); r = a / 1.05
    ec = mix(np.repeat(C("#b9a3d4")[None], len(a), 0), C("#ddd0ec"), np.clip(.55 - ez * .8, 0, 1)); ring = np.abs(((r * 4.3 + .15) % 1) - .5) > .38
    ec = w(ring & (r < 1.0), C("#4b2f6e"), ec); ec = w(r < .07, C("#2a1840"), ec); ec = w(np.hypot(ex + .3, ez - .3) < .09, C("#ffffff"), ec); ec = w(a > 1.08, C("#1a1210"), ec); return ec


def paint(M, d):
    t = M.t; P, N, loc, tag = t["P"], t["N"], t["loc"], t["tag"]; x, y, z = P.T; v = light_val(t, .07, .8); w = lambda m, q, c: np.where(np.asarray(m)[:, None], q, c); G = lambda a, vv=None, th=(.40, .60, .90), sf=.025: tones(v if vv is None else vv, [C(h) for h in a], th, sf)
    CUB = ("#1d1d22", "#2e2e35", "#45454e", "#62626c"); TUR = ("#9a4410", "#d0661a", "#ec8a2c", "#f8ad5a")
    if T_ == 'andon':
        c = G(("#161a26", "#22283a", "#30384e", "#434c66")); c = w(np.isin(tag, ["kafa", "kiskac"]), G(TUR), c)
        bc = tag == "bacak"; c = w(bc, G(TUR), c); c = w(bc & (np.abs(((loc[:, 0] * 3.0) % 1) - .5) > .46), C("#7a3008"), c); c = w(np.isin(tag, ["fang"]), G(("#1c1c22", "#2e2e36", "#45454f")), c)
        c = w((tag == "kafa") & (np.abs(z - SEG[0][2] - .02 + .3 * np.abs(x) ** 2 * .1) < .035) & (y > SEG[0][1] + 1.3), C("#5a2408"), c)
    elif T_ == 'tokaku':
        KIR = ("#3a171c", "#572530", "#70333c", "#8a4650"); c = G(KIR); c = w((N[:, 2] < -.3) & np.isin(tag, ["govde", "kuyruk", "kafa"]), G(("#857c62", "#b7ad8e", "#d2c9aa", "#e6dfc6")), c)
        c = w((tag == "kuyruk") & (N[:, 2] < -.3) & (np.abs(np.sin(y * 2.9)) < .12), C("#5a5140"), c); c = w(tag == "diken", G(("#2c1015", "#45202a", "#5c2c36")), c); c = w(tag == "yelpaze", G(KIR), c)
        c = w(np.isin(tag, ["kiskac", "kiskac2", "kol", "bacak"]), G(("#40191f", "#5e2a33", "#783842", "#924c56")), c); c = w((tag == "bacak") & (np.abs(z - 4.0) < .12), C("#2a0e12"), c)
        c = w(tag == "anten", G(("#4a1e25", "#6e3540")), c); c = w(tag == "sap", G(KIR), c); c = w(tag == "dis", G(("#a89e82", "#d8d0b4", "#efe9d6")), c)
    else:
        GRI = ("#3a3a36", "#55554e", "#6c6c64", "#84847a"); c = G(GRI); c = w((N[:, 2] < -.1) & np.isin(tag, ["govde", "but"]), G(("#4a4a44", "#66665e", "#7c7c73")), c)
        HAK = ("#6a5c30", "#988850", "#bcad72", "#dccf98"); c = w(tag == "bacak", G(HAK), c); c = w((tag == "bacak") & (np.abs(np.sin(z * 6.5)) < .14), C("#4e4322"), c)
        sp = np.cos(2 * (loc[:, 1] * math.tau - loc[:, 0] * 15.)); c = w(tag == "gaga", tones(.5 * v + .25 + .25 * sp, [C(h) for h in HAK], (.34, .55, .78), .03), c); c = w((tag == "gaga") & (sp > .93), C("#5a4c26"), c); c = w(tag == "boynuzk", G(HAK), c)
        c = w(tag == "telek", G(("#36362f", "#4f4f47", "#66665d", "#7e7e74"), v + .1 * (1 - np.abs(loc[:, 1]))), c); c = w(tag == "ortu", G(("#3f3f39", "#5a5a52", "#727269", "#8c8c82"), v + .12 * (loc[:, 0] - .4)), c); c = w(tag == "kuyruk", G(GRI), c)
        c = w(np.isin(tag, ["telek", "kuyruk"]) & (np.abs(loc[:, 1]) < .05), C("#24241f"), c); c = w(tag == "tasma", G(("#1a1a1e", "#26262c", "#34343b")), c)
    c = w(tag == "cubuk", G(CUB, vv=v + .2 * (loc[:, 0] > .75)), c); c = w((tag == "cubuk") & (np.abs(loc[:, 0] - .73) < .025), C("#101014"), c)
    c = w(tag == "kapak", np.where((loc[:, 0] < .12)[:, None], C("#141012"), mix(c, C("#000000"), .0 * x + .2)), c)
    c = w(tag == "eye", rinnegan(loc), c)
    img = M.save_tex(AD + "_renk", c, os.path.join(d, "tex")); M.obj.data.materials.append(mat_tex("M_" + AD, img))


def build():
    reset(); d = outdir(AD); B = bones(); c = sculpt(); P, T = sculpt_to_mesh(c, .10, 5200 if T_ != 'andon' else 4200); W, tags = skin_sculpt(c, P, T, B, soft=.22, it=5); M = Model(AD, B); M.add(P, T, W, tags); Pp = Parts(); parcalar(Pp); M.add_parts(Pp); M.ic = np.zeros(len(M.P)); finish2(M, 2048, [], M.ic, tur=2)
    paint(M, d); arm = build_arm(AD + "_rig", B); M.Wn = bind(M.obj, arm, M.W, M.bn); rig = Rig(arm, B); hareket(rig); finalize(AD, M, rig, arm, d, None, {"olcek": OL, "yukseklik_m": BOY, "kaynak": "refs/summons_pain/" + AD})


build()
