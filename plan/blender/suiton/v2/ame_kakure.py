# Ame Kakure no Jutsu v2 (Suiton rehberi kart 098): yağış çizgilerine ayrılan beden. Palet K.
# Parçalar: beden (insan siluetinde dikey yağmur çizgileri demeti, 1.8 m; A = 1 - yükseklik: çözülme omuzdan aşağı, kuruluş ayaktan yukarı)
# · damla (dar yağmur sütununun çizgisi, Godot +Y boyunca) · islak dokusu. Çıkış: godot/data/fx_ame_kakure.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from s091_yardim import *

basla(98)


def gen(z):
    """yükseklikte siluet yarı genişliği (x, y): bacak, bel, omuz, baş"""
    if z < 0.85:
        return 0.22, 0.12
    if z < 1.1:
        return 0.2, 0.12
    if z < 1.45:
        return 0.27, 0.14
    if z < 1.55:
        return 0.24, 0.13
    return 0.11, 0.11


bd = Su()
for k in range(46):
    z0 = random.uniform(0.05, 1.7)
    boy = random.uniform(0.25, 0.55)
    gx, gy = gen(z0 + boy * 0.5)
    x = random.uniform(-gx, gx)
    if z0 < 0.85 and abs(x) < 0.05:
        x = 0.07 if x >= 0 else -0.07            # bacak arası boşluk
    y = random.uniform(-gy, gy)
    r = random.uniform(0.012, 0.022)
    o = boru([Vector((x, y, z0 + boy)), Vector((x, y, z0 + boy * 0.5)), Vector((x, y, z0))], lambda u, r=r: r * math.sin(math.pi * min(1.0, u * 1.2)) ** 0.5 + 0.003,
             nu=5, nv=4, foam=lambda u, v: 0.75 if u > 0.8 else 0.0, faz=random.random())
    o.A = [max(0.05, 1.0 - (p.z / 1.85)) for p in o.V]
    o.R = [0.0] * len(o.V)
    bd.ekle(o)
bd.kur("beden")

dm = boru([Vector((0, 0, 0.45)), Vector((0, 0, 0.0)), Vector((0, 0, -0.45))], lambda u: 0.02 * math.sin(math.pi * min(1.0, u * 1.25)) ** 0.5 + 0.003,
          nu=5, nv=4, foam=lambda u, v: 0.75 if u > 0.8 else 0.0, faz=0.3)
dm.kur("damla")

disa_aktar("ame_kakure", {"islak": islak_doku(128, 8.8, golcuk=True)})
if "--onizle" in sys.argv:
    onizle_su("ame_kakure", "sK", yerlesim={"damla": (1, 0, 1)}, acilar=[("on", (0.4, 6, 1), (0.4, 0, 0.95), 2.6), ("yan", (6, 0, 1), (0, 0, 0.95), 2.6)])
