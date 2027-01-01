# Ukojizai no Jutsu (Suiton rehberi kart 022, palet K): algılayan yağmur içinden ayrılan hedefli damlalar.
# Parçalar (Blender +Z = Godot +Y; yağmur parçacıkları hız yönüne hizalanır):
#   damla  : yağmur çizgisi — ince, uzun, altı dolgun üstü iplik gibi incelen opak damla (parçacık meshi)
#   halka  : zemine düşen damlanın açtığı ince tarama halkası (kesik, köpüklü dış sırt)
#   arayici: hedefin üstünde yoğunlaşan üç yağmur çizgisinin birleştiği iğne damla (başı aşağıda, iki yan iz yukarıda birleşir)
#   dagil  : darbede yıldız gibi açılan yassı su dilleri + ortada iç içe iki küçük halka
#   islak  : ıslak zemin izi dokusu
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/suiton/v2")
from s21_30_yardim import *

ID = "ukojizai_no_jutsu"
basla(22)


def damla_fn(u, v):
    # u: 0 dolgun baş .. 1 iplik kuyruk; baş +Z'de: oyunda parçacığın +Y'si hız yönüne (aşağı) hizalanınca baş en altta kalır
    a = -v * math.tau   # ters sarım: aynalanan eksende yüz yönü dışa kalsın
    z = (1.0 - u) * 0.9
    r = 0.028 * (math.sin(min(1.0, u / 0.12) * math.pi / 2) ** 0.6) * (1.0 - 0.85 * max(0.0, (u - 0.12) / 0.88) ** 0.7)
    return Vector((math.cos(a) * r, math.sin(a) * r, z)), u, (0.7 if u < 0.1 else 0.0), 0.5, 1.0 - 0.6 * u


yuzey(damla_fn, 10, 6).kur("sert_damla")   # parçacık meshi: alt bölünmez (260 tane)


def halka_fn(u, v):
    # u: içten dışa, v çevre; ince dalga sırtı dışta
    a = v * math.tau
    r = 0.25 + 0.27 * u
    h = 0.035 * math.exp(-((u - 0.78) / 0.16) ** 2) + 0.012 * math.exp(-((u - 0.3) / 0.1) ** 2)
    h *= 1.0 + 0.3 * math.sin(a * 5)
    p = Vector((math.cos(a) * r, math.sin(a) * r, h))
    g = 0.7 if 0.7 < u < 0.88 and math.sin(a * 9) > -0.4 else 0.0
    # iç kenar ve dış kenar önce çözülür (kesik halka)
    al = 1.0 - abs(u - 0.75) * 1.6 + 0.2 * math.sin(a * 4)
    return p, u, g, 0.5, max(0.0, al)


yuzey(halka_fn, 6, 36, kutup=False).kur("halka")

# arayıcı: ana iğne damla (aşağı bakan dolgun baş) + iki yan yağmur çizgisi yukarıda birleşir
ar = Y()


def igne_fn(u, v):
    # u: 0 baş (alt) .. 1 kuyruk (üst)
    a = v * math.tau
    z = -0.25 + u * 2.4
    r = 0.11 * math.sin(min(1.0, u / 0.14) * math.pi / 2) ** 0.55 * (1 - 0.9 * max(0.0, (u - 0.14) / 0.86) ** 0.55)
    p = Vector((math.cos(a) * r, math.sin(a) * r, z))
    return p, u, (0.72 if (u < 0.12 and math.cos(a) > -0.2) else 0.0), 0.6, 1.0 - 0.7 * u


ar.ekle(yuzey(igne_fn, 16, 10))
for s_ in (1, -1):
    yol_ = [Vector((s_ * (0.05 + 0.35 * t * t), 0.04 * s_ * t, 0.35 + 2.0 * t)) for t in [0, 0.2, 0.4, 0.6, 0.8, 1.0]]
    yan = tup(yol_, lambda u: (0.035 * (1 - u) + 0.008, 0.035 * (1 - u) + 0.008), m=6, bas=1.0, ton=0.5)
    y2 = Y()
    y2.V, y2.F, y2.R, y2.G, y2.B, y2.UV = yan.V, yan.F, [0.3 + 0.7 * r_ for r_ in yan.R], [0.0] * len(yan.V), yan.B, yan.UV
    y2.A = [0.6 - 0.5 * r_ for r_ in yan.R]
    ar.ekle(y2)
ar.kur("arayici")

# dağıl: yıldız gibi açılan yassı su dilleri (yere paralel değil: hafif yukarı kalkık taç)
dg = Y()
for i in range(7):
    a0 = i / 7 * math.tau + random.uniform(-0.2, 0.2)
    bo = random.uniform(0.55, 0.85)

    def dil(u, v, a0=a0, bo=bo):
        o = Vector((math.cos(a0), math.sin(a0), 0))
        yan = Vector((-math.sin(a0), math.cos(a0), 0))
        p = o * (0.08 + bo * u) + Vector((0, 0, 0.32 * math.sin(u * 2.4) * bo))
        p += yan * (v - 0.5) * 0.22 * (1 - u) ** 0.8
        n = Vector((0, 0, 1))
        return p, n, u, (0.72 if u > 0.6 else 0.0), 0.5, 1.0 - 0.8 * u
    dg.ekle(kalin(dil, 6, 3, lambda u, v: 0.05 * (1 - u) + 0.012))


def merkez(u, v):
    a = v * math.tau
    r = 0.16 * u
    h = 0.12 * (1 - u * u) + 0.04 * math.sin(u * 12)
    return Vector((math.cos(a) * r, math.sin(a) * r, h)), u, (0.7 if math.sin(u * 12) > 0.6 else 0.0), 0.5, 1.0 - 0.4 * u


dg.ekle(yuzey(merkez, 5, 16, kutup=False))
dg.kur("dagil")

disa_aktar(ID, dokular={"islak": iz_dokusu(64, 3.7, renk=(0.12, 0.17, 0.2), lob=0.1)})

if onizle_mi():
    onizle(ID, "K", yerlesim={"sert_damla": (-1.2, 0, 0.3), "halka": (-0.3, 0, 0), "arayici": (0.8, 0, 0.3), "dagil": (2.2, 0, 0)},
           acilar=dort((0.5, 0, 0.8), 6, 4.5))
