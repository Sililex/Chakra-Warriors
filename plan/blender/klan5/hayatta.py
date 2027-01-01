# Yabanda öğrenilen üç teknik (2026-12-25): ot ilmeği (Kusa-wana), nefes gizleme (Kehai-dachi), ot sargısı (Yasō Chiryō). Kendi tasarımımız.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from klan_kit import *
basla(913)
R = random.uniform
# örgü ip: üç ot sapı birbirine dolanır (boyunca 1 m, +Y)
or_ = YA()
for f in range(3):
    a0 = f / 3 * math.tau
    or_.ekle(cubuk([Vector((.022 * math.cos(i * .62 + a0), i / 40, .022 * math.sin(i * .62 + a0))) for i in range(41)], lambda u: (.017, .012), m=5, foam=lambda u, a: .5 + .5 * math.sin(a), b=f / 3))
for k in range(16):   # örgüden taşan ot uçları
    y0 = R(.03, .95); a = R(0, math.tau); d = Vector((math.cos(a), R(.3, 1.2), math.sin(a))).normalized(); l = R(.05, .12)
    or_.ekle(cubuk([Vector((0, y0, 0)) + d * l * i / 4 + Vector((0, 0, -.25 * (l * i / 4) ** 2)) for i in range(5)], lambda u: (.007 * (1 - u) + .001, .002), m=3, foam=lambda u, a: u, b=k / 16))
or_.kur("sert_orgu")
# yerden kalkan ot tutamı: uzun yapraklar içe kıvrılıp ilmek olur
tt = YA()
for k in range(26):
    a = k * 2.4; r = .05 + .16 * math.sqrt(k / 26); h = R(.4, .75); kiv = R(.5, 1.1); g = R(.012, .02)
    d = Vector((math.cos(a), math.sin(a), 0)); yan = Vector((-d.y, d.x, 0))
    def ot(u, v, d=d, yan=yan, r=r, h=h, kiv=kiv, g=g, k=k):
        w = (v - .5) * 2; gen = g * (1 - u) ** .7 * (.7 + .3 * min(1, u * 6))
        return (d * (r + .32 * kiv * u * u) + yan * w * gen + Vector((0, 0, h * math.sin(min(1.0, u) * 1.9) / math.sin(1.57) * (1 - .18 * u * u) + abs(w) * gen * .5)), u, abs(w), k / 26, 1)
    tt.ekle(yuzey(ot, 9, 2))
tt.kur("sert_tutam")
# şifalı geniş yaprak: orta damar çukur, kenarı dişli, ucu kıvrık (+Y boy)
def yap(u, v):
    w = (v - .5) * 2; dis = 1 + .1 * abs(math.sin(u * 11 * math.pi)); g = .3 * math.sin(math.pi * u ** .75) ** .85 * dis
    return (Vector((w * g, u, .1 * abs(w) * g / .3 - .22 * u * u + .015 * math.sin(abs(w) * 7 - u * 26))), u, max(0, 1 - abs(w) * 9) + .6 * max(0, math.sin(abs(w) * 7 - u * 26) - .8) * 5, .5, 1)
yuzey(yap, 22, 12).kur("sert_yaprak")
# küçük beyaz yaban çiçeği (beş taç)
cc = YA()
for k in range(5):
    a = k / 5 * math.tau
    cc.ekle(yuzey(lambda u, v, a=a: ((lambda x, y: (Vector((x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a), .02 + .045 * math.sin(u * 2)))))(.018 + u * .085, (v - .5) * .085 * math.sin(math.pi * min(1, .15 + u * .8))), u, 1, k / 5, 1), 6, 4))
cc.ekle(yuzey(lambda u, v: (Vector((.018 * math.sin(u * 1.57) * math.cos(v * math.tau), .018 * math.sin(u * 1.57) * math.sin(v * math.tau), .02 + .016 * math.cos(u * 1.57))), 0, 0, 0, 1), 4, 8, kapali_v=True))
cc.kur("sert_cicek")
# yeşil öz buğusu: burularak yükselen ince tül
yuzey(lambda u, v: (Vector(((v - .5) * .5 * math.sin(math.pi * u) + .16 * math.sin(u * 5), .16 * math.cos(u * 4.2), u * 1.5)), u, .4, .5, math.sin(math.pi * u) ** .8 * math.sin(math.pi * v)), 22, 8).kur("oz")
# yere yatan ot halkası: nefes kesilince çevredeki otlar dışa eğilir
hl = YA()
for k in range(90):
    a = k * 2.39996; r = .45 + .75 * (k / 90); d = Vector((math.cos(a), math.sin(a), 0)); yan = Vector((-d.y, d.x, 0)); l = R(.18, .34); g = R(.01, .016)
    hl.ekle(yuzey(lambda u, v, d=d, yan=yan, r=r, l=l, g=g, k=k: (d * (r + l * u) + yan * ((v - .5) * 2 * g * (1 - u) + .08 * u * u) + Vector((0, 0, .13 * math.sin(u * 2.7) + .01)), u, abs(v - .5) * 2, k / 90, 1), 6, 2))
hl.kur("sert_halka")
disa_aktar("hayatta", seviye=1); onizle("hayatta")
