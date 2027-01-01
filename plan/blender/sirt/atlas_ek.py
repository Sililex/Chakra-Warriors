"""Ortak dokunun boş alt şeridine yeni malzemeler ekler (var olan bölgelerin yeri ve rengi değişmez). İki kez çalışırsa aynı yere yeniden boyar."""
import json, numpy as np
from PIL import Image, ImageFilter
J = 'D:/Naruto 3D Game/_tmp/sirt/bl/atlas.json'; P = 'D:/Naruto 3D Game/godot/assets/back_bl/sirt_atlas.png'
A = json.load(open(J)); im = Image.open(P); mod = im.mode; a = np.array(im.convert('RGBA')); rs = np.random.default_rng(5)


def gur(h, w, k):
    n = rs.random((max(2, h // k + 2), max(2, w // k + 2))) * 255
    return np.asarray(Image.fromarray(n.astype('u1')).resize((w, h), Image.BICUBIC), float) / 255


def bant(n, esik, renk):
    """keskin tonlar: n alanı eşiklerle renklere bölünür"""
    o = np.zeros(n.shape + (3,)); o[:] = renk[0]
    for e, r in zip(esik, renk[1:]): o[n > e] = r
    return o * 255


def kristal(h, w):
    y, x = np.mgrid[0:h, 0:w]; n = (np.abs(((x * 0.9 + y * 1.3) % 34) / 34 - 0.5) + np.abs(((x * 1.1 - y * 0.8) % 47) / 47 - 0.5))
    return bant(n, (0.32, 0.55, 0.80), ((0.36, 0.42, 0.72), (0.52, 0.62, 0.88), (0.72, 0.84, 0.97), (0.95, 0.98, 1.0)))
def isikli(h, w):
    y, x = np.mgrid[0:h, 0:w]; n = 1 - np.abs(y / h - 0.5) * 1.5 + (gur(h, w, 9) - 0.5) * 0.25
    o = bant(n, (0.45, 0.72, 0.92), ((0.86, 0.50, 0.20), (0.97, 0.70, 0.32), (1.0, 0.85, 0.52), (1.0, 0.95, 0.76))); o[:, ::22] *= 0.72; return o
def yesim(h, w):
    n = gur(h, w, 11) * 0.7 + gur(h, w, 4) * 0.3; return bant(n, (0.36, 0.56, 0.74), ((0.08, 0.32, 0.26), (0.14, 0.47, 0.37), (0.28, 0.62, 0.48), (0.62, 0.86, 0.72)))
def altin(h, w):
    y, x = np.mgrid[0:h, 0:w]; n = np.abs(((x + y * 1.0) % 16) / 16 - 0.5) * 2 * 0.8 + gur(h, w, 5) * 0.25
    return bant(n, (0.22, 0.52, 0.86), ((0.42, 0.26, 0.08), (0.70, 0.47, 0.13), (0.90, 0.68, 0.24), (1.0, 0.90, 0.55)))
def kehribar(h, w):
    n = gur(h, w, 14) * 0.75 + gur(h, w, 5) * 0.25; return bant(n, (0.38, 0.58, 0.78), ((0.44, 0.17, 0.04), (0.72, 0.34, 0.07), (0.92, 0.56, 0.14), (1.0, 0.82, 0.42)))
def beyaz(h, w):
    n = gur(h, w, 10) * 0.7 + gur(h, w, 4) * 0.3; return bant(n, (0.30, 0.62), ((0.74, 0.70, 0.64), (0.88, 0.85, 0.79), (0.95, 0.93, 0.88)))
def is_(h, w):
    n = gur(h, w, 8) * 0.6 + gur(h, w, 3) * 0.4; return bant(n, (0.40, 0.64, 0.80), ((0.10, 0.09, 0.09), (0.17, 0.15, 0.15), (0.26, 0.22, 0.20), (0.42, 0.26, 0.16)))
def comlek(h, w):
    n = gur(h, w, 12) * 0.6 + gur(h, w, 4) * 0.4; o = bant(n, (0.34, 0.58, 0.78), ((0.36, 0.20, 0.13), (0.50, 0.29, 0.18), (0.62, 0.38, 0.24), (0.74, 0.50, 0.33)))
    o[int(h * .30):int(h * .34)] *= 0.55; o[int(h * .70):int(h * .74)] *= 0.55; return o


x = 6
for ad, f, w in (("kristal", kristal, 90), ("isikli", isikli, 132), ("yesim", yesim, 80), ("altin", altin, 160), ("kehribar", kehribar, 110), ("beyaz", beyaz, 110), ("is", is_, 110), ("comlek", comlek, 152)):
    h = 58; y = 954; R = [x, y, w, h, 0]
    assert all(q in ("kristal", "isikli", "yesim", "altin", "kehribar", "beyaz", "is", "comlek") or r[0] + r[2] + 3 < x or r[0] > x + w + 3 or r[1] + r[3] + 3 < y or r[1] > y + h + 3 for q, r in A["R"].items()), ad
    o = np.pad(np.clip(f(h, w), 0, 255), ((3, 3), (3, 3), (0, 0)), mode='edge'); a[y - 3:y + h + 3, x - 3:x + w + 3, :3] = o; a[y - 3:y + h + 3, x - 3:x + w + 3, 3] = 255
    A["R"][ad] = R; x += w + 8
assert x < 1022, x
Image.fromarray(a).convert(mod).save(P); json.dump(A, open(J, 'w')); print("ATLAS_EK", x, mod)
