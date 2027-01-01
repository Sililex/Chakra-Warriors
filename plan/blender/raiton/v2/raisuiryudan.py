# Raisuiryūdan v2 (Raiton rehberi kart 088, palet D): omurgasında yıldırım akan su ejderi.
# Parçalar: su ejderi başı (kapalı su gövdesi: açık çene, yüzgeç-kaşlar, geriye taranan yele; +Y burun; köpük sırtları G=1) + baş akımı
# (enseden alna), gövde halkası (govde: +Y 0..1.3, yarıçap 1, köpük sırtlı; birbirine bindirilir), gövde yüzeyinde kıvrımı izleyen akım (damar),
# çıkış sıçraması (sicrama), temasta bir yana açılan su perdesi (perde; Godot'ta aynalanır), su yüzeyinden ilerleyen iletim kolu (kol, birim).
# Çıkış: godot/data/fx_raisuiryudan.bin
import sys, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/raiton/v2")
from r81_90_yardim import *

basla(88)
rnd = random.Random(88)


def renk_su(p, n):
    kopuk = 1.0 if (n.z > 0.75 and p.z > 0.25) else (0.55 if n.z > 0.45 else 0.2)
    return (1.0, kopuk, 0.5, 1.0)


def ekle_yap(y, t, g_fn):
    base = len(y.V)
    for i in range(len(t.V)):
        y.nokta(t.V[i], t.R[i], g_fn(t.R[i]), 0.5, 1.0, t.UV[i])
    y.F += [tuple(ix + base for ix in f) for f in t.F]


# 1) baş
bas = metatop("bas", [
    ((0, 0, 0), (0.55, 0.7, 0.45), None),
    ((0, 0.8, -0.05), (0.32, 0.65, 0.24), (-6, 0, 0)),
    ((0, 0.7, -0.5), (0.26, 0.6, 0.1), (20, 0, 0)),          # alt çene
    ((0.33, 0.3, 0.38), (0.1, 0.5, 0.08), (-25, 0, -15)),    # yüzgeç kaş
    ((-0.33, 0.3, 0.38), (0.1, 0.5, 0.08), (-25, 0, 15)),
    ((0.3, -0.7, 0.35), (0.12, 0.65, 0.1), (30, 0, -20)),    # yele lobları
    ((-0.3, -0.7, 0.35), (0.12, 0.65, 0.1), (30, 0, 20)),
    ((0, -0.8, 0.45), (0.12, 0.7, 0.1), (35, 0, 0)),
    ((0, -0.7, -0.1), (0.5, 0.55, 0.42), None),               # boyun başlangıcı
], cozunurluk=0.1, renk_fn=renk_su)

y = Y2()
pts = yuzey_yolu(bas, [Vector((0, -1.1 + i * 0.25, 0.5 - 0.05 * i)) for i in range(9)], 0.03)
y.ekle(kanal(y, pts, 0.14, 0.06, 1.0, 0.1))
for s in (-1, 1):
    pts = yuzey_yolu(bas, [Vector((0.3 * s, 0.1 + i * 0.2, -0.45 - 0.02 * i)) for i in range(7)], 0.03)
    y.ekle(kanal(y, pts, 0.08, 0.03, 0.6, 0.4))
y.kur("bas_damar", sert=True)

# 2) gövde halkası
y = Y2()
m, n = 18, 4
halka = []
for i in range(n + 1):
    u = i / n
    hk = []
    for j in range(m):
        a = j / m * math.tau
        r = 1.0 + 0.1 * math.sin(a * 3 + u * 2.5) + 0.08 * math.sin(u * math.pi)
        p = Vector((math.cos(a) * r, -0.15 + u * 1.3, math.sin(a) * r * 0.92))
        ust = math.sin(a)
        g = 1.0 if ust > 0.82 else (0.55 if ust > 0.3 else 0.2)
        hk.append(y.nokta(p, u, g, 0.5, 1.0, (u, j / m)))
    halka.append(hk)
for i in range(n):
    for j in range(m):
        y.F.append((halka[i][j], halka[i][(j + 1) % m], halka[i + 1][(j + 1) % m], halka[i + 1][j]))
