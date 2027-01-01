"""Köy planındaki ağaçların dalları binaya girmesin: önce çevir, yetmezse küçült / kaydır (en çok 3 m), olmazsa kaldır.
sehir_*.py çıktısından SONRA koşulur: python plan/agac_mesafe.py konoha iwa kiri suna   ('--bak' yalnız sayar)"""
import json, struct, glob, os, re, sys, math, numpy as np
K = 'D:/Naruto 3D Game/godot/'; S = K + 'data/world/sehir/'; G = K + 'scripts/world/'; BAK = '--bak' in sys.argv
# 'uzak' klasörü düz kartlardan oluşan uzak görünüş: dal ölçüsü ondan alınmaz
YOL = {os.path.basename(p)[:-4]: p for d in sorted(os.listdir(K + 'assets/world_bl')) if d not in ('uzak', 'lod') for p in glob.glob(K + f'assets/world_bl/{d}/*.glb')}


def glb(ad):   # [(düğüm adı, köşeler)]
    b = open(YOL[ad], 'rb').read(); m = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + m]); bi = b[28 + m:]; o = []
    for n in j['nodes']:
        if 'mesh' not in n: continue
        x, y, z, w = n.get('rotation', [0, 0, 0, 1]); DN = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
        for pr in j['meshes'][n['mesh']]['primitives']:
            q = j['accessors'][pr['attributes']['POSITION']]; v = j['bufferViews'][q['bufferView']]
            o.append((n['name'], np.array(np.ndarray((q['count'], 3), '<f4', bi, v.get('byteOffset', 0) + q.get('byteOffset', 0), (v.get('byteStride', 12), 4))) * n.get('scale', [1, 1, 1]) @ DN.T + n.get('translation', [0, 0, 0])))
    return o


TAC = {}
def tac(ad):   # dal ve yaprak noktaları (1.2 m ızgarada tekil)
    if ad not in TAC:
        A = [v for n, v in glb(ad) if '-col' not in n] if ad in YOL else []; A = np.vstack(A) if A else np.zeros((1, 3));   # kaya: yalnız yeri bakılır
        A = A[A[:, 1] > .8]; TAC[ad] = np.unique(np.round(A[::3] / 1.2).astype(np.int16), axis=0) * 1.2 if len(A) else np.zeros((1, 3))
    return TAC[ad]


def olculer(k):
    fp, yk = {}, {}
    for f in ({'konoha': ['k2_olcu.gd'], 'suna': ['s2_olcu.gd']}.get(k, [])):
        s = open(G + f, encoding='utf8').read()
        for ad, d in (('FP', fp), ('YUK', yk)):
            for m in re.finditer(r'const %s := (\{.*?\})\s*\n' % ad, s, re.S): d.update(json.loads(m.group(1)))
    if os.path.exists(S + k + '_olcu.json'): j = json.load(open(S + k + '_olcu.json', encoding='utf8')); fp.update(j['FP']); yk.update(j['YUK'])
    return fp, yk


