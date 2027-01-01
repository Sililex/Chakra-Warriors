# Fūton: Ōkakeami v2 (Fūton rehberi kart 046, palet B): gökten alçalan geniş rüzgâr ağı, alandakileri yere bastırır.
# ag     : yarıçap 1 BAKLAVA gözlü ağ (±45° iki tel ailesi, diske kırpılı) + gergin kenar teli. R = merkezden uzaklık (0 orta, 1 kenar):
#          oyunda ağ ortası önce sarkar / iner, köşeler ardından (gölgelendirici R ile).
# dugum  : baklava kesişimlerinde küçük dört uçlu parıltı (R aynı kuralla)
# topla  : ağın üstünde 12 m'de içe kıvrılarak toplanan altı ince akım kolu (yarıçap 1)
# baski  : yakalanan üstüne inen kısa dikey bastırma çizgisi (0 → -1, +Z yukarı)
# Çıkış: godot/data/fx_futon_okakeami.bin
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/futon/v2")
from f41_yardim import *

basla(46)
ID = "futon_okakeami"
UST = lambda u, p, t: (0, 0, 1)
TEL = 0.012
N = 7            # aile başına tel
ADIM = 2.0 / N


def kirp(p0, yon, R=1.0):
    """p0 + s*yon doğrusunun R diski içindeki parçası (s0, s1)"""
    b = p0.dot(yon)
    c = p0.dot(p0) - R * R
    d = b * b - c
    if d <= 0:
        return None
    q = math.sqrt(d)
    return (-b - q, -b + q)


def r_kanal(y, i0):
    for i in range(i0, len(y.V)):
        y.R[i] = min(1.0, Vector((y.V[i].x, y.V[i].y)).length)


y = Yap()
for aile in (1, -1):
    yon = Vector((1, aile, 0)).normalized()
    dik = Vector((-aile, 1, 0)).normalized()
    for k in range(N + 1):
        o = (k - N / 2) * ADIM / math.sqrt(2) * 2
        p0 = dik * o * 0.5
        s = kirp(p0, yon, 0.985)
        if s is None or s[1] - s[0] < 0.1:
            continue
        n = max(4, int((s[1] - s[0]) / 0.11))
        pts = [p0 + yon * (s[0] + (s[1] - s[0]) * i / (n - 1)) for i in range(n)]
        i0 = len(y.V)
        serit(y, pts, lambda u: TEL, UST, G=0.15, B=(k / N), sirt=0.1, kesit=3)
        r_kanal(y, i0)
# gergin kenar teli
pts = [Vector((math.cos(a), math.sin(a), 0)) for a in [i / 48 * math.tau for i in range(49)]]
i0 = len(y.V)
serit(y, pts, lambda u: TEL * 1.6, UST, G=0.5, B=0.5, sirt=0.1, kesit=3)
r_kanal(y, i0)
kur(y, "ag")

# düğümler: iki ailenin kesişimleri
y = Yap()
for i in range(N + 1):
    for j in range(N + 1):
        oa = (i - N / 2) * ADIM / math.sqrt(2) * 2 * 0.5
        ob = (j - N / 2) * ADIM / math.sqrt(2) * 2 * 0.5
        # dik(+1) = (-1,1)/√2, dik(-1) = (1,1)/√2: p·dik_a = oa, p·dik_b = ob
        x = (ob - oa) / math.sqrt(2)
        yy = (ob + oa) / math.sqrt(2)
        p = Vector((x, yy, 0.003))
        if p.length > 0.95:
            continue
        i0 = len(y.V)
        for k in range(2):
            e = Vector((1, 1 if k == 0 else -1, 0)).normalized()
            pp = [p + e * (-0.035 + 0.07 * q / 4) for q in range(5)]
            serit(y, pp, lambda u: 0.002 + 0.016 * math.sin(u * math.pi) ** 1.5, UST, G=1.0, B=0.5, sirt=0.25, kesit=3)
        r_kanal(y, i0)
kur(y, "dugum", sert=True)

# toplanma kolları: dıştan içe kıvrılan altı sarmal (XY düzlemi)
y = Yap()
for k in range(6):
    a0 = k / 6 * math.tau
    pts = []
    for i in range(24):
        u = i / 23
        a = a0 + u * math.radians(220)
        r = 1.0 - 0.92 * u
        pts.append(Vector((math.cos(a) * r, math.sin(a) * r, 0.15 * (1 - u))))
    serit(y, pts, lambda u: 0.05 * (1 - 0.6 * u), UST, G=lambda u, v: 0.2 + 0.6 * u, B=k / 6, sirt=0.1, kesit=3)
kur(y, "topla")

# bastırma çizgisi
y = Yap()
pts = [Vector((0, 0, -i / 9)) for i in range(10)]
serit(y, pts, lambda u: 0.05 * (1 - 0.7 * u), lambda u, p, t: (0, 1, 0), G=lambda u, v: 0.8 * (1 - u), B=0.5, sirt=0.1, kesit=3)
kur(y, "baski")

disa_aktar(ID)
if "--onizle" in sys.argv:
    onizle2(ID, "fB", yerlesim={"dugum": (0, 0, 0.01), "topla": (2.6, 0, 0), "baski": (2.6, -1.6, 0.5)},
            acilar=[("ust", (1.2, 0, 8), (1.2, 0.01, 0), 5.5), ("capraz", (-2.5, -3, 2.5), (0.5, 0, 0), 4.5)])
