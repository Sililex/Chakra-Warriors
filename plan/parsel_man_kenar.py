"""Tasarlanmış bölgenin (vadi) kenarına denk gelen 4 m'lik maske sırası "köy alanı" sayılmıyordu: Konoha surunun önünde vadi sınırı boyunca
2-3 m'lik toprak çizgisi çıkıyordu. parsel.py kaynağı düzeltildi; bu betik aynı kuralı yazılı karelere uygular (kareler yeniden üretilmeden)."""
import json, zlib, numpy as np
O = 'D:/Naruto 3D Game/godot/data/world/parsel/'; P = json.load(open(O + 'parsel.json', encoding='utf8')); MAN = [(-1060., 1032., 1120.)]
n, res, B = P['n'], P['res'], P['boyut']; nn = n * n; D = {}; yeni = {}; say = 0
for t, j in enumerate(P['kare']):
    ox, oz = P['x0'] + j['k'][0] * B, P['z0'] + j['k'][1] * B
    if not any(ox < a + s and ox + B > a and oz < b + s and oz + B > b for a, b, s in MAN): continue
    f = j['f']; D.setdefault(f, open(O + f'kare_{f:02d}.bin', 'rb').read()); h = bytearray(zlib.decompress(D[f][j['o']:j['o'] + j['l']]))
    m = np.frombuffer(bytes(h[nn * 4:nn * 5]), 'u1').reshape(n, n).copy(); X, Z = np.meshgrid(ox + np.arange(n) * res, oz + np.arange(n) * res); k = 0
    for a, b, s in MAN:
        ic = (X > a - 1) & (X < a + s + 1) & (Z > b - 1) & (Z < b + s + 1); sr = ic & ~((X > a + 5) & (X < a + s - 5) & (Z > b + 5) & (Z < b + s - 5)); dis = (m >= 13) & ~ic; g = dis.copy()
        for _ in range(2): q = g.copy(); q[1:] |= g[:-1]; q[:-1] |= g[1:]; q[:, 1:] |= g[:, :-1]; q[:, :-1] |= g[:, 1:]; g = q
        v = sr & g & (m < 13); m[v] = 15; k += int(v.sum())
    if k: h[nn * 4:nn * 5] = m.tobytes(); yeni[t] = zlib.compress(bytes(h), 7); say += k; print('kare', j['k'], 'nokta', k)
for f in {P['kare'][t]['f'] for t in yeni}:
    y = b''
    for t, j in sorted(((t, j) for t, j in enumerate(P['kare']) if j['f'] == f), key=lambda e: e[1]['o']):
        z = yeni.get(t) or D[f][j['o']:j['o'] + j['l']]; j['o'] = len(y); j['l'] = len(z); y += z
    open(O + f'kare_{f:02d}.bin', 'wb').write(y)
if yeni: json.dump(P, open(O + 'parsel.json', 'w'), separators=(',', ':'))
print('degisen nokta', say)
