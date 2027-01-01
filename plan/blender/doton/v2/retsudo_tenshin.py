# Retsudo Tenshin v2 (Doton rehberi kart 065): yerden göğe fışkıran ÇAMUR iğneleri (taş diken değil).
# Kök kalın ve ıslak-koyu, uç çok ince; ucun altında damla boğumu (havada boncuklara ayrılacak yer). Arkada yükselen ana çamur kütlesi.
# Parçalar: igne0..3 (3.2 m, oyunda eğik dikilir), kok (iğne dibindeki çamur yakası), yuva (hazırlıkta koyu damla yuvası),
#           boncuk0..1 (uçtan kopan ağır boncuk), leke (yere düşen boncuğun izi), kutle (arkadan kalkan ana kütle, 6.4 m)
# Köşe rengi: R yüzeye yakınlık (0 gömülü kök → 1 uç), B evre, A çözülme (0 önce: uç önce çözülür)
# blender -b --python retsudo_tenshin.py -- --onizle
import sys, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2")
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/doton/v2")
from v2_kit import *
from d65_yardim import *
from mathutils import Vector, noise

ID = "retsudo_tenshin"
basla(65)


def igne(ad, boy, egri, ev):
    n = 15
    yol = []
    for i in range(n):
        u = i / (n - 1)
        # hafif S kıvrımı: kök dik, orta öne, uç geri (fışkıran sıvı)
        x = egri * (math.sin(u * 2.4) * 0.6 - u * u * 0.25)
        y = egri * 0.35 * math.sin(u * 3.1 + ev * 4)
        yol.append(Vector((x, y, -0.35 + u * (boy + 0.35))))

    def r(u):
        tab = 0.3 * (1 - u) ** 1.45 + 0.016
        tab *= 1.0 + 0.55 * max(0.0, 1 - u / 0.12) ** 2          # dipte yayılan yaka
        tab *= 1.0 + 1.1 * math.exp(-((u - 0.74) / 0.04) ** 2) + 0.7 * math.exp(-((u - 0.86) / 0.03) ** 2)   # damla boğumu (boncuk olacak)
        return (tab, tab)
    y = tup(yol, r, m=7, bas=0.92, ton=0.5, evre=ev, kapa_bas=False)
    A = [max(0.0, min(1.0, 1.0 - y.R[i] * 1.05 + 0.05)) for i in range(len(y.V))]
    y.R = [min(1.0, 0.05 + rr * 1.1) for rr in y.R]
    return nesne(ad, y.V, y.F, y.R, y.G, y.B, y.UV, A=A)


for k, (boy, eg) in enumerate([(3.2, 0.32), (3.2, -0.24), (3.2, 0.42), (3.2, 0.16)]):
    igne("igne%d" % k, boy, eg, k * 0.23 + 0.1)


def halka_tepe(ad, R0, H, lob, n=24, m=6, ic=0.0, gom=-0.15, evre=0.0, rr=None):
    """yassı halka tepe (çamur yakası / yuva): r = ic..R0, yükseklik dışa düşen loblu profil"""
    y = Yap()
    hal = []
    for i in range(m + 1):
        t = i / m
        rad = ic + (R0 - ic) * t
        hk = []
        for j in range(n):
            a = j / n * math.tau
            lo = 1.0 + 0.22 * math.sin(a * lob + evre * 5) + 0.1 * noise.noise(Vector((math.cos(a) * 2, math.sin(a) * 2, evre * 7)))
            rq = rad * lo
            h = H * math.sin(min(1.0, t * 1.15) * math.pi) ** 0.8 if ic > 0 else H * (1 - t * t) ** 1.3
            if t == 1.0:
                h = gom
            p = Vector((math.cos(a) * rq, math.sin(a) * rq, h))
            rv = (0.12 + 0.88 * (1 - t)) if rr is None else rr(t)
            hk.append(y.nokta(p, rv, evre, 0.5, (t, j / n)))
        hal.append(hk)
    for i in range(m):
        for j in range(n):
            y.F.append((hal[i][j], hal[i][(j + 1) % n], hal[i + 1][(j + 1) % n], hal[i + 1][j]))
    if ic == 0.0:
        pass
    return y


# iğne dibindeki çamur yakası: dışa kalkık kalın dudak, ortası iğneye sarılır
y = halka_tepe("kok", 0.6, 0.2, 5, n=18, m=5, ic=0.12, gom=-0.12, evre=0.4, rr=lambda t: 0.25 + 0.5 * math.sin(t * math.pi))
nesne("kok", y.V, y.F, y.R, y.G, y.B, y.UV, A=[0.6 + 0.4 * (1 - uv[0]) for uv in y.UV])

