"""Sunagakure sokak agi (2026-12-19): suna.png'deki gibi kivrimli, organik. Plan x = dogu, y = kuzey, koy merkezine gore metre.
Cikti: godot/data/world/suna_yol.json {"cadde": {kapi acisi: [merkezden kapiya noktalar]}, "yol": [{kind, pts}]}. Game._suna_yol okur:
hem zemin boyasi, hem yerlesim, hem yuruyen halk ayni agi kullanir."""
import json, math, random, sys
R = random.Random(1907); TAU = math.tau
KAGE = (0, 62)   # Kazekage binasinin kapisi; bina kuzeye 52 m
yol = []


def puruz(a, t, k=3):   # cember boyunca yumusak sapma
    return sum(math.sin(a * (i + 2) + t * (i + 1.7) * 2.1) / (i + 1.3) for i in range(k))


# halka sokaklar: merkezleri kayik, yaricaplari dalgali; tam cember degil
H = [(0, 40, 104, 9), (14, 22, 176, 17), (-18, 8, 258, 24), (12, -6, 352, 30), (-10, 0, 462, 36), (0, 10, 596, 44), (0, 0, 752, 46), (0, 0, 892, 26)]


def halka(i, a):
    cx, cy, r, d = H[i]; q = r + d * .62 * puruz(a, i * 1.9 + .4)
    return (cx + math.sin(a) * q * (1.08 if i else 1), cy + math.cos(a) * q * (.95 if i else 1))


BOS = {3: [(1.9, 2.1)], 4: [(.9, 1.1), (4.4, 4.6)], 5: [(2.1, 2.5), (5.0, 5.2)], 6: [(1.1, 1.3), (2.9, 3.1), (4.6, 4.9)], 7: [(.9, 1.2), (2.2, 2.5), (5.3, 5.6)]}
for i in range(len(H)):
    run = []; n = max(40, int(TAU * H[i][2] / 11))
    for k in range(n + 1):
        a = TAU * k / n
        if any(s < a < e for s, e in BOS.get(i, [])):
            if len(run) > 3:
                yol.append(('lane' if i != 1 else 'lane', run))
            run = []
        else:
            run.append(halka(i, a))
    if len(run) > 3:
        yol.append(('lane', run))
# caddeler: kapidan meydana kivrilarak
cadde = {}
for g, eg in ((96., 1), (29.5, -1), (215., 1)):
    t = math.radians(g); d = (math.sin(t), math.cos(t)); o = (d[1], -d[0]); P = []; L = 1000.
    for k in range(61):
        s = k / 60; u = 40 + (L - 40) * s; y = eg * (46 * math.sin(s * 5.2) * (1 - s) ** .6 + 20 * math.sin(s * 12.4 + eg)) * min(1, (1 - s) * 5) * min(1, s * 6)
        P.append((d[0] * u + o[0] * y, d[1] * u + o[1] * y))
    cadde['%g' % g] = P


def yakin(p, L):
    return min(math.dist(p, q) for q in L)


CAD = [p for P in cadde.values() for p in P]
kav = []
for i in range(len(H) - 1):   # halkalar arasi ara sokaklar: kavsaklar karsi karsiya gelmez, her biri ayri kivrilir
    say = round(TAU * H[i][2] / (50 if i < 3 else 66))
    for k in range(say):
        a = TAU * (k + .5 * (i % 2) + R.uniform(-.24, .24)) / say; b = a + R.uniform(-.16, .16) * (1.6 - i * .15); p, q = halka(i, a), halka(i + 1, b)
        if any(s < a % TAU < e for s, e in BOS.get(i, [])) or any(s < b % TAU < e for s, e in BOS.get(i + 1, [])):
            if True:
                continue
        if min(yakin(p, CAD), yakin(q, CAD)) < 24 or (i == 0 and abs(p[0]) < 34 and p[1] > 60):
            continue
        dx, dy = q[0] - p[0], q[1] - p[1]; l = math.hypot(dx, dy); w = R.uniform(-.17, .17) * l; w2 = R.uniform(-.06, .06) * l
        yol.append(('path' if i > 0 and R.random() < .7 else 'lane', [(p[0] + dx * t + -dy / l * (w * math.sin(t * math.pi) + w2 * math.sin(t * TAU)), p[1] + dy * t + dx / l * (w * math.sin(t * math.pi) + w2 * math.sin(t * TAU))) for t in [j / 10 for j in range(11)]]))
        if R.random() < .4 and i < 5:   # cikmaz
            m = yol[-1][1][5]; ln = R.uniform(18, 34); s = R.choice((-1, 1)); yol.append(('path', [(m[0] + s * -dy / l * ln * t + dx / l * 5 * t * t, m[1] + s * dx / l * ln * t + dy / l * 5 * t * t) for t in (0, .34, .67, 1)]))
