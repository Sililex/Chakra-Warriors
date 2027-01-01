"""Cetvel gibi duz giden ulke yollarina dogal kivrim (roads.json, kind 'road'). Hep _tmp/yedek_dunya/roads_duz.json'dan baslar (ust uste binmez).
Dokunulmayan: koy yamasi + 260 m, kopruler, elle yapilan parseller, buyuk nehir yani, yol uclari. Sonra: dogal.py -> parsel.py"""
import json, re, glob, numpy as np, scipy.ndimage as nd
from scipy.spatial import cKDTree
W = 'godot/data/world/'; w = json.load(open(W + 'world.json', encoding='utf8')); q = w['world']; V = {v['id']: v for v in w['villages']}
H = np.fromfile('_tmp/yol_ham/yol_height.bin', '<f4').reshape(q['h'], q['w']); h = lambda x, z: nd.map_coordinates(H, [(np.asarray(z) + q['y1']) / q['res'], (np.asarray(x) - q['x0']) / q['res']], order=1, mode='nearest')
ns = dict(V=V); exec(re.search(r'^KV *=.*$', open('plan/parsel.py', encoding='utf8').read(), re.M).group(0), ns); KV = ns['KV']
EL = [tuple(float(t) for t in re.search(r'\bR = \((-?\d[-\d., ]+)\)', open(p, encoding='utf8').read()).group(1).split(',')) for p in sorted(glob.glob('plan/parseller/p0*.py'))]; print('el', EL)
KP = cKDTree(np.vstack([np.array(k, float)[:, :2] for k in json.load(open(W + 'kopruler.json'))])); NJ = json.load(open(W + 'nehirler.json')); NJ = [n.get('pts', n) if isinstance(n, dict) else n for n in NJ]; NT = cKDTree(np.vstack([np.array([p[:2] for p in n], float) for n in NJ]))
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); O = json.load(open('_tmp/yedek_dunya/roads_duz.json')); R = np.random.default_rng(7)


def gurultu(s, boy):   # yol boyunca yumusak rastgele egri (-1..1)
    k = np.arange(int(s[-1] / boy) + 4); v = R.uniform(-1, 1, len(k)); v = v - np.convolve(v, np.ones(3) / 3, 'same') * .5; return nd.map_coordinates(v, [s / boy + 1], order=3, mode='nearest')


def duzluk(P, n=15):   # +-300 m kiristen en buyuk sapma
    o = np.zeros(len(P))
    for i in range(len(P)):
        a, b = P[max(0, i - n)], P[min(len(P) - 1, i + n)]; u = (b - a) / max(np.hypot(*(b - a)), 1.); k = P[max(0, i - n):i + n + 1] - a; o[i] = abs(k[:, 0] * u[1] - k[:, 1] * u[0]).max()
    return o


on = son = tp = 0
for r in O:
    if r['kind'] != 'road': continue
    P = np.array(r['pts'], float) * [1, -1]; d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; s = np.arange(0, d[-1], 20.); P = np.c_[np.interp(s, d, P[:, 0]), np.interp(s, d, P[:, 1])]
    T = np.gradient(nd.gaussian_filter1d(P, 3, axis=0, mode='nearest'), axis=0); T /= np.hypot(*T.T)[:, None]; N = np.c_[-T[:, 1], T[:, 0]]; D = duzluk(P)
    kd = np.min([np.maximum(abs(P[:, 0] - a), abs(P[:, 1] - b)) - c for a, b, c in KV], axis=0); g = ss(260, 560, kd) * ss(90, 260, KP.query(P)[0]) * ss(70, 190, NT.query(P)[0]) * ss(0, 320, s) * ss(0, 320, s[-1] - s) * (1 - ss(14, 48, D))
    for x0, z0, x1, z1 in EL: g = g * ss(60, 320, np.hypot(np.maximum(np.maximum(x0 - P[:, 0], P[:, 0] - x1), 0), np.maximum(np.maximum(z0 - P[:, 1], P[:, 1] - z1), 0)))
    g = nd.gaussian_filter1d(np.minimum(g, nd.minimum_filter1d(g, 7)), 4, mode='nearest'); of = g * (46 * gurultu(s, 460.) + 17 * gurultu(s, 190.)); Q = P + N * of[:, None]
    kotu = (h(Q[:, 0], Q[:, 1]) < 3.) & (h(P[:, 0], P[:, 1]) >= 3.) | (abs(h(Q[:, 0], Q[:, 1]) - h(P[:, 0], P[:, 1])) > 30); k = nd.gaussian_filter1d(1. - nd.binary_dilation(kotu, iterations=14), 5, mode='nearest') * ~nd.binary_dilation(kotu, iterations=2); Q = P + N * (of * k)[:, None]
    ic = kd > 560; on += ((D < 8) & ic).sum(); son += ((duzluk(Q) < 8) & ic).sum(); tp += ic.sum(); r['pts'] = [[round(float(a), 1), round(float(-b), 1)] for a, b in Q]
json.dump(O, open(W + 'roads.json', 'w'), separators=(',', ':')); print(f'KIVIR_OK duz pay %{100 * on / tp:.0f} -> %{100 * son / tp:.0f}')
