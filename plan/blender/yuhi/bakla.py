"""Yūhi sarmaşığı: fasulye kabuğunun iki yarısı (içi boş, +Y boyunca 1 birim, dikiş YZ düzleminde), daneler, yürek biçimli yaprak.
COLOR.r ton, COLOR.a: 0 dış kabuk, .5 iç zar, 1 dane.   blender -b --python plan/blender/yuhi/bakla.py -> fx_bl/yuhi/bakla.glb"""
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../kukla/kukla.py'), encoding='utf8').read().split("temiz()\nb = nesne('bel'")[0])
CIK = KOK + '/godot/assets/fx_bl/yuhi'
DANE = [(.20, .80), (.37, 1.), (.55, 1.), (.72, .85)]


def en(v):   # kabuk yarı genişliği: sapta ince, danelerde şişkin, uçta gaga
    b = math.sin(math.pi * min(1, max(0, (v + .02) / 1.0)) ** .82) ** .62 * .175
    return max(.006, b * (1 + .10 * sum(math.exp(-((v - y) / .05) ** 2) for y, _ in DANE)))


def orta(v): return np.array((0, v, .10 * math.sin(v * math.pi) + .10 * max(0, v - .82) ** 1.2 * 3))   # hafif kavis, kıvrık gaga


def yarim(s):
    p = P(); n, m = 30, 14; V, C, F = [], [], []
    for yz in (0, 1):
        for j in range(n + 1):
            v = j / n; w = en(v) * (1. if yz == 0 else .86); o = orta(v)
            for i in range(m + 1):
                a = math.pi * i / m; q = o + np.array((s * math.sin(a) * w * (.92 + .10 * math.sin(a * 6 + v * 5)), 0, math.cos(a) * w * 1.12))
                V.append(q); dik = math.exp(-(min(i, m - i) / 1.1) ** 2)
                C.append((.30 + .45 * math.sin(a) + .18 * math.sin(v * 38 + a * 3) * .4 + .5 * dik, 0, 0, 0.) if yz == 0 else (.55 + .3 * math.sin(a), 0, 0, .5))
    W = m + 1; K = W * (n + 1)
    for yz in (0, 1):
        for j in range(n):
            for i in range(m):
                a = yz * K + j * W + i; f = (a, a + 1, a + W + 1, a + W); F.append(f if (s > 0) == (yz == 0) else f[::-1])
    for j in range(n):   # dudaklar
        for i in (0, m):
            a, b = j * W + i, (j + 1) * W + i; f = (a, b, b + K, a + K); F.append(f if (s > 0) == (i == 0) else f[::-1])
    p.ek(V, F, C)
    if s > 0:
        for y, r in DANE: q = P(); top(q, tuple(orta(y)), .092 * r, (1, 1, 1), 0., 12, .72, 1.05, .95); p.ek(q.v, q.f, [(.45 + .5 * max(0, x[1] - y + .05) / .15, 0, 0, 1.) for x in q.v])
        tup(p, [(0, -.16, -.02), (0, -.07, .012), (0, .03, .012)], [.018, .022, .034], (.4, 0, 0), 0., 7)
    return p


def yaprak():
    """yürek yaprak: +Y uç, sap kökende; damar boyunca katlı, kenarı dalgalı"""
    p = P(); n, m = 14, 5; V, C, F = [], [], []
    for j in range(n + 1):
        v = j / n; w = .46 * math.sin(math.pi * v ** .62) ** .8 * (1 - .15 * v) + .004
        for i in range(-m, m + 1):
            u = i / m; geri = .16 * abs(u) ** 1.5 * max(0, 1 - v * 3)
            V.append((u * w, v - geri, .10 * abs(u) * w * 2 - .16 * (v - .3) ** 2 + .018 * math.sin(v * 17 + u * 4) * abs(u)))
            C.append((.30 + .45 * abs(u) ** .8 + .25 * v - .28 * math.exp(-(u / .09) ** 2) + .10 * math.cos((v - abs(u) * .35) * 34), 0, 0, 0.))
    W = 2 * m + 1
    for j in range(n):
        for i in range(2 * m): a = j * W + i; F.append((a, a + 1, a + W + 1, a + W))
    p.ek(V, F, C); return p


temiz(); nesne('sag', yarim(1), aci=60); nesne('sol', yarim(-1), aci=60); nesne('yaprak', yaprak(), aci=80); yaz('bakla')
