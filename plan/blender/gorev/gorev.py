"""Gorev esyalari ve mekanlari (2026-12-31 kullanici: "tum gorev itemleri, sahneleri blender ile, guzel yap").
x yan, y derinlik (on = -Y), z yukari. Her model MODEL[ad](g); g.kati = carpisma hali (yalniz buyuk parcalar)."""
import sys, os, math; U = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [U, os.path.join(os.path.dirname(U), 'siginak')]
import siginak as S
from siginak import *
MODEL = {}
def model(ad): return lambda f: MODEL.setdefault(ad, f)
ODUN = [h(q) for q in ('#8a6a47', '#7b5c3d', '#957553', '#6f5238')]; YENI = [h(q) for q in ('#c79c63', '#b98d56', '#d2a970')]; KOYU = h('#4b3828')
def ton(g, L, a=.9, b=1.08): return kat_renk(g.r.choice(L), g.r.uniform(a, b))
def Rz(a): return Matrix.Rotation(a, 3, 'Z')
def Ry(a): return Matrix.Rotation(a, 3, 'Y')
def kiris_(g, a, b, r, c, n=8): g.boru([a, b], r, c, n, AHSAP, PARCA, None, True)
BOY, EN, ARA = 26., 1.25, 2.; KIRIK = (4, 5, 7, 9)   # kopru: boy, yari en, korkuluk arasi, kirik gozler (on yuz)


def tabla_z(x):   # hafif kemer: ortada 35 cm yuksek, uclari kiyiya iner
    return .35 * (1 - (2 * x / BOY) ** 2)


@model('gv_kopru')
def _(g):
    n = 74; w = BOY / n
    if g.kati:
        for i in range(26): x = -BOY / 2 + (i + .5) * BOY / 26; g.kutu((x, 0, tabla_z(x) - .1), (BOY / 26 + .02, EN * 2, .2), PARCA, KOYU)
        for s in (-1, 1): [g.kutu((-BOY / 2 + (i + .5) * ARA, s * EN, tabla_z(-BOY / 2 + (i + .5) * ARA) + .5), (ARA, .1, 1.), PARCA, KOYU) for i in range(13) if s > 0 or i not in KIRIK]
        return
    for i in range(n):   # doseme: her kalas ayri ton, boy ve hafif burulma
        x = -BOY / 2 + (i + .5) * w; g.kutu((x, g.r.uniform(-.03, .03), tabla_z(x) - .035 + g.r.uniform(-.006, .006)), (w - .022, EN * 2 + .18 + g.r.uniform(-.06, .06), .07), PARCA, ton(g, ODUN), AHSAP, Rz(g.r.uniform(-.012, .012)) @ Ry(.07 * x / BOY))
    for s in (-1, 1):
        P = [(-BOY / 2 + k * BOY / 16, s * .85, tabla_z(-BOY / 2 + k * BOY / 16) - .2) for k in range(17)]; g.boru(P, .13, kat_renk(KOYU, 1.15), 8, AHSAP, PARCA, None, True)
    for x in (-8., -4., 0., 4., 8.):   # ayaklar: iki egik kazik, capraz bag, su cizgisinde yosun
        zt = tabla_z(x) - .3
        for s in (-1, 1): kiris_(g, (x, s * .85, zt + .1), (x, s * 1.35, -5.5), .15, ton(g, ODUN, .7, .8)); g.boru([(x, s * 1.02, -1.75), (x, s * 1.12, -2.9)], .163, h('#50503a'), 8, BEZ)
        kiris_(g, (x, -1.25, zt - .05), (x, 1.25, zt - .05), .12, ton(g, ODUN, .75, .85)); kiris_(g, (x + .13, -1., zt - .35), (x + .13, 1.15, -2.2), .06, ton(g, ODUN, .8, .9), 6); kiris_(g, (x - .13, 1., zt - .35), (x - .13, -1.15, -2.2), .06, ton(g, ODUN, .8, .9), 6)
        for s in (-1, 1): g.boru([(x, s * .9, zt - .13), (x, s * .92, zt + .05)], .172, IP, 8, BEZ)   # halat bagi
    for s in (-1, 1):
        for i in range(14):   # korkuluk dikmeleri + kapak
            x = -BOY / 2 + i * ARA; z = tabla_z(x); uc = i in (0, 13); r = .1 if uc else .065; H = 1.35 if uc else 1.08; eg = .09 * s if s < 0 and i in (5, 8) else 0
            kiris_(g, (x, s * EN, z - .3), (x, s * (EN + abs(eg)), z + H), r, ton(g, ODUN, .8, .95)); g.silindir(x, s * (EN + abs(eg)), z + H, z + H + .05, r * 1.35, KOYU, PARCA, 8)
            if uc: g.boru([(x, s * EN, z + .75), (x, s * EN, z + .98)], r * 1.12, h('#8b3a33'), 8, BEZ)
        for i in range(13):
            x0 = -BOY / 2 + i * ARA; x1 = x0 + ARA; z0, z1 = tabla_z(x0), tabla_z(x1)
            if s > 0 or i not in KIRIK:
                for q in (.95, .5): kiris_(g, (x0, s * EN, z0 + q), (x1, s * EN, z1 + q), .045, ton(g, ODUN), 6)
            else:   # kirik goz: iki uctan sarkan yarim cubuklar, sivri kirik uclar
                a, b = g.r.uniform(.3, .6), g.r.uniform(.25, .5)
                g.boru([(x0, s * EN, z0 + .95), (x0 + a, s * EN - .03, z0 + .9)], .045, ton(g, ODUN), 6, AHSAP); g.boru([(x0 + a, s * EN - .03, z0 + .9), (x0 + a + .16, s * EN - .05, z0 + .85)], .042, YENI[1], 6, AHSAP, PARCA, .004)
                g.boru([(x1, s * EN, z1 + .5), (x1 - b, s * EN - .06, z1 + .24)], .045, ton(g, ODUN), 6, AHSAP); g.boru([(x1 - b, s * EN - .06, z1 + .24), (x1 - b - .14, s * EN - .08, z1 + .12)], .042, YENI[1], 6, AHSAP, PARCA, .004)
    for x, y, a in ((-2.6, .5, .5), (3.4, -.4, 1.2), (6.6, .3, -.3)): g.kutu((x, y, tabla_z(x) + .025), (.5, .07, .04), PARCA, ton(g, ODUN), AHSAP, Rz(a))
    for s in (-1, 1):   # kiyida tas basamak + iri taslar
        for k in range(3): g.kutu((s * (BOY / 2 + .25 + k * .55), 0, -.12 - k * .09), (.62, 2.5 + g.r.uniform(-.2, .2), .3), BETON, kat_renk(g.r.choice(TASLAR), .95), None, Rz(g.r.uniform(-.04, .04)))
        for k in range(5): g.kutu((s * (BOY / 2 - .3 + g.r.uniform(-.5, .9)), g.r.choice((-1, 1)) * g.r.uniform(1.5, 1.9), -.2), (g.r.uniform(.4, .8), g.r.uniform(.4, .7), g.r.uniform(.4, .7)), BETON, kat_renk(g.r.choice(TASLAR), .85), None, Rz(g.r.uniform(0, 3)) @ Ry(g.r.uniform(-.25, .25)))


