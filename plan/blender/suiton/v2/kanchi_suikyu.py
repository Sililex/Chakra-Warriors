# Kanchi Suikyū (Suiton rehberi kart 023, palet B): uzak görüş sağlayan sakin su merceği.
# Parçalar (Blender +Y = yapanın önü, +Z yukarı):
#   kure   : avuç üstünde duran mercek küre (alt kutup hafif basık; oyunda kameraya bakan ortası kesilir, kenar + alt akış görünür)
#   ekvator: önce beliren ince ekvator halkası (kalın kenarlı, kesik köpüklü)
#   akis   : alt çevrede tek yavaş akış şeridi (alt yarıyı saran yarım tur sarmal)
#   topla  : yerden avuca sarmal üç su ipliği (kökten uca, A kökten: akış yukarı çekilir)
#   dalga  : yerde dışa yayılan ince algı dalgası (tek sırt)
#   isaret : algılanan rakibin ayağında iç içe iki ince halka
#   islak  : küçük ıslaklık dokusu
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/suiton/v2")
from s21_30_yardim import *

ID = "kanchi_suikyu"
basla(23)
R0 = 0.24


def kure_fn(u, v):
    # u: 0 alt kutup .. 1 üst kutup
    a = v * math.tau
    th = u * math.pi
    r = R0 * math.sin(th)
    z = -R0 * math.cos(th)
    if z < -R0 * 0.75:
        z = -R0 * 0.75 + (z + R0 * 0.75) * 0.5   # alt basık (ağırlık)
    p = Vector((math.cos(a) * r, math.sin(a) * r, z))
    return p, u, 0.0, 0.5, 1.0 - 0.3 * abs(u - 0.5)


yuzey(kure_fn, 18, 28).kur("kure")


def ekv_fn(u, v):
    a = u * math.tau
    b = v * math.tau
    rr = 0.026 * (1.0 + 0.2 * math.sin(a * 3))
    c = Vector((math.cos(a), math.sin(a), 0)) * (R0 * 1.06)
    n = Vector((math.cos(a), math.sin(a), 0))
    p = c + n * math.cos(b) * rr + Vector((0, 0, math.sin(b) * rr * 0.6))
    g = 0.72 if (math.cos(b) > 0.3 and math.sin(a * 5) > 0.2) else 0.0
    return p, 0.5, g, 0.5, 0.4 + 0.6 * abs(math.sin(a * 1.5))


yuzey(ekv_fn, 40, 8, kutup=False).kur("ekvator")


# alt akış şeridi: alt yarıküreyi yarım tur saran yassı şerit (kürenin biraz dışında)
def akis_fn(u, v):
    # u boyunca 0.75 tur, v şerit eni
    a = u * math.tau * 0.75
    th = math.pi * (0.18 + 0.2 * v + 0.06 * math.sin(u * 6))
    r = R0 * 1.03
    p = Vector((math.cos(a) * math.sin(th) * r, math.sin(a) * math.sin(th) * r, -math.cos(th) * r))
    n = p.normalized()
    g = 0.7 if (v > 0.8 and u > 0.6) else 0.0
    return p, n, u, g, 0.5, 1.0 - 0.7 * u


kalin(akis_fn, 24, 3, lambda u, v: 0.012 * (1 - 0.6 * u) + 0.004).kur("akis")

# yerden avuca üç sarmal iplik (yapanın önünde; tepesi avuç hizası 1.4 m)
tp = Y()
for k in range(3):
    a0 = k / 3 * math.tau
    yol_ = []
    for i in range(14):
        t = i / 13
        a = a0 + t * math.tau * 0.9
        rr = 0.85 * (1 - t) ** 1.3 + 0.03
        yol_.append(Vector((math.cos(a) * rr, 0.45 + math.sin(a) * rr, 1.45 * t ** 0.9)))
    d = tup(yol_, lambda u: (0.05 * (1 - 0.6 * u), 0.04 * (1 - 0.6 * u)), m=6, bas=1.0, ton=0.5)
    y2 = Y()
    y2.V, y2.F, y2.R, y2.G, y2.B, y2.UV = d.V, d.F, d.R, [0.7 if r_ < 0.06 else 0.0 for r_ in d.R], d.B, d.UV
    y2.A = [0.1 + 0.9 * r_ for r_ in d.R]   # kökten çözülür: su yukarı çekilir
    tp.ekle(y2)
tp.kur("topla")


def dalga_fn(u, v):
    a = v * math.tau
    r = 0.72 + 0.28 * u
    h = 0.06 * math.exp(-((u - 0.62) / 0.2) ** 2)
    p = Vector((math.cos(a) * r, math.sin(a) * r, h))
    g = 0.68 if (0.55 < u < 0.7 and math.sin(a * 11) > 0.1) else 0.0
    return p, u, g, 0.5, 1.0 - abs(u - 0.62) * 1.5


yuzey(dalga_fn, 6, 64, kutup=False).kur("dalga")


isr = Y()
for r0, gen in ((0.34, 0.05), (0.62, 0.035)):
    def isaret_fn(u, v, r0=r0, gen=gen):
        a = v * math.tau
        r = r0 + gen * (u - 0.5) * 2
        h = 0.03 * math.sin(u * math.pi)
        g = 0.7 if abs(u - 0.5) < 0.2 else 0.0
        return Vector((math.cos(a) * r, math.sin(a) * r, h)), u, g, 0.5, 0.6 + 0.4 * math.sin(a * 3) ** 2
    isr.ekle(yuzey(isaret_fn, 3, 40, kutup=False))
isr.kur("isaret")

disa_aktar(ID, dokular={"islak": iz_dokusu(48, 5.1, renk=(0.12, 0.17, 0.21), lob=0.2)})

if onizle_mi():
    onizle(ID, "B", yerlesim={"kure": (0, 0.45, 1.65), "ekvator": (0, 0.45, 1.65), "akis": (0, 0.45, 1.65), "dalga": (2.2, 0, 0),
                              "isaret": (-2.0, 0, 0)},
           acilar=dort((0, 0.3, 0.9), 5, 4.0))
