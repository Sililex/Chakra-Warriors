"""Pencere sayısı az Kage yapılarına duvar feneri (2026-12-24, kullanıcı: "Kage binalarına ışık ekle, camlara vs varsa camı").
Fener modelin kendi örgüsüne eklenir (tek malzeme, ek çizim yok): koyu metal çerçeve, dört yanı camlı gövde (atlasın cam karesi, UV2.y = 1 = hep yanar),
kırma çatı, duvara konsol. Yeri modelin yüzeyinden: dışarıdan içeri ışın, ilk duvarın önü. Yeniden çalışınca eski fenerler atılıp baştan konur.
  python plan/blender/kage_fener.py  -> sonra plan/isik_nokta.py, içe aktarma"""
import json, os, struct, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cam_isik import R, ac, NC, DT
# düz: (x listesi, y, büyüklük) önden -z yönüne ışın; halka: (y, açı listesi derece (0 = ön), büyüklük) dışarıdan eksene ışın
H = lambda n, a=0: [a + 360 * i / n for i in range(n)]
YER = {
 'kiri2/ki_mizukage': dict(duz=[((-10., 10.), 5.5, 1.9), ((-19., 19., -28., 28.), 7.5, 1.6), ((-10., 10.), 13., 1.6)], halka=[(28., [-60, -36, -12, 12, 36, 60, 90, 126, 162, 198, 234, 270], 1.7)]),
 'iwa2/iw_tsuchikage': dict(duz=[((-7., 7.), 6., 1.9)], halka=[(7., [-75, -50, -28, 28, 50, 75, 110, 145, 180, 215, 250], 1.8), (24., H(10, 18), 1.7), (46., H(8), 1.6)]),
 'ame2/am_lider': dict(duz=[((-5., 5.), 5., 1.6)], halka=[(11., H(6, 30), 1.5), (30., H(5, 20), 1.5), (52., H(5, 50), 1.5), (74., H(4, 10), 1.4)]),
 'nami2/nm_salon': dict(duz=[((-3.2, 3.2), 3.2, .9), ((-6.5, 6.5), 3.2, .8)], halka=[(3.2, [90, 180, 270], .8)]),
}
KOYU = (.16, .15, .15)


def isin(V, I, o, d):
    A, B, C = V[I[:, 0]], V[I[:, 1]], V[I[:, 2]]; e1, e2 = B - A, C - A; p = np.cross(d, e2); de = (e1 * p).sum(1); ok = np.abs(de) > 1e-9; iv = np.where(ok, 1 / np.where(ok, de, 1), 0)
    t = o - A; u = (t * p).sum(1) * iv; q = np.cross(t, e1); v = (q @ d) * iv; w = (e2 * q).sum(1) * iv; ok &= (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6) & (w > .01)
    if not ok.any(): return None
    k = np.flatnonzero(ok)[w[ok].argmin()]; n = np.cross(e1[k], e2[k]); n /= np.linalg.norm(n) + 1e-9
    return o + d * w[k], n * (-1 if n @ d > 0 else 1)


class Org:
    def __init__(s): s.P, s.N, s.T, s.K, s.C, s.I = [], [], [], [], [], []
    def yuz(s, q, uv, k, c, dis):
        q = np.array(q, float); n = np.cross(q[1] - q[0], q[2] - q[0]); n /= np.linalg.norm(n)
        if n @ (q.mean(0) - dis) < 0: q = q[::-1]; uv = uv[::-1]; n = -n
        b = len(s.P); s.P += list(q); s.N += [n] * 4; s.T += list(uv); s.K += [k] * 4; s.C += [(*c, 1.)] * 4; s.I += [b, b + 1, b + 2, b, b + 2, b + 3]
    def kutu(s, M, o, a, b, c=KOYU, cam=False, ust=1., kapak=True):
        """M: (sağ, yukarı, dış) eksenleri; a..b yerel köşeler; ust < 1: tepesi daralır"""
        a, b = np.array(a, float), np.array(b, float); m = (a + b) / 2; K = []
        for i in range(8):
            p = np.array([(a, b)[i & 1][0], (a, b)[i >> 1 & 1][1], (a, b)[i >> 2 & 1][2]])
            if i >> 1 & 1: p[[0, 2]] = m[[0, 2]] + (p[[0, 2]] - m[[0, 2]]) * ust
            K.append(o + p @ M)
        dis = o + m @ M
        F = [(0, 1, 3, 2), (4, 5, 7, 6), (0, 4, 6, 2), (1, 5, 7, 3)] + ([(0, 1, 5, 4), (2, 3, 7, 6)] if kapak else [])
        for f in F:
            q = [K[i] for i in f]
            if cam: s.yuz(q, [(.004, .246), (.246, .246), (.246, .004), (.004, .004)], (.875, 1.), (1., 1., 1.), dis)
            else: w = np.linalg.norm(q[1] - q[0]) / 3; h = np.linalg.norm(q[2] - q[1]) / 3; s.yuz(q, [(0, 0), (w, 0), (w, h), (0, h)], (.625, .5), c, dis)
    def fener(s, p, n, b):
        n = np.array([n[0], 0, n[2]]); n /= np.linalg.norm(n); y = np.array([0, 1., 0]); M = np.array([np.cross(y, n), y, n]) * b; o = np.array(p)
        z = .62                                              # gövde ekseni duvardan
        s.kutu(M, o, (-.09, -.5, -.05), (.09, .62, .05))     # duvar levhası
        s.kutu(M, o, (-.05, .5, -.05), (.05, .6, z + .05))   # konsol
        s.kutu(M, o, (-.04, .0, .0), (.04, .07, z - .25))    # alt destek
        s.kutu(M, o, (-.27, -.42, z - .27), (.27, .28, z + .27), cam=True, kapak=False)
        for x in (-1, 1):
            for w in (-1, 1): s.kutu(M, o, (x * .28 - .035, -.44, z + w * .28 - .035), (x * .28 + .035, .3, z + w * .28 + .035))
        s.kutu(M, o, (-.35, -.52, z - .35), (.35, -.42, z + .35)); s.kutu(M, o, (-.22, -.6, z - .22), (.22, -.52, z + .22))
        s.kutu(M, o, (-.42, .28, z - .42), (.42, .34, z + .42)); s.kutu(M, o, (-.4, .34, z - .4), (.4, .52, z + .4), ust=.25)


