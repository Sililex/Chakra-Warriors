"""Arayüz dokuları (2026-12-24, sade düzen; make_ui_brush.py'nin fırça / mürekkep dokularının yerine, aynı adlarla): beyaz + alfa, oyunda
renge boyanır. Yumuşak köşeli düz panel, sağa doğru incelen düz şerit, ince halka.   python tools/make_ui.py -> godot/assets/ui/*.png"""
import os
import numpy as np
from PIL import Image
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'godot', 'assets', 'ui')


def kutu(w, h, pay, r, golge=0.0, kenar=0.0):
    """pay kadar içerde, r köşe yarıçaplı kutu; golge: dış yumuşak gölge, kenar: açık ince kenar"""
    y, x = np.mgrid[0:h, 0:w] + .5
    q = np.stack([np.abs(x - w / 2) - (w / 2 - pay) + r, np.abs(y - h / 2) - (h / 2 - pay) + r]); d = np.hypot(*np.maximum(q, 0)) + np.minimum(q.max(0), 0) - r
    ic = np.clip(.5 - d, 0, 1); a = np.maximum(ic, golge * np.clip(1 - np.maximum(d, 0) / max(pay, 1), 0, 1) ** 2)
    v = np.where(d < 0, 1 - kenar + kenar * np.clip(1.6 + d, 0, 1), 0) if golge or kenar else np.ones((h, w))
    return v, a


def yaz(ad, v, a):
    im = np.dstack([np.clip(v, 0, 1) * 255] * 3 + [np.clip(a, 0, 1) * 255]).round().astype('u1'); Image.fromarray(im, 'RGBA').save(os.path.join(OUT, ad + '.png'))


def boy(ad): return Image.open(os.path.join(OUT, ad + '.png')).size


for ad, sag, r in (('brush_a', 118, 9), ('brush_b', 118, 9), ('brush_s', 46, 7)):
    w, h = boy(ad); v, a = kutu(w, h, 1, r); x = np.arange(w) + .5; k = np.clip((w - x) / sag, 0, 1); yaz(ad, v, a * (k * k * (3 - 2 * k)))
w, h = boy('brush_line'); x = np.arange(w) + .5; y = np.arange(h) + .5
yaz('brush_line', np.ones((h, w)), np.clip(1.6 - np.abs(y - h / 2)[:, None] / (h * .11), 0, 1) * np.clip((w - x) / (w * .7), 0, 1)[None])
w, h = boy('ink_panel'); yaz('ink_panel', *kutu(w, h, 9, 13, .28, .42))
w, h = boy('washi'); yaz('washi', *kutu(w, h, 2, 10, 0, .06))
w, h = boy('seal'); yaz('seal', *kutu(w, h, 2, w * .22))
for ad in ('enso', 'ink_disc'):
    w, h = boy(ad); y, x = np.mgrid[0:h, 0:w] + .5; d = np.hypot(x - w / 2, y - h / 2) / (w / 2)
    yaz(ad, np.ones((h, w)), np.clip((.03 - np.abs(d - .8)) * w / 4, 0, 1) if ad == 'enso' else np.clip((.95 - d) / .3, 0, 1))

# ---------------------------------------------------------------- Naruto havası (kullanıcı 2026-12-24 "tasarımını Naruto'ya uydur"): alın bandı
# metali (çelik plaka + perçin + lacivert kumaş), girdap, kunai. Çizimler bu dosyada sıfırdan; 3x örneklenip küçültülür.
S = 3


def sdk(x, y, cx, cy, hw, hh, r): q = np.stack([np.abs(x - cx) - hw + r, np.abs(y - cy) - hh + r]); return np.hypot(*np.maximum(q, 0)) + np.minimum(q.max(0), 0) - r


