"""Daglar Mezarligi dokulari (kaynak: Mountain_Graveyard.png): dm_kemik fildisi-gri kemik (ince catlak, sicak lekeler), dm_yosun koyu yosun,
dm_sarmasik yesil halat, dm_karanlik oyuk, dm_kaya oker kaya, dm_ahsap eski maden ahsabi.  python plan/blender/assets/_dm_doku.py"""
import numpy as np, scipy.ndimage as nd
from PIL import Image, ImageFilter
D = 'D:/Naruto 3D Game/_tmp/assets/tex/'; R = np.random.default_rng(61); n = 1024
def gur(sx, sy):
    a = R.random((max(2, int(n / sy)), max(2, int(n / sx)))); a = np.pad(a, 2, mode='wrap'); y, x = np.mgrid[0:n, 0:n]
    return nd.map_coordinates(a, [y / n * (a.shape[0] - 4) + 2, x / n * (a.shape[1] - 4) + 2], order=3)
def ton(a, c0, c1, c2, e0=.42, e1=.58):
    c = np.array(c1, float) * np.ones((n, n, 1)); c += np.clip((a - e1) / .12, 0, 1)[..., None] * (np.array(c2, float) - c); c += np.clip((e0 - a) / .12, 0, 1)[..., None] * (np.array(c0, float) - c); return c
def kaydet(c, ad, blur=.5): Image.fromarray(np.asarray(c).clip(0, 255).astype('u1')).filter(ImageFilter.GaussianBlur(blur)).save(D + ad + '.png')
a = gur(60, 300) * .6 + gur(20, 80) * .4; c = ton(a, (176, 172, 152), (204, 200, 180), (222, 220, 204)); c *= (1 - (np.clip((gur(8, 120) - .7) / .06, 0, 1) * .18))[..., None]; kaydet(c, 'dm_kemik')
kaydet(ton(gur(60, 60) * .6 + gur(14, 14) * .4, (52, 82, 40), (74, 108, 50), (102, 134, 62)), 'dm_yosun')
kaydet(ton(gur(20, 200), (62, 100, 42), (84, 126, 52), (112, 150, 66)), 'dm_sarmasik')
kaydet(np.array([24, 22, 20.]) * np.ones((n, n, 1)) * (1 + (gur(30, 30) - .5) * .2)[..., None], 'dm_karanlik')
kaydet(ton(gur(160, 160) * .6 + gur(40, 40) * .4, (140, 116, 76), (170, 144, 98), (196, 172, 124)), 'dm_kaya')
kaydet(ton(gur(300, 8), (76, 56, 38), (98, 74, 50), (120, 94, 66)), 'dm_ahsap')
print('OK')
