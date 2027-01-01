"""Sunagakure oyuncu evinin ici (kerpic duvar, kilim, yuvarlak kiris, nis) (2026-12-19): 11 x 11 x 3.6, kapi esigi (0,0,0), derinlik +Y. Binalarla ayni 4 malzeme, oda TEK ag.
Oyunun etkilesim noktalari (interiors.gd _home, W 11 D 11): yatak (4.3, 3.0), notlar (-4.3, 8.6), orgut masasi (-4.75, 6.8), sofra (0, 6.0)
+ 4 minder, mutfak tezgahi (-5.05, 3.3), tencere (z 1.23), kesme tahtasi, fici (-5.05, 4.6), besik (3.75, 5.4), fener (0, 5.5).
'evli' (es futonu + dugun resmi), 'cocuk_0..2' ve 'aile_0..4' (bekar evindeki ev halki) ayri nesne: oyun duruma gore gosterir."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import esya as e
W, D, H = 11., 11., 3.6
SIVAC, ACIK, KOYU, HASIR, LACI, KOZ = h('#e2c89a'), h('#b98d5c'), h('#5d4534'), h('#b65a44'), h('#2f6f78'), h('#86603f')


def ab(g, o, b, c, a=0., at=AHSAP):
    g.kutu(o, b, PARCA, c, at, Matrix.Rotation(a, 3, 'Z') if a else None)


def yazma(g, P, at, c, n, u=(0, 0, 1, 1)):
    g.yuz(P, PARCA, g.at(at, *u), c, n)


def duvar_ic(g, A, B_, n, pen, atla=None):
    """A-B ic yuz dogrusu, n ice bakan normal; pen: (konum, z, en, boy) shoji pencere"""
    A, B_ = V((*A, 0)), V((*B_, 0)); u = (B_ - A).normalized(); L = (B_ - A).length; n = V((*n, 0)); xs = sorted({0, L} | {p[0] + s * p[2] / 2 for p in pen for s in (-1, 1)}); xs = _bol(xs, 1.4); zs = sorted({0, .95, 2.55, H} | {v for p in pen for v in (p[1], p[1] + p[3])})
    f = lambda a, z, d=0.: A + u * a + n * d + V((0, 0, z))
    for a, b in zip(xs, xs[1:]):
        for z0, z1 in zip(zs, zs[1:]):
            m, zm = (a + b) / 2, (z0 + z1) / 2
            if any(abs(m - p[0]) < p[2] / 2 and p[1] < zm < p[1] + p[3] for p in pen):
                continue
            P = [f(a, z0), f(b, z0), f(b, z1), f(a, z1)]; k = lambda z: .74 + .26 * min(1, z / 1.1) if z < 2 else 1 - .22 * (z - 2) / 1.6
            if z1 <= .95:   # alt kusak: koyu kirec
                g.yuz(P, SIVA, [(p.dot(u) / 9, p.z / 9) for p in P], [kat_renk(h('#b98a5e'), .9 if p.z < .5 else 1.) for p in P], n)
            else:
                g.yuz(P, SIVA, [(p.dot(u) / 9, p.z / 9) for p in P], [kat_renk(SIVAC, k(q.z) * 1.04) for q in P], n)
    ang = math.atan2(u.y, u.x); at_ = lambda a, z, d: f(a, z, d)
    for zz, b in ((.05, .1), (.97, .05)):
        for a, b2 in ([(0, L)] if zz > 2.5 or zz < .1 else [(0, L)]):
            ab(g, at_((a + b2) / 2, zz, .03), (b2 - a, .07, b), KOYU, ang)
    for i in range(int(L / 2.75) + 1):
        a = min(L - .08, max(.08, i * 2.75))
        if i in (0, int(L / 2.75)):   # kose dolgusu: yuvarlak kerpic
            g.silindir(*at_(a, 0, .04).xy, 0, H, .17, SIVAC, SIVA, 10)
    for p0, z, w, b in pen:   # shoji: sicak isikli kagit + cita
        P = [f(p0 - w / 2, z, -.08), f(p0 + w / 2, z, -.08), f(p0 + w / 2, z + b, -.08), f(p0 - w / 2, z + b, -.08)]; yazma(g, P, DUZ, (1.75, 1.5, 1.05), n)
        for s in (-1, 1):
            ab(g, f(p0 + s * w / 2, z + b / 2, 0), (.09, .2, b + .1), KOYU, ang); ab(g, f(p0, z + b / 2 + s * b / 2, 0), (w + .12, .2, .09), KOYU, ang)
        nx = max(2, round(w / .42))
        for i in range(1, nx):
            ab(g, f(p0 - w / 2 + w * i / nx, z + b / 2, -.04), (.05 if i != nx // 2 else .09, .04, b), KOZ, ang)
        for i in range(1, 4):
            ab(g, f(p0, z + b * i / 4, -.04), (w, .035, .035), KOZ, ang)


from kit import _bol


def futon(g, x, y, c, w=1.15, boy=2.15):
    g.kutu((x, y, .09), (w, boy, .18), PARCA, h('#efe9dc'), BEZ); g.kutu((x, y - .32, .22), (w + .06, boy * .68, .12), PARCA, c, BEZ); g.kutu((x, y + .36 * boy - .4, .27), (w + .06, .22, .06), PARCA, h('#efe9dc'), BEZ); g.kutu((x, y + boy / 2 - .25, .25), (w * .55, .36, .16), PARCA, h('#f3eee2'), BEZ)


def minder(g, x, y, c):
    g.kutu((x, y, .06), (.62, .62, .10), PARCA, c, BEZ); g.kutu((x, y, .115), (.08, .08, .03), PARCA, kat_renk(c, .6), BEZ)


def kitap(g, x0, x1, y, z, d, eks='x'):
    x = x0; R = (h('#8c3b32'), h('#31577a'), h('#4d6b45'), h('#c9a55c'), h('#d8cbb0'), h('#5d4a6e'))
    while x < x1 - .05:
        w, b = g.r.uniform(.04, .08), g.r.uniform(.2, .3); o = (x + w / 2, y, z + b / 2) if eks == 'x' else (y, x + w / 2, z + b / 2); g.kutu(o, (w, d, b) if eks == 'x' else (d, w, b), PARCA, g.r.choice(R), BEZ); x += w + (g.r.random() < .12) * .12


def tomar(g, o, u, r=.035, L=.34, c=h('#e6dcc0')):
    o, u = V(o), V(u); g.boru([o - u * L / 2, o + u * L / 2], r, c, 7, DUZ, PARCA, None); g.boru([o - u * (L / 2 + .04), o - u * L / 2], r * .5, KOYU, 5); g.boru([o + u * L / 2, o + u * (L / 2 + .04)], r * .5, KOYU, 5); g.boru([o - u * .02, o + u * .02], r * 1.12, h('#a8372c'), 7, DUZ)


def oda():
    g = Ag(31)
    # zemin: tas doseme + kilimler
    for i in range(11):
        for j in range(11):
            x0, y0 = -W / 2 + i, j; g.yuz([(x0, y0, 0), (x0 + 1, y0, 0), (x0 + 1, y0 + 1, 0), (x0, y0 + 1, 0)], BETON, [((x0 + a) / 3, (y0 + b) / 3) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))], kat_renk(h('#c9a57a'), g.r.uniform(.93, 1.04)), (0, 0, 1))
    e.kilim(g, 0, 6., 4.2, 3.4, h('#a8453c')); e.kilim(g, -3.3, 3.4, 1.4, 2.6, h('#2f6f78')); e.kilim(g, -3.2, 8.5, 1.7, 1.5, h('#c98a3a')); e.kilim(g, 3.4, 8.2, 2.4, 1.6, h('#7a3f4c'))
    # genkan: tas zemin + basamak, ayakkabilik, terlik, semsiye
    g.kutu((0, .85, .015), (2.4, 1.7, .03), BETON, kat_renk(GRI, .75)); g.kutu((0, 1.5, .07), (2.4, .4, .14), PARCA, KOZ, AHSAP)
    ab(g, (1.75, .45, .45), (.95, .42, .9), KOZ); [ab(g, (1.75, .23, .25 + i * .3), (.85, .03, .24), kat_renk(ACIK, .8)) for i in range(3)]; e.saksi(g, 1.55, .45, .9, .1, .14, h('#4f7387'), 2)
    for x in (-.35, -.2, .3, .45):
        g.kutu((x, .95, .05), (.11, .27, .04), PARCA, h('#8d6242') if x < 0 else LACI, BEZ)
    g.boru([(-1.5, .35, 0), (-1.5, .35, .6)], .15, h('#4f7387'), 10, DUZ, PARCA, .17); g.boru([(-1.5, .33, .1), (-1.42, .36, 1.05)], .03, h('#a8372c'), 6, BEZ)
    # duvarlar
    duvar_ic(g, (-W / 2, 0), (-W / 2, D), (1, 0), [(5.6, 1.35, 1.5, 1.15), (9.0, 1.35, 1.6, 1.15)]); duvar_ic(g, (W / 2, 0), (W / 2, D), (-1, 0), [(3.0, 1.2, 2.0, 1.3), (6.9, .55, 2.3, 1.95)]); duvar_ic(g, (-W / 2, D), (W / 2, D), (0, -1), [(2.6, 1.35, 1.6, 1.15)], 8.25)
    duvar_ic(g, (-W / 2, 0), (W / 2, 0), (0, 1), [(2.0, 1.35, 1.4, 1.15)]); P = [(-.8, .03, 0), (.8, .03, 0), (.8, .03, 2.3), (-.8, .03, 2.3)]
    yazma(g, P, KAPI, (1, 1, 1), (0, 1, 0)); [ab(g, (s * .87, .05, 1.2), (.14, .16, 2.4), KOYU) for s in (-1, 1)]; ab(g, (0, .05, 2.4), (1.9, .18, .16), KOYU)
    for i in range(4):   # kapi ici bez
        e.kumas(g, -.86 + i * .44, -.46 + i * .44, 1.75, 2.35, .62, LACI)
    ab(g, (0, 1.75, 2.38), (2.1, .05, .05), KOZ); [ab(g, (s * 1.05, 1.75, H / 2), (.16, .16, H), KOYU) for s in (-1, 1)]
    # tavan: kirisler + tahta
    for i in range(11):   # hasir tavan + yuvarlak kirisler
        x0 = -W / 2 + i; g.yuz([(x0, 0, H), (x0 + 1, 0, H), (x0 + 1, D, H), (x0, D, H)], PARCA, [g.at(AHSAP, 0, 0, 1, .5)[q] for q in (1, 2, 3, 0)], kat_renk(h('#b08a5c'), g.r.uniform(.72, .88)), (0, 0, -1))
    for i in range(9):
        g.boru([(-W / 2, .7 + i * 1.2, H - .14), (W / 2, .7 + i * 1.2, H - .14)], .11, kat_renk(KOZ, .9), 8, AHSAP)
    for x in (-2.75, 2.75):
        g.boru([(x, 0, H - .34), (x, D, H - .34)], .14, KOYU, 9, AHSAP)
    for y, z, r_ in ((4.4, 1.5, .42), (1.4, 1.75, .3)):   # duvar nisleri: kup ve kase
        pass
    # sofra
    ab(g, (0, 6., .36), (1.5, 1.0, .07), h('#8a5a38')); [ab(g, (a * .62, 6 + b * .4, .18), (.09, .09, .34), KOYU) for a in (-1, 1) for b in (-1, 1)]
    for i, (x, y) in enumerate(((0, 6.75), (.95, 6), (0, 5.25), (-.95, 6))):
        minder(g, x, y, (h('#9c4038'), LACI, h('#5d7a4a'), LACI)[i])
    g.boru([(.2, 6, .40), (.2, 6, .5), (.2, 6, .56)], .1, h('#4f7387'), 10, DUZ, PARCA, .06); g.boru([(.28, 6, .47), (.38, 6, .54)], .018, h('#4f7387'), 5)
    for x, y in ((-.35, 6.25), (.5, 5.8), (-.4, 5.75)):
        g.boru([(x, y, .395), (x, y, .47)], .035, h('#e9e4d6'), 8, DUZ, PARCA, .045)
    g.boru([(-.05, 6.1, .395), (-.05, 6.1, .43)], .12, h('#e9e4d6'), 10, DUZ, PARCA, .17); [e.top(g, (-.05 + .06 * math.cos(q * 2.1), 6.1 + .06 * math.sin(q * 2.1), .48), .05, e.TUR) for q in range(3)]
    # yatak kosesi: alcak paravan, futon, bas ucu feneri, sandik
    g.kutu((4.1, 3.05, .03), (2.6, 3.0, .06), PARCA, HASIR, BEZ); futon(g, 4.3, 3., h('#41688c')); ab(g, (5.2, 4.35, .2), (.42, .42, .4), KOZ)
    for a in (-1, 1):
        for b in (-1, 1):
            ab(g, (5.2 + a * .12, 4.35 + b * .12, .6), (.03, .03, .42), KOYU)
    g.kutu((5.2, 4.35, .58), (.22, .22, .34), PARCA, (2.1, 1.75, 1.1), DUZ); ab(g, (5.2, 4.35, .82), (.3, .3, .03), KOYU)
    for i in range(3):
        a = (.35, -.35, .35)[i]; o = V((2.55, 1.95 + i * .72, .75)); R = Matrix.Rotation(math.pi / 2 + a, 3, 'Z'); g.kutu(o, (.72, .035, 1.4), PARCA, h('#e6d9b8'), BEZ, R); [g.kutu(o + R @ V((s * .36, 0, 0)), (.05, .05, 1.5), PARCA, KOYU, AHSAP, R) for s in (-1, 1)]; [g.kutu(o + V((0, 0, s * .72)), (.74, .05, .05), PARCA, KOYU, AHSAP, R) for s in (-1, 1)]
    e.sandik(g, 4.9, 1.35, 0, .9, .55, .5, 0, None, KOZ)
    # silah duvari (sag arka): raflarda kilic, kunai, sargi; alin koruyucu kuklasi
    for zz in (1.35, 1.7):
        for y in (9.2, 10.0):
            ab(g, (W / 2 - .12, y, zz), (.2, .05, .1), KOYU)
        c = (h('#22262c'), h('#7a2f2a'))[zz > 1.5]; g.boru([(W / 2 - .16, 8.85, zz + .08), (W / 2 - .16, 9.6, zz + .11), (W / 2 - .16, 10.1, zz + .08)], .028, c, 6, DUZ); g.kutu((W / 2 - .16, 10.12, zz + .08), (.09, .03, .09), PARCA, h('#c9a55c'), METAL); g.boru([(W / 2 - .16, 10.12, zz + .08), (W / 2 - .16, 10.42, zz + .06)], .022, h('#e9e4d6'), 6, BEZ)
    ab(g, (W / 2 - .35, 9.6, .42), (.55, 1.6, .06), ACIK); [ab(g, (W / 2 - .35, y, .2), (.5, .06, .4), KOYU) for y in (8.9, 10.3)]
    for i in range(5):
        y = 9. + i * .13; q = V((W / 2 - .4, y, .47)); g.yuz([q + V((-.16, 0, .005)), q + V((0, -.03, .005)), q + V((.1, 0, .005)), q + V((0, .03, .005))], PARCA, g.at(METAL), h('#4a5058'), (0, 0, 1)); g.boru([q + V((.1, 0, .01)), q + V((.2, 0, .01))], .012, h('#e9e4d6'), 5, BEZ)
    g.boru([(W / 2 - .35, 9.95, .45), (W / 2 - .35, 9.95, .6)], .09, h('#e9e4d6'), 10, BEZ); g.boru([(W / 2 - .3, 10.15, .45), (W / 2 - .3, 10.15, .55)], .06, h('#e9e4d6'), 10, BEZ)
    # tokonoma (arka duvar, x 2.75)
    ab(g, (2.75, D - .4, .12), (2.3, .8, .24), KOZ); [ab(g, (2.75 + s * 1.2, D - .45, H / 2), (.16, .16, H), kat_renk(KOZ, 1.1)) for s in (-1, 1)]; ab(g, (2.75, D - .45, 2.5), (2.5, .12, .2), KOYU)
    g.kutu((2.75, D - .05, 1.45), (.75, .03, 1.6), PARCA, LACI, BEZ); g.kutu((2.75, D - .075, 1.48), (.52, .02, 1.2), PARCA, h('#efe6cf'), BEZ); yazma(g, [(2.5, D - .095, 1.3), (3., D - .095, 1.3), (3., D - .095, 1.8), (2.5, D - .095, 1.8)], RUZGAR, h('#efe6cf'), (0, -1, 0)); g.kutu((2.92, D - .09, 1.02), (.07, .012, .07), PARCA, h('#b23a2c'), DUZ)
    [g.boru([(2.35, D - .07, z), (3.15, D - .07, z)], .03, KOYU, 6) for z in (.63, 2.27)]; g.boru([(3.45, D - .4, .24), (3.45, D - .4, .4), (3.45, D - .4, .55)], .12, h('#41688c'), 10, DUZ, PARCA, .06)
    for a, b, c in ((.25, .55, 0), (-.2, .45, .08), (.05, .7, -.05)):
        g.boru([(3.45, D - .4, .52), (3.45 + a * .5, D - .4 + c, .52 + b * .6), (3.45 + a, D - .4 + c, .52 + b)], .012, KOYU, 4); [e.top(g, (3.45 + a * t, D - .4 + c + .03, .52 + b * t), .05, h('#e08a9a'), 5) for t in (.6, .8, 1.)]
    e.saksi(g, 5.0, D - .6, 0, .28, .36, h('#8f9aa0'), 2)
    # mutfak (oyundaki tencere / tahta noktalari): tezgah, kamado, raf, fici
    ab(g, (-5.05, 3.3, .42), (.82, 2.2, .84), KOZ); ab(g, (-5.03, 3.3, .875), (.9, 2.28, .07), ACIK); [ab(g, (-4.63, 2.65 + i * .65, .42), (.03, .56, .66), kat_renk(KOZ, 1.2)) for i in range(3)]; [ab(g, (-4.6, 2.65 + i * .65, .55), (.04, .16, .03), KOYU) for i in range(3)]
    g.kutu((-5.05, 2.75, .97), (.56, .56, .13), BETON, h('#5b5a58')); g.boru([(-5.05, 2.75, 1.03), (-5.05, 2.75, 1.22)], .19, h('#2c2f34'), 14, METAL, PARCA, .2); g.silindir(-5.05, 2.75, 1.19, 1.21, .18, h('#c08a4a'), SIVA, 14)
    ab(g, (-5.05, 3.75, .93), (.44, .34, .04), h('#d9b483')); [e.top(g, (-5.08 + i * .07, 3.73, .97), .035, (h('#f1ede2'), e.TUR)[i % 2], 6, .4) for i in range(4)]; g.boru([(-5.05, 4.15, .91), (-5.05, 4.15, 1.12)], .06, h('#4f7387'), 8)
    kubbe(g, -4.75, 1.35, .55, .52, .5, h('#c48a5c'), 14, 5); g.silindir(-4.75, 1.35, 0, .55, .58, h('#b98a5e'), SIVA, 14); g.yuz([(-4.95 + .2 * a, .84, .62 + b) for a, b in ((0, 0), (2, 0), (2, .28), (0, .28))], PARCA, g.at(KARA), (2.2, 1.1, .6), (0, -1, 0)); e.kup(g, -5.05, 5.35, 0, .3, .75); e.kup(g, 5.05, 8.2, 0, .3, .8, h('#c98f5f'))
    for z in (1.75, 2.15):
        ab(g, (-5.3, 3.3, z), (.36, 2.0, .05), KOYU)
        for i in range(6):
            b = g.r.uniform(.16, .26); g.boru([(-5.3, 2.5 + i * .32, z + .025), (-5.3, 2.5 + i * .32, z + b)], .09, g.r.choice((h('#a5543f'), h('#e0d5bb'), h('#4d6b45'), h('#4f7387'), h('#c9a55c'))), 9, DUZ, PARCA, .08)
    e.fici(g, -5.05, 4.6, 0, .24, .55); [g.boru([(-5.42, 2.35 + i * .2, 1.6), (-5.42, 2.35 + i * .2, 1.3)], .012, BORU, 5) for i in range(5)]; [g.kutu((-5.42, 2.35 + i * .2, 1.26), (.02, .1, .13), PARCA, BORU, METAL) for i in range(5)]
    # orgut masasi: harita, muhur, tomar, sancak
    ab(g, (-4.75, 6.8, .74), (.8, 1.5, .07), h('#6e452c')); [ab(g, (-4.75, 6.8 + s * .65, .36), (.7, .08, .72), KOYU) for s in (-1, 1)]; g.kutu((-4.72, 6.8, .78), (.56, .95, .01), PARCA, h('#e3d4a8'), BEZ); g.kutu((-4.7, 6.62, .8), (.07, .07, .05), PARCA, h('#a8372c'), DUZ); tomar(g, (-4.65, 7.25, .81), (1, 0, 0)); tomar(g, (-4.85, 6.3, .81), (.7, .7, 0))
    [g.boru([(-4.75 + a, 6.8 + b, .785), (-4.75 + a * .4 + .05, 6.8 + b * .3, .79)], .006, h('#a8372c'), 4) for a, b in ((.18, .3), (-.15, -.25), (.2, -.3))]; ab(g, (-4.1, 6.8, .24), (.42, .42, .06), KOZ); [ab(g, (-4.1 + a * .16, 6.8 + b * .16, .11), (.05, .05, .22), KOYU) for a in (-1, 1) for b in (-1, 1)]
    g.kutu((-5.44, 7.25, 1.85), (.02, .62, 1.0), PARCA, h('#8c2f2a'), BEZ); g.kutu((-5.42, 7.25, 1.95), (.02, .3, .3), PARCA, h('#e6dcc4'), BEZ, Matrix.Rotation(.785, 3, 'X')); g.boru([(-5.43, 6.9, 2.36), (-5.43, 7.6, 2.36)], .02, KOYU, 5)
    # not masasi + kitaplik + dolap
    ab(g, (-4.3, 8.6, .36), (1.1, .75, .06), h('#8a5a38')); [ab(g, (-4.3 + a * .45, 8.6 + b * .28, .17), (.07, .07, .34), KOYU) for a in (-1, 1) for b in (-1, 1)]; [g.kutu((-4.35 + i * .2, 8.55 + .08 * (i % 2), .395 + i * .004), (.26, .34, .008), PARCA, h('#f1ead6'), BEZ, Matrix.Rotation(.2 * i - .2, 3, 'Z')) for i in range(3)]
    g.boru([(-4.65, 8.8, .39), (-4.65, 8.8, .46)], .045, h('#22262c'), 8); g.boru([(-4.65, 8.8, .45), (-4.58, 8.86, .68)], .008, ACIK, 4); minder(g, -3.5, 8.6, h('#5d7a4a')); tomar(g, (-4., 8.8, .42), (0, 1, 0), .03, .26)
    ab(g, (-5.1, 10.05, .9), (.72, 1.6, 1.8), KOZ); [ab(g, (-4.73, 9.66 + (i % 2) * .78, .35 + i // 2 * .55), (.03, .72, .48), kat_renk(ACIK, .85)) for i in range(6)]; [g.kutu((-4.7, 9.66 + (i % 2) * .78, .35 + i // 2 * .55), (.03, .14, .04), PARCA, h('#3a3d42'), METAL) for i in range(6)]; e.sandik(g, -5.1, 9.8, 1.8, .5, .5, .3, .1)
    for x in (-1.9, -.1):
        ab(g, (x, D - .2, 1.15), (.06, .38, 2.3), KOYU)
    for i, z in enumerate((.08, .62, 1.16, 1.7, 2.27)):
        ab(g, (-1., D - .2, z), (1.8, .38, .05), KOZ)
        if i == 4:
            e.saksi(g, -.5, D - .2, z + .03, .1, .15, h('#b5653f'), 0); e.sandik(g, -1.3, D - .2, z + .03, .5, .3, .22)
        elif i % 2 == 0:
            kitap(g, -1.82, -.2, D - .2, z + .03, .26)
        else:
            for j in range(9):
                for k in range(3 - (j > 6)):
                    tomar(g, (-1.75 + j * .12 + .06 * (k % 2), D - .2, z + .07 + k * .065), (0, 1, 0), .032, .28)
    yazma(g, [(.35, D - .04, 1.35), (1.25, D - .04, 1.35), (1.25, D - .04, 1.95), (.35, D - .04, 1.95)], TABELA, h('#e6dcc4'), (0, -1, 0), (0, .754, 1, .996)) if False else None
    e.fici(g, .8, D - .45, 0, .26, .6)
    return g


def katilar():   # carpisma: gercek mobilya kutulari, ince susler yok
    g = Ag(1); g.kati = True; k = lambda o, b: g.kutu(o, b, BETON, GRI)
    k((0, D / 2, -.15), (W + .6, D + .6, .3)); k((0, D / 2, H + .15), (W + .6, D + .6, .3)); [k((s * (W / 2 + .15), D / 2, H / 2), (.3, D + .6, H)) for s in (-1, 1)]; [k((0, y, H / 2), (W, .3, H)) for y in (-.12, D + .15)]
    for o, b in (((0, 1.5, .07), (2.4, .4, .14)), ((1.75, .45, .45), (.95, .42, .9)), ((0, 6, .2), (1.5, 1., .4)), ((4.3, 3., .12), (1.2, 2.15, .24)), ((5.2, 4.35, .42), (.42, .42, .84)), ((2.55, 2.67, .75), (.3, 2.1, 1.5)), ((4.9, 1.35, .25), (.9, .55, .5)), ((W / 2 - .35, 9.6, .23), (.55, 1.6, .46)),
                 ((2.75, D - .4, .12), (2.3, .8, .24)), ((5., D - .6, .18), (.5, .5, .36)), ((-5.05, 3.3, .45), (.9, 2.28, .91)), ((-5.05, 4.65, .27), (.5, .44, .55)), ((-4.75, 6.8, .39), (.8, 1.5, .78)), ((-4.3, 8.6, .2), (1.1, .75, .4)), ((-5.1, 10.05, .9), (.72, 1.6, 1.8)), ((-1., D - .2, 1.15), (1.85, .4, 2.3)), ((.8, D - .45, .3), (.5, .5, .6)), ((-1.05, 1.75, H / 2), (.16, .16, H)), ((1.05, 1.75, H / 2), (.16, .16, H)), ((-4.75, 1.35, .5), (1.05, 1.05, 1.)), ((-5.05, 5.35, .37), (.5, .5, .75)), ((5.05, 8.2, .4), (.5, .5, .8))):
        k(o, b)
    return g


def lamba():
    g = Ag(3); g.boru([(0, 0, 0), (0, 0, -.45)], .012, KOYU, 4); pr = ((-.45, .14), (-.52, .27), (-.72, .34), (-.92, .27), (-.99, .14))
    for (a, ra), (b, rb) in zip(pr, pr[1:]):
        g.boru([(0, 0, b), (0, 0, a)], rb, (2.0, 1.7, 1.15), 14, FENER, PARCA, ra)
    return g


def es():
    g = Ag(4); futon(g, 3.12, 3., h('#b5606c')); g.kutu((.8, D - .05, 1.75), (1., .05, .78), PARCA, KOYU, AHSAP); g.kutu((.8, D - .085, 1.75), (.86, .02, .64), PARCA, h('#efe6d2'), BEZ)
    for s, c in ((-1, h('#262a33')), (1, h('#f3efe6'))):
        g.kutu((.8 + s * .14, D - .10, 1.66), (.17, .02, .34), PARCA, c, BEZ); g.boru([(.8 + s * .14, D - .115, 1.9), (.8 + s * .14, D - .095, 1.9)], .065, h('#f0cba8'), 12, DUZ, PARCA, None, True)
    return g


def cocuk(i):
    g = Ag(5 + i); futon(g, (1.55, .7, -.15)[i], 2.75, (h('#e0b23c'), h('#6aa5c8'), h('#8bb14c'))[i], .72, 1.4); return g


def aile(i):   # bekar evinde ev halki: 0 = evi cevirenin futonu (oyuncununkinin yaninda), 1 = obur yetiskin, 2-4 = kardes kosesi (sofranin sagi)
    g = Ag(9 + i); x, y, w, boy = ((3.12, 3., 1.1, 2.15), (1.55, 2.85, .95, 2.05), (4.8, 7.35, .8, 1.8), (3.85, 7.35, .8, 1.8), (2.9, 7.35, .8, 1.8))[i]
    if i == 2:
        g.kutu((3.85, 7.35, .015), (2.95, 2.1, .03), PARCA, HASIR, BEZ)
    futon(g, x, y, (h('#7a5a8c'), h('#4d6b45'), h('#c98a3c'), h('#4f7387'), h('#a5543f'))[i], w, boy); return g


if __name__ == '__main__':
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True); O = sys.argv[sys.argv.index('--') + 1]; sc = bpy.context.scene
    W_ = bpy.data.worlds.new('w'); sc.world = W_; W_.use_nodes = True; W_.node_tree.nodes['Background'].inputs[0].default_value = (1, .9, .75, 1); W_.node_tree.nodes['Background'].inputs[1].default_value = .45
    L = [bitir(oda(), 'yakin'), bitir(es(), 'evli'), bitir(cocuk(0), 'cocuk_0'), bitir(lamba(), 'lamba')]; L[3].location = (0, 5.5, H); [sc.collection.objects.link(o) for o in L]; print('IC', [o['ucgen'] for o in L])
    for p, en in (((0, 5.5, 2.4), 260), ((4.6, 4.4, 1.2), 50), ((-4.2, 3, 2.4), 60), ((0, 1.5, 2.6), 60), ((2.5, 9.3, 2.6), 70)):
        l = bpy.data.lights.new('l', 'POINT'); l.energy = en; l.color = (1, .85, .62); l.shadow_soft_size = .2; o = bpy.data.objects.new('l', l); o.location = p; sc.collection.objects.link(o)
    sc.render.engine = 'BLENDER_EEVEE_NEXT'; sc.eevee.taa_render_samples = 24; sc.view_settings.view_transform = 'Standard'; sc.render.resolution_x = 1500; sc.render.resolution_y = 900; sc.render.image_settings.file_format = 'JPEG'; c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(c); sc.camera = c; c.data.lens = 17
    for i, (a, b) in enumerate((((.3, 2.1, 1.9), (-.6, 9, 1.1)), ((-4.6, 10.6, 2.5), (2.4, 2.5, .6)), ((4.9, 5.6, 2.2), (-4.5, 6, .8)), ((-1.5, 5, 1.9), (5, 8.6, 1.)))):
        c.location = a; c.rotation_euler = (V(b) - V(a)).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = O + '/ic_%d.jpg' % i; bpy.ops.render.render(write_still=True)
    print('IC_OK')
