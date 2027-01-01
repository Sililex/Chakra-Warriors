"""Olu Agac Ormani dokulari (kaynak: Storm Rev "Forest of Dead Trees" sahnesi, _tmp/kopru/vid/olu.jpg):
oo_kabuk: gri-leylak kabuk, dikey derin yariklar, acik kabuk sirtlari; alt kisim nemli koyu (u = cevre, bir doku = 8 m; v = boy, bir doku = 8 m)
oo_yosun: yeşil-zeytin yosun (kabuk uzerinde dikey akan seritler); oo_kesik: kirik / kesik acik odun (lifler + halkalar); oo_tas: yosunlu gri kaya.
python plan/blender/assets/_oo_doku.py"""
import numpy as np, scipy.ndimage as nd
from PIL import Image, ImageDraw, ImageFilter
D = 'D:/Naruto 3D Game/_tmp/assets/tex/'; R = np.random.default_rng(21); n = 1024


def gur(sx, sy):
    a = R.random((max(2, int(n / sy)), max(2, int(n / sx)))); a = np.pad(a, 2, mode='wrap'); y, x = np.mgrid[0:n, 0:n]
    return nd.map_coordinates(a, [y / n * (a.shape[0] - 4) + 2, x / n * (a.shape[1] - 4) + 2], order=3)


# kabuk: dikey sirtlar (u boyunca dalga) + derin koyu yariklar; leylak-gri ana ton, acik sirtlar, sicak gri lekeler (dusuk genlik)
base = np.array([134, 130, 134.]); acik = np.array([168, 164, 166.]); koyu = np.array([88, 84, 92.])
s = gur(26, 300) * .7 + gur(9, 120) * .3   # dikey sirt deseni
c = base * np.ones((n, n, 1))
c += np.clip((s - .55) / .15, 0, 1)[..., None] * (acik - c) * .4
c += np.clip((.4 - s) / .1, 0, 1)[..., None] * (koyu - c) * .45
c += np.clip((gur(200, 200) - .55) / .2, 0, 1)[..., None] * (np.array([140, 128, 118.]) - c) * .25
c *= (1 + (gur(6, 14) - .5) * .08)[..., None]
im = Image.fromarray(c.clip(0, 255).astype('u1')); d = ImageDraw.Draw(im)
for _ in range(14):   # derin uzun yariklar
    x0, y0 = R.uniform(0, n), R.uniform(0, n); P = [(x0, y0)]
    for _ in range(R.integers(5, 12)): x0 += R.uniform(-4, 4); y0 += R.uniform(20, 50); P.append((x0, y0))
    d.line(P, fill=(80, 76, 84), width=2)
im.filter(ImageFilter.GaussianBlur(.6)).save(D + 'oo_kabuk.png')
# yosun
a = gur(90, 160) * .6 + gur(20, 40) * .4; c = np.array([92, 118, 58.]) * np.ones((n, n, 1)); c += np.clip((a - .5) / .2, 0, 1)[..., None] * (np.array([128, 146, 72.]) - c) * .6
c += np.clip((.4 - a) / .15, 0, 1)[..., None] * (np.array([64, 86, 46.]) - c) * .5; c *= (1 + (gur(5, 5) - .5) * .1)[..., None]
Image.fromarray(c.clip(0, 255).astype('u1')).save(D + 'oo_yosun.png')
# kesik odun: u boyunca lif, acik kirli krem
g = gur(300, 6) * .6 + gur(90, 3) * .4; c = np.array([176, 156, 124.]) * np.ones((n, n, 1)); c += np.clip((g - .55) / .06, 0, 1)[..., None] * (np.array([140, 118, 92.]) - c) * .6
c *= (1 + (gur(200, 200) - .5) * .15)[..., None]; Image.fromarray(c.clip(0, 255).astype('u1')).save(D + 'oo_kesik.png')
# tas: soguk gri, yumusak lekeler; ust tarafa yosun malzemesi ayri atanir
a = gur(220, 220) * .6 + gur(50, 50) * .4; c = np.array([132, 134, 140.]) * np.ones((n, n, 1)); c += np.clip((a - .52) / .2, 0, 1)[..., None] * (np.array([160, 160, 164.]) - c) * .4
c += np.clip((.42 - a) / .15, 0, 1)[..., None] * (np.array([96, 98, 108.]) - c) * .4; c *= (1 + (gur(7, 7) - .5) * .07)[..., None]
Image.fromarray(c.clip(0, 255).astype('u1')).filter(ImageFilter.GaussianBlur(.5)).save(D + 'oo_tas.png')
print('OK')
