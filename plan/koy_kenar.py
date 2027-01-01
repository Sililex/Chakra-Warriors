"""KOY KENARI (2026-12-20): koy arazisinin dis halkasi eski dunyadan kalmisti (koy 50-150 m'lik duz duvarin ustunde duruyordu). Koyun kendi yer sekli ve yollari aynen kalir,
halka yeni dunyanin zeminine baglanir. Ayrica kaya tepelerindeki agaclar kayanin GERCEK yuzeyine oturtulur.  python plan/koy_kenar.py   (yollar.py'den sonra; ham kopyadan baslar, ust uste islemez)"""
import json, os, shutil, struct, math, numpy as np, scipy.ndimage as nd
KOK = 'D:/Naruto 3D Game/'; W = KOK + 'godot/data/world/'; S = W + 'sehir/'; HAM = KOK + '_tmp/sehir/arazi_ham/'; os.makedirs(HAM, exist_ok=True)
w = json.load(open(W + 'world.json', encoding='utf8')); q = w['world']; H = np.fromfile(W + 'height.bin', '<f4').reshape(q['h'], q['w']).astype(float)
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
bil = lambda A, x, z: nd.map_coordinates(A, [(z + q['y1']) / q['res'] - .5, (x - q['x0']) / q['res'] - .5], order=1, mode='nearest')
for v in w['villages']:
    ad = v['id']; f = ad + '_arazi.bin'; t = KOK + f'_tmp/sehir/taban_{ad}.bin'
    if not os.path.exists(S + f): continue
    if not os.path.exists(HAM + f): shutil.copy2(S + f, HAM + f)
    O = np.fromfile(HAM + f, '<f4').reshape(900, 900).astype(float); g = (np.arange(900) + .5) * 2 - 900; X, Z = np.meshgrid(g, g); D = np.hypot(X, Z); d = json.load(open(S + ad + '.json', encoding='utf8')); c = O[449, 449] if isinstance(d.get('taban'), str) else float(d.get('taban') or O[449, 449])
    YENI = bil(H, X + v['x'], Z - v['y'])
    if os.path.exists(t):   # koyun kendi kabartmasi = O - eski taban; disarida yeni zemin
        T = np.fromfile(t, '<f4').reshape(500, 500); e = lambda a: (a + 1000) / 4 - .5; ES = nd.map_coordinates(T, [e(Z), e(X)], order=1, mode='nearest')
    else: ES = np.full(O.shape, c)
    # yerlesimin gercek siniri: son yapidan disari
    uz = max([math.hypot(y[1], y[2]) for y in d['yapi']] + [300.]); ic = min(uz + 45, 700.); m = ss(ic, 880., D)   # 0 koy, 1 yeni zemin
    KAB = O - ES; kabuk = np.where(abs(KAB) > 60, np.sign(KAB) * (60 + (abs(KAB) - 60) * .35), KAB)   # halkadaki plato/ucurum kabartmasi yeni zemine eklenerek soner
    y = O * (1 - m) + (YENI + kabuk * (1 - ss(ic + 40, 870., D))) * m; y = np.where(D > 876, YENI, y)
    # yol koridoru: disari cikan yol, halkada koyun kotundan yeni zemine en cok .12 egimle iner
    y.astype('<f4').tofile(S + f); k = (D > ic) & (D < 890); gz, gx = np.gradient(y, 2.); print(ad, 'sinir %.0f' % ic, 'kenar farki once %.0f' % abs((O - YENI)[2:-2, 2]).max(), 'sonra %.1f' % abs((y - YENI)[2:-2, 2]).max(), 'halkada en dik %.2f' % np.percentile(np.hypot(gx, gz)[k], 99))


