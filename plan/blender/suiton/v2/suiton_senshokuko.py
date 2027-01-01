# Suiton: Senshokukō (Suiton rehberi kart 030, palet D): ufka uzanan üst üste yüzgeç sıraları (30 m genişlikte su duvarı + sürü).
# Parçalar (Blender +Y = ilerleme yönü, +Z yukarı; duvar merkezi orijinde):
#   v_iz      : hazırlıkta yüzeyde açılan paralel V izleri (üç iç içe köpük şeridi)
#   dalga     : 30 m genişlikte, 7 m boyunda kırılan su duvarı — arkası alçak sel eğimi, tepe öne kıvrılıp dudakla sarkar, ön yüz içbükey;
#               köpük yalnız dudakta ve ön tabanda; uçlara doğru alçalır
#   kopek     : ön sıradaki tam köpekbalığı (2.2 m, ağzı açık, dişler köpük beyazı)
#   yuzgec    : orta sıralar için sırt kamburu + sırt yüzgeci (gövdenin sudan çıkan kısmı)
#   kopuk_sira: uzaktaki ritmi farklı köpük sırası (8 m'lik topak dizisi)
#   sel       : duvar çökünce kalan geniş alçak sel örtüsü (önü parçalı köpük çizgisi)
#   islak     : büyük ıslak iz dokusu
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/suiton/v2")
from s21_30_yardim import *

ID = "suiton_senshokuko"
basla(30)
EN = 15.0   # yarım genişlik

# V izleri: üç iç içe V, her kol ince köpük şeridi (yerde)
vz = Y()
for k in range(3):
    for s_ in (1, -1):
        def kol(u, v, k=k, s_=s_):
            # u: V ucundan (önde) geriye, v: şerit eni
            uc = Vector((0, 3.0 - k * 2.2, 0))
            d = Vector((s_ * 0.6, -1.0, 0)).normalized()
            p = uc + d * (6.0 * u) + Vector((s_ * 0.8, 0.6, 0)).normalized() * (v - 0.5) * 0.35 * (1 - 0.5 * u)
            p.z = 0.06 + 0.04 * math.sin(u * 20 + k)
            return p, Vector((0, 0, 1)), u, (0.72 if abs(v - 0.5) < 0.3 else 0.0), 0.5, 1.0 - 0.8 * u
        vz.ekle(kalin(kol, 12, 2, lambda u, v: 0.05))
vz.kur("v_iz")

# kırılan duvar profili (y, z): arka taban → arka eğim → tepe → dudak ucu → dudak altı kıvrım → ön yüz → ön taban
PROF = [(-7.5, 0.0), (-5.0, 1.6), (-2.8, 4.0), (-1.0, 6.4), (0.4, 7.4), (1.8, 7.0), (2.6, 5.9), (2.1, 5.3), (1.2, 5.1),
        (0.7, 3.8), (0.8, 1.8), (1.3, 0.0)]
PP = [Vector((0, y, z)) for y, z in PROF]


def prof_nokta(u):
    n = len(PP) - 1
    x = u * n
    k = min(int(x), n - 1)
    t = x - k
    p0, p1, p2, p3 = PP[max(k - 1, 0)], PP[k], PP[k + 1], PP[min(k + 2, n)]
    return 0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3)


def dalga_fn(u, v):
    # u: profil boyunca (0 arka taban .. 1 ön taban), v: genişlik (-EN .. EN)
    x = (v * 2 - 1) * EN
    kenar = 1.0 - abs(v * 2 - 1) ** 3            # uçlara doğru alçalır
    p = prof_nokta(u)
    yy = p.y + 0.6 * math.sin(x * 0.35 + 1.0) * (p.z / 7.4)          # tepe dalgalı ilerler
    zz = p.z * (0.35 + 0.65 * kenar) * (1.0 + 0.06 * math.sin(x * 0.9))
    q = Vector((x, yy, zz))
    t = prof_nokta(min(1.0, u + 0.01)) - prof_nokta(max(0.0, u - 0.01))
    n = Vector((0, -t.z, t.y)).normalized()   # dışa bakan
    # köpük: dudak (u 0.45-0.62) kesik dişli, ön taban; arka eğim ve ön yüz temiz
    dis = math.sin(x * 2.3) + 0.6 * math.sin(x * 5.1 + 1.0)
    g = 0.0
    if 0.43 < u < 0.64 and dis > -0.6:
        g = 0.74
    elif u > 0.93:
        g = 0.7
    elif u < 0.06:
        g = 0.66
    return q, n, u, g, 0.5, (1.0 - 0.75 * max(0.0, (u - 0.3) / 0.4)) if u < 0.7 else 0.55


