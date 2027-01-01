"""Muhafızla atılan tekniklerin efektleri. Her teknik kendi şekli: kur (elde / gövdede), ucan (yolda; +Z yönünde), vur (hedefte / yerde).
Hepsi özgün fikir ve ad; oyundaki işlev, hasar, bedel, şart aynı kalır. Renk oyuncunun iki renginden; yalnız ateş / şimşek / kara alev / taş sabit rol."""
from fxkit import *
ATES, KARAL, RUH = (OD1, OD2, OD3), (KEMIK, KARA, KARA), (KEMIK, ACIK, ANA)
def alev(p, o, d, h, r, pal=ATES, bend=.25, sg=1):
    d = V(d).normalized(); s_ = d.orthogonal().normalized() * sg; o = V(o); p.tube([o, o + d * h * .3 + s_ * h * .06, o + d * h * .65 - s_ * h * bend * .5, o + d * h + s_ * h * bend], [r * .7, r, r * .6, .003], pal[1], 6, 3, roles=lambda a, k: pal[0] if a < 3 else (pal[1] if a < 6 else pal[2]))
def simsek(p, a, b, w, n=5, s=0, rol=SIM):
    a, b = V(a), V(b); d = (b - a); u = d.orthogonal().normalized(); v = d.normalized().cross(u); q = [a.lerp(b, k / n) + (u * rr(-1, 1) + v * rr(-1, 1)) * d.length * .11 * (0 < k < n) for k in range(n + 1)]; p.tube(q, [w * (1 - .7 * k / n) for k in range(n + 1)], rol, 4, 1, smooth=False, roles=lambda i, k: rol if k % 2 == 0 else ACIK)
def don(fx, p, o, t0, t1, tur, ax=(0, 0, 1), sc=1.0, gir=.12, cik=.1, yol=(0, 0, 0), rol="hava", adim=.08):
    """dönerek duran / ilerleyen parça"""
    n = max(2, round((t1 - t0) / adim)); K_ = [(0, (0, 0, 0), None, .001), (max(.001, t0 - .001), (0, 0, 0), None, .001)]
    for k in range(n + 1): u = k / n; t = lerp(t0, t1, u); s_ = sc * min(1, (t - t0) / gir + .02) * (1 if t1 - t > cik * .5 else .001); K_.append((t, tuple(V(yol) * u), (ax, 360 * tur * u), max(.001, s_)))
    return fx.ekle(p, o, K_, rol)
def kal(fx, p, o, t, d=.15, bas=(0, -.3, 0), bit=None, r0=None, sc0=.3, rol="hava"):
    """bir yerden gelip oturan parça"""
    K_ = [(0, bas, r0, .001), (max(.001, t - .001), bas, r0, .001), (t, bas, r0, sc0), (t + d * .7, tuple(-V(bas) * .06), None, 1.06), (t + d, (0, 0, 0), None, 1)]
    if bit: K_ += [(bit, (0, 0, 0), None, 1), (bit + .12, (0, 0, 0), None, .001)]
    return fx.ekle(p, o, K_, rol)
def U(*a): return {k: Fx(k) for k in a}
def yild(n, R, r, a0=0): return [(cos(TAU * k / (2 * n) + a0) * (R if k % 2 == 0 else r), sin(TAU * k / (2 * n) + a0) * (R if k % 2 == 0 else r)) for k in range(2 * n)]
def daire(R, n=20): return [(cos(TAU * k / n) * R, sin(TAU * k / n) * R) for k in range(n)]
XY = lambda x=0, y=0, z=0: mv(x, y, z)
def yuv(a, R): return V((cos(a) * R, sin(a) * R, 0))
# ----- 1 gövde açılışı
def kizak():
    f = U("kur")["kur"]
    for k in range(12): a = TAU * k / 12; p = P("kaplama"); d = V((sin(a), 0, cos(a))); g = lambda u, v, a=a: V((sin(a + (u - .5) * .42), 0, cos(a + (u - .5) * .42))) * (.62 + .22 * sin(pi * v)) + V((0, 1.5 * v, 0)) - d * .7; p.ref = -d * .7 + V((0, .7, 0)); p.plate(g, 2, 5, .05, ANA if k % 2 else PLAKA, KENAR, .16, .35, "udlr", back=ANA); kal(f, p, d * .7, .02 * k, .22, (0, -1.4, 0), .75 + .01 * k)
    for j in range(3): p = P("cember"); p.ring((0, 0, 0), .86, (.03, .045), KENAR, seg=26); kal(f, p, (0, .35 + .45 * j, 0), .22 + .07 * j, .14, (0, .5, 0), .85)
    cember(f, (0, 0, 0), 1.05, 12, .05, .4, .36, 42, bant=True); return {"kur": f}
def muhur_yumruk():
    d = U("kur", "vur"); p = P("yumruktasi"); p.box((0, 0, 0), (.62, .62, .5), PLAKA, None, KENAR, .1); p.box((0, 0, .26), (.46, .46, .1), KEMIK, None, KENARK, .1); [p.box((x, y, .33), (.1, .16, .06), ANA) for x in (-.13, .0, .13) for y in (-.1, .1)]; don(d["kur"], p, (0, 0, .3), 0, .5, .25, sc=1); [kal(d["kur"], (lambda q: (q.box((0, 0, 0), (.16, .1, .5), ANA, None, KENAR), q)[1])(P("kelepce")), (cos(a) * .4, sin(a) * .4, .3), .08 + .05 * k, .12, (cos(a) * .6, sin(a) * .6, 0), .5) for k, a in enumerate([pi / 4 + pi / 2 * i for i in range(4)])]
    f = d["vur"]; p = P("muhur"); p.box((0, -.02, 0), (1.5, .08, 1.5), TASK, None, TAS); [p.box((x, .03, z), (.26, .05, .5), ACIK, None, KENAR) for x in (-.42, 0, .42) for z in (-.33, .33)]; f.cik(p, (0, 0, 0), 0, .06); [levha(f, (x * 1.0, 0, z * 1.0), (x, 0, z), .75, .95, .03, 38, sivri=.85) for x, z in ((1, 0), (-1, 0), (0, 1), (0, -1))]; [levha(f, (x * .95, 0, z * .95), (x, 0, z), 1.05, .4, .06, 28) for x in (1, -1) for z in (1, -1)]; parca(f, (0, 0, 0), 12, .12, 3.2, 0); cakma(f, (0, .4, 0), .7, 0, 8, (0, 1, .4)); return d
