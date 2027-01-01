# Katon: Hiuchi Yagura v2 (Katon rehberi kart 59): hedefin çevresinde iç içe yükselen alevli kule (yagura) katları — yanılsama.
# Palet I (yanılsama): ayrık çift kontur (Godot'ta ikinci, kaydırılmış kopya), düşük yoğunluklu iç dolgu (çizgili, alfa kesme).
# Parçalar (mutlak ölçü, metre; kök hedefin ayağında):
#   "temel"  keskin köşeli kare taban (yer çizgisi + köşelerde sivri diller), R = çizim sırası (Godot'ta çizilerek açılır)
#   "kat0/1/2"  katlar: dört köşe direği (yukarı akan dil) + üst saçak çerçevesi; saçak köşeleri içe bükülüp ucu kalkar; yukarı daralır
#   "dolgu0/1/2" katların iç duvarları (yalnız yanılsamanın kurbanına dolu görünür), R = yükseklik
#   "tepe"   en üstte sivri çatı dili;  "isaret"  dışarıdan görülen durum işareti (baş üstünde küçük kule halkası)
# Çıkış: godot/data/fx_katon_hiuchi_yagura.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v2_kit import *

basla(59)

KATLAR = [(1.75, 0.0, 2.5), (1.32, 2.5, 2.1), (0.95, 4.6, 1.8)]   # (yarı genişlik, taban yüksekliği, kat boyu)


def kare_yol(a, z, n_kenar=6, ice=0.0, kalk=0.0):
    """köşeden köşeye kare halka; ice: kenar ortası içe çekilir (saçak ters perspektif), kalk: köşelerin yükselişi"""
    pts = []
    kos = [(a, a), (-a, a), (-a, -a), (a, -a)]
    for k in range(4):
        x0, y0 = kos[k]; x1, y1 = kos[(k + 1) % 4]
        for i in range(n_kenar):
            u = i / n_kenar
            orta = math.sin(u * math.pi)
            p = Vector((x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, z + kalk * (1 - orta)))
            p.x *= 1 - ice * orta; p.y *= 1 - ice * orta
            pts.append(p)
    pts.append(pts[0].copy())
    return pts


def sivri(p0, yon, boy, kal, ton, ev=None, n=6, kivril=0.0):
    ev = random.random() if ev is None else ev
    pts = []
    for i in range(n):
        u = i / (n - 1)
        q = p0 + yon * boy * u + Vector((0, 0, kivril * u * u)) + Vector((math.sin(u * 4 + ev * 7), math.cos(u * 3 + ev * 5), 0)) * 0.05 * u
        pts.append(q)
    return tup(pts, lambda u: (kal * (1 - u) ** 0.8 + 0.006, kal * (1 - u) ** 0.8 + 0.006), m=5, bas=0.55, ton=ton, evre=ev)


# ---------------------------------------------------------------- 1) taban: keskin köşeli kare çizgi + köşe dilleri (R = çizim sırası)
t = Yap()
a0 = 2.05
yol = kare_yol(a0, 0.04, n_kenar=7)
cizgi = tup(yol, lambda u: (0.11, 0.07), m=5, bas=0.7, ton=0.62, kapa_bas=False)
t.ekle(cizgi)
for k, (sx, sy) in enumerate([(1, 1), (-1, 1), (-1, -1), (1, -1)]):
    for j in range(3):   # her köşede dışa ve yukarı bakan üç sivri dil (keskin köşe)
        aci = math.atan2(sy, sx) + (j - 1) * 0.35
        p0 = Vector((sx * a0, sy * a0, 0.03))
        d = Vector((math.cos(aci) * 0.6, math.sin(aci) * 0.6, 0.8)).normalized()
        y = sivri(p0, d, random.uniform(0.35, 0.6) * (1.4 if j == 1 else 1.0), 0.08, 0.5)
        y.R = [k / 4 + 0.25 * r * 0.2 for r in y.R]   # çizim sırası: köşeye varınca dil açılır
        t.ekle(y)
t.kur("temel")

