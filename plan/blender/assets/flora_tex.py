"""Köy dışı flora dokuları (sistem python + PIL; Blender gerekmez). Çıktı: _tmp/assets/tex/flora_*.png
Yaprak dokuları = dala bağlı yaprak demeti (alfa kesimli), her yaprak cel 3 ton: açık yarı / koyu yarı / damar.
Kaya dokusu = anime arka plan kayası: geniş düz ton lekeleri + seyrek koyu çatlak çizgisi + açık kenar çentiği (dikişsiz).
Kullanım: python flora_tex.py"""
import math, random, os
from PIL import Image, ImageDraw, ImageFilter
import numpy as np

OUT = r"D:\Naruto 3D Game\_tmp\assets\tex"
S = 2048          # çizim (2x süper örnek)
R = 1024          # çıktı


def leaf_poly(kind, rnd):
    """yerel yaprak hattı: taban (0,0) -> uç (0,1); [(x,y)]"""
    pts = []
    n = 28
    for i in range(n + 1):
        t = i / n
        if kind == "oak":            # dalgalı loblu meşe
            w = 0.30 * math.sin(math.pi * t) ** 0.7 * (1 + 0.35 * math.sin(t * math.pi * 7.0))
        elif kind == "chest":        # uzun mızrak, dişli kestane
            w = 0.17 * math.sin(math.pi * t) ** 0.8 + (0.025 if i % 2 else 0.0) * math.sin(math.pi * t)
        elif kind == "fig":          # iri, 3 loblu incir
            w = 0.42 * math.sin(math.pi * t) ** 0.6 * (1 + 0.35 * math.sin(t * math.pi * 3.0 + 0.4))
        elif kind == "willow":       # ince söğüt
            w = 0.075 * math.sin(math.pi * t) ** 0.8
        else:
            w = 0.3 * math.sin(math.pi * t)
        pts.append((w, t))
    right = pts
    left = [(-x, y) for x, y in reversed(pts[1:-1])]
    return right, left


def maple_poly(rnd):
    pts = []
    n = 60
    for i in range(n):
        a = -math.pi / 2 + 2 * math.pi * i / n          # taban aşağıda
        rel = (a + math.pi / 2) % (2 * math.pi)
        # 5 lob: üst, iki yan-üst, iki yan-alt; taban çentiği
        lob = abs(math.cos(rel * 2.5))
        r = 0.18 + 0.32 * lob ** 3
        if rel < 0.5 or rel > 2 * math.pi - 0.5:
            r = 0.08
        pts.append((math.cos(a + math.pi) * r, math.sin(a + math.pi) * r + 0.5))
    return pts


def draw_leaf(dr, kind, base, ang, size, cols, rnd):
    hi, mid, lo = cols
    ca, sa = math.cos(ang), math.sin(ang)

    def X(p):
        x, y = p
        return (base[0] + (x * ca - y * sa) * size, base[1] + (x * sa + y * ca) * size)
    if kind == "maple":
        poly = maple_poly(rnd)
        dr.polygon([X(p) for p in poly], fill=mid)
        # sağ yarı açık (cel)
        half = [p for p in poly if p[0] >= 0] + [(0, 0.5)]
        dr.polygon([X(p) for p in poly if p[0] >= -0.01] + [X((0, 0.08))], fill=hi)
        for k in (-1, 0, 1):
            dr.line([X((0, 0.5)), X((k * 0.3, 0.5 + 0.4 - abs(k) * 0.15))], fill=lo, width=max(1, int(size * 0.02)))
        dr.line([X((0, -0.05)), X((0, 0.5))], fill=lo, width=max(1, int(size * 0.025)))
        return
    right, left = leaf_poly(kind, rnd)
    dr.polygon([X(p) for p in right + left], fill=lo)
    dr.polygon([X(p) for p in right] + [X((0, 1)), X((0, 0))], fill=hi)
    inner = [(x * 0.82, y) for x, y in left]
    dr.polygon([X(p) for p in inner] + [X((0, 0))], fill=mid)
    dr.line([X((0, 0)), X((0, 0.95))], fill=lo, width=max(1, int(size * 0.018)))


