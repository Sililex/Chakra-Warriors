"""Bahçe çiçeği + ot yaprağı kart dokuları (alfa). Çiçek kartı: alttan yelpaze gibi açılan ince yeşil saplar, uçlarda
çeşitli boyda çok sayıda küçük çiçek (5-8 taçyaprak, kimi yarı açık / tomurcuk), saplarda mızrak yaprakçıklar.
Ot kartı: tabandan çıkan, kıvrık mızrak / dilimli yapraklar (koyu-açık damarlı), toprağı örten yaprak kitlesi.
Çıktı: _tmp/assets/tex/fc_fl_<renk>.png, fc_herb.png   Kullanım: python fc_tex_garden.py"""
import os, math, random
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
OUT = os.path.join(ROOT, "_tmp", "assets", "tex")
S = 512
STEM = (74, 120, 46)


def leaf(d, x, y, a, L, wdt, col, vein):
    pts = []
    for i in range(9):
        t = i / 8
        w = math.sin(math.pi * t) ** 0.8 * wdt
        cx = x + math.cos(a) * L * t; cy = y - math.sin(a) * L * t
        pts.append((cx + math.cos(a + 1.57) * w, cy - math.sin(a + 1.57) * w))
    for i in range(8, -1, -1):
        t = i / 8
        w = math.sin(math.pi * t) ** 0.8 * wdt
        cx = x + math.cos(a) * L * t; cy = y - math.sin(a) * L * t
        pts.append((cx - math.cos(a + 1.57) * w, cy + math.sin(a + 1.57) * w))
    d.polygon(pts, fill=col + (255,))
    d.line((x, y, x + math.cos(a) * L * 0.9, y - math.sin(a) * L * 0.9), fill=vein + (255,), width=1)


def bloom(d, rnd, cx, cy, r, pal, center):
    n = rnd.choice((5, 5, 6, 8))
    a0 = rnd.uniform(0, 6.28)
    base = rnd.choice(pal)
    dark = tuple(int(c * 0.78) for c in base)
    if r < 5:                                         # tomurcuk
        d.ellipse((cx - r, cy - r * 1.3, cx + r, cy + r * 0.6), fill=dark + (255,))
        return
    sq = rnd.uniform(0.55, 1.0)                       # yandan görünüş (basık)
    for k in range(n):
        a = a0 + k * 2 * math.pi / n
        px, py = cx + math.cos(a) * r * 0.55, cy + math.sin(a) * r * 0.55 * sq
        rr = r * (0.5 if n <= 6 else 0.38)
        d.ellipse((px - rr, py - rr * sq, px + rr, py + rr * sq), fill=dark + (255,))
        d.ellipse((px - rr * 0.78, py - rr * 0.78 * sq, px + rr * 0.78, py + rr * 0.78 * sq), fill=base + (255,))
    rc = r * 0.24
    d.ellipse((cx - rc, cy - rc * sq, cx + rc, cy + rc * sq), fill=center + (255,))


def flower_card(name, pal, center, seed, n=70):
    rnd = random.Random(seed)
    im = Image.new("RGBA", (S, S), STEM + (0,))
    d = ImageDraw.Draw(im)
    tips = []
    for k in range(rnd.randint(11, 14)):              # saplar
        a = math.radians(rnd.uniform(48, 132))
        L = rnd.uniform(0.45, 0.9) * S
        x, y = S / 2 + rnd.uniform(-20, 20), S - 2
        pts = [(x, y)]
        for i in range(5):
            a += rnd.uniform(-0.12, 0.12)
            x += math.cos(a) * L / 5; y -= math.sin(a) * L / 5
            pts.append((x, y))
        d.line(pts, fill=STEM + (255,), width=3, joint="curve")
        for (px, py) in pts[1:4]:
            if rnd.random() < 0.6:
                leaf(d, px, py, a + rnd.choice((-1, 1)) * rnd.uniform(0.5, 1.1), rnd.uniform(28, 52), rnd.uniform(5, 9),
                     (70 + rnd.randint(-10, 15), 128 + rnd.randint(-15, 15), 48), (110, 160, 80))
        tips.append((x, y))
        for (px, py) in pts[3:]:
            if rnd.random() < 0.5:
                tips.append((px + rnd.uniform(-14, 14), py))
    for k in range(n):                                # çok sayıda küçük çiçek, çeşitli boy
        x, y = rnd.choice(tips)
        x += rnd.gauss(0, 14); y += rnd.gauss(0, 12)
        r = rnd.choice((3.5, 4.5, 10, 13, 16, 20, 26, 30))
        if 26 < x < S - 26 and 26 < y < S - 40:
            if r > 5:
                d.line((x, y, x + rnd.uniform(-6, 6), y + r * 1.4), fill=STEM + (255,), width=2)
            bloom(d, rnd, x, y, r, pal, center)
    a = im.split()[3].point(lambda v: 255 if v > 100 else 0)
    im.putalpha(a)
    im.save(os.path.join(OUT, name + ".png"))
    print("TEX", name)


def herb_card(name, seed):
    rnd = random.Random(seed)
    im = Image.new("RGBA", (S, S), (70, 118, 46, 0))
    d = ImageDraw.Draw(im)
    for k in range(34):
        a = math.radians(rnd.uniform(30, 150))
        L = rnd.uniform(0.35, 0.85) * S
        g = rnd.randint(-22, 22)
        leaf(d, S / 2 + rnd.uniform(-60, 60), S - 2, a, L, rnd.uniform(14, 30),
             (64 + g // 2, 116 + g, 42 + g // 3), (104 + g, 156 + g, 82))
    a = im.split()[3].point(lambda v: 255 if v > 100 else 0)
    im.putalpha(a)
    im.save(os.path.join(OUT, name + ".png"))
    print("TEX", name)


PAL = {
    "red": ([(214, 38, 40), (230, 62, 52), (196, 28, 44)], (250, 210, 80)),
    "yellow": ([(250, 206, 40), (255, 222, 80), (240, 186, 30)], (190, 110, 30)),
    "purple": ([(146, 82, 196), (168, 104, 214), (124, 66, 176)], (250, 230, 120)),
    "pink": ([(240, 128, 172), (248, 160, 196), (226, 104, 156)], (250, 230, 140)),
    "blue": ([(88, 120, 220), (110, 146, 236), (74, 100, 200)], (250, 240, 200)),
    "white": ([(250, 250, 246), (240, 240, 236), (255, 252, 240)], (246, 196, 50)),
}
for i, (k, (pal, c)) in enumerate(PAL.items()):
    flower_card("fc_fl_" + k, pal, c, 300 + i)
herb_card("fc_herb", 77)
