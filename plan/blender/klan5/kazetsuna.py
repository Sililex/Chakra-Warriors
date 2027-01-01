# Kazetsuna klanı (Tanigakure): çelik tel, tuzak ve vadi rüzgârı. Kendi tasarımımız: üç kancalı tel başı, örgü tel, düğümlü kâğıt şeritler,
# rüzgâr = ince uzun hat demeti (koni / kubbe yok). Çıkış: godot/data/fx_kazetsuna.bin
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from klan_kit import *
basla(955)
R = random.uniform
# kanca: uçta sivri gövde, arkada geriye kıvrılan üç diş, dipte halka
kn = cubuk([Vector((0, 0.44 - 0.44 * i / 6, 0)) for i in range(7)], lambda u: (0.004 + 0.05 * math.sin(math.pi * min(1, u * 1.15)) ** .8, 0.004 + 0.03 * math.sin(math.pi * min(1, u * 1.15)) ** .8), m=4, foam=lambda u, a: 1 - u)
for k in range(3):
    a = k / 3 * math.tau; d = Vector((math.cos(a), 0, math.sin(a)))
    kn.ekle(cubuk([d * 0.02 + Vector((0, 0.1, 0)), d * 0.1 + Vector((0, 0.03, 0)), d * 0.16 + Vector((0, 0.09, 0)), d * 0.17 + Vector((0, 0.19, 0))], lambda u: (0.018 * (1 - u) + 0.003, 0.011 * (1 - u) + 0.003), m=4, foam=lambda u, a: u))
hl = [Vector((0.045 * math.cos(i / 12 * math.tau), -0.045 + 0.045 * math.sin(i / 12 * math.tau), 0)) for i in range(13)]
kn.ekle(cubuk(hl, lambda u: (0.01, 0.01), m=5)); kn.kur("sert_kanca")
# tel: birim boy (0..1 ileri), iki büklüm; kalınlık oyunda verilir
tl = YA()
for f in (0, math.pi):
    tl.ekle(yuzey(lambda u, v, f=f: (Vector((0.55 * math.cos(u * 54 + f) + 0.6 * math.cos(v * math.tau), u, 0.55 * math.sin(u * 54 + f) + 0.6 * math.sin(v * math.tau))), u, 0.5 + 0.5 * math.sin(v * math.tau), 0.5, 1), 60, 5, kapali_v=True))   # kesit hep boya dik: uçlardan taşmaz
tl.kur("sert_tel")
# şerit: tele düğümlenmiş, ucu kıvrık kâğıt (üstündeki işaret kendi çizimimiz: iç içe iki yay + nokta, G kanalında)
def ser(u, v):
    x = (v - .5) * 0.17; z = -0.4 * u; y = 0.05 * math.sin(u * 2.6) + 0.03 * u * (v - .5)
    px, pz = (v - .5) * 2, (u - .5) * 2.3
    r = math.hypot(px, pz); im = (abs(r - .72) < .11 and pz < .35) or (abs(r - .38) < .1 and pz > -.2) or r < .13
    return (Vector((x, y, z)), u, 1.0 if im else 0.0, 0.5, 1)
sr = yuzey(ser, 26, 20); sr.ekle(cubuk([Vector((-.05, 0, .03)), Vector((0, .02, 0)), Vector((.05, 0, .03))], lambda u: (0.014, 0.014), m=5, foam=lambda u, a: 1)); sr.kur("serit")
# kazık: telin çakıldığı ahşap/demir kama
kz = altigen(0.42, 0.045, 0.02, 0.5, m=6)
kz.ekle(cubuk([Vector((0.05 * math.cos(i / 10 * math.tau), 0.05 * math.sin(i / 10 * math.tau), 0.3)) for i in range(11)], lambda u: (0.013, 0.013), m=5, foam=lambda u, a: 1)); kz.kur("sert_kazik")
# rüzgâr demeti: yay boyunca akan, boyları farklı otuz ince hat (dışbükey yay, kalınlığı uçlarda sıfır)
rz = YA()
for k in range(30):
    r = 1 + R(-.2, .16); z = R(-.1, .1) + 0.1 * math.sin(k); a0 = R(-1.15, -.2); l = R(.5, 1.35); kal = R(.006, .02)
    rz.ekle(cubuk([Vector((math.sin(a0 + l * i / 14) * r, math.cos(a0 + l * i / 14) * r, z + .05 * math.sin(i * .5 + k))) for i in range(15)], lambda u: (kal * math.sin(math.pi * u) ** .6 + .001, 0.4 * kal * math.sin(math.pi * u) ** .6 + .001), m=4, foam=lambda u, a: u, b=k / 30))