def donen_dumen():
    d = U("ucan", "vur"); p = P("dumen"); p.ring((0, 0, 0), .55, (.05, .05), ANA, (0, 1, 0), 28, 6); p.ring((0, 0, 0), .42, (.018, .03), KENAR, (0, 1, 0), 28); p.lathe([(.07, -.07), (.12, -.05), (.12, .05), (.07, .07)], KENAR, 12)
    for k in range(8): a = TAU * k / 8; u = V((sin(a), 0, cos(a))); p.tube([u * .08, u * .55], .022, PLAKA, 6, 1); p.slab([(-.06, 0), (.06, 0), (.13, .2), (-.02, .42)], .03, KEMIK, frame(u * .58, (0, 1, 0), u), KENAR, bev=.4)
    don(d["ucan"], p, (0, 0, 0), 0, 1.0, 5, (0, 1, 0)); [d["ucan"].an((lambda q: (q.ring((0, 0, 0), .75 + .16 * k, (.015, .03), [ACIK, ANA, KEMIK][k], seg=20, a0=1.2 * k, a1=1.2 * k + 2.4), q)[1])(P("savrulma")), (0, .02 * k, 0), .1 + .28 * k, .4 + .28 * k, .9, 1.1, r=((0, 1, 0), 200)) for k in range(3)]
    f = d["vur"]; [yarik(f, [(sin(a) * r, cos(a) * r) for a, r in [(k * TAU / 8 + .1 * j, .3 + .22 * j) for j in range(5)]], .07, .02 * k, 9, yuk=.1, adim=.34) for k in range(0, 8, 2)]; parca(f, (0, 0, 0), 8, .08, 2.4, 0); return d
def burgu_cakmasi():
    d = U("kur", "vur"); f = d["kur"]; p = P("burgu"); p.lathe([(.05, -.1), (.13, 0), (.11, .3), (.0, .85)], PLAKA, 10, ax=(0, 0, 1)); q = [(cos(6 * u * pi) * (.24 * (1 - u)), sin(6 * u * pi) * (.24 * (1 - u)), .85 * u) for u in [k / 40 for k in range(41)]]; p.tube(q, [(.05 * (1 - k / 41) + .006, .02) for k in range(41)], KENAR, 5, 1, smooth=False); don(f, p, (0, 0, .15), 0, 1.4, 7, (0, 0, 1), gir=.4)
    for k in range(9): p = P("cakim"); a = k * 2.4; simsek(p, (0, 0, 0), (cos(a) * .75, sin(a) * .75 - .15, rr(-.2, .5)), .022); f.an(p, (0, 0, .3), .1 + .13 * k, .24 + .13 * k, 1, 1)
    f = d["vur"]; p = P("bosluk"); p.slab(daire(.55, 14), .05, KOYU, None, KENAR); p.slab(daire(.36, 14), .09, ACIK); p.slab(daire(.26, 14), .12, KOYU); f.ekle(p, (0, .9, 0), [(0, (0, 0, 0), None, .01), (.12, (0, 0, 0), (Z, 90), 1.25), (.45, (0, 0, 0), (Z, 170), 1), (.7, (0, 0, 0), (Z, 300), .001)], "hava")
    for k in range(10): a = TAU * k / 10; p = P("dis"); p.slab([(-.05, 0), (.05, 0), (.02, .45)], .04, [ANA, KENAR][k % 2], None, KENARK); u = yuv(a, 1.1); f.ekle(p, V((0, .9, 0)), [(0, tuple(u), (Z, math.degrees(a) + 90), .001), (.05, tuple(u), (Z, math.degrees(a) + 90), 1), (.35, tuple(u * .45), (Z, math.degrees(a) + 130), .9), (.5, tuple(u * .1), (Z, math.degrees(a) + 175), .001)], "hava")
    for a in (.2, 1.5, 2.7, 4.0, 5.2): yarik(f, [(sin(a) * .2, cos(a) * .2), (sin(a + .3) * .9, cos(a + .3) * .9), (sin(a) * 1.7, cos(a) * 1.7)], .06, .05, 12, yuk=.07, ic=SIM)
    return d
def uc_kat_kesik():
    d = U("kur", "vur"); p = P("agiz"); [p.slab([(-.05 + .05 * k, .1), (.12 + .05 * k, .1), (.2 + .05 * k, 1.6 - .12 * k), (.1 + .05 * k, 1.9 - .16 * k)], .05 - .008 * k, [PLAKA, ANA, KEMIK][k], XY(0, 0, .055 * (k - 1)), KENAR, bev=.4) for k in range(3)]; kal(d["kur"], p, (0, 0, 0), 0, .2, (0, -.6, 0), 1.9)
    f = d["vur"]
    for k in range(3): p = P("katman"); y = .5 + .32 * k; sg = (-1) ** k; R = 1.5 + .18 * k; ol = [(sin(a) * R, cos(a) * R) for a in [lerp(-1.3, 1.3, i / 16) for i in range(17)]] + [(sin(a) * (R - .38 * cos(a * 1.2)), cos(a) * (R - .38 * cos(a * 1.2)) - .02) for a in [lerp(1.3, -1.3, i / 16) for i in range(17)]]; p.slab(ol, .035, [ANA, ACIK, KEMIK][k], rot(X, 90) @ rot(Z, 7 * sg), KENAR, inset=.03); f.ekle(p, (0, y, -1.2), [(0, (0, 0, 0), None, .001), (.3 * k + .001, (sg * .3, 0, -.5), (Y, -50 * sg), .5), (.3 * k + .1, (0, 0, 0), None, 1.05), (.3 * k + .26, (0, 0, .15), (Y, 14 * sg), 1), (.3 * k + .3, (0, 0, .15), (Y, 14 * sg), .001)], "hava")
    yarik(f, [(0, -1.2), (.1, 0), (-.08, 1.6), (0, 3.4)], .2, 1.3, 14, yuk=.24); [levha(f, (sg * (.4 + .06 * k), 0, -.6 + .8 * k), (sg, 0, 0), .8 + .1 * k, .5, 1.32 + .055 * k, 30, sivri=.85) for k in range(5) for sg in (1, -1)]; parca(f, (0, 0, 0), 12, .11, 3.2, 1.3); return d