# meydan: merkez acikligi cevresi + Kazekage kapisi + carsi kolu
yol.append(('lane', [(math.sin(a) * (34 + 3 * puruz(a, 5)), math.cos(a) * (30 + 3 * puruz(a, 2))) for a in [TAU * k / 24 for k in range(25)]]))
yol.append(('street', [(0, 56), (2, 44), (-1, 20), (1, 0), (-2, -30), (3, -64), (-2, -94), (6, -126), (2, -152)]))
for x, y in ((-34, 0), (34, 4)):
    b = min((halka(0, TAU * k / 90) for k in range(90)), key=lambda p: math.dist(p, (x * 3.2, y - 10))); yol.append(('lane', [(x + (b[0] - x) * t, y + (b[1] - y) * t + 5 * math.sin(t * math.pi)) for t in [j / 6 for j in range(7)]]))
# oyunun yerini sectigi yapilar (arena, talim, gozcu; BuildVillageStory._sites): sokak icinden gecmez, cevresinden dolanir
YER = [(-509, 239, 82), (198, -665, 18), (-416, 636, 12)]   # (x dogu, y kuzey, yaricap)  SUNA yer ciktisindan


def dolan(P, w):
    if not any(math.dist(p, (x, y)) < r + 60 for p in P for x, y, r in YER):
        return P
    Q = []
    for a, b in zip(P, P[1:]):
        n = max(1, int(math.dist(a, b) / 6)); Q += [(a[0] + (b[0] - a[0]) * t / n, a[1] + (b[1] - a[1]) * t / n) for t in range(n)]
    Q.append(P[-1])
    for x, y, r in YER:
        e = r + w; U = []
        for q in Q:
            d = math.dist(q, (x, y))
            if d < e + 22:   # yumusak itme: yaklastikca disari egilir
                k = max(d, .5); yeni = max(e, d + (e + 22 - d) * .35 * (1 - max(0, d - e) / 22)); q = (x + (q[0] - x) / k * yeni, y + (q[1] - y) / k * yeni)
            U.append(q)
        Q = U
    R_ = [Q[0]]
    for q in Q[1:]:
        if math.dist(q, R_[-1]) > 4 or q is Q[-1]:
            R_.append(q)
    return R_


yol = [(k, dolan(P, {'street': 11, 'lane': 7, 'path': 5}[k])) for k, P in yol]; cadde = {k: dolan(P, 10) for k, P in cadde.items()}
f = lambda P: [[round(a, 1), round(b, 1)] for a, b in P]
json.dump({'cadde': {k: f(v) for k, v in cadde.items()}, 'yol': [{'kind': k, 'pts': f(P)} for k, P in yol]}, open('D:/Naruto 3D Game/godot/data/world/suna_yol.json', 'w'), separators=(',', ':'))
from PIL import Image, ImageDraw
im = Image.new('RGB', (1400, 1400), '#e3c79a'); d = ImageDraw.Draw(im); S = lambda p: (700 + p[0] * .68, 700 - p[1] * .68)
d.ellipse([S((-1006, 1006)), S((1006, -1006))], outline='#7a4e2c', width=6)
for k, P in yol + [('street', P) for P in cadde.values()]:
    d.line([S(p) for p in P], fill={'street': '#8a5a30', 'lane': '#a87444', 'path': '#b98a5a'}[k], width={'street': 9, 'lane': 6, 'path': 3}[k])
d.ellipse([S((-26, 114)), S((26, 62))], fill='#c9412f'); im.save('D:/Naruto 3D Game/_tmp/suna2/yol.png'); print(len(yol), 'sokak', round(sum(math.dist(a, b) for k, P in yol for a, b in zip(P, P[1:]))), 'm')
