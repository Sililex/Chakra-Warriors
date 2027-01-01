"""13 özgün zırh. Her biri üç nesne: T3 (üst gövde), T4 (+ etek / bacak), T5 (+ sırt süsü, taç omuz). Hepsi ortak bedene oturur ve ocak açıklığını boş bırakır."""
from govde import *

UA = jp("LeftUpperArm")
SH = Matrix.Translation(UA) @ Matrix.Rotation(math.radians(58), 4, "Z")   # omuz parçası: kol inikken (duruş) tasarlanır, T poza çevrilir
def rot(ax, d): return Matrix.Rotation(math.radians(d), 4, V(ax))
def mv(*a): return Matrix.Translation(V(a))
def frame(o, n, up=(0, 1, 0)):
    """o noktasında +Z'si n olan çerçeve (levha yerleştirmek için)"""
    n = V(n).normalized(); u = V(up); u = (u - n * u.dot(n)); u = u.normalized() if u.length > 1e-4 else V((0, 0, 1)); r = u.cross(n)
    return Matrix(((r.x, u.x, n.x, o[0]), (r.y, u.y, n.y, o[1]), (r.z, u.z, n.z, o[2]), (0, 0, 0, 1)))
def hip(a, y=.97, out=0.0, k=1.0): return V((sin(a) * (.205 + out) * k, y, .003 + cos(a) * (.163 + out) * k))
def nout(a): return V((sin(a) * .163, 0, cos(a) * .205)).normalized()
class Omuz:
    """omuz parçası bağlamı"""
    def __init__(s, p, k=1.0, dx=0.0): s.p, s.k, s.dx = p, k, dx   # k küçültme, dx dışa kaydırma (baş ve ocak payı)
    def __enter__(s): s.o = (s.p.bone, s.p.xf, s.p.mir); s.p.bone, s.p.xf, s.p.mir = "LeftUpperArm", SH @ Matrix.Translation((s.dx, 0, 0)) @ Matrix.Scale(s.k, 4), True; return s.p
    def __exit__(s, *a): s.p.bone, s.p.xf, s.p.mir = s.o
def legbone(p, a):
    """etek parçasının kemiği: önde / arkada kalça, yanda üst bacak (yürürken bacakla açılır)"""
    p.bone = "LeftUpperLeg" if .5 < a < pi - .5 else "Hips"
def skirt(p, angs, fn):
    p.mir = True
    for i, a in enumerate(angs): legbone(p, a); fn(i, a)
    p.mir = False; p.bone = "Hips"
def drum(p, xf, fnc):
    o = p.xf; p.xf = (o @ xf) if o is not None else xf; fnc(); p.xf = o
def belt(p, role=KENAR, role2=PLAKA, y=.985, h=.03):
    p.bone = "Hips"; p.lathe([(.195, -h), (.222, -h * .7), (.222, h * .7), (.195, h)], role2, 26, (0, y, .003), sz=.8)
    for s in (-1, 1): p.lathe([(.21, -.006), (.23, -.004), (.23, .004), (.21, .006)], role, 26, (0, y + s * h * .75, .003), sz=.8)
def gorget(p, R, y, h, role, trim, flare=.03, a=.55):
    """boyunluk: önü açık dik yaka"""
    p.bone = "UpperChest"; p.ref = (0, y, -.03)
    p.plate(lambda u, v: V((sin(lerp(a, TAU - a, u)) * (R + flare * v), y + h * v, -.03 + cos(lerp(a, TAU - a, u)) * (R + flare * v) * .9)), 16, 2, .012, role, trim, .1, .35, "ud"); p.ref = None

# ------------------------------------------------------------------ 0 Kiremit Muhafız: üst üste küçük çatılar
def tile_roof(p, W, D, H, y, n=5, x0=0., role=ANA):
    """dışa (+x) inen kıvrık saçak"""
    f = lambda u, v: V((x0 + W * v, y - H * (1 - max(0, 1 - v) ** 2.0) + .045 * W / .2 * (abs(2 * u - 1) ** 3) * v ** 2 + .012 * v ** 4, (u - .5) * D * (1 + .22 * v)))
    p.ref = (x0, y - 1, 0); p.plate(f, 8, 5, .014, role, KENAR, .07, .5, "d", back=KENARK); p.ref = None
    for i in range(n):
        u = lerp(.07, .93, i / (n - 1)); q = [f(u, v) + V((.002, .012, 0)) for v in (0, .35, .7, 1.02)]
        p.tube(q, [(.0125, .0125)] * 4, PLAKA, 7, 3, up=(0, 1, 0)); p.sph(q[-1] + V((.004, -.002, 0)), (.008, .017, .017), KENAR, 10, 6)