def kaldirac():
    d = U("vur"); f = d["vur"]; p = P("capa"); p.tube([(0, 0, 0), (0, 1.9, 0)], [(.09, .07), (.06, .05)], ANA, 8, 1, sq=3); p.ring((0, 2.0, 0), .13, .03, KENAR, Z, 16); p.box((0, 1.65, 0), (.7, .09, .09), PLAKA, None, KENAR)
    for sg in (1, -1): p.tube([(0, .02, 0), (sg * .45, .1, 0), (sg * .72, .5, 0)], [(.09, .08), (.08, .07), (.05, .05)], ANA, 8, 4, sq=3); p.slab([(-.16, -.05), (.16, -.05), (.03, .3), (-.03, .3)], .07, KEMIK, mv(sg * .72, .46, 0) @ rot(Z, sg * 12), KENAR)
    f.ekle(p, (0, 0, 0), [(0, (0, -2.1, 0), None, .9), (.12, (0, -1.6, 0), None, 1), (.26, (0, .55, 0), None, 1.05), (.55, (0, .9, 0), None, 1), (.85, (0, .9, 0), (Y, 90), 1), (.92, (0, .9, 0), (Y, 90), .001)], "hava"); cember(f, (0, 0, 0), .6, 8, .1, .6, .4, 34, bant=True)
    for sg in (1, -1): p = P("capraz"); p.slab([(-1.5, 0), (0, .13), (1.5, 0), (0, -.07)], .05, KEMIK, rot(Z, sg * 45), ACIK, inset=.03); p.slab([(-1.25, 0), (0, .2), (1.25, 0), (0, -.13)], .03, ANA, rot(Z, sg * 45), ANA); f.ekle(p, (0, 1.7, .1 * sg), [(0, (0, 0, 0), None, .001), (.9, (0, 0, 0), None, .001), (.95, (0, 0, 0), None, 1.2), (1.2, (0, 0, 0), None, 1), (1.3, (0, 0, 0), None, .001)], "hava")
    for k in range(10): p = P("kirik"); a = k * 2.4; p.slab([(-.04, 0), (.05, .02), (.02, .16)], .03, [ACIK, KEMIK][k % 2], None, KENAR); u = V((sin(a) * .7, rr(-.4, .3), cos(a) * .5)); f.ekle(p, (0, 1.7, 0), [(0, (0, 0, 0), None, .001), (.95, (0, 0, 0), None, .001), (.96, (0, 0, 0), None, 1), (1.3, tuple(u), (X, 200), 1), (1.7, tuple(u * 1.3 - V((0, 1.4, 0))), (X, 420), .9), (1.75, tuple(u * 1.3 - V((0, 1.5, 0))), (X, 430), .001)], "hava")
    return d
def cift_yelken():
    d = U("ucan"); f = d["ucan"]; p = P("yelken")
    for k in range(5): y0, y1 = .3 * k, .3 * (k + 1); w0, w1 = 1.05 - .14 * k, 1.05 - .14 * (k + 1); g = lambda u, v, y0=y0, y1=y1, w0=w0, w1=w1: V(((u - .5) * 2 * lerp(w0, w1, v), lerp(y0, y1, v) + .06, .42 * cos((u - .5) * pi) * (1 - .1 * lerp(y0, y1, v)) + .12 * sin(pi * v))); p.ref = (0, .7, -9); p.plate(g, 8, 2, .03, [ANA, ACIK, PLAKA, ANA, KEMIK][k], KENAR, .07, .4, "d" if k else "d", back=ANA)
    f.ekle(p, (0, 0, 0), [(0, (0, -1.3, 0), None, .5), (.15, (0, 0, 0), None, 1.05), (.3, (0, 0, 0), None, 1), (.85, (0, 0, 0), None, 1), (1.0, (0, -1.6, 0), None, .7)], "hava"); yarik(f, z1_(-1.4, 1.6), .1, 0, 20, yuk=.1); [levha(f, (sg * .95, 0, -.2 - .5 * k), (sg, 0, .5), .35, .3, .05 * k, 50, gom=.9) for sg in (1, -1) for k in range(3)]; return d
def z1_(z, L): return [(0, z), (0, z + L)]
def zincir(p, a, b, n, r, rl=(KENAR, KENARK)):
    a, b = V(a), V(b); d = (b - a).normalized(); s_ = d.orthogonal().normalized()
    for k in range(n): p.ring(a.lerp(b, (k + .5) / n), r, r * .24, rl[k % 2], (s_ if k % 2 == 0 else d.cross(s_)), 12, 5, sx=1, sz=1)
def can_dili():
    d = U("kur", "vur"); p = P("zincircan"); zincir(p, (0, 0, 0), (0, 0, 1.3), 13, .065); bell(p, 1.0, .5, V((0, 0, 1.3)), (0, 0, 1)) if False else p.lathe([(.05, 1.3), (.16, 1.36), (.2, 1.6), (.3, 1.78), (.3, 1.84), (.2, 1.84), (0, 1.72)], ANA, 14, ax=(0, 0, 1), roles=[KENAR, ANA, PLAKA, KENAR, KENAR, KOYU]); p.sph((0, 0, 1.86), .08, KEMIK, 10, 7); kal(d["kur"], p, (0, 0, 0), 0, .25, (0, 0, -1.0), 2.0); f = d["vur"]
    for j in range(3):
        t = .35 * j
        for k in range(3 if j < 2 else 5): p = P("tinlama"); R = .4 + .3 * k; p.ring((0, 0, 0), R, (.05, .035), [KEMIK, ACIK, ANA, PLAKA, KENAR][k], Z, 8 + 2 * k, 4); f.an(p, (0, .9, .05 * k), t + .05 * k, t + .22 + .06 * k, .4, 1.1, r=(Z, 20 * (-1) ** k))
    cember(f, (0, 0, 0), 1.0, 11, .72, .7, .42, 30, bant=True); parca(f, (0, 0, 0), 9, .1, 2.8, .72); return d
def muhur_ignesi():
    d = U("kur", "ucan", "vur"); g = P("makara"); g.lathe([(.3, -.3), (.33, -.27), (.33, -.22), (.16, -.2), (.16, .2), (.33, .22), (.33, .27), (.3, .3)], ANA, 14, roles=[KENAR, KENAR, PLAKA, KEMIK, PLAKA, KENAR, KENAR]); [g.ring((0, -.16 + .045 * k, 0), .17, .024, KEMIK if k % 2 else ACIK, seg=16) for k in range(8)]; don(d["kur"], g, (0, 0, 0), 0, 2.4, 4, (0, 1, 0), gir=.3)
    p = P("igne"); p.lathe([(0, -.9), (.05, -.86), (.06, -.7), (.05, .4), (.0, 1.1)], KEMIK, 8, ax=(0, 0, 1), roles=[KENAR, KENAR, ACIK, KEMIK]); p.ring((0, 0, -.98), .1, .03, KENAR, X, 14); q = [(sin(k * 1.1) * .1, cos(k * .9) * .09, -1.05 - .22 * k) for k in range(9)]; p.tube(q, .022, ACIK, 5, 2); don(d["ucan"], p, (0, 0, 0), 0, .6, 2, sc=1, gir=.06)
    f = d["vur"]
    for k in range(6): a = TAU * k / 6; b = a + TAU * 2.5 / 6; p = P("dikis"); A, B = yuv(a, .75), yuv(b, .75); p.tube([A - (A + B) / 2 + V((0, 0, .1)), V((0, 0, .22)) , B - (A + B) / 2 + V((0, 0, .1))], .028, ACIK if k % 2 else KEMIK, 6, 3); kal(f, p, (A + B) / 2 + V((0, .9, .1)), .06 * k, .08, (0, 0, .5), 1.5); p = P("ilik"); p.lathe([(.07, -.04), (.12, -.03), (.12, .03), (.07, .04)], KENAR, 10, ax=(0, 0, 1)); kal(f, p, A + V((0, .9, .12)), .06 * k, .08, (0, 0, .4), 1.5)
    for k in range(3): p = P("sargi"); p.ring((0, 0, 0), .5, (.02, .05), [ACIK, KEMIK, ANA][k], seg=22); f.ekle(p, (0, .45 + .45 * k, 0), [(0, (0, 0, 0), None, .001), (.45 + .1 * k, (0, 0, 0), None, 1.7), (.7 + .1 * k, (0, 0, 0), (Y, 120), 1.0), (1.5, (0, 0, 0), (Y, 300), .9), (1.75, (0, .1, 0), (Y, 420), .001)], "hava")
    return d
