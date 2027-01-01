"""Eldeki world_bl modellerinin katalogu (salt okur): olcu, ucgen, malzeme, doku, carpisma. -> _tmp/sehir_yeni/KATALOG.md + katalog.json"""
import json, struct, glob, os, hashlib
import numpy as np
KOK = 'D:/Naruto 3D Game/'; K = KOK + 'godot/assets/world_bl/'; C = KOK + '_tmp/sehir_yeni/'


def mat(n):
    if 'matrix' in n: return np.array(n['matrix'], float).reshape(4, 4).T
    M = np.eye(4); x, y, z, w = n.get('rotation', (0, 0, 0, 1)); s = n.get('scale', (1, 1, 1))
    M[:3, :3] = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]) * np.array(s); M[:3, 3] = n.get('translation', (0, 0, 0)); return M


def boyut(b):   # png / jpg / webp
    if b[:4] == b'\x89PNG': return struct.unpack('>II', b[16:24])
    if b[:2] == b'\xff\xd8':
        i = 2
        while i < len(b) - 9:
            if b[i] != 0xFF: i += 1; continue
            m = b[i + 1]; L = struct.unpack('>H', b[i + 2:i + 4])[0]
            if 0xC0 <= m <= 0xCF and m not in (0xC4, 0xC8, 0xCC): h, w = struct.unpack('>HH', b[i + 5:i + 9]); return w, h
            i += 2 + L
    return 0, 0


def oku(p):
    with open(p, 'rb') as f:
        b = f.read(20); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(f.read(n)); bas = f.tell() + 8; T = []
        for im in j.get('images', []):
            if 'bufferView' not in im: T.append((im.get('uri', '?'), 0, 0)); continue
            v = j['bufferViews'][im['bufferView']]; f.seek(bas + v.get('byteOffset', 0)); d = f.read(v['byteLength']); T.append((hashlib.md5(d).hexdigest()[:12], *boyut(d)))
    lo, hi = np.full(3, 1e9), np.full(3, -1e9); say = dict(tri=0, lod=0, col=0, yuz=0); dug = []

    def gez(i, M):
        q = j['nodes'][i]; M = M @ mat(q); ad = q.get('name', '').lower()
        if 'mesh' in q:
            col = 'col' in ad.split('_') or ad.endswith('only') or 'col' in ad.split('-'); lod = '_lod' in ad or ad.startswith('uzak'); dug.append(ad)
            for pr in j['meshes'][q['mesh']]['primitives']:
                a = j['accessors'][pr['attributes']['POSITION']]; t = (j['accessors'][pr['indices']]['count'] if 'indices' in pr else a['count']) // 3
                if col: say['col'] += t; continue
                if lod: say['lod'] += t; continue
                say['tri'] += t; say['yuz'] += 1
                for k in range(8): v = M @ np.array([(a['min'], a['max'])[k & 1][0], (a['min'], a['max'])[k >> 1 & 1][1], (a['min'], a['max'])[k >> 2][2], 1.]); np.minimum(lo, v[:3], lo); np.maximum(hi, v[:3], hi)
        for c in q.get('children', ()): gez(c, M)
    for r in j['scenes'][j.get('scene', 0)]['nodes']: gez(r, np.eye(4))
    return dict(kutu=[round(float(v), 2) for k in range(3) for v in (lo[k], hi[k])], **say, mal=[m.get('name', '') for m in j.get('materials', [])], dok=T, dug=dug[:12])


if __name__ == '__main__':
    O = {}
    for p in sorted(glob.glob(K + '**/*.glb', recursive=True)):
        d = os.path.relpath(os.path.dirname(p), K).replace('\\', '/'); ad = os.path.basename(p)[:-4]
        try: O[d + '/' + ad] = dict(ad=ad, dizin=d, mb=round(os.path.getsize(p) / 1e6, 2), **oku(p))
        except Exception as e: print('OKUNAMADI', p, e)
    json.dump(O, open(C + 'katalog.json', 'w'), separators=(',', ':'))
    G = {}
    for v in O.values(): G.setdefault(v['dizin'], []).append(v)
    with open(C + 'KATALOG.md', 'w', encoding='utf8') as f:
        f.write('# Model katalogu\nToplam %d model (yikik surum %d). Ölçü: en x derinlik x yükseklik (m). Üçgen: yakın görünüş. Çarp.: modelin kendi çarpışma ağı.\n\n' % (len(O), sum('_yikik' in v['ad'] for v in O.values())))
        for d, L in sorted(G.items()): f.write('- %s: %d model, %.0f MB\n' % (d, len(L), sum(v['mb'] for v in L)))
        for d, L in sorted(G.items()):
            f.write('\n## %s\n| Kimlik | Ölçü | Üçgen | Yüzey | Doku (en büyük) | Çarp. |\n|---|---|---|---|---|---|\n' % d)
            for v in L:
                if '_yikik' in v['ad']: continue
                k = v['kutu']; f.write('| %s | %.1f x %.1f x %.1f | %d | %d | %d (%d) | %s |\n' % (v['ad'], k[1] - k[0], k[5] - k[4], k[3] - k[2], v['tri'], v['yuz'], len(v['dok']), max([t[1] for t in v['dok']] or [0]), v['col'] or '-'))
    for d, L in sorted(G.items()): print(d, len(L), 'yikik', sum('_yikik' in v['ad'] for v in L), 'mb', round(sum(v['mb'] for v in L)), 'tri ort', int(np.mean([v['tri'] for v in L])))
