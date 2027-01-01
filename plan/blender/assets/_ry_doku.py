"""Ryuchi dokulari (kaynak ryuchi.png): ry_tugla pembe-kizil sivali tugla (dokulmus sivanin altinda koyu tugla siralari, dikey akinti),
ry_yosun, ry_karanlik, ry_magara koyu yesil-gri kaya (Storm), ry_dal, ry_yaprak (alfa kesimli sarmasik yapragi kumesi).  python _ry_doku.py"""
import numpy as np, scipy.ndimage as nd
from PIL import Image, ImageFilter, ImageDraw
D = 'D:/Naruto 3D Game/_tmp/assets/tex/'; R = np.random.default_rng(71); n = 1024
def gur(sx, sy):
    a = R.random((max(2, int(n / sy)), max(2, int(n / sx)))); a = np.pad(a, 2, mode='wrap'); y, x = np.mgrid[0:n, 0:n]
    return nd.map_coordinates(a, [y / n * (a.shape[0] - 4) + 2, x / n * (a.shape[1] - 4) + 2], order=3)
def ton(a, c0, c1, c2, e0=.42, e1=.58):
    c = np.array(c1, float) * np.ones((n, n, 1)); c += np.clip((a - e1) / .12, 0, 1)[..., None] * (np.array(c2, float) - c); c += np.clip((e0 - a) / .12, 0, 1)[..., None] * (np.array(c0, float) - c); return c
def kaydet(c, ad, blur=.5): Image.fromarray(np.asarray(c).clip(0, 255).astype('u1')).filter(ImageFilter.GaussianBlur(blur)).save(D + ad + '.png')
# tugla: 4 m karo; 1024/4 = 256 px/m; tugla 0.25 x 0.08 m
y, x = np.mgrid[0:n, 0:n]; sira = (y // 20); ofs = (sira % 2) * 32; derz = ((y % 20) < 3) | (((x + ofs) % 64) < 3)
siva = ton(gur(200, 200) * .6 + gur(40, 40) * .4, (168, 96, 104), (192, 116, 122), (214, 146, 148))
tug = ton(gur(64, 20), (128, 62, 60), (148, 76, 70), (166, 92, 84)); tug[derz] = np.array([110, 84, 80.])
dok = (gur(220, 160) * .7 + gur(60, 60) * .3) < .4
c = np.where(dok[..., None], tug, siva); iz = np.clip((gur(80, 400) - .66) / .1, 0, 1)[..., None]; c = c * (1 - iz * .25) + np.array([80, 70, 60.]) * iz * .25
kaydet(c, 'ry_tugla')
kaydet(ton(gur(50, 50) * .6 + gur(12, 12) * .4, (54, 84, 46), (72, 106, 56), (98, 132, 70)), 'ry_yosun')
kaydet(np.array([16, 20, 18.]) * np.ones((n, n, 1)) * (1 + (gur(30, 30) - .5) * .3)[..., None], 'ry_karanlik')
kaydet(ton(gur(140, 140) * .6 + gur(30, 30) * .4, (40, 58, 54), (56, 76, 70), (76, 98, 88)), 'ry_magara')
kaydet(ton(gur(30, 300), (66, 56, 40), (84, 72, 52), (104, 90, 66)), 'ry_dal')
im = Image.new('RGBA', (512, 512), (0, 0, 0, 0)); d = ImageDraw.Draw(im); rg = np.random.default_rng(3)
for _ in range(26):
    cx, cy = rg.uniform(60, 452, 2); r_ = rg.uniform(26, 48); g = int(rg.uniform(90, 160))
    d.ellipse((cx - r_, cy - r_ * .8, cx + r_, cy + r_ * .8), fill=(int(g * .5), g, int(g * .45), 255))
    if rg.random() < .2: d.ellipse((cx - 8, cy - 8, cx + 8, cy + 8), fill=(150, 40, 60, 255))
im.save(D + 'ry_yaprak.png'); print('OK')