rz.kur("ruzgar_yay")
# kesen kenar: demetin ön yüzündeki tek ince hilal
def hil(u, v):
    a = (v - .5) * 2.3; en = 0.17 * math.cos((v - .5) * math.pi) ** .8; r = 1.08 - en * (1 - u)
    return (Vector((math.sin(a) * r, math.cos(a) * r, 0.03 * math.sin(v * 9) * u)), 1 - u, u, v, u ** .6 * math.cos((v - .5) * math.pi) ** .5)
yuzey(hil, 6, 40).kur("hilal")
# ok rüzgârı: düz giden bıçak: birbirine sarılı beş ince hat, önde sivri
ok = YA()
for k in range(9):   # önde tek noktada birleşen, arkaya doğru açılıp kaybolan hatlar
    f = k * 2.4; ac = .035 + .02 * (k % 4); boy = R(1.1, 1.95) if k else 2.0; kal = R(.009, .02) if k else .034
    ok.ekle(cubuk([Vector((ac * (i / 14) ** .7 * math.cos(f + i * .05) * (k > 0), 0.95 - boy * i / 14, ac * (i / 14) ** .7 * math.sin(f + i * .05) * (k > 0))) for i in range(15)], lambda u: (kal * math.sin(math.pi * min(1, u * .9 + .04)) ** .6 + .001, .5 * kal), m=5, foam=lambda u, a: 1 - u, b=k / 9, alfa=lambda u: 1 - .75 * u))
ok.kur("ruzgar_ok")
# kafes: yerden yükselirken dönen on iki eğik hat, üç katta halkalanan ince hatlar (duvar yüzeyi yok)
kf = YA()
for k in range(26):
    a0 = k / 26 * math.tau + R(-.1, .1); z0 = R(0, 1.3); l = R(.9, 1.9); r = 1 + R(-.09, .07); kal = R(.009, .024)
    kf.ekle(cubuk([Vector((math.cos(a0 + l * i / 13) * r, math.sin(a0 + l * i / 13) * r, z0 + 1.25 * i / 13)) for i in range(14)], lambda u: (kal * math.sin(math.pi * u) ** .6 + .001, .35 * kal), m=4, foam=lambda u, a: u, b=k / 26))
kf.kur("ruzgar_kafes")
# yaprak ve toz: rüzgârla dönen on yaprak
yp = YA()
for k in range(12):
    a = k * 2.4; r = R(.4, 1.05); o = Vector((math.cos(a) * r, math.sin(a) * r, R(.1, 1.7))); e1, e2 = R(-1, 1), R(-1, 1)
    yp.ekle(yuzey(lambda u, v: (o + Vector(((v - .5) * .1 * math.sin(math.pi * min(1, u * .92 + .06)), (u - .5) * .2, .03 * math.cos((v - .5) * 5) + e1 * .1 * (u - .5) + e2 * .1 * (v - .5))), u, .3, k / 12, 1), 5, 4))
yp.kur("sert_yaprak")
# duman: tuzaktan fışkıran, yelpaze gibi kıvrımlı kalın duman dili (lob yığını değil)
dm = YA()
for k in range(7):
    a = k / 7 * math.tau + R(-.2, .2); e = R(.35, 1.1); d = Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))); l = R(.75, 1.1)
    dm.ekle(cubuk([d * l * i / 9 + Vector((0, 0, .16 * math.sin(i / 9 * 3))) + Vector((-d.y, d.x, 0)) * .14 * math.sin(i * .8 + k) for i in range(10)], lambda u: (.08 + .3 * math.sin(math.pi * min(1, u * .62 + .05)) , .07 + .27 * math.sin(math.pi * min(1, u * .62 + .05))), m=10, foam=lambda u, q: .5 + .5 * math.sin(u * 16 + q * 2), b=k / 7, alfa=lambda u: 1 - .4 * u))
dm.kur("duman_dil")
disa_aktar("kazetsuna", seviye=1); onizle("kazetsuna")