@model('gv_korkuluk')   # yeni korkuluk gozu (tasinan ve cakilan parca): koku alt ortada, on = +y ic taraf
def _(g):
    if g.kati: g.kutu((0, 0, .5), (ARA, .1, 1.), PARCA, KOYU); return
    for q in (.95, .5): kiris_(g, (-ARA / 2 + .03, 0, q), (ARA / 2 - .03, 0, q), .05, ton(g, YENI), 7)
    for k in range(5): g.kutu((-.72 + k * .36, .035, .55 + g.r.uniform(-.015, .015)), (.13, .035, 1.02), PARCA, ton(g, YENI), AHSAP, Ry(g.r.uniform(-.02, .02)))


@model('gv_kereste')   # kereste istifi: takozlar, uc kat kalas, ustunde ip + cekic
def _(g):
    if g.kati: g.kutu((0, 0, .22), (2.3, 1.5, .44), PARCA, KOYU); return
    for x in (-.8, .8): g.kutu((x, 0, .05), (.14, 1.6, .1), PARCA, KOYU, AHSAP)
    for k in range(3):
        for j in range(4 - (k == 2)): g.kutu((g.r.uniform(-.06, .06), -.57 + j * .38 + .1 * (k == 2), .14 + k * .1), (2.3 + g.r.uniform(-.12, .1), .34, .075), PARCA, ton(g, YENI), AHSAP, Rz(g.r.uniform(-.03, .03)))
    for x in (-.55, .6): g.kutu((x, 0, .24), (.05, 1.56, .31), PARCA, IP, BEZ)
    kiris_(g, (-.2, -.25, .43), (.16, -.1, .43), .02, ODUN[0], 6); g.kutu((.17, -.095, .44), (.07, .17, .07), PARCA, DEMIR, METAL, Rz(.39))


@model('gv_cekic')   # elde: kok kabzanin ortasi, bas yukarida, vurus yuzu -y
def _(g): kiris_(g, (0, 0, -.17), (0, 0, .16), .018, ODUN[0], 8); g.kutu((0, 0, .17), (.055, .19, .06), PARCA, DEMIR, METAL); g.kutu((0, -.1, .17), (.068, .03, .073), PARCA, kat_renk(DEMIR, 1.15), METAL)


def kur(ad, kati=False): g = Ag(sum(map(ord, ad)), False, None, 3, 2, (0, 0), kati); g.kati = kati; MODEL[ad](g); return bitir(g, ad)