# koyu damla yuvası: ince, ortası çukur, kenarı kabarık (R düşük → koyu ıslak)
y = halka_tepe("yuva", 0.42, 0.07, 6, n=18, m=4, ic=0.0, gom=-0.04, evre=0.9, rr=lambda t: 0.08 + 0.25 * t)
for i, v in enumerate(y.V):
    t = y.UV[i][0]
    v.z = 0.06 * math.sin(t * math.pi) ** 2 - 0.02 * (1 - t) - (0.04 if t == 1.0 else 0)
nesne("yuva", y.V, y.F, y.R, y.G, y.B, y.UV, A=[0.3 + 0.7 * (1 - uv[0]) for uv in y.UV])


# boncuk: ağır damla (alt yuvarlak, üst sivri kuyruk)
def boncuk(ad, ev):
    yol = [Vector((0, 0, -0.1 + i * 0.03)) for i in range(9)]
    def r(u):
        b = math.sin(min(1.0, u / 0.55) * math.pi * 0.5) if u < 0.55 else 1.0 - (u - 0.55) / 0.45 * 0.85
        rr = 0.1 * (math.sin(u / 0.6 * math.pi) if u < 0.6 else (1 - (u - 0.6) / 0.4) * 0.95 + 0.05) + 0.01
        return (rr, rr)
    y = tup(yol, r, m=8, bas=1.0, evre=ev, kapa_bas=True)
    y.R = [0.35 + 0.65 * rr for rr in y.R]
    return nesne(ad, y.V, y.F, y.R, y.G, y.B, y.UV, A=[1.0] * len(y.V))


boncuk("boncuk0", 0.2)
boncuk("boncuk1", 0.7)

# leke: yere düşen boncuğun yassı izi
y = halka_tepe("leke", 0.22, 0.035, 5, n=14, m=3, ic=0.0, gom=0.0, evre=1.3, rr=lambda t: 0.3 + 0.5 * (1 - t))
nesne("leke", y.V, y.F, y.R, y.G, y.B, y.UV, A=[0.2 + 0.8 * (1 - uv[0]) for uv in y.UV])

# ana kütle: alanın arkasında kalkan loblu çamur sırtı (genişlik X 6.4, derinlik Y 2.2), üst kenarında iğne kökleri
y = Yap()
NX, NY = 26, 9
idx = {}
for i in range(NX + 1):
    for j in range(NY + 1):
        u = i / NX; w = j / NY
        x = (u - 0.5) * 6.4
        yy = (w - 0.5) * 2.2
        ex = max(0.0, 1 - (2 * u - 1) ** 2)
        ey = max(0.0, 1 - (2 * w - 1) ** 2)
        lob = 1.0 + 0.28 * math.sin(u * 17.0 + 0.6) * math.sin(w * 3.0 + 0.4) + 0.12 * noise.noise(Vector((x * 0.9, yy * 0.9, 2.2)))
        # tepe çizgisi öne (alana) doğru dil gibi taşar
        h = 1.35 * (ex ** 0.55) * (ey ** 0.7) * lob
        if i in (0, NX) or j in (0, NY):
            h = -0.4
        p = Vector((x, yy - 0.25 * ex * (1 - w), h))
        rv = 0.08 + 0.92 * min(1.0, max(0.0, h / 1.2))
        idx[i, j] = y.nokta(p, rv, (u * 3) % 1.0, 0.5, (u, w))
for i in range(NX):
    for j in range(NY):
        y.F.append((idx[i, j], idx[i + 1, j], idx[i + 1, j + 1], idx[i, j + 1]))
nesne("kutle", y.V, y.F, y.R, y.G, y.B, y.UV, A=[0.15 + 0.85 * (1 - r) for r in y.R])

disa_aktar(ID)

if "--onizle" in sys.argv:
    yer = {"igne0": (-1.2, 0, 0), "igne1": (0.2, 0.6, 0), "igne2": (1.3, -0.4, 0), "igne3": (2.3, 0.5, 0), "kok": (-1.2, 0, 0),
           "yuva": (-2.6, -1.2, 0.01), "boncuk0": (3.4, -0.8, 1.2), "boncuk1": (3.7, -0.8, 0.7), "leke": (3.5, -1.6, 0.01), "kutle": (0.6, 3.0, 0)}
    for ad, p in yer.items():
        bpy.data.objects[ad].location = p
    hep = [o.name for o in bpy.context.scene.objects if o.type == 'MESH']
    onizle_d(ID, "dM", camurlar=hep, acilar=[("on", (0.6, -14, 1.8), (0.6, 0, 1.4), 9.5), ("yan", (14, 0.5, 1.8), (0, 0.5, 1.4), 9.5),
                                              ("omuz", (-5, -10, 5), (0.5, 1, 1.0), 10.0), ("ust", (0.6, 0.6, 16), (0.6, 0.6, 0), 9.5)])
