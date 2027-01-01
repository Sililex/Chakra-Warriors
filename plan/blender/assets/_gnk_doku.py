"""Buyuk Naruto Koprusu boyali dokulari (refs/places/naruto_koprusu/Zabuza_Using_The_Hidden_Mist.PNG): soluk krem beton plakalar, firca izi, nane-mavi su birikintisi, dovus izi.
python plan/blender/assets/_gnk_doku.py -> _tmp/assets/tex/gnk_*.png"""
import numpy as np, scipy.ndimage as nd, math, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D = 'D:/Naruto 3D Game/_tmp/assets/tex/'; os.makedirs(D, exist_ok=True); L, G = 29.5, 16.; W = 3072; H = int(W * G / L); PM = W / L
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def gur(R, w, h, s, sx=1.):   # yumusak gurultu, yatayda kesintisiz
    nx, ny = max(2, int(w / s / sx)), max(2, int(h / s)); a = R.random((ny + 3, nx)); a = np.concatenate([a, a[:, :3]], 1); y, x = np.mgrid[0:h, 0:w]; return nd.map_coordinates(a, [y / s + 1, x / w * nx + .0], order=3, mode='nearest').astype('f4')
def zemin(tohum, su, savas):
    R = np.random.default_rng(tohum); y, x = np.mgrid[0:H, 0:W].astype('f4'); X, Y = x / PM, y / PM
    c = np.array([222, 216, 194], 'f4') * np.ones((H, W, 1), 'f4'); n = gur(R, W, H, 330); n2 = gur(R, W, H, 90, 2.2)
    for esik, renk, k in ((.60, (206, 201, 182), .8), (.72, (192, 190, 174), .7)): c += ((n > esik).astype('f4') * 0 + ss(esik - .015, esik + .015, n * .6 + n2 * .4))[..., None] * k * (np.array(renk, 'f4') - c)
    im = Image.fromarray(c.clip(0, 255).astype('u1')); d = ImageDraw.Draw(im, 'RGBA')
    for _ in range(170):   # uzun yatik firca darbeleri
        a, b, u, k = R.uniform(0, W), R.uniform(0, H), R.uniform(60, 420), R.uniform(2, 9); r = (186, 182, 164, 60) if R.random() < .6 else (238, 234, 216, 80); e = R.uniform(-.12, .12); d.polygon([(a, b), (a + u * .5, b + e * u * .5 - k), (a + u, b + e * u), (a + u * .5, b + e * u * .5 + k)], fill=r)
    pl = [(i * 7.375, j) for i in range(4) for j in range(2)]
    for i, j in pl: t = R.uniform(-9, 9); d.rectangle([i * PM, j * H / 2, (i + 7.375) * PM, (j + 1) * H / 2], fill=(90, 90, 80, int(max(0, -t) * 2.4)) if t < 0 else (255, 252, 236, int(t * 2.4)))
    def derz(p, q, k=4): d.line([p, q], fill=(146, 146, 134, 255), width=k); d.line([(p[0] + 3, p[1] + 3), (q[0] + 3, q[1] + 3)], fill=(240, 236, 220, 160), width=2)
    for i in range(5): derz((i * 7.375 * PM, 0), (i * 7.375 * PM, H))
    derz((0, H / 2), (W, H / 2))
    for s in (0, 1): d.rectangle([0, 0 if s == 0 else H - .5 * PM, W, .5 * PM if s == 0 else H], fill=(176, 188, 184, 120))   # korkuluk dibi islak golge
    def catlak(a, b, u, yon, k):
        p = [(a, b)]; t = yon
        while u > 0: s_ = R.uniform(18, 46); t += R.uniform(-.55, .55); q = (p[-1][0] + math.cos(t) * s_, p[-1][1] + math.sin(t) * s_); d.line([p[-1], q], fill=(112, 112, 104, 235), width=max(1, int(k))); d.line([(p[-1][0] + 2, p[-1][1] + 2), (q[0] + 2, q[1] + 2)], fill=(240, 236, 222, 130), width=1); p.append(q); u -= s_; k *= .93; t += (yon - t) * .3; (R.random() < .16 and k > 1.5) and catlak(q[0], q[1], u * .5, t + R.choice([-.9, .9]), k * .6)
    for _ in range(5 if not savas else 7): catlak(R.uniform(0, W), R.uniform(0, H), R.uniform(120, 420), R.uniform(0, 6.28), 3)
    if savas:
        for a, b in ((.34 * W, .55 * H), (.7 * W, .34 * H)):   # yere inen agir kilicin vurdugu yerler
            for i in range(13): catlak(a, b, R.uniform(160, 560), i * 6.28 / 13 + R.uniform(-.2, .2), 6)
            d.ellipse([a - 46, b - 34, a + 46, b + 34], fill=(120, 119, 110, 230))
        for _ in range(9): a, b, t, u = R.uniform(0, W), R.uniform(0, H), R.uniform(-.7, .7), R.uniform(150, 420); e = (math.cos(t) * u, math.sin(t) * u); n_ = (-math.sin(t) * 7, math.cos(t) * 7); d.polygon([(a, b), (a + e[0] * .5 + n_[0], b + e[1] * .5 + n_[1]), (a + e[0], b + e[1]), (a + e[0] * .5 - n_[0], b + e[1] * .5 - n_[1])], fill=(128, 127, 118, 240)); d.line([(a + 3, b + 6), (a + e[0] + 3, b + e[1] + 6)], fill=(246, 242, 228, 190), width=3)
    c = np.asarray(im.filter(ImageFilter.GaussianBlur(.6))).astype('f4')
    m = np.full((H, W), -9., 'f4')
    for k in su:   # (x, y, r, halka) metre
        r = np.hypot((X - k[0]) / 1.25, Y - k[1]) + (n2 - .5) * 1.5 + (n - .5) * 1.6; m = np.maximum(m, (k[2] - r) if not k[3] else (k[3] - abs(r - k[2])))
    sv = ss(0, .10, m)[..., None]; ke = ss(-.22, 0, m)[..., None]; parl = ((gur(R, W, H, 26, 5.) > .66) & (m > .25))[..., None]
    c = c * (1 - ke * .13); c = c * (1 - sv * .62) + np.array([150, 190, 194], 'f4') * sv * .62; c = np.where(parl, c * .5 + np.array([226, 240, 238], 'f4') * .5, c); c = c * (1 - .12 * ss(.5, .9, m)[..., None])
    return Image.fromarray(c.clip(0, 255).astype('u1'))
