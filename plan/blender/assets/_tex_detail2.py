"""Bina ayrıntı dokuları v2 (2026-12-15, "evler plastik / aşırı temiz" şikâyeti): _tex_detail.py'nin yerine geçecek
boyalı (anime cel uyumlu) döşenen dokular. Eski D_* dokularının sapması 0,02-0,09 idi (neredeyse düz); bunlarda
belirgin desen: sıva lekeleri + kılcal çatlak + soluk akıntı, ahşap damar + tahta tonları + budak + çivi, kiremit
tek tek ton / renk kayması + sıra gölgesi, taş blok tonları + derz, beton kalıp izi + bağ deliği, metal boya kavlaması
+ pas akıntısı, kâğıt lif + sararma.
Çıktı: _tmp/assets/tex/detail2/D_<ad>.png ve D_<ad>_hi.png (1024, döşenebilir, RENKLİ; doğrusal ortalama 0,80 / 0,93 —
_tex_map ton koruma çarpanı aynen geçerli: ortalama görünen renk eski renk, yalnız desen eklenir).
Kullanım (Blender gerekmez): python _tex_detail2.py"""
import os, json
import numpy as np
from PIL import Image

ROOT = r"D:\Naruto 3D Game"
OUT = os.path.join(ROOT, "_tmp", "assets", "tex", "detail2")
N = 1024


def fbm(seed, beta=2.0, lo=1, n=N, aniso=(1.0, 1.0)):
    rs = np.random.RandomState(seed)
    f = np.fft.fft2(rs.randn(n, n))
    ky = np.fft.fftfreq(n)[:, None] * n * aniso[1]; kx = np.fft.fftfreq(n)[None, :] * n * aniso[0]
    k = np.sqrt(kx ** 2 + ky ** 2); k[0, 0] = 1
    a = np.real(np.fft.ifft2(f / k ** beta * (np.sqrt((kx / aniso[0]) ** 2 + (ky / aniso[1]) ** 2) >= lo)))
    return (a - a.mean()) / (a.std() + 1e-9)


def poster(a, levels, soft=0.08):
    """boyalı leke: gürültüyü yumuşak kenarlı basamaklara böl (cel)."""
    out = np.zeros_like(a)
    for t in levels:
        out += 1 / (1 + np.exp(-(a - t) / soft))
    return out / len(levels)


def blur(a, r=2):
    k = np.exp(-np.arange(-3 * r, 3 * r + 1) ** 2 / (2 * r * r)); k /= k.sum()
    for ax in (0, 1):
        a = sum(np.roll(a, i - 3 * r, axis=ax) * w for i, w in enumerate(k))
    return a


def cracks(seed, n_lines, width=1.2, length=(60, 220), branch=0.3, vertical_bias=0.0):
    """kılcal çatlak: rastgele yürüyüş çizgileri (döşenebilir, sarar)."""
    rs = np.random.RandomState(seed)
    m = np.zeros((N, N))
    for _ in range(n_lines):
        x, y = rs.uniform(0, N, 2); ang = rs.uniform(0, 2 * np.pi)
        if vertical_bias:
            ang = np.pi / 2 + rs.uniform(-1, 1) * (1 - vertical_bias) * np.pi / 2
        for s in range(rs.randint(*length)):
            ang += rs.normal(0, 0.12)
            if vertical_bias:
                ang += (np.pi / 2 - (ang % np.pi)) * 0.15 * vertical_bias
            x = (x + np.cos(ang)) % N; y = (y + np.sin(ang)) % N
            m[int(y), int(x)] = 1
            if rs.rand() < branch * 0.01:
                ang += rs.choice([-1, 1]) * 0.9
    return np.clip(blur(m, width) * 6, 0, 1)


def streaks(seed, n, length=(0.2, 0.6), width=(3, 14)):
    """aşağı doğru incelen akıntı izleri (v yukarı = satır 0 üst)."""
    rs = np.random.RandomState(seed)
    yy, xx = np.mgrid[0:N, 0:N]
    m = np.zeros((N, N))
    for _ in range(n):
        x0 = rs.uniform(0, N); y0 = rs.uniform(0, N); L = rs.uniform(*length) * N; w = rs.uniform(*width)
        dx = ((xx - x0 + N / 2) % N) - N / 2
        dy = (yy - y0) % N
        t = np.clip(dy / L, 0, 1)
        prof = np.exp(-(dx / (w * (1 - 0.6 * t))) ** 2) * (dy < L) * (1 - t) ** 0.7
        m = np.maximum(m, prof * rs.uniform(0.5, 1.0))
    return m


