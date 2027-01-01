"""KOY TABANI YENI DUNYAYA (2026-12-23, kullanici: "sehirden dis dunyaya gecis cok keskin"). Kok: plan/arazi.py koyun kabartmasini
_tmp/sehir/taban_<koy>.bin (19 Aralik'taki ESKI dunya) ustune kuruyor, dunya sonradan yenilendi: yamanin kenarinda 50-113 m'lik kare duvar.
Burada koyun kendi kabartmasi (O - eski taban) aynen kalir, altindaki taban yeni dunyanin GERCEK (4 m'lik kare) zeminine cevrilir.
python plan/koy_taban.py   (harita uretiminden SONRA; ham kopyadan baslar, ust uste islemez)"""
import json, os, shutil, zlib, sys, numpy as np, scipy.ndimage as nd
KOK = 'D:/Naruto 3D Game/'; W = KOK + 'godot/data/world/'; S = W + 'sehir/'; HAM = KOK + '_tmp/sehir/arazi_ham3/'; os.makedirs(HAM, exist_ok=True)
w = json.load(open(W + 'world.json', encoding='utf8')); q = w['world']; H = np.fromfile(W + 'height.bin', '<f4').reshape(q['h'], q['w']).astype(float)
P = json.load(open(W + 'parsel/parsel.json', encoding='utf8')); KR = {tuple(k['k']): k for k in P['kare']}; X0, Z0, B, RES, N = P['x0'], P['z0'], P['boyut'], P['res'], P['n']; ON = {}
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))


def kare(k):   # karenin 281 x 281 yuksekligi (parsel.py paket() tersi)
    if k not in ON:
        j = KR.get(k)
        if j is None: ON[k] = None
        else:
            with open(W + 'parsel/kare_%02d.bin' % j['f'], 'rb') as f: f.seek(j['o']); h = zlib.decompress(f.read(j['l']))
            n = N * N; zz = (np.frombuffer(h, 'u1', n, 0).astype(np.int64) | (np.frombuffer(h, 'u1', n, n).astype(np.int64) << 8)).reshape(N, N); d = np.where(zz & 1, -(zz + 1) // 2, zz // 2)
            c0 = np.cumsum(d[:, 0]) % 65536; d[:, 0] = c0; ON[k] = (np.cumsum(d, 1) % 65536) / 50. - 100
    return ON[k]


def dunya(x, z):   # oyundaki yukseklik: once 4 m'lik kare, yoksa kaba harita
    y = nd.map_coordinates(H, [(z + q['y1']) / q['res'] - .5, (x - q['x0']) / q['res'] - .5], order=1, mode='nearest'); i, j = np.floor((x - X0) / B).astype(int), np.floor((z - Z0) / B).astype(int)
    for a in np.unique(i):
        for b in np.unique(j):
            A = kare((int(a), int(b))); m = (i == a) & (j == b)
            if A is not None and m.any(): y[m] = nd.map_coordinates(A, [(z[m] - Z0 - b * B) / RES, (x[m] - X0 - a * B) / RES], order=1, mode='nearest')
    return y


if __name__ == '__main__':
    for v in w['villages']:
        ad = v['id']; f = ad + '_arazi.bin'; t = KOK + f'_tmp/sehir/taban_{ad}.bin'
        if not os.path.exists(S + f): continue
        if not os.path.exists(HAM + f): shutil.copy2(S + f, HAM + f)
        O = np.fromfile(HAM + f, '<f4').reshape(900, 900).astype(float); g = (np.arange(900) + .5) * 2 - 900; X, Z = np.meshgrid(g, g); D = np.hypot(X, Z); T = np.fromfile(t, '<f4').reshape(500, 500) if os.path.exists(t) else np.full((500, 500), float(v['base'])); c = float(T[250, 250])   # Iwa'nin tabani duz (45 m)
        ES = nd.map_coordinates(T, [(Z + 1000) / 4 - .5, (X + 1000) / 4 - .5], order=1, mode='nearest'); YE = dunya(X + v['x'], Z - v['y'])
        deniz = nd.gaussian_filter(nd.binary_dilation((O < c - 8) & (ES > c - 3), iterations=20).astype(float), 12)   # koyun kendi denizi (kabartma degil: taban silinmisti)
        d = json.load(open(S + ad + '.json', encoding='utf8')); uz = min(max([float(np.hypot(y[1], y[2])) for y in d['yapi']] + [300.]) + 40, 790. if ad == 'iwa' else 640.)
        R_ = np.random.default_rng(sum(map(ord, ad))); gn = lambda o: (lambda a: np.clip((a - a.mean()) / a.std(), -1.7, 1.7))(nd.gaussian_filter(R_.standard_normal((900, 900)), o)); Dn = D * (1 + ss(480 if uz < 700 else uz - 40, 700 if uz < 700 else uz + 60, D) * (.075 * gn(70) + .028 * gn(22) + .01 * gn(8)))   # koyun kabartmasi pergelle cizilmis daire gibi bitmez
        TY = c + (YE - c) * ss(uz, 840, D); kb = 1 - ss(uz + 20, 850, Dn); y = TY + (O - ES) * np.where(O > ES, kb, 1 - ss(max(uz + 20, 740), 860, Dn)); y = y * (1 - deniz) + O * deniz; k = np.maximum(ss(770, 860, Dn), ss(845, 890, D)); y = y * (1 - k) + YE * k; y = np.where(np.maximum(abs(X), abs(Z)) > 880, YE, y)
        y.astype('<f4').tofile(S + f); j = json.load(open(S + ad + '_arazi.json')); j['fade'] = 24.; json.dump(j, open(S + ad + '_arazi.json', 'w'))
        e = np.maximum(abs(X), abs(Z)) > 890; gz, gx = np.gradient(y, 2.); eg = np.hypot(gx, gz); og, ox = np.gradient(O, 2.); print(ad, 'yerlesim %.0f' % uz, 'kenar farki once %.0f sonra %.1f' % (abs(O - YE)[e].max(), abs(y - YE)[e].max()), 'ic degisim (R<%d) %.2f' % (uz, abs(y - O)[D < uz - 5].max()), 'halkada en dik once %.2f sonra %.2f' % (np.percentile(np.hypot(og, ox)[D > uz], 99.5), np.percentile(eg[D > uz], 99.5)))
    import talim_alani; [(talim_alani.calis(k), talim_alani.arena(k)) for k in talim_alani.KOY]   # talim sahasinin alti duz, ustu acik
