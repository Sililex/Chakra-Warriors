"""Hakikat Selalesi dokulari (kaynak: FallsofTruth.png): hs_kaya acik gri-bej iri bloklar (koyu gri catlak lekeler, sari-yesil isik),
hs_yosun tepe yosunu, hs_kok koyu zeytin kok, hs_havuz koyu yesil-mavi su yuzeyi, hs_tas kenar tasi, hs_karanlik oyuk, hs_su beyaz-mavi akan su
python plan/blender/assets/_hs_doku.py"""
import numpy as np, scipy.ndimage as nd
from PIL import Image, ImageFilter
D = 'D:/Naruto 3D Game/_tmp/assets/tex/'; R = np.random.default_rng(51); n = 1024


def gur(sx, sy):
    a = R.random((max(2, int(n / sy)), max(2, int(n / sx)))); a = np.pad(a, 2, mode='wrap'); y, x = np.mgrid[0:n, 0:n]
    return nd.map_coordinates(a, [y / n * (a.shape[0] - 4) + 2, x / n * (a.shape[1] - 4) + 2], order=3)


def ton(a, c0, c1, c2, e0=.42, e1=.58):
    c = np.array(c1, float) * np.ones((n, n, 1))
    c += np.clip((a - e1) / .12, 0, 1)[..., None] * (np.array(c2, float) - c)
    c += np.clip((e0 - a) / .12, 0, 1)[..., None] * (np.array(c0, float) - c)
    return c


def kaydet(c, ad, blur=.5):
    Image.fromarray(np.asarray(c).clip(0, 255).astype('u1')).filter(ImageFilter.GaussianBlur(blur)).save(D + ad + '.png')


# kaya: iri blok lekeleri (anime: acik bej-gri yuzey, koyu gri kopuk lekeler), bloklar arasi koyu cizgi
a = gur(260, 200) * .7 + gur(80, 60) * .3; c = ton(a, (160, 158, 140), (186, 184, 160), (206, 202, 170))
k = gur(90, 60); m_ = (np.clip((k - .7) / .05, 0, 1) * .35)[..., None]; c = c * (1 - m_) + np.array([110, 112, 106.]) * m_
y, x = np.mgrid[0:n, 0:n]; ciz = ((np.abs(((y / n * 7 + gur(300, 300) * .5) % 1) - .5) < .012) | (np.abs(((x / n * 5 + gur(300, 300) * .6) % 1) - .5) < .01))
c[ciz] *= .72; kaydet(c, 'hs_kaya')
kaydet(ton(gur(60, 60) * .6 + gur(14, 14) * .4, (60, 94, 44), (86, 124, 54), (118, 150, 70)), 'hs_yosun')
kaydet(ton(gur(20, 200), (70, 74, 42), (92, 96, 54), (116, 118, 70)), 'hs_kok')
kaydet(ton(gur(200, 200) * .7 + gur(40, 40) * .3, (40, 78, 80), (56, 98, 100), (84, 128, 128)), 'hs_havuz')
kaydet(ton(gur(90, 90), (118, 118, 108), (146, 146, 134), (170, 170, 158)), 'hs_tas')
kaydet(np.array([22, 24, 26.]) * np.ones((n, n, 1)) * (1 + (gur(30, 30) - .5) * .2)[..., None], 'hs_karanlik')
a = gur(40, 500) * .7 + gur(12, 120) * .3; kaydet(ton(a, (170, 200, 220), (210, 228, 240), (244, 250, 252)), 'hs_su', .8)
print('OK')