def rgb(v, tint=(1, 1, 1)):
    return np.dstack([v * tint[0], v * tint[1], v * tint[2]])


def hue(seed, amt, lo=3):
    """yavaş renk kayması: sıcak / soğuk."""
    a = fbm(seed, 2.2, lo)
    return np.dstack([1 + amt * a, 1 + amt * 0.2 * a, 1 - amt * a])


# ------------------------------------------------------------------ malzemeler
def plaster():
    big = poster(fbm(11, 2.0, 2), [-0.6, 0.3, 1.1], 0.12)          # boyalı leke tabakaları
    fine = fbm(12, 0.8, 60)
    trowel = poster(fbm(13, 1.8, 6, aniso=(1.0, 0.5)), [0.2], 0.2)  # mala izi (yatay basık)
    v = 0.88 - 0.16 * big + 0.04 * trowel + 0.03 * fine
    v -= 0.14 * cracks(14, 12, 0.7, (30, 110), vertical_bias=0.4)
    v -= 0.07 * blur(streaks(15, 22, (0.15, 0.5), (4, 16)), 2)    # soluk yağmur izi
    sp = np.random.RandomState(16).rand(N, N) > 0.9985
    v -= 0.18 * np.clip(blur(sp.astype(float), 1.2) * 8, 0, 1)    # benek / çukurcuk
    return rgb(v) * hue(17, 0.018)


def wood():
    yy, xx = np.mgrid[0:N, 0:N] / N
    nb = 8                                                           # dikey tahtalar (eski dokuyla aynı yön)
    bi = np.floor(xx * nb).astype(int)
    rs = np.random.RandomState(21)
    tone = rs.uniform(-0.10, 0.10, nb)[bi]
    warm = rs.uniform(-0.05, 0.05, nb)[bi]
    off = rs.uniform(0, 1, nb)[bi]
    lx = (xx * nb) % 1.0
    g = fbm(22, 1.6, 4, aniso=(6.0, 0.25))                           # damar: dikey uzun
    grain = np.sin((lx * 9 + 0.9 * g + off * 7) * np.pi * 2)
    grain = poster(grain, [0.55], 0.12)
    v = 0.84 + tone - 0.20 * grain - 0.03 * fbm(23, 1.0, 30)
    seam = np.exp(-((lx - 0.0) / 0.012) ** 2) + np.exp(-((lx - 1.0) / 0.012) ** 2)
    v -= 0.42 * seam
    v += 0.05 * np.exp(-((lx - 0.03) / 0.01) ** 2)                   # yuvarlanmış tahta kenarı
    # uç derzleri (kademeli)
    joint_y = (rs.uniform(0, 1, nb)[bi] + 0.0) % 1.0
    v -= 0.35 * np.exp(-(((yy - joint_y + 0.5) % 1.0 - 0.5) / 0.004) ** 2)
    # budak + çivi
    for k in range(10):
        cx, cy = rs.uniform(0, 1, 2); r = rs.uniform(0.008, 0.02)
        d = np.sqrt((((xx - cx + 0.5) % 1) - 0.5) ** 2 + ((((yy - cy + 0.5) % 1) - 0.5) / 1.8) ** 2)
        v -= 0.25 * np.exp(-(d / r) ** 2) - 0.08 * np.exp(-((d - r * 1.6) / (r * 0.5)) ** 2)
    for b in range(nb):
        for jy in (0.08, 0.58):
            cx = (b + 0.5) / nb; cy = (joint_y[0, 0] * 0 + jy + b * 0.13) % 1
            d = np.sqrt((((xx - cx + 0.5) % 1) - 0.5) ** 2 + (((yy - cy + 0.5) % 1) - 0.5) ** 2)
            v -= 0.35 * (d < 0.0035)
    v -= 0.06 * blur(streaks(24, 14, (0.2, 0.6), (3, 9)), 1)
    c = rgb(v) * np.dstack([1 + warm, 1 + 0.3 * warm, 1 - warm])
    return c


