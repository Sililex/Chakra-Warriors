"""Ortak beden: ters çevrilmiş TEKNE iskeleti fikri. Kademeler birbirine büyür:
T1 tekne postaları (kafes) -> T2 çatkı (omurga, postalar, kol direkleri, parmaklar) -> T3 kaplama (göğüste kullanıcının durduğu OCAK oyuğu)
-> T4 bacaklar, kuşak -> T5 yelken kanatlar."""
from skit import *

# ocak oyuğu (bütün zırhların uyması gereken ortak açıklık): alt 1.135, tepe 1.385, yarı en .074
NY0, NY1, NW = 1.135, 1.388, .074
def niche_w(y):
    if y < NY0 or y > NY1: return 0
    t = (y - NY0) / (NY1 - NY0)
    return NW * (1 if t < .5 else math.sqrt(max(0, 1 - ((t - .5) / .5) ** 2.2)))
TOR = [(.93, .175, .135, 0), (.99, .19, .145, .002), (1.06, .19, .15, .005), (1.14, .215, .168, .006), (1.24, .262, .188, .0), (1.33, .282, .185, -.008), (1.40, .235, .15, -.02), (1.45, .13, .105, -.03)]
def tor(y):
    for a, b in zip(TOR, TOR[1:]):
        if y <= b[0]:
            t = max(0, (y - a[0]) / (b[0] - a[0])); t2 = t * t * (3 - 2 * t) * .5 + t * .5
            return [lerp(a[i], b[i], t2) for i in (1, 2, 3)]
    return list(TOR[-1][1:])
def tp(a, y, out=0.0):
    """Gövde yüzeyinde nokta: a açı (0 ön, + sol), out dışa pay. Hafif köşeli kesit"""
    rx, rz, cz = tor(y); s, c = sin(a), cos(a); m = (abs(s) ** 2.5 + abs(c) ** 2.5) ** (-1 / 2.5)
    return V((s * m * (rx + out), y, cz + c * m * (rz + out)))
def tz(x, y, out=0):
    """Ön yüzde verilen x için açı"""
    lo, hi = 0, pi / 2
    for _ in range(24):
        m = (lo + hi) / 2
        if tp(m, y, out).x < abs(x): lo = m
        else: hi = m
    return lo if x >= 0 else -lo


def kafes():
    """T1 (oyuncuyu saran, boy 2.05): arkada oymalı omurga, iki yanda tekne postaları, uçları birleştiren küpeşte, önde açık"""
    p = P("T1_kafes", "Chest")
    keel = [(0, .02, -.52), (0, .5, -.66), (0, 1.1, -.68), (0, 1.65, -.55), (0, 2.02, -.2), (0, 2.12, .16), (0, 2.02, .36), (0, 1.9, .34)]
    p.tube(keel, [(.05, .07), (.06, .09), (.065, .1), (.06, .09), (.05, .075), (.04, .055), (.03, .04), (.012, .016)], ANA, 8, 5, up=(1, 0, 0), sq=4)
    p.tube([(q[0], q[1] * 1.012 + .01, q[2] * 1.1 - .01) for q in keel[:6]], [(.022, .04)] * 6, KENAR, 6, 5, up=(1, 0, 0), sq=4)
    p.mir = True
    for i in range(6):
        t = i / 5; y = lerp(.34, 1.78, t); w = [.66, .78, .82, .8, .7, .5][i]; zb = [-.6, -.66, -.68, -.64, -.54, -.36][i]
        dr = [.02, -.02, -.05, -.06, -.04, .02][i]
        pts = [(0.02, y, zb), (w * .62, y + .1, zb * .72), (w, y + .08, -.02), (w * .86, y + dr, .4), (w * .5, y + dr * 2.4 - .03, .6)]
        p.tube(pts, [(.05, .034), (.062, .03), (.066, .028), (.056, .026), (.034, .02)], ANA, 8, 5, sq=4)
        p.tube([(V(q) * 1.0 + V((q[0] * .045, 0, q[2] * .045))) for q in pts[:4]], [(.02, .012), (.026, .012), (.028, .012), (.012, .01)], ACIK, 6, 5, sq=4)
        # uç başlığı ve kök kelepçesi
        e = V(pts[4]); p.box(e, (.085, .11, .06), KENAR, None, KENARK, .2)
        p.box((.05, y, zb - .02), (.11, .13, .1), KENAR, None, KENARK, .15)
    # küpeşte: posta uçlarını bağlayan iki ön ray, tepede pruva burnuna kavuşur; yanlarda boy kuşağı
    ends = []; sides = []
    for i in range(6):
        t = i / 5; y = lerp(.34, 1.78, t); w = [.66, .78, .82, .8, .7, .5][i]; dr = [.02, -.02, -.05, -.06, -.04, .02][i]
        ends.append(V((w * .5, y + dr * 2.4 - .03, .6))); sides.append(V((w + .02, y + .08, -.02)))
    p.tube([V((.3, .1, .56))] + ends + [V((.12, 2.02, .5)), V((.03, 2.08, .34))], [(.03, .04)] * 7 + [(.028, .036), (.02, .026)], PLAKA, 8, 4, up=(1, 0, 0), sq=4)
    p.tube([V((.5, .06, -.04))] + sides + [V((.26, 2.0, -.06)), V((.05, 2.1, -.02))], [(.016, .034)] * 7 + [(.014, .03), (.012, .02)], KENARK, 6, 4, up=(1, 0, 0), sq=4)
    p.mir = False
    for i in range(7):   # omurga çivileri
        q = cr([V(k) for k in keel], .06 + i * .1); p.box(q + V((0, 0, -.1 if i < 5 else 0)) + V((0, .1 if i >= 5 else 0, 0)), (.05, .05, .05), ACIK, None, KENAR, .25)
    return p