def doner_kapak():
    d = U("kur", "vur"); f = d["kur"]; c = P("kasnak"); c.ring((0, 0, 0), .93, (.07, .06), KENAR, Z, 32, 5); [c.sph(yuv(TAU * k / 8, .94) + V((0, 0, .06)), .05, KEMIK, 8, 6) for k in range(8)]; kal(f, c, (0, 0, 0), 0, .2, (0, 0, -.3))
    for k in range(8): p = P("kanat"); p.slab([(0, .02), (.38, -.12), (.88, .06), (.8, .42), (.45, .4)], .045, [ANA, PLAKA][k % 2], XY(0, 0, .012 * (k % 2)) @ rot(Z, 45 * k), KENAR, inset=.02); f.ekle(p, (0, 0, 0), [(0, tuple(yuv(TAU * k / 8, .5)), (Z, 70), .3), (.12, tuple(yuv(TAU * k / 8, .4)), (Z, 60), .8), (.34, (0, 0, 0), None, 1)], "hava")
    p = P("gobek"); p.sph((0, 0, .06), (.16, .16, .09), KEMIK, 14, 8); p.ring((0, 0, .06), .2, .03, KENARK, Z, 18); kal(f, p, (0, 0, 0), .3, .12, (0, 0, .4))
    f = d["vur"]
    for k in range(8): a = TAU * k / 8; p = P("geri"); p.slab([(-.05, 0), (.05, 0), (.11, .5), (0, .8), (-.11, .5)], .04, [KEMIK, ACIK][k % 2], None, KENAR); u = yuv(a, .5) + V((0, 0, .2)); f.ekle(p, u, [(0, (0, 0, 0), (Z, math.degrees(a) - 90), .3), (.08, tuple(u * .4), (Z, math.degrees(a) - 90), 1.1), (.26, tuple(u * 1.4), (Z, math.degrees(a) - 90), .9), (.32, tuple(u * 1.6), (Z, math.degrees(a) - 90), .001)], "hava")
    cakma(f, (0, 0, .15), .6, 0, 8); return d
def mengene():
    d = U("kur", "vur"); f = d["kur"]
    for sg in (1, -1):
        p = P("cene"); p.box((sg * .16, 0, 0), (.3, 1.1, .7), PLAKA, None, KENAR, .1); [p.spike((0, -.42 + .21 * k, .0), (-sg, 0, 0), .16, .07, KEMIK, seg=4) for k in range(5)]; p.lathe([(.09, 0), (.09, .5), (.15, .52), (.15, .6)], KENAR, 8, (sg * .3, 0, 0), (sg, 0, 0)); K_ = [(0, (sg * 1.4, 0, 0), None, .001), (.08, (sg * 1.2, 0, 0), None, 1)]
        for j in range(3): t = .3 + .25 * j; K_ += [(t - .05, (sg * (.75 - .12 * j), 0, 0), None, 1), (t, (sg * (.42 - .1 * j), 0, 0), None, 1.05), (t + .08, (sg * (.5 - .1 * j), 0, 0), None, 1)]
        f.ekle(p, (0, 0, 0), K_ + [(1.05, (sg * .3, 0, 0), None, 1), (1.12, (sg * .5, 0, 0), None, .001)], "hava")
    for j in range(3): cakma(f, (0, 0, .4), .5 + .12 * j, .3 + .25 * j, 6)
    f = d["vur"]; yarik(f, [(0, -.4), (.1, .8), (0, 2.2)], .3, 0, 12, yuk=.26); [levha(f, (sg * .55, 0, .1 + .5 * k), (sg, 0, .5), .75 - .1 * k, .45, .04 * k, 40) for k in range(4) for sg in (1, -1)]; levha(f, (0, 0, 2.3), (0, 0, 1), 1.2, .8, .16, 25); parca(f, (0, 0, .4), 12, .11, 3.0, 0, yon=(0, 0, .9)); return d
def gok_kazigi():
    d = U("kur", "vur"); p = P("kazik"); p.lathe([(.0, -1.3), (.14, -.95), (.2, -.9), (.2, .5), (.3, .55), (.3, .8), (.2, .85), (0, .85)], ANA, 8, roles=[KEMIK, KENAR, ANA, KENAR, PLAKA, KENAR, KENAR]); [p.ring((0, -.7 + .35 * k, 0), .22, (.03, .05), KENAR, seg=16) for k in range(4)]; [p.slab([(.2, -.6), (.42, -.2), (.42, .3), (.2, .4)], .05, PLAKA, rot(Y, 90 * k), KENAR) for k in range(4)]; don(d["kur"], p, (0, 0, 0), 0, 1.6, 3, (0, 1, 0), gir=.35)
    f = d["vur"]; [cember(f, (0, 0, 0), .8 + .95 * j, 8 + 4 * j, .05 * j, .9 + .3 * j, .55 + .1 * j, 44 - 9 * j, a0=.3 * j, a1=.3 * j + TAU, bant=j % 2 == 0) for j in range(4)]; [yarik(f, [(sin(a) * .5, cos(a) * .5), (sin(a + .15) * 2.4, cos(a + .15) * 2.4), (sin(a) * 4.6, cos(a) * 4.6)], .2, .02, 18, yuk=.2, adim=.6) for a in [TAU * k / 6 for k in range(6)]]; parca(f, (0, .1, 0), 18, .16, 4.6, 0, 1.2)
    q = P("tepe"); q.lathe([(.2, 0), (.2, .5), (.3, .55), (.3, .8), (.2, .85), (0, .85)], ANA, 8, roles=[ANA, KENAR, PLAKA, KENAR, KENAR]); f.ekle(q, (0, 0, 0), [(0, (0, 0, 0), None, 1), (1.4, (0, 0, 0), None, 1), (2.0, (0, -1, 0), (Y, 90), 1)], "yer"); return d
