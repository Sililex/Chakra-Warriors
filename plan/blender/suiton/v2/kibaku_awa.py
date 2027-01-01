# 084 Kibaku Awa: içinde sıkışan chakra noktası taşıyan temas bombaları (Suiton rehberi, palet B).
# Parçalar: zar (dış film; oyunda dönen film çizgileri), sert_dugum (merkezdeki köşeli chakra düğümü; keskin yüzlü, bölünmez),
# sert_parlama (temasta beyazlaşan çekirdekten fırlayan ince ışık dikenleri), halka (çevreyi iten ince basınç halkası),
# kiymik (yırtılan filmin kıvrık parçaları); doku: iz (yerde kararmış ıslak patlama izi).
import sys, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/suiton/v2")
from s081_yardim import *

ID = "kibaku_awa"
basla(84)

z = kure(0.36, 0.36, 0.35, m=18, n=11, evre=0.3)
a_ver(z, lambda v, r: 0.45 + 0.6 * noise.noise(v * 7.0 + Vector((0.4, 2.0, 0))))
kur(z, "zar")


def diken_govde(yonler, taban, uc_boy, ic=0.0):
    """Köşeli düğüm: her yöne dört yüzlü sivri; köşeler yüz başına ayrı (keskin yüz)"""
    y = Yap()
    for d, L in yonler:
        d = Vector(d).normalized()
        a = d.orthogonal().normalized()
        b = d.cross(a)
        tb = [d * ic + (a * math.cos(k * math.pi / 2) + b * math.sin(k * math.pi / 2)) * taban for k in range(4)]
        tip = d * L
        for k in range(4):
            p0, p1 = tb[k], tb[(k + 1) % 4]
            i0 = y.nokta(p0, 0.0, 0.0, 0.5, (0, 0))
            i1 = y.nokta(p1, 0.0, 0.0, 0.5, (1, 0))
            i2 = y.nokta(tip, 1.0, 0.0, 0.5, (0.5, 1))
            y.F.append((i0, i1, i2))
    return y


yon = []
for d in [(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)]:
    yon.append((d, 0.14))
for sx in (-1, 1):
    for sy in (-1, 1):
        for sz in (-1, 1):
            yon.append(((sx, sy, sz), 0.085))
dg = diken_govde(yon, 0.035, 0.14)
ic = kure(0.05, 0.05, 0.05, m=8, n=5, evre=0.1)
r_ver(ic, lambda v, r: 0.0)
dg.ekle(ic)
dg.A = [1.0] * len(dg.V)
kur(dg, "sert_dugum", sert=True)

# parlama: rastgele yönlere 12 ince ışık dikeni (uzun / kısa karışık)
yon2 = []
for k in range(12):
    th = math.acos(random.uniform(-1, 1))
    ph = random.uniform(0, math.tau)
    yon2.append(((math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph), math.cos(th)), random.choice([0.5, 0.75, 1.0])))
pr = diken_govde(yon2, 0.045, 1.0)
pr.A = [1.0 - 0.6 * r for r in pr.R]
kur(pr, "sert_parlama", sert=True)

# halka: ince basınç halkası (hafif dalgalı)
h = halka(1.0, 0.03, m=40, k=5, yassi=0.35, dalga=0.02, evre=0.4)
h.A = [1.0] * len(h.V)
g_ver(h, lambda v, r: 0.0)
kur(h, "halka")

# kiymik: yırtılan filmin 9 kıvrık parçası (küre yüzeyinden kesik üçgen yaprak)
y = Yap()
for k in range(9):
    th = math.acos(random.uniform(-0.8, 0.8))
    ph = random.uniform(0, math.tau)
    pts = []
    for i in range(6):
        u = i / 5
        a = ph + (u - 0.5) * 0.7
        b = th + 0.25 * math.sin(u * math.pi)
        pts.append(Vector((math.sin(b) * math.cos(a), math.sin(b) * math.sin(a), math.cos(b))) * 0.36 * (1 + 0.3 * u))
    t = tup(pts, lambda u: (0.045 * (1 - u) + 0.006, 0.006), m=4, evre=k / 9)
    y.ekle(t)
a_ver(y, lambda v, r: 1.0 - 0.7 * r)
g_ver(y, lambda v, r: 0.0)
kur(y, "kiymik")

iz = leke_dokusu(128, 4.4, [(0.05, 0.07, 0.09), (0.09, 0.12, 0.15), (0.16, 0.2, 0.24)], [0.75, 0.6, 0.45], kol=14)
disa_aktar(ID, dokular={"iz": iz})

if "--onizle" in sys.argv:
    yer = {"zar": (0, 0, 1.4), "sert_dugum": (0, 0, 1.4), "sert_parlama": (1.6, 0, 1.4), "halka": (3.6, 0, 1.4), "kiymik": (5.4, 0, 1.4)}
    tur = {"zar": ("zar", "B"), "sert_dugum": ("oz", "BFF4FF"), "sert_parlama": ("oz", "FFFFFF"), "halka": ("su", "J"), "kiymik": ("su", "B")}
    onizle(ID, tur, [("on", (2.7, -8.0, 1.6), (2.7, 0, 1.3), 40), ("capraz", (6.0, -4.0, 3.0), (2.7, 0, 1.3), 40)], yer)