def a0(t3, t4, t5):
    with Omuz(t3) as p:
        for k in range(2): tile_roof(p, .15, .22 + .03 * k, .09, .1 - .075 * k, n=5, x0=-.03 + .035 * k)
        p.tube([(-.035, .112, -.14), (-.03, .12, 0), (-.035, .112, .14)], [(.02, .022)] * 3, KENAR, 8, 3, sq=3)
        for z in (-.15, .15): p.sph((-.035, .118, z), .026, KENAR, 10, 7)
    p = t3; p.mir = True
    for k in range(3): p.box((0, 0, 0), (.1, .022, .02), KENAR, frame(tp(.62 + .05 * k, 1.375 - k * .08, .035), nout(.62)), KENARK, .2)
    p.mir = False; gorget(p, .125, 1.44, .045, ANA, KENAR, .03)
    with Omuz(t4) as p: tile_roof(p, .15, .285, .09, -.05, n=6, x0=.045)
    p = t4; belt(p)
    def pl(i, a):
        for k in range(2):
            y0 = .985 - k * .13; f = lambda u, v, y0=y0, k=k: (hip(a + (u - .5) * .74, y0 - .15 * (1 - max(0, 1 - v) ** 1.8), .015 + .035 * k + .085 * v ** 1.4 + .03 * abs(2 * u - 1) ** 3 * v) + V((0, .03 * abs(2 * u - 1) ** 3 * v, 0)))
            p.plate(f, 4, 3, .012, ANA if k == 0 else PLAKA, KENAR, .09, .5, "d", back=KENARK)
            for u in (.12, .5, .88):
                q = [f(u, v) + nout(a) * .012 for v in (.04, .5, 1.02)]; p.tube(q, .0105, PLAKA if k == 0 else ANA, 6, 3, up=(1, 0, 0)); p.sph(q[-1], .014, KENAR, 8, 6)
    skirt(p, [.4, 1.2, 1.98, 2.76], pl)
    p = t5; p.bone = "UpperChest"   # sırtta yükselen kapı çatısı
    p.mir = True; p.tube([(.09, 1.28, -.2), (.1, 1.6, -.24), (.1, 1.86, -.25)], [(.022, .022)] * 3, KENAR, 6, 2, sq=4); p.mir = False
    for y, w in ((1.66, .34), (1.86, .48)):
        for sg in (1, -1):
            f = lambda u, v, sg=sg, y=y, w=w: V((sg * w * v, y + .1 * max(0, 1 - v) ** 1.6 + .07 * v ** 4, -.25 + (u - .5) * .2))
            p.ref = (0, y - 1, -.25); p.plate(f, 3, 7, .016, ANA, KENAR, .06, .5, "dlr", back=KENARK); p.ref = None
            for i in range(5): v = .15 + i * .18; p.tube([f(0.03, v) + V((0, .012, 0)), f(.97, v) + V((0, .012, 0))], .011, PLAKA, 6, 1)
        p.tube([(0, y + .115, -.37), (0, y + .125, -.25), (0, y + .115, -.13)], .022, KENAR, 8, 2, sq=3)
    with Omuz(t5) as p: p.spike((-.035, .12, 0), (-.25, 1, 0), .15, .022, KENAR, (.3, 0, 0))

# ------------------------------------------------------------------ 1 Çan Bekçisi
BELL = [(.02, 1.0), (.055, .985), (.085, .93), (.1, .84), (.108, .6), (.115, .35), (.13, .14), (.158, .03), (.162, 0), (.14, 0), (.12, .06)]
def bell(p, k, h, o, ax=(0, 1, 0), seg=22):
    p.lathe([(r * k, y * h) for r, y in BELL], ANA, seg, o, ax, roles=[KENAR, KENAR, ANA, ANA, ANA, KENAR, ANA, KENAR, KENARK, KOYU])
