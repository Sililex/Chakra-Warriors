"""Kiri / Kumo / Iwa'nin tabela ve sancak yazilari: doku kopyasinda Suna'nin 風 / 砂 yazilari kalmisti (2026-12-23). dokular.py'den SONRA calistir."""
import os, sys, numpy as np
from PIL import Image, ImageDraw, ImageFont
U = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D = 'D:/Naruto 3D Game/godot/assets/world_bl/'; FI, YU = 'C:/Windows/Fonts/UDDigiKyokashoN-B.ttc', 'C:/Windows/Fonts/YuGothB.ttc'
def muhur(w, c): im = Image.new('L', (w, w), 250); ImageDraw.Draw(im).text((w / 2, w / 2), c, font=ImageFont.truetype(FI if os.path.exists(FI) else YU, int(w * .84)), fill=40, anchor='mm', stroke_width=int(w * .012), stroke_fill=40); return np.asarray(im, float) / 255
def levha(w, h, s):
    im = Image.new('L', (w, h), 236); d = ImageDraw.Draw(im); d.rectangle([0, 0, w - 1, h - 1], outline=110, width=9); k = len(s); f = ImageFont.truetype(YU, min(h - 12, (w - 24) // k)); [d.text((12 + (w - 24) * (i + .5) / k, h / 2), c, font=f, fill=38, anchor='mm') for i, c in enumerate(s)]; return np.asarray(im, float) / 255
ISTE = sys.argv[1:]
for k, n, ulke, koy in (('kiri2', 'ki', '水', '霧'), ('kumo2', 'ku', '雷', '雲'), ('iwa2', 'iw', '土', '岩'), ('ame2', 'am', '雨', '雨'), ('kusa2', 'ks', '草', '草'), ('taki2', 'tk', '滝', '滝'), ('oto2', 'ot', '音', '音'), ('yu2', 'yu', '湯', '湯'), ('shimo2', 'sm', '霜', '霜'),
                         ('tani2', 'tn', '谷', '谷'), ('nami2', 'nm', '波', '波'), ('tetsu2', 'tt', '鉄', '侍'), ('uzushio2', 'uz', '渦', '渦')):
    if ISTE and k[:-1] not in ISTE: continue
    p = U + '/%s/tex/parca.png' % k; A = np.asarray(Image.open(p).convert('RGB'), float).copy() / 255; q = A.shape[0] // 4; xx = np.arange(q) / q
    A[3 * q:, q:2 * q] = (muhur(q, ulke) * (.95 + .05 * np.sin(xx * 40)))[..., None]; A[q + q // 2:2 * q, q + q // 2:2 * q] = muhur(q // 2, koy)[..., None]; A[q:q + q // 4, 2 * q:3 * q] = (levha(q, q // 4, koy + 'の食堂') * .98)[..., None]
    I = Image.fromarray((np.clip(A, 0, 1) * 255).astype('uint8')); I.save(p); z = Image.open(D + '%s/%s_dizi.png' % (k, n)).convert('RGB'); z.paste(I.resize((1024, 1024), Image.LANCZOS), (0, 3072)); z.save(D + '%s/%s_dizi.png' % (k, n)); print(k, ulke, koy)
