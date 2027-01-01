# Fūton: Gamayu Endan v2 (Katon rehberi kart 61): ateşlenen kurbağa yağı seli + yağı yukarı kıvıran yanal rüzgâr kanatları.
# Palet Y (yağ): yassı akış lobları, mat kabukta parlak yarıklar, sıvıdaki ince yansıma kıvrıma kilitli. Rüzgâr kanatları açık renkli (ayrı palet).
# Eksen: +Y ileri (Godot -Z), +Z yukarı. Köşe rengi A = selin boyunca ilerleme (0 ağız → 1 uç); Godot'ta sel gerçek temasla açılır
# (doku sıkıştırılmaz, yalnız A eşiğiyle kesilir). R = her dilin kökten ucuna.
#   "yag"     önden giden esmer yağ topağı (damlalı)       "sel"   alt kol: ağızdan yere inip ilerledikçe genişleyen ağır kehribar akış
#   "tepe"    üstteki yırtık turuncu tepeler (yana yatık)  "kanat" iki yandan katılan keskin hava şeritleri (rüzgâr)
#   "uc"      uçta dışa savrulan ince alevler              "gol"   yerde kalan yağ birikintisi (birim yarıçap)   "alevcik" birikintide yanan küçük diller
# Çıkış: godot/data/fx_futon_gamayu_endan.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v2_kit import *
from firca_kit import darbe

basla(61)
L = 32.0        # hasar alanı boyu (hit_zone 32 m, yarı açı 20°)
H0 = 1.5        # ağız yüksekliği (Godot'ta gerçek ağız yüksekliğine ölçeklenir)


def alfa(ob, fn):
    """köşe rengi A kanalına selin boyunca ilerlemeyi yaz"""
    vc = ob.data.color_attributes["Col"].data
    for i, v in enumerate(ob.data.vertices):
        c = list(vc[i].color)
        c[3] = max(0.0, min(1.0, fn(v.co)))
        vc[i].color = c


def yer_y(y):
    """ağızdan çıkan akışın yüksekliği: ilk 4 m'de yere iner"""
    u = max(0.0, min(1.0, y / 4.0))
    return H0 * (1 - u * u * (3 - 2 * u))


def yari(y):
    """yarı genişlik: ağızda dar, uçta geniş (20° koninin içinde kalır)"""
    return 0.5 + (y / L) ** 0.9 * 10.0


# ---------------------------------------------------------------- 1) yağ topağı (Ø ~0.9) + sarkan damlalar
y = kutle("yag", 0.45, -0.55, 0.42, 0.45, loblar=4, kivrim=5, lob_guc=0.18, kiv_guc=0.05, gurultu=0.06, basik=0.7, evre=0.3, m=14, n=10)
for k in range(3):
    x0 = random.uniform(-0.2, 0.2); y0 = random.uniform(-0.5, 0.1)
    pts = [Vector((x0, y0 - 0.15 * (i / 6) ** 2, -0.25 - 0.45 * (i / 6))) for i in range(7)]
    y.ekle(tup(pts, lambda u: (0.1 * (1 - 0.6 * u) + 0.02, 0.1 * (1 - 0.6 * u) + 0.02), m=6, bas=1.0, ton=0.35))
y.kur("yag")

# ---------------------------------------------------------------- 2) alt kol: 6 yassı, loblu kehribar akış (ağır, yere yapışık)
s = Yap()
for k in range(6):
    f = (k + 0.5) / 6 * 2 - 1          # -1..1 yanal konum
    ev = random.random()
    pts = []
    for i in range(26):
        u = i / 25
        yy = L * u
        x = f * yari(yy) * 0.78 + 0.5 * math.sin(u * 7 + ev * 6) * u
        z = yer_y(yy) + 0.15 + 0.18 * math.sin(u * 11 + k) * u
        pts.append(Vector((x, yy, z)))
    # tup: ilk değer dikey (yükseklik), ikincisi yatay (genişlik)
    kal = lambda u, k=k: (0.3 + 0.55 * u ** 0.7, 0.45 + 2.3 * u ** 0.9)
    s.ekle(tup(pts, kal, m=7, bas=1.0, ton=0.5 - 0.06 * abs(f), evre=ev, kapa_bas=True))
ob = s.kur("sel")
alfa(ob, lambda p: p.y / L)

# ---------------------------------------------------------------- 3) üst tepeler: selin sırtından kalkıp yana yatan yırtık turuncu diller
t = Yap()
for k in range(18):
    u0 = random.uniform(0.12, 0.98)
    yy = L * u0
    f = random.uniform(-0.85, 0.85)
    p0 = Vector((f * yari(yy) * 0.7, yy, yer_y(yy) + 0.4 + 0.5 * u0))
    yan = 1 if f > 0 else -1
    boy = random.uniform(2.6, 5.2) * (0.6 + 0.6 * u0)
    ev = random.random()
    pts = []
    for i in range(8):
        u = i / 7
        # yukarı kalkar, ucu yana (dışa) ve geriye yatar: yanal rüzgâr
        pts.append(p0 + Vector((yan * boy * 0.55 * u ** 1.6, -boy * 0.25 * u, boy * (u - 0.35 * u * u))) +
                   Vector((0.15 * math.sin(u * 5 + ev * 6), 0, 0)) * u)
    kal = random.uniform(0.55, 0.9) * (0.7 + 0.6 * u0)
    t.ekle(tup(pts, lambda u, kal=kal: (kal * (1 - u) ** 0.8 + 0.01, kal * 0.7 * (1 - u) ** 0.8 + 0.01), m=5, bas=0.45, ton=0.62, evre=ev, dondur=1.5))
