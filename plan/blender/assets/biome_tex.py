"""Biyom türleri dokuları (sistem python + PIL; Blender gerekmez). Çıktı: _tmp/assets/tex/bio_*.png
flora_tex.py ile aynı el boyaması hat: alfa kesimli yaprak demetleri (cel 3 ton: açık yarı / koyu yarı / damar),
dikişsiz kabuk / kaya dokuları (geniş düz ton lekeleri + seyrek koyu çizgi).
Kullanım: python plan/blender/assets/biome_tex.py"""
import math, random, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFilter
import numpy as np
import flora_tex as FT

OUT = FT.OUT
S = FT.S; R = FT.R
G = lambda *c: tuple(int(x * 255) for x in c)


def _save_alpha(im, name, res=(R, R)):
    im = im.resize(res, Image.LANCZOS)
    a = np.array(im)
    a[..., 3] = np.where(a[..., 3] > 110, 255, 0)
    rgb = Image.fromarray(a[..., :3]).filter(ImageFilter.MaxFilter(5))
    b = np.array(rgb); m = a[..., 3] == 0; a[m, :3] = b[m]
    Image.fromarray(a).save(os.path.join(OUT, name + ".png"))
    print("TEX", name)


def palm_frond(name, cols, rachis, seed, droop=0.0, n=34, stiff=False):
    """palmiye yaprağı (tüysü): v=0 dip, v=1 uç; orta damar boyunca iki yana sarkık şerit yaprakçıklar.
    Doku dikey (genişlik 1/2): u ekseni yaprağın enine."""
    rnd = random.Random(seed)
    W, H = S // 2, S * 2
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    cx = W / 2
    dr.line([(cx, H), (cx, 0)], fill=rachis + (255,), width=16)
    for i in range(n):
        t = (i + 0.5) / n
        y = H * (1 - t)
        L = W * 0.48 * math.sin(math.pi * (0.12 + 0.88 * t)) ** 0.6 * rnd.uniform(0.85, 1.05)
        for sg in (-1, 1):
            ang = math.radians(rnd.uniform(28, 42) if not stiff else rnd.uniform(40, 55))
            ex = cx + sg * L * math.sin(ang); ey = y - L * math.cos(ang) * 0.35 + L * droop
            hi, mid, lo = rnd.choice(cols)
            w = H / n * (0.95 if not stiff else 0.7)
            # şerit yaprakçık: üst yarı açık, alt yarı koyu (cel)
            p0 = (cx, y); p1 = (ex, ey)
            nx, ny = -(p1[1] - p0[1]), (p1[0] - p0[0]); ln = math.hypot(nx, ny) or 1; nx /= ln; ny /= ln
            mid_pt = ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2)
            dr.polygon([p0, (mid_pt[0] + nx * w, mid_pt[1] + ny * w), p1], fill=hi + (255,))
            dr.polygon([p0, (mid_pt[0] - nx * w, mid_pt[1] - ny * w), p1], fill=mid + (255,))
            dr.line([p0, p1], fill=lo + (255,), width=4)
    _save_alpha(im, name, (R // 2, R * 2))


def bark_palm(name, base, seed):
    """palmiye gövdesi: yatay halka bantları (yaprak sapı izleri) + çapraz elmas pullar, dikişsiz."""
    rnd = random.Random(seed)
    img = Image.new("RGB", (R, R), tuple(int(c * 255) for c in base))
    dr = ImageDraw.Draw(img)
    rows = 8
    dk = tuple(int(c * 255 * 0.62) for c in base); lt = tuple(min(255, int(c * 255 * 1.15)) for c in base)
    md = tuple(int(c * 255 * 0.85) for c in base)
    for r_ in range(rows):
        y0 = r_ * R / rows
        off = (R / 12) if r_ % 2 else 0
        for k in range(-1, 7):
            x0 = k * R / 6 + off
            w = R / 6; h = R / rows
            pts = [(x0, y0 + h * 0.15), (x0 + w / 2, y0 + h * 0.0), (x0 + w, y0 + h * 0.15), (x0 + w * 0.9, y0 + h * 0.92), (x0 + w * 0.1, y0 + h * 0.92)]
            dr.polygon(pts, fill=lt if rnd.random() < 0.5 else md)
            dr.line([(x0 + w * 0.1, y0 + h * 0.92), (x0 + w * 0.9, y0 + h * 0.92)], fill=dk, width=9)
            dr.line([(x0 + w * 0.5, y0 + h * 0.05), (x0 + w * 0.5, y0 + h * 0.4)], fill=md, width=3)
    img.save(os.path.join(OUT, name + ".png"))
    print("TEX", name)


def bark_birch(name, seed):
    """huş: beyaz-krem kabuk, yatay koyu kısa çizgiler (lentisel), seyrek siyah düğüm lekeleri. dikişsiz (yatay sarar)."""
    rnd = random.Random(seed)
    n = FT.periodic_noise(R, 4, seed) * 0.6 + FT.periodic_noise(R, 16, seed + 1) * 0.4
    lv = np.digitize(n, [0.42, 0.6])
    tone = np.array([0.86, 0.94, 1.0])[lv]
    base = np.array([0.93, 0.91, 0.85])
    img = np.clip(base[None, None, :] * tone[..., None], 0, 1)
    im = Image.fromarray((img * 255).astype(np.uint8), "RGB")
    dr = ImageDraw.Draw(im)
    for k in range(140):
        x = rnd.uniform(0, R); y = rnd.uniform(0, R); L = rnd.uniform(20, 90); th = rnd.choice((3, 4, 6))
        c = rnd.choice(((40, 36, 34), (70, 64, 58), (110, 100, 90)))
        for ox in (-R, 0, R):
            dr.line([(x - L / 2 + ox, y), (x + L / 2 + ox, y)], fill=c, width=th)
    for k in range(9):
        x = rnd.uniform(0, R); y = rnd.uniform(0, R); w = rnd.uniform(40, 80); h = rnd.uniform(18, 34)
        for ox in (-R, 0, R):
            dr.polygon([(x - w / 2 + ox, y), (x + ox, y - h / 2), (x + w / 2 + ox, y), (x + ox, y + h / 2)], fill=(30, 28, 28))
    im.save(os.path.join(OUT, name + ".png"))
    print("TEX", name)


def momiji_cluster(name, palettes, n, seed):
    """Japon akçaağacı (momiji): 7 loblu ince parmak yaprak, kızıl tonlar."""
    rnd = random.Random(seed)
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    cx, cy = S / 2, S * 0.5
    twig = (96, 52, 40, 255)
    for k in range(5):
        a = k * 2 * math.pi / 5 + 0.2
        dr.line([(cx, cy), (cx + math.cos(a) * S * 0.4, cy + math.sin(a) * S * 0.4)], fill=twig, width=8)
    for i in range(n):
        ring = i / n
        a = rnd.uniform(0, 2 * math.pi)
        bx, by = rnd.uniform(S * 0.14, S * 0.86), rnd.uniform(S * 0.14, S * 0.86)    # kareyi doldur (yuvarlak rozet değil)
        size = rnd.uniform(280, 360) * (1 - 0.2 * ring)
        hi, mid, lo = rnd.choice(palettes)
        rot = a + rnd.uniform(-0.5, 0.5)
        pts = []
        for j in range(70):
            th = 2 * math.pi * j / 70
            lob = abs(math.cos(th * 3.5)) ** 4
            rr = size * (0.16 + 0.42 * lob)
            if abs(((th + math.pi) % (2 * math.pi)) - math.pi) > 2.75:   # sap çentiği
                rr = size * 0.1
            pts.append((bx + math.cos(th + rot) * rr, by + math.sin(th + rot) * rr))
        dr.polygon(pts, fill=mid + (255,))
        # yarısı açık
        half = [p for j, p in enumerate(pts) if math.sin(2 * math.pi * j / 70) >= 0]
        if len(half) > 2:
            dr.polygon(half + [(bx, by)], fill=hi + (255,))
        for k in range(7):
            th = 2 * math.pi * k / 7 + rot + math.pi / 7
            dr.line([(bx, by), (bx + math.cos(th) * size * 0.5, by + math.sin(th) * size * 0.5)], fill=lo + (255,), width=4)
    _save_alpha(im, name)


def ivy_strand(name, palettes, seed, n_strands=4):
    """sarkan sarmaşık şeridi: üstten aşağı 4 ince sürgün, boyunca kalp yapraklar (dikey kart)."""
    rnd = random.Random(seed)
    W, H = S // 2, S * 2
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    for s in range(n_strands):
        x0 = W * (0.2 + 0.6 * s / max(1, n_strands - 1)) + rnd.uniform(-30, 30)
        L = H * rnd.uniform(0.7, 0.99)
        pts = [(x0 + 50 * math.sin(t * 5 + s * 1.7), t * L) for t in [i / 30 for i in range(31)]]
        dr.line(pts, fill=(78, 70, 44, 255), width=8)
        for i in range(18):
            t = rnd.uniform(0.0, 0.98)
            px = x0 + 50 * math.sin(t * 5 + s * 1.7); py = t * L
            sz = rnd.uniform(170, 240) * (1 - 0.3 * t)
            hi, mid, lo = rnd.choice(palettes)
            sg = rnd.choice((-1, 1))
            cx = px + sg * sz * 0.55; cy = py + sz * 0.2
            # kalp yaprak: iki daire + uç üçgen
            dr.ellipse([cx - sz * 0.5, cy - sz * 0.45, cx, cy + sz * 0.15], fill=mid + (255,))
            dr.ellipse([cx, cy - sz * 0.45, cx + sz * 0.5, cy + sz * 0.15], fill=hi + (255,))
            dr.polygon([(cx - sz * 0.48, cy - sz * 0.05), (cx + sz * 0.48, cy - sz * 0.05), (cx, cy + sz * 0.55)], fill=mid + (255,))
            dr.polygon([(cx, cy - sz * 0.05), (cx + sz * 0.48, cy - sz * 0.05), (cx, cy + sz * 0.55)], fill=hi + (255,))
            dr.line([(cx, cy - sz * 0.3), (cx, cy + sz * 0.45)], fill=lo + (255,), width=3)
    _save_alpha(im, name, (R // 2, R * 2))


def mush_cap(name, seed):
    """mantar şapkası (UV: u = çevre, v = merkezden kenara): açık lekeler + kenara doğru ışınsal çizgiler. gri tonlu (köşe
    rengiyle çarpılır)."""
    rnd = random.Random(seed)
    n = FT.periodic_noise(R, 5, seed) * 0.7 + FT.periodic_noise(R, 18, seed + 1) * 0.3
    lv = np.digitize(n, [0.45, 0.62])
    tone = np.array([0.70, 0.76, 0.80])[lv]
    img = np.repeat(tone[..., None], 3, axis=2)
    im = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8), "RGB")
    dr = ImageDraw.Draw(im)
    for k in range(36):       # ışınsal ince çizgi (kenar bölgesi = v yüksek = görüntüde alt)
        x = rnd.uniform(0, R); y0 = rnd.uniform(R * 0.55, R * 0.8)
        for ox in (-R, 0, R):
            dr.line([(x + ox, y0), (x + ox + rnd.uniform(-6, 6), R)], fill=(150, 146, 142), width=3)
    for k in range(26):       # açık benekler (Myōboku / Shikkotsu: şapkada lekeler)
        x = rnd.uniform(0, R); y = rnd.uniform(R * 0.05, R * 0.7); r = rnd.uniform(18, 46) * (1.2 - y / R)
        for ox in (-R, 0, R):
            dr.ellipse([x - r * 1.3 + ox, y - r, x + r * 1.3 + ox, y + r], fill=(255, 252, 240))
    im.save(os.path.join(OUT, name + ".png"))
    print("TEX", name)


def myoboku_cap(name, seed, under=False):
    """Myōboku yaprak-şapka (renkli doku; köşe rengi yalnız ton): yosun yeşili lekeli kadife, üstte kırmızı-kahve benek
    kümeleri (ref: myoboku.png kubbeler); under=True: koyu yeşil, kalın açık damarlar."""
    rnd = random.Random(seed)
    n = FT.periodic_noise(R, 6, seed) * 0.6 + FT.periodic_noise(R, 22, seed + 1) * 0.4
    lv = np.digitize(n, [0.42, 0.58])
    if under:
        pal = np.array([[0.20, 0.30, 0.13], [0.25, 0.36, 0.16], [0.29, 0.41, 0.19]])
    else:
        pal = np.array([[0.40, 0.58, 0.20], [0.48, 0.66, 0.24], [0.56, 0.74, 0.30]])
    img = pal[lv]
    im = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8), "RGB")
    dr = ImageDraw.Draw(im)
    if under:
        for k in range(10):
            x = k * R / 10 + R / 20
            for ox in (-R, 0, R):
                dr.line([(x + ox, 0), (x + ox + 20, R)], fill=(96, 120, 60), width=14)
    else:
        for k in range(9):
            cx = rnd.uniform(0, R); cy = rnd.uniform(R * 0.15, R * 0.85)
            for j in range(rnd.randint(4, 9)):
                x = cx + rnd.gauss(0, 50); y = cy + rnd.gauss(0, 34); r = rnd.uniform(8, 22)
                for ox in (-R, 0, R):
                    dr.ellipse([x - r * 1.3 + ox, y - r, x + r * 1.3 + ox, y + r], fill=rnd.choice(((150, 92, 44), (132, 76, 40), (160, 104, 52))))
    im.save(os.path.join(OUT, name + ".png"))
    print("TEX", name)


