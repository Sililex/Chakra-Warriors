"""world_bl altindaki glb'lerin kutu olculeri (x0,x1,y0,y1,z0,z1): yerlesim planlari icin -> plan/glb_olcu.json"""
import json, struct, glob, os, numpy as np
K = 'D:/Naruto 3D Game/godot/assets/world_bl/'; CT = {5120: 'b', 5121: 'B', 5122: 'h', 5123: 'H', 5125: 'I', 5126: 'f'}


def mat(n):
    if 'matrix' in n: return np.array(n['matrix'], float).reshape(4, 4).T
    M = np.eye(4); x, y, z, w = n.get('rotation', (0, 0, 0, 1)); s = n.get('scale', (1, 1, 1))
    M[:3, :3] = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]) * np.array(s); M[:3, 3] = n.get('translation', (0, 0, 0)); return M


def olc(p):
    b = open(p, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); lo, hi = np.full(3, 1e9), np.full(3, -1e9)
    def gez(i, M):
        q = j['nodes'][i]; M = M @ mat(q); ad = q.get('name', '')
        if 'mesh' in q and 'col' not in ad.lower().split('_') and 'colonly' not in ad and not ad.startswith('uzak'):
            for pr in j['meshes'][q['mesh']]['primitives']:
                a = j['accessors'][pr['attributes']['POSITION']]; A, B = a['min'], a['max']
                for k in range(8): v = M @ np.array([(A, B)[k & 1][0], (A, B)[k >> 1 & 1][1], (A, B)[k >> 2][2], 1.]); np.minimum(lo, v[:3], lo); np.maximum(hi, v[:3], hi)
        for c in q.get('children', ()): gez(c, M)
    for r in j['scenes'][j.get('scene', 0)]['nodes']: gez(r, np.eye(4))
    return [round(float(v), 2) for k in range(3) for v in (lo[k], hi[k])]


O = {}
for d in ('nature', 'flora', 'common', 'rural', 'landmarks', 'common2', 'konoha', 'tani2', 'kusa2', 'oto2', 'yu2', 'shimo2', 'taki2', 'nami2', 'uzushio2', 'tetsu2', 'iwa2', 'ame2', 'kumo2', 'kiri2', 'suna2', 'ozel2', 'sinav2') + tuple('villages/' + os.path.basename(v) for v in sorted(glob.glob(K + 'villages/*'))):   # 2026-12-21: koy klasorleri de (plan onlari goremiyordu, 357 model hic kullanilmiyordu)
    for p in sorted(glob.glob(K + d + '/*.glb')):
        if '_yikik_' in p: continue
        ad = os.path.basename(p)[:-4]
        try: O.setdefault(ad, [d] + olc(p))
        except Exception as e: print('OLCULEMEDI', ad, e)
json.dump(O, open('D:/Naruto 3D Game/plan/glb_olcu.json', 'w'), indent=0); print(len(O))
# yikik Suna / Kiri / Kumo / Iwa yapilari ayri dosyada: koy planlari gormesin, haritanin col harabeleri (parsel.py) kullanir
Y = {os.path.basename(p)[:-4]: [d] + olc(p) for d in ('suna2', 'kiri2', 'kumo2', 'iwa2') for p in sorted(glob.glob(K + d + '/*_yikik_*.glb'))}
json.dump(Y, open('D:/Naruto 3D Game/plan/glb_olcu_yikik.json', 'w'), indent=0); print('yikik', len(Y))
if __name__ == '__main__':
    import sys
    for a, v in O.items():
        if a.startswith('oz_'): print(a, '%.0fx%.0fx%.0f' % (v[2] - v[1], v[6] - v[5], v[4] - v[3]), end=' | ')