# ---------------------------------------------------------------- kaya tepesi agaclari
def glb(yol):
    b = open(yol, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); bb = b[28 + n:]; V = []
    def acc(i): a = j['accessors'][i]; v_ = j['bufferViews'][a['bufferView']]; o = v_.get('byteOffset', 0) + a.get('byteOffset', 0); ty = {5126: '<f4', 5123: '<u2', 5125: '<u4', 5121: 'u1'}[a['componentType']]; k = {'SCALAR': 1, 'VEC3': 3}[a['type']]; st = v_.get('byteStride'); return np.ndarray((a['count'], k), ty, bb, o, (st, np.dtype(ty).itemsize)).copy() if st else np.frombuffer(bb, ty, a['count'] * k, o).reshape(-1, k)
    def gez(i, M):
        nn = j['nodes'][i]; L = np.eye(4)
        if 'matrix' in nn: L = np.array(nn['matrix']).reshape(4, 4).T
        else:
            x, y, z, s = nn.get('rotation', (0, 0, 0, 1)); Rm = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * s), 2 * (x * z + y * s)], [2 * (x * y + z * s), 1 - 2 * (x * x + z * z), 2 * (y * z - x * s)], [2 * (x * z - y * s), 2 * (y * z + x * s), 1 - 2 * (x * x + y * y)]]); L[:3, :3] = Rm * np.array(nn.get('scale', (1, 1, 1))); L[:3, 3] = nn.get('translation', (0, 0, 0))
        M = M @ L
        if 'mesh' in nn and 'uzak' not in nn.get('name', '') and 'lod' not in nn.get('name', '').lower():
            for p in j['meshes'][nn['mesh']]['primitives']:
                m = j['materials'][p['material']]['name'].lower() if 'material' in p else ''
                if any(a in m for a in ('yaprak', 'leaf', 'leaves', 'foliage', 'needle_l')): continue
                P = acc(p['attributes']['POSITION']).astype(float); P = P @ M[:3, :3].T + M[:3, 3]; I = acc(p['indices']).reshape(-1, 3).astype(int); V.append(P[I])
        for k in nn.get('children', []): gez(k, M)
    for i in j['scenes'][j.get('scene', 0)]['nodes']: gez(i, np.eye(4))
    return np.vstack(V)


def ust(T, rs=.5, R=16.):   # ucgenlerden ustten bakis yukseklik alani
    n = int(2 * R / rs); A = np.full((n, n), -99.)
    for t in T:
        if np.ptp(t[:, 0]) > 14 and np.ptp(t[:, 2]) > 14: pass
        k = max(2, int(max(np.ptp(t[:, 0]), np.ptp(t[:, 2])) / rs * 1.5) + 2); u, v_ = np.meshgrid(np.linspace(0, 1, k), np.linspace(0, 1, k)); s = u + v_ <= 1.0001; p = t[0] + u[s][:, None] * (t[1] - t[0]) + v_[s][:, None] * (t[2] - t[0]); i, l = ((p[:, 0] + R) / rs).astype(int), ((p[:, 2] + R) / rs).astype(int); g_ = (i >= 0) & (i < n) & (l >= 0) & (l < n); np.maximum.at(A, (l[g_], i[g_]), p[g_, 1])
    return A


U = {}
for ad in ('iwa', 'kiri'):
    d = json.load(open(S + ad + '.json', encoding='utf8'))
    if not os.path.exists(HAM + ad + '.json'): shutil.copy2(S + ad + '.json', HAM + ad + '.json')
    dam = json.load(open(HAM + ad + '.json', encoding='utf8'))['dam']; KA = d['kaya']; yeni = []; fark = []
    for e in dam:
        if len(e) < 7: yeni.append(e); continue
        k = min(KA, key=lambda k: math.hypot(k[1] - e[1], k[2] - e[2])); nm = k[0]
        if nm not in U: U[nm] = ust(glb(KOK + f'godot/assets/world_bl/nature/{nm}.glb'))
        A = U[nm]; ya, s, sy = k[3], k[4], k[5]; en = None   # yerel: p = R(yaw)*(s x, sy y, s z)
        for m in np.linspace(1., 0., 11):   # disari tasiyorsa tepeye dogru cek
            dx, dz = (e[1] - k[1]) * m, (e[2] - k[2]) * m; lx = (math.cos(ya) * dx - math.sin(ya) * dz) / s; lz = (math.sin(ya) * dx + math.cos(ya) * dz) / s; i, l = int((lx + 16) / .5), int((lz + 16) / .5); P = A[max(0, l - 1):l + 2, max(0, i - 1):i + 2]
            if P.size and P.min() > .55 * A.max() and np.ptp(P) * sy < 9: en = (dx, dz, float(P.min()) * sy - 1.5); break
        if en is None: continue   # oturacak yer yok (sivri uc): agac dikilmez
        yeni.append([e[0], round(k[1] + en[0], 1), round(k[2] + en[1], 1), e[3], e[4], round(en[2] + .2, 1), 1]); fark.append(e[5] - en[2])
    d['dam'] = yeni; json.dump(d, open(S + ad + '.json', 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':')); print(ad, 'tepe agaci', len(fark), '/', sum(len(e) > 6 for e in dam), 'havada kalma ort %.0f en cok %.0f m' % (np.mean(fark), max(fark)))


