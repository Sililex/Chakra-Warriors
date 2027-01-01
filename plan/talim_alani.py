"""Talim sahasinin yeri (2026-12-25, kullanici: "tum koylerin guzel bi training grounds'i olmali ve guzel bi yerde olmali").
Kok: koru() "talim" dairesinin ICINE agac dikiyordu ve daire yamacta kaliyordu; saha modeli agaclarin altinda, yarisi topraga gomuluydu.
 1) saha tabaninda ve girisin onunde agac / esya kalmaz, tac sahanin ustune kapanmaz   2) koy kabartmasi sahanin altinda duzdur (22 m duz, 36 m'ye kadar yumusak)
python plan/talim_alani.py [koy ...]   (koy_taban.py'nin sonunda da calisir; ust uste calisinca bir sey degistirmez)"""
import json, os, sys, math, numpy as np
W = 'D:/Naruto 3D Game/godot/data/world/sehir/'; ST = [-510, 422]
KOY = 'kusa oto yu shimo taki nami tani uzushio tetsu iwa ame kiri'.split()


def icinde(x, z, cx, cz, r, on):   # saha dairesi + giris yonu (+z) koridoru
    dx, dz = x - cx, z - cz
    return math.hypot(dx, dz) < r or (abs(dx) < on and 0 < dz < 36)


def calis(ad):
    p = W + ad + '.json'; ham = open(p, 'rb').read(); d = json.loads(ham.decode('utf8')); cx, cz = (d.get('yer') or {}).get('training') or ST
    tac = lambda e: 0. if e[0].startswith('gc_') else (1. if 'shrub' in e[0] else 5.) * (e[4] if len(e) > 4 else 1.)   # tac yaricapi (m)
    a = len(d['agac']); d['agac'] = [e for e in d['agac'] if not icinde(e[1], e[2], cx, cz, 20 + min(tac(e), 8.), 5 + min(tac(e), 5.))]
    s = len(d['esya']); d['esya'] = [e for e in d['esya'] if not icinde(e[1], e[2], cx, cz, 20.5, 0)]
    so = d.get('sokak', {}).get('esya', []) if isinstance(d.get('sokak'), dict) else []; k = len(so)
    if k: d['sokak']['esya'] = [e for e in so if not icinde(e[1], e[2], cx, cz, 20.5, 0)]; k -= len(d['sokak']['esya'])
    yakin = min([math.hypot(q[0] - cx, q[1] - cz) - y[1] for y in d['yol'] for q in y[0]] or [99])
    if a != len(d['agac']) or s != len(d['esya']) or k:
        sep = (', ', ': ') if b'", ' in ham[:4000] or b'], [' in ham[:4000] else (',', ':'); open(p, 'wb').write(json.dumps(d, ensure_ascii=b'\\u' in ham, separators=sep).encode('utf8'))
    y = ''
    if os.path.exists(W + ad + '_arazi.bin'):
        A = np.fromfile(W + ad + '_arazi.bin', '<f4').reshape(900, 900).astype(float); g = (np.arange(900) + .5) * 2 - 900; X, Z = np.meshgrid(g, g); R = np.hypot(X - cx, Z - cz); i = R < 20
        h = float(np.median(A[i])); t = np.clip((R - 23) / 13, 0, 1); t = t * t * (3 - 2 * t); B = h * (1 - t) + A * t; y = 'zemin %.1f..%.1f -> %.2f (en cok %.1f m)' % (A[i].min(), A[i].max(), h, abs(B - A).max())
        if abs(B - A).max() > .02: B.astype('<f4').tofile(W + ad + '_arazi.bin')
    print('%-8s agac -%d esya -%d sokak esyasi -%d yola %.0f m  %s' % (ad, a - len(d['agac']), s - len(d['esya']), k, yakin, y))


def arena(ad):   # 2026-12-29 oyuncu: "sound kolezyumu ucuyor": arena tek yukseklige oturur ama altindaki yer egimliydi (Oto'da bir yani 6,5 m bosta)
    d = json.load(open(W + ad + '.json', encoding='utf8')); y = (d.get('yer') or {}).get('stadium'); p = W + ad + '_arazi.bin'
    if not y or not os.path.exists(p): return
    A = np.fromfile(p, '<f4').reshape(900, 900).astype(float); g = (np.arange(900) + .5) * 2 - 900; X, Z = np.meshgrid(g, g); R = np.hypot(X - y[0], Z - y[1]); i = R < 54
    h = float(np.median(A[i])); t = np.clip((R - 56) / 26, 0, 1); t = t * t * (3 - 2 * t); B = h * (1 - t) + A * t
    if abs(B - A)[i].max() > .05: B.astype('<f4').tofile(p)
    print('%-8s arena zemini %.1f..%.1f -> %.2f' % (ad, A[i].min(), A[i].max(), h))


if __name__ == '__main__':
    for ad in sys.argv[1:] or KOY: calis(ad); arena(ad)
