from zirh import *
# ------------------------------------------------------------------ 8 Düğüm Ustası: kalın örgü halatlar, püsküller, tahta takozlar
def tassel(p, o, L, r, d=(0, -1, 0)):
    d = V(d).normalized(); o = V(o); p.sph(o, r * 1.15, KENAR, 8, 6); p.lathe([(r * .7, 0), (r * 1.0, .012), (r * .8, .026)], KENARK, 9, o + d * r * .7, d)
    p.lathe([(r * .8, 0), (r * 1.15, L * .5), (r * 1.5, L), (r * .6, L * .96)], ACIK, 9, o + d * (r * .7 + .024), d, roles=lambda i, k: (ACIK if k % 3 else KENAR))
def knot(p, o, n, R, r):
    M = frame(o, n); lob = lambda t: M @ V(((sin(t) + 2 * sin(2 * t)) * R / 3, (cos(t) - 2 * cos(2 * t)) * R / 3, -sin(3 * t) * r * 1.1))
    p.rope([lob(TAU * i / 24) for i in range(25)], r, KENAR, KENARK, 22, sub=3)
def a8(t3, t4, t5):
    with Omuz(t3, 0.84, 0.035) as p:
        for k in range(4):
            R = .075 + .034 * k; y = .115 - .05 * k; p.rope([(.02 + .012 * k + cos(a) * R, y - .025 * cos(a), sin(a) * R * 1.12) for a in [TAU * i / 12 for i in range(13)]], .03, [KENAR, ANA][k % 2], [KENARK, PLAKA][k % 2], 12)
        p.sph((.02, .1, 0), .085, PLAKA, 14, 8); knot(p, (.02, .165, 0), (0, 1, 0), .06, .015)
        for z in (-.09, 0, .09): tassel(p, (.19 - abs(z) * .3, -.075, z), .1, .02, (.4, -1, 0))
    p = t3; p.bone = "Chest"
    for sg in (1, -1):
        p.rope([tp(sg * 1.0, 1.42, .035), tp(sg * .62, 1.33, .05), tp(sg * .5, 1.2, .05), tp(sg * .42, 1.1, .045), tp(0, 1.06, .045)], .021, ANA, PLAKA, 12)
        p.rope([tp(sg * 1.5, 1.36, .03), tp(sg * .95, 1.22, .04), tp(sg * .6, 1.09, .04)], .017, KENAR, KENARK, 9)
    knot(p, tp(0, 1.045, .06), (0, 0, 1), .06, .015); p.bone = "UpperChest"
    for k in range(2): p.rope([(sin(a) * (.15 + .02 * k), 1.45 - .035 * k, -.03 + cos(a) * (.135 + .02 * k)) for a in [TAU * i / 12 for i in range(13)]], .024, [KENAR, ANA][k], [KENARK, PLAKA][k], 14)
    p = t4; p.bone = "Hips"
    for k in range(3): p.rope([hip(TAU * i / 14, 1.0 - .045 * k, .022 + .014 * k) for i in range(15)], .028, [ANA, KENAR, ANA][k], [PLAKA, KENARK, PLAKA][k], 18)
    def pl(i, a):
        L = [.36, .26, .4, .28, .38, .26, .36][i]; o = hip(a, .9, .05); e = hip(a, .9 - L * .62, .1)
        p.rope([o, o.lerp(e, .5) + nout(a) * .015, e], .024, [ANA, KENAR][i % 2], [PLAKA, KENARK][i % 2], 5); tassel(p, e, L * .34, .03)
        if i % 2 == 0: p.box((0, 0, 0), (.07, .035, .05), ACIK, frame(o.lerp(e, .5) + nout(a) * .02, nout(a)), KENAR, .2)
    skirt(p, [.25, .66, 1.08, 1.5, 1.92, 2.35, 2.78], pl)
    p = t5; p.bone = "UpperChest"   # sırtta dev fiyonk düğümü
    for sg in (1, -1):
        for (rx, ry, cx, cy, ro) in ((.26, .13, .28, 1.58, 0), (.2, .1, .24, 1.3, 1)):
            p.rope([V((sg * (cx * .15 + cx * 1.7 * (0.5 - .5 * cos(t))), cy - .12 + (cy - 1.35) * .5 * (1 - cos(t)) + ry * sin(t), -.26 - .03 * sin(t))) for t in [TAU * i / 12 for i in range(13)]], .034, [ANA, KENAR][ro], [PLAKA, KENARK][ro], 14)
        p.rope([(sg * .03, 1.4, -.27), (sg * .1, 1.15, -.3), (sg * .17, .85, -.3)], .03, ANA, PLAKA, 9); tassel(p, (sg * .175, .82, -.3), .18, .04)
    p.sph((0, 1.43, -.26), (.075, .085, .06), KENAR, 14, 8)