def a1(t3, t4, t5):
    with Omuz(t3, 0.88, 0.03) as p:
        def f():
            bell(p, 1.05, .22, (0, 0, 0)); p.ring((0, .235, 0), .024, .009, KENAR, (0, 0, 1), 14)
            for k in range(8):
                for j in range(2): a = TAU * (k + .5) / 8; p.sph((sin(a) * .114, .165 - .05 * j, cos(a) * .114), .0125, ACIK, 8, 5)
        drum(p, mv(.055, -.09, 0) @ rot(Z, 14), f)
    p = t3; gorget(p, .13, 1.435, .07, PLAKA, KENAR, .05, .7); p.bone = "Chest"; p.mir = True
    for i in range(3):
        for j in range(3): p.sph(tp(.62 + .28 * i, 1.35 - .07 * j, .035), .0135, KENAR, 8, 6)
    p = t4; belt(p, h=.024)
    prof = [(0, .02), (.12, .055), (.3, .075), (.55, .095), (.78, .125), (.93, .17), (1, .2)]   # etek: dilimli dev çan
    def out(v):
        for a, b in zip(prof, prof[1:]):
            if v <= b[0]: return lerp(a[1], b[1], (v - a[0]) / (b[0] - a[0]))
        return .2
    def pl(i, a):
        w = [.6, 1.0, .82][i]; f = lambda u, v: hip(a + (u - .5) * w, .975 - .4 * v, out(v))
        p.plate(f, 6, 7, .016, ANA, KENAR, .07, .4, "dlr" if i != 1 else "d", back=KOYU)
        p.plate(lambda u, v: f(u, .56 + .05 * v) + nout(a) * .01, 6, 1, .012, KENAR)
        for j in range(3):
            for k in range(3): p.sph(f(.25 + .25 * k, .16 + .13 * j) + nout(a) * .01, .014, ACIK, 8, 5)
    skirt(p, [.42, 1.3, 2.62], pl)
    p = t5; p.bone = "UpperChest"   # sırtta asma kirişi ve çanlar
    p.tube([(-.42, 1.72, -.26), (-.2, 1.63, -.26), (0, 1.6, -.26), (.2, 1.63, -.26), (.42, 1.72, -.26)], [(.022, .028)] * 5, KENAR, 8, 4, sq=4)
    p.tube([(0, 1.25, -.18), (0, 1.6, -.26)], .03, KENAR, 8, 1); p.mir = True
    p.sph((.43, 1.725, -.26), .034, ACIK, 10, 7); p.ring((.33, 1.65, -.26), .02, .007, KENAR, (0, 0, 1), 12); bell(p, .8, .17, (.33, 1.46, -.26), seg=18); p.mir = False
    with Omuz(t5, 0.88, 0.03) as p: p.sph((.03, .19, 0), .022, ACIK, 10, 7)

# ------------------------------------------------------------------ 2 Kestane Kabuğu: dikenli yarık kabuklar
def burr(p, c, R, n, L, a0_=0, mask=None):
    for i in range(n):
        y = 1 - 2 * (i + .5) / n; r = math.sqrt(1 - y * y); a = i * 2.39996 + a0_; d = V((cos(a) * r, y, sin(a) * r))
        if mask and not mask(d): continue
        p.spike(V(c) + d * R * .93, d, L * (.8 + .45 * rnd(i)), .0165, PLAKA, tip=ACIK, seg=5)
def a2(t3, t4, t5):
    with Omuz(t3, 0.92, 0.025) as p:
        c = V((.03, .03, 0)); R = .135; p.ref = tuple(c)
        for s in (-1, 1):   # iki yarım kabuk, aradaki yarıkta parlak yemiş
            p.plate(lambda u, v: c + V((cos(lerp(-.75, 2.5, u)) * cos(lerp(.14, 1.4, v)), sin(lerp(-.75, 2.5, u)) * cos(lerp(.14, 1.4, v)), s * sin(lerp(.14, 1.4, v)))) * R, 9, 5, .02, ANA, KENAR, .06, .3, "u", back=ACIK)
        p.ref = None; p.sph(c, R * .84, KENAR, 16, 10)
        burr(p, c, R, 46, .075, mask=lambda d: abs(d.z) > .24 and d.x > -.45 and d.y > -.55)
    p = t3; p.bone = "Chest"; p.mir = True
    for i in range(3): p.spike(tp(.75 + .3 * i, 1.36 - .02 * i, .02), (.5 + i * .3, .5, .8 - i * .4), .08, .02, PLAKA, tip=ACIK)
    p.mir = False; gorget(p, .125, 1.435, .05, ANA, KENAR, .045)
    for i in range(7): a = lerp(.9, TAU - .9, i / 6); p.spike((sin(a) * .165, 1.47, -.03 + cos(a) * .15), (sin(a), .9, cos(a)), .075, .016, PLAKA, tip=ACIK)
    p = t4; belt(p, KENAR, ANA)
    def pl(i, a):
        L = [.26, .34, .36, .3][i]; f = lambda u, v: hip(a + (u - .5) * .8 * (1 - 1.3 * max(0, v - .35) ** 1.3), .98 - L * v, .012 + .1 * sin(pi * v * .62))
        p.plate(f, 5, 5, .018, ANA, KENAR, .1, .3, "lr", back=ACIK)
        for j in range(4):
            for k in range(3): p.spike(f(.24 + .26 * k, .14 + .2 * j), nout(a + (k - 1) * .25) + V((0, -.35, 0)), .062 + .02 * rnd(j * 3 + k, i), .013, PLAKA, tip=ACIK, seg=5)
    skirt(p, [.42, 1.18, 1.95, 2.72], pl)
    p.mir = True; p.bone = "LeftLowerLeg"
    for i in range(3): p.spike(jp("LeftLowerLeg") + V((.07, -.09 - .09 * i, .04)), (1, .3, .3), .08, .016, PLAKA, tip=ACIK)
    p = t5; p.bone = "UpperChest"; p.mir = True
    for i in range(6): t = i / 5; p.spike((.05 + .05 * (i % 2), 1.08 + .068 * i, -.19), (.55 + .3 * (i % 2), .35 + .5 * t, -1 + .4 * t), .22 + .2 * t, .03, PLAKA, (0, .25, 0), tip=ACIK)
    with Omuz(t5, 0.92, 0.025) as p: burr(p, (.03, .03, 0), .135, 13, .17, 1.3, mask=lambda d: d.x > -.4 and d.y > -.1)