def roof_tile():
    yy, xx = np.mgrid[0:N, 0:N] / N
    rows, cols = 8, 8                                                # eski D_M_roof_tile ile aynı ızgara (2 m = 8 x 8)
    rs = np.random.RandomState(31)
    ry = np.floor(yy * rows).astype(int); shift = (ry % 2) * 0.5
    cx = np.floor((xx * cols + shift) % cols).astype(int)
    idx = ry * cols + cx
    tone = rs.uniform(-0.13, 0.11, rows * cols)[idx]
    hshift = rs.uniform(-0.08, 0.08, rows * cols)[idx]
    old = (rs.rand(rows * cols) < 0.12)[idx]                         # birkaç eski / soluk kiremit
    ly = (yy * rows) % 1.0; lx = (xx * cols + shift) % 1.0
    v = 0.86 + tone + 0.10 * old
    v -= 0.30 * np.clip((ly - 0.82) / 0.18, 0, 1) ** 1.5             # alt kenarda üst sıranın gölgesi (satır 0 üst)
    v += 0.06 * np.exp(-((ly - 0.05) / 0.04) ** 2)                   # üst kenar ışığı
    v -= 0.30 * (np.exp(-(lx / 0.02) ** 2) + np.exp(-((lx - 1) / 0.02) ** 2))  # yan derz
    v += 0.05 * np.sin(lx * np.pi) - 0.025                           # kıvrık kiremit yuvarlaklığı
    v -= 0.05 * poster(fbm(32, 1.5, 8), [0.8], 0.15)                 # leke
    v -= 0.025 * fbm(33, 0.9, 40)
    dirt = np.clip((ly - 0.6) / 0.4, 0, 1) * poster(fbm(34, 1.4, 10), [0.0], 0.3)
    v -= 0.08 * dirt                                                 # sıraların alt kenarında biriken kir
    c = rgb(v) * np.dstack([1 + hshift, 1 + 0.2 * hshift, 1 - hshift])
    moss = poster(fbm(35, 1.6, 6), [1.3], 0.2) * np.clip((ly - 0.55) / 0.45, 0, 1)
    c = c * (1 - 0.35 * moss[..., None]) + 0.35 * moss[..., None] * np.array([0.62, 0.78, 0.45])[None, None] * v[..., None]
    return c


def stone():
    yy, xx = np.mgrid[0:N, 0:N] / N
    rows = 8
    rs = np.random.RandomState(41)
    ry = np.floor(yy * rows).astype(int)
    widths = rs.uniform(0.6, 1.4, (rows, 6)); widths /= widths.sum(1, keepdims=True)
    edges = np.cumsum(widths, 1)
    shift = rs.uniform(0, 1, rows)[ry]
    u = (xx + shift) % 1.0
    ci = np.zeros_like(xx, dtype=int)
    for k in range(5):
        ci += (u > edges[ry, k]).astype(int)
    idx = ry * 6 + ci
    tone = rs.uniform(-0.14, 0.12, rows * 6)[idx]
    hs = rs.uniform(-0.05, 0.05, rows * 6)[idx]
    left = np.where(ci > 0, edges[ry, np.maximum(ci - 1, 0)], 0.0)
    right = edges[ry, ci]
    lx = np.minimum(u - left, right - u)
    ly = np.minimum((yy * rows) % 1, 1 - (yy * rows) % 1) / rows
    d = np.minimum(lx, ly)
    jag = 0.004 * fbm(42, 1.2, 20)
    v = 0.86 + tone - 0.03 * fbm(43, 1.0, 30)
    v -= 0.45 * (d < 0.006 + jag)                                    # derz
    v += 0.07 * ((d > 0.006 + jag) & (d < 0.014 + jag))             # yontulmuş açık kenar
    v -= 0.08 * poster(fbm(44, 1.6, 6), [0.9], 0.15)                 # leke
    v -= 0.10 * cracks(45, 8, 0.8, (20, 70))
    return rgb(v) * np.dstack([1 + hs, 1 + 0.3 * hs, 1 - hs])