def finger(p, sd, fr, role, jr, cap, cl=True):
    sx = 1
    for fi, f in enumerate(FINGERS):
        ch = [sd + f + s for s in (("Metacarpal", "Proximal", "Distal") if f == "Thumb" else ("Proximal", "Intermediate", "Distal"))]
        r = fr * (1.18 if f == "Thumb" else (.86 if f == "Little" else 1))
        for i, b in enumerate(ch):
            p.bone = b; a = jp(b); e = jp(ch[i + 1]) if i < 2 else a + (a - jp(ch[i - 1])) * (.95 if f == "Thumb" else 1.15)
            d = (e - a)
            p.sph(a, r * .98, jr, 8, 6)
            rr = [(r * .92, r * .86), (r * 1.06, r * 1.0), (r * .9, r * .84)] if i < 2 else [(r * .95, r * .9), (r * .95, r * .84), (r * .42, r * .3)]
            p.tube([a + d * .1, a + d * .5, a + d * (.92 if i < 2 else 1.0)], rr, role, 8, 2, up=(0, 1, 0), sq=3.2)
            if i < 2 or cl:   # sırt plakası / uç
                q = a + d * .5 + V((0, r * .62, 0))
                p.tube([a + d * .16 + V((0, r * .7, 0)), q + V((0, r * .1, 0)), a + d * (.86 if i < 2 else 1.02) + V((0, r * (.66 if i < 2 else .2), 0))], [(r * .5, r * .34), (r * .66, r * .4), (r * (.45 if i < 2 else .1), r * (.3 if i < 2 else .1))], cap, 6, 2, up=(0, 1, 0), sq=4)