# ------------------------------------------------------------------ 3 Taş Yığını: üst üste dengelenmiş yassı kayalar, halat bağ
def stone(p, c, rx, h, rz, seed, role=ANA, tilt=0, seg=11):
    w = [.86 + .26 * rnd(k, seed) for k in range(seg)]
    drum(p, mv(*c) @ rot(Z, tilt) @ rot(X, 6 * (rnd(seed, 3) - .5)), lambda: p.lathe([(.66, -h * .5), (.95, -h * .34), (1.0, h * .08), (.86, h * .4), (.58, h * .5)], role, seg, sx=rx, sz=rz, wob=lambda k, s: w[k % seg], roles=[PLAKA, role, role, ACIK], a0=seed))
def a3(t3, t4, t5):
    with Omuz(t3, 0.94, 0.02) as p:
        for i, (rx, h, dx, r) in enumerate(((.15, .062, .045, ANA), (.125, .055, .03, PLAKA), (.092, .05, .02, ANA))): stone(p, (dx, .0 + .056 * i, 0), rx, h, rx * 1.02, i + 1, r, -10 + 5 * i)
        p.rope([(-.05, .03, .14), (.07, -.02, .165), (.18, -.05, .06), (.18, -.05, -.06), (.07, -.02, -.165), (-.05, .03, -.14)], .015, KENAR, KENARK, 14)
    p = t3; p.bone = "Chest"; p.mir = True
    for i, (a, y, r) in enumerate(((.68, 1.34, .062), (1.05, 1.26, .058), (.72, 1.2, .05))):
        drum(p, frame(tp(a, y, .02), nout(a)) @ rot(X, 90), lambda: stone(p, (0, 0, 0), r, .03, r * .85, i + 7, PLAKA if i % 2 else ANA))
    p.mir = False
    for sg in (1, -1): p.rope([tp(sg * .75, 1.405, .03), tp(sg * .52, 1.28, .045), tp(sg * .5, 1.13, .03), tp(sg * .8, 1.02, .03)], .013, KENAR, KENARK, 9)
    p.bone = "UpperChest"; p.rope([(sin(a) * .15, 1.445, -.03 + cos(a) * .13) for a in [TAU * i / 12 for i in range(13)]], .02, KENAR, KENARK, 14)
    p = t4; p.bone = "Hips"; p.rope([hip(TAU * i / 14, .985, .02) for i in range(15)], .026, KENAR, KENARK, 16)
    def pl(i, a):
        for k in range(3 if i != 1 else 4):
            r = .078 - .008 * k; o = hip(a, .925 - k * .088, .035 + .026 * k); drum(p, frame(o, nout(a) + V((0, -.12, 0))) @ rot(X, 90), lambda: stone(p, (0, 0, 0), r * 1.12, .042, r * .66, i * 5 + k, [ANA, PLAKA][(i + k) % 2]))
        p.rope([hip(a, .98, .03), hip(a, .85, .075), hip(a, .7 if i != 1 else .6, .11)], .009, KENAR, KENARK, 6)
    skirt(p, [.38, 1.02, 1.62, 2.2, 2.82], pl)
    p = t5; p.bone = "UpperChest"; y = 1.36   # sırtta denge kulesi
    for i, (r, h) in enumerate(((.2, .1), (.16, .085), (.185, .075), (.125, .08), (.15, .06), (.09, .07), (.055, .08))):
        stone(p, (.03 * sin(i * 2.1), y + h / 2, -.31 + .02 * cos(i * 1.7)), r, h * 1.04, r * .62, i + 20, [ANA, PLAKA, ACIK][i % 3], 9 * sin(i * 2.7)); y += h * .97
    p.tube([(0, 1.2, -.16), (0, 1.3, -.28), (0, 1.36, -.31)], [(.1, .05), (.13, .07), (.16, .07)], PLAKA, 9, 2)
    p.rope([(-.2, 1.42, -.32), (-.1, 1.5, -.18), (.1, 1.5, -.18), (.2, 1.42, -.32)], .014, KENAR, KENARK, 8)
    with Omuz(t5, 0.94, 0.02) as p: stone(p, (.015, .17, 0), .058, .05, .055, 9, ACIK, 6); stone(p, (.015, .212, 0), .032, .04, .03, 12, KENAR, -4)