def kor_tohum():
    d = U("kur", "ucan", "vur"); p = P("ana"); p.sph((0, 0, 0), .3, KARA, 14, 9); [p.slab([(-.1, -.2), (.1, -.2), (.13, .1), (0, .34), (-.13, .1)], .04, PLAKA, frame(V((sin(a), 0, cos(a))) * .3, (sin(a), .2, cos(a))), KENAR) for a in [TAU * k / 5 for k in range(5)]]; [alev(p, (sin(a) * .16, .2, cos(a) * .16), (sin(a) * .3, 1, cos(a) * .3), .5, .09, KARAL, sg=(-1) ** k) for k, a in enumerate([TAU * k / 6 for k in range(6)])]; don(d["kur"], p, (0, 0, 0), 0, 1.3, .8, (0, 1, 0), gir=.35)
    p = P("tohum"); p.sph((0, 0, 0), (.13, .17, .13), KARA, 10, 7); [p.slab([(-.05, -.14), (.05, -.14), (.07, .04), (0, .2), (-.07, .04)], .025, ANA, frame(V((sin(a), 0, cos(a))) * .13, (sin(a), .1, cos(a))), KENAR) for a in [TAU * k / 4 for k in range(4)]]; alev(p, (0, .14, 0), (0, 1, 0), .3, .06, KARAL); don(d["ucan"], p, (0, 0, 0), 0, 1.6, 2, (0, 1, 0))
    f = d["vur"]; [f.ekle((lambda q: (q.slab([(-.1, 0), (.1, 0), (.15, .25), (0, .5), (-.15, .25)], .04, PLAKA, None, KENAR), q)[1])(P("cenet")), (sin(a) * .1, 0, cos(a) * .1), [(0, (0, 0, 0), (Y, math.degrees(a)), 1), (.1, (sin(a) * .15, 0, cos(a) * .15), ((cos(a), 0, -sin(a)), 75), 1.2), (1.4, (sin(a) * .15, 0, cos(a) * .15), ((cos(a), 0, -sin(a)), 85), 1.2)], "yer") for a in [TAU * k / 6 for k in range(6)]]
    for k in range(12): a = k * 2.4; r = .12 + .045 * k; p = P("karaalev"); alev(p, (0, 0, 0), (sin(a) * .35, 1, cos(a) * .35), .95 - .04 * k, .13, KARAL, sg=(-1) ** k); f.ekle(p, (sin(a) * r, 0, cos(a) * r), [(0, (0, 0, 0), None, .001), (.04 + .01 * k, (0, 0, 0), None, .4), (.14 + .01 * k, (0, 0, 0), None, 1.25), (.4, (0, 0, 0), (Y, 25), .85), (.7, (0, 0, 0), (Y, -20), 1.05), (1.0, (0, 0, 0), (Y, 20), .8), (1.4, (0, 0, 0), None, .001)], "yer")
    return d
def ocak_burgusu():
    d = U("kur", "vur"); p = P("burgu"); p.lathe([(.12, -.5), (.34, -.4), (.3, .1), (.0, 1.3)], PLAKA, 9, ax=(0, 0, 1), roles=[KENAR, ANA, PLAKA])
    for j, (r_, c) in enumerate(((KENAR, 0), (OD2, pi))): p.tube([(cos(u * 11 + c) * (.36 * (1 - u) + .02), sin(u * 11 + c) * (.36 * (1 - u) + .02), -.4 + 1.65 * u) for u in [k / 44 for k in range(45)]], [(.07 * (1 - k / 45) + .006, .035) for k in range(45)], r_, 5, 1, smooth=False)
    don(d["kur"], p, (0, 0, 0), 0, 1.75, 9, gir=.25, adim=.05); [d["kur"].an((lambda q: ([alev(q, (cos(a) * .3, sin(a) * .3, 0), (cos(a) * .5, sin(a) * .5, -1), .7, .1, sg=(-1) ** i) for i, a in enumerate([TAU * i / 7 for i in range(7)])], q)[1])(P("arkaalev")), (0, 0, -.3), .5 + .16 * k, .7 + .16 * k, .7, 1.2, r=(Z, 50)) for k in range(7)]
    f = d["vur"]
    for k in range(7): p = P("alevcark"); [alev(p, yuv(a, .35), yuv(a + .7, 1), .55 + .06 * k, .1) for a in [TAU * i / 9 for i in range(9)]]; f.an(p, (0, 0, .04 * k), .12 * k, .12 * k + .17, .5, 1.15, r=(Z, 70))
    return d
def kara_diken():
    d = U("kur", "vur"); p = P("dikenkilic"); p.tube([(0, 0, 0), (.08, 0, .5), (-.06, 0, 1.1), (.05, 0, 1.7), (0, 0, 2.2)], [(.05, .09), (.05, .13), (.045, .11), (.03, .07), (.002, .004)], KARA, 6, 4, roles=lambda a, k: ANA if k == 1 else KARA); [p.tube([(0, (-1) ** k * .05, .25 + .23 * k), (0, (-1) ** k * .2, .33 + .23 * k), (0, (-1) ** k * .3, .5 + .23 * k)], [.035, .025, .002], KARA if k % 3 else KENAR, 5, 2) for k in range(8)]; kal(d["kur"], p, (0, 0, 0), .3, .2, (0, 0, -.6), 1.6)
    f = d["vur"]
    for k in range(13): a = k * 2.4; r = .13 * math.sqrt(k) * 1.5; h = 1.7 - .09 * k; p = P("diken"); q = [(0, 0, 0), (sin(a) * .1, h * .4, cos(a) * .1), (sin(a) * .35, h, cos(a) * .35)]; p.tube(q, [.12, .09, .003], KARA, 6, 4, roles=lambda i, j: ANA if j == 0 or i < 2 else KARA); [p.spike(V(q[1]) * u, (cos(a + 2 * m), .5, sin(a + 2 * m)), .22, .03, KARA if m else KENAR, seg=5) for m, u in enumerate((.6, 1.0, 1.5))]; f.cik(p, (sin(a) * r, 0, cos(a) * r), .02 * k, .12, yuk=h, gom=1.6)
    cember(f, (0, 0, 0), .95, 10, 0, .4, .36, 48); return d
def ocak_gunesi():
    d = U("kur", "ucan", "vur"); f = d["kur"]
    for k in range(10): a = k * 2.4; p = P("kor"); alev(p, (0, 0, 0), (0, 0, -1), .35, .07); u = V((cos(a) * .9, sin(a) * .9, .7)); f.ekle(p, (0, 0, 0), [(0, tuple(u), None, .001), (.05 * k, tuple(u), None, .001), (.05 * k + .04, tuple(u), None, 1), (.05 * k + .24, tuple(u * .15), None, .7), (.05 * k + .26, (0, 0, 0), None, .001)], "hava")
    g = P("gunes"); g.sph((0, 0, 0), .8, OD2, 18, 11)
    for k in range(20): y = 1 - 2 * (k + .5) / 20; r = math.sqrt(1 - y * y); a = k * 2.4; n = V((cos(a) * r, y, sin(a) * r)); g.slab([(cos(TAU * i / 5 + k) * .23, sin(TAU * i / 5 + k) * .23) for i in range(5)], .09, OD3 if k % 3 else OD1, frame(n * .8, n), OD1 if k % 3 else OD2, inset=.04)
    don(d["ucan"], g, (0, 0, 0), 0, 1.2, 2, (1, 0, 0), gir=.2)
    for k in range(2): p = P("tac"); [alev(p, V((cos(a) * .72, sin(a) * .72, 0)), (cos(a) * .8, sin(a) * .8, -1.1), .9, .16, sg=(-1) ** i) for i, a in enumerate([TAU * (i + .5 * k) / 8 for i in range(8)])]; don(d["ucan"], p, (0, 0, -.1 - .15 * k), 0, 1.2, (-1) ** k * .8, gir=.2)
    f = d["vur"]
    for j in range(3): [f.ekle((lambda q: (alev(q, (0, 0, 0), (sin(a) * (1.2 - .5 * j), .5 + .6 * j, cos(a) * (1.2 - .5 * j)), 1.7 - .1 * j, .3 - .04 * j, sg=(-1) ** i), q)[1])(P("cicek")), (sin(a) * .3, .1, cos(a) * .3), [(0, (0, 0, 0), None, .001), (.04 * j + .01, (0, 0, 0), None, .5), (.04 * j + .12, (0, 0, 0), None, 1.2), (.04 * j + .4, (0, .1, 0), (Y, 20), 1.0), (.04 * j + .75, (0, .2, 0), (Y, 45), .001)], "hava") for i, a in enumerate([TAU * (i + .5 * j) / (11 - 2 * j) for i in range(11 - 2 * j)])]
    cember(f, (0, 0, 0), 1.5, 14, .04, .5, .42, 52); [yarik(f, [(sin(a) * .4, cos(a) * .4), (sin(a + .2) * 1.3, cos(a + .2) * 1.3), (sin(a) * 2.4, cos(a) * 2.4)], .13, .04, 12, yuk=.1, ic=OD2) for a in [TAU * k / 7 for k in range(7)]]; return d
