"""Amegakure dokulari: islak koyu beton paneller (dikey yagmur tonu, capsiz temiz), metal levha cati, beton doseme; atlas: yanan sari pencere, metal kapi, 雨 amblemi, kirmizi lamba."""
import numpy as np, os
from PIL import Image, ImageDraw, ImageFont
N = 1024; U = os.path.dirname(os.path.abspath(__file__)); O = U + '/tex/'; Y, X = np.mgrid[0:N, 0:N]


def gur(a, b, s):
    g = np.pad(np.random.default_rng(s).random((a, b)).astype(np.float32), 3, mode='wrap'); im = Image.fromarray(g).resize(((b + 6) * N // b, (a + 6) * N // a), Image.BICUBIC); y, x = 3 * N // a, 3 * N // b; return np.asarray(im)[y:y + N, x:x + N]


def yaz(ad, v, ren=(1, 1, 1)): Image.fromarray((np.clip(v[..., None] * np.array(ren), 0, 1) * 255).astype('uint8')).save(O + ad + '.png')


bas = lambda v, n: np.round(v * n) / n * .6 + v * .4
v = bas(gur(3, 22, 1) * .45 + gur(6, 8, 2) * .4 + gur(30, 40, 3) * .15, 7); w = .86 + .26 * (v - .5); w *= np.where((X % 256 < 4) | (Y % 341 < 4), .8, 1); yaz('siva', w, (.98, 1, 1))
v = bas(gur(4, 12, 4) * .5 + gur(20, 20, 5) * .5, 6); w = .85 + .2 * (v - .5); w *= np.where(X % 128 < 8, .72, np.where(X % 128 < 14, 1.12, 1)); yaz('kaya', w)
v = bas(gur(9, 9, 6) * .6 + gur(40, 40, 7) * .4, 6); yaz('beton', .88 + .2 * (v - .5))
P = Image.open(os.path.dirname(U) + '/suna2/tex/parca.png').convert('RGB'); K = P.width // 4; d = ImageDraw.Draw(P); F = lambda n: ImageFont.truetype('C:/Windows/Fonts/YuGothB.ttc', n) if os.path.exists('C:/Windows/Fonts/YuGothB.ttc') else ImageFont.truetype('C:/Windows/Fonts/msgothic.ttc', n)
def kare(i): return (i % 4) * K, (i // 4) * K
x, y = kare(0); d.rectangle([x, y, x + K, y + K], (52, 50, 52))   # CAM: yanan pencere
m = K // 18; h = K // 2
for a in (0, 1):
    for b in (0, 1): d.rectangle([x + m + a * (h - m // 2), y + m + b * (h - m // 2), x + h - m // 2 + a * (h - m // 2) - 1, y + h - m // 2 + b * (h - m // 2) - 1], (250, 208, 112) if (a + b) % 2 else (255, 222, 138))
x, y = kare(4); d.rectangle([x, y, x + K, y + K], (74, 82, 84)); [d.rectangle([x + K * .12, y + K * (.08 + .3 * i), x + K * .88, y + K * (.32 + .3 * i)], (92, 101, 103), (48, 54, 57), 6) for i in range(3)]; d.ellipse([x + K * .78, y + K * .5, x + K * .86, y + K * .58], (40, 42, 44))   # KAPI: metal
x, y = kare(10); d.rectangle([x, y, x + K, y + K], (255, 46, 40))   # KARA yerine: kirmizi uyari lambasi
x, y = kare(13); d.rectangle([x, y, x + K, y + K], (96, 104, 106)); d.ellipse([x + K * .08, y + K * .02, x + K * .92, y + K * .98], (122, 44, 46)); d.text((x + K * .5, y + K * .47), '雨', (46, 40, 44), F(int(K * .6)), 'mm')   # RUZGAR: amblem
P.save(O + 'parca.png')
D = 'D:/Naruto 3D Game/godot/assets/world_bl/ame2/'; os.makedirs(D, exist_ok=True); S = Image.new('RGB', (1024, 4096))
for i, a in enumerate(('siva', 'kaya', 'beton', 'parca')): S.paste(Image.open(O + a + '.png').convert('RGB').resize((1024, 1024), Image.LANCZOS), (0, i * 1024))
S.save(D + 'am_dizi.png')
