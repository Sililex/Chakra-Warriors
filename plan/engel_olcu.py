"""Haritadaki her modelin YERDEKI izi: godot/data/world/engel.json = {ad: [tur, x0, z0, x1, z1, [dolu hucreler]]}  (model birimi, olcek 1)
tur 0 = agac govdesi (yalniz kabuk; x1 = yaricap), 1 = dikdortgen, 2 = 2 m'lik hucreler (buyuk yapi / kaya). 0.4 m'den alcak seyler (tarla, yol) girmez.
Oyun (parsel.gd engel()) gorev / olay / toren yeri secerken bunu okur: yuklenmemis yerde de agacin, kayanin, evin icine yer secilmez (2026-12-31).
parsel.json'daki model listesi degisince yeniden kosulur."""
import json, struct, glob, os, sys, numpy as np
sys.stdout.reconfigure(encoding='utf8')
K = 'D:/Naruto 3D Game/'; W = K + 'godot/assets/world_bl/'
P = json.load(open(K + 'godot/data/world/parsel/parsel.json', encoding='utf8'))
AGAC = ("flora_", "tree_", "pine_", "willow_", "momiji_", "birch_", "palm_", "date_", "dead_", "mangrove_"); OT = ("reed_bed", "bush_", "gc_", "flora_shrub", "flora_kar_yastigi", "flora_granit", "grass_tuft")
KDIR = open(K + 'godot/scripts/world/parsel.gd', encoding='utf8').read().split('const KDIR := [')[1].split(']')[0].replace('"', '').replace('\n', '').replace('\t', '').split(','); KDIR = [k.strip() for k in KDIR]
CT = {5121: ('u1', 1), 5123: ('<u2', 2), 5125: ('<u4', 4), 5126: ('<f4', 4)}


def oku(f):
    b = open(f, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); B = b[28 + n:]; ust = {}
    for i, q in enumerate(j['nodes']):
        for c in q.get('children', []): ust[c] = i
    def yerel(q):
        if 'matrix' in q: return np.array(q['matrix'], float).reshape(4, 4).T
        M = np.eye(4); x, y, z, w = q.get('rotation', [0, 0, 0, 1]); s = q.get('scale', [1, 1, 1])
        M[:3, :3] = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]) * s; M[:3, 3] = q.get('translation', [0, 0, 0]); return M
    def acc(i, w):
        a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; t, by = CT[a['componentType']]; o = v.get('byteOffset', 0) + a.get('byteOffset', 0); st = v.get('byteStride', by * w)
        if st == by * w: return np.frombuffer(B, t, a['count'] * w, o).reshape(-1, w)
        return np.stack([np.frombuffer(B, t, w, o + st * k) for k in range(a['count'])])
    R = []
    for i, q in enumerate(j['nodes']):
        if 'mesh' not in q or 'uzak' in q.get('name', ''): continue
        M = yerel(q); k = i
        while k in ust: k = ust[k]; M = yerel(j['nodes'][k]) @ M
        for x in j['meshes'][q['mesh']]['primitives']:
            if x.get('mode', 4) != 4: continue
            p = acc(x['attributes']['POSITION'], 3).astype(float) @ M[:3, :3].T + M[:3, 3]; ix = acc(x['indices'], 1)[:, 0].astype(int) if 'indices' in x else np.arange(len(p))
            R.append((j['materials'][x['material']].get('name', '') if 'material' in x else '', p[ix].reshape(-1, 3, 3)))
    return R


def ornek(T, a, b):   # ucgenlerin a..b yuksekligindeki noktalari (buyuk ucgen de seyrek kalmasin)
    T = T[(T[:, :, 1].min(1) < b) & (T[:, :, 1].max(1) > a)]
    if not len(T): return np.zeros((0, 3))
    n = 12; u, v = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, n)); m = u + v <= 1.0001; u, v = u[m], v[m]
    p = (T[:, None, 0] + (T[:, None, 1] - T[:, None, 0]) * u[None, :, None] + (T[:, None, 2] - T[:, None, 0]) * v[None, :, None]).reshape(-1, 3); return p[(p[:, 1] >= a) & (p[:, 1] <= b)]


O = {}; yok = []
for ad in P['ad']:
    if ad.startswith(OT) or 'kopru' in ad or 'bridge' in ad or 'water_' in ad: continue
    f = next((W + d + '/' + ad + '.glb' for d in KDIR if os.path.exists(W + d + '/' + ad + '.glb')), None)
    if not f: yok.append(ad); continue
    R = oku(f)
    if ad.startswith(AGAC):
        kb = [t for m, t in R if not any(s in m.lower() for s in ('leaf', 'yaprak', 'needle', 'foli', 'tac', 'igne', 'cicek', 'moss'))]; p = ornek(np.vstack(kb), .3, 1.6) if kb else np.zeros((0, 3))
        if not len(p) and R: p = ornek(np.vstack([t for _, t in R]), .3, 1.4); print('tek malzeme', ad, [m for m, _ in R])
        if len(p): O[ad] = [0, 0, 0, round(float(np.percentile(np.hypot(p[:, 0], p[:, 2]), 97)), 2), 0]
        continue
    if not R: continue
    p = ornek(np.vstack([t for _, t in R]), .4, 3.)
    if not len(p): continue
    lo, hi = p.min(0), p.max(0); O[ad] = [1, *[round(float(v), 2) for v in (lo[0], lo[2], hi[0], hi[2])]]
    if max(hi[0] - lo[0], hi[2] - lo[2]) > 10:
        c = np.unique(np.floor(p[:, [0, 2]] / 2).astype(int), axis=0); S = set(map(tuple, c)); x0, z0 = c.min(0); x1, z1 = c.max(0); sat = {z: (min(a for a, b in S if b == z), max(a for a, b in S if b == z)) for z in set(c[:, 1].tolist())}; sut = {x: (min(b for a, b in S if a == x), max(b for a, b in S if a == x)) for x in set(c[:, 0].tolist())}
        for x in range(x0, x1 + 1):   # ic bosluk da dolu: satirda da sutunda da iki duvar arasinda kalan hucre
            for z in range(z0, z1 + 1):
                if z in sat and x in sut and sat[z][0] < x < sat[z][1] and sut[x][0] < z < sut[x][1]: S.add((x, z))
        O[ad][0] = 2; O[ad].append([int(v) for s in sorted(S) for v in s])
json.dump(O, open(K + 'godot/data/world/engel.json', 'w'), separators=(',', ':'))
print(len(O), 'model', os.path.getsize(K + 'godot/data/world/engel.json') // 1024, 'KB; dosyasi yok:', yok)
print({a: O[a][3] for a in O if O[a][0] == 0}); print({a: O[a][:5] for a in list(O) if a.startswith(('konoha_home', 'kaya_orman', 'cliff_g', 'rural_i'))})
