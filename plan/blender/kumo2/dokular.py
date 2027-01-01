"""Kumogakure dokulari: temiz siva + duz firca tonlu yuzey (kase paneli, bilezik, dam). Leke, catlak yok."""
import numpy as np, os
from PIL import Image
N = 1024; U = os.path.dirname(os.path.abspath(__file__)); O = U + '/tex/'


def gur(a, b, s):   # a x b hucreli dosenebilir gurultu
    g = np.pad(np.random.default_rng(s).random((a, b)).astype(np.float32), 3, mode='wrap'); im = Image.fromarray(g).resize(((b + 6) * N // b, (a + 6) * N // a), Image.BICUBIC); y, x = 3 * N // a, 3 * N // b; return np.asarray(im)[y:y + N, x:x + N]


def yaz(ad, v, ren=(1, 1, 1)): Image.fromarray((np.clip(v[..., None] * np.array(ren), 0, 1) * 255).astype('uint8')).save(O + ad + '.png')


v = gur(4, 5, 1) * .5 + gur(10, 22, 2) * .3 + gur(16, 60, 3) * .2; v = np.round(v * 7) / 7 * .6 + v * .4; yaz('siva', .925 + .1 * (v - .5), (1, .995, .98))
v = gur(5, 16, 4) * .5 + gur(8, 70, 5) * .5; yaz('beton', .9 + .13 * (v - .5))
D = 'D:/Naruto 3D Game/godot/assets/world_bl/kumo2/'; os.makedirs(D, exist_ok=True); S = Image.new('RGB', (1024, 4096))
for i, a in enumerate(('siva', 'kaya', 'beton', 'parca')): S.paste(Image.open(O + a + '.png').convert('RGB').resize((1024, 1024), Image.LANCZOS), (0, i * 1024))
S.save(D + 'ku_dizi.png')
