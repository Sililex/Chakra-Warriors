# Hibiki klanı (Otogakure): sesle dövüş. Kendi tasarımımız: akortlu bronz bileklik, diyapazon, gerilmiş tel, titreşen levhadaki kum deseni.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from klan_kit import *
basla(622)
R = random.uniform
# bileklik: iki bronz halka arasında farklı boyda dokuz ses dili (kalimba gibi) — her teknikte kolda görünür
bz = YA()
for z in (0.0, 0.17):
    bz.ekle(yuzey(lambda u, v, z=z: (Vector((math.cos(u * math.tau) * (0.064 + 0.009 * math.cos(v * math.tau)), math.sin(u * math.tau) * (0.064 + 0.009 * math.cos(v * math.tau)), z + 0.014 * math.sin(v * math.tau))), 0.1, 0.2, 0.2, 1), 20, 6, kapali_v=True, kapali_u=True))
for k in range(9):
    a = k / 9 * math.tau; l = 0.11 + 0.055 * (0.5 + 0.5 * math.cos(a * 2 + 0.6))
    d = plaka([(-0.014, 0, 0), (0.014, 0, 0), (0.017, l * 0.8, 0), (0, l, 0), (-0.017, l * 0.8, 0)], 0.006, 0.002, b=k / 9, kiyi=0.9).donustur(don=(90, 0, 0)).donustur(don=(0, 0, math.degrees(a) + 90), kay=(math.cos(a) * 0.08, math.sin(a) * 0.08, 0.01))
    bz.ekle(d)
bz.kur("sert_bilezik")
# 1 mercek: yumruğun önünde üst üste sıkışan üç ince, dalgalı hava merceği
mr = YA()
for k in range(3):
    s = 0.34 + 0.16 * k
    mr.ekle(yuzey(lambda u, v, k=k, s=s: (Vector((math.cos(v * math.tau) * u * s, 0.16 * k + 0.12 * (1 - u * u) + 0.02 * math.sin(v * math.tau * 8) * u, math.sin(v * math.tau) * u * s)), u, 0.9 if u > 0.85 else 0.1, k / 3, u ** 1.5), 6, 32, kapali_v=True))
mr.kur("mercek")
# 2/8 desen: titreşen levhada kumun toplandığı çizgiler (düğüm eğrileri) — kabartma sırt
def desen(ad, n, m, N=54, kal=0.06, daire=True):
    y = YA(); f = lambda x, z: math.cos(n * math.pi * x) * math.cos(m * math.pi * z) + math.cos(m * math.pi * x) * math.cos(n * math.pi * z)
    ix = {}
    gen = lambda x, z: .15 * max(.02, min(1, (1 - math.hypot(x, z)) * 3.2)) * (.75 + .5 * gn(Vector((x * 4, z * 4, 0)), 1.0, 1))   # kıyıya doğru incelip biter
    def nk(i, j):
        if (i, j) not in ix:
            x = i / N * 2 - 1; z = j / N * 2 - 1; r = math.hypot(x, z)
            h = max(0, 1 - abs(f(x, z)) / gen(x, z))
            ix[(i, j)] = y.n((x, z, h * kal), min(1, r), h, (math.atan2(z, x) / math.tau) % 1, h * (1 if not daire else max(0, min(1, (1 - r) * 8))), (x * .5 + .5, z * .5 + .5))
        return ix[(i, j)]
    for i in range(N):
        for j in range(N):
            hs = [max(0, 1 - abs(f(a / N * 2 - 1, b / N * 2 - 1)) / gen(a / N * 2 - 1, b / N * 2 - 1)) for a, b in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))]
            if max(hs) > 0 and (not daire or math.hypot((i + .5) / N * 2 - 1, (j + .5) / N * 2 - 1) < 1):
                y.F.append((nk(i, j), nk(i + 1, j), nk(i + 1, j + 1), nk(i, j + 1)))
    y.kur(ad)
desen("sert_desen_a", 2, 5, 84, 0.045); desen("sert_desen_b", 4, 7, 120, 0.035)
# 3 yankı: atılışta geride kalan, incelen nota kuyruğu (beş paralel tel, uçta düğüm)
yk = YA()
for k in range(5):
    pts = [Vector(((k - 2) * 0.11 * (1 + i / 9), -i * 0.24, 0.5 + 0.17 * k + 0.05 * math.sin(i * 1.5 + k))) for i in range(10)]
    yk.ekle(cubuk(pts, lambda u: (0.02 * (1 - u) + 0.004, 0.02 * (1 - u) + 0.004), m=5, foam=lambda u, a: 1 - u, alfa=lambda u: 1 - u, b=k / 5))
