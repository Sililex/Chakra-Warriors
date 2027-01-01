# Kōsetsu klanı (Shimogakure): kar, kırağı, iğne buz. Kendi tasarımımız; gerçek kış olaylarından. Çıkış: godot/data/fx_kosetsu.bin
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from klan_kit import *
basla(511)
R = random.uniform
# 1 Shimogiri: yere yatan soğuk hava yastığı (alçak, kıvrım kıvrım) + havada asılı kırağı pulu
def yastik(u, v):
    a = v * math.tau; r = u * (1 + 0.16 * math.sin(a * 3 + 1) + 0.1 * math.sin(a * 5))
    h = 0.34 * (1 - u ** 2.2) * (0.75 + 0.5 * gn((math.cos(a) * r * 2, math.sin(a) * r * 2, 0), 1.0, 2))
    return (Vector((math.cos(a) * r, math.sin(a) * r, h)), u, 0.3 * u, 0.5, 1 - u)
yuzey(yastik, 8, 26, kapali_v=True).kur("sis")
# 2 Tsurara: burgulu saçak buzu kunai (halkasız; sapı üç boğumlu)
t = altigen(0.36, 0.045, 0.028, 0.55, m=6, oluk=0.22)
for k in range(3):
    t.ekle(altigen(0.055, 0.02, 0.026, 0.3, faz=k).donustur(don=(180, 0, 0), kay=(0, 0, -0.045 * k)))
t.donustur(don=(-90, 0, 0)); t.kur("sert_tsurara")
# 3 Yuki Bunshin: çöken kar yığını: tek engebeli öbek + etrafına saçılmış irili ufaklı kırıntı (kenarı eriyerek yere karışır)
kr = YA()
def obek(u, v):
    a = v * math.tau; d = Vector((math.cos(a), math.sin(a), 0)); r = u * .5 * (1 + .34 * gn(d * 1.7, 1.0, 2))
    z = .26 * (1 - u ** 1.7) * (1 + .5 * gn(Vector((d.x * u * 5, d.y * u * 5, 2)), 1.0, 2)) + .02
    return (Vector((d.x * r, d.y * r, z)), u, .8 - .5 * u, .1, 1 - .75 * max(0, (u - .7) / .3))
kr.ekle(yuzey(obek, 12, 26, kapali_v=True))
for k in range(40):
    a = k * 2.39996; r = .2 + .55 * (k / 40) ** .8; s = R(.018, .035) * (2.4 if k % 9 == 0 else 1) * (1.25 - .5 * k / 40)
    kr.ekle(yuzey(lambda u, v, k=k, s=s: ((lambda d: (d * s * (1 + .5 * gn(d * 1.6 + Vector((k * 3, 0, 0)), 1.0, 1)), u, .5 + .4 * d.z, k / 40, 1))(Vector((math.sin(u * math.pi) * math.cos(v * math.tau), math.sin(u * math.pi) * math.sin(v * math.tau), math.cos(u * math.pi) * .8)))), 4, 6, kapali_v=True).donustur(kay=(math.cos(a) * r, math.sin(a) * r, .02 + .24 * max(0, 1 - r * 1.8))))
kr.kur("sert_topak")
# 4 Itetsuchi: kırık buz levhaları (aralı) + kıyısında eğrelti kırağı
lv = YA()   # düzensiz kırık levhalar: rastgele noktaların bölgeleri, aralarında çatlak payı
nk = [Vector((math.cos(k * 2.39996 + R(-.5, .5)) * 0.97 * math.sqrt((k + .4) / 34), math.sin(k * 2.39996 + R(-.5, .5)) * 0.97 * math.sqrt((k + .4) / 34), 0)) for k in range(34)]
for p in nk:
    ken = [Vector((math.cos(q / 22 * math.tau), math.sin(q / 22 * math.tau), 0)) * (0.96 + 0.09 * math.sin(q * 2.7)) for q in range(22)]
    for o in nk:
        if o is p: continue
        m = (o + p) / 2; d = o - p; yeni = []
        for a, b in zip(ken, ken[1:] + ken[:1]):
            sa, sb = (a - m).dot(d), (b - m).dot(d)
            if sa <= 0: yeni.append(a)
            if sa * sb < 0: yeni.append(a + (b - a) * (sa / (sa - sb)))
        ken = yeni
        if len(ken) < 3: break
    if len(ken) >= 3:
        ort = sum(ken, Vector()) / len(ken); eg = R(-0.03, 0.03)
        lv.ekle(plaka([ort + (q - ort) * R(0.93, 0.975) + Vector((0, 0, (q - ort).x * eg)) for q in ken], 0.02 + R(0, 0.014), 0.004, b=R(0, 1)))