def mush_gill(name, seed):
    """lamel (u = çevre): sık dikey koyu-açık çizgiler."""
    rnd = random.Random(seed)
    im = Image.new("RGB", (R, R), (225, 222, 215))
    dr = ImageDraw.Draw(im)
    for k in range(96):
        x = k * R / 96 + rnd.uniform(-2, 2)
        dr.line([(x, 0), (x, R)], fill=(120, 112, 104), width=4)
    im.save(os.path.join(OUT, name + ".png"))
    print("TEX", name)


def mush_stalk(name, seed):
    """sap: dikey lifli çizgiler + seyrek yatay pul halkaları (dikişsiz)."""
    rnd = random.Random(seed)
    v = FT.periodic_noise(R, 40, seed)[:1, :].repeat(R, 0)
    n = FT.periodic_noise(R, 6, seed + 1)
    t = 0.86 + 0.14 * np.digitize(v * 0.6 + n * 0.4, [0.42, 0.58]) / 2
    img = np.repeat(t[..., None], 3, axis=2)
    im = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8), "RGB")
    dr = ImageDraw.Draw(im)
    for k in range(40):
        x = rnd.uniform(0, R); y = rnd.uniform(0, R); L = rnd.uniform(20, 60)
        for ox in (-R, 0, R):
            dr.arc([x - L + ox, y - 8, x + L + ox, y + 8], 0, 180, fill=(170, 164, 156), width=3)
    im.save(os.path.join(OUT, name + ".png"))
    print("TEX", name)


