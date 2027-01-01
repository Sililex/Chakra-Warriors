"""Konoha surunun icine / kapi esigine dusen bitkileri yazili karelerden siler (2026-12-25: ana kapinin ortasinda agac vardi).
Kaynak kurali parsel.py kon_dis'te duzeltildi; bu betik ayni kurali kareleri yeniden uretmeden uygular. Ikinci kosuda 0 siler."""
import json, zlib, numpy as np
O = 'D:/Naruto 3D Game/godot/data/world/parsel/'; P = json.load(open(O + 'parsel.json', encoding='utf8')); n, B, AD = P['n'], P['boyut'], P['ad']; nn = n * n; q = nn * 6
CX, CZ, R0 = -500., 220., 800.   # sur merkezi (dunya) ve yaricapi
BIT = ('flora_', 'tree_', 'gc_', 'bush_', 'pine_', 'reed_'); D = {}; yeni = {}; say = 0
for t, j in enumerate(P['kare']):
    ox, oz = P['x0'] + j['k'][0] * B, P['z0'] + j['k'][1] * B
    if not (ox - 1100 < CX < ox + B + 1100 and oz - 1100 < CZ < oz + B + 1100): continue
    f = j['f']; D.setdefault(f, open(O + f'kare_{f:02d}.bin', 'rb').read()); h = zlib.decompress(D[f][j['o']:j['o'] + j['l']]); p = np.frombuffer(h, 'u1'); a = j['buyuk'] + j['kucuk']
    assert len(p) == q + a * 13, (len(p), q + a * 13)
    E = p[q:].reshape(13, a); al = lambda c: E[2 * c].astype(int) | E[2 * c + 1].astype(int) << 8; r = np.hypot(ox - 200 + al(1) / 43. - CX, oz - 200 + al(2) / 43. - CZ)
    ad = [AD[i] for i in al(0)]; bit = np.array([s.startswith(BIT) for s in ad]); buyuk = np.array([s.startswith(('flora_', 'tree_', 'pine_')) and 'shrub' not in s for s in ad])
    sil = bit & (r < np.where(buyuk, R0 + 13, R0 + 8)) & (r > R0 - 15)
    if not sil.any(): continue
    kal = ~sil; say += int(sil.sum()); j['buyuk'] -= int(sil[:j['buyuk']].sum()); j['kucuk'] = int(kal.sum()) - j['buyuk']; h = h[:q] + E[:, kal].tobytes(); j['n'] = len(h); yeni[t] = zlib.compress(h, 7); print('kare', j['k'], 'silinen', int(sil.sum()))
for f in {P['kare'][t]['f'] for t in yeni}:
    y = b''
    for t, j in sorted(((t, j) for t, j in enumerate(P['kare']) if j['f'] == f), key=lambda e: e[1]['o']):
        z = yeni.get(t) or D[f][j['o']:j['o'] + j['l']]; j['o'] = len(y); j['l'] = len(z); y += z
    open(O + f'kare_{f:02d}.bin', 'wb').write(y)
if yeni: json.dump(P, open(O + 'parsel.json', 'w'), separators=(',', ':'))
print('silinen bitki', say)
