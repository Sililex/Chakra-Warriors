# Shabondama no Ninjutsu (Suiton rehberi kart 024, palet B; asit vurgusu #C5D77A): duruma göre içerik değiştiren ince film kabarcıkları.
# Parçalar (Blender +Y = uçuş yönü):
#   kabarcik: hafif yamuk zar küre (R = alttan üste; oyunda alt bölüm asitle ağırlaşır, ortası kesik ince film)
#   dogus   : üfleme ağzında uzayan zar — arkada incelen boyun, önde şişen kese (boyun tek noktadan kopar)
#   pat     : patlama: dışa açılan kesik zar halkası + kıvrık film parçaları
#   asit    : yüzeye yayılan küçük asit köpüğü (yassı, kabarcıklı tümsekler)
#   islak   : asit lekesi dokusu
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/suiton/v2")
from s21_30_yardim import *

ID = "shabondama_no_ninjutsu"
basla(24)


def kab_fn(u, v):
    a = v * math.tau
    th = u * math.pi
    r = 0.5 * math.sin(th)
    z = -0.5 * math.cos(th)
    k = 1.0 + 0.035 * noise.noise(Vector((math.cos(a) * 1.5, math.sin(a) * 1.5, z * 3)))
    z *= 0.96 if z > 0 else 1.04   # alt hafif sarkık
    return Vector((math.cos(a) * r * k, math.sin(a) * r * k, z * k)), u, 0.0, 0.5, 1.0


yuzey(kab_fn, 16, 24).kur("kabarcik")


def dog_fn(u, v):
    # u: 0 ağız (boyun kökü, -Y) .. 1 kesenin önü (+Y)
    a = v * math.tau
    y = -0.55 + 1.05 * u
    if u < 0.35:
        r = 0.04 + 0.03 * math.sin(u / 0.35 * math.pi * 0.5)   # ince boyun
    else:
        t = (u - 0.35) / 0.65
        r = 0.07 + 0.43 * math.sin(t * math.pi) ** 0.8 * (1.0 if t < 0.5 else 1.0)
        if t > 0.5:
            r = 0.5 * math.sin(t * math.pi) ** 0.6
    p = Vector((math.cos(a) * r, y, math.sin(a) * r))
    return p, 1.0 - u, 0.0, 0.5, 1.0 - 0.6 * (1 - u)


yuzey(dog_fn, 22, 20).kur("dogus")

# patlama: kesik zar halkası + kıvrık film parçaları (dışa açılır)
pt = Y()
for i in range(10):
    a0 = i / 10 * math.tau + random.uniform(-0.12, 0.12)
    gen = random.uniform(0.35, 0.55)
    egik = random.uniform(-0.5, 0.5)

    def parca(u, v, a0=a0, gen=gen, egik=egik):
        a = a0 + (v - 0.5) * gen
        r = 0.42 + 0.22 * u
        p = Vector((math.cos(a) * r, math.sin(a) * r, egik * 0.25 * u + 0.12 * math.sin(v * math.pi) * u))
        n = Vector((math.cos(a), math.sin(a), 0.3)).normalized()
        return p, n, u, (0.7 if u > 0.65 else 0.0), 0.5, 1.0 - 0.8 * u
    pt.ekle(kalin(parca, 3, 5, lambda u, v: 0.02 * (1 - u) + 0.006))
pt.kur("pat")


def asit_fn(u, v):
    a = v * math.tau
    R = 0.55 * (1.0 + 0.18 * noise.noise(Vector((math.cos(a) * 2, math.sin(a) * 2, 4.4))))
    r = R * u
    h = 0.05 * (1 - u ** 3)
    # kabarcık tümsekleri
    for (bx, by, br) in ((0.12, 0.1, 0.11), (-0.2, 0.05, 0.08), (0.05, -0.22, 0.09), (-0.05, 0.25, 0.06), (0.28, -0.12, 0.07)):
        dd = math.hypot(math.cos(a) * r - bx, math.sin(a) * r - by)
        if dd < br:
            h += math.sqrt(max(0.0, br * br - dd * dd)) * 0.8
    if u > 0.97:
        h = -0.01
    p = Vector((math.cos(a) * r, math.sin(a) * r, h))
    g = 0.7 if h > 0.07 else 0.0
    return p, u, g, 0.5, 1.0 - 0.7 * u


yuzey(asit_fn, 16, 40, kutup=False).kur("asit")

disa_aktar(ID, dokular={"islak": iz_dokusu(48, 7.3, renk=(0.27, 0.3, 0.12), lob=0.22)})

if onizle_mi():
    onizle(ID, "B", renkler={"asit": "A"}, yerlesim={"kabarcik": (-1.2, 0, 0.8), "dogus": (0.2, 0, 0.8), "pat": (1.5, 0, 0.8), "asit": (0.2, 0, 0)},
           acilar=dort((0.2, 0, 0.6), 4, 3.5))
