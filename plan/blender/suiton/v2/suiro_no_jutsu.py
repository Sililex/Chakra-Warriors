# Suirō no Jutsu (Suiton rehberi kart 029, palet W): elin içeride kaldığı yakın mesafe su hapishanesi.
# Küre merkezi orijinde (oyunda hedefin 1.3*s m yukarısında), yarıçap 1.25. Blender +Y = yapana bakan yüz (el girişi).
#   kure_alt : alt yarı yoğun su çanağı (bele kadar), el girişinde küçük çukur
#   kure_ust : üst yarıda üç sarmal su bandı (aralar açık: yüz hizası berrak, hedef görünür); bantlar üstte birleşir
#   cik      : hedefin ayağından yükselip sırtında birleşen iki sarmal su ipi
#   kol      : yapanın avucundan küreye uzanan su kolu (+Y boyunca 1 m; oyunda boyu uzatılır)
#   nefes    : ağızdan kaçan kabarcık öbeği
#   cok      : bağ bozulunca iki yana dökülen gövde (iki kalın lob + ortada akış)
#   islak    : ıslak iz dokusu
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/suiton/v2")
from s21_30_yardim import *

ID = "suiro_no_jutsu"
basla(29)
RK = 1.25
EL = Vector((0, 1, 0.05)).normalized()   # el girişi yönü


def cukur(p):
    """el girişinde küçük çukur: +Y yönünde içe göçük"""
    d = p.normalized()
    k = max(0.0, d.dot(EL) - 0.9) / 0.1
    return p * (1.0 - 0.18 * k * k)


def alt_fn(u, v):
    # u: 0 alt kutup .. 1 bel (ekvatorun biraz üstü, dalgalı kenar)
    a = v * math.tau
    th = u * math.pi * 0.56
    p = Vector((math.cos(a) * math.sin(th), math.sin(a) * math.sin(th), -math.cos(th))) * RK
    if u > 0.9:
        p.z += 0.06 * math.sin(a * 5) * (u - 0.9) / 0.1
    p = cukur(p)
    n = p.normalized()
    g = 0.72 if (u > 0.9 and math.sin(a * 9) > -0.3) else 0.0
    return p, n, u * 0.5, g, 0.5, 1.0 - 0.5 * u


kalin(alt_fn, 14, 40, lambda u, v: 0.06, acik_v=False).kur("kure_alt")

ust = Y()
for k in range(3):
    a0 = k / 3 * math.tau

    def bant(u, v, a0=a0):
        # u: belden tepeye sarmal, v: bant eni
        th = math.pi * (0.5 + 0.47 * u)
        a = a0 + u * math.tau * 0.55 + (v - 0.5) * 0.55 * (1.0 - 0.6 * u)
        p = Vector((math.cos(a) * math.sin(th), math.sin(a) * math.sin(th), -math.cos(th))) * RK * 1.01
        p = cukur(p)
        g = 0.72 if abs(v - 0.5) > 0.38 else 0.0
        return p, p.normalized(), 0.5 + 0.5 * u, g, 0.5, 1.0 - 0.8 * u
    ust.ekle(kalin(bant, 18, 4, lambda u, v: 0.05))
ust.kur("kure_ust")

ck = Y()
for s_ in (1, -1):
    yol_ = []
    for i in range(16):
        t = i / 15
        a = (math.pi / 2 if s_ > 0 else -math.pi / 2) + s_ * t * math.tau * 0.9
        r = 1.0 - 0.45 * t
        yol_.append(Vector((math.cos(a) * r, math.sin(a) * r - 0.35 * t, -1.25 + 2.3 * t)))   # sırtta (-Y) birleşir
    tl = tup(yol_, lambda u: (0.09 * (1 - 0.5 * u), 0.07 * (1 - 0.5 * u)), m=8)
    t2 = Y()
    t2.V, t2.F, t2.R, t2.G, t2.B, t2.UV = tl.V, tl.F, tl.R, [0.7 if r_ > 0.85 else 0.0 for r_ in tl.R], tl.B, tl.UV
    t2.A = [1.0 - 0.9 * r_ for r_ in tl.R]
    ck.ekle(t2)
ck.kur("cik")


def kol_fn(u, v):
    a = v * math.tau + u * 3.0
    y = u * 1.0
    r = 0.075 + 0.02 * math.sin(u * 9) + (0.04 * (u - 0.85) / 0.15 if u > 0.85 else 0) + (0.03 * (1 - u / 0.1) if u < 0.1 else 0)
    p = Vector((math.cos(a) * r, y, math.sin(a) * r))
    g = 0.7 if math.sin(a * 2 + u * 14) > 0.85 else 0.0
    return p, u, g, 0.5, 1.0 - 0.5 * u


yuzey(kol_fn, 24, 10).kur("kol")

nf = Y()
for i, (x, z, r) in enumerate(((0.0, 0.0, 0.09), (0.07, 0.17, 0.065), (-0.04, 0.32, 0.05), (0.03, 0.44, 0.035))):
    def bonc(u, v, x=x, z=z, r=r):
        a = v * math.tau
        th = u * math.pi
        p = Vector((x + math.cos(a) * math.sin(th) * r, math.sin(a) * math.sin(th) * r, z - math.cos(th) * r))
        return p, z, (0.7 if u > 0.7 else 0.0), 0.5, 1.0 - z
    nf.ekle(yuzey(bonc, 6, 10))
nf.kur("nefes")


def cok_fn(u, v):
    a = v * math.tau
    lob = abs(math.cos(a)) ** 1.5
    R = 0.9 + 1.3 * lob
    r = R * u
    h = 0.12 + 0.35 * lob * math.exp(-((u - 0.7) / 0.25) ** 2)
    if u > 0.97:
        h = -0.02
    return Vector((math.cos(a) * r, math.sin(a) * r * 0.7, h)), u, (0.72 if (0.6 < u < 0.85 and lob > 0.4) else 0.0), 0.5, 1.0 - 0.8 * u


yuzey(cok_fn, 12, 48, kutup=False).kur("cok")

disa_aktar(ID, dokular={"islak": iz_dokusu(64, 15.0)})

if onizle_mi():
    onizle(ID, "W", yerlesim={"kure_alt": (0, 0, 1.3), "kure_ust": (0, 0, 1.3), "cik": (-3.2, 0, 1.3), "kol": (0, 1.3, 1.3),
                              "nefes": (0.0, 0.3, 1.9), "cok": (3.5, 0, 0)},
           acilar=dort((0, 0, 1.3), 7, 6.0))
