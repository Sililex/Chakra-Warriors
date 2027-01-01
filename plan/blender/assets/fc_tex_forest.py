"""Ölüm Ormanı kart dokuları (alfa): fc_moss (yosun yastığı: düzensiz kenarlı, içi lifli öbek), fc_moss_hang (dallardan
sarkan yosun / liken saçağı), fc_fern (eğrelti yaprağı: orta damar + karşılıklı tüyümsü yaprakçıklar, uca doğru incelir),
fc_vine (sarmaşık: kıvrık sap boyunca kalp biçimli yapraklar), fc_mush_gill (dev mantar şapka altı).
Kaynak: refs/cw04/flora/Forest_of_Death__* (kalın yosun örtüsü, sarkan sarmaşık), anime orman sahneleri.
Kullanım: python fc_tex_forest.py"""
import os, math, random
from PIL import Image, ImageDraw

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
OUT = os.path.join(ROOT, "_tmp", "assets", "tex")
S = 512


def save(im, name, bg):
    a = im.split()[3].point(lambda v: 255 if v > 100 else 0)
    im.putalpha(a)
    im.save(os.path.join(OUT, name + ".png"))
    print("TEX", name)


def moss():
    rnd = random.Random(3)
    im = Image.new("RGBA", (S, S), (92, 124, 50, 0)); d = ImageDraw.Draw(im)
    for k in range(260):                       # öbekler: merkezde yoğun, kenarda seyrek -> düzensiz kenar
        a = rnd.uniform(0, 6.28); r = abs(rnd.gauss(0, 0.26)) * S
        x = S / 2 + math.cos(a) * r; y = S / 2 + math.sin(a) * r * 0.8
        rr = rnd.uniform(10, 34) * (1.0 - min(0.7, r / S))
        g = rnd.randint(-26, 26)
        d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=(78 + g // 2, 116 + g, 40 + g // 3, 255))
    for k in range(900):                       # lif / filiz noktaları
        x = rnd.uniform(40, S - 40); y = rnd.uniform(40, S - 40)
        if im.getpixel((int(x), int(y)))[3] > 0:
            g = rnd.randint(0, 50)
            d.line((x, y, x + rnd.uniform(-5, 5), y - rnd.uniform(3, 9)), fill=(120 + g, 160 + g // 2, 60, 255), width=2)
    save(im, "fc_moss", None)


def moss_hang():
    rnd = random.Random(5)
    im = Image.new("RGBA", (S, S), (96, 120, 70, 0)); d = ImageDraw.Draw(im)
    for k in range(70):
        x = rnd.uniform(30, S - 30); y = rnd.uniform(0, 40)
        L = rnd.uniform(0.4, 0.95) * S
        pts = [(x, y)]
        for i in range(10):
            x += rnd.uniform(-8, 8); y += L / 10
            pts.append((x, y))
        g = rnd.randint(-20, 20)
        d.line(pts, fill=(90 + g, 116 + g, 64 + g // 2, 255), width=rnd.choice((2, 3, 4)))
        for (px, py) in pts[1:]:
            if rnd.random() < 0.6:
                d.line((px, py, px + rnd.uniform(-14, 14), py + rnd.uniform(6, 18)), fill=(104 + g, 130 + g, 76, 255), width=2)
    save(im, "fc_moss_hang", None)


def fern():
    rnd = random.Random(8)
    im = Image.new("RGBA", (S, S), (60, 110, 40, 0)); d = ImageDraw.Draw(im)
    # yaprak: alt ortadan yukarı kıvrılan orta damar, karşılıklı yaprakçıklar
    pts = []
    for i in range(41):
        t = i / 40
        pts.append((S / 2 + math.sin(t * 2.2) * 50 * t, S - 6 - t * (S - 30)))
    for i in range(2, 40, 2):
        t = i / 40
        x, y = pts[i]
        L = math.sin(math.pi * min(1.0, t * 1.15)) * 120 + 10
        for s in (-1, 1):
            a = math.radians(90 + s * (62 - t * 25))
            ex, ey = x + math.cos(a) * L * -s * -1, y - math.sin(a) * L * 0.35
            ex = x + s * L * 0.85; ey = y - L * 0.55
            w = 9 * (1 - t * 0.6)
            poly = [(x, y - w * 0.4), ((x + ex) / 2, (y + ey) / 2 - w), (ex, ey), ((x + ex) / 2, (y + ey) / 2 + w), (x, y + w * 0.4)]
            g = rnd.randint(-14, 14)
            d.polygon(poly, fill=(62 + g // 2, 120 + g, 40, 255))
            # yaprakçık dişleri
            for k in range(3):
                u = 0.25 + k * 0.22
                qx, qy = x + (ex - x) * u, y + (ey - y) * u
                d.line((qx, qy, qx + s * 4, qy + 7), fill=(56, 106 + g, 36, 255), width=3)
    d.line(pts, fill=(70, 96, 40, 255), width=4)
    save(im, "fc_fern", None)


def vine():
    rnd = random.Random(11)
    im = Image.new("RGBA", (S, S), (60, 96, 44, 0)); d = ImageDraw.Draw(im)
    for v in range(3):
        x = S * (0.3 + 0.2 * v); pts = []
        for i in range(21):
            y = i / 20 * (S - 10) + 5
            pts.append((x + math.sin(i * 0.7 + v) * 26, y))
        d.line(pts, fill=(84, 92, 50, 255), width=4)
        for (px, py) in pts[1::2]:
            s = rnd.choice((-1, 1)); r = rnd.uniform(16, 28)
            cx, cy = px + s * r * 0.9, py + r * 0.2
            g = rnd.randint(-16, 16)
            d.polygon([(px, py), (cx - r * 0.7, cy - r * 0.6), (cx, cy - r * 0.2), (cx + r * 0.7, cy - r * 0.6), (cx + r * 0.1, cy + r)],
                      fill=(58 + g // 2, 104 + g, 40, 255))
    save(im, "fc_vine", None)


moss(); moss_hang(); fern(); vine()