# ------------------------------------------------------------------ 9 Sazan Pulu
def scale_(p, o, n, up, s, role, trim=KENAR):
    ol = [(-.5, .55), (.5, .55), (.56, .0), (.36, -.38), (0, -.6), (-.36, -.38), (-.56, .0)]; p.slab([(x * s, y * s) for x, y in ol], s * .17, role, frame(o, n, up) @ rot(X, -14), trim, inset=s * .1)
def a9(t3, t4, t5):
    with Omuz(t3, .9, .032) as p:
        c = V((.01, .0, 0)); p.sph(c, (.13, .135, .14), PLAKA, 14, 8)
        for r in range(5):
            th = .22 + .36 * r; n = [3, 6, 9, 10, 9][r]
            for i in range(n):
                a = TAU * (i + .5 * (r % 2)) / n if r < 2 else lerp(-1.9, 1.9, (i + .25 * (r % 2)) / (n - 1)); d = V((sin(th) * cos(a), cos(th), sin(th) * sin(a)))
                scale_(p, c + d * .143, d, V((0, 1, 0)) if r else V((-1, .2, 0)), .088, [ANA, PLAKA, ACIK][(i + r) % 3] if r % 2 else ANA)
        p.ref = (0, 0, 9)   # dışa yatık kuyruk yüzgeci
        for k in range(3): p.plate(lambda u, v: V((.02 + .05 * k + .05 * u + .1 * v, .125 - .03 * k - .02 * u + (.11 - .015 * k) * v * (1 - .45 * u), (k - 1) * .035)), 1, 2, .012, [KENAR, ACIK, KENAR][k], back=[KENAR, ACIK, KENAR][k])
        p.ref = None
    p = t3; p.bone = "Chest"; p.mir = True
    for r in range(4):
        for i in range(5): a = .6 + .23 * (i + .5 * (r % 2)); scale_(p, tp(a, 1.375 - .062 * r, .032), nout(a), (0, 1, 0), .082, [ANA, PLAKA, ACIK][(i * 2 + r) % 3])
    p.mir = False; gorget(p, .125, 1.44, .05, KENAR, ACIK, .04, .7)
    p = t4; belt(p); p.mir = True
    for r in range(5):
        for i in range(8): a = pi * (i + .5 * (r % 2) + .25) / 8; legbone(p, a); scale_(p, hip(a, .92 - .07 * r, .028 + .02 * r), nout(a) + V((0, .12, 0)), (0, 1, 0), .1, [ANA, PLAKA, ANA, ACIK][(i + r * 2) % 4])
    p.bone = "LeftLowerLeg"; p.ref = (0, 0, 9)
    for i in range(3): p.plate(lambda u, v: jp("LeftLowerLeg") + V((.07 + .11 * v * (1 - .4 * u), -.05 - .09 * i - .07 * u + .07 * v, -.03 - .04 * v)), 1, 2, .01, KENAR if i % 2 == 0 else ACIK, back=ANA)
    p = t5; p.bone = "UpperChest"; p.mir = False   # sırt yüzgeci
    for i in range(9): p.spike((0, 1.0 + .06 * i, -.17), (0, .75, -1), .16 + .3 * sin(pi * (i + 1) / 11), .022, KENAR, (0, .25, 0), up=(1, 0, 0))
    p.ref = (9, 1.2, 0); p.plate(lambda u, v: V((0, 1.0 + .5 * u, -.16)) + V((0, .75, -1)).normalized() * v * (.14 + .27 * sin(pi * (u * .82 + .1))) + V((0, .06 * v * v, 0)), 8, 3, .014, ANA, ACIK, .1, .3, "d", back=ANA)
    p.mir = True; p.bone = "LeftLowerArm"; p.ref = (.5, 1.4, 9)
    p.plate(lambda u, v: jp("LeftLowerArm").lerp(jp("LeftHand"), .1 + .75 * u) + V((-.08 * v, .055 + .17 * v * (.45 + .55 * (1 - u)), -.06 * v)), 5, 2, .012, ANA, KENAR, .12, .3, "d", back=ANA); p.ref = None

