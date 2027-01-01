"""Kirigakure dokulari: duzgun kesme tas orgu (siva) + kiremit sirasi (kaya). Catlak / pas yok; taslar ton ton, firca izli."""
import numpy as np, os
from PIL import Image, ImageFilter
N = 1024; O = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tex'); r = np.random.default_rng(5); Y, X = np.mgrid[0:N, 0:N]


def gur(n, s):
    g = np.pad(np.random.default_rng(s).random((n, n)).astype(np.float32), 3, mode='wrap'); p = 3 * N // n; return np.asarray(Image.fromarray(g).resize(((n + 6) * N // n,) * 2, Image.BICUBIC))[p:p + N, p:p + N]


def yaz(ad, c): Image.fromarray((np.clip(c, 0, 1) * 255).astype('uint8')).save(os.path.join(O, ad + '.png'))


# tas: 8 sira (doseme 9 m), sira sira farkli tas boyu
SH = N // 8; c = np.zeros((N, N, 3), np.float32)
for s in range(8):
    n = int(r.integers(5, 8)); k = np.sort((np.arange(n) + r.uniform(-.22, .22, n)) * N / n + r.uniform(0, N / n)) % N; k = np.sort(k); i = np.searchsorted(k, X[0]) % n; t = r.uniform(.87, 1.0, n)[i]; ren = np.array([[1, .99, .96], [1, .97, .93], [.97, .99, 1.]])[r.integers(0, 3, n)][i]
    d = np.min([np.minimum((X[0] - q) % N, (q - X[0]) % N) for q in k], 0); y = np.arange(SH); e = np.minimum(np.minimum(y, SH - y)[:, None], d[None, :] + 0.); der = np.clip((e - 1.5) / 3.5, 0, 1); isik = 1 + .05 * np.clip((14 - y) / 14, 0, 1)[:, None] - .07 * np.clip((y - SH + 18) / 18, 0, 1)[:, None]
    c[s * SH:(s + 1) * SH] = (t[None, :, None] * ren[None]) * (.62 + .38 * der[..., None]) * isik[..., None]
f = gur(9, 1) * .6 + gur(34, 2) * .4; c *= (.95 + .1 * (np.round(f * 5) / 5))[..., None]; yaz('siva', np.asarray(c))
# kiremit: 32 sira yarim yuvarlak uclu (doseme 24 m)
H = N // 32; W = N // 40
sira = Y // H; xx = (X + (sira % 2) * W // 2) % W; yy = (Y % H) / H; u = np.abs(xx / W - .5) * 2; uc = .72 + .28 * np.sqrt(np.clip(1 - u ** 2, 0, 1)); rt = r.uniform(.84, 1.04, (32, 41)); t = rt[sira % 32, ((X + (sira % 2) * W // 2) // W) % 40]
v = t * np.where(yy < uc, .84 + .18 * yy, .6) * (1 - .10 * (u > .86)); v *= .95 + .1 * gur(7, 3); yaz('kaya', np.stack([v] * 3, -1))
U = os.path.dirname(os.path.abspath(__file__)); D = 'D:/Naruto 3D Game/godot/assets/world_bl/kiri2/'; os.makedirs(D, exist_ok=True)
S = Image.new('RGB', (1024, 4096)); [S.paste(Image.open(U + '/tex/' + a + '.png').convert('RGB').resize((1024, 1024), Image.LANCZOS), (0, i * 1024)) for i, a in enumerate(('siva', 'kaya', 'beton', 'parca'))]; S.save(D + 'ki_dizi.png')
