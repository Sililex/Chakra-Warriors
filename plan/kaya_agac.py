"""Kaya kulelerinin üstündeki ağaçlar gerçek kaya yüzeyindeki düzlüğe oturur (2026-12-24, Discord "tree floating in iwa": yükseklik kaya boyunun %88-95'i
sayılıyordu, model boyu üstündeki çamları da içerdiği için ağaçlar tepenin üstünde / yanında boşlukta duruyordu).
sehir_iwa.py ve sehir_kiri.py'nin sonunda çalışır; tek başına: python plan/kaya_agac.py iwa kiri   (KURU=1: yalnız ölç)
dam kaydı: [ağaç, x, z, yön, ölçek, kaya dibinden yükseklik, 1, kaya x, kaya z] -> koy_plan_bl.gd _agaclar"""
import json, struct, sys, os, math, numpy as np
KOK = 'D:/Naruto 3D Game/'; ADIM = .25; _M = {}


def yuzey(ad):
    """modelin kaya parçalarından üstten bakış yükseklik haritası + ağaç dikilebilir noktalar (yerel x, z, y)"""
    if ad in _M: return _M[ad]
    b = open(KOK + 'godot/assets/world_bl/nature/%s.glb' % ad, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); B = b[28 + n:]
    def acc(i, c):
        a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; return np.frombuffer(B, {5123: '<u2', 5125: '<u4', 5126: '<f4'}[a['componentType']], a['count'] * c, v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, c)
    U = []
    for nd in j['nodes']:
        if 'mesh' not in nd or 'lod' in nd['name'] or 'pine' in nd['name']: continue
        for pr in j['meshes'][nd['mesh']]['primitives']:
            if 'rock' in j['materials'][pr['material']]['name']: U.append(acc(pr['attributes']['POSITION'], 3)[acc(pr['indices'], 1)[:, 0].astype(int)].reshape(-1, 3, 3))
    T = np.concatenate(U).astype(float); G = np.arange(-15, 15.01, ADIM); H = np.full((len(G), len(G)), -99.)
    for p, q, r in T:
        d = (q[2] - r[2]) * (p[0] - r[0]) + (r[0] - q[0]) * (p[2] - r[2])
        if abs(d) < 1e-6: continue
        lo = np.minimum(np.minimum(p, q), r); hi = np.maximum(np.maximum(p, q), r); ix = np.where((G >= lo[0]) & (G <= hi[0]))[0]; iz = np.where((G >= lo[2]) & (G <= hi[2]))[0]
        if not len(ix) or not len(iz): continue
        X, Z = np.meshgrid(G[ix], G[iz]); a = ((q[2] - r[2]) * (X - r[0]) + (r[0] - q[0]) * (Z - r[2])) / d; c = ((r[2] - p[2]) * (X - r[0]) + (p[0] - r[0]) * (Z - r[2])) / d
        y = np.where((a >= -1e-6) & (c >= -1e-6) & (a + c <= 1 + 1e-6), a * p[1] + c * q[1] + (1 - a - c) * r[1], -99.); s = np.ix_(iz, ix); H[s] = np.maximum(H[s], y)
    _M[ad] = (G, H, T[..., 1].max()); return _M[ad]


def yer(ad, x, z):
    G, H, t = yuzey(ad); i, k = int(round((x - G[0]) / ADIM)), int(round((z - G[0]) / ADIM)); return H[k, i] if 0 <= i < len(G) and 0 <= k < len(G) else -99.


def noktalar(ad, s, sy, kok=.55):
    """kök çevresi (kok m) dolu ve düz, kaya boyunun üst %60'ında olan noktalar"""
    G, H, t = yuzey(ad); n = max(1, int(round(kok / s / ADIM))); A = H[n:-n, n:-n]; mn = A.copy(); mx = A.copy()
    for a in range(-n, n + 1):
        for b in range(-n, n + 1): q = H[n + a:H.shape[0] - n + a, n + b:H.shape[1] - n + b]; mn = np.minimum(mn, q); mx = np.maximum(mx, q)
    for esik in (.7, 1.2, 2.2, 4.):   # izin verilen kot farkı (m, oyundaki boyda)
        k, i = np.where((mn > t * .4) & ((mx - mn) * sy < esik))
        if len(k) >= 12: break
    return G[i + n], G[k + n], mn[k, i], t


def duzelt(ad, plan):
    KY = [e for e in plan['kaya'] if 'karst' in e[0]]; KX = np.array([[e[1], e[2]] for e in KY]); R = np.random.default_rng(77); once, sonra, at, DAM = [], [], 0, []; dolu = {}
    for e in plan['dam']:
        if len(e) < 7: DAM.append(e); continue
        d = np.hypot(KX[:, 0] - e[1], KX[:, 1] - e[2]); i = int(d.argmin()) if len(e) < 9 else int(np.hypot(KX[:, 0] - e[7], KX[:, 1] - e[8]).argmin()); r = KY[i]; s, sy = r[4], r[5] if len(r) > 5 else r[4]; c, q = math.cos(r[3]), math.sin(r[3])
        dx, dz = e[1] - r[1], e[2] - r[2]; h = yer(r[0], (dx * c - dz * q) / s, (dx * q + dz * c) / s) * sy - 1.5; once.append(e[5] - .4 - h if h > -50 else 99.)
        X, Z, Y, t = noktalar(r[0], s, sy); D = dolu.setdefault(i, [])
        w = (Y / t) ** 3 * np.array([1. if all(math.hypot(a - u, b - v) * s > 5.5 for u, v in D) else 1e-6 for a, b in zip(X, Z)])
        if not len(X) or w.max() < 1e-4 and D: at += 1; continue   # üstünde yer kalmadı: ağaç yok
        m = int(R.choice(len(X), p=w / w.sum())); D.append((X[m], Z[m])); y = Y[m] * sy - 1.5; x, z = r[1] + (X[m] * c + Z[m] * q) * s, r[2] + (-X[m] * q + Z[m] * c) * s
        DAM.append([e[0], round(float(x), 1), round(float(z), 1), e[3], e[4], round(float(y) + .15, 2), 1, r[1], r[2]]); sonra.append(-.25)
    o = np.array(once); print('%s: %d ağaç, eskiden 1 m\'den çok havada %d (%d\'i kayanın dışında), gömülü %d; şimdi %d ağaç yüzeyde, %d kaldırıldı' % (ad, len(o), (o > 1).sum(), (o == 99).sum(), (o < -3).sum(), len(sonra), at)); plan['dam'] = DAM; return plan


def calis(ad):
    f = KOK + 'godot/data/world/sehir/%s.json' % ad; ham = open(f, encoding='utf8').read(); p = duzelt(ad, json.loads(ham))
    if not os.environ.get('KURU'): open(f, 'w', encoding='utf8', newline='').write(json.dumps(p, ensure_ascii='\\u' in ham, separators=(',', ':') if '": ' not in ham[:3000] else None))


if __name__ == '__main__':
    for a in sys.argv[1:] or ['iwa', 'kiri']: calis(a)