# ------------------------------------------------------------------ 10 Yaşlı Kök: kütük, kök, kabuk ve filiz
def leaf(p, o, d, L, w, role=KENAR):
    d = V(d).normalized(); o = V(o); s = d.cross(V((0, 0, 1)) if abs(d.z) < .8 else V((0, 1, 0))).normalized(); n = s.cross(d)
    p.ref = tuple(o - n); p.plate(lambda u, v: o + d * L * v + s * (u - .5) * 2 * w * math.sqrt(max(0, sin(pi * min(1, v * .96 + .03)))) * (1 - .35 * v) + n * (.12 * L * (1 - (2 * u - 1) ** 2) - .15 * L * v * v), 2, 5, .006, role, back=KENARK); p.ref = None
def a10(t3, t4, t5):
    with Omuz(t3) as p:
        p.lathe([(.12, -.05), (.142, -.03), (.125, .03), (.118, .09), (.108, .1), (.0, .096)], PLAKA, 14, (.035, 0, 0), (.1, 1, 0), wob=lambda k, s: .9 + .2 * (k % 2), roles=[PLAKA, ANA, ANA, KENARK, ACIK])   # kesik kütük
        for R in (.03, .06, .088): p.ring((.046, .102, 0), R, .0045, KENARK, (.1, 1, 0), 18, 4)
        for i in range(7):
            a = -1.8 + .6 * i; p.tube([(.03 + cos(a) * .1, .05, sin(a) * .11), (.05 + cos(a) * .16, -.02, sin(a) * .16), (.07 + cos(a + .3) * .15, -.11, sin(a + .3) * .14), (.1 + cos(a + .1) * .17, -.17 - .04 * rnd(i), sin(a + .1) * .15)], [.024, .027, .018, .004], ANA if i % 2 else PLAKA, 7, 3)
        p.tube([(.09, .09, .03), (.12, .16, .04), (.1, .22, .02)], [.012, .009, .004], ANA, 6, 3); leaf(p, (.1, .21, .02), (.6, .7, .2), .11, .035); leaf(p, (.115, .17, .04), (-.4, .6, .8), .09, .03)
    p = t3; p.bone = "Chest"
    for sg in (1, -1):
        for i in range(5):
            y = 1.1 + .065 * i; p.tube([tp(sg * 2.6, y + .06, .015), tp(sg * 1.7, y + .02 * sin(i * 2), .03), tp(sg * 1.05, y + .035 * cos(i * 2.4), .036), tp(sg * (.5 + .05 * (i % 2)), y + .015, .03), tp(sg * .43, y + .05, .028)], [(.012, .014), (.02, .024), (.022, .026), (.015, .018), (.005, .006)], ANA if i % 2 else PLAKA, 7, 4)
    p.bone = "UpperChest"
    for i in range(9): a = lerp(.7, TAU - .7, i / 8); p.tube([(sin(a) * .13, 1.41, -.03 + cos(a) * .12), (sin(a) * .16, 1.47, -.03 + cos(a) * .145), (sin(a + .2) * .13, 1.53 + .03 * rnd(i), -.03 + cos(a + .2) * .12)], [.024, .018, .004], PLAKA if i % 2 else ANA, 6, 3)
    p = t4; p.bone = "Hips"
    for k in range(2): p.tube([hip(TAU * i / 14, .985 + .022 * sin(i * 2.2 + k * 3), .018) for i in range(15)], [.02 + .006 * (i % 2) for i in range(15)], [ANA, PLAKA][k], 7, 3)
    def pl(i, a):
        L = .3 + .16 * rnd(i, 4); rl = [PLAKA, ANA][i % 2]
        p.plate(lambda u, v: hip(a + (u - .5) * .36 * (1 - .3 * v), .97 - L * .9 * v + .02 * sin(u * 9 + i), .014 + .06 * v), 3, 4, .02, rl, back=KENARK, row=lambda x, y: ACIK if (x + y * 2 + i) % 5 == 0 else rl)
        p.tube([hip(a + .2, .99, .02), hip(a + .16, .84, .07), hip(a + .27, .72, .08), hip(a + .2, .97 - L * 1.25, .11)], [.02, .022, .015, .003], ANA if i % 2 == 0 else PLAKA, 6, 3)
    skirt(p, [.3, .72, 1.14, 1.56, 1.98, 2.4, 2.82], pl)
    p = t5; p.bone = "UpperChest"; p.mir = False   # sırtta budaklı, yapraklı ağaç
    p.tube([(0, 1.1, -.16), (.02, 1.35, -.24), (-.03, 1.62, -.27), (.03, 1.84, -.25)], [.06, .062, .046, .03], ANA, 9, 4)
    for i, (y, sg, L) in enumerate(((1.42, 1, .5), (1.5, -1, .55), (1.68, 1, .42), (1.76, -1, .36), (1.84, 1, .26))):
        b = V((0, y, -.26)); e = b + V((sg * L, L * .55, -.03)); m = b.lerp(e, .5) + V((0, -.05, .02)); p.tube([b, m, e], [.03, .021, .008], PLAKA if i % 2 else ANA, 7, 4)
        for k in range(4): t = .45 + .18 * k; q = b.lerp(e, t) + V((0, -.03 * (1 - t), 0)); leaf(p, q, (sg * .5 * (1 if k % 2 else -.3), .9 if k % 2 else -.4, .3), .17, .055, KENAR if k % 2 else ACIK)

