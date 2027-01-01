"""Crashing Waves dokulari (kaynak: Storm sahne arka plani): cw_kaya soluk pembe-mor tabakali kaya, cw_islak koyu islak kaya (yosun yesili ton),
cw_tuz beyazimsi tuz / midye bandi, cw_ot kiyi otu.  python _cw_doku.py"""
import numpy as np, scipy.ndimage as nd
from PIL import Image, ImageFilter
D = 'D:/Naruto 3D Game/_tmp/assets/tex/'; R = np.random.default_rng(81); n = 1024
def gur(sx, sy):
    a = R.random((max(2, int(n / sy)), max(2, int(n / sx)))); a = np.pad(a, 2, mode='wrap'); y, x = np.mgrid[0:n, 0:n]
    return nd.map_coordinates(a, [y / n * (a.shape[0] - 4) + 2, x / n * (a.shape[1] - 4) + 2], order=3)
def ton(a, c0, c1, c2, e0=.42, e1=.58):
    c = np.array(c1, float) * np.ones((n, n, 1)); c += np.clip((a - e1) / .12, 0, 1)[..., None] * (np.array(c2, float) - c); c += np.clip((e0 - a) / .12, 0, 1)[..., None] * (np.array(c0, float) - c); return c
def kaydet(c, ad, blur=.5): Image.fromarray(np.asarray(c).clip(0, 255).astype('u1')).filter(ImageFilter.GaussianBlur(blur)).save(D + ad + '.png')
c = ton(gur(200, 120) * .6 + gur(40, 30) * .4, (150, 128, 140), (178, 156, 164), (204, 186, 186)); kat = np.clip((gur(600, 60) - .55) / .1, 0, 1)[..., None]; c = c * (1 - kat * .12); kaydet(c, 'cw_kaya')
kaydet(ton(gur(80, 80) * .6 + gur(16, 16) * .4, (52, 58, 58), (68, 76, 72), (88, 98, 86)), 'cw_islak')
c = ton(gur(40, 40), (176, 176, 168), (206, 204, 196), (228, 228, 222)); b = gur(10, 10) > .68; c[b] = c[b] * .7; kaydet(c, 'cw_tuz')
kaydet(ton(gur(30, 30) * .6 + gur(8, 8) * .4, (84, 118, 60), (104, 140, 70), (132, 164, 86)), 'cw_ot')
print('OK')