def cati():
    """T2: çatkı. Direkler, çemberler, kelepçeler; içi boş (kullanıcı ortada görünür). T3 kaplaması bunun üstüne oturur"""
    p = P("T2_cati", "Chest")
    p.tube([(0, .86, -.12), (0, 1.05, -.135), (0, 1.25, -.15), (0, 1.4, -.12)], [(.03, .036), (.034, .04), (.036, .042), (.028, .034)], ANA, 8, 4, up=(1, 0, 0), sq=4)
    for i in range(8):
        y = .9 + i * .066; p.box((0, y, -.165 - .012 * sin(i * .45)), (.036, .036, .03), KENAR, None, KENARK, .2)
    p.mir = True
    for i in range(5):   # gövde postaları: arkadan öne, ocak açıklığının kenarında biter
        y = [1.03, 1.12, 1.205, 1.29, 1.37][i]; a1 = max(.33, .33)
        pts = [tp(lerp(pi - .08, a1, k / 7), y - .028 * sin(pi * k / 7) - .012 * (k / 7), -.02) for k in range(8)]
        p.tube(pts, [(.012, .021)] * 6 + [(.012, .019), (.009, .015)], ANA, 6, 2, up=(0, 1, 0), sq=4)
        p.box(pts[-1], (.03, .046, .026), KENAR, None, KENARK, .2)
        p.box(tp(pi * .5, y - .026, -.012), (.02, .05, .046), ACIK, None, ACIK, .2)
    p.tube([tp(.36, .98, -.018), tp(.36, 1.1, -.012), tp(.34, 1.25, -.01), tp(.34, 1.39, -.012)], [(.014, .012)] * 4, PLAKA, 6, 3, sq=4)   # ön direkler
    p.bone = "UpperChest"
    p.tube([(.02, 1.415, .1), (.11, 1.425, .085), (.18, 1.42, .0)], [.016, .02, .016], ANA, 8, 3)
    p.tube([(.02, 1.43, -.13), (.12, 1.435, -.12), (.18, 1.42, -.05)], [.016, .022, .016], ANA, 8, 3)
    p.bone = "Neck"; p.mir = False
    p.tube([(0, 1.4, -.05), (0, 1.55, -.02)], .03, ANA, 8, 1)
    for i in range(3): p.lathe([(.03, -.009), (.046, -.006), (.046, .006), (.03, .009)], KENAR, 12, (0, 1.435 + i * .032, -.043 + i * .008))
    p.mir = True; arm_frame(p, True)
    return p


def arm_frame(p, bare):
    ua, la, h = jp("LeftUpperArm"), jp("LeftLowerArm"), jp("LeftHand")
    p.bone = "LeftUpperArm"
    p.sph(ua, .052, KOYU if not bare else KENAR, 14, 8)
    if bare:
        p.lathe([(.036, -.01), (.066, -.006), (.066, .012), (.036, .016)], ANA, 14, ua + V((.03, 0, 0)), (1, 0, 0))
        for dz in (.026, -.026): p.tube([ua + V((.04, .0, dz)), la + V((-.025, 0, dz * .8))], [(.019, .016), (.016, .014)], ANA, 6, 1, sq=4)
        for k in (.36, .7): p.box(ua.lerp(la, k), (.03, .06, .088), ACIK, None, KENAR, .15)
    p.bone = "LeftLowerArm"
    p.lathe([(.02, -.05), (.043, -.045), (.043, .045), (.02, .05)], KENAR if bare else KOYU, 12, la, (0, 0, 1))
    if bare:
        for dy in (.026, -.022): p.tube([la + V((.03, dy * .8, 0)), la.lerp(h, .55) + V((0, dy * 1.15, 0)), h + V((-.02, dy * .7, 0))], [(.017, .018), (.02, .02), (.015, .016)], ANA, 6, 2, sq=4)
        for k in (.3, .62, .92): p.box(la.lerp(h, k), (.026, .092 if k < .9 else .072, .056), ACIK, None, KENAR, .15)
    p.bone = "LeftHand"
    c = h + V((.038, .004, -.005))
    p.sph(h, .03, KOYU, 10, 6)
    p.tube([h + V((.008, .004, -.004)), c, h + V((.074, .008, -.008))], [(.036, .02), (.046, .023), (.047, .02)], ANA, 10, 2, up=(0, 1, 0), sq=3.5)
    p.slab([(-.022, -.036), (.03, -.041), (.034, 0), (.03, .041), (-.022, .036), (-.034, 0)], .014, KENAR if not bare else ACIK, Matrix.Translation(c + V((-.004, .024, 0))) @ Matrix.Rotation(-pi / 2, 4, "X"), KENARK)
    finger(p, "Left", .0112, ANA, KOYU, ACIK)
    p.bone = "Chest"


