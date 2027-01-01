# Suien: Ryokuu v2 (Suiton rehberi kart 110): yeşil yağmur ve kapsamı sınırlı görüş perdesi. Palet G.
# Ölçüler metre (R 14). Parçalar: sert_yagmur (14 m yarıçaplı, 10 m boylu katmanda 210 ince çapraz yağmur çizgisi; A kenarda yüksek ->
# oyunda yağış önce kenarda görünür, içe yoğunlaşır; bölünmez), sis (zemine yakın, aralarında boşluk olan kesik sis öbekleri),
# halka (zeminde küçük ışık halkası: damla çarpması / aşınma), bulut (19 m yukarıda alçak, alt yüzü öbekli yağmur bulutu).
# Çıkış: godot/data/fx_suien_ryokuu.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from s101_110_yardim import *

basla(110)
R = 14.0
HY = 10.0

y = YA()
for k in range(210):
    r = R * math.sqrt(random.random())
    a = random.uniform(0, math.tau)
    x0, y0 = math.cos(a) * r, math.sin(a) * r
    z0 = random.uniform(0, HY)
    boy = random.uniform(0.6, 1.1)
    w = 0.035
    ar = r / R
    for d in ((1, 0), (0, 1)):
        dx, dy = d[0] * w, d[1] * w
        i0 = y.n((x0 - dx, y0 - dy, z0), 0.0, 0.75, k / 210, ar)
        i1 = y.n((x0 + dx, y0 + dy, z0), 0.0, 0.75, k / 210, ar)
        i2 = y.n((x0 + dx * 0.3, y0 + dy * 0.3, z0 + boy), 1.0, 0.1, k / 210, ar)
        i3 = y.n((x0 - dx * 0.3, y0 - dy * 0.3, z0 + boy), 1.0, 0.1, k / 210, ar)
        y.F.append((i0, i1, i2, i3))
y.kur("sert_yagmur", sert=True)

# sis: 14 alçak öbek (yarıçap 1.6-3.2 m, boy 0.3-0.7 m); öbek başına rastgele A -> dağılırken aralarda boşluk
sis = YA()
for k in range(14):
    r = R * 0.8 * math.sqrt(random.random())
    a = random.uniform(0, math.tau)
    cx, cy = math.cos(a) * r, math.sin(a) * r
    rr = random.uniform(1.6, 3.2)
    hh = random.uniform(0.3, 0.7)
    aa = random.uniform(0.3, 1.0)
    ev = random.random() * 10

    def obek(u, v, cx=cx, cy=cy, rr=rr, hh=hh, aa=aa, ev=ev):
        t = v * math.tau
        kn = 1.0 + 0.22 * gn((math.cos(t) * 1.5, math.sin(t) * 1.5, ev), 1.0, 1)
        rad = rr * kn * math.sin(u * math.pi / 2 + 0.0001) if u < 1 else rr * kn
        rad = rr * kn * (1 - (1 - u) ** 2) ** 0.5
        z = hh * (1 - u) ** 0.8 * (1 + 0.25 * gn((math.cos(t) * 2, math.sin(t) * 2, ev + u * 2), 1.0, 2))
        return (Vector((cx + math.cos(t) * rad, cy + math.sin(t) * rad, z + 0.05)), u, 0.0, (ev / 10) % 1.0, aa * (1.0 - 0.35 * u))
    sis.ekle(yuzey(obek, 3, 12, kapali_v=True))
sis.kur("sis")


def halka(u, v):
    t = v * math.tau
    r = 0.85 + 0.15 * u
    return (Vector((math.cos(t) * r, math.sin(t) * r, 0.03 + 0.03 * math.sin(u * math.pi))), u, 0.8, v, 1.0)
yuzey(halka, 2, 24, kapali_v=True).kur("halka")


def bulut(u, v):
    t = v * math.tau
    rad = (R + 1.5) * u * (1.0 + 0.08 * gn((math.cos(t) * 2, math.sin(t) * 2, 0), 1.0, 3) * u)
    p = Vector((math.cos(t) * rad, math.sin(t) * rad, 0))
    z = -1.2 * (1 - u ** 3) - 0.6 * max(0.0, gn(p * 0.25, 1.0, 4)) * (1 - u)
    return (p + Vector((0, 0, z)), u, 0.0, v, 1.0 - 0.6 * u)
yuzey(bulut, 8, 40, kapali_v=True).kur("bulut")

disa_aktar("suien_ryokuu", seviye=1)

if "--onizle" in sys.argv:
    bpy.data.objects["bulut"].location = (0, 0, 13)
    goster("suien_ryokuu", "sG", renkler={"sis": ["D9F5E4", "8FC9AE", "4F8573"], "bulut": ["7FA394", "3F6358", "1E3A33"]},
           acilar=[("capraz", (30, -30, 18), (0, 0, 5), 40.0), ("yan", (0, -40, 6), (0, 0, 6), 34.0)])