# ---------------------------------------------------------------- 2) katlar: köşe direkleri + saçak çerçevesi (içe bükük, köşesi kalkık)
for ki, (a, z0, h) in enumerate(KATLAR):
    random.seed(590 + ki)
    y = Yap()
    for sx, sy in [(1, 1), (-1, 1), (-1, -1), (1, -1)]:
        # köşe direği: dibi kalın, yukarı akan, hafif içe eğik ince alev
        pts = [Vector((sx * a * (1 - 0.08 * (i / 9)), sy * a * (1 - 0.08 * (i / 9)), z0 + h * (i / 9))) +
               Vector((math.sin(i * 1.3 + sx), math.cos(i * 1.1 + sy), 0)) * 0.03 for i in range(10)]
        y.ekle(tup(pts, lambda u: (0.16 * (1 - 0.45 * u) + 0.01, 0.16 * (1 - 0.45 * u) + 0.01), m=6, bas=0.8, ton=0.55, kapa_bas=False))
        # direk boyunca yukarı yalayan ayrık diller
        for j in range(1):
            zz = z0 + h * (0.35 + 0.2 * (sx * sy))
            p0 = Vector((sx * a * 0.97, sy * a * 0.97, zz))
            d = Vector((sx * 0.45, sy * 0.45, 0.9)).normalized()
            y.ekle(sivri(p0, d, random.uniform(0.35, 0.55), 0.07, 0.45))
    # saçak: üst kenar çerçevesi, kenar ortası içe çekilir, köşeler yukarı kalkar (ters perspektif)
    ust = kare_yol(a * 1.12, z0 + h, n_kenar=8, ice=0.14, kalk=0.32)
    y.ekle(tup(ust, lambda u: (0.19, 0.1), m=6, bas=0.7, ton=0.68, kapa_bas=False))
    for sx, sy in [(1, 1), (-1, 1), (-1, -1), (1, -1)]:   # saçak köşesinden kalkan kanca dil
        p0 = Vector((sx * a * 1.12, sy * a * 1.12, z0 + h + 0.32))
        d = Vector((sx * 0.55, sy * 0.55, 0.65)).normalized()
        y.ekle(sivri(p0, d, 0.7, 0.1, 0.55, kivril=0.25))
    # her kat: R = yükseklik oranı (Godot'ta aşağıdan yukarı açılır / yukarıdan aşağı katlanır)
    zs = [v.z for v in y.V]
    y.R = [max(0.0, min(1.0, (v.z - z0) / (h + 0.8))) for v in y.V]
    y.kur("kat%d" % ki)
    # iç duvar dolgusu: dört yüz, yatay şerit ızgara (Godot'ta çizgili alfa kesme)
    d = Yap()
    for k in range(4):
        x0, y0 = [(a, a), (-a, a), (-a, -a), (a, -a)][k]
        x1, y1 = [(a, a), (-a, a), (-a, -a), (a, -a)][(k + 1) % 4]
        nu, nv = 4, 6
        idx = []
        for i in range(nv + 1):
            row = []
            for j in range(nu + 1):
                u = j / nu; w = i / nv
                p = Vector((x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, z0 + h * w)) * Vector((0.96, 0.96, 1.0))
                p.x *= 1 - 0.1 * math.sin(u * math.pi) * w; p.y *= 1 - 0.1 * math.sin(u * math.pi) * w
                row.append(d.nokta(p, w, k * 0.25, 0.4, (u, w)))
            idx.append(row)
        for i in range(nv):
            for j in range(nu):
                d.F.append((idx[i][j], idx[i][j + 1], idx[i + 1][j + 1], idx[i + 1][j]))
    d.kur("dolgu%d" % ki)

# ---------------------------------------------------------------- 3) tepe: çatıdan kalkan sivri, ucu kıvrık tek dil
random.seed(599)
a, z0, h = KATLAR[-1]
tp = Yap()
tp.ekle(sivri(Vector((0, 0, z0 + h)), Vector((0, 0, 1)), 1.6, 0.32, 0.7, n=10, kivril=0.0))
for sx, sy in [(1, 1), (-1, 1), (-1, -1), (1, -1)]:
    tp.ekle(tup([Vector((sx * a * 1.1 * (1 - i / 7), sy * a * 1.1 * (1 - i / 7), z0 + h + 0.3 + 0.9 * (i / 7) ** 1.3)) for i in range(8)],
                lambda u: (0.07, 0.05), m=5, bas=0.7, ton=0.6))
tp.R = [max(0.0, min(1.0, (v.z - z0 - h) / 1.8)) for v in tp.V]
tp.kur("tepe")

# ---------------------------------------------------------------- 4) dış durum işareti: baş üstünde küçük döner halka + dört minik kule dişi
random.seed(597)
s = Yap()
s.ekle(tup([Vector((math.cos(i / 24 * math.tau) * 0.42, math.sin(i / 24 * math.tau) * 0.42, 0)) for i in range(25)], lambda u: (0.035, 0.02), m=5, bas=0.7, ton=0.6, kapa_bas=False))
for k in range(4):
    aci = k / 4 * math.tau + math.pi / 4
    p0 = Vector((math.cos(aci) * 0.42, math.sin(aci) * 0.42, 0))
    s.ekle(sivri(p0, Vector((0, 0, 1)), 0.28, 0.05, 0.65, n=6))
s.kur("isaret")

disa_aktar("katon_hiuchi_yagura")
if "--onizle" in sys.argv:
    onizle("katon_hiuchi_yagura", "I", yerlesim={"dolgu0": (6, 0, 0), "dolgu1": (6, 0, 0), "dolgu2": (6, 0, 0), "isaret": (-4, 0, 3)},
           acilar=[("yan", (1.5, -18, 3.8), (1.5, 0, 3.8), 14.0), ("capraz", (14, -14, 9), (1.5, 0, 3.2), 16.0), ("ust", (0, -0.1, 14), (0, 0, 0), 7.0)])
