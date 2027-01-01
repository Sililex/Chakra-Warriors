"""KOY SOKAGI <-> DUNYA YOLU (2026-12-23): Ame, Suna ve Kumo'da dunya yolu kapiya 120-1100 m kala bitiyordu ("yol yarida kesiliyor").
roads.json'daki yolun koy tarafindaki ucu kapi sokagina kadar uzatilir; harita uretici (dogal / parsel) yolu oradan da gecirir. Hep ham kopyadan baslar.
python plan/yol_bagla.py   (dogal.py'den ONCE)"""
import json, os, shutil, numpy as np
from scipy.interpolate import PchipInterpolator
KOK = 'D:/Naruto 3D Game/'; W = KOK + 'godot/data/world/'; HAM = KOK + '_tmp/yol_ham/roads_1223.json'
if not os.path.exists(HAM): shutil.copy2(W + 'roads.json', HAM)
V = {v['id']: np.array([v['x'], v['y']], float) for v in json.load(open(W + 'world.json', encoding='utf8'))['villages']}; Y = json.load(open(HAM))
# (koy, yolun iki ucu): koye gore ara noktalar (x dogu, y kuzey), yol ucundan kapiya
EK = {('ame', 'konoha', 'ame'): [(771.2, 118.4)], ('ame', 'suna', 'ame'): [(-14.2, -778.9)], ('ame', 'ame', 'kusa'): [(-66., 778.3)],
      ('suna', 'tani', 'suna'): [(1130., -118.), (994.5, -104.5)], ('suna', 'suna', 'ame'): [(556., 985.), (492.4, 870.4)],
      ('kumo', 'shimo', 'kumo'): [(-860., -838.), (-560., -948.), (-250., -985.), (-30., -968.), (52., -888.)],
      ('kumo', 'kumo', 'tetsu'): [(-1236., 120.), (-1246., -180.), (-1190., -470.), (-1090., -668.), (-1037., -746.)]}
for (k, a, b), P in EK.items():
    n = 0
    for r in Y:
        if r['a'] != a or r['b'] != b or r['kind'] != 'road': continue
        p = np.array(r['pts'], float); bas = a == k; q = p if not bas else p[::-1]; u = np.r_[q[-3:], [V[k] + s for s in P]]; t = np.r_[0, np.cumsum(np.hypot(*np.diff(u, axis=0).T))]; tt = np.arange(t[2], t[-1], 20.)[1:]; e = np.c_[PchipInterpolator(t, u[:, 0])(tt), PchipInterpolator(t, u[:, 1])(tt)]; e = np.r_[e, u[-1:]]; s = np.r_[q, e]; r['pts'] = [[round(float(x), 1), round(float(y), 1)] for x, y in (s[::-1] if bas else s)]; n += len(e)
    print(k, a, b, 'eklenen nokta', n); assert n
json.dump(Y, open(W + 'roads.json', 'w'), separators=(',', ':'))
