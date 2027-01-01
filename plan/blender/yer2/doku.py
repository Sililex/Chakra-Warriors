"""Kodla yerlesen mekan / oda parcalarinin boyali doku dizisi (gri, ortalama .5; renk koseden gelir). 8 kat: 0 siva 1 tahta 2 tas orgu 3 kumas 4 metal 5 kiremit 6 kaya 7 yosun-yaprak. Catlak, pas, leke yok."""
import numpy as np
from PIL import Image
N = 512; Y, X = np.mgrid[0:N, 0:N]; pi = np.pi


def gur(a, b, s):
    g = np.pad(np.random.default_rng(s).random((a, b)).astype(np.float32), 3, mode='wrap'); im = Image.fromarray(g).resize(((b + 6) * N // b, (a + 6) * N // a), Image.BICUBIC); y, x = 3 * N // a, 3 * N // b
    return np.asarray(im)[y:y + N, x:x + N]


bas = lambda v, n, k=.6: np.round(v * n) / n * k + v * (1 - k)
r = np.random.default_rng(5); K = []
v = bas(gur(4, 5, 1) * .5 + gur(12, 14, 2) * .3 + gur(40, 12, 3) * .2, 6); K.append(1 + .16 * (v - .5))
# tahta: 4 kalas, boyuna (Y) damar, ek yerleri kaydirmali
W = N // 4; s = X // W; ton = np.array([.93, 1.05, .98, 1.1])[s]; d = np.stack([gur(3, 22, 20 + i) for i in range(4)])[s, Y, X]; g2 = gur(5, 60, 31); v = ton * (1 + .2 * (bas(d, 5) - .5) + .1 * (bas(g2, 3) - .5))
ek = (Y + s * 197) % N; v = v * np.where(X % W < 5, .58, 1) * np.where((X % W >= 5) & (X % W < 9), 1.12, 1) * np.where(ek < 4, .62, 1); K.append(v)
# tas orgu: 4 sira, sirali kaydirma, yumusak kenar
H = N // 4; s = Y // H; W = np.array([N // 2, N // 3 + 1, N // 2, N // 3 + 1])[s]; xx = (X + s * 91) % N; q = xx // W; t = r.uniform(.86, 1.12, (4, 4))[s, np.minimum(q, 3)]; ex = np.minimum(xx % W, W - xx % W); ey = np.minimum(Y % H, H - Y % H); e = np.minimum(ex, ey) + 5 * (gur(20, 20, 8) - .5)
v = t * (1 + .16 * (bas(gur(9, 9, 9), 5) - .5)) * np.clip(.6 + e / 12, .6, 1.) * np.where((ey < 14) & (Y % H < 14) & (e > 5), 1.08, 1); K.append(v)
v = 1 + .07 * np.sin(X * 2 * pi / 8) * np.sin(Y * 2 * pi / 8) + .14 * (bas(gur(3, 7, 11), 5) - .5); K.append(v)
v = 1 + .2 * (bas(gur(2, 36, 12), 4) - .5) + .12 * (gur(4, 4, 13) - .5); K.append(v)
H, W = N // 8, N // 8; s = Y // H; xx = X % W; t = r.uniform(.88, 1.1, (8, 8))[s, X // W]; v = t * (.8 + .28 * np.sin(pi * xx / W)) * np.where(Y % H > H - 8, .58, 1) * np.where(Y % H < 5, 1.12, 1) * np.where(xx < 4, .66, 1); K.append(v)
kt = gur(7, 2, 14) * .6 + gur(16, 3, 15) * .25 + gur(14, 14, 16) * .15; K.append(1 + .42 * (bas(kt, 6, .75) - .5) + .12 * (bas(gur(5, 18, 17), 4) - .5))
v = gur(16, 16, 18) * .5 + gur(34, 34, 19) * .5; K.append(1 + .5 * (bas(v, 4, .8) - .5))
S = np.concatenate([np.clip(k / k.mean() * .5, 0, 1) for k in K]); Image.fromarray((S * 255).astype('uint8')).convert('RGB').save('D:/Naruto 3D Game/godot/assets/world_bl/yer2/yer_dizi.png')