ob = t.kur("tepe")
alfa(ob, lambda p: p.y / L)

# ---------------------------------------------------------------- 4) rüzgâr kanatları: iki yandan arkadan gelip selin kenarına sıkışan ince, keskin şeritler
w = Yap()
for yan in (-1, 1):
    for j in range(3):
        ev = random.random()
        pts = []
        for i in range(16):
            u = i / 15
            yy = -1.0 + (L + 2) * u
            x = yan * (yari(max(0.0, yy)) * (0.95 + 0.12 * j) + 2.4 * (1 - u) ** 2) + yan * 0.6 * math.sin(u * 6 + ev * 5)
            z = yer_y(max(0.0, yy)) + 1.0 + 0.9 * j + 1.2 * u + 0.4 * math.sin(u * 4 + j)
            pts.append(Vector((x, yy, z)))
        for q in range(3):                     # tek geniş levha değil: yan yana üç ince, farklı boyda kesik çizgi
            yp = [pp + Vector((yan * 0.28 * (q - 1), 0, 0.34 * (q - 1) + 0.12 * math.sin(k_ * 0.5 + q * 2))) for k_, pp in enumerate(pts[q:16 - (2 - q) * 2])]
            w.ekle(darbe(yp, lambda u: 0.15 * math.sin(math.pi * min(1, u * 0.93 + 0.04)) ** 0.8 + 0.004, lambda u, yan=yan: Vector((yan * 0.5, 0, 1)), kavis=0.3, m=4, ton=0.6 - 0.1 * j, evre=random.random(), r0=0.1))
ob = w.kur("kanat")
alfa(ob, lambda p: (p.y + 1.0) / (L + 2))

# ---------------------------------------------------------------- 5) uç: rüzgârın dışa savurduğu ince alevler (selin ucunda, yelpaze)
uc = Yap()
for k in range(12):
    a = (k / 11 * 2 - 1) * 1.1
    p0 = Vector((math.sin(a) * 6.0, L - 1.0 + random.uniform(-1, 1), 0.6))
    d = Vector((math.sin(a) * 1.0, math.cos(a) * 0.6, 0.55)).normalized()
    boy = random.uniform(2.0, 3.5)
    pts = [p0 + d * boy * (i / 6) + Vector((0, 0, 0.3 * (i / 6) ** 2)) for i in range(7)]
    uc.ekle(tup(pts, lambda u: (0.22 * (1 - u) ** 0.8 + 0.006, 0.15 * (1 - u) ** 0.8 + 0.006), m=5, bas=0.45, ton=0.55))
ob = uc.kur("uc")
alfa(ob, lambda p: 1.0)

# ---------------------------------------------------------------- 6) yağ birikintisi (birim yarıçap, kenarı loblu, ortası hafif kabarık) + yanan diller
g = Yap()
M = 26
merk = g.nokta(Vector((0, 0, 0.05)), 0.0, 0.4, 0.55, (0.5, 0.5))
ara = []; dis = []
for j in range(M):
    a = j / M * math.tau
    r = 1.0 + 0.2 * math.sin(a * 4 + 0.6) + 0.1 * math.sin(a * 9)
    ara.append(g.nokta(Vector((math.cos(a) * r * 0.55, math.sin(a) * r * 0.55, 0.045)), 0.3, 0.4, 0.5, (0.5 + 0.27 * math.cos(a), 0.5 + 0.27 * math.sin(a))))
    dis.append(g.nokta(Vector((math.cos(a) * r, math.sin(a) * r, 0.01)), 0.6, 0.4, 0.3, (0.5 + 0.5 * math.cos(a), 0.5 + 0.5 * math.sin(a))))
for j in range(M):
    g.F.append((merk, ara[j], ara[(j + 1) % M]))
    g.F.append((ara[j], dis[j], dis[(j + 1) % M], ara[(j + 1) % M]))
g.kur("gol")
a_ = Yap()
for k in range(5):
    a = k / 5 * math.tau + random.uniform(-0.3, 0.3)
    p0 = Vector((math.cos(a) * 0.45, math.sin(a) * 0.45, 0.02))
    boy = random.uniform(0.6, 1.2)
    pts = [p0 + Vector((0.08 * math.sin(i + k), 0.06 * math.cos(i * 1.3), boy * i / 6)) for i in range(7)]
    a_.ekle(tup(pts, lambda u: (0.16 * (1 - u) ** 0.8 + 0.006, 0.16 * (1 - u) ** 0.8 + 0.006), m=6, bas=0.55, ton=0.6))
a_.kur("alevcik")

disa_aktar("futon_gamayu_endan")
if "--onizle" in sys.argv:
    onizle("futon_gamayu_endan", "Y", yerlesim={"yag": (-4, -3, 1.5), "gol": (-6, 6, 0), "alevcik": (-6, 6, 0)},
           acilar=[("ust", (0, 16, 40), (0, 16, 0), 40.0), ("capraz", (-22, -8, 12), (0, 14, 1.5), 34.0), ("arka", (0, -10, 4), (0, 10, 1.5), 26.0)],
           renkler={"kanat": "M"})
