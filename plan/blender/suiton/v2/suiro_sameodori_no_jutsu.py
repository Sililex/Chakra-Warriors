# Suirō Sameodori no Jutsu (Suiton rehberi kart 028, palet W): içinde yüzülebilen dev su hapishanesi (R = 25 m, boy 18.75 m).
# Parçalar (Blender +Y = önü, +Z yukarı):
#   kubbe : dış yüzeyde iri enlem bantları (aralarında boşluk: içerideki rakip silüeti dışarıdan, dışarısı içeriden görünür);
#           A alttan üste (oyunda zemindeki çemberden kabarıp tepede birleşir; kapanırken tepe önce)
#   kiyi  : zemine oturan kalın kıyı sırtı (köpüklü dudak)
#   sutun : içeride seyrek hava sütunu (üst üste incelen kabarcık boncukları)
#   kopek : normal boy köpekbalığı (2.5 m; burun +Y, kesintisiz omurga, sırt / göğüs / kuyruk yüzgeci, ağız yarığı köpüklü)
#   cene  : alt çene (menteşe orijinde; oyunda ısırırken açılıp kapanır)
#   kabarcik: küçük tekil kabarcık (oyuncunun çevresinde yükselir)
#   islak : büyük ıslak iz dokusu
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/suiton/v2")
from s21_30_yardim import *

ID = "suiro_sameodori_no_jutsu"
basla(28)
R = 25.0
H = R * 0.75

# kubbe: 6 enlem bandı + tepe başlığı (her bant kendi dalgalı kenarlı halkası)
kb = Y()
BANT = [(0.0, 0.13), (0.19, 0.3), (0.36, 0.46), (0.52, 0.61), (0.67, 0.75), (0.8, 0.87), (0.92, 1.0)]
for bi, (e0, e1) in enumerate(BANT):
    def bant(u, v, e0=e0, e1=e1, bi=bi):
        a = v * math.tau
        dal = 0.018 * math.sin(a * (5 + bi) + bi * 1.3)
        e = e0 + (e1 - e0) * u + (dal if 0 < u < 1 else dal * 0.6)
        e = max(0.0, min(1.0, e))
        phi = e * math.pi / 2
        rr = R * math.cos(phi)
        z = H * math.sin(phi)
        if e1 >= 1.0 and u > 0.999:
            rr = 0.0
        p = Vector((math.cos(a) * rr, math.sin(a) * rr, z))
        kenar = min(u, 1 - u)
        g = 0.72 if kenar < 0.12 and math.sin(a * 13 + bi) > -0.2 else 0.0
        return p, Vector((math.cos(a) * math.cos(phi), math.sin(a) * math.cos(phi), math.sin(phi))), e, g, 0.5, 1.0 - 0.85 * e
    kb.ekle(kalin(bant, 3, 120, lambda u, v: 0.35, acik_v=False))
kb.kur("kubbe", sert=True)   # 120 dilim yeterince yuvarlak; alt bölünmez (üçgen bütçesi)


def kiyi_fn(u, v):
    a = v * math.tau
    r = R - 1.6 + 3.2 * u
    h = 1.0 * math.exp(-((u - 0.45) / 0.22) ** 2) * (1.0 + 0.2 * math.sin(a * 17))
    if u < 0.02 or u > 0.98:
        h = -0.05
    p = Vector((math.cos(a) * r, math.sin(a) * r, h))
    g = 0.72 if (0.5 < u < 0.75 and math.sin(a * 23) > -0.3) else 0.0
    return p, u, g, 0.5, 1.0 - 0.8 * abs(u - 0.45) * 2


yuzey(kiyi_fn, 6, 120, kutup=False).kur("kiyi")

# hava sütunu: üst üste incelen 6 boncuk (birleşik)
st = Y()
for i in range(6):
    rr = 0.32 * (1 - i * 0.11)
    z0 = i * 0.75 + 0.1 * math.sin(i * 2)
    x0 = 0.12 * math.sin(i * 1.7)

    def bonc(u, v, rr=rr, z0=z0, x0=x0):
        a = v * math.tau
        th = u * math.pi
        p = Vector((x0 + math.cos(a) * math.sin(th) * rr, math.sin(a) * math.sin(th) * rr, z0 - math.cos(th) * rr * 0.85))
        g = 0.7 if (u > 0.7 and math.cos(a) > 0.3) else 0.0
        return p, z0 / 4.0, g, 0.5, 1.0
    st.ekle(yuzey(bonc, 8, 12))
st.kur("sutun")

balik(2.5, 0.62, 0.72, ag=0.8, yuzgec=0.9, kuyruk=1.0, tohum=2.0).kur("kopek")


def cene_fn(u, v):
    # menteşe orijinde, öne (+Y) 0.5 m uzanan yassı alt çene
    a = v * math.tau
    y = 0.5 * u
    w = 0.22 * (1 - u ** 1.6) + 0.02
    p = Vector((math.cos(a) * w, y, -abs(math.sin(a)) * 0.08 * (1 - u) - 0.02 * math.sin(a)))
    g = 0.7 if math.sin(a) > 0.3 else 0.0      # üst kenar: diş sırası (köpük beyazı)
    return p, 0.0, g, 0.3, 1.0


yuzey(cene_fn, 8, 14).kur("cene")


def kab_fn(u, v):
    a = v * math.tau
    th = u * math.pi
    r = 0.12
    return Vector((math.cos(a) * math.sin(th) * r, math.sin(a) * math.sin(th) * r, -math.cos(th) * r)), u, (0.7 if u > 0.75 else 0.0), 0.5, 1.0


yuzey(kab_fn, 6, 10).kur("kabarcik")

disa_aktar(ID, dokular={"islak": iz_dokusu(96, 13.0, lob=0.08)})

if onizle_mi():
    onizle(ID, "W", yerlesim={"kopek": (40, -6, 3), "cene": (40, -5.28, 2.88), "sutun": (6, -5, 0), "kabarcik": (4, -6, 1)},
           acilar=[("on", (0, -75, 22), (0, 0, 8), 60), ("ust", (0, -0.1, 80), (0, 0, 0), 60),
                   ("kopek", (44, -8, 4.0), (40, -6, 3), 4.0), ("kopek_yan", (45, -6, 3.2), (40, -6, 3), 3.6), ("omuz", (12, -40, 20), (0, 0, 6), 50)])