def govde():
    """T3: kaplama. Göğüs ortasında kemerli ocak oyuğu"""
    p = P("T3_govde", "Chest")
    ys = [.9, .95, 1.0, 1.045, 1.09, NY0]; nn = 10
    ys2 = [lerp(NY0, NY1, i / nn) for i in range(nn + 1)]; ys3 = [1.41, 1.435, 1.45]
    rows = [(y, 0) for y in ys] + [(y, niche_w(y)) for y in ys2] + [(y, 0) for y in ys3]
    M = 36; vs = []
    for y, w in rows:
        a0 = tz(w, y) if w > 1e-4 else 0
        for k in range(M + 1): vs.append(tp(lerp(a0, TAU - a0, k / M), y))
    fs, rl = [], []
    for i in range(len(rows) - 1):
        for k in range(M):
            fs.append([i * (M + 1) + k, i * (M + 1) + k + 1, (i + 1) * (M + 1) + k + 1, (i + 1) * (M + 1) + k][::1])
            y = (rows[i][0] + rows[i + 1][0]) / 2
            rl.append(PLAKA if y < 1.09 else ANA)
    p._add(vs, fs, rl)
    # kaplama sıraları: üst üste binen gövde bandı (tekne kaplaması) — belde üç, sırtta tam
    p.mir = True
    for j, (y0, y1) in enumerate(((.945, 1.005), (.998, 1.06), (1.053, 1.118))):
        p.plate(lambda u, v, y0=y0, y1=y1: tp(lerp(.015, pi - .015, u), lerp(y1, y0, v), .008 + .012 * v), 12, 1, .012, ANA if j != 1 else PLAKA, KENAR, .3, .3, "d")
    # göğüs kabuğu: ocak çevresinden yana iki kanat
    def chest(u, v):
        y = lerp(1.405, 1.13, v); a = lerp(max(tz(niche_w(y) + .02, y) if niche_w(y) else .1, .06), 1.72, u)
        return tp(a, y - .02 * sin(pi * u) * v, .016 + .014 * sin(pi * v))
    p.plate(chest, 9, 7, .016, ANA, KENAR, .07, .4)
    p.plate(lambda u, v: tp(lerp(1.85, pi - .06, u), lerp(1.41, 1.14, v), .012 + .012 * sin(pi * v)), 6, 5, .014, ANA, PLAKA, .08, .3)
    p.mir = False
    # ocak: tünel + arka duvar + kemer çerçevesi
    edge = [(niche_w(y) if y < NY1 - 1e-6 else 0, y) for y in ys2]; loop = [(x, y) for x, y in edge] + [(-x, y) for x, y in edge[::-1][1:]]
    zb = -.055; n = len(loop); vv = [tp(tz(x, y), y, .002) for x, y in loop] + [V((x * 1.0, y, zb)) for x, y in loop]
    fs = [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)]; p._add(vv, fs, KOYU); 
    p._add(vv[n:], [list(range(n))], KENARK)
    fr = [tp(tz(x * 1.12, y), y, .02) + V((0, .008 if abs(x) < .03 and y > 1.3 else 0, 0)) for x, y in loop]
    p.tube(fr + [fr[0]], [(.012, .014)] * (n + 1), KENAR, 6, 1, sq=4, smooth=False)
    p.box(tp(0, NY0, .03) + V((0, -.008, .004)), (.2, .024, .05), KENAR, None, KENARK, .2)      # eşik (kullanıcının bastığı yer)
    p.sph(tp(0, 1.42, .012), (.017, .02, .014), KEMIK, 10, 6)                                  # kemer taşı: kor
    # sırt omurgası
    for i in range(6): p.box(tp(pi, 1.0 + i * .075, .02), (.05, .05, .034), KENAR if i % 2 == 0 else PLAKA, None, KENARK, .2)
    p.bone = "Neck"
    p.lathe([(.075, 0), (.068, .04), (.06, .1), (.05, .13)], KOYU, 14, (0, 1.42, -.035))
    p.bone = "UpperChest"
    p.lathe([(.11, 0), (.125, .012), (.112, .034), (.092, .038), (.085, .02)], KENAR, 20, (0, 1.425, -.03), sz=.86, roles=[PLAKA, KENAR, KENAR, KOYU])
    p.mir = True
    p.tube([(.1, 1.41, .02), (.17, 1.418, -.01), (.2, 1.4, -.02)], [(.07, .034), (.06, .04), (.05, .045)], PLAKA, 10, 2, up=(0, 1, 0))   # omuz köprüsü
    ua, la, h = jp("LeftUpperArm"), jp("LeftLowerArm"), jp("LeftHand"); arm_frame(p, False)
    p.bone = "LeftShoulder"; p.sph(ua, .06, PLAKA, 14, 8)
    p.bone = "LeftUpperArm"
    p.tube([ua + V((.01, 0, 0)), ua.lerp(la, .45), la + V((-.03, 0, 0))], [(.06, .06), (.066, .062), (.044, .044)], ANA, 12, 3, sq=2.6)
    p.lathe([(.05, -.014), (.069, -.01), (.069, .01), (.05, .014)], KENAR, 14, ua.lerp(la, .74), (1, 0, 0), roles=[KENARK, KENAR, KENARK])
    p.bone = "LeftLowerArm"
    p.tube([la + V((.02, 0, 0)), la.lerp(h, .35), la.lerp(h, .7), h + V((-.022, 0, 0))], [(.044, .044), (.066, .064), (.058, .056), (.038, .036)], ANA, 12, 3, sq=2.6)
    p.plate(lambda u, v: la.lerp(h, lerp(.14, .9, v)) + V((0, cos(lerp(-1.5, 1.5, u)), sin(lerp(-1.5, 1.5, u)))) * (.069 + .012 * sin(pi * v) - .018 * v), 6, 4, .012, PLAKA, KENAR, .1, .4)
    p.lathe([(.03, -.012), (.047, -.008), (.047, .008), (.03, .012)], KENAR, 12, h + V((-.03, 0, 0)), (1, 0, 0), roles=[KENARK, KENAR, KENARK])
    p.lathe([(.02, 0), (.045, .004), (.045, .014), (.0, .026)], KENAR, 10, la + V((0, 0, -.045)), (0, 0, -1))   # dirsek göbeği
    return p


