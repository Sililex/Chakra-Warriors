"""Uchiha Siginagi dokulari (kaynak: refs/places/uchiha_siginagi): uc_yar gri-oker teras duvari (yatay katman + dikey akinti), uc_cimen sik
yesillik, uc_tas_zemin tepe duzlugu, uc_tas merdiven tasi, uc_beton kirli beyaz-gri beton (yagmur izi), uc_beton_k koyu serit, uc_karanlik,
uc_ic_tas koyu yesil-gri salon tasi (catlak, cokuk), uc_ic_zemin tas plaka, uc_taht koyu yesil tas, uc_pano: 狐 + sekiz girdap (krem zemin, kizil-kahve)
python plan/blender/assets/_uc_doku.py"""
import numpy as np, scipy.ndimage as nd, math
from PIL import Image, ImageDraw, ImageFilter, ImageFont
D = 'D:/Naruto 3D Game/_tmp/assets/tex/'; R = np.random.default_rng(41); n = 1024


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


yy = np.mgrid[0:n, 0:n][0] / n
a = gur(260, 60) * .6 + gur(40, 20) * .4; c = ton(a, (112, 106, 90), (140, 132, 112), (164, 156, 134))
c -= (np.abs(((yy * 6 + gur(300, 300) * .3) % 1) - .5) < .02)[..., None] * 26   # yatay katman cizgileri
iz = np.clip((gur(10, 260) - .6) / .1, 0, 1)[..., None]; c = c * (1 - iz * .3) + np.array([84, 82, 70.]) * iz * .3; kaydet(c, 'uc_yar')
a = gur(60, 60) * .6 + gur(14, 14) * .4; kaydet(ton(a, (52, 92, 40), (76, 122, 50), (108, 150, 64)), 'uc_cimen')
a = gur(140, 140) * .6 + gur(30, 30) * .4; kaydet(ton(a, (120, 112, 92), (146, 138, 114), (166, 158, 132)), 'uc_tas_zemin')
a = gur(80, 80); c = ton(a, (118, 116, 108), (142, 140, 130), (164, 162, 150)); c[(np.mgrid[0:n, 0:n][0] % 128) < 3] *= .7; kaydet(c, 'uc_tas')
a = gur(300, 300) * .7 + gur(90, 90) * .3; c = ton(a, (184, 180, 168), (196, 192, 180), (206, 202, 190))
iz = np.clip((gur(40, 400) - .66) / .12, 0, 1)[..., None]; c = c * (1 - iz * .18) + np.array([140, 134, 120.]) * iz * .18; kaydet(c, 'uc_beton', 1.5)
kaydet(ton(gur(120, 120), (120, 118, 112), (138, 136, 128), (152, 150, 142)), 'uc_beton_k')
kaydet(np.array([30, 32, 30.]) * np.ones((n, n, 1)) * (1 + (gur(30, 30) - .5) * .2)[..., None], 'uc_karanlik')
a = gur(200, 200) * .6 + gur(40, 40) * .4; c = ton(a, (46, 60, 50), (62, 78, 64), (80, 96, 80))
im = Image.fromarray(c.clip(0, 255).astype('u1')); d = ImageDraw.Draw(im)
for _ in range(10):   # catlaklar
    x0, y0 = R.uniform(0, n), R.uniform(0, n); P = [(x0, y0)]
    for _ in range(R.integers(4, 9)): x0 += R.uniform(-40, 40); y0 += R.uniform(-40, 40); P.append((x0, y0))
    d.line(P, fill=(30, 38, 32), width=2)
for _ in range(5):   # cokukler (anime: duvarlarda gocukler)
    x0, y0, rr = R.uniform(80, n - 80), R.uniform(80, n - 80), R.uniform(25, 60); d.ellipse((x0 - rr, y0 - rr, x0 + rr, y0 + rr), fill=(40, 52, 44))
    d.arc((x0 - rr, y0 - rr, x0 + rr, y0 + rr), 200, 340, fill=(90, 108, 92), width=3)
im.filter(ImageFilter.GaussianBlur(.6)).save(D + 'uc_ic_tas.png')
a = gur(160, 160); c = ton(a, (54, 64, 56), (70, 82, 72), (86, 98, 86)); g = np.mgrid[0:n, 0:n]; c[(g[0] % 256 < 3) | (g[1] % 256 < 3)] *= .6; kaydet(c, 'uc_ic_zemin')
kaydet(ton(gur(90, 90), (44, 58, 48), (58, 74, 62), (74, 90, 76)), 'uc_taht')
# pano: krem-sari zemin; ortada cember icinde 狐; cevresinde sekiz kizil-kahve girdap (iki sutun x dort)
im = Image.new('RGB', (n, n), (214, 196, 132)); d = ImageDraw.Draw(im)
def girdap(cx, cy, rr, ters):
    P = []
    for k in range(120):
        t = k / 119; a = (t * 2.2 * math.tau) * (-1 if ters else 1); r_ = rr * (1 - t * .85)
        P.append((cx + math.cos(a) * r_, cy + math.sin(a) * r_))
    d.line(P, fill=(150, 66, 40), width=int(rr * .28))
for i, (cx, cy) in enumerate(((250, 170), (774, 170), (210, 430), (814, 430), (210, 640), (814, 640), (250, 880), (774, 880))):
    girdap(cx, cy, 130, i % 2)
d.ellipse((392, 382, 632, 622), outline=(40, 34, 30), width=10)
try: f = ImageFont.truetype('C:/Windows/Fonts/YuGothB.ttc', 170)
except Exception: f = ImageFont.truetype('C:/Windows/Fonts/msgothic.ttc', 170)
d.text((512, 502), '狐', font=f, fill=(30, 26, 24), anchor='mm')
c = np.asarray(im).astype(float) * (1 + (gur(60, 60) - .5) * .14)[..., None]   # eskimis, lekeli
kaydet(c, 'uc_pano', .8)
print('OK')