def izgara(w, h): y, x = np.mgrid[0:h * S, 0:w * S]; return (x + .5) / S, (y + .5) / S
def ort(im, m, renk): m = np.clip(m, 0, 1)[..., None]; r = np.asarray(renk, float); r = r if r.ndim == 3 else r[None, None]; ao = m + im[..., 3:] * (1 - m); im[..., :3] = np.where(ao > 0, (r * m + im[..., :3] * im[..., 3:] * (1 - m)) / np.maximum(ao, 1e-6), im[..., :3]); im[..., 3:] = ao
def kap(d): return np.clip(.5 - d * S, 0, 1)
def renkli(ad, im): h, w = im.shape[:2]; k = im.copy(); k[..., :3] *= k[..., 3:]; k = k.reshape(h // S, S, w // S, S, 4).mean((1, 3)); k[..., :3] /= np.maximum(k[..., 3:], 1e-6); Image.fromarray((np.clip(k, 0, 1) * 255).round().astype('u1'), 'RGBA').save(os.path.join(OUT, ad + '.png'))
LAC, LAC2, CEL = (.105, .16, .29), (.065, .1, .19), np.array([[.90, .92, .95], [.76, .79, .84], [.60, .64, .71]])


def celik(x, y, y0, y1):   # üç tonlu çelik (keskin geçiş) + iki eğik parıltı
    t = (y - y0) / (y1 - y0) + .025 * np.sin(x * .05); c = np.where((t < .3)[..., None], CEL[0], np.where((t < .74)[..., None], CEL[1], CEL[2]))
    return c


def percin(im, x, y, cx, cy, r):
    ort(im, kap(np.hypot(x - cx, y - cy - .7) - r - 1.1), (.2, .23, .3)); ort(im, kap(np.hypot(x - cx, y - cy) - r), (.52, .56, .63)); ort(im, kap(np.hypot(x - cx + r * .25, y - cy + r * .3) - r * .5), (.95, .97, 1.))


# başlık plakası (dokuz parça; sol 64, sağ 104 sabit, orta uzar)
w, h = 400, 64; x, y = izgara(w, h); im = np.zeros((h * S, w * S, 4))
uc = np.where(np.abs(y - h / 2) < 24, w - 26 + 20 * np.abs((y - h / 2) / 24.) ** 1.3, 0)   # kumaşın çatal ucu
ku = np.clip(np.minimum(uc - x, 24 - np.abs(y - h / 2)) * S * .5 + .5, 0, 1) * np.clip(x * .5, 0, 1); ort(im, ku, LAC)
for q, e in ((.30, 1.1), (.62, .9)): ort(im, ku * np.clip(1.1 - np.abs(y - h * q - 2.2 * np.sin(x * .045 + q * 9)) / e, 0, 1) * np.clip((x - (w - 92)) / 20, 0, 1), LAC2)
d = sdk(x, y, (12 + w - 84) / 2, h / 2, (w - 96) / 2, 27, 9); ort(im, kap(d - 2.), (.05, .07, .12)); ort(im, kap(d), celik(x, y, 5, h - 5)); ort(im, kap(np.abs(d + 2.2) - .7) * (y < h * .55), (1., 1., 1.))
for q in (16, h - 16): percin(im, x, y, 26, q, 3.4); percin(im, x, y, w - 98, q, 3.4)
renkli('bant', im)

# çelik çerçeve (harita, büyük paneller): ortası boş, köşelerde perçin
w = h = 160; x, y = izgara(w, h); im = np.zeros((h * S, w * S, 4)); d = sdk(x, y, 80, 80, 78, 78, 16); g = sdk(x, y, 80, 80, 66, 66, 8)
hal = np.minimum(kap(d), 1 - kap(g)); ort(im, np.minimum(kap(d - 1.6), 1 - kap(g + 1.2)), (.04, .06, .1)); ort(im, hal, celik(x, y, 2, 158)); ort(im, np.minimum(hal, kap(np.abs(d + 1.8) - .6)), (.97, .98, 1.))
for cx in (17, 143):
    for cy in (17, 143): ort(im, kap(sdk(x, y, cx, cy, 13, 13, 7) - 1.4), (.04, .06, .1)); ort(im, kap(sdk(x, y, cx, cy, 13, 13, 7)), LAC); percin(im, x, y, cx, cy, 5.)
renkli('cerceve', im)

# girdap: iki kollu, uca doğru incelen sarmal (beyaz, oyunda boyanır)
w = h = 256; x, y = izgara(w, h); u, v = x - 128, y - 128; r = np.hypot(u, v); a = np.arctan2(v, u); m = np.zeros_like(r)
for tur in range(4):
    t = a + tur * 2 * np.pi; R = 118 - 13.5 * (t + np.pi) / 1.6; en = np.clip(R * .085, 1.2, 9) * np.clip((t + np.pi) / 1.1, 0, 1) ** .6; m = np.maximum(m, np.where(R > 4, np.clip((en - np.abs(r - R)) * S * .5 + .5, 0, 1), 0))
im = np.ones((h * S, w * S, 4)); im[..., 3] = m; renkli('girdap', im)

# kunai çizgi: başlık altı (halka, sargılı sap, uzun ince ağız)
w, h = boy('brush_line'); x, y = izgara(w, h); c = h / 2; m = np.clip((2. - np.abs(np.hypot(x - 9, y - c) - 6)) * S * .5 + .5, 0, 1)
m = np.maximum(m, kap(sdk(x, y, 34, c, 19, 2.4, 1.5)) * np.where(((x + y * .7) % 7) < 1.6, .35, 1.)); ag = np.where(x < 74, (x - 52) / 22 * 8.2, 8.2 * np.clip((w - 2 - x) / (w - 76.), 0, 1)); m = np.maximum(m, np.where((x > 52) & (x < w - 2), np.clip((ag - np.abs(y - c)) * S * .5 + .5, 0, 1), 0))
im = np.ones((h * S, w * S, 4)); im[..., :3] = np.where((y > c + .4) & (x > 53), .74, 1.)[..., None]; im[..., 3] = m; renkli('brush_line', im)

# harita / küçük harita halkası ve portre halkası: çelik halka + perçinler
w = h = 256; x, y = izgara(w, h); r = np.hypot(x - 128, y - 128); im = np.zeros((h * S, w * S, 4))
ort(im, np.minimum(kap(r - 127), 1 - kap(r - 113)), (.04, .06, .1)); ort(im, np.minimum(kap(r - 125.6), 1 - kap(r - 114.6)), celik(x, y, 2, 254)); ort(im, kap(np.abs(r - 123.4) - .7) * (y < 140), (.98, .99, 1.))
for k in range(4): q = np.pi / 4 + k * np.pi / 2; percin(im, x, y, 128 + np.cos(q) * 120, 128 + np.sin(q) * 120, 3.6)
renkli('halka', im)

# kawarimi kütüğü
w, h = 64, 28; x, y = izgara(w, h); im = np.zeros((h * S, w * S, 4)); g = np.minimum(kap(np.abs(y - 14) - 11), (x > 11) & (x < 52)); s1 = kap(np.hypot((x - 52) / .55, y - 14) - 11); g = np.maximum(g, s1); s0 = np.hypot((x - 12) / .6, y - 14)
ort(im, np.maximum(np.minimum(kap(np.abs(y - 14) - 13), (x > 11) & (x < 52)), np.maximum(kap(np.hypot((x - 52) / .55, y - 14) - 13), kap(s0 - 13))), (.12, .07, .04)); ort(im, g, np.where((y < 11)[..., None], (.72, .49, .3), (.55, .35, .2))); ort(im, g * (np.abs((y + np.sin(x * .3)) % 6.5 - 3) < .55), (.38, .23, .13))
ort(im, kap(s0 - 11), (.93, .78, .55)); ort(im, kap(np.abs(s0 - 6.4) - .7), (.7, .5, .3)); ort(im, kap(np.abs(s0 - 2.6) - .7), (.7, .5, .3)); renkli('kutuk', im)
print({f[:-4]: boy(f[:-4]) for f in sorted(os.listdir(OUT)) if f.endswith('.png')})
