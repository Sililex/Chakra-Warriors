"""python paketle.py : bütün <id>.json'ları tek futon_ruzgar.json taslağına toplar (palet AgX karşılığına çevrilir) + üçgen / boyut dökümü"""
import json, glob, os, sys, numpy as np
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]; sys.path.append('D:/Naruto 3D Game/plan/blender/katon')
from hava import CIK
D = CIK + '/cikti/'; T = {}
try: from madde import ters
except Exception as e: ters = None; print('ters yok:', e)
for f in sorted(glob.glob(D + '*.json')):
    k = os.path.basename(f)[:-5]
    if k == 'futon_ruzgar': continue
    v = json.load(open(f, encoding='utf8')); z = np.load(D + k + '.npz'); v['palet_hex'] = v['palet']
    if ters: v['palet'] = [[round(float(x), 4) for x in ters(h)] for h in v['palet']]
    T[k] = v; print(k, '%.2f MB' % (os.path.getsize(D + k + '.glb') / 1e6), ' '.join('%s:%d' % (a, max(len(z['%s_%02d/f' % (a, i)]) for i in range(q['kare']))) for a, q in v.items() if isinstance(q, dict)))
json.dump(T, open(D + 'futon_ruzgar.json', 'w', encoding='utf8'), indent=1)
