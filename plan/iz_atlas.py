"""Ayak izi yükseklik haritası (yer izleri): 8 hücre, hücre 256x512 = 0.42 x 0.84 m, ileri = yukarı, sol ayak (sağ ayak oyunda aynalanır).
R yükseklik (0.5 = zemin, altı çukur, üstü kenar kabartısı), G ince parça / buz tanesi, B etki alanı. -> godot/assets/fx/iz/iz_atlas.png
0 kar yürüme  1 kum yürüme  2 çamur  3 çimen (yatmış ot)  4 pati  5 toynak  6 kar koşu  7 kum koşu"""
import numpy as np, scipy.ndimage as nd
from PIL import Image
K = 'D:/Naruto 3D Game/'; S = 2; W, H = 256 * S, 512 * S; px = .42 / W; X, Y = np.meshgrid((np.arange(W) + .5) * px - .21, (np.arange(H) + .5) * px - .42)
def gur(o, s, k=3):
    r = np.random.default_rng(s); t = np.zeros((H, W)); a = 1.; top = 0
    for i in range(k): t += a * nd.zoom(r.random((int(H * px / o * 2 ** i) + 3, int(W * px / o * 2 ** i) + 3)), 1, order=1)[None][0][:1, :1] * 0 if False else a * nd.map_coordinates(r.random((int(.84 / o * 2 ** i) + 4, int(.42 / o * 2 ** i) + 4)), [(Y + .42) / o * 2 ** i + 1, (X + .21) / o * 2 ** i + 1], order=3, mode='nearest'); top += a; a *= .5
    return np.clip(t / top, 0, 1)
def kaynas(L, k):   # yumuşak birleşim (uzaklık alanı)
    d = L[0]
    for e in L[1:]: h = np.clip(.5 + .5 * (e - d) / k, 0, 1); d = e * (1 - h) + d * h - k * h * (1 - h)
    return d
c = lambda x, y, r, e=1.: np.hypot((X - x), (Y - y) / e) - r
def sandalet(): return kaynas([c(-.004, .098, .036), c(-.010, .05, .031), c(-.008, .0, .034), c(-.002, -.048, .046), c(.004, -.092, .043)], .03)
TOES = [(.030, -.141, .0168), (.007, -.150, .0115), (-.0115, -.143, .0108), (-.028, -.131, .0098), (-.0415, -.115, .0088)]
def ayak(k=.006): return kaynas([sandalet()] + [c(x, y, r, 1.25) for x, y, r in TOES], k)
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def kar(tohum, kos):
    n = gur(.05, tohum); n2 = gur(.014, tohum + 5); d = sandalet() if kos else ayak(.01); d = d + (n - .5) * .022 + (n2 - .5) * .008
    cek = np.maximum(np.abs(X + .004) - .036, np.maximum(Y - (.26 if kos else .19), -(Y - .05))) + (n - .5) * .03   # bacağın girerken sürüdüğü topuk oluğu
    uc = np.maximum(np.abs(X - .002) - .034, np.maximum(-(Y + (.27 if kos else .20)), Y + .08)) + (n - .5) * .03    # çıkarken açılan burun oluğu
    cuk = 1 - ss(-.012, .006, d); og = (1 - ss(-.014, .012, cek)) * ss(.27 if kos else .2, .09, Y); on = (1 - ss(-.014, .012, uc)) * ss(-.28 if kos else -.21, -.11, Y)
    h = -np.maximum(cuk * (.86 + .14 * n2), np.maximum(og * .8, on * .72)); taban = sandalet(); h += cuk * .10 * ss(-.03, -.005, taban)   # tabanın ortası daha derin
    dd = nd.distance_transform_edt(h > -.12) * px; yig = np.exp(-(dd / .022) ** 2) * ss(-.12, .0, h); parca = ss(.52, .72, gur(.02, tohum + 9, 2)) * np.exp(-(dd / .05) ** 2)
    arka = ss(.05, .3, Y) if kos else ss(.0, .3, Y) * .4; h += (yig * (.16 + .3 * n) + parca * (.12 + (.30 if kos else .08) * arka)) * (dd > 0); return h, np.clip(np.exp(-(dd / .075) ** 2) * 1.25, 0, 1), n2
def kum(tohum, kos):
    n = gur(.06, tohum); d = sandalet() + (n - .5) * .016; t = np.minimum(d, kaynas([c(x, y, r * 1.12, 1.3) for x, y, r in TOES], .012) + .004); h = -(1 - ss(-.026, .014, t)) * (.72 + .28 * ss(.02, .1, np.hypot(X, Y + .05)) + .16 * ss(.03, .12, Y))
    if kos: h -= .35 * (1 - ss(-.02, .02, np.maximum(np.abs(X) - .03, np.abs(Y - .17) - .07) + (n - .5) * .03)) * (h > -.6)
    dd = nd.distance_transform_edt(h > -.1) * px; h += np.exp(-((dd - .012) / .022) ** 2) * (h > -.1) * (.20 + .22 * n) * (1 + (.8 if kos else .35) * ss(-.02, .2, Y)); h = nd.gaussian_filter(h, 2.2 * S); return h, np.clip(np.exp(-(dd / .07) ** 2) * 1.2, 0, 1), gur(.006, tohum + 3, 2)