# ------------------------------------------------------------------ 4 Kale Burcu
def tower(p, R, H, n=8, seg=16):
    p.lathe([(R * .72, 0), (R * .98, .0), (R * .9, H * .12), (R * .84, H * .62), (R * 1.06, H * .72), (R * 1.06, H * .86), (R * .86, H * .86), (R * .86, H * .76)], ANA, seg, roles=[KENARK, KENAR, ANA, ANA, KENAR, KENAR, KOYU], a0=pi / seg)
    for k in range(n): a = TAU * k / n; drum(p, rot(Y, math.degrees(a)) @ mv(0, H * .93, R * .96), lambda: p.box((0, 0, 0), (R * .42, H * .2, R * .22), ANA, None, KENAR, .12))
    for k in range(4): a = TAU * (k + .5) / 4; drum(p, rot(Y, math.degrees(a)) @ mv(0, H * .4, R * .87), lambda: p.slab([(-.12 * R, -.16 * H), (.12 * R, -.16 * H), (.12 * R, .06 * H), (0, .17 * H), (-.12 * R, .06 * H)], .012, KEMIK, None, KENAR))
def a4(t3, t4, t5):
    with Omuz(t3, 0.9, 0.035) as p: drum(p, mv(.045, -.05, 0) @ rot(Z, 8), lambda: tower(p, .135, .22))
    p = t3; p.bone = "Chest"; p.mir = True   # taş sıraları
    for j in range(4):
        for i in range(3): a = .5 + .27 * i + (.1 if j % 2 else 0); p.box((0, 0, 0), (.064, .05, .02), PLAKA if (i + j) % 2 else ANA, frame(tp(a, 1.17 + j * .063, .034), nout(a)), KOYU, .14)
    p.mir = False; p.box(tp(0, 1.425, .02), (.27, .034, .06), KENAR, None, KENARK, .15)
    for i in range(5): p.box(tp(0, 1.452, .015) + V((-.11 + .055 * i, 0, 0)), (.03, .03, .045), ANA, None, KENAR, .15)
    gorget(p, .13, 1.44, .05, PLAKA, KENAR, .02, .8)
    p = t4; belt(p, KENAR, ANA, h=.034)
    def pl(i, a):
        L = [.3, .36, .33][i]; w = [.56, .86, .74][i]; f = lambda u, v: hip(a + (u - .5) * w, .96 - L * v, .02 + .075 * v)
        p.plate(f, 5, 4, .026, ANA, KENAR, .07, .25, "lr", back=KOYU)
        for j in range(4):
            for k in range(3): u = .2 + .3 * k + (.08 if j % 2 else 0); p.box((0, 0, 0), (.056, .045, .014), PLAKA, frame(f(u, .14 + .2 * j) + nout(a) * .014, nout(a + (u - .5) * w)), KOYU, .14)
        for k in range(4): u = .1 + .267 * k; p.box((0, 0, 0), (.046, .06, .032), KENAR, frame(f(u, 1.05), nout(a + (u - .5) * w)), KENARK, .14)
    skirt(p, [.4, 1.3, 2.4], pl)
    p = t5; p.bone = "UpperChest"; p.mir = True   # sırtta sur ve iki yüksek burç
    drum(p, mv(.2, 1.3, -.27), lambda: tower(p, .085, .58, 6, 12)); p.lathe([(.1, 0), (.09, .02), (.03, .14), (.0, .22)], KENAR, 12, (.2, 1.87, -.27), roles=[KENARK, KENAR, KENAR]); p.mir = False
    p.box((0, 1.46, -.27), (.3, .3, .06), ANA, None, KENAR, .1)
    for i in range(4): p.box((-.105 + .07 * i, 1.64, -.27), (.042, .07, .06), KENAR, None, KENARK, .1)
    with Omuz(t5, 0.9, 0.035) as p: p.lathe([(.12, 0), (.115, .015), (.05, .1), (.0, .17)], KENAR, 14, (.02, .13, 0), (-.14, 1, 0), roles=[KENARK, KENAR, KENAR])