lv.kur("sert_levha")
def egrelti(boy, dal, kal=0.034):
    y = cubuk([Vector((0.05 * math.sin(i * 0.9), boy * i / 8, 0.012)) for i in range(9)], lambda u: (kal * (1 - u) + 0.004, 0.008), m=4, foam=lambda u, a: 0.7)
    for k in range(1, dal):
        u = k / dal; l = boy * 0.42 * math.sin(math.pi * (0.25 + 0.75 * u)) 
        for s in (-1, 1):
            p = Vector((0, boy * u, 0.012)); d = Vector((s * 0.78, 0.62, 0))
            y.ekle(cubuk([p + d * l * q / 4 + Vector((0, l * 0.12 * (q / 4) ** 2, 0)) for q in range(5)], lambda w: (kal * 0.55 * (1 - w) + 0.003, 0.006), m=3, foam=lambda w, a: 0.8, alfa=lambda w: 1 - 0.5 * w))
    return y
egrelti(1.0, 9).kur("egrelti")
# 5 Shimogoromo: omuz / kol / göğüs için üst üste binen kırağı pulları (kemiklere takılır) + kopan parça
pul = YA()
for i in range(4):
    for k in range(3 - (i % 2)):
        x = (k - (2 - (i % 2)) / 2) * 0.085
        ken = [(-0.05, 0, 0), (-0.045, -0.07, 0), (0, -0.115 - R(0, 0.03), 0), (0.045, -0.07, 0), (0.05, 0, 0), (0, 0.02, 0)]
        pul.ekle(plaka([(p[0], p[1], 0) for p in ken], 0.012, 0.012, b=R(0, 1)).donustur(don=(-16, x * 260, 0), kay=(x, 0.13 - i * 0.075, 0.012 * (3 - i) - abs(x) * 0.35)))
pul.kur("sert_pul")
plaka([(-0.09, -0.02, 0), (-0.02, -0.08, 0), (0.08, -0.05, 0), (0.06, 0.05, 0), (-0.04, 0.07, 0)], 0.02, 0.01).kur("sert_parca")
# 6 Shimobashira: toprağı kaldıran iğne buz demeti: yoğun ince iğneler, tepesinde kalkan toprak kapağı
ig = YA(); kp = YA()
for k in range(34):
    a = k * 2.39996; r = 0.62 * math.sqrt(k / 34); h = (1.75 - r * 1.3) * R(0.75, 1.1)
    ig.ekle(altigen(h, R(0.05, 0.085), R(0.035, 0.055), 0.12, (math.cos(a) * r * 0.32, math.sin(a) * r * 0.32), faz=R(0, 1), a=R(0.6, 1)).donustur(kay=(math.cos(a) * r, math.sin(a) * r, 0)))
    if k % 3 == 1:   # iğnelerin kaldırdığı kırık toprak kırıntısı (yassı şapka değil, köşeli topak)
        bb = R(.045, .1)
        ken = [(math.cos(q / 5 * math.tau) * bb * R(.6, 1.1), math.sin(q / 5 * math.tau) * bb * R(.6, 1.1), 0) for q in range(5)]
        kp.ekle(plaka(ken, bb * 1.1, bb * .5, kiyi=0.2).donustur(don=(R(-18, 18), R(-18, 18), 0), kay=(math.cos(a) * r * (1 + 0.32 * h / max(r, .3) * r), math.sin(a) * r * (1 + 0.32 * h), h - 0.02)))
