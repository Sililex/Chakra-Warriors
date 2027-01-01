# Senpō: Goemon v2 (Katon rehberi kart 62): üç kaynaktan (çağıranın yağı, Fukasaku'nun rüzgârı, Shima'nın ateşi) oluşan köpüklü kaynar yağ cephesi.
# Palet Y. Eksen +Y ileri, +Z yukarı. A = yayılma eşiği (Godot'ta uzan).
#   "akim_yag/ruzgar/ates"  kaynaktan buluşma noktasına akımlar (10 m birim boy, Godot'ta mesafeye göre; A = kaynaktan uzaklık)
#   "taban"   kalın taban akışı: 34 m boyunca yere serilen, yana genişleyen yağ (A = ilerleme)
#   "cephe"   ön kıvrım: yana 2x yayılan, öne kıvrılıp yere serilen kabaran yağ dalgası (birim genişlik 1 = 12 m yarı genişlik)
#   "yarik"   cephenin üstünde en son açılan sıcak sarı yarıklar (ince, yassı)
#   "kabarcik" iri kabarcık (kısa halkayla çöker) + "halka"   "buhar" / "is" ayrı katman bulut öbekleri   "gol" yağ gölü (birim yarıçap)
# Çıkış: godot/data/fx_senpo_goemon.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v2_kit import *
from firca_kit import darbe

basla(62)
L = 34.0


def alfa(ob, fn):
    vc = ob.data.color_attributes["Col"].data
    for i, v in enumerate(ob.data.vertices):
        c = list(vc[i].color)
        c[3] = max(0.0, min(1.0, fn(v.co)))
        vc[i].color = c


def yari(y):
    return 1.2 + (max(0.0, y) / L) * 12.5      # 24° koni içinde


# ---------------------------------------------------------------- 1) akımlar (kaynaktan +Y'ye 10 m)
# yağ: kalın, iki iç içe burulan loblu tüp
y = Yap()
for k in range(2):
    ev = k * 0.5
    pts = [Vector((0.25 * math.sin(i * 0.8 + ev * 6) * (i / 14), 10.0 * i / 14, 0.2 * math.cos(i * 0.7 + ev * 4) * (i / 14))) for i in range(15)]
    y.ekle(tup(pts, lambda u: (0.32 + 0.45 * u, 0.32 + 0.55 * u), m=8, bas=1.0, ton=0.5 - 0.1 * k, evre=ev, dondur=2.0))
ob = y.kur("akim_yag"); alfa(ob, lambda p: p.y / 10.0)
# rüzgâr: üç ince, sarmal keskin şerit
w = Yap()
for k in range(3):
    ev = k / 3
    pts = [Vector((0.55 * math.cos(i * 0.9 + ev * math.tau) * (0.3 + i / 14), 10.0 * i / 14, 0.55 * math.sin(i * 0.9 + ev * math.tau) * (0.3 + i / 14))) for i in range(15)]
    for q in range(2):
        yp = [Vector((p_.x * (1 + 0.22 * q), p_.y, p_.z * (1 + 0.22 * q))) for p_ in puruzsuz(pts, 3)[q * 5:len(puruzsuz(pts, 3)) - (1 - q) * 6]]
        w.ekle(darbe(yp, lambda u: 0.075 * math.sin(math.pi * min(1, u * 0.93 + 0.04)) ** 0.8 + 0.004, lambda u: Vector((0.5, 0, 1)), kavis=0.3, m=4, ton=0.6, evre=random.random(), r0=0.1))
ob = w.kur("akim_ruzgar"); alfa(ob, lambda p: p.y / 10.0)
# ateş: sıkı, kızgın mızrak + yandan kopan diller
a = Yap()
pts = [Vector((0.1 * math.sin(i), 10.0 * i / 14, 0.08 * math.cos(i * 1.3))) for i in range(15)]
a.ekle(tup(pts, lambda u: (0.22 + 0.5 * u, 0.22 + 0.5 * u), m=8, bas=0.8, ton=0.75, dondur=1.5))
for k in range(5):
    i0 = 3 + k * 2
    p0 = pts[i0]
    d = Vector((math.cos(k * 2.1), 0.6, math.sin(k * 2.1))).normalized()
    a.ekle(tup([p0 + d * 1.4 * (q / 6) - Vector((0, 0.4 * (q / 6) ** 2, 0)) for q in range(7)], lambda u: (0.16 * (1 - u) + 0.01, 0.16 * (1 - u) + 0.01), m=5, bas=0.5, ton=0.55))