for k in range(2):   # sırt yüzgeci dalgası
    pts = [Vector((0.08 * math.sin(i), -0.1 + i * 0.22 + k * 0.1, 1.0 + 0.25 * math.sin(i / 5 * math.pi))) for i in range(6)]
    ekle_yap(y, tup(pts, lambda u: (0.08 * (1 - u * 0.5), 0.08), m=6), lambda r: 1.0)
y.kur("govde", sert=True)   # 40 kez çizilir: alt bölüm yok, 18 kenarlı yumuşak normal

# 3) damar
y = Y2()
for k in range(2):
    a = 1.2 + k * 1.6
    pts = []
    for i in range(7):
        u = i / 6
        aa = a + 0.5 * math.sin(u * 4 + k)
        pts.append(Vector((math.cos(aa) * 1.05, -0.1 + u * 1.2, math.sin(aa) * 1.0)))
    y.ekle(kanal(y, pts, 0.12 if k == 0 else 0.08, 0.09, 1.0 if k == 0 else 0.5, k * 0.5))
y.kur("damar", sert=True)

# 4) sıçrama: yukarı ve dışa açılan 10 su dili
y = Y2()
for k in range(10):
    a = k / 10 * math.tau + rnd.uniform(-0.2, 0.2)
    h = rnd.uniform(1.4, 2.6)
    pts = []
    for i in range(7):
        u = i / 6
        rr = 0.6 + 0.5 * u + 0.4 * u * u
        pts.append(Vector((math.cos(a) * rr, math.sin(a) * rr, h * math.sin(u * math.pi * 0.6))))
    ekle_yap(y, tup(pts, lambda u: (0.28 * (1 - u) ** 0.8 + 0.02, 0.22 * (1 - u) ** 0.8 + 0.02), m=7), lambda r: 1.0 if r > 0.7 else 0.3)
y.kur("sicrama", sert=True)

# 5) perde: temasta sağa (+X) açılan kıvrık su perdesi, iki yüzlü
y = Y2()
nu, nv = 8, 5
idx = []
for i in range(nu + 1):
    u = i / nu
    row = []
    for j in range(nv + 1):
        w = j / nv
        a = u * math.pi * 0.9
        rr = 0.6 + 2.2 * w
        p = Vector((rr * math.sin(a) * 0.9 + 0.3, (u - 0.5) * 2.4, w * 2.2 + 0.4 * w * w))
        row.append(y.nokta(p, w, 1.0 if w > 0.8 else 0.4, 0.5, 1.0 - 0.5 * w, (u, w)))
    idx.append(row)
for i in range(nu):
    for j in range(nv):
        y.F.append((idx[i][j], idx[i + 1][j], idx[i + 1][j + 1], idx[i][j + 1]))
y.kur("perde")

# 6) iletim kolu: su yüzeyine yatık kırık kanal (birim)
y = Y2()
pts = kirik((0, 0, 0.03), (0, 1.0, 0.03), 8, 0.08, rnd, yukari=(0, 0, 1))
pts = [Vector((p.x, p.y, 0.03)) for p in pts]
y.ekle(kanal(y, pts, 0.07, 0.03, 1.0, 0.2, yassi=Vector((0, 0, 1))))
for k in range(2):
    p0 = pts[3 + k * 2]
    q = p0 + Vector(((-1) ** k * 0.15, 0.12, 0))
    y.ekle(kanal(y, kirik(p0, q, 3, 0.2, rnd), 0.035, 0.01, 0.4, 0.5, yassi=Vector((0, 0, 1))))
y.kur("kol", sert=True)

disa_aktar("raisuiryudan", {})
if "--onizle" in sys.argv:
    SU = ["C3F4FA", "289BBF", "124667"]
    onizle2("raisuiryudan", "D",
            yerlesim={"bas": (0, 0, 2), "bas_damar": (0, 0, 2), "govde": (0, -2.4, 2.1), "damar": (0, -2.4, 2.1), "sicrama": (4, 0, 0), "perde": (8, 0, 0), "kol": (11, 0, 0)},
            govde={"bas": SU, "govde": SU, "sicrama": SU, "perde": SU},
            acilar=[("yan", (5, -16, 2.5), (5, 0, 1.5), 15.0), ("capraz", (-4, 4, 4), (0, -1, 2), 5.5)])
