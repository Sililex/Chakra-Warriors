"""SEHIR DENETIMI (salt okur). python plan/sehir_yeni/denetim.py yu            -> yeni plan (_tmp/sehir_yeni/cikti)
                                python plan/sehir_yeni/denetim.py --oyun yu tani -> oyundaki bugunku plan (godot/data/world/sehir)
Her madde: sayi + en kotu ornekler. 0 = temiz."""
import sys, os, json, math, collections; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, scipy.ndimage as nd
from dunya_taban import taban, KOK, W
from matplotlib.path import Path
KAT = {v['ad']: v for v in json.load(open(KOK + '_tmp/sehir_yeni/katalog.json')).values() if v['dizin'] not in ('uzak', 'lod')}
YENI = KOK + '_tmp/sehir_yeni/yeni_model.json'
if os.path.exists(YENI): KAT.update(json.load(open(YENI)))
BITKI = lambda n: n.startswith(('gc_', 'flora_', 'tree_', 'momiji', 'willow', 'pine_', 'birch', 'bush', 'grass', 'flowers', 'bamboo', 'palm', 'date_', 'dead_', 'mangrove', 'mushroom', 'reed'))


def kose(x, z, yaw, x0, x1, z0, z1): c, s = math.cos(yaw), math.sin(yaw); return [(x + a * c + b * s, z - a * s + b * c) for a, b in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))]


def sat(A, B):
    m = 1e9
    for P in (A, B):
        for i in range(4):
            ex, ez = P[(i + 1) % 4][0] - P[i][0], P[(i + 1) % 4][1] - P[i][1]; l = math.hypot(ex, ez) or 1; nx, nz = -ez / l, ex / l; a = [q[0] * nx + q[1] * nz for q in A]; b = [q[0] * nx + q[1] * nz for q in B]; d = min(max(a), max(b)) - max(min(a), min(b))
            if d <= 0: return 0
            m = min(m, d)
    return m