ob = a.kur("akim_ates"); alfa(ob, lambda p: p.y / 10.0)

# ---------------------------------------------------------------- 2) taban akışı: 5 yassı, loblu kol, yere serili (A = ilerleme)
t = Yap()
for k in range(5):
    f = (k + 0.5) / 5 * 2 - 1
    ev = random.random()
    pts = []
    for i in range(18):
        u = i / 17
        yy = 2.0 + (L - 2.0) * u
        pts.append(Vector((f * yari(yy) * 0.8 + 0.6 * math.sin(u * 6 + ev * 5) * u, yy, 0.25 + 0.12 * math.sin(u * 9 + k))))
    t.ekle(tup(pts, lambda u: (0.35 + 0.35 * u, 0.9 + 2.6 * u), m=6, bas=1.0, ton=0.46 + 0.06 * math.cos(k), evre=ev))
ob = t.kur("taban"); alfa(ob, lambda p: (p.y - 2.0) / (L - 2.0))

# ---------------------------------------------------------------- 3) cephe: öne kıvrılan kabaran dalga (X boyunca 9 lob; birim yarı genişlik 1, yükseklik metre)
c = Yap()
NL = 9
for k in range(NL):
    x0 = (k + 0.5) / NL * 2 - 1
    ev = random.random()
    hh = random.uniform(2.4, 3.4) * (1 - 0.35 * abs(x0))
    pts = []
    for i in range(12):
        u = i / 11
        # arkadan yükselip öne (+Y) kıvrılır, ucu yere iner (ön kıvrım serilir)
        aci = u * math.pi * 1.05
        pts.append(Vector((x0 * 1.0, -0.6 + 1.3 * math.sin(aci) * 0.9 + 0.5 * u, hh * math.sin(aci * 0.95) * (1 - 0.25 * u) + 0.15)))
    pts = [Vector((p.x * 12.0 / 12.0, p.y, p.z)) for p in pts]
    c.ekle(tup(pts, lambda u, hh=hh: (0.45 + 0.25 * math.sin(math.pi * u), 0.12 * (1 - 0.3 * u) + 0.02), m=7, bas=1.0, ton=0.55, evre=ev, dondur=0.4))
# taban sırtı: lobları birleştiren alçak kalın rulo
rul = [Vector(((i / 30) * 2 - 1, 0.1 + 0.15 * math.sin(i * 1.3), 0.35)) for i in range(31)]
c.ekle(tup(rul, lambda u: (0.55, 0.7), m=6, bas=1.0, ton=0.42, kapa_bas=True))
ob = c.kur("cephe"); alfa(ob, lambda p: 1.0)

# ---------------------------------------------------------------- 4) sıcak yarıklar (cephe yüzünde, en son açılır)
yk = Yap()
for k in range(10):
    x0 = random.uniform(-0.9, 0.9)
    z0 = random.uniform(0.6, 2.2) * (1 - 0.35 * abs(x0))
    pts = [Vector((x0 + 0.04 * (i / 5) * random.uniform(-1, 1), 0.45 + 0.05 * i, z0 + 0.35 * (i / 5) * random.uniform(-1, 1))) for i in range(6)]
    yk.ekle(tup(pts, lambda u: (0.08 * math.sin(math.pi * u) + 0.01, 0.006 + 0.004 * math.sin(math.pi * u)), m=4, bas=1.0, ton=1.0))
ob = yk.kur("yarik"); alfa(ob, lambda p: 1.0)

