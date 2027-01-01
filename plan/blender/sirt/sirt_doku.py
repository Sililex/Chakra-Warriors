"""Sırt / bel eşyalarının ORTAK doku atlası (1024 px, bütün türler aynı dokuyu paylaşır). Yalnız numpy + PIL: Blender gerekmez.
Boyama dili: 2-3 net ton, elle çekilmiş çizgi, aşınma; plastik parlaklık ve fotoğraf dokusu yok.
TON bölgeleri nötr (açık gri) boyanır: oyunda oyuncunun seçtiği renkle çarpılır. Diğerleri kendi rengindedir.
Desenler bu oyun için çizildi (kum tepesi dalgası, sashiko yıldızı, yaprak brokarı, rüzgâr çizgileri).
Kullanım: python plan/blender/sirt/sirt_doku.py  ->  godot/assets/back_bl/sirt_atlas.png + _tmp/sirt/bl/atlas.json"""
import os, json, math
import numpy as np
from PIL import Image

ROOT = r"D:\Naruto 3D Game"
OUT = os.path.join(ROOT, "godot", "assets", "back_bl")
TMP = os.path.join(ROOT, "_tmp", "sirt", "bl")
S = 1024
PAD = 3


# ------------------------------------------------------------------ yardımcılar
def ss(a, b, x):
    t = np.clip((x - a) / (b - a + 1e-12), 0, 1)
    return t * t * (3 - 2 * t)


def gur(h, w, seed, beta=2.0, lo=1.0, sx=1.0, sy=1.0):
    """Döşenebilir gürültü 0..1 (FFT): sx, sy büyüdükçe o yönde uzar."""
    r = np.random.default_rng(seed)
    fy = np.fft.fftfreq(h)[:, None] * h * sy
    fx = np.fft.fftfreq(w)[None, :] * w * sx
    k = np.sqrt(fx * fx + fy * fy)
    a = np.where(k < lo, 0, 1.0 / np.maximum(k, 1e-6) ** (beta / 2))
    n = np.fft.ifft2(np.fft.fft2(r.standard_normal((h, w))) * a).real
    n = (n - n.mean()) / (n.std() + 1e-9)
    return np.clip(n * 0.22 + 0.5, 0, 1)


def ton3(n, a=0.38, b=0.62, yum=0.035, koyu=0.80, orta=0.91, acik=1.0):
    """Gürültüyü üç net tona indir."""
    return koyu + (orta - koyu) * ss(a - yum, a + yum, n) + (acik - orta) * ss(b - yum, b + yum, n)


def st(h, w):
    t, s = np.mgrid[0:h, 0:w].astype(float)
    return (s + 0.5) / w, (t + 0.5) / h


def rgb(g, c=(1, 1, 1)):
    g = np.asarray(g)
    return np.dstack([g * c[0], g * c[1], g * c[2]])


def kar(a, b, m):
    return a * (1 - m[..., None]) + np.asarray(b, float) * m[..., None]


def cizgi(d, kal, yum=0.8):
    """d: piksel uzaklığı -> çizgi maskesi"""
    return 1 - ss(kal * 0.5, kal * 0.5 + yum, np.abs(d))


def dikis(im, y, adim=11, bos=0.38, kal=2.0, renk=(0.86, 0.80, 0.64), faz=0.0):
    """Yatay dikiş sırası: gölgeli kısa iplikler"""
    h, w, _ = im.shape
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    n = max(1, round(w / adim))
    p = (xx / w * n + faz) % 1.0
    on = ss(0.0, 0.08, p) * (1 - ss(1 - bos - 0.08, 1 - bos, p))
    im = kar(im, im * 0.62, cizgi(yy - y - 1.3, kal + 1.2) * on * 0.9)
    return kar(im, renk, cizgi(yy - y, kal) * on)


def voronoi(h, w, n, seed, bukme=0.0):
    """F2-F1 (piksel): çatlak ağı. İki yönde döşenir."""
    r = np.random.default_rng(seed)
    p = r.random((n, 2)) * [w, h]
    P = np.concatenate([p + [dx * w, dy * h] for dx in (-1, 0, 1) for dy in (-1, 0, 1)])
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    if bukme:
        xx = xx + (gur(h, w, seed + 5, 2.4, 2) - 0.5) * bukme
        yy = yy + (gur(h, w, seed + 6, 2.4, 2) - 0.5) * bukme
    f1 = np.full((h, w), 1e9); f2 = np.full((h, w), 1e9)
    for q in P:
        if q[0] < -60 or q[0] > w + 60 or q[1] < -60 or q[1] > h + 60:
            continue
        d = np.hypot(xx - q[0], yy - q[1])
        yeni = d < f1
        f2 = np.where(yeni, f1, np.minimum(f2, d))
        f1 = np.where(yeni, d, f1)
    return f2 - f1


