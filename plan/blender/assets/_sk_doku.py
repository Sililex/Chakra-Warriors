"""Samuray Koprusu boyali dokulari (refs/places/samuray_koprusu): duzensiz tas orgu, balik sirti kazinmis kule tasi, doseme, levha.
python plan/blender/assets/_sk_doku.py -> _tmp/assets/tex/sk_*.png"""
import numpy as np, scipy.ndimage as nd, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D = 'D:/Naruto 3D Game/_tmp/assets/tex/'; R = np.random.default_rng(11)
def gur(n, s, sy=1.):
    a = R.random((max(2, int(n / s / sy)), max(2, int(n / s)))); a = np.pad(a, 2, mode='wrap'); y, x = np.mgrid[0:n, 0:n]; return nd.map_coordinates(a, [y / n * (a.shape[0] - 4) + 2, x / n * (a.shape[1] - 4) + 2], order=3).astype('f4')
ANA = np.array([124, 152, 158]); KOYU = (46, 64, 72); ACIK = (172, 196, 198)
def bitir(im, ad, leke=.05):
    c = np.asarray(im.filter(ImageFilter.GaussianBlur(.7))).astype('f4'); n = c.shape[0]; a = gur(n, 220) * .6 + gur(n, 60, 2.6) * .4; c *= (1 - leke * np.clip((a - .5) / .04, 0, 1) * .7 - leke * np.clip((a - .62) / .04, 0, 1))[..., None]; y = np.clip((gur(n, 130) - .80) / .03, 0, 1)[..., None] * .22; c = c * (1 - y) + np.array([112, 134, 104], 'f4') * y   # su lekesi + yosun
    Image.fromarray(c.clip(0, 255).astype('u1')).save(D + ad + '.png')
def orgu(ad, sira, en, renk, n=2048):   # sirali ama boyu duzensiz bloklar; kenarlari firca gibi oynak
    im = Image.new('RGB', (n, n), KOYU); d = ImageDraw.Draw(im); h = n / sira
    for j in range(sira):
        k = [0.]; 
        while k[-1] < n - en * 1.3: k.append(k[-1] + R.uniform(en * .55, en * 1.45))
        o = R.uniform(0, en); k.append(n)
        for a, b in zip(k, k[1:]):
            f = 1 + R.uniform(-.06, .06) + (R.random() < .06) * -.10; c = tuple(int(v * f + R.uniform(-3, 3)) for v in renk); g = 4.5; e = lambda: R.uniform(-6, 6)
            for s in (0, -n):
                P = [(a + o + g + e() + s, j * h + g + e()), (b + o - g + e() + s, j * h + g + e()), (b + o - g + e() + s, (j + 1) * h - g + e()), (a + o + g + e() + s, (j + 1) * h - g + e())]
                d.polygon(P, fill=c); d.line([P[3], P[0], P[1]], fill=ACIK, width=3); d.line([P[1], P[2], P[3]], fill=tuple(int(v * .74) for v in c), width=4)
                if R.random() < .16: q = P[R.integers(0, 4)]; m = ((P[0][0] + P[2][0]) / 2, (P[0][1] + P[2][1]) / 2); d.line([q, (q[0] * .55 + m[0] * .45 + e() * 4, q[1] * .55 + m[1] * .45 + e() * 4), m], fill=KOYU, width=2)
    bitir(im, ad)
orgu('sk_duvar', 13, 250, ANA); orgu('sk_doseme', 8, 300, (150, 168, 166))
# kule: dikey derzli buyuk taslara kazinmis kalin kavisli cizgiler (animedeki kirik zikzak)
n = 1024; im = Image.new('RGB', (n, n), tuple(ANA)); d = ImageDraw.Draw(im); g = 256
def oyma(P, k): d.line([(x + 3, y + 6) for x, y in P], fill=ACIK, width=k // 2, joint='curve'); d.line(P, fill=KOYU, width=k, joint='curve')
for j in range(4):
    for i in range(4):
        x, y = i * g, j * g; yon = 1 if (i + j) % 2 else -1; f = R.uniform(.95, 1.05); d.rectangle([x, y, x + g, y + g], fill=tuple(int(v * f) for v in ANA)); q = lambda u, v: (x + (u if yon > 0 else 1 - u) * g, y + v * g)
        for k in range(3): v = .16 + k * .31; oyma([q(.04, v), q(.50, v + .20 + R.uniform(-.03, .03)), q(.93, v - .06)] if v < .75 else [q(.04, v), q(.5, v + .12)], 13)
        if R.random() < .45: oyma([q(.55 + .3 * math.cos(t), .5 + .3 * math.sin(t)) for t in np.linspace(.3, 3.4, 12)], 10)
        if R.random() < .6: oyma([q(.97, .02), q(.97, .98)], 7)
bitir(im, 'sk_kule', .10)
F = 'C:/Windows/Fonts/yumindb.ttf'
import os
F = F if os.path.exists(F) else 'C:/Windows/Fonts/YuGothB.ttc'; im = Image.new('RGB', (512, 512), tuple(int(v * .95) for v in ANA)); d = ImageDraw.Draw(im); d.text((263, 263), '侍', font=ImageFont.truetype(F, 400), fill=ACIK, anchor='mm'); d.text((256, 256), '侍', font=ImageFont.truetype(F, 400), fill=(34, 46, 52), anchor='mm'); im.save(D + 'sk_yazi.png'); print('DOKU_OK')
