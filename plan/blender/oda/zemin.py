"""Koye gore oda zemini (2026-12-25). Kok: interiors.gd shell() her koyde ayni tahta seridi doser; Suna'da da Kiri'de de yer tahtaydi.
oda.py seritleri taniyip atar, yerine koyun kendi dosemesini koyar. Ust yuz .010 m: ustundeki hali / disk yuksekligi degismez.
Parca: (merkez x, z), (en, boy), kat, renk, donus(rad), ust y"""
import math, random
SIVA, TAHTA, TAS, KUMAS, METAL, KIREMIT, KAYA, YOSUN = range(8)
kr = lambda c, k: tuple(min(.96, max(.02, a * k)) for a in c)


def izgara(R, x0, x1, z0, z1, a, b, kay, renk, kat, ara=.028, oyn=.07):   # a: x boyu, b: z boyu; kay: siradan siraya kayma
    nz = max(1, round((z1 - z0) / b)); b = (z1 - z0) / nz
    for j in range(nz):
        x = x0 - (a * kay * (j % 2 if kay == .5 else j * kay % 1 / kay if kay else 0))
        while x < x1 - .02:
            u, v = max(x, x0), min(x + a, x1)
            if v - u > .09: yield ((u + v) / 2, z0 + (j + .5) * b), (v - u - ara, b - ara), kat, kr(renk, 1 + R.uniform(-oyn, oyn)), 0., .010
            x += a


def lata(R, x0, x1, z0, z1, en, renk, capraz=False, ara=.012, oyn=.1):   # ucu ucuna sasirtmali tahta
    p0, p1, q0, q1 = (z0, z1, x0, x1) if capraz else (x0, x1, z0, z1); n = max(1, round((p1 - p0) / en)); en = (p1 - p0) / n
    for i in range(n):
        q = q0 - R.uniform(0, 2.4)
        while q < q1 - .02:
            L = R.uniform(2.1, 3.7); u, v = max(q, q0), min(q + L, q1); q += L
            if v - u < .12: continue
            m, d = (p0 + (i + .5) * en, (u + v) / 2), (en - ara, v - u - ara)
            yield (m[::-1] if capraz else m), (d[::-1] if capraz else d), TAHTA, kr(renk, 1 + R.uniform(-oyn, oyn)), 0., .010


def hasir(R, x0, x1, z0, z1, renk, serit):   # tatami: 1.8 x .9, ikili sasirtma; uzun kenarlari bez seritli
    nx, nz = max(1, round((x1 - x0) / 1.8)), max(1, round((z1 - z0) / 1.8)); a, b = (x1 - x0) / nx, (z1 - z0) / nz
    for i in range(nx):
        for j in range(nz):
            cx, cz = x0 + (i + .5) * a, z0 + (j + .5) * b
            for s in (-1, 1):
                yan = (i + j) % 2 == 0; m = (cx, cz + s * b / 4) if yan else (cx + s * a / 4, cz); d = (a - .012, b / 2 - .012) if yan else (a / 2 - .012, b - .012); t = kr(renk, 1 + R.uniform(-.06, .06))
                yield m, d, KUMAS, t, 0., .008
                for q in (-1, 1): yield ((m[0], m[1] + q * (d[1] / 2 - .03)) if yan else (m[0] + q * (d[0] / 2 - .03), m[1])), ((d[0], .06) if yan else (.06, d[1])), KUMAS, serit, 0., .0105


def kenar(x0, x1, z0, z1, g, kat, renk, y=.0105):   # oda cevresinde bordur
    for m, d in ((((x0 + x1) / 2, z0 + g / 2), (x1 - x0, g)), (((x0 + x1) / 2, z1 - g / 2), (x1 - x0, g)), ((x0 + g / 2, (z0 + z1) / 2), (g, z1 - z0 - 2 * g)), ((x1 - g / 2, (z0 + z1) / 2), (g, z1 - z0 - 2 * g))): yield m, d, kat, renk, 0., y