def denetle(ad, yeni=True, yaz=True):
    B = KOK + '_tmp/sehir_yeni/cikti/' if yeni else W + 'sehir/'; J = json.load(open(B + ad + '.json', encoding='utf8')); o = json.load(open(B + ad + '_olcu.json')) if os.path.exists(B + ad + '_olcu.json') else dict(FP={}); FP = o.get('FP', {}); R = collections.OrderedDict()
    X, Z, DU, v = taban(ad); var = os.path.exists(B + ad + '_arazi.bin'); H = np.fromfile(B + ad + '_arazi.bin', '<f4').reshape(900, 900).astype(float) if var else DU
    t0 = J.get('taban'); t0 = float(H[449, 449]) if not isinstance(t0, (int, float)) else float(t0); n, rs = 900, 2.; f = lambda q: (np.asarray(q, float) + 900) / 2 - .5
    al = lambda A, x, z: nd.map_coordinates(A.astype(float), [f(np.atleast_1d(z)), f(np.atleast_1d(x))], order=1, mode='nearest'); h1 = lambda x, z: float(al(H, x, z)[0])
    def rap(k, L, not_=''): R[k] = (len(L), L[:5], not_)
    def iz(nm): return FP[nm] if nm in FP else ([KAT[nm]['kutu'][0], KAT[nm]['kutu'][1], -KAT[nm]['kutu'][4], KAT[nm]['kutu'][5]] if nm in KAT else None)
    BIN = [(q[0], q[1], q[2], q[3], 'bina') for q in J['yapi'] if iz(q[0])] + [(q[0], q[1], q[2], q[3], r) for r, q in J['oda'].items() if iz(q[0])]; kg = J.get('kage'); kg and iz(kg[0]) and BIN.append((*kg[:4], 'lider'))
    K = [(q[0], q[1], q[2], q[3], q[4]) for q in J.get('kaya', [])]; EK = J.get('ek', [])
    for e in K:
        if 'onsen' in e[0]: BIN.append((e[0], e[1], e[2], e[3], 'hamam'))
    KS = [kose(x, z, y, iz(nm)[0], iz(nm)[1], -iz(nm)[2], iz(nm)[3]) for nm, x, z, y, _ in BIN]
    # 1 havada / gomulu
    hav, gom = [], []
    for (nm, x, z, y, r), P in zip(BIN, KS):
        N = np.array([np.array(P[i]) * (1 - t) + np.array(P[(i + 1) % 4]) * t for i in range(4) for t in (0, .33, .66)]); h = al(H, *N.T) - h1(x, z)
        if h.min() < -.8: hav.append((nm, x, z, round(float(h.min()), 1)))
        if h.max() > .8: gom.append((nm, x, z, round(float(h.max()), 1)))
    rap('havada kalan bina (kenar > 0.8 m bosta)', hav); rap('gomulu bina (> 0.8 m)', gom)
    # 2 cakisma
    G = collections.defaultdict(list); C = []
    for i, b in enumerate(BIN): G[int(b[1] // 45), int(b[2] // 45)].append(i)
    for i, b in enumerate(BIN):
        for a in (-1, 0, 1):
            for c in (-1, 0, 1):
                for k in G.get((int(b[1] // 45) + a, int(b[2] // 45) + c), ()):
                    if k > i and (m := sat(KS[i], KS[k])) > .5: C.append((b[0], BIN[k][0], round(b[1]), round(b[2]), round(m, 1)))
    rap('ust uste binen bina (> 0.5 m)', C)
    # raster: bina, yol, su
    def dolgu(LP, pay=0.):
        M = np.zeros((n, n), bool)
        for q in LP:
            q = np.array(q); c = q.mean(0); q = c + (q - c) * (1 + pay / max(np.abs(q - c).max(), .1)); i0, i1, j0, j1 = [int(np.clip(w, 0, 899)) for w in (f(q[:, 1].min()), f(q[:, 1].max()) + 1, f(q[:, 0].min()), f(q[:, 0].max()) + 1)]; k = (slice(i0, i1 + 1), slice(j0, j1 + 1)); M[k] |= Path(q).contains_points(np.c_[X[k].ravel(), Z[k].ravel()]).reshape(X[k].shape)
        return M
    MB = dolgu(KS); MEK = dolgu([kose(e[1], e[3], e[4], *[KAT[e[0]]['kutu'][i] * .9 for i in (0, 1, 4, 5)]) for e in EK if e[0] in KAT and 'paddy' not in e[0] and 'slot' not in e[0] and 'selale' not in e[0]])
    YOL = np.full((n, n), -99.)
    def cizgi(P, hw, M, deg=None, hd=None):
        for i, (a, b) in enumerate(zip(P, P[1:])):
            a, b = np.array(a[:2], float), np.array(b[:2], float); p = hw + 6; i0, i1, j0, j1 = [int(np.clip(w, 0, 900)) for w in (f(min(a[1], b[1]) - p), f(max(a[1], b[1]) + p) + 2, f(min(a[0], b[0]) - p), f(max(a[0], b[0]) + p) + 2)]
            if i1 <= i0 or j1 <= j0: continue
            k = (slice(i0, i1), slice(j0, j1)); ab = b - a; t = np.clip(((X[k] - a[0]) * ab[0] + (Z[k] - a[1]) * ab[1]) / max(ab @ ab, 1e-6), 0, 1); d = hw - np.hypot(X[k] - a[0] - ab[0] * t, Z[k] - a[1] - ab[1] * t); y = d > M[k]; M[k] = np.where(y, d, M[k])
            if deg is not None: hd[k] = np.where(y, deg[i] + (deg[i + 1] - deg[i]) * t, hd[k])
    for P, hw, *_ in J['yol']: cizgi(P, hw, YOL)
    SK = np.full((n, n), -999.); SM = np.zeros((n, n), bool)   # gorunen su: su yuzu zeminden yuksek olan yer
    for D in J.get('dere', []) + J.get('selale', []):
        M = np.full((n, n), -99.); hd = np.zeros((n, n)); cizgi(D, D[0][3], M, [q[2] for q in D], hd); g = (M > 0) & (hd + t0 > H + .04); SK = np.where(g, np.maximum(SK, hd + t0), SK); SM |= g
    for q in J.get('gol', []): g = (abs(X - q[0]) < q[3]) & (abs(Z - q[1]) < q[4]) & (q[2] + t0 > H + .04); SK = np.where(g, np.maximum(SK, q[2] + t0), SK); SM |= g
    if 'su' in J: g = H < t0 + J['su'] - .04; SM |= g & (np.hypot(X, Z) < J.get('su_r', 752)); SK = np.where(SM, np.maximum(SK, t0 + J['su']), SK)
    der = np.where(SM, SK - H, 0)
    # 3 sokak kapali
    rap('sokaga tasan bina (> 1 m)', [(b[0], round(b[1]), round(b[2])) for b, P in zip(BIN, KS) if al(YOL, *np.array([np.array(P[i]) * (1 - t) + np.array(P[(i + 1) % 4]) * t for i in range(4) for t in (0, .5)]).T).max() > 1.])
    esy = [e for e in J['esya'] if not BITKI(e[0])]; ort = [(e[0], round(e[1]), round(e[2])) for e in esy if al(YOL, e[1], e[2])[0] > 1.6 and not any(((e[1] - m[1]) / m[3]) ** 2 + ((e[2] - m[2]) / m[4]) ** 2 < 1.1 for m in J['meydan'])]; rap('sokagin ortasinda esya', ort)
    rap('oyunun atacagi esya (zemin > 0.35 m egri)', [(e[0], round(e[1]), round(e[2])) for e in esy if e[0] in KAT and np.abs(al(H, *np.array(kose(e[1], e[2], e[3], *[KAT[e[0]]['kutu'][i] for i in (0, 1, 4, 5)])).T) - h1(e[1], e[2])).max() > .36])
    # 4 su icinde nesne
    si = [(q[0], round(q[1]), round(q[2])) for q in BIN if al(der, q[1], q[2])[0] > .15] + [(e[0], round(e[1]), round(e[2])) for e in esy if al(der, e[1], e[2])[0] > .15]; rap('su icinde bina / esya', si)
    rap('su icinde agac', [(a[0], round(a[1]), round(a[2])) for a in J['agac'] if BITKI(a[0]) and not a[0].startswith(('gc_', 'mangrove', 'reed')) and al(der, a[1], a[2])[0] > .3])
    gz, gx = np.gradient(H, rs); eg = np.hypot(gx, gz); rap('dik yuzde agac (egim > 0.9)', [(a[0], round(a[1]), round(a[2])) for a in J['agac'] if not a[0].startswith(('gc_', 'flora_shrub')) and al(eg, a[1], a[2])[0] > .9])
    rap('arena / talim alaninda agac', [(k, a[0], round(a[1]), round(a[2])) for k, q in (J.get('yer') or {}).items() if k != 'lookout' for a in J['agac'] if math.hypot(a[1] - q[0], a[2] - q[1]) < dict(stadium=46, training=18)[k]])
    # 5 su fizigi
    yuk, tas_, kay, bit = [], [], [], []; GL = J.get('gol', []); gol_ic = lambda x, z, p=6: any(((x - g[0]) / (g[3] + p)) ** 2 + ((z - g[1]) / (g[4] + p)) ** 2 < 1.1 for g in GL)
    DL = J.get('dere', [])
    for di, D in enumerate(DL):
        D = np.array(D, float); y = np.diff(D[:, 2]); [yuk.append((di, round(D[i, 0]), round(D[i, 1]), round(float(y[i]), 2))) for i in np.nonzero(y > .05)[0]]
        T = np.gradient(D[:, :2], axis=0); T /= np.maximum(np.hypot(*T.T)[:, None], 1e-6); N = np.stack([-T[:, 1], T[:, 0]], 1)
        for s in (-1, 1):
            w = al(H, *(D[:, :2] + N * s * (D[:, 3:4] + 3.)).T) - (D[:, 2] + t0); [tas_.append((di, round(D[i, 0]), round(D[i, 1]), round(float(w[i]), 1))) for i in np.nonzero(w < -.25)[0] if not any(math.hypot(D[i, 0] - q[0], D[i, 1] - q[1]) < 10 for q in (J.get('notlar') or {}).get('selale', [])) and not gol_ic(*D[i, :2]) and np.hypot(*D[i, :2]) < 860]
        u0 = gol_ic(*D[0, :2]) or max(abs(D[0, 0]), abs(D[0, 1])) > 855; u1 = gol_ic(*D[-1, :2]) or max(abs(D[-1, 0]), abs(D[-1, 1])) > 855 or any(k != di and min(math.hypot(q[0] - D[-1, 0], q[1] - D[-1, 1]) for q in E) < 14 for k, E in enumerate(DL)); u0 or kay.append((di, round(D[0, 0]), round(D[0, 1]))); u1 or bit.append((di, round(D[-1, 0]), round(D[-1, 1])))
    rap('yukari akan su', yuk); rap('kiyisindan tasan su', tas_); rap('kaynagi olmayan dere', kay); rap('hicbir yere varmayan dere', bit)
    sel, bos = [], []; FL = (J.get('notlar') or {}).get('selale', []); kay = [k for k in kay if not any(math.hypot(k[1] - q[0], k[2] - q[1]) < 9 for q in FL)]; bit = [k for k in bit if not any(math.hypot(k[1] - q[0], k[2] - q[1]) < 9 for q in FL)]; R['kaynagi olmayan dere'] = (len(kay), kay[:5], ''); R['hicbir yere varmayan dere'] = (len(bit), bit[:5], '')
    for x, z, ust, alt_, tx, tz, nm in FL:   # modelli selale: ust kol, arka kaya, havuz, alt kol
        e = []; sy = [q for q in EK if q[0] == nm and math.hypot(q[1] - x, q[3] - z) < .2]
        if not any(math.hypot(D[-1][0] - x, D[-1][1] - z) < 4 and abs(D[-1][2] - ust) < .4 and len(D) > 4 for D in DL): e.append('ustunde dere yok')
        if not any(math.hypot(D[0][0] - x, D[0][1] - z) < 14 and abs(D[0][2] - alt_) < .4 and len(D) > 2 for D in DL): e.append('altinda akis yok')
        if not sy: e.append('model yok')
        else:
            w = 6 * sy[0][5] if nm.endswith('_m') else 3 * sy[0][5]
            if min(h1(x - tx * 3 + s * -tz * (w + 2), z - tz * 3 + s * tx * (w + 2)) for s in (-1, 1)) < ust + t0 - .6: e.append('arkasi / yani bos')
        if h1(x + tx * 4 * (sy[0][7] if sy else 1), z + tz * 4 * (sy[0][7] if sy else 1)) > alt_ + t0 - .4: e.append('havuz yok')
        sel.append((x, z, round(ust - alt_, 1))); e and bos.append((round(x), round(z), e))
    for di, D in enumerate(DL):
        D = np.array(D, float); c = np.r_[0, np.cumsum(np.hypot(*np.diff(D[:, :2], axis=0).T))]; i = 1
        while i < len(D):
            j = i
            while j < len(D) and (D[j - 1, 2] - D[j, 2]) / max(c[j] - c[j - 1], .1) > .45: j += 1
            if j > i and D[i - 1, 2] - D[j - 1, 2] > 2.2:
                e = []; up, dn = D[i - 1], D[min(j - 1, len(D) - 1)]; g = lambda q: any(((q[0] - w[0]) / w[3]) ** 2 + ((q[1] - w[1]) / w[4]) ** 2 < 2 for w in GL)
                if c[i - 1] < 25 and not g(D[max(0, i - 2)]): e.append('ustunde dere yok')
                yon = dn[:2] - up[:2]; yon /= max(np.hypot(*yon), .1); nn = np.array([-yon[1], yon[0]])
                if min(h1(*(up[:2] + nn * s * (up[3] + 4))) for s in (-1, 1)) < up[2] + t0 - 1.: e.append('arkasi / yani bos')
                if c[-1] - c[j - 1] < 12 and not g(D[-1]): e.append('altinda akis yok')
                if float(al(der, *dn[:2])[0]) < .2: e.append('altinda havuz yok')
                sel.append((round(up[0]), round(up[1]), round(up[2] - dn[2], 1))); e and bos.append((round(up[0]), round(up[1]), e))
            i = max(j, i) + 1
    for D in J.get('selale', []):
        a, b = D[0], D[-1]; e = []
        if not any(min(math.hypot(q[0] - a[0], q[1] - a[1]) for q in E) < 16 for E in DL) and not gol_ic(a[0], a[1]): e.append('ustunde dere yok')
        if h1(a[0], a[1]) < a[2] + t0 - 3: e.append('arkasi bos')
        if al(der, b[0], b[1])[0] < .2: e.append('altinda havuz yok')
        sel.append((round(a[0]), round(a[1]), round(a[2] - b[2], 1))); e and bos.append((round(a[0]), round(a[1]), e))
    rap('mantiksiz selale (toplam selale %d)' % len(sel), bos)
    # 6 yol egimi, kopru
    dik = []; ks = []
    KP = [(np.array(g[:2], float), np.array([g[3], g[4]], float)) for g in J.get('gecit', [])]
    def kopde(x, z, p=3.):
        for a, b in KP:
            ab = b - a; t = np.clip(((x - a[0]) * ab[0] + (z - a[1]) * ab[1]) / max(ab @ ab, .01), 0, 1)
            if math.hypot(x - a[0] - ab[0] * t, z - a[1] - ab[1] * t) < p + 3: return True
        return False
    for P, hw, t in J['yol']:
        P = np.array(P, float); c = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
        if c[-1] < 10: continue
        u = np.arange(0, c[-1], 2.); Q = np.c_[np.interp(u, c, P[:, 0]), np.interp(u, c, P[:, 1])]; ic = np.abs(Q).max(1) < 880; h = al(H, *Q.T); s = np.abs(h[4:] - h[:-4]) / 8 if len(h) > 5 else np.zeros(0)
        for i in np.nonzero(s > .17)[0]:
            if ic[i] and not kopde(*Q[i + 2], 6) and not any('slot' in e[0] and math.hypot(e[1] - Q[i + 2, 0], e[3] - Q[i + 2, 1]) < 20 for e in EK): dik.append((t, round(Q[i + 2, 0]), round(Q[i + 2, 1]), round(float(s[i]), 2)))
        w = al(der, *Q.T)
        for i in np.nonzero(w > .35)[0]:
            if not kopde(*Q[i]): ks.append((t, round(Q[i, 0]), round(Q[i, 1])))
    rap('fazla dik yol (8 m icinde egim > 0.17)', sorted(dik, key=lambda q: -q[-1])); rap('koprusuz su gecisi', ks)
    rap('altinda su / yarik olmayan kopru', [(round((a[0] + b[0]) / 2), round((a[1] + b[1]) / 2)) for a, b in KP if al(der, *((a + b) / 2))[0] < .15 and h1(*((a + b) / 2)) > min(h1(*a), h1(*b)) - 2])
    # 7 kenar
    if var: q = np.abs(H - DU); q = np.r_[q[1], q[-2], q[:, 1], q[:, -2]]; R['dunya ile kenar farki (en cok, m)'] = (round(float(q.max()), 2), [], '')
    dH = np.maximum(np.abs(np.diff(H, axis=0))[:, :-1], np.abs(np.diff(H, axis=1))[:-1]); R['2 m icinde > 12 m kot sicramasi (hucre)'] = (int((dH > 12).sum()), [], '')
    # 8 ulasim: guney/ilk kapinin yolundan yayilma
    YR = np.zeros((n, n), bool)
    for a, b in KP: M = np.full((n, n), -99.); cizgi([a, b], 3.5, M); YR |= M > 0
    g8 = (eg < .85) & ~MB & ~MEK & (der < 1.) | YR; g8 &= ~(MB & ~YR); et, _ = nd.label(g8, np.ones((3, 3))); uc = [np.array(P[-1]) if np.hypot(*P[-1]) > np.hypot(*P[0]) else np.array(P[0]) for P, hw, t in J['yol'] if t == 'street' and max(np.hypot(*P[0]), np.hypot(*P[-1])) > 400]
    lab = lambda x, z, r=3: {int(q) for q in np.unique(et[max(0, int(round(float(f(z)))) - r):int(round(float(f(z)))) + r + 1, max(0, int(round(float(f(x)))) - r):int(round(float(f(x)))) + r + 1])} - {0}
    def yolla(p): p = np.clip(p, -890, 890); return p
    if uc:
        ana = max((l for p in uc for l in lab(*yolla(p))), key=lambda l: (et == l).sum(), default=0); ula = [('kapi yolu', *map(round, p)) for p in uc if ana not in lab(*yolla(p))]
        for nm, x, z, y, r in BIN:
            d = iz(nm)[3] + 1.5; q = (x + math.sin(y) * d, z + math.cos(y) * d)
            if ana not in lab(*q, 1): ula.append((r if r != 'bina' else nm, round(q[0]), round(q[1])))
        for k, q in (J.get('yer') or {}).items(): ana in lab(*q, 4) or ula.append((k, *q))
        rap('kapidan ulasilamayan yer', ula, 'hucre %d' % (et == ana).sum())
    kp = []
    for (nm, x, z, y, r), P in zip(BIN, KS):
        d = iz(nm)[3]; q = [(x + math.sin(y) * (d + k), z + math.cos(y) * (d + k)) for k in (1., 2.2)]
        for (i2, b2), P2 in zip(enumerate(BIN), KS):
            if abs(b2[1] - x) < 45 and abs(b2[2] - z) < 45 and (b2[1], b2[2]) != (x, z) and any(Path(P2).contains_point(w) for w in q): kp.append((r if r != 'bina' else nm, round(x), round(z), b2[0])); break
    rap('kapisi kapali bina', kp)
    od = 'academy hospital home_player inn teahouse bbq ramen pharmacy weapon_shop tailor gamble scrolls library secret_hq contract_hall'.split(); rap('eksik islevli yer', [q for q in od if q not in J['oda']] + ([] if kg else ['lider']) + [k for k in ('stadium', 'training', 'lookout') if k not in (J.get('yer') or {})])
    # 9 carpisma, butce
    SAY = collections.Counter([q[0] for q in BIN if 'onsen' not in q[0]] + [e[0] for e in J['esya']] + [e[0] for e in K] + [e[0] for e in EK] + [a[0] for a in J['agac']] + ([J['gecit'][0][6]] * len(J['gecit']) if J.get('gecit') and len(J['gecit'][0]) > 6 and isinstance(J['gecit'][0][6], str) else []))
    rap('katalogda olmayan model', sorted(k for k in SAY if k not in KAT)); rap('carpismasi olmayan kati model', sorted((k, SAY[k]) for k in SAY if k in KAT and not KAT[k].get('col') and not BITKI(k)))
    tri = sum(KAT[k]['tri'] * c for k, c in SAY.items() if k in KAT); bt = sum(KAT[k]['tri'] * c for k, c in SAY.items() if k in KAT and BITKI(k)); yz = sum(KAT[k].get('yuz', 1) for k in SAY if k in KAT); T = {t[0]: t[1] * t[2] for k in SAY if k in KAT for t in KAT[k].get('dok', [])}
    R['butce'] = ('ucgen %.1f M (bitki %.1f M), model turu %d, yuzey turu %d, tekil doku %d ~%.0f MB (BC7+mip)' % (tri / 1e6, bt / 1e6, len(SAY), yz, len(T), sum(T.values()) * 1.33 / 1e6), [], ''); R['sayim'] = ('bina %d, esya %d, kaya %d, ek %d, bitki %d, yol %d, kopru %d' % (len(BIN), len(J['esya']), len(K), len(EK), len(J['agac']), len(J['yol']), len(KP)), [], '')
    if yaz:
        print('\n===== %s %s' % (ad, 'YENI PLAN' if yeni else 'OYUNDAKI')); [print('  %-46s %s %s %s' % (k, q[0], q[1] if q[1] else '', q[2])) for k, q in R.items()]
    return R, dict(H=H, der=der, YOL=YOL, MB=MB)


if __name__ == '__main__':
    A = sys.argv[1:]; oy = '--oyun' in A; T = {}
    for ad in [a for a in A if a[0] != '-']: T[ad] = {k: q[0] for k, q in denetle(ad, not oy)[0].items()}
    json.dump(T, open(KOK + '_tmp/sehir_yeni/denetim_%s.json' % ('oyun' if oy else 'yeni'), 'w'), ensure_ascii=False, indent=0)
