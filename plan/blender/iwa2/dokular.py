"""Iwagakure dokulari: firca tonlu yontma tas siva, dikdortgen kirmizi kiremit (kaya), katmanli kaya yuzeyi (beton). Leke / catlak yok."""
import numpy as np, os
from PIL import Image
N = 1024; U = os.path.dirname(os.path.abspath(__file__)); O = U + '/tex/'; r = np.random.default_rng(8); Y, X = np.mgrid[0:N, 0:N]


def gur(a, b, s):
    g = np.pad(np.random.default_rng(s).random((a, b)).astype(np.float32), 3, mode='wrap'); im = Image.fromarray(g).resize(((b + 6) * N // b, (a + 6) * N // a), Image.BICUBIC); y, x = 3 * N // a, 3 * N // b; return np.asarray(im)[y:y + N, x:x + N]


def yaz(ad, v, ren=(1, 1, 1)): Image.fromarray((np.clip(v[..., None] * np.array(ren), 0, 1) * 255).astype('uint8')).save(O + ad + '.png')


bas = lambda v, n: np.round(v * n) / n * .6 + v * .4
v = bas(gur(5, 6, 1) * .5 + gur(14, 18, 2) * .3 + gur(40, 26, 3) * .2, 8); yaz('siva', .9 + .17 * (v - .5), (1, .985, .955))
v = bas(gur(26, 4, 4) * .45 + gur(8, 9, 5) * .35 + gur(60, 14, 6) * .2, 7); yaz('beton', .86 + .28 * (v - .5), (1, .99, .97))
H = N // 24; W = N // 36; s = Y // H; xx = (X + (s % 2) * W // 2) % W; t = r.uniform(.86, 1.05, (25, 40))[s % 24, ((X + (s % 2) * W // 2) // W) % 36]; y = (Y % H) / H; v = t * (.9 + .12 * y) * np.where((xx < 2) | (xx > W - 2), .78, 1) * np.where(y < .1, .62, 1); yaz('kaya', v)
D = 'D:/Naruto 3D Game/godot/assets/world_bl/iwa2/'; os.makedirs(D, exist_ok=True); S = Image.new('RGB', (1024, 4096))
for i, a in enumerate(('siva', 'kaya', 'beton', 'parca')): S.paste(Image.open(O + a + '.png').convert('RGB').resize((1024, 1024), Image.LANCZOS), (0, i * 1024))
S.save(D + 'iw_dizi.png')