def leaf_cluster(name, kind, palettes, n_leaves, size_rng, twig=(92, 70, 52), seed=1):
    rnd = random.Random(seed)
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    cx, cy = S / 2, S * 0.52
    if kind == "willow":
        # üstten sarkan 3 ince sürgün, boyunca yapraklar
        for s in range(5):
            x0 = S * (0.18 + 0.16 * s) + rnd.uniform(-30, 30)
            pts = [(x0 + 40 * math.sin(t * 2.2 + s), S * 0.02 + t * S * 0.94) for t in [i / 20 for i in range(21)]]
            dr.line(pts, fill=twig + (255,), width=10)
            for i in range(30):
                t = rnd.uniform(0.04, 0.98)
                px = x0 + 40 * math.sin(t * 2.2 + s); py = S * 0.02 + t * S * 0.94
                ang = math.radians(rnd.choice((-1, 1)) * rnd.uniform(18, 40)) + math.pi
                cols = rnd.choice(palettes)
                draw_leaf(dr, "willow", (px, py), ang, rnd.uniform(*size_rng), [c + (255,) for c in cols], rnd)
    else:
        # kısa sap + ışınsal sürgünler, yapraklar merkezden dışa; içtekiler sonra (üstte)
        dr.line([(cx, S * 0.98), (cx, cy)], fill=twig + (255,), width=18)
        for k in range(6):
            a = k * math.pi / 3 + 0.3
            dr.line([(cx, cy), (cx + math.cos(a) * S * 0.2, cy + math.sin(a) * S * 0.2)], fill=twig + (255,), width=9)
        items = []
        for i in range(n_leaves):
            ring = i / n_leaves
            r0 = S * 0.34 * (1 - ring) ** 0.5
            a = rnd.uniform(0, 2 * math.pi)
            base = (cx + math.cos(a) * r0 * 0.75, cy + math.sin(a) * r0 * 0.75)
            ang = a - math.pi / 2 + rnd.uniform(-0.4, 0.4)
            items.append((base, ang, rnd.uniform(*size_rng) * (1.0 - 0.25 * ring), rnd.choice(palettes)))
        for base, ang, sz, cols in items:
            draw_leaf(dr, kind, base, ang, sz, [c + (255,) for c in cols], rnd)
    im = im.resize((R, R), Image.LANCZOS)
    a = np.array(im)
    a[..., 3] = np.where(a[..., 3] > 110, 255, 0)
    # alfa kenarındaki renk taşmasını önle: saydam piksele komşu rengi yay
    rgb = Image.fromarray(a[..., :3]).filter(ImageFilter.MaxFilter(5))
    b = np.array(rgb)
    m = a[..., 3] == 0
    a[m, :3] = b[m]
    Image.fromarray(a).save(os.path.join(OUT, name + ".png"))
    print("TEX", name)


def needle_spray(name, needle_cols, twig, n, length, seed=2, dense=1.0, fan=False):
    """iğne / pul yaprak demeti: orta sap + yan sürgünler, kısa iğneler (cel 2 ton)."""
    rnd = random.Random(seed)
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    spine = [(S / 2, S * 0.97), (S / 2, S * 0.08)]
    dr.line(spine, fill=twig + (255,), width=16)
    sides = []
    for j in range(9):
        y = S * (0.85 - j * 0.085)
        for sg in (-1, 1):
            L = S * (0.36 - j * 0.02)
            e = (S / 2 + sg * L, y - L * (0.45 if not fan else 0.2))
            dr.line([(S / 2, y), e], fill=twig + (255,), width=8)
            sides.append(((S / 2, y), e))
    for i in range(int(n * dense)):
        (a, b) = rnd.choice(sides + [(spine[0], spine[1])])
        t = rnd.random()
        p = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
        ang = rnd.uniform(0, 2 * math.pi)
        L = length * rnd.uniform(0.7, 1.2)
        col = rnd.choice(needle_cols)
        if fan:   # servi pulu: yassı küçük loblar
            r = L * 0.6
            dr.ellipse([p[0] - r, p[1] - r * 0.6, p[0] + r, p[1] + r * 0.6], fill=col + (255,))
        else:
            dr.line([p, (p[0] + math.cos(ang) * L, p[1] + math.sin(ang) * L)], fill=col + (255,), width=15)
    im = im.resize((R, R), Image.LANCZOS)
    a = np.array(im)
    a[..., 3] = np.where(a[..., 3] > 110, 255, 0)
    rgb = Image.fromarray(a[..., :3]).filter(ImageFilter.MaxFilter(5))
    b = np.array(rgb); m = a[..., 3] == 0; a[m, :3] = b[m]
    Image.fromarray(a).save(os.path.join(OUT, name + ".png"))
    print("TEX", name)