def alt():
    """T4: kalça, kuşak, bacaklar"""
    p = P("T4_alt", "Hips")
    p.lathe([(.13, -.1), (.175, -.05), (.19, 0), (.185, .035), (.17, .05)], PLAKA, 24, (0, .945, .003), sz=.78)
    p.lathe([(.18, -.024), (.2, -.018), (.2, .018), (.18, .024)], KENAR, 24, (0, .98, .003), sz=.79, roles=[KENARK, KENAR, KENARK])
    p.mir = True
    ul, ll, ft, to = [jp("Left" + k) for k in ("UpperLeg", "LowerLeg", "Foot", "Toes")]
    ul = ul + V((.012, 0, 0))
    p.bone = "LeftUpperLeg"
    p.sph(ul, .085, KOYU, 12, 8)
    p.tube([ul + V((0, .0, 0)), ul.lerp(ll, .4), ul.lerp(ll, .92)], [(.093, .098), (.09, .095), (.06, .064)], ANA, 14, 4, up=(0, 0, 1), sq=2.5)
    p.plate(lambda u, v: ul.lerp(ll, lerp(.2, .82, v)) + V((sin(lerp(-.75, 1.7, u)) * (.1 - .022 * v), 0, cos(lerp(-.75, 1.7, u)) * (.106 - .024 * v))), 6, 3, .014, PLAKA, KENAR, .1, .4)
    p.bone = "LeftLowerLeg"
    p.lathe([(.03, -.055), (.058, -.05), (.058, .05), (.03, .055)], KOYU, 14, ll, (1, 0, 0))
    p.tube([ll + V((0, -.02, 0)), ll.lerp(ft, .3) + V((0, 0, -.012)), ll.lerp(ft, .72), ft + V((0, .03, 0))], [(.06, .062), (.078, .084), (.062, .064), (.05, .052)], ANA, 14, 4, up=(0, 0, 1), sq=2.5)
    p.plate(lambda u, v: ll.lerp(ft, lerp(.04, .86, v)) + V((sin(lerp(-1.25, 1.25, u)), 0, cos(lerp(-1.25, 1.25, u)))) * (.086 + .012 * sin(pi * min(1, v * 1.3)) - .024 * v), 6, 5, .015, PLAKA, KENAR, .1, .4)
    p.slab([(0, .085), (.046, .04), (.05, -.02), (0, -.075), (-.05, -.02), (-.046, .04)], .03, KENAR, Matrix.Translation(ll + V((0, .01, .094))), KENARK, .3)
    p.bone = "LeftFoot"
    p.sph(ft, .05, KOYU, 12, 8)
    p.tube([ft + V((0, -.03, -.06)), ft + V((0, -.036, .0)), ft + V((.0, -.052, .1)), to + V((.0, -.008, .02))], [(.042, .05), (.054, .066), (.06, .05), (.058, .036)], ANA, 12, 3, up=(0, 1, 0), sq=3.4)
    p.lathe([(.05, -.012), (.068, -.008), (.068, .01), (.05, .014)], KENAR, 14, ft + V((0, .025, 0)), roles=[KENARK, KENAR, KENARK])
    p.bone = "LeftToes"
    p.tube([to + V((0, -.004, .0)), to + V((.0, -.002, .05)), to + V((0, -.01, .092))], [(.058, .034), (.056, .032), (.034, .02)], PLAKA, 10, 3, up=(0, 1, 0), sq=3.4)
    p.tube([to + V((0, .024, .01)), to + V((0, .026, .05)), to + V((0, .008, .1))], [(.018, .01), (.022, .012), (.01, .008)], KENAR, 6, 2, up=(0, 1, 0), sq=4)
    return p