def kirpi_yagmuru():
    d = U("kur", "ucan", "vur"); q = lambda p, k=1.0: (p.lathe([(0, -.55 * k), (.03 * k, -.45 * k), (.045 * k, 0), (.0, .7 * k)], KEMIK, 6, ax=(0, 0, 1), roles=[KENAR, ANA, KEMIK]), p.ring((0, 0, -.12 * k), .055 * k, .015 * k, KENAR, Z, 8, 4), p)[2]
    for j in range(2):
        for k in range(12): a = lerp(-1.25, 1.25, k / 11); u = V((sin(a), cos(a), 0)) * (.8 + .32 * j); kal(d["kur"], q(P("oksar")), u, .02 * k + .12 * j, .12, tuple(-u * .5 + V((0, 0, -.4))), .8 + .03 * k)
    don(d["ucan"], q(P("ok"), 1.4), (0, 0, 0), 0, .7, 3, gir=.03); f = d["vur"]
    for k in range(7): a = k * 2.4; p = q(P("saplanan")); f.ekle(p, (sin(a) * .06 * k, .25, cos(a) * .06 * k), [(0, (0, .5, -.4), ((1, 0, 0), 55), .001), (.02 * k + .01, (0, .4, -.3), ((1, 0, 0), 55 + 3 * k), 1), (.02 * k + .05, (0, 0, 0), ((1, 0, 0), 55 + 3 * k), 1), (.9, (0, 0, 0), ((1, 0, 0), 55 + 3 * k), 1), (1.0, (0, 0, 0), ((1, 0, 0), 60), .001)], "yer")
    parca(f, (0, 0, 0), 6, .06, 1.8, 0); return d
def ors_simsegi():
    d = U("kur", "ucan", "vur"); p = P("ors"); p.slab([(-.5, .16), (.34, .16), (.34, -.02), (.12, -.06), (.12, -.2), (.28, -.3), (-.28, -.3), (-.12, -.2), (-.12, -.06), (-.3, -.02)], .3, PLAKA, rot(Y, 90), KENAR, inset=.03); kal(d["kur"], p, (0, 0, 0), 0, .2, (0, -.4, 0), 1.0)
    for k in range(10): p = P("cakim"); a = k * 2.4; simsek(p, (0, .1, 0), (cos(a) * .9, .1 + abs(sin(a)) * .7, sin(a) * .9), .03); d["kur"].an(p, (0, 0, 0), .1 + .08 * k, .22 + .08 * k, 1, 1)
    p = P("hat"); simsek(p, (0, 0, -1.2), (0, 0, 1.2), .1, 7); [simsek(p, (0, 0, -.8 + .5 * k), ((-1) ** k * .6, .4, -.4 + .5 * k), .035, 3) for k in range(4)]; don(d["ucan"], p, (0, 0, 0), 0, .4, .5, gir=.02); f = d["vur"]
    for k in range(9): a = TAU * k / 9; p = P("catal"); simsek(p, (0, 0, 0), (sin(a) * 1.5, .15 + .7 * (k % 3), cos(a) * 1.5), .07, 6); f.an(p, (0, .2, 0), .03 * (k % 3), .2 + .06 * (k % 4), 1, 1.1)
    [yarik(f, [(0, 0), (sin(a + .4) * .7, cos(a + .4) * .7), (sin(a) * 1.3, cos(a) * 1.3), (sin(a + .3) * 2.1, cos(a + .3) * 2.1)], .08, 0, 16, yuk=.09, ic=SIM) for a in [TAU * k / 6 for k in range(6)]]; cember(f, (0, 0, 0), .5, 7, 0, .5, .34, 40); return d
def kara_yele():
    d = U("kur"); f = d["kur"]
    for j, (y, R, n, h) in enumerate(((1.42, .3, 9, .42), (1.16, .33, 11, .36), (.92, .3, 11, .3))):
        for k in range(n): a = TAU * (k + .5 * j) / n; p = P("yele"); alev(p, (0, 0, 0), (sin(a) * .75, .8, cos(a) * .75), h, .06, KARAL, sg=(-1) ** k); f.ekle(p, (sin(a) * R, y, cos(a) * R * .85), [(0, (0, 0, 0), None, .001), (.02 * k + .06 * j + .01, (0, 0, 0), None, .3), (.02 * k + .06 * j + .1, (0, 0, 0), None, 1.25), (.5, (0, 0, 0), (Y, 18 * (-1) ** k), .85), (.75, (0, 0, 0), (Y, -14 * (-1) ** k), 1.1), (1.0, (0, 0, 0), None, .9), (1.25, (0, 0, 0), (Y, 18 * (-1) ** k), 1.1), (1.5, (0, 0, 0), None, .9)], "hava")
    return d
def halkalar(kara):
    d = U("kur", "ucan", "vur"); rl = (KARA, KEMIK, KARA) if kara else (ANA, KENAR, ACIK)
    def oge(p, o=(0, 0, 0)):   # iç içe geçmiş üç bağ halkası (düğüm)
        [p.ring(V(o) + yuv(a, .15), .2, (.045, .045), rl[k], (cos(a + 1) * .5, sin(a + 1) * .5, 1), 18, 5) for k, a in enumerate((pi / 2, pi / 2 + TAU / 3, pi / 2 - TAU / 3))]
        if kara: [alev(p, V(o) + yuv(a, .32), (cos(a), sin(a), -.8), .3, .05, KARAL) for a in (0, 2.1, 4.2)]
        return p
    for k in range(3): a = TAU * k / 3; don(d["kur"], oge(P("dugum")), yuv(a, .5), .05 * k, .85, 1.5, gir=.2)
    don(d["ucan"], oge(P("dugum")), (0, 0, 0), 0, 1.1, 4, gir=.06); f = d["vur"]
    for k in range(3): p = P("bag"); p.ring((0, 0, 0), .55, (.05, .07), rl[k], (sin(k * 2.1) * .5, 1, cos(k * 2.1) * .5), 24, 5); f.ekle(p, (0, .9, 0), [(0, (0, 0, 0), None, 1.8), (.1 + .03 * k, (0, 0, 0), (Y, 80), .85), (.5, (0, 0, 0), (Y, 140), 1), (.6, (0, 0, 0), (Y, 200), 1.5), (.66, (0, 0, 0), (Y, 220), .001)], "hava")
    if kara: [f.cik((lambda q: (alev(q, (0, 0, 0), (sin(a) * .4, 1, cos(a) * .4), .8, .12, KARAL, sg=(-1) ** k), q)[1])(P("karaalev")), (sin(a) * .4, 0, cos(a) * .4), .06 + .01 * k, .12, yuk=.3, gom=1.2) for k, a in enumerate([TAU * k / 7 for k in range(7)])]
    cember(f, (0, 0, 0), .6, 8, .05, .4, .32, 44, bant=not kara); return d
