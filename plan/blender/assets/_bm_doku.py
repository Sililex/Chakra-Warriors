"""Bes Muhur kanyonu dokulari (Storm 3/Rev "Five-Seal Barrier Cliff" + anime Five-Seal_Barrier.PNG ortak tasarimi):
bm_kaya: soluk haki-gri sutunlu kaya, sutun aralari koyu catlak, yer yer kizil-kahve (animedeki kaya), alt kisim nemli koyu, ustte yosun;
bm_kum: kubbe kayalarin kumlu sari tasi; bm_ahsap: boyasiz eskimis tahta (torii, cit). python plan/blender/assets/_bm_doku.py"""
import numpy as np, scipy.ndimage as nd
from PIL import Image, ImageDraw, ImageFilter
D = 'D:/Naruto 3D Game/_tmp/assets/tex/'; R = np.random.default_rng(11); n = 1024
def gur(sx, sy):
    a = R.random((max(2, int(n / sy)), max(2, int(n / sx)))); a = np.pad(a, 2, mode='wrap'); y, x = np.mgrid[0:n, 0:n]
    return nd.map_coordinates(a, [y / n * (a.shape[0] - 4) + 2, x / n * (a.shape[1] - 4) + 2], order=3)
y, x = np.mgrid[0:n, 0:n] / n
# kaya: u = yatay (bir doku = 12 m), v = yukseklik (bir doku = 12 m; v 0 alt). Dikey sutun izleri, ince yatay tabaka, dusuk genlikli lekeler
a = gur(300, 300) * .6 + gur(90, 90) * .4; c = np.array([150, 144, 106.]) * np.ones((n, n, 1))
c += np.clip((a - .54) / .16, 0, 1)[..., None] * (np.array([146, 122, 100.]) - c) * .25          # kizil-kahve damarlar (anime)
c += np.clip((.44 - a) / .16, 0, 1)[..., None] * (np.array([172, 166, 128.]) - c) * .3           # acik yuzler
s = gur(14, 400); c *= (1 + (s - .5) * .10)[..., None]                                             # dikey sutun izleri
b = gur(400, 22); c *= (1 + (b - .5) * .03)[..., None]                                             # tabakalar
c *= (1 + (gur(7, 9) - .5) * .07)[..., None]
im = Image.fromarray(c.clip(0, 255).astype('u1')); d = ImageDraw.Draw(im)
for _ in range(26):   # dikey catlaklar
    x0, y0 = R.uniform(0, n), R.uniform(0, n); P = [(x0, y0)]
    for _ in range(R.integers(4, 9)): x0 += R.uniform(-6, 6); y0 += R.uniform(14, 40); P.append((x0, y0))
    d.line([(u + 2, v) for u, v in P], fill=(170, 164, 128), width=1); d.line(P, fill=(92, 86, 62), width=2)
for _ in range(14):   # yatay ince catlak
    x0, y0 = R.uniform(0, n), R.uniform(0, n); d.line([(x0, y0), (x0 + R.uniform(40, 140), y0 + R.uniform(-6, 6))], fill=(118, 112, 86), width=2)
im = np.asarray(im.filter(ImageFilter.GaussianBlur(.7))).astype(float)
Image.fromarray(im.clip(0, 255).astype('u1')).save(D + 'bm_kaya.png')
# kum: kubbe kaya, yumusak yatay bantlar
a = gur(200, 200) * .7 + gur(60, 60) * .3; c = np.array([198, 172, 116.]) * np.ones((n, n, 1)); c += np.clip((a - .52) / .2, 0, 1)[..., None] * (np.array([184, 158, 106.]) - c) * .3
c *= (1 + (gur(500, 30) - .5) * .10)[..., None]; c *= (1 + (gur(8, 8) - .5) * .06)[..., None]; Image.fromarray(c.clip(0, 255).astype('u1')).filter(ImageFilter.GaussianBlur(.6)).save(D + 'bm_kum.png')
# ahsap: u boyunca damar (u = uzunluk)
g = gur(260, 10) * .6 + gur(80, 4) * .4; c = np.array([116, 92, 66.]) * np.ones((n, n, 1)); c += np.clip((g - .55) / .04, 0, 1)[..., None] * (np.array([86, 66, 48.]) - c) * .55; c += np.clip((.40 - g) / .04, 0, 1)[..., None] * (np.array([140, 116, 86.]) - c) * .6
c *= (1 + (gur(300, 300) - .5) * .18)[..., None]; Image.fromarray(c.clip(0, 255).astype('u1')).save(D + 'bm_ahsap.png')
# yosun: basamak ustleri
a = gur(120, 120) * .6 + gur(30, 30) * .4; c = np.array([96, 118, 64.]) * np.ones((n, n, 1)); c += np.clip((a - .5) / .2, 0, 1)[..., None] * (np.array([120, 136, 76.]) - c) * .5; c *= (1 + (gur(6, 6) - .5) * .12)[..., None]
Image.fromarray(c.clip(0, 255).astype('u1')).save(D + 'bm_yosun.png')
print('OK')