# ------------------------------------------------------------------ boyacılar (h, w, tohum) -> h x w x 3
def kabak_govde(h, w, sd):
    """s: dipten ağza, t: çevre. Kurumuş kum kabuğu + alt haznede kum tepesi kuşağı, boğazda ince halkalar."""
    s, t = st(h, w)
    g = ton3(gur(h, w, sd, 3.6, 2, 0.8, 1.3), 0.36, 0.60, 0.03, 0.80, 0.91, 1.0)
    g *= 0.97 + 0.06 * gur(h, w, sd + 1, 1.0, 30)                       # kum tanesi
    akis = gur(h, w, sd + 2, 3.2, 3, 0.35, 3.5)                          # ağızdan aşağı akmış kum izi
    g *= 1 - 0.10 * ss(0.60, 0.64, akis)
    ben = gur(h, w, sd + 3, 0.4, 60)
    g = np.where(ben > 0.93, g * 0.84, np.where(ben < 0.05, np.minimum(g * 1.07, 1.0), g))
    g *= 1 - 0.20 * ss(0.10, 0.0, s)                                     # dip kirli
    im = rgb(g, (1.0, 0.985, 0.96))
    # kum tepesi kuşağı
    s0, s1 = 0.17, 0.345
    u = (s - s0) / (s1 - s0)
    boya = np.zeros((h, w))
    px = 1.0 / (w * (s1 - s0))
    for c in (-0.06, 0.02, 0.98, 1.06):
        boya = np.maximum(boya, 1 - ss(0.018, 0.018 + px * 1.5, np.abs(u - c)))
    n = 9
    k = (t * n) % 1.0
    # iki sıra tepe: önde dik yüzlü büyük, arkada küçük; tepelerin gövdesinde rüzgâr çizgileri
    tepe = 0.10 + 0.62 * np.where(k < 0.68, (k / 0.68) ** 1.7, ((1 - k) / 0.32) ** 1.25)
    ic = ss(0, px * 2, tepe - u) * ss(0.07, 0.07 + px * 2, u)
    cizik = 0.5 + 0.5 * np.sin((u - tepe * 0.92) * 58)
    boya = np.maximum(boya, ic * np.where(tepe - u < 0.10, 1.0, ss(0.40, 0.62, cizik)))
    k2 = (t * n + 0.40) % 1.0
    d = np.hypot((k2 - 0.5) / n * 2.9, (u - 0.78) * 0.36)                 # tepelerin arasında güneş
    boya = np.maximum(boya, (1 - ss(0.040, 0.046, d)))
    boya = np.where((d > 0.056) & (d < 0.066), 1.0, boya)
    for c, kl in ((0.60, 0.005), (0.615, 0.003), (0.905, 0.006)):
        boya = np.maximum(boya, 1 - ss(kl, kl + 0.003, np.abs(s - c)))
    asin = ss(0.26, 0.34, gur(h, w, sd + 9, 2.4, 6))                      # boya yer yer dökülmüş
    boya *= 0.25 + 0.75 * asin
    im = kar(im, im * np.array([0.27, 0.20, 0.21]), boya)
    # çatlaklar: yalnız öbek öbek
    ca = voronoi(h, w, 85, sd + 20, 26)
    yer = ss(0.50, 0.60, gur(h, w, sd + 21, 2.2, 2))
    c1 = (1 - ss(1.0, 2.4, ca)) * yer
    im = kar(im, im * 0.45, c1)
    im = np.clip(kar(im, im * 1.10, (ss(2.4, 3.2, ca) - ss(4.4, 5.6, ca)) * yer * 0.8), 0, 1)
    ince = voronoi(h, w, 380, sd + 30, 14)
    im = kar(im, im * 0.72, (1 - ss(0.5, 1.5, ince)) * ss(0.58, 0.64, gur(h, w, sd + 22, 2.0, 3)))
    return im


def kum_kabuk(h, w, sd):
    g = ton3(gur(h, w, sd, 3.0, 3), 0.40, 0.62, 0.03, 0.70, 0.84, 0.95)
    b = gur(h, w, sd + 1, 0.3, 24)
    g = np.where(b > 0.80, g * 0.80, np.where(b < 0.17, g * 1.07, g))
    ca = voronoi(h, w, 26, sd + 2, 12)
    g *= 1 - 0.45 * (1 - ss(0.8, 2.0, ca))
    return rgb(np.clip(g, 0, 1), (1, 0.98, 0.94))


def mantar(h, w, sd):
    im = rgb(ton3(gur(h, w, sd, 3.0, 3), 0.42, 0.6, 0.03, 0.80, 0.90, 1.0), (0.80, 0.62, 0.41))
    b = gur(h, w, sd + 1, 1.8, 7, 1.4, 0.9)
    return kar(im, (0.42, 0.28, 0.17), ss(0.74, 0.78, b))