# ------------------------------------------------------------------ 11 Su Dolabı: çark, dişli, tahta kanat
def gear(p, R, th, n, role=ANA, trim=KENAR):
    ol = []
    for k in range(n):
        for da, r in ((-.3, R * .86), (-.2, R), (.2, R), (.3, R * .86)): a = TAU * (k + da) / n; ol.append((cos(a) * r, sin(a) * r))
    p.slab(ol, th, role, None, trim, inset=th * .2)
    p.lathe([(R * .3, th * .3), (R * .34, th * .8), (R * .2, th * 1.1), (0, th * 1.1)], KENAR, 14, (0, 0, 0), (0, 0, 1), roles=[KENAR, KENARK, ACIK]); p.ring((0, 0, th * .5), R * .62, (.011, .008), KENAR, (0, 0, 1), 22, 4)
    for k in range(6): a = TAU * k / 6; p.sph((cos(a) * R * .47, sin(a) * R * .47, th * .5), .012, KOYU, 8, 5)
def a11(t3, t4, t5):
    with Omuz(t3) as p:
        drum(p, mv(.06, .055, 0) @ rot(Z, -28) @ rot(X, -90), lambda: gear(p, .165, .05, 12)); drum(p, mv(.03, .01, 0) @ rot(Z, -28) @ rot(X, -90), lambda: gear(p, .125, .05, 10, PLAKA, KENARK))
        p.plate(lambda u, v: V((cos(lerp(-1.3, 1.3, u)) * (.13 + .06 * v), -.0 - .12 * v, sin(lerp(-1.3, 1.3, u)) * (.14 + .04 * v))), 7, 2, .014, ANA, KENAR, .12, .4)
    p = t3; p.bone = "Chest"; p.mir = True
    drum(p, frame(tp(.72, 1.33, .03), nout(.72)), lambda: gear(p, .062, .02, 9, PLAKA)); drum(p, frame(tp(1.05, 1.24, .03), nout(1.05)), lambda: gear(p, .05, .02, 8, ANA))
    p.tube([tp(.75, 1.26, .03), tp(.72, 1.15, .035), tp(.95, 1.08, .03)], .012, KENAR, 7, 3); p.mir = False; gorget(p, .125, 1.44, .055, PLAKA, KENAR, .03)
    p = t4; belt(p, KENAR, ANA)
    def pl(i, a):   # tahta çark kanatları: menteşeli lataslar
        L = [.3, .36, .4, .36, .32][i]; f = lambda u, v: hip(a + (u - .5) * .5, .965 - L * v, .018 + .08 * v)
        for k in range(3): p.plate(lambda u, v: f(u * .3 + .35 * k, v * (1 - .1 * (k % 2))), 1, 3, .016, [ANA, PLAKA][k % 2], back=KENARK)
        for v0 in (.16, .78): p.plate(lambda u, w: f(u, v0 + .09 * w) + nout(a) * .013, 3, 1, .014, KENAR)
        for v0 in (.205, .825):
            for u in (.18, .82): p.sph(f(u, v0) + nout(a) * .022, .01, ACIK, 7, 5)
    skirt(p, [.36, .95, 1.54, 2.13, 2.74], pl)
    p = t5; p.bone = "UpperChest"; c = V((0, 1.5, -.33))   # sırtta büyük su dolabı
    for z in (-.05, .05): p.ring(c + V((0, 0, z)), .5, (.026, .014), ANA, (0, 0, 1), 40, 4); p.ring(c + V((0, 0, z)), .26, (.016, .012), PLAKA, (0, 0, 1), 28, 4)
    for k in range(12):
        a = TAU * k / 12; d = V((sin(a), cos(a), 0)); p.box((0, 0, 0), (.022, .17, .15), KENAR if k % 2 else ACIK, frame(c + d * .53, (0, 0, 1), d), KENARK, .15)
        if k % 2 == 0: p.tube([c + d * .06, c + d * .5], [(.018, .022)] * 2, PLAKA, 6, 1, sq=4)
    p.lathe([(.05, -.1), (.085, -.08), (.085, .08), (.05, .1), (0, .1)], KENAR, 16, c, (0, 0, 1), roles=[KENARK, KENAR, KENARK, ACIK]); p.tube([(0, 1.35, -.15), c], .04, PLAKA, 8, 1)