yk.kur("yanki")
# 4 çatal: rakibin boynunu iki yandan kıstıran diyapazon biçimli ses
ct = YA(); yol = [Vector((-0.2, 0.62, 0)), Vector((-0.2, 0.3, 0)), Vector((-0.19, 0.12, 0)), Vector((-0.12, 0.02, 0)), Vector((0, -0.02, 0)), Vector((0.12, 0.02, 0)), Vector((0.19, 0.12, 0)), Vector((0.2, 0.3, 0)), Vector((0.2, 0.62, 0))]
ct.ekle(cubuk(yol, lambda u: (0.034, 0.05), m=8, foam=lambda u, a: abs(u - .5) * 2)); ct.ekle(cubuk([Vector((0, -0.03, 0)), Vector((0, -0.2, 0)), Vector((0, -0.36, 0))], lambda u: (0.028 + 0.02 * (u > 0.9), 0.028 + 0.02 * (u > 0.9)), m=8)); ct.kur("catal")
# 5 dalga: ileri yürüyen oluklu yay levhası (saz teli gibi titreşen kat kat sırt)
def dalga(u, v):
    a = (v - 0.5) * 1.9; r = 1.0 + 0.055 * math.sin(u * math.pi * 6)
    return (Vector((math.sin(a) * r, math.cos(a) * r - 0.7, (u - 0.5) * 1.15 * math.cos((v - 0.5) * 2.4))), abs(u - .5) * 2, 0.5 + 0.5 * math.sin(u * math.pi * 6), v, max(0, 1 - (abs(v - 0.5) * 2) ** 2.5) * (1 - 0.5 * abs(u - .5) * 2))
yuzey(dalga, 24, 20).kur("dalga")
# 6 kabarma: yerden sıçrayan oluklu halka (iç içe değil: tek halka, on iki yüksek tepeli)
def kab(u, v):
    a = v * math.tau; t = 0.5 + 0.5 * math.cos(a * 12); r = 0.72 + 0.28 * u
    return (Vector((math.cos(a) * r, math.sin(a) * r, math.sin(u * math.pi) * (0.1 + 0.26 * t ** 2))), u, t * math.sin(u * math.pi), v, math.sin(u * math.pi))
yuzey(kab, 7, 96, kapali_v=True).kur("kabarma")
# 7 orak: tekmenin süpürdüğü, dişli sırtlı geniş bant
def orak(u, v):
    a = -1.5 + 3.0 * u; g = math.sin(u * math.pi) ** 0.8; r = 1.15 - v * 0.42 * g
    return (Vector((math.sin(a) * r, math.cos(a) * r, 0.05 * math.sin(u * 60) * (1 - v) + 0.25 * v * g)), v, 1 - v, u, g * (1 - v) ** 0.8)
yuzey(orak, 60, 6).kur("orak")
# 9 teller: çevreyi saran arp perdesi: yirmi dört gergin tel, iki kemer
tl = YA()
for k in range(24):
    a = k / 24 * math.tau; e = 0.22 * (1 if k % 2 else -1)
    tl.ekle(cubuk([Vector((math.cos(a + e * i / 6) * (1 - 0.1 * (i / 6) ** 2), math.sin(a + e * i / 6) * (1 - 0.1 * (i / 6) ** 2), 2.1 * i / 6)) for i in range(7)], lambda u: (0.011, 0.011), m=4, foam=lambda u, a: math.sin(u * math.pi), b=k / 24))
for z, r in ((0.03, 1.0), (2.1, 0.9)):
    tl.ekle(yuzey(lambda u, v, z=z, r=r: (Vector((math.cos(u * math.tau) * (r + 0.02 * math.cos(v * math.tau)), math.sin(u * math.tau) * (r + 0.02 * math.cos(v * math.tau)), z + 0.02 * math.sin(v * math.tau))), 0.0, 0.3, u, 1), 40, 5, kapali_v=True, kapali_u=True))
tl.kur("tel")
# taşlar: titreşimle zıplayan çakıllar
for k in range(3):
    altigen(0.16, 0.07, 0.055, 0.35, (R(-.3, .3), R(-.3, .3)), m=5 + k).kur("sert_cakil%d" % k)
disa_aktar("hibiki", seviye=1); onizle("hibiki")