def camur(tohum):
    n = gur(.05, tohum); d = sandalet() + (n - .5) * .008; h = -(1 - ss(-.007, .003, d)); dis = np.sin((Y + .3 * X * X * 8) / .0175 * np.pi) * ss(-.006, -.013, d); h += .16 * np.clip(dis * 1.6, -1, 1) * (np.abs(Y) < .13); h += .5 * ss(.0, .004, .006 - np.abs(np.abs(X) + .001 - .012) ) * (np.abs(Y - .07) < .02) * 0
    for x, y, r in TOES: h = np.minimum(h, -(1 - ss(-.004, .004, c(x, y, r, 1.2))) * .75)
    dd = nd.distance_transform_edt(h > -.15) * px; h += np.exp(-((dd - .007) / .011) ** 2) * (h > -.15) * (.35 + .55 * n); return nd.gaussian_filter(h, 1.2 * S), np.clip(np.exp(-(dd / .045) ** 2) * 1.2, 0, 1), n
def cimen(tohum):   # yatmış ot: çukur değil, ileri doğru taranmış koyu / açık çizgiler
    r = np.random.default_rng(tohum); t = np.zeros((H, W)); d = sandalet() + (gur(.04, tohum) - .5) * .02
    for _ in range(420):
        x, y = r.uniform(-.075, .075), r.uniform(-.17, .15); a = r.normal(0, .35) + x * 3; u = r.uniform(.03, .075); l = (X - x) * np.sin(a) - (Y - y) * np.cos(a); e = np.abs((X - x) * np.cos(a) + (Y - y) * np.sin(a)); m = (l > 0) & (l < u) & (e < .0032 * (1 - l / u) + .0006); t[m] = r.choice((-.75, -.55, -.35, .35, .5))
    al = 1 - ss(-.012, .02, d); return t * al - .22 * al, np.clip(al, 0, 1), t * 0 + .5
def pati(tohum):
    n = gur(.05, tohum); L = [c(0, .045, .058, .85), c(-.036, .078, .034), c(.036, .078, .034)]; d = kaynas(L, .03)
    for x, y in ((-.082, -.045), (-.031, -.105), (.031, -.105), (.082, -.045)): d = np.minimum(d, np.hypot((X - x) / .72, Y - y) - .036); d = np.minimum(d, np.hypot((X - x * 1.03) / .4, Y - y + .055) - .013)
    d = d + (n - .5) * .012; h = -(1 - ss(-.016, .010, d)); dd = nd.distance_transform_edt(h > -.12) * px; h += np.exp(-((dd - .008) / .018) ** 2) * (h > -.12) * (.2 + .25 * n); return nd.gaussian_filter(h, 1.5 * S), np.clip(np.exp(-(dd / .05) ** 2) * 1.2, 0, 1), n
def toynak(tohum):
    n = gur(.05, tohum); d = np.minimum(np.maximum(np.hypot((X + .046) / .5, (Y + .0) / 1.25) - .1, X + .010), np.maximum(np.hypot((X - .046) / .5, Y / 1.25) - .1, -(X - .010))) + (n - .5) * .008; h = -(1 - ss(-.014, .006, d)); dd = nd.distance_transform_edt(h > -.12) * px; h += np.exp(-((dd - .008) / .02) ** 2) * (h > -.12) * (.25 + .3 * n); return nd.gaussian_filter(h, 1.5 * S), np.clip(np.exp(-(dd / .05) ** 2) * 1.2, 0, 1), n
A = np.zeros((1024, 1024, 3), 'u1')
for i, (h, m, g) in enumerate((kar(1, 0), kum(2, 0), camur(3), cimen(4), pati(5), toynak(6), kar(7, 1), kum(8, 1))):
    ke = ss(.0, .025, .21 - np.abs(X)) * ss(.0, .03, .42 - np.abs(Y)); h = h * ke; m = m * ke; k = np.stack([np.clip(.5 + h * .5, 0, 1), g, m], -1); k = k.reshape(512, S, 256, S, 3).mean((1, 3)); r, s = divmod(i, 4); A[r * 512:r * 512 + 512, s * 256:s * 256 + 256] = (k * 255 + .5).astype('u1')
Image.fromarray(A).save(K + 'godot/assets/fx/iz/iz_atlas.png'); Image.fromarray(A[..., 0]).save(K + '_tmp/iz/yukseklik.png'); print('tamam')