ig.kur("sert_igne"); kp.kur("sert_kapak")
# 7 Rikka: bir kristal kolu (altı kez döndürülür) + göbek; dallar uca doğru altıgen tabaklarla biter
kol = altigen(1.0, 0.06, 0.03, 0.1, m=4).donustur(don=(-90, 0, 0), olc=(1, 1, 1), kay=(0, 0, 0.05))
for k in range(1, 6):
    y0 = 0.16 * k + 0.05; l = 0.34 * math.sin(math.pi * (0.12 + k / 6.6))
    for s in (-1, 1):
        kol.ekle(altigen(l, 0.035, 0.018, 0.2, m=4).donustur(don=(-90, 0, -s * 60), kay=(0, y0, 0.05)))
        if k in (2, 4):
            kol.ekle(plaka([(math.cos(q / 6 * math.tau) * 0.065, math.sin(q / 6 * math.tau) * 0.065, 0) for q in range(6)], 0.03, 0.012).donustur(kay=(s * l * 0.87, y0 + l * 0.5, 0.035)))
kol.kur("sert_kol")
gb = plaka([(math.cos(q / 6 * math.tau) * 0.17, math.sin(q / 6 * math.tau) * 0.17, 0) for q in range(6)], 0.09, 0.05)
gb.ekle(plaka([(math.cos(q / 6 * math.tau + 0.52) * 0.1, math.sin(q / 6 * math.tau + 0.52) * 0.1, 0) for q in range(6)], 0.06, 0.03).donustur(kay=(0, 0, 0.12))); gb.kur("sert_gobek")
# 8 Yukiwatari: kayan ayağın iki yanına açılan kar yarığı (pulluk izi)
def yarik(u, v):
    x = (v - 0.5) * 2; g = 0.2 + 0.5 * u; h = 0.42 * math.exp(-((abs(x) - 0.62) / 0.24) ** 2) * (1 - u) ** 0.6 * (0.8 + 0.5 * gn((u * 7, x * 3, 0), 1.0, 1))
    return (Vector((x * g, 0.25 - 2.2 * u, h)), u, 0.8 if abs(abs(x) - 0.62) < 0.2 else 0.2, 0.5, 1 - 0.9 * u)
yuzey(yarik, 14, 16).kur("yarik")
# 9 Fubuki: dönen kar kuşağı (yırtık kenarlı, içe eğik, çeyrekten uzun yay)
def kusak(u, v):
    a = u * 4.3; r = 1 - 0.18 * v + 0.05 * math.sin(u * 17); h = v * 0.42 + 0.35 * u
    y = 0.05 * gn((u * 9, v * 3, 2), 1.0, 1)
    return (Vector((math.cos(a) * (r + y), math.sin(a) * (r + y), h + 0.05 * math.sin(u * 23) * v)), v, 0.75 if v > 0.75 else 0.25, u, min(1, 6 * u, 5 * (1 - u)) * (1 - 0.6 * v))
yuzey(kusak, 40, 6).kur("kusak")
# 10 Setsujin: sıkışmış kar bıçağı: önü keskin yay, arkası tozlanan kalın sırt
def bicak(u, v):
    a = (u - 0.5) * 2.1; kl = math.cos((u - 0.5) * math.pi) ** 0.7; s = v * 2 - 1
    ic = 0.72 + 0.16 * abs(s) - 0.05 * gn((u * 12, v * 3, 0), 1.0, 1); r = 1 - (1 - ic) * (1 - abs(s)) * kl if False else 1 - (abs(s) ** 1.4) * 0.3 * kl
    return (Vector((math.sin(a) * r, math.cos(a) * r - 0.75, 0.07 * kl * math.sin(s * math.pi))), abs(s), 0.8 if abs(s) < 0.25 else 0.1, u, 1 - 0.75 * abs(s))
yuzey(bicak, 26, 8, kapali_v=True).kur("bicak")
disa_aktar("kosetsu", seviye=1)
onizle("kosetsu")