kalin(dalga_fn, 30, 48, lambda u, v: 0.35 + 0.25 * (1 - abs(u - 0.5) * 2)).kur("dalga")

balik(2.2, 0.55, 0.62, ag=1.4, yuzgec=0.85, kuyruk=0.95, tohum=7.0).kur("kopek")


# yüzgeç sırası parçası: sudan çıkan sırt kamburu + yüksek sırt yüzgeci (alt kenar suda biter)
def kambur(u, v):
    a = v * math.pi        # üst yarım
    y = 1.0 - 2.0 * u
    w = 0.32 * math.sin(u * math.pi) ** 0.7
    p = Vector((math.cos(a) * w, y, math.sin(a) * w * 0.8 - 0.05))
    return p, u, 0.0, 0.3, 1.0


yz = yuzey(kambur, 12, 8, kutup=False, acik_v=True)


def fin(u, v):
    k0 = Vector((0, 0.35 - 0.6 * v, 0.18))
    uc = Vector((0, -0.25 - 0.15 * v, 1.05 - 0.1 * v))
    p = k0.lerp(uc, u)
    p.y -= 0.12 * math.sin(u * math.pi * 0.5) * u
    return p, Vector((1, 0, 0)), 0.5 + 0.5 * u, (0.72 if u > 0.75 else 0.0), 0.3, 1.0 - 0.5 * u


yz.ekle(kalin(fin, 5, 4, lambda u, v: 0.09 * (1 - 0.8 * u)))
yz.kur("yuzgec")

# köpük sırası: 8 m boyunca X ekseninde topak dizisi
ks = Y()
for i in range(11):
    x0 = -4.0 + i * 0.8 + random.uniform(-0.15, 0.15)
    rr = random.uniform(0.28, 0.45)

    def topak(u, v, x0=x0, rr=rr):
        a = v * math.tau
        th = u * math.pi * 0.55
        p = Vector((x0 + math.cos(a) * math.sin(th) * rr * 1.3, math.sin(a) * math.sin(th) * rr, math.cos(th) * rr * 0.7 - 0.1))
        return p, 0.5, (0.72 if u < 0.4 else 0.0), 0.5, 1.0 - 0.5 * abs(x0) / 4.5
    ks.ekle(yuzey(topak, 6, 12, kutup=False))
ks.kur("kopuk_sira")


def sel_fn(u, v):
    # u: arkadan öne, v: genişlik
    x = (v * 2 - 1) * (EN + 2)
    y = -9.0 + 13.0 * u + (0.8 * math.sin(x * 0.7) + 0.5 * math.sin(x * 1.9) if u > 0.9 else 0)
    h = 0.12 + 0.5 * math.exp(-((u - 0.9) / 0.06) ** 2)
    kenar = abs(v * 2 - 1)
    if u > 0.98 or kenar > 0.97 or u < 0.02:
        h = -0.03
    g = 0.72 if (0.85 < u < 0.95 and math.sin(x * 3.1) > -0.4) else 0.0
    return Vector((x, y, h)), u, g, 0.5, 1.0 - 0.7 * u - 0.2 * kenar


yuzey(lambda u, v: sel_fn(u, v), 14, 50, kutup=False, acik_v=True).kur("sel")

disa_aktar(ID, dokular={"islak": iz_dokusu(96, 17.0, uzun=0.4, lob=0.1)})

if onizle_mi():
    onizle(ID, "D", yerlesim={"v_iz": (0, 14, 0), "kopek": (3, 3.5, 6.5), "yuzgec": (-4, -4, 2.6), "kopuk_sira": (5, -8, 0.4), "sel": (0, -22, 0)},
           acilar=[("on", (0, 40, 10), (0, 0, 3.5), 34), ("yan", (40, 0, 6), (0, 0, 3.5), 30), ("omuz", (8, -28, 16), (0, 4, 3), 34),
                   ("ust", (0, -0.1, 60), (0, -3, 0), 40), ("kopek", (8, 7, 7), (3, 3.5, 6.5), 5)])