# ------------------------------------------------------------------ 12 Fener Alayı: kaburgalı kâğıt fenerler, geniş omuz tahtaları
def lantern(p, R, H, seg=16, rib=5):
    pr = [(R * .45, -H / 2), (R * .5, -H * .47)]
    for i in range(rib): t = (i + .5) / rib; y = -H * .44 + H * .88 * t; r = R * (.55 + .45 * sin(pi * (.12 + .76 * t))); pr += [(r * .93, y - H * .44 / rib * .9), (r, y)]
    pr += [(R * .55, H * .45), (R * .45, H * .5)]; n = len(pr) - 1
    p.lathe(pr, ANA, seg, roles=[KENARK] + [(ACIK if i % 2 else ANA) for i in range(n - 2)] + [KENARK])
    for s in (-1, 1): p.lathe([(R * .4, -.012), (R * .6, -.01), (R * .6, .01), (R * .4, .012)], KENAR, seg, (0, s * H * .5, 0))
    for k in range(3): a = TAU * k / 3; drum(p, rot(Y, math.degrees(a)) @ mv(0, 0, R * .985), lambda: p.slab([(-.2 * R, 0), (0, -.3 * H), (.2 * R, 0), (0, .3 * H)], .008, KEMIK, None, KENAR, .2))
def a12(t3, t4, t5):
    with Omuz(t3) as p:
        p.ref = (.05, -1, 0); p.plate(lambda u, v: V((-.05 + .33 * v, .115 + .05 * v * v, (u - .5) * lerp(.16, .3, v))), 3, 4, .018, ANA, KENAR, .1, .4, back=PLAKA); p.ref = None
        p.tube([(-.05, .135, 0), (.12, .15, 0), (.285, .19, 0)], [(.018, .018), (.016, .014), (.012, .012)], KENAR, 6, 2, sq=4)
        for x, z, k in ((.09, 0, 1), (.235, .1, .62), (.235, -.1, .62)): p.tube([(x, .13, z), (x, .1, z)], .006, KENARK, 5, 1); drum(p, mv(x, .09 - .09 * k, z), lambda: lantern(p, .088 * k, .17 * k))
    p = t3; p.bone = "Chest"; p.mir = True
    p.plate(lambda u, v: tp(lerp(.5, 1.15, u) - .12 * v, lerp(1.42, 1.12, v), .036), 3, 5, .012, ACIK, KENAR, .14, .4, "lr"); p.mir = False; gorget(p, .125, 1.44, .08, PLAKA, KENAR, .06, .75)
    p = t4; belt(p); p.mir = True
    for a, w, L in ((.4, .58, .4), (1.25, .95, .34), (2.35, 1.1, .4)):   # kalın kumaş paneller
        legbone(p, a); p.plate(lambda u, v: hip(a + (u - .5) * w * (1 + .1 * v), .98 - L * v, .012 + .07 * v + .008 * sin(u * 12)), 6, 4, .014, ANA, KENAR, .08, .3, "dlr", back=PLAKA)
    for i, a in enumerate((.4, 1.0, 1.55, 2.1, 2.7)): legbone(p, a); p.tube([hip(a, .97, .04), hip(a, .9, .075)], .006, KENARK, 5, 1); drum(p, mv(*hip(a, .835 - .05 * (i % 2), .098)), lambda: lantern(p, .054, .115, 12, 4))
    p = t5; p.bone = "UpperChest"; p.mir = False   # sırtta kavisli askı ve fener dizisi
    arc = [V((sin(a) * .62, 1.42 + cos(a) * .56, -.27)) for a in [lerp(-1.75, 1.75, i / 10) for i in range(11)]]
    p.tube(arc, [(.02, .02)] * 11, KENAR, 7, 3, sq=4); p.tube([(0, 1.3, -.16), (0, 1.6, -.27), (0, 1.98, -.27)], .024, PLAKA, 7, 2)
    for i in (0, 2, 4, 6, 8, 10): k = [.8, 0, 1, 0, 1.15, 0, 1.15, 0, 1, 0, .8][i]; q = arc[i]; p.tube([q, q + V((0, -.05, 0))], .007, KENARK, 5, 1); drum(p, mv(*(q + V((0, -.05 - .095 * k, 0)))), lambda: lantern(p, .092 * k, .18 * k, 14, 4))