# ------------------------------------------------------------------ 5 Göçebe Sazlık: tek omuzda dev saz pelerin
def reed(p, a, d, L, w, role, tip, droop=.5):
    a, d = V(a), V(d).normalized(); k = [a + d * L * t + V((0, -droop * L * t * t, 0)) for t in (0, .4, .75, 1)]
    p.tube(k, [(w * .8, w * .35), (w, w * .4), (w * .8, w * .3), (w * .12, w * .12)], role, 5, 2, up=(0, 1, 0), roles=lambda i, q: tip if i >= 5 else role)
def a5(t3, t4, t5):
    p = t3; p.bone = "LeftUpperArm"; p.xf = SH
    for r in range(4):
        n = 15 - r
        for i in range(n):
            a = lerp(-2.1, 1.35, i / (n - 1)) + .1 * (r % 2); d = V((cos(a), .5 - .1 * r, sin(a)))
            reed(p, (-.02 + cos(a) * .03, .135 - .012 * r + .01 * rnd(i, r), sin(a) * .04), d, .2 + .055 * (3 - r) + .05 * rnd(i, r + 9), .021, [PLAKA, ANA, ANA, ACIK][r], [KENARK, KENAR, KENAR, KENAR][r], .95)
    p.rope([(-.02 + cos(a) * .055, .142, sin(a) * .06) for a in [TAU * i / 8 for i in range(9)]], .017, KENAR, KENARK, 8)
    p.bone = "RightUpperArm"; p.xf = None; c = jp("RightUpperArm")   # sağ omuz: halat sargı
    for i in range(4): p.rope([c + V((-.05 - .03 * i, cos(a) * .07, sin(a) * .07)) for a in [TAU * k / 10 for k in range(11)]], .013, KENAR, KENARK, 7)
    p.bone = "Chest"
    p.rope([tp(.8, 1.42, .03), tp(.42, 1.405, .04), tp(-.42, 1.405, .04), tp(-.8, 1.33, .035), tp(-1.3, 1.2, .03), tp(-pi * .72, 1.16, .03), tp(pi * 1.1, 1.24, .03), tp(pi * .75, 1.38, .035)], .017, KENAR, KENARK, 22)
    for i in range(16): a = lerp(1.0, TAU - 1.0, i / 15); reed(p, (sin(a) * .11, 1.455, -.03 + cos(a) * .1), (sin(a), .12, cos(a)), .13 + .03 * rnd(i), .017, ANA if i % 2 else PLAKA, KENAR, .7)
    p = t4; p.bone = "Hips"; p.rope([hip(TAU * i / 14, .99, .016) for i in range(15)], .022, KENAR, KENARK, 16); p.mir = True
    for r in range(3):
        n = [13, 12, 11][r]
        for i in range(n):
            a = lerp(.12, pi - .06, (i + .5 * (r % 2)) / n); legbone(p, a); L = [.42, .33, .22][r] * (.85 + .3 * rnd(i, r)); o = hip(a, .985, .006 + .012 * r); n_ = nout(a); rl = [PLAKA, ANA, ACIK][r]
            p.tube([o, o + n_ * .055 + V((0, -L * .45, 0)), o + n_ * .09 + V((0, -L, 0))], [(.02, .008), (.028, .009), (.005, .004)], rl, 5, 3, up=n_, roles=lambda q, k: KENAR if q >= 5 else rl)
    p = t5; p.bone = "UpperChest"; p.mir = False   # yere uzanan saz pelerin + çapraz saz demeti
    for r in range(4):
        rl = [ACIK, ANA, PLAKA, ANA][r]
        for i in range(13):
            a = lerp(-1, 1, i / 12) + .04 * (r % 2); o = V((a * .2, 1.42 - .17 * r, -.16 - .015 * (3 - r) - .02 * (1 - a * a))); L = .5 + .1 * rnd(i, r)
            p.tube([o, o + V((a * .07, -L * .5, -.07)), o + V((a * .15, -L, -.12 - .02 * r))], [(.018, .007), (.026, .008), (.004, .004)], rl, 5, 3, up=(0, 0, 1), roles=lambda q, k: KENAR if q >= 5 else rl)
    for i in range(9): t = i / 8; reed(p, (-.12 - .006 * i, 1.3, -.2), (-.55 + .5 * t, 1, -.25), .7 + .15 * rnd(i), .02, ANA if i % 2 else ACIK, KENAR, .12)