def concrete():
    yy, xx = np.mgrid[0:N, 0:N] / N
    v = 0.86 - 0.08 * poster(fbm(51, 2.0, 2), [-0.4, 0.6], 0.15) - 0.03 * fbm(52, 0.9, 50)
    v -= 0.18 * (np.exp(-(((yy * 3) % 1 - 0.0) / 0.006) ** 2) + np.exp(-(((xx * 2) % 1) / 0.004) ** 2))  # kalıp izi
    for gy in range(3):
        for gx in range(4):
            cy = (gy + 0.5) / 3; cx = (gx + 0.5) / 4
            d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
            v -= 0.35 * (d < 0.007) + 0.06 * np.exp(-((xx - cx) / 0.006) ** 2) * (yy > cy) * np.exp(-(yy - cy) / 0.12)
    v -= 0.12 * blur(streaks(53, 18, (0.2, 0.7), (4, 18)), 2)
    v -= 0.10 * cracks(54, 6, 0.8, (60, 200), vertical_bias=0.5)
    return rgb(v) * hue(55, 0.012)


def metal():
    paint = poster(fbm(61, 1.8, 5), [1.05], 0.06)                   # kavlamış boya adaları
    v = 0.86 - 0.02 * fbm(62, 0.8, 40) - 0.03 * fbm(63, 1.0, 20, aniso=(0.2, 4.0))
    rust = blur(streaks(64, 16, (0.2, 0.6), (3, 10)), 1) + 0.9 * paint
    c = rgb(v)
    rc = np.array([0.95, 0.62, 0.38])
    r = np.clip(rust, 0, 1)[..., None]
    c = c * (1 - 0.55 * r) + 0.55 * r * rc[None, None] * v[..., None]
    c -= 0.18 * paint[..., None] * 0.6
    sc = cracks(65, 30, 0.6, (10, 50))
    c += 0.10 * sc[..., None]                                       # parlak çizik
    return c


def paper():
    yy, xx = np.mgrid[0:N, 0:N] / N
    fib = fbm(71, 0.7, 80, aniso=(0.3, 3.0))
    v = 0.90 + 0.025 * fib - 0.05 * poster(fbm(72, 2.0, 3), [0.5], 0.2)
    stain = poster(fbm(73, 1.8, 4), [1.2], 0.05)
    ring = np.clip(blur(stain, 3) - stain, 0, 1)
    v -= 0.06 * stain + 0.20 * ring                                 # su lekesi halkası
    c = rgb(v)
    yel = np.clip(0.5 + 0.5 * fbm(74, 2.2, 2), 0, 1)[..., None]
    c *= 1 - 0.07 * yel * np.array([0.0, 0.3, 1.0])[None, None]     # sararma
    return c


GEN = {"M_plaster": plaster, "M_wood": wood, "M_roof_tile": roof_tile, "M_stone": stone, "M_concrete": concrete,
       "M_metal_dark": metal, "M_paper": paper}


def to_srgb(lin):
    lin = np.clip(lin, 0, 1)
    return np.where(lin <= 0.0031308, lin * 12.92, 1.055 * lin ** (1 / 2.4) - 0.055)


def norm_mean(c, mean):
    """doğrusal ortalamayı tutturur; açık uçta sıkıştırarak (1'i aşmasın)."""
    c = np.clip(c, 0.02, None)
    for _ in range(6):
        c = c * (mean / c.mean())
        c = np.where(c > 0.97, 0.97 + (c - 0.97) * 0.2, c)
    return np.clip(c, 0, 1)


def main():
    os.makedirs(OUT, exist_ok=True)
    stats = {}
    for name, fn in GEN.items():
        c = fn()
        lo = norm_mean(c, 0.80)
        hi = norm_mean(1 - (1 - lo) * 0.45, 0.93)
        for tag, a in (("", lo), ("_hi", hi)):
            Image.fromarray((to_srgb(a) * 255 + 0.5).astype(np.uint8), "RGB").save(os.path.join(OUT, "D_%s%s.png" % (name, tag)))
            stats[name + tag] = [float(a.mean()), float(a.std()), float(a.min()), float(a.max())]
        print("TEX2", name, "mean=%.3f std=%.3f" % (lo.mean(), lo.std()))
    json.dump(stats, open(os.path.join(OUT, "stats.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
