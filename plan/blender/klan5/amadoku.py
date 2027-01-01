# Amadoku klanı (Amegakure): yağmura karışan zehir. Kendi tasarımımız: koyu mor özlü, kenarı ekşi yeşil parlayan ağır sıvı ve duman;
# klanın hayvanı fenerli semender (yelpaze solungaç, geniş yassı kuyruk, sırtında ışıyan benekler). Çıkış: godot/data/fx_amadoku.bin
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from klan_kit import *
basla(733)
R = random.uniform
# duman: ağır, karnabahar gibi loblu küme (üstü kabarık, altı yassı)
dm = YA()
for k in range(9):
    a = k * 2.4; rr = 0.55 * math.sqrt(k / 9); s = R(0.32, 0.5) * (1 - 0.35 * rr)
    dm.ekle(yuzey(lambda u, v, k=k, s=s: ((lambda d: (d * s * (1 + 0.22 * gn(d * 2.3 + Vector((k * 5, 0, 0)), 1.0, 2)), u, 0.35 + 0.5 * max(0, d.z), k / 9, 0.55 + 0.45 * abs(math.sin(v * 9 + k))))(Vector((math.sin(u * math.pi) * math.cos(v * math.tau), math.sin(u * math.pi) * math.sin(v * math.tau), math.cos(u * math.pi) * 0.85)))), 7, 11, kapali_v=True).donustur(kay=(math.cos(a) * rr, math.sin(a) * rr, 0.3 + 0.28 * (k % 3) * (1 - rr))))
dm.kur("duman")
# iğne: içi boş, kıvrık diş gibi zehir iğnesi; dipte küçük kese
ig = cubuk([Vector((0, 0.34 * i / 7, 0.03 * math.sin(i / 7 * 1.6))) for i in range(8)], lambda u: (0.016 * (1 - u) + 0.002, 0.016 * (1 - u) + 0.002), m=6, foam=lambda u, a: u)
ig.ekle(yuzey(lambda u, v: (Vector((math.sin(u * math.pi) * math.cos(v * math.tau) * 0.036, -0.03 - 0.055 * math.cos(u * math.pi), math.sin(u * math.pi) * math.sin(v * math.tau) * 0.036)), 0, 0.9, 0.5, 1), 6, 8, kapali_v=True)); ig.kur("sert_igne")
# damla: yağan zehir (uzun kuyruklu)
yuzey(lambda u, v: (Vector((math.cos(v * math.tau) * 0.03 * math.sin(math.pi * u ** 0.45), math.sin(v * math.tau) * 0.03 * math.sin(math.pi * u ** 0.45), 0.42 * u)), u, 1 - u, 0.5, 1 - 0.6 * u), 9, 6, kapali_v=True).kur("damla")
# göl: yerde yayılan, kabarcıklı zehir birikintisi
def gol(u, v):
    a = v * math.tau; r = u * (1 + 0.17 * math.sin(a * 3 + 2) + 0.09 * math.sin(a * 7))
    return (Vector((math.cos(a) * r, math.sin(a) * r, 0.045 * (1 - u ** 4) + 0.02 * gn((math.cos(a) * r * 4, math.sin(a) * r * 4, 0), 1, 1))), u, 1.0 if u > 0.86 else 0.15, v, 1)
yuzey(gol, 9, 36, kapali_v=True).kur("gol")
# damar: bedende / yerde dallanan zehir damarları
dr = YA()
def dal(p, a, l, r, d):
    pts = [p]
    for i in range(5):
        a += R(-.35, .35); pts.append(pts[-1] + Vector((math.cos(a), math.sin(a), 0)) * l / 5)
    ub = min(1, pts[-1].length)
    dr.ekle(cubuk(pts, lambda u: (r * (1 - 0.5 * u), r * 0.6), m=4, foam=lambda u, q: 0.5, alfa=lambda u: 1 - 0.3 * u))
    if d: [dal(pts[-1], a + s * R(.4, .8), l * 0.66, r * 0.55, d - 1) for s in (-1, 1)]
for k in range(6): dal(Vector((0, 0, 0.02)), k / 6 * math.tau + R(-.2, .2), 0.42, 0.028, 2)
for i, v in enumerate(dr.V): dr.R[i] = min(1, v.length / 1.05)
dr.kur("damar")
# taç: patlayan zehrin dilimli tacı (dışa kıvrılan on bir dil, uçları damlalı)
tc = YA()
for k in range(11):
    a = k / 11 * math.tau; b = R(0.8, 1.15); d = Vector((math.cos(a), math.sin(a), 0))
    pts = [d * (0.12 + 0.75 * b * (i / 8) ** 1.3) + Vector((0, 0, 0.95 * b * math.sin(i / 8 * 2.5))) for i in range(9)]
    tc.ekle(cubuk(pts, lambda u: (0.13 * (1 - u) ** 0.7 + 0.018 + 0.05 * (u > 0.93), 0.06 * (1 - u) + 0.018 + 0.05 * (u > 0.93)), m=7, foam=lambda u, q: u, alfa=lambda u: 1 - 0.5 * u, b=k / 11))
tc.kur("tac")
# tuzak: yağmurluk düğmesi gibi küçük lake kapsül + üç bacak (kâğıt etiket değil)
tz = altigen(0.1, 0.09, 0.075, 0.4, m=8)
for k in range(3):
    a = k / 3 * math.tau; d = Vector((math.cos(a), math.sin(a), 0)); tz.ekle(cubuk([d * 0.06 + Vector((0, 0, 0.05)), d * 0.15 + Vector((0, 0, 0.06)), d * 0.19 + Vector((0, 0, -0.03))], lambda u: (0.012, 0.012), m=4))