def kanat():
    """T5: çıtalı yelken kanatlar (cönk yelkeni): menteşeden yelpaze gibi açılan çıtalar, aralarında kıvrımlı gergin yelken. Sol ve sağ AYRI nesne"""
    out = []
    for nm, sx in (("T5_kanat_sol", 1), ("T5_kanat_sag", -1)):
        p = P(nm, "UpperChest"); q = P("x", "UpperChest")
        for (hx, hy, hz), angs, L, sag, n in (((.1, 1.36, -.2), (78, 4), (1.32, 1.5, 1.02), .1, 6), ((.09, 1.2, -.19), (-14, -62), (.86, .9, .62), .1, 4)):
            H = V((hx, hy, hz)); tips = []; m = n - 1
            for i in range(n):
                a = math.radians(lerp(angs[0], angs[1], i / m)); t = i / m
                l = lerp(L[0], L[1], t * 2) if t < .5 else lerp(L[1], L[2], t * 2 - 1)
                d = V((cos(a), sin(a), 0)); e = H + d * l + V((0, 0, -.26 * l * (.6 + .4 * t))); tips.append((e, d, l))
                rr = .02 if i else .034
                q.tube([H + d * .05, H + d * l * .5 + V((0, 0, -.2 * l * .6)), e], [(rr * 1.2, rr * 1.2), (rr, rr), (rr * .5, rr * .5)], KENAR if i == 0 else KENARK, 6, 4, sq=3)
                q.spike(e - d * .02, d + V((0, 0, -.1)), .11 if i else .2, rr * 1.15, KENAR, flat=1.0)
                q.sph(e, rr * 1.35, ACIK, 8, 6)
            for i in range(m):   # yelken gözü: iki çıta arasında kıvrımlı, dış kenarı içe kavisli
                (e0, d0, l0), (e1, d1, l1) = tips[i], tips[i + 1]
                def pan(u, v, e0=e0, e1=e1, H=H):
                    r = lerp(.2, .9 + sag * sin(pi * u) - .1 * u, v)
                    a = H.lerp(e0, r); b = H.lerp(e1, r); c = H + (e0 - H) * .5 * r; mid = a.lerp(b, u)
                    ce = (mid - H); L_ = lerp((a - H).length, (b - H).length, u)
                    bow = V((0, 0, -.2 * .24 * sin(pi * r)))
                    return H + ce.normalized() * L_ + bow + V((0, 0, .055 * sin(pi * u) * r))
                q.ref = tuple(H + V((0, 0, -9)))
                q.plate(pan, 4, 7, .012, ANA if i % 2 == 0 else PLAKA, ACIK, .1, .3, "d", back=PLAKA if i % 2 == 0 else ANA)
                q.plate(lambda u, v, pan=pan: pan(u, .52 + .07 * v) + V((0, 0, .012)), 4, 1, .008, KENAR, back=KENARK)   # yelken bandı
                q.ref = None
            q.lathe([(.02, -.05), (.062, -.045), (.07, 0), (.062, .045), (.02, .05)], KENAR, 12, H, (0, 0, 1), roles=[KENARK, KENAR, KENAR, KENARK])
        q.tube([(.03, 1.3, -.15), (.1, 1.36, -.2)], .035, PLAKA, 8, 1); q.tube([(.03, 1.2, -.15), (.09, 1.2, -.19)], .03, PLAKA, 8, 1)
        p._add([(x * sx, y, z) for x, y, z in q.v], q.f, q.r, flip=sx < 0); out.append(p)
    return out