def oku(b, j, o, i):
    a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; t = np.dtype(DT[a['componentType']]); c = NC[a['type']]
    return np.ndarray((a['count'], c), t, b, o + v.get('byteOffset', 0) + a.get('byteOffset', 0), (v.get('byteStride', 0) or t.itemsize * c, t.itemsize)).copy()


def isle(ad, Y):
    f = R + ad + '.glb'; b, j, o = ac(f); D = {}
    for ai, a in enumerate(j['accessors']):
        if 'bufferView' in a: D[ai] = oku(b, j, o, ai)
    PR = [(q.get('name', ''), p) for q in j['nodes'] if 'mesh' in q for p in j['meshes'][q['mesh']]['primitives'] if 'material' in p and j['materials'][p['material']]['name'].endswith('_tek') and 'TEXCOORD_1' in p['attributes'] and '-col' not in q.get('name', '')]
    for _, p in PR:   # eski fenerler
        e = p.get('extras', {}).get('fener')
        if e:
            for ai in p['attributes'].values(): D[ai] = D[ai][:e[0]]
            D[p['indices']] = D[p['indices']][:e[1]]
    ya = next(p for n, p in PR if n.startswith('yakin')); V = D[ya['attributes']['POSITION']].astype(float); I = D[ya['indices']].reshape(-1, 3).astype(int); lo, hi = V.min(0), V.max(0); mx, mz = (lo + hi)[[0, 2]] / 2; g = Org(); say = 0; bos = []
    L = [(np.array([x, y, hi[2] + 5.]), np.array([0, 0, -1.]), s) for X, y, s in Y.get('duz', []) for x in X]
    for y, A, s in Y.get('halka', []):
        for a in np.radians(A): d = np.array([np.sin(a), 0, np.cos(a)]); L.append((np.array([mx, y, mz]) + d * 90, -d, s))
    for og, d, s in L:
        h = isin(V, I, og, d)
        if h is None or abs(h[1][1]) > .6 or -(h[1] @ d) < .35: bos.append((np.round(og, 1).tolist(), None if h is None else np.round(h[0], 1).tolist())); continue
        g.fener(h[0], h[1], s); say += 1
    E = {'POSITION': g.P, 'NORMAL': g.N, 'TEXCOORD_0': g.T, 'TEXCOORD_1': g.K, 'COLOR_0': g.C}
    for _, p in PR:
        n0 = len(D[p['attributes']['POSITION']]); i0 = len(D[p['indices']]); p['extras'] = {'fener': [n0, i0]}
        for k, ai in p['attributes'].items():
            assert k in E, k; x = np.array(E[k], float)[:, :D[ai].shape[1]]; t = D[ai].dtype
            D[ai] = np.concatenate([D[ai], x.astype(t) if t.kind == 'f' else np.round(x * np.iinfo(t).max).astype(t)])
        x = np.array(g.I) + n0; t = D[p['indices']].dtype
        if n0 + len(g.P) > 65535 and t.itemsize < 4: t = np.dtype('<u4'); j['accessors'][p['indices']]['componentType'] = 5125
        D[p['indices']] = np.concatenate([D[p['indices']].astype(t), x[:, None].astype(t)])
    B = bytearray(); W = []; hed = {ai: 34963 for ai in [p['indices'] for m in j['meshes'] for p in m['primitives'] if 'indices' in p]}
    for ai, a in enumerate(j['accessors']):
        if ai not in D: continue
        d = D[ai]; a['count'] = len(d); a.pop('byteOffset', None); a['bufferView'] = len(W); st = d.itemsize * d.shape[1]; w = {'buffer': 0, 'byteOffset': len(B), 'target': hed.get(ai, 34962)}
        if w['target'] == 34962 and st % 4: d = np.concatenate([d.view('u1').reshape(len(d), -1), np.zeros((len(d), 4 - st % 4), 'u1')], 1); w['byteStride'] = st + 4 - st % 4
        s = np.ascontiguousarray(d).tobytes(); w['byteLength'] = len(s); W.append(w); B += s + b'\0' * (-len(s) % 4)
        if 'min' in a: a['min'] = [float(x) for x in D[ai].min(0)]; a['max'] = [float(x) for x in D[ai].max(0)]
    assert not any('bufferView' in i for i in j.get('images', [])) and not j.get('animations') and not j.get('skins'), ad
    j['bufferViews'] = W; j['buffers'] = [{'byteLength': len(B)}]; s = json.dumps(j, separators=(',', ':'), ensure_ascii=False).encode('utf8'); s += b' ' * (-len(s) % 4)
    open(f, 'wb').write(struct.pack('<4sIIII', b'glTF', 2, 28 + len(s) + len(B), len(s), 0x4E4F534A) + s + struct.pack('<I4s', len(B), b'BIN\0') + bytes(B))
    print(ad, 'fener', say, 'köşe +%d' % len(g.P), '| atlanan', bos)


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf8')
    for a, y in YER.items(): isle(a, y)
