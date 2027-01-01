"""Discord görselleri: kızıl güneş + mürekkep dağlar (yükleme ekranı) + kunai (oyun ikonu).
python tools/make_presence_cover.py -> launcher/presence_cover.png  (1024x1024, etkinlik kapağı)
                                       launcher/presence_invite.png (1024x576, davet görseli, oyun adıyla)"""
import numpy as np, os
from PIL import Image, ImageDraw, ImageFilter, ImageFont
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT = 'C:/Windows/Fonts/palab.ttf'   # oyunun başlık yazısı: Palatino Linotype


def noise(w, h, n, seed, blur):   # yumuşak gürültü -1..1
    a = np.random.default_rng(seed).integers(0, 255, (n, n), dtype=np.uint8)
    b = np.asarray(Image.fromarray(a).resize((max(w, h),) * 2, Image.BICUBIC).crop((0, 0, w, h)).filter(ImageFilter.GaussianBlur(blur)), float)
    return (b - b.mean()) / (np.abs(b - b.mean()).max() + 1e-6)


def mix(img, col, a): return img * (1 - a[..., None]) + np.array(col, float) * a[..., None]


def kunai(S):   # dik çizilir, 40 derece yatırılır
    K = Image.new('RGBA', (S, S)); D = ImageDraw.Draw(K); c = S / 2
    P = lambda *pts: [(c + a * S, b * S) for a, b in pts]
    D.polygon(P((0, .075), (-.088, .40), (-.03, .505), (0, .505)), fill=(250, 251, 255))
    D.polygon(P((0, .075), (.088, .40), (.03, .505), (0, .505)), fill=(150, 162, 186))
    D.rectangle([c - .03 * S, .50 * S, c + .03 * S, .775 * S], fill=(120, 24, 24))
    for k in range(9):   # sargı
        b = .505 + k * .031
        D.polygon(P((-.034, b + .018), (.034, b), (.034, b + .014), (-.034, b + .032)), fill=(38, 16, 20))
    D.ellipse([c - .07 * S, .765 * S, c + .07 * S, .905 * S], outline=(226, 230, 240), width=int(.024 * S))
    return K.rotate(-40, Image.BICUBIC, center=(c, S * .49))


def draw(w, h, cx, title):   # cx: güneşin yatay merkezi (piksel); ölçüler yüksekliğe göre
    y, x = np.mgrid[0:h, 0:w].astype(float)
    img = np.zeros((h, w, 3)) + np.array([30, 24, 30.])
    cy, r = h * .44, h * .335
    d = np.hypot(x - cx, y - cy)
    img = mix(img, [150, 34, 24], np.clip(1 - (d - r) / (h * .33), 0, 1) ** 2 * .55)   # hale
    sun = np.clip((r + noise(w, h, 14, 1, 30) * 9 - d) / 5, 0, 1)
    t = np.clip((y - (cy - r)) / (2 * r), 0, 1)[..., None]
    img = img * (1 - sun[..., None]) + (np.array([255, 120, 42.]) * (1 - t) + np.array([206, 30, 26.]) * t) * sun[..., None]
    img *= (1 + noise(w, h, 256, 2, 2) * .05)[..., None]
    for i, (base, amp, col) in enumerate([(.66, .10, [92, 30, 34]), (.76, .10, [52, 22, 28]), (.87, .08, [18, 13, 17])]):
        g = np.random.default_rng(20 + i); H = np.zeros(w); u = np.linspace(0, 1, w)
        for o, k in enumerate([3, 6, 13, 27, 60]):
            k = round(k * w / h); H += np.interp(u, np.linspace(0, 1, k + 2), g.uniform(-1, 1, k + 2)) * .55 ** o
        top = h * (base - amp * H / np.abs(H).max())
        img = mix(img, col, np.clip((y - top[None, :]) / 4, 0, 1))
        if i < 2: img = mix(img, [[120, 44, 40], [74, 30, 34]][i], np.clip((y - top[None, :]) / (h * .16), 0, 1) * .22)
    img *= np.clip(1.12 - (np.hypot((x - w / 2) / w, (y - h / 2) / h)) ** 2 * .75, 0, 1)[..., None]
    out = Image.fromarray(np.clip(img, 0, 255).astype('uint8')).convert('RGBA')
    K = Image.new('RGBA', (w, h)); K.paste(kunai(h), (int(cx - h / 2), 0)); al = K.getchannel('A')
    ol = al.filter(ImageFilter.MaxFilter(21)).filter(ImageFilter.GaussianBlur(2))
    sh = Image.new('L', (w, h)); sh.paste(ol, (22, 34)); sh = sh.filter(ImageFilter.GaussianBlur(26)).point(lambda v: int(v * .7))
    for col, m in (((10, 4, 8), sh), ((20, 11, 16), ol)):
        L = Image.new('RGBA', (w, h), col); L.putalpha(m); out.alpha_composite(L)
    out.alpha_composite(K)
    if title:
        D = ImageDraw.Draw(out); f = ImageFont.truetype(FONT, int(h * .135))
        for i, s in enumerate(title):
            D.text((h * .085, h * (.30 + .15 * i)), s, font=f, fill=(246, 236, 220), stroke_width=6, stroke_fill=(20, 11, 16))
        D.rectangle([h * .09, h * .645, h * .40, h * .656], fill=(226, 52, 34))
    return out.convert('RGB').resize((w // 2, h // 2), Image.LANCZOS)


draw(2048, 2048, 1024, None).save(os.path.join(R, 'launcher', 'presence_cover.png'), optimize=True)
draw(2048, 1152, 1500, ('CHAKRA', 'WARRIORS')).save(os.path.join(R, 'launcher', 'presence_invite.png'), optimize=True)
