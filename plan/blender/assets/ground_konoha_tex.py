"""Konoha zemin dokuları (KURAL: temiz / kaymak zemin yok; "insanlar burada her gün yürüyor"). numpy, döşenebilir (periyodik fBm),
1024 px, dünyada 4 m'lik döşeme. Çıktı _tmp/ground/konoha_<ad>.png + _h (yükseklik) -> godot/assets/world_bl/ground/
  konoha_grass : iki tonlu çimen + koyu / açık öbekler + sararmış leke + çiğnenmiş yerde açılan toprak + ot sapı çizgileri + yaprak / çakıl
  konoha_dirt  : sıkışmış yürüme toprağı: ezilmiş leke, tekerlek / ayak izi, çakıl (gölgeli), ince çatlak, ıslak koyu leke, tohum / yaprak
  konoha_grime : gri kir katmanı (taş döşeme ve toprağın üstüne çarpan): büyük leke, yağmur izi, yağ / ıslak benek
Kullanım: blender -b --python ground_konoha_tex.py"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import numpy as np
import bpy
import asset_kit as K

N = 1024
OUTD = os.path.join(K.ROOT_DIR, "_tmp", "ground")
GOD = os.path.join(K.ROOT_DIR, "godot", "assets", "world_bl", "ground")


def fbm(seed, beta, lo, hi=None):
    rs = np.random.RandomState(seed)
    f = np.fft.fft2(rs.randn(N, N))
    ky = np.fft.fftfreq(N)[:, None] * N; kx = np.fft.fftfreq(N)[None, :] * N
    k = np.sqrt(kx ** 2 + ky ** 2); k[0, 0] = 1
    m = (k >= lo) if hi is None else ((k >= lo) & (k <= hi))
    a = np.real(np.fft.ifft2(f / k ** beta * m))
    return (a - a.mean()) / (a.std() + 1e-9)


def ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def save(name, rgb, gray=False):
    rgb = np.clip(rgb, 0, 1)
    if gray:
        rgb = np.dstack([rgb, rgb, rgb])
    o = np.dstack([rgb, np.ones((N, N))]).astype(np.float32)
    img = bpy.data.images.new(name, N, N, alpha=False)
    img.pixels = o[::-1].ravel()
    for d in (OUTD, GOD):
        os.makedirs(d, exist_ok=True)
        img.filepath_raw = os.path.join(d, name + ".png"); img.file_format = 'PNG'; img.save()
    print("TEX", name, "ort", [round(float(c), 3) for c in rgb.reshape(-1, 3).mean(0)] if not gray else round(float(rgb.mean()), 3))


def dots(rs, count, rmin, rmax):
    """döşenebilir yuvarlak benekler: (maske, yükseklik, kimlik)"""
    m = np.zeros((N, N)); hgt = np.zeros((N, N)); idv = np.zeros((N, N))
    yy, xx = np.mgrid[0:N, 0:N]
    for i in range(count):
        cx, cy = rs.uniform(0, N, 2); r = rs.uniform(rmin, rmax)
        x0, x1 = int(cx - r - 2), int(cx + r + 3); y0, y1 = int(cy - r - 2), int(cy + r + 3)
        ys = np.arange(y0, y1) % N; xs = np.arange(x0, x1) % N
        dy = (np.arange(y0, y1) - cy)[:, None]; dx = (np.arange(x0, x1) - cx)[None, :]
        e = rs.uniform(0.6, 1.0)
        d = np.sqrt((dx / r) ** 2 + (dy / (r * e)) ** 2)
        a = np.clip(1.0 - d, 0, 1)
        sub = np.ix_(ys, xs)
        mm = (a > 0)
        m[sub] = np.maximum(m[sub], mm * 1.0)
        hgt[sub] = np.maximum(hgt[sub], np.sqrt(a))
        idv[sub] = np.where(mm, rs.uniform(0, 1), idv[sub])
    return m, hgt, idv


def strokes(rs, count, L, W):
    """ot sapı çizgileri: kısa eğik çizgiler (döşenebilir)"""
    m = np.zeros((N, N))
    for i in range(count):
        cx, cy = rs.uniform(0, N, 2); a = rs.uniform(-0.6, 0.6) + math.pi * 0.5; l = rs.uniform(L * 0.5, L)
        for t in np.linspace(0, 1, int(l)):
            x = int(cx + math.cos(a) * l * t) % N; y = int(cy - math.sin(a) * l * t) % N
            m[y, x] = max(m[y, x], 1.0 - t * 0.6)
            if W > 1:
                m[y, (x + 1) % N] = max(m[y, (x + 1) % N], 0.6 - t * 0.4)
    return m


def grass():
    rs = np.random.RandomState(11)
    big = fbm(1, 1.6, 1, 6); mid = fbm(2, 1.3, 6, 40); fine = fbm(3, 0.8, 40)
    # renk: sıcak orta yeşil, koyu öbek, açık uç
    dark = np.array([0.30, 0.44, 0.13]); base = np.array([0.45, 0.60, 0.20]); lite = np.array([0.66, 0.74, 0.30]); dry = np.array([0.74, 0.70, 0.38])
    t = np.clip(0.5 + 0.22 * mid + 0.12 * fine + 0.1 * big, 0, 1)[..., None]
    col = dark * (1 - t) + base * t
    col = col * (1 - ss(0.75, 1.0, t)) + lite * ss(0.75, 1.0, t)
    dryk = ss(0.8, 1.6, fbm(4, 1.5, 2, 16))[..., None] * 0.65
    col = col * (1 - dryk) + dry * dryk
    # çiğnenmiş: toprak görünür (benekli, düzensiz kenar)
    soil = np.array([0.42, 0.33, 0.22])
    bare = ss(1.75, 2.3, fbm(5, 1.4, 2, 20) + 0.35 * fine)[..., None] * 0.7
    col = col * (1 - bare) + soil * (0.85 + 0.25 * fine[..., None] * 0.3) * bare
    # ot sapları
    st_d = strokes(rs, 5200, 22, 2); st_l = strokes(rs, 3500, 16, 1)
    col = col * (1 - st_d[..., None] * 0.35)
    col = col + (lite * 1.15 - col) * st_l[..., None] * 0.45 * (1 - bare)
    # yonca / çiçek benekleri, kuru yaprak, çakıl
    lm, lh, li = dots(rs, 110, 4, 8)
    leaf = np.where(li[..., None] > 0.5, np.array([0.55, 0.40, 0.18]), np.array([0.70, 0.55, 0.22]))
    col = col * (1 - lm[..., None] * 0.6) + leaf * lm[..., None] * 0.6
    pm, ph, pi = dots(rs, 180, 2.5, 6)
    peb = (0.48 + 0.25 * pi[..., None]) * np.array([1.0, 0.97, 0.9])
    col = col * (1 - pm[..., None]) + peb * (0.75 + 0.35 * ph[..., None]) * pm[..., None]
    hgt = 0.5 + 0.18 * mid + 0.12 * fine + 0.25 * st_d - 0.25 * bare[..., 0] + 0.3 * ph
    save("konoha_grass", col); save("konoha_grass_h", np.clip(hgt, 0, 1), gray=True)


def dirt():
    rs = np.random.RandomState(21)
    big = fbm(21, 1.6, 1, 6); mid = fbm(22, 1.2, 6, 50); fine = fbm(23, 0.7, 50)
    base = np.array([0.80, 0.69, 0.50]); dark = np.array([0.66, 0.55, 0.39]); lite = np.array([0.88, 0.79, 0.60])
    t = np.clip(0.5 + 0.2 * mid + 0.1 * fine + 0.12 * big, 0, 1)[..., None]
    col = dark * (1 - t) + base * t
    col = col * (1 - ss(0.72, 1.0, t)) + lite * ss(0.72, 1.0, t) * 1.0
    # ezilmiş yürüme izi: düz, biraz açık ve pürüzsüz yamalar (ayak tabanı boyu)
    foot_m, _, _ = dots(rs, 160, 10, 18)
    col = col * (1 - foot_m[..., None] * 0.18) + lite * foot_m[..., None] * 0.18
    # ıslak / koyu leke
    wet = ss(1.3, 2.0, fbm(24, 1.5, 2, 14))[..., None]
    col = col * (1 - wet * 0.25)
    # ince çatlaklar: gürültü sıfır geçişleri
    cr = np.exp(-(fbm(25, 1.3, 4, 30) / 0.035) ** 2) * ss(0.2, 1.0, fbm(26, 1.4, 2, 10))
    col = col * (1 - cr[..., None] * 0.45)
    # çakıl: açık üst, koyu gölge (güneş sol üstten)
    pm, ph, pi = dots(rs, 160, 2.0, 4.5)
    sh = np.roll(np.roll(pm, 2, 0), 2, 1) * (1 - pm)
    peb = (0.36 + 0.2 * pi[..., None]) * np.array([1.0, 0.95, 0.88])
    col = col * (1 - sh[..., None] * 0.35)
    col = col * (1 - pm[..., None] * 0.85) + peb * (0.75 + 0.35 * ph[..., None]) * pm[..., None] * 0.85
    # tohum / yaprak kırıntısı / ot sapı
    lm, lh, li = dots(rs, 160, 3, 7)
    col = col * (1 - lm[..., None] * 0.7) + np.array([0.45, 0.42, 0.18]) * lm[..., None] * 0.7
    st = strokes(rs, 700, 14, 1)
    col = col * (1 - st[..., None] * 0.25) + np.array([0.40, 0.48, 0.20]) * st[..., None] * 0.25
    hgt = 0.45 + 0.12 * mid + 0.1 * fine - 0.25 * cr - 0.08 * foot_m + 0.45 * ph
    save("konoha_dirt", col); save("konoha_dirt_h", np.clip(hgt, 0, 1), gray=True)


def grime():
    rs = np.random.RandomState(31)
    big = fbm(31, 1.7, 1, 5); mid = fbm(32, 1.3, 5, 40); fine = fbm(33, 0.8, 40)
    g = 1.0 - 0.18 * ss(0.4, 1.6, big) - 0.12 * ss(0.6, 1.6, mid) - 0.05 * fine * 0.5
    om, oh, oi = dots(rs, 40, 8, 26)    # yağ / ıslak benek
    g = g * (1 - om * (0.12 + 0.12 * oi))
    sm_, _, _ = dots(rs, 900, 1.0, 2.5)  # ince kir taneleri
    g = g * (1 - sm_ * 0.2)
    save("konoha_grime", np.clip(g, 0, 1), gray=True)


grass(); dirt(); grime()
print("GROUND_OK")