def doseme(koy, ust, x0, x1, z0, z1, tohum=1):
    """ust: Kage makaminin ust kati. donen: (derz rengi, parcalar)"""
    R = random.Random(tohum); a = (x0, x1, z0, z1); g = .42; ic = (x0 + g, x1 - g, z0 + g, z1 - g); P = []
    if ust and koy == 'suna':   # Kazekage: koyu tugla rengi yolluk hali, kumtasi bordur
        P = [*izgara(R, *a, .9, .42, .5, (.70, .56, .38), TAS), *kenar(x0 + g, x1 - g, z0 + g, z1 - g, .16, KUMAS, (.72, .52, .26), .0115), (((x0 + x1) / 2, (z0 + z1) / 2), (x1 - x0 - 2 * g, z1 - z0 - 2 * g), KUMAS, (.43, .27, .21), 0., .011)]; return (.36, .27, .18), P
    if ust and koy in ('kiri', 'kumo'):   # Mizukage: mavi hali + sari serit + tas kenar; Raikage: duvardan duvara mavi hali
        if koy == 'kumo': return (.16, .28, .38), [(((x0 + x1) / 2, (z0 + z1) / 2), (x1 - x0, z1 - z0), KUMAS, (.40, .50, .57), 0., .010)]
        P = [*izgara(R, *a, 1.2, .8, .5, (.47, .46, .42), TAS), *kenar(x0 + 1.6, x1 - 1.6, z0 + .5, z1 - .5, .15, KUMAS, (.80, .60, .20), .0115), (((x0 + x1) / 2, (z0 + z1) / 2), (x1 - x0 - 3.2, z1 - z0 - 1.), KUMAS, (.42, .48, .58), 0., .011)]; return (.26, .27, .28), P
    if koy == 'suna': return (.44, .34, .22), [*izgara(R, *ic, 1.5, .95, .5, (.80, .66, .46), TAS), *kenar(*a, g, TAS, (.66, .42, .27))]
    if koy == 'kiri':
        P = [*izgara(R, *a, 1.2, 1.2, 0, (.50, .53, .55), TAS)]; nx = max(1, math.ceil((x1 - x0) / 1.2)); nz = max(1, round((z1 - z0) / 1.2)); b = (z1 - z0) / nz
        P += [((x0 + i * 1.2, z0 + j * b), (.24, .24), TAS, (.23, .33, .40), math.pi / 4, .0112) for i in range(1, nx) for j in range(1, nz) if x0 + i * 1.2 < x1 - .2]; return (.27, .30, .32), P
    if koy == 'kumo': return (.40, .37, .30), [*izgara(R, *ic, 2.2, .62, .5, (.72, .68, .56), TAS), *kenar(*a, g, TAS, (.30, .42, .52))]
    if koy == 'iwa':   # iki boy tas: genis sira + dar sira
        z = z0; j = 0
        while z < z1 - .05:
            b = min((.95, .5, .7)[j % 3], z1 - z); P += list(izgara(random.Random(tohum + j), x0 - (j * .53) % 1., x1, z, z + b, (1.35, .8, 1.05)[j % 3], b, 0, (.55, .46, .37), TAS, .035, .12)); z += b; j += 1
        return (.27, .22, .17), [((max(m[0] - d[0] / 2, x0) / 2 + min(m[0] + d[0] / 2, x1) / 2, m[1]), (min(m[0] + d[0] / 2, x1) - max(m[0] - d[0] / 2, x0), d[1]), k, r, w, y) for m, d, k, r, w, y in P if min(m[0] + d[0] / 2, x1) - max(m[0] - d[0] / 2, x0) > .06]
    if koy == 'ame':   # celik levha + ek yerlerinde kabarik lama
        P = [*izgara(R, *a, 2.0, 1.3, .5, (.44, .47, .50), METAL, .02, .12)]; nz = max(1, round((z1 - z0) / 1.3)); return (.17, .18, .20), P + [(((x0 + x1) / 2, z0 + j * (z1 - z0) / nz), (x1 - x0, .07), METAL, (.40, .37, .33), 0., .012) for j in range(1, nz)]
    if koy == 'oto': return (.12, .11, .13), [*izgara(R, *a, 1.4, .7, .5, (.33, .31, .35), TAS, .035, .14)]
    if koy == 'yu': return (.20, .17, .12), [*hasir(R, *a, (.70, .64, .42), (.14, .22, .18))]
    if koy == 'kusa': return (.16, .20, .12), [*hasir(R, *a, (.60, .63, .38), (.18, .32, .18))]
    if koy == 'tani': return (.34, .24, .17), [(m, d, k, kr(((.66, .40, .26), (.74, .56, .38))[(i + i // max(1, math.ceil((x1 - x0) / .62))) % 2], 1 + R.uniform(-.06, .06)), w, y) for i, (m, d, k, r, w, y) in enumerate(izgara(R, *a, .62, .62, 0, (.7, .5, .3), TAS))]
    if koy == 'uzushio': return (.30, .29, .28), [*izgara(R, *ic, 1.1, 1.1, 0, (.68, .66, .62), TAS), *kenar(*a, g, TAS, (.55, .17, .13))]
    if koy == 'shimo': return (.10, .08, .07), [*lata(R, *a, .46, (.36, .28, .22), ara=.016)]
    if koy == 'taki': return (.14, .10, .07), [*lata(R, *a, .34, (.50, .34, .21), True)]
    if koy == 'nami': return (.16, .13, .10), [*lata(R, *a, .30, (.52, .44, .34), ara=.022, oyn=.16)]
    if koy == 'tetsu': return (.07, .06, .06), [*lata(R, *ic, .36, (.27, .21, .18)), *kenar(*a, g, TAS, (.26, .27, .30))]
    return (.24, .16, .09), [*lata(R, *a, .24, (.66, .47, .29), oyn=.12)]   # Konoha: bal rengi parke