def ok_teknik(kara):
    d = U("ucan", "vur"); p = P("ok"); s_ = KARA if kara else SIM; p.lathe([(.05, -1.4), (.06, .1), (.05, .5)], s_, 8, ax=(0, 0, 1)); [p.slab([(.5, .03), (.65, .24), (1.45, 0), (.65, -.24), (.5, -.03)], .07, KEMIK if kara else ANA, rot(Z, 90 * k) @ SX, KENAR if not kara else KARA, inset=.03) for k in range(2)]; [p.slab([(-1.35, .03), (-.8, .03), (-.95, .22), (-1.5, .22)], .02, ACIK, rot(Z, 120 * k) @ SX, KENAR) for k in range(3)]
    if kara: [alev(p, yuv(a, .05) + V((0, 0, -.7 + .16 * k)), yuv(a, .5) + V((0, 0, -1)), .5, .08, KARAL, sg=(-1) ** k) for k, a in enumerate([k * 2.4 for k in range(9)])]
    don(d["ucan"], p, (0, 0, 0), 0, 1.0, 2, gir=.05)
    if not kara: [d["ucan"].an((lambda q: (simsek(q, (0, 0, 1.2), (cos(k * 2.4) * .7, sin(k * 2.4) * .7, -.7), .035), q)[1])(P("cakim")), (0, 0, 0), .07 * k, .07 * k + .14, 1, 1) for k in range(12)]
    f = d["vur"]
    if kara:
        for k in range(16): a = k * 2.4; r = .1 * k; p = P("karaalev"); alev(p, (0, 0, 0), (sin(a) * .3, 1, cos(a) * .3), 1.5 - .06 * k, .18, KARAL, sg=(-1) ** k); f.cik(p, (sin(a) * r, 0, cos(a) * r), .015 * k, .14, yuk=.6, gom=2.0)
        cember(f, (0, 0, 0), 1.7, 13, .1, .55, .42, 46); parca(f, (0, 0, 0), 9, .1, 3, 0)
    else:
        for j in range(4): p = P("firtinahalka"); R = .5 + .5 * j; p.ring((0, 0, 0), R, (.05, .03), [SIM, KEMIK, ACIK, ANA][j], seg=30, rs=4); f.an(p, (0, .35 + .55 * j, 0), .05 * j, .4 + .08 * j, .3, 1.3, r=(Y, 60))
        for k in range(12): a = TAU * k / 12; p = P("catal"); simsek(p, (0, 0, 0), (sin(a) * 2.6, .2 + .9 * (k % 3), cos(a) * 2.6), .1, 7); f.an(p, (0, .2, 0), .03 * (k % 4), .25 + .07 * (k % 4), 1, 1.1)
        [cember(f, (0, 0, 0), .9 + 1.0 * j, 9 + 4 * j, .05 * j, .8 + .35 * j, .55, 42 - 6 * j, bant=j == 1) for j in range(3)]; [yarik(f, [(sin(a) * .5, cos(a) * .5), (sin(a + .2) * 2, cos(a + .2) * 2), (sin(a) * 3.8, cos(a) * 3.8)], .16, 0, 18, yuk=.16, ic=SIM, adim=.55) for a in [TAU * k / 6 for k in range(6)]]; parca(f, (0, 0, 0), 16, .15, 4.4, 0, 1.2)
    return d
def kapan():
    d = U("kur", "vur"); f = d["kur"]
    for k in range(5): a = TAU * k / 5; p = P("pence"); u = V((sin(a), 0, cos(a))); p.tube([u * .1 - V((0, .5, 0)), u * .62 - V((0, .25, 0)), u * .7 + V((0, .25, 0)), u * .15 + V((0, .72, 0))], [(.09, .07), (.1, .07), (.08, .06), (.004, .004)], ANA if k % 2 else PLAKA, 7, 4, sq=3, roles=lambda i, j: KENAR if i > 8 else (KENARK if i < 2 else ANA)); f.ekle(p, (0, 0, 0), [(0, tuple(u * .8), ((u.z, 0, -u.x), 60), .3), (.12, tuple(u * .3), ((u.z, 0, -u.x), 50), 1), (.2, (0, 0, 0), None, 1.05), (.95, (0, 0, 0), None, 1), (1.02, (0, 0, 0), None, .001)], "hava")
    f = d["vur"]; p = P("bicki"); p.slab([(-1.6, .1), (-.5, -.12), (.6, -.1), (1.6, .25), (.6, .16), (-.5, .16)], .05, KEMIK, rot(Z, -38), KENAR, inset=.03); p.slab([(-1.3, .08), (-.4, -.2), (.6, -.18), (1.3, .22), (.6, .24), (-.4, .24)], .03, ANA, rot(Z, -38), ANA); f.an(p, (0, 0, 0), 0, .25, 1, 1.1)
    for sg in (1, -1): p = P("yarim"); p.slab([(0, 0), (.7, .1), (.5, .5), (0, .7)], .06, ACIK, rot(Z, -38 + (90 if sg > 0 else -90)), KENAR); f.ekle(p, (0, 0, 0), [(0, (0, 0, 0), None, .001), (.08, (0, 0, 0), None, .6), (.3, (sg * .3, sg * .4, 0), (Z, 20 * sg), .7), (.36, (sg * .4, sg * .5, 0), (Z, 25 * sg), .001)], "hava")
    return d