tz.kur("sert_tuzak")
# --- fenerli semender: tek gövde (R = baştan kuyruğa), alt çene ayrı, solungaç yelpazeleri ayrı
def profil(t):   # t 0 burun .. 1 kuyruk ucu -> (yarı en, yarı boy)
    ns = [(0, .03, .03), (.04, .3, .15), (.12, .5, .24), (.2, .42, .27), (.3, .46, .36), (.45, .5, .4), (.58, .32, .3), (.7, .17, .3), (.85, .1, .38), (.96, .05, .22), (1, .01, .02)]
    for (a, x0, y0), (b, x1, y1) in zip(ns, ns[1:]):
        if t <= b: q = (t - a) / (b - a); q = q * q * (3 - 2 * q); return x0 + (x1 - x0) * q, y0 + (y1 - y0) * q
    return .01, .01
def govde(u, v):
    a = v * math.tau; en, by = profil(u); c, s = math.cos(a), math.sin(a)
    alt = 0.62 if s < 0 else 1.0
    kab = 1 + 0.03 * math.sin(u * 70) * (0.2 < u < 0.6)
    ben = 0.9 if (s > 0.35 and abs(c) > 0.35 and math.sin(u * 60) > 0.72 and 0.14 < u < 0.85) else 0.1
    return (Vector((c * en * kab, 0.9 - 4.6 * u, 0.42 + s * by * alt * kab + (0.13 * math.sin(math.pi * min(1, u / 0.62)) if u < .62 else 0))), u, ben, 0.5 + 0.5 * s, 1)
gv = yuzey(govde, 64, 22, kapali_v=True)
for sx in (-1, 1):
    gv.ekle(yuzey(lambda u, v, sx=sx: (Vector((sx * 0.33 + math.sin(u * math.pi) * math.cos(v * math.tau) * 0.075, 0.5 + math.sin(u * math.pi) * math.sin(v * math.tau) * 0.09, 0.62 + 0.07 * math.cos(u * math.pi))), 0.09, 1.0, 0.95, 1), 7, 10, kapali_v=True))
    for by, bz in ((-0.45, 0), (-1.65, 1)):
        yol = [Vector((sx * 0.4, by, 0.45)), Vector((sx * 0.72, by + 0.1, 0.42)), Vector((sx * 0.9, by + 0.05 - 0.1 * bz, 0.2)), Vector((sx * 0.95, by + 0.2, 0.04))]
        gv.ekle(cubuk(yol, lambda u: (0.11 * (1 - 0.45 * u), 0.1 * (1 - 0.45 * u)), m=8, b=0.6)); [setattr(gv, "_", 0)]
        for p in (-.5, 0, .5):
            gv.ekle(cubuk([Vector((sx * 0.95, by + 0.2, 0.05)), Vector((sx * (0.95 + 0.17 * math.cos(p)), by + 0.27 + 0.16 * math.sin(p), 0.04)), Vector((sx * (0.95 + 0.28 * math.cos(p)), by + 0.27 + 0.27 * math.sin(p), 0.03))], lambda u: (0.03, 0.022), m=5, foam=lambda u, a: u))
for i, v in enumerate(gv.V): gv.R[i] = max(0, min(1, (0.9 - v.y) / 4.6))
gv.kur("imori_govde")
yuzey(lambda u, v: (Vector(((v - .5) * 2 * 0.4 * math.sin(math.pi * min(1, .18 + u * .8)) ** .7, 0.86 - 0.72 * u, 0.33 - 0.12 * math.sin(math.pi * v) * math.sin(math.pi * min(1, .2 + u * .8)))), 0.05, 0.1, 0.1, 1), 10, 12).kur("imori_cene")
sl = YA()
for sx in (-1, 1):
    for k in range(4):
        a = math.radians(20 + k * 32); d = Vector((sx * math.cos(a) * 0.9, -0.35, math.sin(a)))
        pts = [Vector((sx * 0.42, 0.02, 0.5)) + d * 0.62 * i / 7 + Vector((0, -0.12 * (i / 7) ** 2, 0)) for i in range(8)]
        sl.ekle(cubuk(pts, lambda u: (0.05 * (1 - u) + 0.012, 0.05 * (1 - u) + 0.012), m=6, foam=lambda u, a: .25, b=k / 4))
        yan = Vector((0, 1, .25)).normalized()   # tüy yaprak: kökte dar, ortada geniş, kenarı parmak parmak dilimli tek yüzey
        def tuy(u, v, pts=pts, k=k, yan=yan):
            q = min(6.999, u * 7); i = int(q); o = pts[i].lerp(pts[i + 1], q - i)
            gen = .2 * math.sin(math.pi * min(1, .1 + u * .9)) ** .8 * (.62 + .38 * abs(math.sin(u * 7.5 * math.pi)))
            w = (v - .5) * 2
            return o + yan * w * gen + d * abs(w) * gen * .55 + Vector((0, -.05 * abs(w), 0)), .08 + .14 * u, abs(w) * .9, .3 + k / 16, 1
        sl.ekle(yuzey(tuy, 44, 6))
sl.kur("imori_solungac")
disa_aktar("amadoku", seviye=1); onizle("amadoku")