# ------------------------------------------------------------------ 6 Buz Kırığı
def shard(p, o, d, L, r, role=ANA, n=5, s=0, tip=ACIK):
    d = V(d).normalized(); u = d.cross(V((0, 0, 1)) if abs(d.z) < .8 else V((0, 1, 0))).normalized(); w = d.cross(u); o = V(o)
    ang = [TAU * (k + .5 * rnd(k, s + 5)) / n for k in range(n)]; rr = [r * (.8 + .4 * rnd(k, s)) for k in range(n)]
    R = lambda t, f: [o + d * t + (u * cos(a) + w * sin(a)) * q * f for a, q in zip(ang, rr)]
    p.loft([R(0, .7), R(L * .55, 1.0), [q + d * L * .09 * (rnd(i, s) - .3) for i, q in enumerate(R(L * .72, .78))], R(L, .03)], role, roles=lambda i, k: tip if i == 2 or (k + s) % n == 0 else (PLAKA if (k + s) % 3 == 1 else role))
def a6(t3, t4, t5):
    with Omuz(t3) as p:
        for i in range(13):
            a = i * 2.4; e = .35 + .62 * rnd(i, 2); d = V((cos(a) * (1 - e) + .55, e * 1.0 - .18 * (i % 3), sin(a) * (1.1 - e))); shard(p, (.02 + .02 * cos(a), .0, .05 * sin(a)), d, .2 + .12 * rnd(i, 4), .036, ANA, 5, i)
    p = t3; p.bone = "Chest"; p.mir = True
    for i in range(7): a = .55 + .16 * i; shard(p, tp(a, 1.18 + .19 * rnd(i, 3), .005), nout(a) + V((.4, .5 - .15 * i, 0)), .09 + .04 * rnd(i), .028, [ANA, PLAKA][i % 2], 4, i)
    p.mir = False; p.bone = "UpperChest"
    for i in range(9): a = lerp(.8, TAU - .8, i / 8); shard(p, (sin(a) * .13, 1.42, -.03 + cos(a) * .115), (sin(a) * .8, 1, cos(a) * .8), .1 + .06 * abs(cos(a / 2)), .028, ANA, 4, i)
    p = t4; belt(p)
    def pl(i, a):
        for k in range(3): L = [.34, .26, .19][k] * (.9 + .25 * rnd(i, k)); shard(p, hip(a + [.0, .13, -.12][k], .985, .012 * k), nout(a) * (.34 + .16 * k) + V((0, -1, 0)), L, .046 - .006 * k, [ANA, PLAKA, KENAR][k], 5, i * 3 + k)
    skirt(p, [.32, .75, 1.17, 1.6, 2.02, 2.44, 2.87], pl)
    p.mir = True; p.bone = "LeftLowerLeg"
    for i in range(3): shard(p, jp("LeftLowerLeg") + V((.05, .02 - .1 * i, .06)), (.6, .9, .5), .12, .024, ANA, 4, i)
    p = t5; p.bone = "UpperChest"; p.mir = True   # sırttan açılan kırık güneş
    for i in range(7): a = .06 + i * .3; shard(p, (sin(a) * .07, 1.32 + cos(a) * .05, -.19), (sin(a), cos(a), -.22), [.72, .5, .66, .42, .56, .34, .4][i], .05, ANA, 5, i + 3)
    p.bone = "LeftLowerArm"
    for i in range(3): shard(p, jp("LeftLowerArm").lerp(jp("LeftHand"), .2 + .2 * i) + V((0, .05, -.03)), (-.6, .8, -.7), .13, .022, ANA, 4, i)