def periodic_noise(res, cells, seed):
    rnd = np.random.RandomState(seed)
    g = rnd.rand(cells, cells)
    x = np.linspace(0, cells, res, endpoint=False)
    i0 = np.floor(x).astype(int); f = x - i0; i1 = (i0 + 1) % cells
    f = f * f * (3 - 2 * f)
    a = g[i0][:, i0] * (1 - f)[None, :] + g[i0][:, i1] * f[None, :]
    b = g[i1][:, i0] * (1 - f)[None, :] + g[i1][:, i1] * f[None, :]
    return a * (1 - f)[:, None] + b * f[:, None]


def rock_tex(name, base, seed=3, cracks=26, streak=False):
    """anime kaya: 3 düz ton (posterize gürültü) + koyu çatlak çizgileri + açık çentik; dikişsiz (çizgiler sarar)."""
    n = periodic_noise(R, 6, seed) * 0.6 + periodic_noise(R, 14, seed + 1) * 0.3 + periodic_noise(R, 40, seed + 2) * 0.1
    if streak:
        n = n * 0.6 + periodic_noise(R, 3, seed + 5)[:, :1].repeat(R, 1) * 0.4
    lv = np.digitize(n, [0.40, 0.58])                 # 3 ton
    tone = np.array([0.80, 0.92, 1.04])[lv]
    img = np.clip(np.array(base)[None, None, :] * tone[..., None], 0, 1)
    im = Image.fromarray((img * 255).astype(np.uint8), "RGB")
    big = Image.new("RGB", (R * 3, R * 3))
    for i in range(3):
        for j in range(3):
            big.paste(im, (i * R, j * R))
    dr = ImageDraw.Draw(big)
    rnd = random.Random(seed)
    dark = tuple(int(c * 255 * 0.45) for c in base)
    light = tuple(min(255, int(c * 255 * 1.18)) for c in base)
    for k in range(0):   # kullanici: duvarda / kayada cizgi yok
        x, y = rnd.uniform(R, 2 * R), rnd.uniform(R, 2 * R)
        a = rnd.uniform(0, 2 * math.pi) if not streak else math.pi / 2 + rnd.uniform(-0.3, 0.3)
        pts = [(x, y)]
        for s in range(rnd.randint(3, 7)):
            a += rnd.uniform(-0.6, 0.6)
            L = rnd.uniform(25, 90)
            x += math.cos(a) * L; y += math.sin(a) * L
            pts.append((x, y))
        for ox in (-R, 0, R):
            for oy in (-R, 0, R):
                q = [(px + ox, py + oy) for px, py in pts]
                dr.line([(px + 3, py + 3) for px, py in q], fill=light, width=3)
                dr.line(q, fill=dark, width=6)
    out = big.crop((R, R, 2 * R, 2 * R))
    out.save(os.path.join(OUT, name + ".png"))
    print("TEX", name)