def _dokuma(h, w, sd, adim=4):
    yy, xx = np.mgrid[0:h, 0:w]
    a = ((xx // (adim // 2)) + (yy // (adim // 2))) % 2
    return 1 - 0.045 * a


def kusak(h, w, sd):
    """Omuz kuşağı: çivit mavisi kalın kumaş, uzunlamasına kıvrım, beyaz iplikle sashiko yıldızı"""
    s, t = st(h, w)
    kv = gur(h, w, sd, 2.2, 1, 0.25, 5.0)
    g = ton3(kv, 0.40, 0.60, 0.03, 0.62, 0.84, 1.0) * _dokuma(h, w, sd)
    im = rgb(g, (0.235, 0.295, 0.42))
    n = 14
    a = (s * n) % 1.0 - 0.5
    b = (t - 0.5) * h / (w / n)
    r = np.hypot(a, b); an = np.arctan2(b, a)
    px = n / w
    m = np.zeros((h, w))
    for k in range(4):                                                    # sekiz kollu yıldız: çapraz iplikler
        d = np.abs(np.sin(an - k * math.pi / 4)) * r
        kes = ss(0.0, 0.2, np.sin(r * 58) + 0.75)
        m = np.maximum(m, (1 - ss(px * 0.7, px * 1.6, d)) * kes * (r < (0.40 if k % 2 == 0 else 0.28)) * (r > 0.05))
    im = kar(im, (0.82, 0.83, 0.80), m * 0.95)
    solma = ss(0.62, 0.72, gur(h, w, sd + 4, 1.6, 5))
    im = kar(im, (0.40, 0.46, 0.56), solma * 0.35)
    for y in (h * 0.09, h * 0.91):
        im = dikis(im, y, 9, 0.42, 1.6, (0.80, 0.81, 0.78))
    e = np.minimum(t, 1 - t) * h
    return im * (1 - 0.35 * (1 - ss(1.0, 3.5, e)))[..., None]


def kumas(h, w, sd):
    """Nötr kalın bez (TON)"""
    g = ton3(gur(h, w, sd, 3.2, 2, 0.9, 1.5), 0.38, 0.60, 0.03, 0.78, 0.90, 1.0) * _dokuma(h, w, sd)
    g *= 1 - 0.12 * ss(0.68, 0.74, gur(h, w, sd + 1, 1.5, 4))
    return rgb(np.clip(g, 0, 1))


def cadir(h, w, sd):
    """Çanta bezi (TON): kaba dokuma, dikey kırışık, ovalanma"""
    s, t = st(h, w)
    kv = gur(h, w, sd, 3.2, 2, 2.4, 0.8)
    g = ton3(kv, 0.36, 0.60, 0.03, 0.77, 0.90, 1.0) * _dokuma(h, w, sd, 4)
    im = rgb(g, (1.0, 0.99, 0.965))
    im = kar(im, im * 0.84, ss(0.66, 0.71, gur(h, w, sd + 2, 1.7, 3)) * 0.8)
    for y in (h * 0.045, h * 0.955):
        im = dikis(im, y, 9, 0.4, 1.6, (0.98, 0.95, 0.84))
    return im


def deri(h, w, sd, c=(0.40, 0.255, 0.15)):
    im = rgb(ton3(gur(h, w, sd, 3.2, 2), 0.36, 0.62, 0.03, 0.70, 0.88, 1.06), c)
    cat = voronoi(h, w, max(8, h * w // 260), sd + 3, 6)
    im = kar(im, im * 0.78, (1 - ss(0.4, 1.5, cat)) * ss(0.5, 0.6, gur(h, w, sd + 4, 1.8, 3)))
    ovu = ss(0.70, 0.74, gur(h, w, sd + 5, 1.2, 6))
    return kar(im, (0.58, 0.41, 0.26), ovu * 0.6)


def deri_kayis(h, w, sd):
    im = deri(h, w, sd, (0.36, 0.225, 0.135))
    s, t = st(h, w)
    e = np.minimum(t, 1 - t) * h
    im = im * (1 - 0.45 * (1 - ss(0.8, 3.0, e)))[..., None]
    im = kar(im, im * 1.22, (ss(3.0, 4.0, e) - ss(4.6, 5.8, e)) * 0.7)
    for y in (h * 0.24, h * 0.76):
        im = dikis(im, y, 11, 0.40, 1.9)
    return np.clip(im, 0, 1)


def ahsap(h, w, sd, c=(0.50, 0.335, 0.20), k=1.0):
    s, t = st(h, w)
    dal = gur(h, w, sd, 2.2, 1, 0.45, 2.0)
    hal = np.sin((t * 7 + dal * 5.5) * 2 * math.pi)
    g = ton3(hal * 0.5 + 0.5, 0.30, 0.66, 0.10, 0.80, 0.92, 1.03)
    ln = gur(h, w, sd + 1, 0.9, 3, 0.10, 6.0)
    g = g * (1 - 0.26 * k * ss(0.66, 0.70, ln)) * (1 + 0.06 * ss(0.36, 0.30, ln))
    return np.clip(rgb(g, c), 0, 1)


def cila(h, w, sd):
    """Cilalı ahşap / kın (TON): iki ton + ince damar + kenarda aşınma"""
    ln = gur(h, w, sd, 1.2, 2, 0.12, 5.0)
    g = 0.90 + 0.10 * ss(0.44, 0.50, gur(h, w, sd + 1, 2.4, 1, 0.3, 2.0)) - 0.10 * ss(0.64, 0.68, ln)
    ciz = ss(0.76, 0.79, gur(h, w, sd + 2, 0.7, 8, 0.25, 3.0))
    return kar(rgb(g), (1.0, 0.98, 0.92), ciz * 0.5)


def halat(h, w, sd, c=(0.76, 0.65, 0.45)):
    """s boyunca döşenir: iki kollu burma"""
    s, t = st(h, w)
    p = (s * 8 - t) % 1.0
    g = 0.66 + 0.24 * ss(0.10, 0.22, p) + 0.14 * ss(0.36, 0.44, p) - 0.18 * ss(0.78, 0.92, p)
    g *= 0.92 + 0.14 * gur(h, w, sd, 0.8, 6)
    im = rgb(g, c)
    return np.clip(kar(im, np.array(c) * 0.36, (1 - ss(0.03, 0.09, np.minimum(p, 1 - p)))), 0, 1)


def orgu_kordon(h, w, sd, c=(0.62, 0.20, 0.16)):
    """Örgülü kordon: balıksırtı"""
    s, t = st(h, w)
    p = (s * 12 + np.abs(t - 0.5) * 2.0) % 1.0
    g = 0.68 + 0.22 * ss(0.12, 0.25, p) + 0.14 * ss(0.42, 0.5, p) - 0.16 * ss(0.8, 0.94, p)
    im = rgb(g, c)
    return np.clip(kar(im, np.array(c) * 0.4, (1 - ss(0.04, 0.10, np.minimum(p, 1 - p)))), 0, 1)


def demir(h, w, sd, c=(0.30, 0.315, 0.35)):
    im = rgb(ton3(gur(h, w, sd, 3.2, 2), 0.42, 0.64, 0.03, 0.74, 0.90, 1.12), c)
    cz = ss(0.72, 0.75, gur(h, w, sd + 1, 0.8, 6, 0.4, 2.0))
    im = kar(im, np.array(c) * 1.7, cz * 0.45)
    return np.clip(kar(im, (0.36, 0.22, 0.15), ss(0.74, 0.79, gur(h, w, sd + 2, 1.7, 3)) * 0.6), 0, 1)


def pirinc(h, w, sd):
    im = rgb(ton3(gur(h, w, sd, 3.2, 2), 0.40, 0.62, 0.03, 0.68, 0.88, 1.10), (0.74, 0.56, 0.27))
    return np.clip(kar(im, (0.36, 0.30, 0.20), ss(0.74, 0.79, gur(h, w, sd + 2, 2.8, 3)) * 0.6), 0, 1)


def celik(h, w, sd):
    im = rgb(ton3(gur(h, w, sd, 1.4, 2, 0.2, 3.0), 0.40, 0.62, 0.03, 0.80, 0.92, 1.05), (0.72, 0.75, 0.79))
    return np.clip(im, 0, 1)


def kagit(h, w, sd, c=(0.90, 0.84, 0.69)):
    im = rgb(ton3(gur(h, w, sd, 2.2, 2), 0.36, 0.60, 0.03, 0.88, 0.95, 1.0), c)
    lif = ss(0.72, 0.75, gur(h, w, sd + 1, 0.8, 8, 0.5, 2.0))
    im = kar(im, np.array(c) * 0.84, lif * 0.6)
    return kar(im, (0.70, 0.55, 0.36), ss(0.74, 0.80, gur(h, w, sd + 2, 2.0, 2)) * 0.45)


def parsomen_orta(h, w, sd):
    """Parşömenin orta kuşağı: kâğıt, iki yanda ince mürekkep çizgisi, ortada bu oyunun kendi mührü: damla halkaları + üç fırça vuruşu"""
    im = kagit(h, w, sd)
    s, t = st(h, w)
    X = (s - 0.5) * w; Y = (t - 0.5) * h
    mur = np.zeros((h, w))
    for x in (0.05, 0.075, 0.925, 0.95):
        mur = np.maximum(mur, cizgi((s - x) * w, 2.0))
    r = np.hypot(X, Y); an = np.arctan2(Y, X)
    R = h * 0.17
    kal = 3.4 + 1.6 * np.sin(an + 0.7)
    mur = np.maximum(mur, 1 - ss(kal, kal + 1.4, np.abs(r - R)))
    mur = np.maximum(mur, (1 - ss(1.4, 2.4, np.abs(r - R * 0.58))))
    mur = np.maximum(mur, 1 - ss(1.2, 2.2, np.abs(r - R * 0.24)))
    for k in (-1, 0, 1):                                                   # fırça vuruşları
        x0 = k * w * 0.13
        e = (Y - R * 1.45) / (R * 0.85)
        gen = 4.2 * (1 - np.clip(e, 0, 1) ** 2 * 0.75)
        mur = np.maximum(mur, (1 - ss(gen, gen + 1.3, np.abs(X - x0 - k * 5 * np.clip(e, 0, 1)))) * (e > 0) * (e < 1))
    kuru = 0.72 + 0.28 * ss(0.34, 0.44, gur(h, w, sd + 7, 0.9, 6, 0.8, 1.2))
    return kar(im, (0.13, 0.12, 0.14), mur * kuru)


def parsomen_ortu(h, w, sd):
    """Brokar örtü (TON): birbirine geçen yaprak dizisi, iki uçta dokuma bordür"""
    s, t = st(h, w)
    g = ton3(gur(h, w, sd, 2.2, 2), 0.36, 0.60, 0.03, 0.80, 0.89, 0.96) * _dokuma(h, w, sd)
    im = rgb(g)
    nx, ny = 6, 6
    yy = t * ny
    kay = (np.floor(yy) % 2) * 0.5
    a = ((s * nx + kay) % 1.0) - 0.5
    b = (yy % 1.0) - 0.5
    yap = np.abs(b) - 0.44 * np.clip(1 - (np.abs(a) / 0.46) ** 1.6, 0, 1)     # yaprak silueti
    im = kar(im, (1.0, 1.0, 1.0), (1 - ss(-0.03, 0.03, yap)) * 0.85)
    im = kar(im, im * 0.66, (1 - ss(0.03, 0.07, np.abs(b))) * (np.abs(a) < 0.38) * 0.9)
    dam = np.abs(((np.abs(b) + np.abs(a) * 0.9) * 7) % 1.0 - 0.5)
    im = kar(im, im * 0.66, (1 - ss(0.07, 0.14, dam)) * (yap < -0.05) * 0.8)
    im = kar(im, im * 0.60, ss(0.0, 0.05, yap))
    for lo, hi in ((0.0, 0.13), (0.87, 1.0)):
        m = ((s >= lo) & (s < hi)).astype(float)
        im = kar(im, im * 0.40, m)
        z = np.abs(((t * 22) % 1.0) - 0.5) * 2
        u = (s - lo) / (hi - lo)
        im = kar(im, (0.93, 0.90, 0.80), m * (1 - ss(0.10, 0.20, np.abs(u - 0.32 - z * 0.36))))
        for q in (0.08, 0.92):
            im = kar(im, (0.93, 0.90, 0.80), m * (1 - ss(0.04, 0.09, np.abs(u - q))))
    return im


def rulo_uc(h, w, sd, c=(0.88, 0.82, 0.67), ck=(0.52, 0.42, 0.29), tur=7.0):
    s, t = st(h, w)
    X = s - 0.5; Y = t - 0.5
    r = np.hypot(X, Y) * 2; an = np.arctan2(Y, X) / (2 * math.pi)
    p = (r * tur + an + (gur(h, w, sd, 2.0, 2) - 0.5) * 0.35) % 1.0
    im = rgb(0.90 + 0.10 * ss(0.4, 0.5, p), c)
    im = kar(im, ck, 1 - ss(0.12, 0.24, np.minimum(p, 1 - p)))
    return im * (1 - 0.35 * ss(0.86, 1.0, r))[..., None]


def bambu(h, w, sd, c=(0.80, 0.68, 0.42)):
    s, t = st(h, w)
    g = ton3(gur(h, w, sd, 1.8, 2, 4.0, 0.25), 0.36, 0.62, 0.05, 0.82, 0.93, 1.04)
    im = rgb(g, c)
    for x in (0.02, 0.5, 0.98):
        im = kar(im, np.array(c) * 0.52, cizgi((s - x) * w, 2.6))
        im = kar(im, np.minimum(np.array(c) * 1.18, 1), cizgi((s - x) * w - 3.5, 1.8) * 0.8)
    return np.clip(im, 0, 1)


def orgu(h, w, sd):
    """Sepet örgüsü (TON): iki üst iki alt geçen bambu şeritleri; s = çevre, t = yükseklik. İki yönde döşenir."""
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    nx, ny = 16, 12
    cx = xx / w * nx; cy = yy / h * ny
    ix = np.floor(cx); iy = np.floor(cy)
    fx = cx - ix; fy = cy - iy
    ust = ((ix + iy) % 4) < 2                                             # yatay şerit üstte mi
    sonra = ((ix + 1 + iy) % 4) < 2; once = ((ix - 1 + iy) % 4) < 2
    ky = np.ones((h, w))
    ky = np.where(ust & ~once, ss(0.0, 0.35, fx), ky)
    ky = np.where(ust & ~sonra, np.minimum(ky, 1 - ss(0.65, 1.0, fx)), ky)
    alt_ = ((ix + iy + 1) % 4) < 2; ust_ = ((ix + iy - 1) % 4) < 2
    kx = np.ones((h, w))
    kx = np.where(~ust & ust_, ss(0.0, 0.35, fy), kx)
    kx = np.where(~ust & alt_, np.minimum(kx, 1 - ss(0.65, 1.0, fy)), kx)
    k = np.where(ust, ky, kx)
    kenar = np.where(ust, np.minimum(fy, 1 - fy) * h / ny, np.minimum(fx, 1 - fx) * w / nx)
    r = np.random.default_rng(sd)
    ry = r.random(ny); rx = r.random(nx)
    ton = np.where(ust, ry[iy.astype(int) % ny], rx[ix.astype(int) % nx])
    g = np.where(ust, 0.92, 0.78) + (ton - 0.5) * 0.13
    g = g * (0.72 + 0.28 * ss(0.15, 0.6, k)) + 0.07 * ss(0.75, 0.95, k)
    lif = np.where(ust, gur(h, w, sd + 1, 0.9, 4, 0.12, 5.0), gur(h, w, sd + 2, 0.9, 4, 5.0, 0.12))
    g *= 1 - 0.13 * ss(0.62, 0.68, lif)
    g *= 0.36 + 0.64 * ss(0.4, 1.7, kenar)
    g *= 1 - 0.16 * ss(0.66, 0.72, gur(h, w, sd + 5, 1.8, 2))
    return rgb(np.clip(g, 0, 1), (1.0, 0.985, 0.94))


def yelpaze_kagit(h, w, sd):
    """Yelpaze kâğıdı: s = boy (sap -> uç), t = kat. Uçta kiremit rengi kuşak + rüzgâr çizgileri, altında ince altın şerit"""
    im = kagit(h, w, sd, (0.89, 0.83, 0.68))
    s, t = st(h, w)
    dal = 0.72 + 0.018 * np.sin(t * 2 * math.pi * 2 + 0.6)
    ust = ss(dal - 0.004, dal + 0.004, s)
    im = kar(im, (0.66, 0.235, 0.155), ust)
    im = kar(im, im * 0.80, ust * (1 - ss(0.40, 0.46, gur(h, w, sd + 3, 2.0, 2))))
    im = kar(im, (0.80, 0.64, 0.33), 1 - ss(0.006, 0.010, np.abs(s - dal + 0.012)))
    for k, (x0, uz) in enumerate(((0.77, 0.17), (0.81, 0.15), (0.75, 0.10), (0.84, 0.11), (0.79, 0.16))):
        y = (k + 0.5) / 5 + 0.03 * np.sin(s * 22 + k * 2)
        u = (s - x0) / uz
        im = kar(im, (0.93, 0.88, 0.74), (1 - ss(0.018, 0.030, np.abs(t - y))) * (u > 0) * (u < 1))
    for k in range(3):
        u = (s - 0.40 - 0.05 * k) / 0.24
        y = 0.25 + 0.25 * k + 0.05 * np.sin(s * 16 + k)
        im = kar(im, (0.30, 0.29, 0.33), (1 - ss(0.010, 0.022, np.abs(t - y))) * (u > 0) * (u < 1) * 0.75)
    return im


def ito(h, w, sd):
    """Kabza sargısı: s boyunca karo açıklıkları, altından vatoz derisi görünür"""
    s, t = st(h, w)
    n = 7
    a = np.abs(((s * n) % 1.0) - 0.5) * 2
    b = np.abs(((t * 2) % 1.0) - 0.5) * 2                                  # iki yüz
    d = a * 0.62 + b * 1.05
    ac = 1 - ss(0.36, 0.42, d)
    ipl = (s * n * 6 + np.where(((t * 2) % 1.0) > 0.5, 1, -1) * t * 9) % 1.0
    im = rgb(0.80 + 0.20 * ss(0.25, 0.45, ipl), (0.155, 0.15, 0.185))
    im = kar(im, im * 0.5, (1 - ss(0.42, 0.52, d)) * (1 - ac))
    cap = (1 - ss(0.0, 0.10, np.abs(a - 0.98))) * ss(0.25, 0.4, b)
    im = kar(im, (0.30, 0.29, 0.36), cap * 0.7)
    same = rgb(0.86 + 0.14 * (gur(h, w, sd + 1, 0.5, 20) > 0.55), (0.90, 0.87, 0.78))
    return im * (1 - ac[..., None]) + same * ac[..., None]


def bohca(h, w, sd):
    """Bohça bezi: koyu yeşil-mavi, beyaz nokta çiçeği"""
    s, t = st(h, w)
    im = rgb(ton3(gur(h, w, sd, 2.3, 2), 0.38, 0.60, 0.03, 0.70, 0.88, 1.0) * _dokuma(h, w, sd), (0.20, 0.38, 0.40))
    n = 5
    yy = t * n; a = ((s * n + (np.floor(yy) % 2) * 0.5) % 1.0) - 0.5; b = (yy % 1.0) - 0.5
    m = 1 - ss(0.050, 0.075, np.hypot(a, b))
    for k in range(5):
        an = 2 * math.pi * k / 5 + 0.3
        m = np.maximum(m, 1 - ss(0.045, 0.070, np.hypot(a - 0.16 * math.cos(an), b - 0.16 * math.sin(an))))
    return kar(im, (0.88, 0.88, 0.80), m * 0.95)


def yatak(h, w, sd):
    """Rulo yatak: kiremit rengi yün, iki uçta krem çizgiler; s = boy"""
    s, t = st(h, w)
    im = rgb(ton3(gur(h, w, sd, 2.0, 2, 1.6, 0.8), 0.38, 0.62, 0.03, 0.74, 0.90, 1.0) * _dokuma(h, w, sd), (0.60, 0.26, 0.19))
    for x, k in ((0.10, 0.018), (0.14, 0.007), (0.86, 0.007), (0.90, 0.018)):
        im = kar(im, (0.87, 0.80, 0.64), 1 - ss(k, k + 0.006, np.abs(s - x)))
    return im


def hasir_serit(h, w, sd, c=(0.80, 0.69, 0.45)):
    """Üç kollu saman örgüsü (askı); s boyunca döşenir"""
    s, t = st(h, w)
    n = 6
    g = np.zeros((h, w)); ust = np.full((h, w), -9.0); kn = np.zeros((h, w))
    for k in range(3):
        f = 2 * math.pi * (s * n / 2 + k / 3)
        y = 0.5 + 0.27 * np.sin(f); z = np.cos(2 * f + 0.0) + 0.02 * k
        d = np.abs(t - y) / 0.21
        ic = (d < 1) & (z > ust)
        ust = np.where(ic, z, ust); g = np.where(ic, 1 - 0.42 * d ** 2, g); kn = np.where(ic, d, kn)
    lif = gur(h, w, sd, 0.8, 5, 0.25, 3.0)
    im = rgb((0.62 + 0.40 * g) * (0.90 + 0.18 * ss(0.45, 0.6, lif)), c)
    im = kar(im, np.array(c) * 0.40, ss(0.78, 0.96, kn))
    return np.clip(np.where((g > 0)[..., None], im, np.array(c) * 0.34), 0, 1)


def ot(h, w, sd):
    s, t = st(h, w)
    im = rgb(0.78 + 0.22 * ss(0.4, 0.5, gur(h, w, sd, 1.5, 2, 0.2, 3.0)), (0.47, 0.56, 0.27))
    im = kar(im, (0.72, 0.74, 0.44), 1 - ss(0.05, 0.10, np.abs(t - 0.5)))
    return kar(im, (0.62, 0.52, 0.28), ss(0.72, 0.98, s) * 0.7)


def puskul(h, w, sd, c=(0.70, 0.22, 0.17)):
    g = ton3(gur(h, w, sd, 0.8, 4, 0.05, 8.0), 0.40, 0.60, 0.05, 0.62, 0.85, 1.05)
    return np.clip(rgb(g, c), 0, 1)


def duz(h, w, sd, c=(0.10, 0.085, 0.08)):
    return rgb(0.9 + 0.1 * gur(h, w, sd, 1.5, 2), c)


# ------------------------------------------------------------------ yerleşim: ad, boyacı, genişlik, yükseklik, TON mu, ek
# Yeni bölge eklenince bütün modeller yeniden çıkarılır (yerleri kayabilir).
# ------------------------------------------------------------------ 2. parti yüzeyleri
def kilic_yuz(h, w, sd):
    """Geniş namlu yüzü: s kabzadan uca, t sırttan ağza. Dövme izli koyu sırt, dalgalı su çizgisi, parlak ağız"""
    s, t = st(h, w)
    n = gur(h, w, sd, 1.8, 2, 0.35, 2.2)
    im = rgb(ton3(n, 0.38, 0.62, 0.03, 0.80, 0.92, 1.02), (0.56, 0.60, 0.66))
    dov = voronoi(h, w, 90, sd + 1, 4)
    sirt = 1 - ss(0.24, 0.30, t + 0.03 * np.sin(s * 31))
    im = kar(im, im * 0.70, sirt)
    im = kar(im, im * 0.80, (1 - ss(0.5, 1.7, dov)) * sirt)
    su = 0.68 + 0.030 * np.sin(s * 2 * math.pi * 9) + 0.018 * np.sin(s * 2 * math.pi * 23 + 1.0)
    im = kar(im, np.array((0.80, 0.84, 0.88)) * (0.94 + 0.08 * ss(0.45, 0.55, n))[..., None], ss(-0.012, 0.012, t - su))
    im = kar(im, (0.93, 0.95, 0.97), ss(0.90, 0.925, t))
    r = np.random.default_rng(sd + 5)
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    for _ in range(26):                                            # çizikler
        x0, y0, a, L = r.random() * w, (0.30 + 0.6 * r.random()) * h, r.normal(0, 0.5) + 1.2, 6 + r.random() * 16
        dx, dy = xx - x0, yy - y0; u = dx * math.cos(a) + dy * math.sin(a); v = -dx * math.sin(a) + dy * math.cos(a)
        im = kar(im, im * (0.76 if r.random() < 0.6 else 1.16), (1 - ss(0.4, 1.1, np.abs(v))) * (np.abs(u) < L) * 0.8)
    pas = ss(0.70, 0.76, gur(h, w, sd + 7, 2.0, 3)) * (0.35 + 0.65 * sirt)
    return np.clip(kar(im, (0.42, 0.28, 0.20), pas * 0.75), 0, 1)


def sargi(h, w, sd):
    """Üst üste sarılmış bez şeritler (TON): s boy, t çevre (t = 1'de bir şerit ilerler: dikişsiz sarmal)"""
    s, t = st(h, w)
    n = 11
    bz = gur(h, w, sd, 2.4, 2) - 0.5
    f = s * n + t + 0.10 * np.sin(2 * math.pi * t * 2) + bz * 0.10
    u = f - np.floor(f); k = np.floor(f)
    ton = 0.90 + 0.05 * np.sin(k * 2.3)
    g = ton * (0.985 - 0.17 * ss(0.62, 0.66, u)) * _dokuma(h, w, sd + 1, 3)
    im = rgb(g, (1.0, 0.985, 0.95))
    im = kar(im, im * 0.42, 1 - ss(0.03, 0.09, u))                  # üstteki şeridin gölgesi
    im = kar(im, (1.0, 1.0, 0.98), (ss(0.10, 0.13, u) - ss(0.17, 0.20, u)) * 0.75)
    kr = np.abs(((u + 0.35 * np.sin(k * 4.1 + t * 9)) * 3) % 1.0 - 0.5)
    im = kar(im, im * 0.86, (1 - ss(0.02, 0.07, kr)) * ss(0.2, 0.3, u) * ss(0.5, 0.6, gur(h, w, sd + 4, 2.0, 2)))
    lek = ss(0.66, 0.70, gur(h, w, sd + 9, 2.6, 2))
    return np.clip(kar(im, im * (0.80, 0.72, 0.62), lek * 0.7), 0, 1)


def deri_ton(h, w, sd):
    """Renk alan deri (TON): üç ton, ince kırışık, kenarda çift dikiş"""
    im = rgb(ton3(gur(h, w, sd, 3.0, 2), 0.36, 0.62, 0.03, 0.74, 0.88, 1.0), (1.0, 0.975, 0.94))
    cat = voronoi(h, w, max(8, h * w // 240), sd + 3, 6)
    im = kar(im, im * 0.80, (1 - ss(0.4, 1.5, cat)) * ss(0.48, 0.58, gur(h, w, sd + 4, 1.8, 3)))
    im = kar(im, (1.0, 0.98, 0.94), ss(0.71, 0.75, gur(h, w, sd + 5, 1.2, 6)) * 0.55)
    for y in (h * 0.055, h * 0.945):
        im = dikis(im, y, 9, 0.38, 1.8, (1.0, 0.96, 0.84))
    return im


def su_kabagi(h, w, sd):
    """Cilalanmış su kabağı kabuğu (TON): boyuna akan ton, benek, elde aşınmış karın"""
    s, t = st(h, w)
    im = rgb(ton3(gur(h, w, sd, 3.0, 2, 1.8, 0.7), 0.36, 0.60, 0.03, 0.78, 0.90, 1.0), (1.0, 0.97, 0.92))
    im = kar(im, im * 0.70, ss(0.72, 0.75, gur(h, w, sd + 1, 2.0, 8)) * 0.8)
    im = kar(im, (1.0, 0.99, 0.95), ss(0.66, 0.70, gur(h, w, sd + 2, 2.4, 4, 2.0, 0.6)) * 0.7)
    return kar(im, im * 0.74, (1 - ss(0.0, 0.10, s)) * 0.8)


def ortu_dalga(h, w, sd):
    """Kıvrım desenli örtü (TON): şaşırtmalı rüzgâr kıvrımları, uçlarda düz şerit"""
    s, t = st(h, w)
    im = rgb(ton3(gur(h, w, sd, 2.2, 2), 0.36, 0.60, 0.03, 0.62, 0.70, 0.77) * _dokuma(h, w, sd))
    nx, ny = 9, 3
    sy = t * ny; kay = (np.floor(sy) % 2) * 0.5
    a = ((s * nx + kay) % 1.0 - 0.5) * (w / nx); b = (sy % 1.0 - 0.5) * (h / ny)
    r = np.hypot(a, b); th = np.arctan2(b, a) / (2 * math.pi)
    p = 5.2
    kol = np.abs(((r / p - th) % 1.0) - 0.5) * p
    im = kar(im, (1.0, 0.99, 0.94), (1 - ss(1.0, 1.9, kol)) * (r < 11.5))
    kuy = np.abs(b - 0.42 * h / ny * np.cos(a / (w / nx) * math.pi)) ; im = kar(im, im * 0.66, (1 - ss(0.6, 1.5, kuy)) * (r > 11.5))
    for q in (0.035, 0.965):
        im = kar(im, (0.98, 0.94, 0.82), (1 - ss(0.010, 0.016, np.abs(s - q))))
        im = kar(im, im * 0.45, ((s < 0.018) | (s > 0.982)).astype(float))
    return im


def kemik(h, w, sd):
    """Kemik: fildişi üç ton, boyuna çatlak, gözenekli koyu boğum"""
    s, t = st(h, w)
    im = rgb(ton3(gur(h, w, sd, 2.6, 2, 0.5, 1.4), 0.36, 0.62, 0.03, 0.80, 0.92, 1.0), (0.93, 0.89, 0.77))
    cz = np.abs(gur(h, w, sd + 2, 2.0, 2, 0.22, 3.0) - 0.5)
    im = kar(im, (0.55, 0.45, 0.33), (1 - ss(0.004, 0.012, cz)) * ss(0.50, 0.60, gur(h, w, sd + 3, 2.0, 2)) * 0.85)
    bog = 1 - ss(0.02, 0.05, np.abs((s * 5 + 0.5) % 1.0 - 0.5) / 5 * 2)
    im = kar(im, im * (0.78, 0.70, 0.58), bog * 0.8)
    return kar(im, (0.50, 0.40, 0.30), ss(0.72, 0.76, gur(h, w, sd + 4, 0.7, 9)) * (0.25 + 0.75 * bog) * 0.8)


def tuy(h, w, sd):
    """Ok tüyü: s boy, t saptan kenara; eğik telcikler, kızıl kuşak"""
    s, t = st(h, w)
    tel = np.abs(((s * 26 - t * 5.5) % 1.0) - 0.5) * 2
    im = rgb(0.86 + 0.12 * ss(0.15, 0.5, tel), (0.97, 0.95, 0.90))
    bant = ((s - t * 0.10 > 0.52) & (s - t * 0.10 < 0.70)).astype(float)
    im = kar(im, np.array((0.66, 0.18, 0.13)) * (0.84 + 0.16 * ss(0.15, 0.5, tel))[..., None], bant)
    im = kar(im, (0.45, 0.36, 0.26), 1 - ss(0.05, 0.10, t))
    return np.clip(im, 0, 1)


def lake(h, w, sd, c=(0.62, 0.15, 0.12)):
    """Kırmızı lake: iki ton, kenarda altı görünen aşınma"""
    im = rgb(ton3(gur(h, w, sd, 2.2, 2), 0.38, 0.62, 0.03, 0.80, 0.92, 1.06), c)
    return kar(im, (0.27, 0.12, 0.09), ss(0.70, 0.73, gur(h, w, sd + 3, 1.2, 4)) * 0.8)


def etiket(h, w, sd):
    """Mühür etiketi: krem kâğıt, koyu çerçeve, bu oyuna ait damla halkası + üç vuruş"""
    im = kagit(h, w, sd); s, t = st(h, w)
    ink = (0.12, 0.11, 0.13); X = (s * w); Y = (t - 0.5) * h
    k = np.minimum(np.minimum(X, w - X), np.minimum(t * h, h - t * h))
    im = kar(im, ink, cizgi(k - 4.5, 1.6))
    r = np.hypot(X - w * 0.34, Y)
    im = kar(im, (0.66, 0.15, 0.12), cizgi(r - h * 0.25, 3.2)); im = kar(im, (0.66, 0.15, 0.12), 1 - ss(2.0, 3.0, r))
    for q, (x0, x1) in enumerate(((0.58, 0.88), (0.56, 0.80), (0.58, 0.86))):
        im = kar(im, ink, cizgi(Y - (q - 1) * h * 0.20 - 1.5 * np.sin(s * 20 + q), 3.0 - 1.2 * (s - x0) / (x1 - x0)) * (s > x0) * (s < x1))
    return im


BOLGE = [
    ("kabak_govde", kabak_govde, 560, 380, 1, {}),
    ("orgu", orgu, 256, 192, 1, {}),
    ("parsomen_ortu", parsomen_ortu, 180, 192, 1, {}),
    ("cadir", cadir, 256, 176, 1, {}),
    ("parsomen_orta", parsomen_orta, 180, 176, 0, {}),
    ("yelpaze_kagit", yelpaze_kagit, 420, 96, 0, {}),
    ("kumas", kumas, 160, 96, 1, {}),
    ("bohca", bohca, 128, 96, 0, {}),
    ("yatak", yatak, 180, 96, 0, {}),
    ("rulo_kagit", rulo_uc, 96, 96, 0, {}),
    ("kusak", kusak, 560, 60, 0, {}),
    ("deri_kayis", deri_kayis, 430, 34, 0, {}),
    ("kum_kabuk", kum_kabuk, 200, 72, 1, {}),
    ("rulo_yatak", rulo_uc, 72, 72, 0, {"c": (0.66, 0.30, 0.22), "ck": (0.30, 0.11, 0.09), "tur": 5.0}),
    ("deri", deri, 128, 72, 0, {}),
    ("ahsap", ahsap, 192, 72, 0, {}),
    ("ahsap_koyu", ahsap, 160, 72, 0, {"c": (0.30, 0.195, 0.125)}),
    ("cila", cila, 220, 64, 1, {}),
    ("ito", ito, 220, 64, 0, {}),
    ("bambu", bambu, 160, 40, 0, {}),
    ("halat", halat, 128, 28, 0, {}),
    ("kordon", orgu_kordon, 128, 24, 0, {}),
    ("kordon_koyu", orgu_kordon, 128, 24, 0, {"c": (0.24, 0.24, 0.30)}),
    ("demir", demir, 64, 64, 0, {}),
    ("pirinc", pirinc, 64, 64, 0, {}),
    ("celik", celik, 64, 64, 0, {}),
    ("mantar", mantar, 72, 56, 0, {}),
    ("kagit", kagit, 96, 56, 0, {}),
    ("ot", ot, 72, 28, 0, {}),
    ("puskul", puskul, 72, 40, 0, {}),
    ("puskul_koyu", puskul, 72, 40, 0, {"c": (0.24, 0.27, 0.38)}),
    ("karanlik", duz, 16, 16, 0, {}),
    ("hasir_serit", hasir_serit, 192, 40, 0, {}),
    ("kilic_yuz", kilic_yuz, 400, 104, 0, {}),
    ("sargi", sargi, 300, 104, 1, {}),
    ("deri_ton", deri_ton, 240, 104, 1, {}),
    ("su_kabagi", su_kabagi, 240, 76, 1, {}),
    ("ortu_dalga", ortu_dalga, 260, 88, 1, {}),
    ("kemik", kemik, 200, 72, 0, {}),
    ("tuy", tuy, 110, 34, 0, {}),
    ("lake", lake, 64, 48, 0, {}),
    ("etiket", etiket, 96, 48, 0, {}),
]


def yerlestir():
    """Boş dikdörtgenler listesiyle sıkı yerleşim (büyükten küçüğe). Yeni bölge eklenince yerler değişebilir: hepsi yeniden çıkarılır."""
    bos = [(0, 0, S, S)]
    R = {}
    alt = 0
    for ad, _f, w, h, ton, _k in sorted(BOLGE, key=lambda b: (-b[3], -b[2])):
        W, H = w + 2 * PAD, h + 2 * PAD
        uy = [(y + H, min(bw - W, bh - H), x, y) for x, y, bw, bh in bos if bw >= W and bh >= H]
        if not uy:
            raise RuntimeError("atlas taştı: " + ad)
        _, _, x, y = min(uy)
        R[ad] = [x + PAD, y + PAD, w, h, ton]
        alt = max(alt, y + H)
        yb = []
        for bx, by, bw, bh in bos:
            if x >= bx + bw or x + W <= bx or y >= by + bh or y + H <= by:
                yb.append((bx, by, bw, bh)); continue
            if x > bx: yb.append((bx, by, x - bx, bh))
            if x + W < bx + bw: yb.append((x + W, by, bx + bw - x - W, bh))
            if y > by: yb.append((bx, by, bw, y - by))
            if y + H < by + bh: yb.append((bx, y + H, bw, by + bh - y - H))
        bos = [q for q in yb if not any(o != q and o[0] <= q[0] and o[1] <= q[1] and o[0] + o[2] >= q[0] + q[2] and o[1] + o[3] >= q[1] + q[3] for o in yb)]
        bos = list(dict.fromkeys(bos))
    return R, alt


def main():
    os.makedirs(OUT, exist_ok=True); os.makedirs(TMP, exist_ok=True)
    R, dolu = yerlestir()
    im = np.full((S, S, 3), 0.5)
    for k, (ad, f, w, h, ton, ek) in enumerate(BOLGE):
        a = np.clip(f(h, w, 100 + k * 17, **ek), 0, 1)
        x, y = R[ad][:2]
        im[y - PAD:y + h + PAD, x - PAD:x + w + PAD] = np.pad(a, ((PAD, PAD), (PAD, PAD), (0, 0)), mode="edge")
    Image.fromarray((im * 255 + 0.5).astype(np.uint8)).save(os.path.join(OUT, "sirt_atlas.png"), optimize=True)
    json.dump({"S": S, "R": R}, open(os.path.join(TMP, "atlas.json"), "w"))
    print("ATLAS dolu satir %d / %d" % (dolu, S), os.path.getsize(os.path.join(OUT, "sirt_atlas.png")) // 1024, "KB")


if __name__ == "__main__":
    main()