def mist_band(name, seed):
    """yumuşak sis şeridi (alfa kesim değil: kenarlı bulut lekeleri, cel 2 ton)."""
    rnd = random.Random(seed)
    W, H = R, R // 4
    im = Image.new("RGBA", (W * 3, H), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    for k in range(70):
        x = rnd.uniform(W, 2 * W); y = H * rnd.uniform(0.35, 0.65); rx = rnd.uniform(40, 120); ry = rnd.uniform(18, 40)
        c = (236, 240, 240, 255) if rnd.random() < 0.6 else (214, 222, 224, 255)
        for ox in (-W, 0, W):
            dr.ellipse([x - rx + ox, y - ry, x + rx + ox, y + ry], fill=c)
    im = im.crop((W, 0, 2 * W, H))
    a = np.array(im)
    a[..., 3] = np.where(a[..., 3] > 110, 255, 0)
    rgb = Image.fromarray(a[..., :3]).filter(ImageFilter.MaxFilter(5))
    b = np.array(rgb); m = a[..., 3] == 0; a[m, :3] = b[m]
    Image.fromarray(a).save(os.path.join(OUT, name + ".png"))
    print("TEX", name)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    palm_frond("bio_palm_frond", [(G(0.52, 0.72, 0.30), G(0.36, 0.56, 0.22), G(0.22, 0.36, 0.14)),
                                  (G(0.48, 0.68, 0.28), G(0.33, 0.52, 0.20), G(0.20, 0.33, 0.13))], (120, 104, 60), 31)
    palm_frond("bio_date_frond", [(G(0.62, 0.70, 0.48), G(0.46, 0.56, 0.38), G(0.30, 0.38, 0.26)),
                                  (G(0.58, 0.66, 0.44), G(0.43, 0.52, 0.35), G(0.28, 0.35, 0.24))], (140, 124, 84), 32, stiff=True, n=44)
    bark_palm("bio_bark_palm", (0.66, 0.56, 0.42), 33)
    bark_birch("bio_bark_birch", 34)
    FT.leaf_cluster("bio_leaf_birch", "chest", [
        (G(0.78, 0.82, 0.34), G(0.62, 0.70, 0.26), G(0.40, 0.48, 0.18)),
        (G(0.92, 0.80, 0.30), G(0.78, 0.64, 0.22), G(0.52, 0.42, 0.14))], 80, (200, 260), twig=(70, 60, 54), seed=35)
    FT.leaf_cluster("bio_leaf_mangrove", "x", [
        (G(0.36, 0.52, 0.26), G(0.24, 0.40, 0.20), G(0.13, 0.24, 0.12)),
        (G(0.40, 0.56, 0.28), G(0.27, 0.43, 0.21), G(0.15, 0.27, 0.13))], 46, (330, 420), twig=(80, 62, 48), seed=36)
    momiji_cluster("bio_leaf_momiji", [
        (G(0.95, 0.30, 0.16), G(0.80, 0.16, 0.10), G(0.50, 0.07, 0.06)),
        (G(0.98, 0.46, 0.18), G(0.88, 0.30, 0.12), G(0.58, 0.14, 0.08)),
        (G(0.86, 0.20, 0.18), G(0.68, 0.10, 0.12), G(0.42, 0.05, 0.07))], 85, 37)
    momiji_cluster("bio_leaf_momiji_gold", [
        (G(0.99, 0.70, 0.22), G(0.92, 0.52, 0.14), G(0.64, 0.30, 0.08)),
        (G(0.97, 0.56, 0.18), G(0.88, 0.40, 0.12), G(0.60, 0.22, 0.08)),
        (G(0.96, 0.80, 0.30), G(0.88, 0.64, 0.20), G(0.60, 0.40, 0.12))], 85, 48)
    ivy_strand("bio_ivy_strand", [
        (G(0.46, 0.64, 0.28), G(0.32, 0.50, 0.22), G(0.18, 0.32, 0.14)),
        (G(0.42, 0.60, 0.26), G(0.29, 0.46, 0.20), G(0.16, 0.30, 0.13))], 38)
    mush_cap("bio_mush_cap", 39)
    mush_gill("bio_mush_gill", 40)
    myoboku_cap("bio_myoboku_cap", 46)
    myoboku_cap("bio_myoboku_under", 47, under=True)
    mush_stalk("bio_mush_stalk", 41)
    mist_band("bio_mist", 42)
    FT.rock_tex("bio_rock_karst", (0.58, 0.62, 0.58), seed=43, cracks=20, streak=True)
    FT.rock_tex("bio_rock_granite", (0.74, 0.70, 0.66), seed=44, cracks=10)
    FT.needle_spray("bio_leaf_pine_coast", [G(0.24, 0.42, 0.30), G(0.17, 0.32, 0.24), G(0.31, 0.50, 0.34)], (82, 58, 42), 2200, 140, seed=45)