# ---------------------------------------------------------------- 5) iri kabarcık (Ø ~1.2, alt açık kubbe) + çöküş halkası
k_ = kutle("kabarcik", 0.55, -0.05, 0.6, 0.62, loblar=3, kivrim=4, lob_guc=0.08, kiv_guc=0.03, gurultu=0.03, basik=0.6, evre=0.2, m=14, n=8)
k_.V = [Vector((v.x, v.z, 0.55 - v.y)) for v in k_.V]      # kubbe yukarı bakar
ob = k_.kur("kabarcik"); alfa(ob, lambda p: 1.0)
h = Yap()
h.ekle(tup([Vector((math.cos(i / 24 * math.tau), math.sin(i / 24 * math.tau), 0.05)) for i in range(25)], lambda u: (0.08, 0.12), m=5, bas=1.0, ton=0.7, kapa_bas=False))
ob = h.kur("halka"); alfa(ob, lambda p: 1.0)

# ---------------------------------------------------------------- 6) buhar / is: kat kat, kesik kenarlı bulut öbeği (iki ayrı katman için iki biçim)
for ad, sd, lb in (("buhar", 0.3, 5), ("is", 0.7, 7)):
    random.seed(626 + lb)
    b = Yap()
    for j in range(4):
        q = kutle(ad, 0.35, -0.35, random.uniform(0.35, 0.55), 0.5 + 0.1 * j, loblar=lb, kivrim=6, lob_guc=0.3, kiv_guc=0.1, gurultu=0.12, basik=0.85, evre=sd + j * 0.2, m=10, n=6)
        off = Vector((random.uniform(-0.5, 0.5), random.uniform(-0.3, 0.3), j * 0.45))
        q.V = [Vector((v.x, v.z, v.y)) + off for v in q.V]
        b.ekle(q)
    ob = b.kur(ad); alfa(ob, lambda p: 1.0)

# ---------------------------------------------------------------- 7) yağ gölü (birim yarıçap, kenarı loblu, köpük halkalı)
g = Yap()
M = 30
merk = g.nokta(Vector((0, 0, 0.06)), 0.0, 0.3, 0.5, (0.5, 0.5))
ara = []; dis = []
for j in range(M):
    an = j / M * math.tau
    r = 1.0 + 0.15 * math.sin(an * 5 + 0.4) + 0.07 * math.sin(an * 11)
    ara.append(g.nokta(Vector((math.cos(an) * r * 0.7, math.sin(an) * r * 0.7, 0.05)), 0.2, 0.3, 0.5, (0.5 + 0.35 * math.cos(an), 0.5 + 0.35 * math.sin(an))))
    dis.append(g.nokta(Vector((math.cos(an) * r, math.sin(an) * r, 0.01)), 0.5, 0.3, 0.75, (0.5 + 0.5 * math.cos(an), 0.5 + 0.5 * math.sin(an))))
for j in range(M):
    g.F.append((merk, ara[j], ara[(j + 1) % M]))
    g.F.append((ara[j], dis[j], dis[(j + 1) % M], ara[(j + 1) % M]))
ob = g.kur("gol"); alfa(ob, lambda p: 1.0)

disa_aktar("senpo_goemon")
if "--onizle" in sys.argv:
    onizle("senpo_goemon", "Y", yerlesim={"akim_yag": (-6, -12, 1.5), "akim_ruzgar": (-9, -12, 1.5), "akim_ates": (-12, -12, 1.5), "cephe": (0, 20, 0),
                                          "yarik": (0, 20, 0), "kabarcik": (8, -4, 0), "halka": (10, -4, 0), "buhar": (14, -4, 0), "is": (17, -4, 0), "gol": (22, 0, 0)},
           acilar=[("ust", (4, 10, 45), (4, 10, 0), 48.0), ("capraz", (-20, -14, 14), (0, 12, 1.5), 40.0), ("cephe", (0, 40, 2), (0, 20, 1.5), 8.0)],
           renkler={"akim_ruzgar": "M", "akim_ates": "F", "buhar": "O", "is": "K"})
