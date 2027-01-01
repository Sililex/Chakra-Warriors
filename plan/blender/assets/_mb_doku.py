"""Myoboku Dagi dokulari (kaynak: refs/places/myoboku/*, Storm Rev Myoboku sahnesi _tmp/kopru/vid/myoboku.jpg):
mb_yosun: parlak cimen-yesili kalin yosun (ince benekli, 2-3 ton); mb_yosun_k: kirmizi yosun lekeli yosun (kubbe kayalar);
mb_testi: kurbaga evi testi govdesi (zeytin-oker sivali kil, yatay sira izleri, yosun lekeleri); mb_tas: yesil-gri heykel tasi;
mb_yaprak: dev yaprak (orta damar + yan damarlar, kenari koyu yosunlu); mb_pencere: koyu pencere / ic; mb_toprak: acik toprak (havuz tabani)
python plan/blender/assets/_mb_doku.py"""
import numpy as np, scipy.ndimage as nd
from PIL import Image, ImageDraw, ImageFilter
D = 'D:/Naruto 3D Game/_tmp/assets/tex/'; R = np.random.default_rng(31); n = 1024


def gur(sx, sy):
    a = R.random((max(2, int(n / sy)), max(2, int(n / sx)))); a = np.pad(a, 2, mode='wrap'); y, x = np.mgrid[0:n, 0:n]
    return nd.map_coordinates(a, [y / n * (a.shape[0] - 4) + 2, x / n * (a.shape[1] - 4) + 2], order=3)


def ton(a, c0, c1, c2, e0=.42, e1=.58):   # 2-3 ton boyali gecis
    c = np.array(c1, float) * np.ones((n, n, 1))
    c += np.clip((a - e1) / .12, 0, 1)[..., None] * (np.array(c2, float) - c)
    c += np.clip((e0 - a) / .12, 0, 1)[..., None] * (np.array(c0, float) - c)
    return c


def kaydet(c, ad, blur=.5):
    Image.fromarray(c.clip(0, 255).astype('u1')).filter(ImageFilter.GaussianBlur(blur)).save(D + ad + '.png')


# yosun: kalin, benekli; acik yesil sirtlar, koyu cukurlar
a = gur(120, 120) * .55 + gur(30, 30) * .3 + gur(8, 8) * .15
c = ton(a, (70, 112, 40), (104, 148, 52), (146, 178, 70)); c *= (1 + (gur(4, 4) - .5) * .12)[..., None]; kaydet(c, 'mb_yosun')
# kirmizi lekeli yosun (kubbe kayalar: anime'de pas-kirmizi lekeler)
k = gur(160, 120) * .7 + gur(40, 40) * .3; m = np.clip((k - .7) / .05, 0, 1)[..., None] * .85
c2 = c * (1 - m) + np.array([168, 74, 58.]) * (1 + (gur(6, 6) - .5) * .15)[..., None] * m; kaydet(c2, 'mb_yosun_k')
# testi govdesi: oker-zeytin kil, yatay sira izleri (v boyunca), yosun lekeleri
y = np.mgrid[0:n, 0:n][0]; sira = (np.sin(y / n * np.pi * 2 * 10 + gur(200, 400) * 3) > .86).astype(float)
a = gur(200, 200) * .6 + gur(40, 40) * .4
c = ton(a, (118, 112, 58), (146, 138, 72), (170, 160, 92)); c -= sira[..., None] * 22
y2 = np.clip((gur(90, 140) - .55) / .08, 0, 1)[..., None]; c = c * (1 - y2 * .8) + np.array([98, 134, 50.]) * y2 * .8
kaydet(c, 'mb_testi')
# heykel tasi: yesil-gri, yumusak lekeler
a = gur(220, 220) * .6 + gur(50, 50) * .4
c = ton(a, (84, 92, 80), (112, 120, 104), (140, 146, 128)); c *= (1 + (gur(7, 7) - .5) * .08)[..., None]; kaydet(c, 'mb_tas')
# dev yaprak: u = yapragin enine (0 kenar, .5 orta damar, 1 kenar), v = boyu; orta damar acik, yan damarlar capraz, kenar koyu yosun
yy, xx = np.mgrid[0:n, 0:n] / n; u = np.abs(xx - .5) * 2
c = np.array([88, 150, 58.]) * np.ones((n, n, 1)) * (1 + (gur(60, 60) - .5) * .12)[..., None]
c += (np.exp(-(u / .025) ** 2))[..., None] * (np.array([176, 200, 110.]) - c) * .8
yan = np.abs(((yy - u * .35) * 14) % 1 - .5) < .035; c[yan & (u > .05)] = c[yan & (u > .05)] * .75 + np.array([150, 186, 96.]) * .25
kenar = np.clip((u - .8) / .15, 0, 1)[..., None]; c = c * (1 - kenar * .7) + np.array([62, 98, 40.]) * kenar * .7
kaydet(c, 'mb_yaprak', .7)
# pencere / ic: neredeyse siyah sicak koyu
c = np.array([34, 30, 24.]) * np.ones((n, n, 1)) * (1 + (gur(30, 30) - .5) * .2)[..., None]; kaydet(c, 'mb_pencere')
# yag havuzu tabani: acik kum-toprak, ince es merkezli izler sahnede geometriyle
a = gur(120, 120) * .6 + gur(20, 20) * .4
c = ton(a, (170, 146, 102), (196, 172, 124), (214, 194, 148)); kaydet(c, 'mb_toprak')
# yag: koyu altin-kehribar, akis seritleri
a = gur(30, 400) * .7 + gur(8, 90) * .3
c = ton(a, (150, 110, 40), (196, 150, 62), (232, 196, 110)); kaydet(c, 'mb_yag')
# mantar sapkasi: koyu kirmizi, acik benekler
a = gur(80, 80); c = ton(a, (150, 44, 36), (178, 58, 44), (200, 80, 60)); b = gur(14, 14) > .7; c[b] = np.array([232, 214, 190.]); kaydet(c, 'mb_mantar')
# yar: avlu duvari; oker-ten kaya, dikey koyu akinti izleri, yatay catlak
a = gur(160, 160) * .6 + gur(30, 30) * .4; c = ton(a, (150, 120, 80), (184, 152, 104), (206, 178, 128))
kat = np.clip((gur(500, 70) - .55) / .1, 0, 1)[..., None]; c = c * (1 - kat * .14)   # yatay tabakalar
iz = np.clip((gur(70, 320) - .7) / .08, 0, 1)[..., None]; c = c * (1 - iz * .22) + np.array([110, 92, 66.]) * iz * .22   # seyrek genis akinti izi
kaydet(c, 'mb_yar')
print('OK')