def bark_smooth(name, base, seed=4):
    """incir / pürüzsüz gri kabuk: dikey hafif çizgiler + yatay kısa halka izleri (dikişsiz)."""
    n = periodic_noise(R, 4, seed) * 0.5 + periodic_noise(R, 24, seed + 1)[:, :] * 0.2
    v = periodic_noise(R, 32, seed + 2)[:1, :].repeat(R, 0)  # dikey çizgiler
    t = 0.86 + 0.18 * np.digitize(n * 0.7 + v * 0.3, [0.42, 0.58]) / 2
    img = np.clip(np.array(base)[None, None, :] * t[..., None], 0, 1)
    im = Image.fromarray((img * 255).astype(np.uint8), "RGB")
    dr = ImageDraw.Draw(im)
    rnd = random.Random(seed)
    dk = tuple(int(c * 255 * 0.6) for c in base)
    for k in range(70):
        x = rnd.uniform(0, R); y = rnd.uniform(0, R); L = rnd.uniform(15, 45)
        for ox in (-R, 0, R):
            dr.line([(x - L / 2 + ox, y), (x + L / 2 + ox, y)], fill=dk, width=3)
    im.save(os.path.join(OUT, name + ".png"))
    print("TEX", name)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    G = lambda *c: tuple(int(x * 255) for x in c)
    leaf_cluster("flora_leaf_oak", "oak", [
        (G(0.40, 0.58, 0.26), G(0.30, 0.47, 0.21), G(0.17, 0.31, 0.14)),
        (G(0.36, 0.54, 0.24), G(0.27, 0.43, 0.19), G(0.15, 0.28, 0.13))], 70, (330, 430), seed=11)
    leaf_cluster("flora_leaf_chest", "chest", [
        (G(0.52, 0.68, 0.28), G(0.40, 0.56, 0.22), G(0.24, 0.38, 0.15)),
        (G(0.48, 0.64, 0.26), G(0.36, 0.52, 0.20), G(0.22, 0.35, 0.14))], 60, (480, 600), seed=12)
    leaf_cluster("flora_leaf_fig", "fig", [
        (G(0.42, 0.60, 0.25), G(0.31, 0.48, 0.20), G(0.18, 0.32, 0.14)),
        (G(0.46, 0.64, 0.28), G(0.34, 0.52, 0.22), G(0.20, 0.34, 0.15))], 26, (420, 520), seed=13)
    leaf_cluster("flora_leaf_maple", "maple", [
        (G(0.96, 0.40, 0.18), G(0.84, 0.26, 0.12), G(0.58, 0.14, 0.08)),
        (G(0.98, 0.58, 0.20), G(0.88, 0.42, 0.14), G(0.62, 0.24, 0.10)),
        (G(0.90, 0.28, 0.16), G(0.76, 0.18, 0.10), G(0.50, 0.10, 0.07))], 55, (330, 420), seed=14)
    leaf_cluster("flora_leaf_willow", "willow", [
        (G(0.66, 0.78, 0.38), G(0.54, 0.68, 0.30), G(0.36, 0.50, 0.22)),
        (G(0.60, 0.74, 0.34), G(0.48, 0.62, 0.27), G(0.32, 0.45, 0.20))], 0, (230, 300), twig=(110, 96, 60), seed=15)
    needle_spray("flora_leaf_spruce", [G(0.20, 0.36, 0.30), G(0.14, 0.27, 0.24), G(0.26, 0.43, 0.35)], (80, 58, 42), 2600, 90, seed=16)
    needle_spray("flora_leaf_cypress", [G(0.22, 0.40, 0.22), G(0.16, 0.31, 0.18), G(0.29, 0.48, 0.27)], (85, 62, 44), 1500, 100, seed=17, fan=True)
    needle_spray("flora_leaf_pinedry", [G(0.62, 0.52, 0.26), G(0.50, 0.40, 0.20), G(0.42, 0.44, 0.24)], (78, 58, 40), 900, 120, seed=18)
    needle_spray("flora_leaf_pine2", [G(0.30, 0.48, 0.28), G(0.21, 0.37, 0.23), G(0.37, 0.55, 0.31)], (82, 60, 42), 2000, 130, seed=19)
    rock_tex("flora_rock", (0.66, 0.64, 0.60), seed=3, cracks=12)
    rock_tex("flora_rock_streak", (0.66, 0.64, 0.60), seed=7, cracks=18, streak=True)
    bark_smooth("flora_bark_smooth", (0.66, 0.63, 0.58))