zemin(3, [(4, 13, .7, 0), (22, 3.2, 1., 0)], False).save(D + 'gnk_a.png')
zemin(8, [(6, 4, 1.5, 0), (13, 11.6, 1.2, 0), (20.5, 6.4, 1.9, 0), (26.5, 13.2, 1.1, 0), (10, 8, .6, 0)], False).save(D + 'gnk_b.png')
zemin(21, [(21., 8., 4.3, .75), (8, 4, 1.3, 0), (4, 12.2, 1., 0), (14, 13, .8, 0)], True).save(D + 'gnk_c.png')
# korkuluk / ayak betonu (dosenir, 1024 = 6 m)
R = np.random.default_rng(5); n = gur(R, 1024, 1024, 170); n2 = gur(R, 1024, 1024, 60, .35); c = np.array([196, 200, 192], 'f4') * (1 - .10 * ss(.5, .56, n * .5 + n2 * .5) - .10 * ss(.64, .69, n2))[..., None]
im = Image.fromarray(c.clip(0, 255).astype('u1')); d = ImageDraw.Draw(im, 'RGBA')
for i in range(2): d.line([(0, i * 512 + 4), (1024, i * 512 + 4)], fill=(130, 136, 132, 220), width=4); d.line([(0, i * 512 + 8), (1024, i * 512 + 8)], fill=(226, 228, 220, 150), width=2)
for _ in range(46): a, b, u = R.uniform(0, 1024), R.choice([4, 516]) , R.uniform(40, 300); d.polygon([(a, b), (a + R.uniform(5, 16), b), (a + 4, b + u)], fill=(138, 150, 144, 75))
im.save(D + 'gnk_beton.png')
F = next(p for p in ('C:/Windows/Fonts/HGRPP1.TTC', 'C:/Windows/Fonts/yumindb.ttf', 'C:/Windows/Fonts/YuGothB.ttc', 'C:/Windows/Fonts/msgothic.ttc') if os.path.exists(p)); im = Image.new('RGB', (1024, 320), (206, 186, 146)); d = ImageDraw.Draw(im)
for i in range(60): yy = R.uniform(0, 320); d.line([(0, yy), (1024, yy + R.uniform(-14, 14))], fill=(188, 164, 122), width=2)
d.rectangle([8, 8, 1015, 311], outline=(88, 58, 42), width=12); d.text((512, 160), 'なると大橋', font=ImageFont.truetype(F, 176), fill=(40, 32, 30), anchor='mm'); im.save(D + 'gnk_tabela.png')
S = Image.new('RGB', (1536, 4 * 840 // 2)); [S.paste(Image.open(D + f'gnk_{k}.png').resize((768, 416)), (i % 2 * 768, i // 2 * 420)) for i, k in enumerate('abc')]; S.paste(Image.open(D + 'gnk_tabela.png').resize((600, 188)), (780, 430)); S.paste(Image.open(D + 'gnk_beton.png').resize((200, 200)), (780, 630)); S.crop((0, 0, 1536, 840)).save('D:/Naruto 3D Game/_tmp/kopru/doku.png'); print('DOKU_OK', F)
