"""Oyunun hazır kıyafet dosyaları <-> Python (godot/tests/el_tasi.gd ile aynı biçim).
oku(ad)           : _tmp/kiyafet_bl/ham/<set>_<m|f>.bin -> dict(v, n, c, b, w, f, W, meta...)  f: dışa bakan sıra (Godot saat yönü çevrilmiş)
yaz(ad, v, n, c, W, f, dyn=None) : _tmp/kiyafet_bl/cik/<set>_<m|f>.bin   W: (köşe, kemik) KEMIK sırasında; en büyük 4 ağırlık yazılır
Uzay: oyunun kemiğe bağlama (bind) uzayı, +Z ön, +Y yukarı, metre. Renk 4 kanal, oyundaki gibi.
"""
import json, os
import numpy as np
R = 'D:/Naruto 3D Game/_tmp/kiyafet_bl/'; T = {'v': ('<f4', 3), 'n': ('<f4', 3), 'c': ('<f4', 4), 'b': ('<i4', 4), 'w': ('<f4', 4), 'i': ('<i4', 3)}


def adlar():
    """bağ sırası -> kemik adı (kıyafet ağı bedenin bağ listesini kullanır)"""
    J = json.load(open(R + 'oyun/set_chunin_m/veri.json', encoding='utf8')); return [b[0] for a in J['ag'] if a['ad'] == 'Body' for b in a['bag']]


def oku(ad, klasor='ham'):
    ham = open(R + klasor + '/' + ad + '.bin', 'rb').read(); k = ham.index(b'\n'); B = json.loads(ham[:k]); by = ham[k + 1:]; y = B['yuz'][0]; o = {'meta': B}
    for q, (dt, m) in T.items():
        if q in y: s, u = int(y[q][0]), int(y[q][1]); x = np.frombuffer(by, dt, u // 4, s); o[q] = x.reshape(-1, 8 if q in 'bw' and u // 4 == 8 * int(y['v'][2]) else m)
    nv = len(o['v']); o['f'] = (o['i'] if 'i' in o else np.arange(nv).reshape(-1, 3))[:, ::-1].astype(int); W = np.zeros((nv, len(KEMIK))); np.add.at(W, (np.arange(nv)[:, None], o['b']), o['w'].astype(float)); o['W'] = W / (W.sum(1, keepdims=True) + 1e-9)
    return o


def yaz(ad, v, n, c, W, f, dyn=None, klasor='cik'):
    nv = len(v); assert np.isfinite(v).all() and np.isfinite(n).all() and f.min() >= 0 and f.max() < nv
    k = np.argsort(-W, axis=1)[:, :4]; w = np.take_along_axis(W, k, 1); w = w / (w.sum(1, keepdims=True) + 1e-9); c = c if c.shape[1] == 4 else np.c_[c, np.ones(nv)]
    A = {'v': v.astype('<f4'), 'n': n.astype('<f4'), 'c': c.astype('<f4'), 'b': k.astype('<i4'), 'w': w.astype('<f4'), 'i': f[:, ::-1].astype('<i4')}; y, by = {}, b''
    for q, x in A.items(): x = np.ascontiguousarray(x); y[q] = [len(by), x.nbytes, len(x) if q in 'vnc' else x.size, '']; by += x.tobytes()
    B = {'ad': ad, 'yuz': [y]}
    if dyn is not None: B['dyn'] = dyn
    os.makedirs(R + klasor, exist_ok=True); g = R + klasor + '/' + ad + '.bin.tmp'; open(g, 'wb').write(json.dumps(B).encode() + b'\n' + by); os.replace(g, R + klasor + '/' + ad + '.bin')


KEMIK = adlar()
if __name__ == '__main__':
    import glob, sys
    for p in sorted(glob.glob(R + 'ham/*.bin'))[:int(sys.argv[1]) if len(sys.argv) > 1 else 5]:
        o = oku(os.path.basename(p)[:-4]); print(os.path.basename(p)[:-4], len(o['v']), len(o['f']), o['v'].min(0).round(2), o['v'].max(0).round(2), o['meta'].get('dyn'), o['meta']['meta'], o['meta']['yuz'][0].get('baska'))
