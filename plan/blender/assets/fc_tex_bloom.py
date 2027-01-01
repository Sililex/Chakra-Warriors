"""Sakura çiçek dalı kartı dokusu (alfa): alt ortadan çıkan koyu dal + sürgünler, üzerinde kümeli 5 taçyapraklı
beyaz-pembe Somei-yoshino çiçekleri (kaynak: refs/flora_real/sakura_*.jpg — tam açmada yaprak neredeyse yok, çiçekler dal
boyunca top top), birkaç taze yeşil-kızıl yaprak. Çıktı: _tmp/assets/tex/fc_leaf_sakura_bloom.png (+ azalea: _azalea, mezar çiçeği: _kiku).
Kullanım: python fc_tex_bloom.py"""
import os, math, random
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
OUT = os.path.join(ROOT, "_tmp", "assets", "tex")
S = 1024


def branch(d, rnd, p, ang, L, w, depth, ends):
    x, y = p
    pts = [(x, y)]
    for i in range(6):
        ang += rnd.uniform(-0.18, 0.18)
        x += math.cos(ang) * L / 6; y -= math.sin(ang) * L / 6
        pts.append((x, y))
    d.line(pts, fill=(78, 52, 46, 255), width=max(2, int(w)), joint="curve")
    ends.append((x, y))
    for (px, py) in pts[2:]:
        ends.append((px, py))
    if depth > 0:
        for k in range(rnd.randint(2, 3)):
            i = rnd.randint(2, 5)
            branch(d, rnd, pts[i], ang + rnd.choice((-1, 1)) * rnd.uniform(0.4, 0.9), L * 0.55, w * 0.6, depth - 1, ends)


def flower(d, rnd, c, r, pal):
    cx, cy = c
    a0 = rnd.uniform(0, 6.28)
    base = rnd.choice(pal)
    for k in range(5):
        a = a0 + k * 2 * math.pi / 5
        px, py = cx + math.cos(a) * r * 0.55, cy + math.sin(a) * r * 0.55
        rr = r * 0.52
        d.ellipse((px - rr, py - rr, px + rr, py + rr), fill=base + (255,))
        # taçyaprak ucu çentik + kenar gölgesi
    d.ellipse((cx - r * 0.28, cy - r * 0.28, cx + r * 0.28, cy + r * 0.28), fill=(214, 92, 128, 255))
    for k in range(6):
        a = a0 + k * 1.05
        d.line((cx, cy, cx + math.cos(a) * r * 0.42, cy + math.sin(a) * r * 0.42), fill=(240, 200, 120, 255), width=2)


def make(name, pal, leaf_col, n_fl, fl_r, seed):
    rnd = random.Random(seed)
    im = Image.new("RGBA", (S, S), pal[1] + (0,))     # saydam piksel rengi = çiçek rengi (kenar kararması yok)
    d = ImageDraw.Draw(im)
    ends = []
    for a in (1.05, 1.57, 2.09):
        branch(d, rnd, (S / 2, S - 4), a + rnd.uniform(-0.1, 0.1), S * (0.5 if a == 1.57 else 0.42), 14, 2, ends)
    for k in range(int(n_fl * 0.12)):         # taze yapraklar
        x, y = rnd.choice(ends)
        a = rnd.uniform(0, 6.28); L = rnd.uniform(26, 44)
        q = [(x, y), (x + math.cos(a + 0.4) * L * 0.5, y + math.sin(a + 0.4) * L * 0.5), (x + math.cos(a) * L, y + math.sin(a) * L),
             (x + math.cos(a - 0.4) * L * 0.5, y + math.sin(a - 0.4) * L * 0.5)]
        d.polygon(q, fill=leaf_col + (255,))
    for k in range(n_fl):
        x, y = rnd.choice(ends)
        x += rnd.gauss(0, 30); y += rnd.gauss(0, 30)
        if 30 < x < S - 30 and 30 < y < S - 60:
            flower(d, rnd, (x, y), fl_r * rnd.uniform(0.8, 1.15), pal)
    a = im.split()[3].filter(ImageFilter.MaxFilter(3)).point(lambda v: 255 if v > 100 else 0)
    im.putalpha(a)
    im.save(os.path.join(OUT, name + ".png"))
    print("TEX", name)


make("fc_leaf_sakura_bloom", [(255, 240, 244), (252, 222, 232), (248, 206, 222), (255, 248, 250)], (120, 140, 70), 230, 30, 5)
make("fc_leaf_azalea", [(236, 92, 150), (226, 70, 132), (244, 120, 170)], (60, 110, 40), 140, 34, 9)
make("fc_leaf_kiku", [(250, 248, 240), (255, 236, 150), (250, 250, 250), (240, 120, 110)], (70, 110, 50), 90, 40, 13)