# ---------------------------------------------------------------- ciplak halkalar: yerlesimin bittigi yer ile ulke kareleri arasi (kare icindeki ormanla AYNI gurultu: agac kumeleri sinirda kesilmez)
def lat(ix, iz, s): h = (ix.astype(np.int64) * 374761393 + iz.astype(np.int64) * 668265263 + s * 2246822519) & 0xffffffff; h = ((h ^ (h >> 13)) * 1274126177) & 0xffffffff; h ^= h >> 16; return (h & 16777215) / 16777215.
def vn(x, z, s): ix, iz = np.floor(x), np.floor(z); fx, fz = x - ix, z - iz; ux, uz_ = fx * fx * (3 - 2 * fx), fz * fz * (3 - 2 * fz); a = lat(ix, iz, s) * (1 - ux) + lat(ix + 1, iz, s) * ux; b = lat(ix, iz + 1, s) * (1 - ux) + lat(ix + 1, iz + 1, s) * ux; return a * (1 - uz_) + b * uz_
def fbm(x, z, o, s): return vn(x / o, z / o, s) * .55 + vn(x / o * 2.1 + 5, z / o * 2.1, s + 1) * .3 + vn(x / o * 4.3, z / o * 4.3 + 9, s + 2) * .15
from scipy.spatial import cKDTree
YO = [np.array(r['pts'], float) * [1, -1] for r in json.load(open(W + 'roads.json'))]; YN = np.vstack([np.c_[np.interp(t, np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))], P[:, 0]), np.interp(t, np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))], P[:, 1])] for P in YO for t in [np.arange(0, np.hypot(*np.diff(P, axis=0).T).sum(), 5.)] if len(P) > 1]); YT = cKDTree(YN)
PLANK = KOK + 'godot/' + [l for l in open(KOK + 'godot/scripts/world/kumo_bl.gd', encoding='utf8') if l.startswith('const PLAN')][0].split('res://')[1].split('"')[0]
TK = dict(kiri=(['mangrove_a', 'mangrove_b', 'willow_a', 'willow_b', 'flora_pine_jp_a'], ['reed_bed_strip', 'flora_shrub_a'], 1250, 790, .45, 18.), ame=(['dead_tree_ame_a', 'dead_tree_ame_b', 'dead_tree_ame_c', 'willow_b'], ['reed_bed_strip', 'flora_shrub_c'], 905, 655, .47, 17.),
          uzushio=(['pine_coast_wind_a', 'flora_broadleaf_b', 'flora_mese_A'], ['flora_shrub_c', 'flora_shrub_a'], 905, 345, .47, 17.), kumo=(['flora_pine_jp_a', 'flora_pine_jp_b', 'pine_coast_wind_a'], ['flora_granit_A', 'flora_granit_B', 'flora_shrub_c'], 1250, 760, .48, 18.))
for ad, (AG_, KE, R_, ic, es, ara) in TK.items():
    f = PLANK if ad == 'kumo' else S + ad + '.json'; hk = HAM + ad + '_halka.json'; v = next(v for v in w['villages'] if v['id'] == ad); vx, vz = v['x'], -v['y']; g = np.random.default_rng(sum(map(ord, ad))); d = json.load(open(f, encoding='utf8')); A = [e for e in d['agac'] if not (isinstance(e[-1], str) and e[-1] == 'h')]
    EN = [(b['x'], b['z'], 34.) for b in d['b']] if ad == 'kumo' else [(e[1], e[2], 20.) for e in d['yapi']] + [(k[1], k[2], 13. * k[4] + 3) for k in d['kaya']] + [(k[0], k[1], k[2] + 4) for k in d['koru']]; EX = cKDTree(np.array([e[:2] for e in EN])); er = np.array([e[2] for e in EN]); n = int(2 * R_ / ara)
    i, j = np.meshgrid(np.arange(n), np.arange(n)); x = ((i + g.random(i.shape)) * ara - R_).ravel(); z = ((j + g.random(i.shape)) * ara - R_).ravel(); D_ = np.hypot(x, z); o = fbm(x + vx, z + vz, 240, 71) * .75 + fbm(x + vx, z + vz, 60, 74) * .25; u = g.random(len(x)); orman = o > es - .05 + .1 * ss(ic + 120, ic, D_)
    dd, ii = EX.query(np.c_[x, z], k=min(8, len(EN))); y = (D_ > ic) & ((dd - er[ii]).min(1) > 0) & (YT.query(np.c_[x + vx, z + vz])[0] > 11) & (bil(H, x + vx, z + vz) > 2.5) & (orman | (u < .09)); yeni = []
    for a, b, q_, k in zip(x[y], z[y], o[y], orman[y]): L = KE if (not k and g.random() < .6) or (k and q_ < es and g.random() < .5) else AG_; yeni.append([L[int(g.random() * len(L))], round(float(a), 1), round(float(b), 1), round(float(g.random() * 6.28), 2), round(float(.8 + g.random() * .55), 2)] + (['h']))
    d['agac'] = A + yeni; json.dump(d, open(f, 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':')); print(ad, 'halka bitkisi', len(yeni), 'eski', len(A))
