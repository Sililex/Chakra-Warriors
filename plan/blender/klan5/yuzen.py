# Yūzen klanı (Yugakure): kaplıca suyu, buhar ve mineral. Kendi tasarımımız: süt mavisi su, bakır kıyılı mineral taşı, burulan buhar.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from klan_kit import *
basla(844)
R = random.uniform
# buhar: yükselirken burulan ince tül (tek şerit, kıvrımlı) — sis yığını değil
def tul(u, v):
    a = u * 4.2 + (v - .5) * 1.5; r = 0.12 + 0.3 * u ** 1.3
    return (Vector((math.cos(a) * r + (v - .5) * 0.3 * math.cos(a), math.sin(a) * r + (v - .5) * 0.3 * math.sin(a), 1.9 * u)), u, 0.5, v, math.sin(math.pi * v) * min(1, 6 * u) * (1 - u) ** 0.8)
yuzey(tul, 26, 8).kur("tul")
# havuz: taraçalı mineral havuz kenarı (kat kat taş dudak) + su yüzü ayrı
hv = YA()
def dudak(u, v):
    a = v * math.tau; k = 1 + 0.07 * math.sin(a * 5) + 0.05 * math.sin(a * 9 + 1); r = (0.8 + 0.22 * u) * k
    h = [0.05, 0.13, 0.14, 0.1, 0.07, 0.065, 0.02, 0][min(7, int(u * 7.99))]
    return (Vector((math.cos(a) * r, math.sin(a) * r, h + 0.01 * gn((math.cos(a) * 6, math.sin(a) * 6, u * 3), 1, 1))), u, 0.8 if 0.1 < u < 0.4 else 0.25, v, 1)
hv = yuzey(dudak, 7, 54, kapali_v=True); hv.kur("tas_havuz")
def yuz(u, v):
    a = v * math.tau; r = u * 0.84 * (1 + 0.07 * math.sin(a * 5) * u + 0.05 * math.sin(a * 9 + 1) * u)
    return (Vector((math.cos(a) * r, math.sin(a) * r, 0.075)), u, 1.0 if u > 0.9 else 0.1, v, 1)
yuzey(yuz, 10, 48, kapali_v=True).kur("su_yuz")
# şahlanan sıcak su: öne eğilen üç dilli dalga
def sah(u, v):
    x = (v - .5) * 2; d = 0.75 + 0.25 * abs(math.sin((v * 3) * math.pi)); a = u * 2.5
    return (Vector((x * (0.9 + 0.25 * u), 0.75 * math.sin(a * 0.9) * d + 0.1 * u, (1 - math.cos(a)) * 0.62 * d * (1 - 0.35 * x * x))), u, 0.9 if u > 0.8 else 0.2 + 0.3 * (gn((u * 8, v * 9, 0), 1, 1) > .2), v, (1 - abs(x) ** 5) * (1 - 0.3 * u))
yuzey(sah, 18, 26).kur("dalga")
# kamçı: birbirine dolanan iki su halatı (boyunca bükülür; UV.x = boy)
km = YA()
for f in (0, math.pi):
    km.ekle(cubuk([Vector((0.07 * math.cos(i * 0.75 + f) * (1 - i / 40), i / 34, 0.07 * math.sin(i * 0.75 + f) * (1 - i / 40))) for i in range(35)], lambda u: (0.06 * (1 - 0.75 * u) + 0.008, 0.045 * (1 - 0.75 * u) + 0.008), m=7, foam=lambda u, a: 0.9 if u > .9 else 0.25 + 0.4 * (math.sin(a) > .7)))
km.kur("kamci")
# gayzer: yarıktan fışkıran burgulu sütun; tepesi şapka değil, kemer çizip damlaya dağılan ayrı ayrı su kolları
gz = YA()
def gay(u, v):
    a = v * math.tau; r = (0.27 + 0.055 * math.sin(a * 5 + u * 9) + 0.03 * math.sin(a * 3 - u * 14)) * (1 - 0.45 * u ** 3) * (1 + 0.35 * max(0, .12 - u) / .12)
    return (Vector((math.cos(a) * r, math.sin(a) * r, 2.35 * u + 0.12 * math.sin(a * 3) * u ** 4)), u, 0.95 if u > .88 else 0.22 + 0.5 * (math.sin(a * 5 + u * 9) > .6), v, 1 - 0.35 * u)
