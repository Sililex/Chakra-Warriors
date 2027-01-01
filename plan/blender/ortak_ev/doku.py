"""Ahsap evli koylerin ortak doku uretimi: firca tonlu siva, kiremit / tahta cati, tas, parca atlasi (cam rengi + koyun amblemi). Leke, catlak yok."""
import numpy as np, os
from PIL import Image, ImageDraw, ImageFont
N = 1024; Y, X = np.mgrid[0:N, 0:N]


def gur(a, b, s):
    g = np.pad(np.random.default_rng(s).random((a, b)).astype(np.float32), 3, mode='wrap'); im = Image.fromarray(g).resize(((b + 6) * N // b, (a + 6) * N // a), Image.BICUBIC); y, x = 3 * N // a, 3 * N // b; return np.asarray(im)[y:y + N, x:x + N]


bas = lambda v, n: np.round(v * n) / n * .6 + v * .4
F = lambda n: ImageFont.truetype('C:/Windows/Fonts/YuGothB.ttc', n)


def yap(koy, on, cati='kiremit', cam=((58, 92, 110), (86, 126, 142)), cita=(84, 62, 46), amblem=None, zemin=(60, 92, 62), yazi=(228, 224, 208), kapi=(104, 76, 52)):
    U = f'D:/Naruto 3D Game/plan/blender/{koy}2/tex/'; os.makedirs(U, exist_ok=True); r = np.random.default_rng(len(koy) * 7)
    yaz = lambda ad, v, ren=(1, 1, 1): Image.fromarray((np.clip(v[..., None] * np.array(ren), 0, 1) * 255).astype('uint8')).save(U + ad + '.png')
    v = bas(gur(4, 5, 1) * .5 + gur(12, 14, 2) * .3 + gur(36, 30, 3) * .2, 7); yaz('siva', .91 + .14 * (v - .5), (1, .99, .97))
    v = bas(gur(7, 7, 4) * .5 + gur(18, 18, 5) * .5, 6); w = .88 + .2 * (v - .5); H = N // 8; s = Y // H; W = N // 6; xx = (X + (s % 2) * W // 2) % W; w *= np.where((Y % H < 7) | (xx < 7), .76, 1) * r.uniform(.92, 1.06, (9, 8))[s % 8, ((X + (s % 2) * W // 2) // W) % 6]; yaz('beton', w)
    if cati == 'kiremit': H, W = N // 22, N // 26; s = Y // H; xx = X % W; t = r.uniform(.86, 1.06, (23, 27))[s % 22, (X // W) % 26]; v = t * (.84 + .2 * np.sin(np.pi * xx / W)) * np.where(Y % H < 6, .6, 1)
    else: H, W = N // 6, N // 16; s = X // W; t = r.uniform(.84, 1.06, (17, 7))[s % 16, ((Y + (s * 61) % H) // H) % 6]; v = t * np.where(X % W < 5, .62, 1) * np.where((Y + (s * 61) % H) % H < 5, .74, 1) * (.95 + .1 * gur(8, 60, 9))
    yaz('kaya', v)
    P = Image.open('D:/Naruto 3D Game/plan/blender/suna2/tex/parca.png').convert('RGB'); K = P.width // 4; d = ImageDraw.Draw(P); kare = lambda i: ((i % 4) * K, (i // 4) * K)
    x, y = kare(0); d.rectangle([x, y, x + K, y + K], cita); m = K // 13; h = K // 2
    for a in (0, 1):
        for b in (0, 1): q = [x + m + a * (h - m // 2), y + m + b * (h - m // 2), x + h - m // 2 + a * (h - m // 2) - 1, y + h - m // 2 + b * (h - m // 2) - 1]; d.rectangle(q, cam[0]); d.polygon([(q[0], q[3]), (q[0], q[1] + (q[3] - q[1]) * .35), (q[0] + (q[2] - q[0]) * .65, q[1]), (q[2], q[1]), (q[0] + (q[2] - q[0]) * .3, q[3])], cam[1])
    x, y = kare(4); d.rectangle([x, y, x + K, y + K], tuple(int(c * .6) for c in kapi)); [d.rectangle([x + 10 + i * K // 5, y + 10, x + (i + 1) * K // 5 - 4, y + K - 10], tuple(int(c * (1 + .06 * (i % 2))) for c in kapi)) for i in range(5)]; [d.rectangle([x, y + int(K * f), x + K, y + int(K * f) + 22], tuple(int(c * .72) for c in kapi)) for f in (.12, .5, .84)]
    x, y = kare(13); d.rectangle([x, y, x + K, y + K], zemin); c = (x + K / 2, y + K / 2)
    if amblem == 'yaprak':   # uc yaprakli cimen amblemi
        R = K * .4; d.ellipse([c[0] - R, c[1] - R, c[0] + R, c[1] + R], None, yazi, int(K * .045))
        for i in range(3):
            a = np.radians(-90 + 120 * i); u = np.array([np.cos(a), np.sin(a)]); n = np.array([-u[1], u[0]]); L = [np.array(c) + u * K * (.03 + .27 * t) + n * K * .085 * np.sin(np.pi * t) * q for q, T in ((1, np.linspace(0, 1, 14)), (-1, np.linspace(1, 0, 14))) for t in T]; d.polygon([tuple(p) for p in L], yazi)
    elif amblem == 'nota': d.ellipse([c[0] - K * .24, c[1] + K * .1, c[0] + K * .04, c[1] + K * .32], yazi); d.rectangle([c[0] - K * .01, c[1] - K * .34, c[0] + K * .045, c[1] + K * .2], yazi); d.polygon([(c[0] + K * .045, c[1] - K * .34), (c[0] + K * .26, c[1] - K * .12), (c[0] + K * .2, c[1] + K * .04), (c[0] + K * .17, c[1] - K * .1), (c[0] + K * .045, c[1] - K * .17)], yazi)
    elif amblem: d.ellipse([x + K * .06, y + K * .06, x + K * .94, y + K * .94], None, yazi, int(K * .03)); d.text((c[0], c[1] - K * .01), amblem, yazi, F(int(K * .62)), 'mm')
    P.save(U + 'parca.png'); D = f'D:/Naruto 3D Game/godot/assets/world_bl/{koy}2/'; os.makedirs(D, exist_ok=True); S = Image.new('RGB', (1024, 4096))
    for i, a in enumerate(('siva', 'kaya', 'beton', 'parca')): S.paste(Image.open(U + a + '.png').convert('RGB').resize((1024, 1024), Image.LANCZOS), (0, i * 1024))
    S.save(D + on + '_dizi.png')


if __name__ == '__main__':
    yap('kusa', 'ks', 'tahta', amblem='yaprak')
    yap('oto', 'ot', 'kiremit', cam=((176, 190, 200), (214, 224, 228)), cita=(70, 56, 46), amblem='nota', zemin=(66, 58, 70), kapi=(86, 64, 48))
    yap('yu', 'yu', 'kiremit', cam=((74, 128, 152), (116, 168, 188)), cita=(112, 80, 54), amblem='忍', zemin=(150, 112, 72), yazi=(52, 38, 28), kapi=(122, 86, 56))
    yap('shimo', 'sm', 'kiremit', cam=((62, 70, 82), (84, 94, 108)), cita=(60, 52, 48), amblem='霜', zemin=(74, 82, 96), kapi=(82, 66, 54))
    yap('taki', 'tk', 'tahta', cam=((44, 40, 40), (62, 58, 56)), cita=(120, 82, 54), amblem='滝', zemin=(236, 232, 222), yazi=(30, 28, 30), kapi=(150, 98, 62))
    yap('nami', 'nm', 'tahta', cam=((70, 88, 92), (110, 130, 130)), cita=(88, 66, 52), amblem='波', zemin=(62, 92, 118), kapi=(108, 78, 58))
    yap('tani', 'tn', 'kiremit', cam=((60, 86, 96), (94, 124, 130)), cita=(92, 68, 48), amblem='谷', zemin=(70, 104, 110), kapi=(112, 80, 52))
    yap('uzushio', 'uz', 'kiremit', cam=((52, 70, 84), (84, 106, 120)), cita=(96, 60, 48), amblem='渦', zemin=(168, 50, 42), kapi=(120, 62, 48))
    yap('tetsu', 'tt', 'kiremit', cam=((196, 164, 104), (226, 198, 140)), cita=(44, 40, 42), amblem='鉄', zemin=(52, 56, 70), kapi=(66, 54, 50))