ZIRH = [("Kiremit Muhafız", a0), ("Çan Bekçisi", a1), ("Kestane Kabuğu", a2), ("Taş Yığını", a3), ("Kale Burcu", a4), ("Göçebe Sazlık", a5), ("Buz Kırığı", a6), ("Katlama Turna", a7),
        ("Düğüm Ustası", a8), ("Sazan Pulu", a9), ("Yaşlı Kök", a10), ("Su Dolabı", a11), ("Fener Alayı", a12)]
def zirh(i):
    """T3, T4, T5 ve T5 sırt süsü (yalnız kanat KAPALIYKEN; bugünkü omurga dikenleri kuralı)"""
    a, b, c = [P("Zirh%02d_T%d" % (i, t), "Chest") for t in (3, 4, 5)]; d = P("Zirh%02d_T5_sirt" % i, "UpperChest"); ZIRH[i][1](a, b, c)
    arka = [q in ("UpperChest", "Chest") for q in c.b]; ma, mb = {}, {}   # T5'in sırttaki kısmını ayır
    v, f, r, bn = c.v, c.f, c.r, c.b; c.v, c.f, c.r, c.b = [], [], [], []
    for fc, rl in zip(f, r):
        t, m = (d, mb) if arka[fc[0]] else (c, ma)
        for k in fc:
            if k not in m: m[k] = len(t.v); t.v.append(v[k]); t.b.append(bn[k])
        t.f.append([m[k] for k in fc]); t.r.append(rl)
    return [a, b, c, d]
