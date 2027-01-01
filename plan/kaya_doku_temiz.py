"""Kaya dokusundaki cizilmis siyah catlak cizgilerini kaynaktan temizler (2026-12-20): ayri png'ler + glb icine gomulu png. Yerine yumusak dikey firca tonu."""
import glob, io, json, os, struct, numpy as np, scipy.ndimage as nd
from PIL import Image
K = 'D:/Naruto 3D Game/godot/assets/world_bl/'; C = {}


def temiz(b):
    im = Image.open(io.BytesIO(b)); m = im.mode; a = np.asarray(im.convert('RGB')).astype(float); s = max(1, a.shape[0] // 512); q = a[::s, ::s]
    o = np.dstack([nd.median_filter(q[..., c], size=31, mode='wrap') for c in range(3)]); o = np.dstack([nd.median_filter(o[..., c], size=15, mode='wrap') for c in range(3)])
    i = Image.fromarray(o.clip(0, 255).astype('uint8')).quantize(6, dither=0).convert('RGB').resize(im.size, Image.BICUBIC)   # duz tonlar, cizgi yok
    for n in (24, 12, 6, 3):
        t = io.BytesIO(); i.quantize(n, dither=0).convert('RGB' if im.mode == 'RGB' and n == 24 else 'P').save(t, 'PNG', optimize=True)
        if t.tell() <= len(b): break
    return t.getvalue()


def al(b):
    h = hash(b)
    if h not in C: C[h] = temiz(b)
    return C[h]


n = g = buyuk = 0
for p in glob.glob(K + '**/*.glb', recursive=True):
    with open(p, 'rb') as f:
        f.seek(12); L = struct.unpack('<I', f.read(4))[0]; f.read(4); js = f.read(L)
        if b'flora_rock' not in js and b'bio_rock' not in js: continue
        f.seek(0); b = bytearray(f.read())
    j = json.loads(js); o = 20 + L + 8; d = False
    for im in j.get('images', ()):
        if ('flora_rock' in im.get('name', '') or 'bio_rock' in im.get('name', '')) and 'bufferView' in im and not im['name'].endswith('_n'):
            v = j['bufferViews'][im['bufferView']]; s = o + v.get('byteOffset', 0); e = al(bytes(b[s:s + v['byteLength']]))
            if len(e) > v['byteLength']: buyuk += 1; continue
            b[s:s + v['byteLength']] = e + bytes(v['byteLength'] - len(e)); d = True
            for q in glob.glob(p[:-4] + '_' + im['name'] + '.png'): open(q, 'wb').write(e); n += 1
    if d: open(p, 'wb').write(b); g += 1
print('png', n, 'glb', g, 'sigmayan', buyuk, 'cesit', len(C)); Image.open(io.BytesIO(next(iter(C.values())))).convert('RGB').save('D:/Naruto 3D Game/_tmp/sehir/streak.png')