def bosluk_carki():
    d = U("ucan", "vur"); p = P("cark"); p.lathe([(.16, -.04), (.24, -.05), (.24, .05), (.16, .04)], KENAR, 16); [p.slab([(.22, -.08), (.5, -.16), (.95, .12), (.55, .1), (.24, .12)], .05, [PLAKA, ANA, ACIK][k % 3], rot(X, 90) @ rot(Z, 60 * k), KENAR, inset=.02) for k in range(6)]; don(d["ucan"], p, (0, 0, 0), 0, .9, 5, (0, 1, 0), gir=.05); f = d["vur"]
    for j in range(4): p = P("kademe"); n = 6; R = .85 - .19 * j; ol = [(cos(TAU * k / n) * R, sin(TAU * k / n) * R) for k in range(n)]; p.slab(ol, .05 + .02 * j, [ANA, KENAR, PLAKA, KOYU][j], None, KENAR if j % 2 == 0 else KENARK); f.ekle(p, (0, .9, 0), [(0, (0, 0, 0), None, .001), (.04 * j + .01, (0, 0, 0), None, .3), (.12 + .04 * j, (0, 0, 0), (Z, 40 * (-1) ** j), 1.1), (.4, (0, 0, 0), (Z, 100 * (-1) ** j), 1), (.62 - .05 * j, (0, 0, 0), (Z, 200 * (-1) ** j), .001)], "hava")
    parca(f, (0, .5, 0), 6, .07, 1.8, 0); return d
def kandil():
    d = U("ucan", "vur"); p = P("kandil"); p.lathe([(.1, -.3), (.18, -.27), (.18, -.22), (.1, -.2)], KENAR, 8); p.lathe([(.1, .2), (.18, .22), (.18, .27), (.05, .36)], KENAR, 8); p.sph((0, 0, 0), (.12, .17, .12), KEMIK, 10, 7); [p.tube([(sin(a) * .15, -.22, cos(a) * .15), (sin(a) * .26, 0, cos(a) * .26), (sin(a) * .15, .22, cos(a) * .15)], (.03, .016), ANA, 5, 3) for a in [TAU * k / 6 for k in range(6)]]; don(d["ucan"], p, (0, 0, 0), 0, 1.2, 3, (.3, 1, 0), gir=.06); f = d["vur"]
    for k in range(8): a = TAU * k / 8; p = P("yaprak"); u = V((sin(a), .35, cos(a))).normalized(); p.slab([(-.05, 0), (.05, 0), (.13, .35), (0, .62), (-.13, .35)], .04, [ACIK, KEMIK][k % 2], frame((0, 0, 0), V((0, 1, 0)), u), KENAR); f.ekle(p, V((0, .25, 0)), [(0, (0, 0, 0), None, .001), (.02, (0, 0, 0), None, .5), (.1, tuple(u * .3), None, 1.15), (.28, tuple(u * .6), None, .9), (.34, tuple(u * .7), None, .001)], "hava")
    cember(f, (0, 0, 0), .4, 6, 0, .3, .26, 48); return d
def omurga_yarmasi():
    d = U("vur"); f = d["vur"]; yarik(f, [(0, .4), (.15, 2.5), (-.15, 5), (0, 8)], .26, 0, 13, yuk=.26, adim=.62)
    for k in range(13): z = .8 + .58 * k; h = .7 + .9 * sin(pi * (k + 1) / 14); p = P("kaburga"); [p.tube([(0, 0, 0), (sg * h * .55, h * .35, 0), (sg * h * .5, h * 1.05, 0)], [(.09, .07), (.08, .06), (.004, .004)], ANA if k % 2 else PLAKA, 6, 3, sq=3, roles=lambda i, j: KENAR if i > 3 else ANA) for sg in (1, -1)]; p.box((0, .06, 0), (.24, .16, .5), KENAR, None, KENARK); f.cik(p, (0, 0, z), .045 * k, .13, yuk=h, gom=1.1 + .05 * k)
    [levha(f, (sg * (.95 + .1 * (k % 2)), 0, 1.2 + 1.1 * k), (sg, 0, .4), .6 + .12 * k, .55, .08 * k + .05, 42) for k in range(6) for sg in (1, -1)]; parca(f, (0, 0, 1), 10, .13, 3.6, 0, yon=(0, 0, 1)); return d
def yildiz_civisi():
    d = U("ucan", "vur"); g = lambda p: (p.slab(yild(6, .34, .18), .1, KENAR, rot(X, 90) @ XY(0, 0, -.9), KENARK), p.lathe([(.09, .9), (.09, -.1), (.0, -.75)], ANA, 6, roles=[ANA, KEMIK]), p)[2]; don(d["ucan"], g(P("civi")), (0, 0, 0), 0, .8, 1, (0, 1, 0), gir=.04); f = d["vur"]; f.ekle(g(P("civi")), (0, .55, 0), [(0, (0, 1.2, 0), None, 1), (.04, (0, 0, 0), None, 1), (1.2, (0, 0, 0), None, 1), (1.6, (0, -1.6, 0), None, 1)], "yer"); cember(f, (0, 0, 0), .5, 6, .03, .45, .36, 36, bant=True); [yarik(f, [(sin(a) * .25, cos(a) * .25), (sin(a) * 1.1, cos(a) * 1.1)], .07, .04, 12, yuk=.08) for a in [TAU * k / 6 + .5 for k in range(6)]]; parca(f, (0, 0, 0), 6, .07, 2.2, .03); return d
# id -> (yeni ad, üretici, not)
TEK = {"susanoo": ("Kızak", kizak), "susanoo_kobushi": ("Mühür Taşı Yumruğu", muhur_yumruk), "kyoso_enbu": ("Dönen Dümen", donen_dumen), "susanoo_kamui_raikiri": ("Burgu Çakması", burgu_cakmasi), "susanoo_dan": ("Üç Kat Kesik", uc_kat_kesik), "susanoo_retsu": ("Çapa Kaldıracı", kaldirac), "susanoo_nito_no_mai": ("Çift Yelken", cift_yelken), "totsuka_renzokugiri": ("Çan Dili", can_dili), "totsuka_no_tsurugi": ("Mühür İğnesi", muhur_ignesi), "yata_no_kagami": ("Döner Kapak", doner_kapak), "susanoo_kai": ("Mengene", mengene), "kanseitai_susanoo_kishin": ("Gök Kazığı", gok_kazigi), "amaterasu_zanka": ("Kor Tohumları", kor_tohum), "susanoo_kaien": ("Ocak Burgusu", ocak_burgusu), "enton_kagutsuchi_no_tsurugi": ("Kara Diken", kara_diken), "susanoo_gokakyu": ("Ocak Güneşi", ocak_gunesi), "susanoo_tsukumo": ("Kirpi Yağmuru", kirpi_yagmuru), "susanoo_chidori": ("Örs Şimşeği", ors_simsegi), "amaterasu_entenka": ("Kara Yele", kara_yele),
    "yasaka": ("Bağ Düğümleri", lambda: halkalar(False)), "enton_yasaka": ("Kara Bağ Düğümleri", lambda: halkalar(True)), "kagutsuchi_no_yumiya": ("Kara Alev Oku", lambda: ok_teknik(True)), "indora_no_ya": ("Fırtına Halkası Oku", lambda: ok_teknik(False)), "susanoo_hozan": ("Kapan", kapan), "kamui_shuriken": ("Boşluk Çarkı", bosluk_carki), "yuva_0": ("Kandil Yağmuru", kandil), "yuva_1": ("Omurga Yarması", omurga_yarmasi), "yuva_2": ("Yıldız Çivisi Yağmuru", yildiz_civisi)}