gz.ekle(yuzey(gay, 26, 22, kapali_v=True))
for k in range(13):
    a = k * 2.4 + R(-.2, .2); ac = R(.35, .95); yuk = R(.35, .95); d = Vector((math.cos(a), math.sin(a), 0)); kal = R(.05, .1)
    yol = [Vector((0, 0, 1.75)) + d * (.08 + ac * (i / 13) ** .85) + Vector((0, 0, yuk * math.sin(min(1, i / 13) * 2.35) + .35 * (i / 13) - .5 * (i / 13) ** 2.4)) for i in range(14)]
    gz.ekle(cubuk(yol, lambda u, kal=kal: ((kal * (1 - .8 * u) + .008) * (1 + .3 * math.sin(u * 22)), (kal * (1 - .8 * u) + .008)), m=6, foam=lambda u, aa: .35 + .6 * (u > .55), b=k / 13, alfa=lambda u: 1 - .6 * u))
gz.kur("gayzer")
# mineral taç: gayzerin çevresinde kabuk bağlayan taşlar
mt = YA()
for k in range(12):
    a = k / 12 * math.tau; mt.ekle(altigen(R(0.12, 0.3), R(0.09, 0.15), R(0.05, 0.1), 0.35, (math.cos(a) * 0.3, math.sin(a) * 0.3), m=5, faz=R(0, 1)).donustur(kay=(math.cos(a) * R(0.42, 0.55), math.sin(a) * R(0.42, 0.55), 0)))
mt.kur("sert_mineral")
# perde: çevrede yükselen buhar yaprakları (nilüfer gibi üst üste altı yaprak)
pr = YA()
for k in range(6):
    a0 = k / 6 * math.tau
    def yap(u, v, a0=a0):
        a = a0 + (v - .5) * 1.75; r = 1.05 - 0.5 * u ** 2.2 + 0.09 * (k % 2)
        return (Vector((math.cos(a) * r, math.sin(a) * r, 2.35 * u)), u, 0.8 if abs(v - .5) > .42 else 0.15, (k / 6 + v * .15) % 1, math.sin(math.pi * v) ** .7 * (1 - u ** 3) * min(1, 5 * u + .2))
    pr.ekle(yuzey(yap, 14, 10))
pr.kur("yaprak")
# jet: ince başlayıp helezon halkalarla genişleyen basınçlı su
def jt(u, v):
    a = v * math.tau; r = 0.06 + 0.3 * u ** 1.5 + 0.035 * math.sin(u * 60) * u
    return (Vector((math.cos(a + u * 3) * r, u, math.sin(a + u * 3) * r)), u, 0.9 if math.sin(u * 60) > .5 else 0.2, v, 1 - u ** 3)
yuzey(jt, 44, 14, kapali_v=True).kur("jet")
# damla kümesi: sıçrama
sc = YA()
for k in range(26):
    a = R(0, math.tau); e = R(.3, 1.35); d = Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))); l = R(.35, .9)
    for i in range(2, 7):   # çubuk değil: yol boyunca küçülen, uzamış tek tek damlalar
        q = l * (i + R(-.4, .4)) / 6; o = d * (0.1 + q) - Vector((0, 0, .35 * q * q)); b = R(.02, .05) * (1.25 - i / 8)
        sc.ekle(yuzey(lambda u, v: (o + d * b * 1.7 * math.cos(u * math.pi) + b * math.sin(u * math.pi) * (Vector((-d.y, d.x, 0)).normalized() * math.cos(v * math.tau) + d.cross(Vector((-d.y, d.x, 0)).normalized()) * math.sin(v * math.tau)), i / 6, .35 + .5 * (i > 4), k / 26, 1), 4, 5, kapali_v=True))
sc.kur("sert_sicra")
disa_aktar("yuzen", seviye=1); onizle("yuzen")
