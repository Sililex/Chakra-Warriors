"""Birleştirilmiş (KB_tek / KT_tek) modellerde dev yüzleri karartan köşe gölgesini açar (malzeme_tek.golge_ac), dosya yapısına dokunmadan:
yalnız COLOR_0 baytları yeniden yazılır. Kaynak: birleştirme öncesi yedek (_tmp/doku_yedek/malzeme_tek). Köşeleri yedekle aynı olmayan
(sonradan yeniden çıkmış) modele dokunmaz, adını yazar.   python plan/blender/golge_ac.py [yaz]"""
import glob, json, os, struct, sys, shutil
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); YAZ = 'yaz' in sys.argv; sys.argv = ['x']   # (alt işlemler bunu göremez: bir() değeri parametreyle alır)
from malzeme_tek import oku, ondalik, ham, golge_ac, uygun, KOK
from concurrent.futures import ProcessPoolExecutor
YD = 'D:/Naruto 3D Game/_tmp/doku_yedek/malzeme_tek/'; W = 'D:/Naruto 3D Game/godot/assets/world_bl/'


def bir(f, yz=False):
    rel = os.path.relpath(f, YD).replace(os.sep, '/'); g = W + rel
    if not os.path.exists(g): return rel, 'yok', 0
    j, bn = oku(f); h, hn = oku(g); ESKI = []
    for me in j['meshes']:
        U = [q for q in me['primitives'] if 'material' in q and uygun(j, j['materials'][q['material']]) and 'targets' not in q and 'JOINTS_0' not in q['attributes'] and q.get('mode', 4) == 4 and 'indices' in q]
        if len(U) < 2: continue
        P, C = [], []
        for q in U:
            at = q['attributes']; pb = j['materials'][q['material']].get('pbrMetallicRoughness', {}); v = ondalik(j, bn, at['POSITION']); c = np.ones((len(v), 3), 'f4')
            if 'COLOR_0' in at: c = golge_ac(v, ondalik(j, bn, at['COLOR_0'])[:, :3], ham(j, bn, q['indices']), ondalik(j, bn, at['NORMAL']))
            P.append(v); C.append(np.sqrt(np.clip(c * np.array(pb.get('baseColorFactor', [1, 1, 1, 1])[:3], 'f4'), 0, 1)))
        ESKI.append((np.concatenate(P), np.concatenate(C)))
    D = bytearray(open(g, 'rb').read()); kay = 20 + struct.unpack('<I', D[12:16])[0] + 8; n = 0; atla = 0
    for me in h['meshes']:
        for q in me['primitives']:
            if 'material' not in q or h['materials'][q['material']]['name'] not in ('KB_tek', 'KT_tek'): continue
            P = ondalik(h, hn, q['attributes']['POSITION']); e = next((c for p, c in ESKI if len(p) == len(P) and np.allclose(p, P, atol=2e-3)), None)
            if e is None: atla += 1; continue
            a = h['accessors'][q['attributes']['COLOR_0']]; vw = h['bufferViews'][a['bufferView']]; o = kay + vw.get('byteOffset', 0) + a.get('byteOffset', 0); st = vw.get('byteStride', 0); C = ondalik(h, hn, q['attributes']['COLOR_0']).copy()
            fark = np.abs(C[:, :3] - e).max(1) > .01
            if not fark.any(): continue
            n += int(fark.sum()); C[:, :3] = e; t = {5126: ('<f4', 1.), 5123: ('<u2', 65535.), 5121: ('u1', 255.)}[a['componentType']]; B = C.astype('f4') if t[1] == 1. else np.round(C * t[1]); B = B.astype(t[0]); s0 = B.dtype.itemsize * B.shape[1]
            if st in (0, s0): D[o:o + B.nbytes] = B.tobytes()
            else:
                for i in range(len(B)): D[o + i * st:o + i * st + s0] = B[i].tobytes()
    if n and yz: open(g, 'wb').write(D)
    return rel, 'atlanan %d' % atla if atla else '', n


if __name__ == '__main__':
    F = [f for f in glob.glob(YD + '*/*.glb')]
    with ProcessPoolExecutor(3) as p: R = list(p.map(bir, F, [YAZ] * len(F), chunksize=8))
    print(len(F), 'model; değişen', sum(1 for r in R if r[2]), 'köşe', sum(r[2] for r in R)); print('dokunulmayan:', [r[0] + ' ' + r[1] for r in R if r[1]][:20])
