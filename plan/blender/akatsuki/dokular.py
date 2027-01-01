"""Akatsuki ini dokulari -> godot/assets/world_bl/akatsuki2/ak_dizi.png (4 katman): 0 dik damarli magara kayasi, 1 catlak levhali zemin,
2 Gedo Mazo'nun agac damarli govdesi (halka budakli), 3 parca atlasi (iwa2). Kaynak: refs/gedo_mazo (Gedo_Mazo_Akatsuki_Rings, Statue_sumoned). Gri: renk kose boyasindan."""
import numpy as np, os
from PIL import Image
N = 1024; U = os.path.dirname(os.path.abspath(__file__)); Y, X = np.mgrid[0:N, 0:N].astype(np.float32); KOK = 'D:/Naruto 3D Game/godot/assets/world_bl/'


def gur(a, b, s):   # dosenen yumusak gurultu, a satir b sutun
    g = np.pad(np.random.default_rng(s).random((a, b)).astype(np.float32), 3, mode='wrap'); im = Image.fromarray(g).resize(((b + 6) * N // b, (a + 6) * N // a), Image.BICUBIC); y, x = 3 * (((a + 6) * N // a) / (a + 6)), 3 * (((b + 6) * N // b) / (b + 6)); y, x = int(y), int(x); return np.asarray(im)[y:y + N, x:x + N]


bas = lambda v, n: np.round(v * n) / n * .65 + v * .35
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def yaz(ad, v): im = Image.fromarray((np.clip(v, 0, 1) * 255).astype('uint8')).convert('RGB'); im.save(U + '/tex/' + ad + '.png'); return im


# 0 kaya: dik uzun kirik yuzeyler (dosenen gerilmis voronoi), her yuz ayri ton, kirik kenar koyu, yanindaki kenar isikli
def voro(n, m, s, ky, wk):
    r = np.random.default_rng(s); P = [((j + r.uniform(.08, .92)) * N / m, (i + r.uniform(.08, .92)) * N / n) for i in range(n) for j in range(m)]; T = r.uniform(0, 1, len(P)); E = r.uniform(-1, 1, (len(P), 2)); d1 = np.full((N, N), 1e9, np.float32); d2 = d1.copy(); no = np.zeros((N, N), int); ox_ = np.zeros((N, N), np.float32); oy_ = ox_.copy(); XW, YW = X + wk * (gur(9, 14, s + 1) - .5), Y + wk * 1.6 * (gur(9, 14, s + 2) - .5)
    for i, (px, py) in enumerate(P):
        for ox in (-N, 0, N):
            for oy in (-N, 0, N):
                if not (-400 < px + ox < N + 400 and -400 < py + oy < N + 400): continue
                a, b = XW - px - ox, (YW - py - oy) * ky; d = np.hypot(a, b); y = d < d1; d2 = np.where(y, d1, np.minimum(d2, d)); no = np.where(y, i, no); d1 = np.where(y, d, d1); ox_ = np.where(y, a, ox_); oy_ = np.where(y, b, oy_)
    return no, d2 - d1, T[no], (ox_ * E[no][..., 0] + oy_ * E[no][..., 1]) * m / N
n0, k0, t0, e0 = voro(4, 8, 31, .34, 60); n1, k1, t1, e1 = voro(8, 17, 41, .42, 34)
v = .80 + .20 * (bas(t0, 4) - .5) + .10 * (t1 - .5) + .16 * np.clip(e0, -.6, .6) + .08 * (bas(gur(9, 26, 3), 5) - .5)
v = v * (.62 + .38 * ss(1, 8 + 9 * gur(6, 6, 51), k0)) + .07 * np.exp(-((k0 - 24) / 9) ** 2); v *= 1 - .20 * (1 - ss(.5, 4.5, k1)) * ss(.38, .60, gur(5, 7, 52))
A = yaz('kaya', v)
# 1 zemin: duzensiz levhalar (dosenen voronoi), kenari koyu, ust sol kenar isikli
r = np.random.default_rng(5); n = 9; P = np.array([((i + r.uniform(.1, .9)) * N / n, (j + r.uniform(.1, .9)) * N / n) for i in range(n) for j in range(n)]); T = r.uniform(.8, 1.02, len(P)); d1 = np.full((N, N), 1e9, np.float32); d2 = d1.copy(); no = np.zeros((N, N), int); XW, YW = X + 26 * (gur(12, 12, 6) - .5), Y + 26 * (gur(12, 12, 7) - .5)
for i, (px, py) in enumerate(P):
    for ox in (-N, 0, N):
        for oy in (-N, 0, N):
            if not (-300 < px + ox < N + 300 and -300 < py + oy < N + 300): continue
            d = np.hypot(XW - px - ox, YW - py - oy); y = d < d1; d2 = np.where(y, d1, np.minimum(d2, d)); no = np.where(y, i, no); d1 = np.where(y, d, d1)
k = d2 - d1; v = T[no] * (.93 + .14 * bas(gur(14, 14, 8), 5)); v = v * (.42 + .58 * ss(2, 9, k)) + .08 * np.exp(-((k - 15) / 6) ** 2); c = np.abs(gur(16, 16, 9) - .5); v *= 1 - .22 * (1 - ss(.006, .016, c)); B = yaz('zemin', v)
# 2 agac damari: boyuna lifler, ince-kalin murekkep cizgiler, sarmal budaklar
wx = X / N * 13 + 1.5 * (gur(3, 4, 21) - .5) + .5 * (gur(8, 9, 22) - .5); bud = []
for bx, by, br in ((250, 330, 62), (760, 780, 84)):
    dx, dy = (X - bx + N / 2) % N - N / 2, (Y - by + N / 2) % N - N / 2; q = np.hypot(dx, dy * .72); bud.append((q, br, np.arctan2(dy, dx))); wx = wx + np.sign(dx) * .55 * np.exp(-(q / (br * 1.25)) ** 2) * (1 - np.exp(-(np.abs(dx) / 26)))
f = wx - np.floor(wx); e = np.minimum(f, 1 - f); t = np.random.default_rng(6).uniform(.80, 1.04, 64)[(np.floor(wx).astype(int)) % 13]; kal = .035 + .10 * gur(7, 13, 23) ** 2
v = t * (.90 + .2 * bas(gur(5, 34, 24), 6)); v = v * (.40 + .60 * ss(kal * .35, kal, e)) + .08 * np.exp(-((f - kal * 2.4) / .05) ** 2)
f2 = wx * 4.3 + 1.2 * gur(6, 9, 25); f2 = np.abs(f2 - np.round(f2)); v *= 1 - .20 * (1 - ss(.03, .11, f2)) * ss(.42, .62, gur(5, 12, 26))
for q, br, a in bud:   # sarmal budak (kanon: govdede halka halka izler)
    m = 1 - ss(br * .82, br, q); s = (q / br * 4.2 + a / 6.283) % 1; v = v * (1 - m) + m * (.92 - .5 * (1 - ss(.05, .16, np.abs(s - .5)))) ; v *= 1 - .45 * np.exp(-((q - br * .95) / 5) ** 2)
C = yaz('damar', v)
os.makedirs(KOK + 'akatsuki2', exist_ok=True); S = Image.new('RGB', (1024, 4096)); [S.paste(i, (0, j * 1024)) for j, i in enumerate((A, B, C, Image.open(KOK + '../../../plan/blender/iwa2/tex/parca.png').convert('RGB').resize((1024, 1024))))]; S.save(KOK + 'akatsuki2/ak_dizi.png')
D = Image.new('RGB', (1800, 600)); [D.paste(i.resize((600, 600)), (j * 600, 0)) for j, i in enumerate((A, B, C))]; D.save(KOK + '../../../_tmp/tokumu/ak_doku.jpg')