# ------------------------------------------------------------------ 7 Katlama Turna: kâğıt kıvrımı plakalar
def pleat(p, fn, n, th, r1, r2, trim=KENAR):
    """fn(u,v,k) k: -1/+1 kıvrım; zikzak yelpaze"""
    pts = lambda v: [V(fn(i / n, v, 1 if i % 2 else -1)) for i in range(n + 1)]
    A, B, C = pts(0), pts(.88), pts(1)
    for i in range(n):
        for (a, b), r in (((A, B), r1 if i % 2 else r2), ((B, C), trim)):
            q = [a[i], a[i + 1], b[i + 1], b[i]]; nn = (q[1] - q[0]).cross(q[3] - q[0])
            if nn.length < 1e-9: nn = (q[2] - q[3]).cross(q[3] - q[0])
            nn = nn.normalized(); m = sum(q, V((0, 0, 0))) / 4
            if nn.dot(m - p._ref(m)) < 0: q = [q[1], q[0], q[3], q[2]]; nn = -nn
            vv = [x + nn * th / 2 for x in q] + [x - nn * th / 2 for x in q]
            p._add(vv, [[0, 1, 2, 3], [7, 6, 5, 4], [1, 0, 4, 5], [2, 1, 5, 6], [3, 2, 6, 7], [0, 3, 7, 4]], [r, r2, trim, trim, trim, trim])
def a7(t3, t4, t5):
    with Omuz(t3) as p:
        p.ref = (0, -.2, 0)
        for k in range(3):
            L = .13 + .05 * k; y = .12 - .035 * k
            pleat(p, lambda u, v, s: V((-.03 + .015 * k, y + .012, 0)).lerp(V((cos(lerp(-1.25, 1.25, u)) * (L + .05) - .02, y - .3 * L * v + .013 * s * v - .04 * (2 * u - 1) ** 2, sin(lerp(-1.25, 1.25, u)) * (L + .02))), .12 + .88 * v), 10, .009, ANA, PLAKA if k % 2 else ACIK)
        p.ref = None; p.slab([(0, .05), (.035, 0), (0, -.05), (-.035, 0)], .03, KENAR, mv(-.015, .15, 0) @ rot(X, 90), KENARK)
    p = t3; p.bone = "Chest"
    for sg in (1, -1):   # çapraz kâğıt yaka
        for k in range(3): p.plate(lambda u, v: tp(sg * lerp(.95 - .1 * k + .12 * u, .5 + .1 * u + .05 * k, v), lerp(1.42, 1.1, v), .034 - .006 * k), 2, 6, .01, [ACIK, ANA, PLAKA][k], KENAR, .2, .3, "l")
    p.bone = "UpperChest"; p.ref = (0, 1.4, -.03); pleat(p, lambda u, v, s: V((sin(lerp(.85, TAU - .85, u)) * (.12 + .1 * v + .008 * s * v), 1.44 + .085 * v, -.03 + cos(lerp(.85, TAU - .85, u)) * (.11 + .09 * v + .008 * s * v))), 18, .008, ANA, ACIK); p.ref = None
    p = t4; belt(p); p.mir = True
    for k, (L, r1, r2) in enumerate(((.42, ANA, PLAKA), (.27, ACIK, ANA))):
        for a, w, n in ((.38, .62, 4), (1.3, 1.15, 8), (2.52, 1.2, 8)): legbone(p, a); pleat(p, lambda u, v, s: hip(a + (u - .5) * w, .98 - L * v, .012 + .014 * k + (.1 - .015 * k) * v + .016 * s * (.3 + .7 * v)), n, .009, r1, r2)
    p = t5; p.mir = False; p.bone = "UpperChest"   # sırtta katlama yelpaze
    p.ref = (0, 1.4, -9); pleat(p, lambda u, v, s: V((sin(lerp(-1.75, 1.75, u)) * lerp(.16, .6 + .05 * s, v), 1.4 + cos(lerp(-1.75, 1.75, u)) * lerp(.16, .6 + .05 * s, v), -.27 + .022 * s * v)), 22, .012, ANA, ACIK); p.ref = None
    p.lathe([(.02, 0), (.17, .0), (.17, .03), (.06, .05), (0, .055)], KENAR, 24, (0, 1.4, -.285), (0, 0, 1), roles=[KENARK, KENAR, KENAR, KENARK]); p.tube([(0, 1.36, -.15), (0, 1.4, -.28)], .05, PLAKA, 8, 1)
    with Omuz(t5) as p: p.slab([(0, .11), (.03, 0), (0, -.03), (-.03, 0)], .03, KENAR, mv(-.015, .2, 0), ACIK)
