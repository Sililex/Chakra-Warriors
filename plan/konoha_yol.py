"""Konoha'nin sokak agi: sehir/konoha.json planindan data/world/konoha_yol.json (Game._plan_yol okur; koyluler, yol sorgulari, harita).
Eksikti: koyluler eski Konoha'nin sokak cizgilerinde yuruyordu (2026-12-23). Koordinat: koy merkezine (WALL_C) gore, y = kuzey."""
import json, math
KOK = 'D:/Naruto 3D Game/'; WX, WZ = 0., -60.   # konoha_bl.gd WALL_C
P = json.load(open(KOK + 'godot/data/world/sehir/konoha.json', encoding='utf8'))
TUR = dict(ana='street', cadde='street', sokak='lane', halka='lane', kiyi='path', sur='path')
f = lambda p: [[round(x - WX, 1), round(-(z - WZ), 1)] for x, z in p]


def sade(p, e=.25):   # duz cizgideki ara noktalar atilir, 40 m'de bir nokta kalir
    o = [p[0]]
    for i in range(1, len(p) - 1):
        a, b, c = o[-1], p[i], p[i + 1]; L = math.dist(a, c)
        if math.dist(a, b) > 36 or L < 1e-6 or abs((c[0] - a[0]) * (a[1] - b[1]) - (a[0] - b[0]) * (c[1] - a[1])) / L > e: o.append(b)
    return o + [p[-1]]


yol = [dict(kind=TUR[t], hw=hw, pts=f(sade(p))) for p, hw, t in P['yol']]
yol += [dict(kind='street', hw=4., pts=f([(x + a * k * math.sin(i * math.pi / 10), z + b * k * math.cos(i * math.pi / 10)) for i in range(21)])) for _, x, z, a, b in P['meydan'] for k in ((.55,) if a < 30 else (.25, .5, .78))]
# KULE: Hokage kulesinin önündeki iki meydan (konoha_bl.gd _kule_meydani): merdivenden kapıya, set kenarı boyunca, havuzların çevresi
CZ = -700.; yay = lambda r, a0, a1: [(r * math.sin(a0 + (a1 - a0) * i / 14), CZ + r * math.cos(a0 + (a1 - a0) * i / 14)) for i in range(15)]
KULE = [[(0, -385), (0, -422), (0, -434), (0, -450)], yay(259., -.40, .40), yay(296., -.24, .24)] + [[(s * 31 + 7.6 * math.sin(i * math.pi / 8), -414.5 + 7.6 * math.cos(i * math.pi / 8)) for i in range(17)] for s in (-1, 1)] + [[(s * 7, -444), (s * 52, -455)] for s in (-1, 1)]
yol += [dict(kind='street', hw=2., pts=f(k)) for k in KULE]
json.dump(dict(cadde={}, yol=yol), open(KOK + 'godot/data/world/konoha_yol.json', 'w'), separators=(',', ':'))
print('konoha_yol', len(yol), 'yol', sum(len(y['pts']) for y in yol), 'nokta')