for k in [a for a in sys.argv[1:] if a[0] != '-']:
    DOS = K + 'data/world/kumo_plan.json' if k == 'kumo' else S + k + '.json'; d = json.load(open(DOS, encoding='utf8')); fp, yk = olculer(k); H = {}; YP = d.get('yapi')
    if k == 'kumo':   # iğne tepeli köyün kendi planı: bina modeli ortasından konur, ölçeği var (kumo_bl.gd)
        YP = []
        for i, b in enumerate(b for b in d['b'] if b.get('m') in fp):
            f = fp[b['m']]; m = float(b['ms']); w, t = (f[1] - f[0]) / 2 * m, (f[2] + f[3]) / 2 * m; n = 'kumo#%d' % i; fp[n] = [-w, w, t, t]; yk[n] = yk.get(b['m'], 12.) * m; YP.append([n, b['x'], b['z'], math.radians(b['r'] + 180.)])
        print('kumo bina', len(YP), '/', len(d['b']))
    for y in YP:
        f = fp.get(y[0])
        if f is None:   # dükkanlar: ölçü modelin kendisinden
            if y[0] not in YOL: continue
            A = np.vstack([v for _, v in glb(y[0])]); f = fp[y[0]] = [A[:, 0].min(), A[:, 0].max(), -A[:, 2].min(), A[:, 2].max()]; yk[y[0]] = A[:, 1].max()
        on = f[3] if len(f) > 3 else 0.; H.setdefault((int(y[1] // 32), int(y[2] // 32)), []).append((y[1], y[2], math.cos(y[3]), math.sin(y[3]), f[0] - .35, f[1] + .35, -f[2] - .35, on + .35, yk.get(y[0], 8.)))

    def yakin(ad, x, z, o):   # tacın yetiştiği binalar
        r = float(np.hypot(tac(ad)[:, 0], tac(ad)[:, 2]).max()) * o + 3.5; L = []
        for i in range(-1, 2):
            for j in range(-1, 2):
                for b in H.get((int(x // 32) + i, int(z // 32) + j), ()):
                    u, v = (x - b[0]) * b[2] - (z - b[1]) * b[3], (x - b[0]) * b[3] + (z - b[1]) * b[2]
                    if math.hypot(max(b[4] - u, 0, u - b[5]), max(b[6] - v, 0, v - b[7])) < r: L.append(b)
        return np.array(L)

    def giren(ad, x, z, A, o, B):   # her yön için binaların içine düşen dal noktası oranı; gövde binadaysa 1
        P = tac(ad) * o; A = np.asarray(A, float)[:, None]; c, s_ = np.cos(A), np.sin(A); X = (x + P[:, 0] * c + P[:, 2] * s_)[..., None]; Z = (z - P[:, 0] * s_ + P[:, 2] * c)[..., None]
        ic = lambda X, Z, p: (lambda u, v: (u > B[:, 4] - p) & (u < B[:, 5] + p) & (v > B[:, 6] - p) & (v < B[:, 7] + p))((X - B[:, 0]) * B[:, 2] - (Z - B[:, 1]) * B[:, 3], (X - B[:, 0]) * B[:, 3] + (Z - B[:, 1]) * B[:, 2])
        if ic(x, z, .5).any(): return np.ones(len(A))
        return (ic(X, Z, 0.) & (P[:, 1][None, :, None] < B[:, 8])).any(-1).mean(-1)

    SINIR, KABUL = .015, .05; yeni = []; say = dict(iyi=0, cevrildi=0, kuculdu=0, kaydi=0, kalkti=0); once = 0
    for t in d['agac']:
        ad, x, z, a, o = t[:5]; B = yakin(ad, x, z, o)
        if not len(B) or giren(ad, x, z, [a], o, B)[0] <= SINIR: say['iyi'] += 1; yeni.append(t); continue
        once += 1; bul = None; iyi = (KABUL + 1e-9, None)   # tam temizi bulunamazsa %5'e kadar değen en iyi hal
        for tur, L in (('cevrildi', [(0, 0, 1.)]), ('kuculdu', [(0, 0, .85), (0, 0, .7)]), ('kaydi', [(r * math.cos(q), r * math.sin(q), m) for m in (1., .8, .65) for r in (1.5, 3.) for q in np.arange(8) * math.pi / 4])):
            en = None
            for dx, dz, m in L:
                A = a + np.arange(12) * math.pi / 6; q = giren(ad, x + dx, z + dz, A, o * m, B); i = int(q.argmin())
                if q[i] < iyi[0]: iyi = (q[i], [ad, round(x + dx, 1), round(z + dz, 1), round(float(A[i]) % (2 * math.pi), 2), round(o * m, 2)] + t[5:], tur)
                if q[i] <= SINIR: en = (q[i], dx, dz, float(A[i]), o * m); break
            if en: bul = [ad, round(x + en[1], 1), round(z + en[2], 1), round(en[3] % (2 * math.pi), 2), round(en[4], 2)] + t[5:]; say[tur] += 1; break
        if not bul and iyi[1]: bul = iyi[1]; say[iyi[2]] += 1
        if bul: yeni.append(bul)
        else: say['kalkti'] += 1
    print(k, 'agac', len(d['agac']), 'dali binaya giren', once, say)
    if not BAK: d['agac'] = yeni; json.dump(d, open(DOS, 'w', encoding='utf8'), separators=(',', ':'), ensure_ascii=False)
