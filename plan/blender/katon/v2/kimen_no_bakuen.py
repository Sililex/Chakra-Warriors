# Kimen no Bakuen v2 (Katon rehberi kart 23, 2026-12-22): rüzgâr kabuğunun büyüttüğü içbükey ateş maskesi.
# Sırttan iki maske çıkar (iplikle bağlı); soldaki kızıl kütleyi, sağdaki gri hava kemerlerini tükürür. Kemerler kütleyi sıkıştırır;
# hedefte kütle bir an iki oyuk + ortada sivri sırtlı bir yüze açılır, kemer kırılınca alev iki yana taşar, hafif kül kalır.
# Rüzgâr yalnız dış çizgide (ince kemer şeritleri), içi dolu hava kütlesi yok. Çıkış: godot/data/fx_kimen_no_bakuen.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v2_kit import *
from firca_kit import darbe

basla(23)

# ---------------------------------------------------------------- 1) uçan kızıl kütle (önü basık, arkası loblu), Ø ~1.1
k = kutle("kutle", 0.55, -0.75, 0.55, 0.62, loblar=5, kivrim=7, lob_guc=0.3, kiv_guc=0.07, gurultu=0.1, evre=0.2, m=16, n=12)
for i in range(5):   # geriye savrulan kısa diller
    a = i / 5 * math.tau + random.uniform(-0.3, 0.3)
    p0 = Vector((math.cos(a) * 0.42, -0.2, math.sin(a) * 0.4))
    yol = egri(p0, Vector((math.cos(a) * 0.5, -0.2, math.sin(a) * 0.5)).normalized(), random.uniform(0.5, 0.9), 3.0, n=6, dalga=0.3, evre=random.random())
    k.ekle(tup(yol, lambda u: (0.15 * (1 - u) ** 0.9 + 0.01, 0.15 * (1 - u) ** 0.9 + 0.01), m=5, bas=0.5, ton=0.45))
k.kur("kutle")

# ---------------------------------------------------------------- 2) hava kemerleri: kütleyi saran 3 ince gri şerit (yarım halka, yan açık)
km = Yap()
for i in range(3):
    ev = random.random()
    don = i / 3 * math.pi + random.uniform(-0.2, 0.2)
    R = 0.78 + 0.08 * i
    pts = []
    for j in range(15):
        u = j / 14
        a = -math.pi * 0.62 + u * math.pi * 1.24       # açık yay: önden arkaya sarılır
        y = math.cos(a) * R * 0.9 - 0.15
        r = math.sin(a) * R
        pts.append(Vector((math.cos(don) * r, y, math.sin(don) * r)) + Vector((0, 0, 0.04 * math.sin(u * 9 + ev * 6))))
    km.ekle(darbe(pts, lambda u: 0.035 * math.sin(math.pi * min(1, max(0.0, u))) ** 0.8 + 0.003, lambda u, don=don: Vector((-math.sin(don), 0.3, math.cos(don))), kavis=0.2, m=3, ton=0.6, evre=ev, r0=0.1))
km.kur("kemer")

# ---------------------------------------------------------------- 3) yüz: içbükey ateş maskesi (-Y = yapana bakar). 2 m genişlik, oyuk gözler, sivri sırt
y = Yap()
NX, NZ = 22, 24
W, H0, H1 = 1.05, -1.0, 1.15
izgara = {}
def yuz_p(x, z):
    # yüz kabuğu derinliği: dışa doğru geriye kıvrılan içbükey kalkan (ön yüz -Y)
    e = (x / W) ** 2 + ((z - 0.07) / 1.08) ** 2
    d = -0.55 + 0.5 * e                                   # ortası yapana doğru (ince kabuk)
    for sx in (-1, 1):                                     # iki göz oyuğu (+Y'ye çöker)
        g = ((x - sx * 0.4) / 0.24) ** 2 + ((z - 0.3) / 0.17) ** 2
        d += 0.5 * math.exp(-g * 1.6)
    s = math.exp(-(x / 0.09) ** 2) * (1.0 if -0.35 < z < 0.45 else 0.0) * (1 - abs(z - 0.05) / 0.45)
    d -= 0.38 * max(0.0, s)                               # orta sivri sırt (öne çıkar)
    ag = math.exp(-((x / 0.36) ** 2 + ((z + 0.5) / 0.1) ** 2) * 1.4)
    d += 0.25 * ag                                         # ağız yarığı (sığ)
    return Vector((x, d + 0.05 * noise.noise(Vector((x * 3, z * 3, 0.4))), z)), e
ev = 0.37
NR, NA = 14, 44
halk = []
merkez = y.nokta(yuz_p(0.0, 0.07)[0], 0.0, ev, 0.7, (0.0, 0.5))
for i in range(1, NR + 1):
    rr = i / NR
    hk = []
    for j in range(NA):
        a = j / NA * math.tau
        sinir = 1.0 + 0.08 * math.sin(a * 9 + 1.3) + 0.05 * noise.noise(Vector((math.cos(a) * 2, math.sin(a) * 2, 0.7)))
        x = math.cos(a) * W * rr * sinir
        z = math.sin(a) * 1.08 * rr * sinir + 0.07
        p, e = yuz_p(x, z)
        g_oyuk = max(math.exp(-(((x - 0.4) / 0.24) ** 2 + ((z - 0.3) / 0.17) ** 2) * 1.6), math.exp(-(((x + 0.4) / 0.24) ** 2 + ((z - 0.3) / 0.17) ** 2) * 1.6))
        sirt = math.exp(-(x / 0.09) ** 2) * (1.0 if -0.35 < z < 0.45 else 0.0)
        ag = math.exp(-((x / 0.36) ** 2 + ((z + 0.5) / 0.1) ** 2) * 1.4)
        ton = 0.74 - 0.75 * g_oyuk - 0.45 * ag + 0.3 * sirt - 0.2 * rr ** 2
        hk.append(y.nokta(p, min(1.0, rr ** 2.2), ev, ton, (rr, j / NA)))
    halk.append(hk)
for j in range(NA):
    y.F.append((merkez, halk[0][(j + 1) % NA], halk[0][j]))
for i in range(NR - 1):
    for j in range(NA):
        y.F.append((halk[i][j], halk[i][(j + 1) % NA], halk[i + 1][(j + 1) % NA], halk[i + 1][j]))
# kenardan dışa-geriye kıvrılan alev dilleri (maskenin yırtık çerçevesi)
for i in range(14):
    a = i / 14 * math.tau + random.uniform(-0.12, 0.12)
    p0 = Vector((math.cos(a) * W * 0.92, -0.05, math.sin(a) * 1.0 + 0.07))
    yon = Vector((math.cos(a) * 0.8, 0.45, math.sin(a) * 0.8 + 0.25)).normalized()
    yol = [p0 + yon * (0.9 * t / 6) + Vector((0, 0.12 * (t / 6) ** 2, 0.25 * (t / 6) ** 2)) for t in range(7)]
    kal = random.uniform(0.13, 0.2)
    y.ekle(tup(yol, lambda u, kal=kal: (kal * (1 - u) ** 0.8 + 0.008, kal * 0.7 * (1 - u) ** 0.8 + 0.008), m=5, bas=0.6, ton=0.4, dondur=0.6))
y.kur("yuz")

# ---------------------------------------------------------------- 4) yana taşma lobu (+X'e akar, aşağı sarkar); Godot'ta öbür yan ayna
t = Yap()
for i in range(4):
    ev = random.random()
    z0 = random.uniform(-0.5, 0.6)
    pts = [Vector((0.2 + 1.7 * u, 0.15 * math.sin(u * 4 + ev * 5), z0 * (1 - u) - 0.65 * u ** 1.8 + 0.15 * math.sin(u * 5 + i))) for u in (j / 9 for j in range(10))]
    gen = random.uniform(0.3, 0.42)
    t.ekle(tup(pts, lambda u, gen=gen: (gen * (1 - u) ** 0.7 + 0.01, gen * 0.75 * (1 - u) ** 0.7 + 0.01), m=7, bas=0.7, ton=0.55 - 0.08 * i, evre=ev, dondur=1.2))
for i in range(4):   # yukarı kıvrılan uç diller
    p0 = Vector((random.uniform(0.9, 1.7), 0, random.uniform(-0.6, 0.2)))
    yol = egri(p0, Vector((0.6, 0, 0.8)).normalized(), random.uniform(0.4, 0.7), 0.4, n=6, evre=random.random())
    t.ekle(tup(yol, lambda u: (0.12 * (1 - u) + 0.008, 0.12 * (1 - u) + 0.008), m=5, bas=0.6, ton=0.4))
t.kur("tasma")

# ---------------------------------------------------------------- 5) kül pulları (keskin kenarlı yassı parçalar, altı koyu üstü açık)
kl = Yap()
for i in range(14):
    c = Vector((random.uniform(-1, 1), random.uniform(-0.6, 0.6), random.uniform(-0.5, 0.9)))
    a = random.uniform(0, math.tau)
    s = random.uniform(0.05, 0.11)
    v = [c + Vector((math.cos(a + k2 * 2.2) * s, math.sin(a + k2 * 2.2) * s * 0.5, (k2 - 1) * s * 0.4)) for k2 in range(3)]
    ids = [kl.nokta(p, 0.0, random.random(), 0.8 if p.z > c.z else 0.3, (0, 0)) for p in v]
    kl.F.append(tuple(ids))
    kl.F.append(tuple(reversed(ids)))
kl.kur("kul")

# ---------------------------------------------------------------- 6) maske (Kakuzu'nun dikişli seramik maskesi) + 7) kara iplik demeti (boy 1, +Y)
m = Yap()
MX, MZ = 10, 12
mg = {}
for i in range(MX + 1):
    for j in range(MZ + 1):
        x = -0.17 + 0.34 * i / MX
        z = -0.21 + 0.42 * j / MZ
        e = (x / 0.17) ** 2 + (z / 0.21) ** 2
        if e > 1.04:
            continue
        d = -0.08 * (1 - e)                                  # öne (+Y) şişkin seramik
        goz = min(((x - sx * 0.07) / 0.045) ** 2 + ((z - 0.05) / 0.022) ** 2 for sx in (-1, 1))
        ag = (x / 0.07) ** 2 + ((z + 0.1) / 0.014) ** 2
        renk = 0.0 if goz < 1 or ag < 1 else (0.25 if abs(x) < 0.006 or abs(z + 0.02) < 0.006 else 1.0)   # göz/ağız yarığı koyu, dikiş çizgisi gri
        mg[(i, j)] = m.nokta(Vector((x, -d + 0.04, z)), 0.0, 0.0, renk, (i / MX, j / MZ))
for i in range(MX):
    for j in range(MZ):
        q = [mg.get((i, j)), mg.get((i + 1, j)), mg.get((i + 1, j + 1)), mg.get((i, j + 1))]
        if all(v is not None for v in q):
            m.F.append(tuple(q))
m.kur("maske")
ip = Yap()
for i in range(5):
    ev = random.random()
    o = Vector((random.uniform(-0.05, 0.05), 0, random.uniform(-0.05, 0.05)))
    pts = [o + Vector((0.04 * math.sin(u * 7 + ev * 9), u, 0.04 * math.cos(u * 6 + ev * 5))) for u in (j / 7 for j in range(8))]
    ip.ekle(tup(pts, lambda u: (0.014, 0.014), m=4, bas=1.0, ton=0.0, evre=ev))
ip.kur("iplik")

# ---------------------------------------------------------------- yanık izi dokusu: iki yana açılan kavruk leke
S = 192
px = [0.0] * (S * S * 4)
for yy_ in range(S):
    for xx in range(S):
        x = xx / S * 2 - 1; z = yy_ / S * 2 - 1
        a = math.atan2(z, x)
        r = math.hypot(x * 0.8, z * 1.25)
        sinir = 0.7 + 0.14 * noise.noise(Vector((math.cos(a) * 1.8, math.sin(a) * 1.8, 2.3))) + 0.06 * math.sin(a * 6)
        n2 = noise.noise(Vector((x * 6, z * 6, 0.9)))
        i = (yy_ * S + xx) * 4
        if r < sinir + 0.05 * n2:
            k2 = r / sinir
            ton = 0.05 if k2 < 0.5 + 0.15 * n2 else (0.12 if k2 < 0.85 else 0.2)
            px[i:i + 4] = [ton * 1.2, ton * 0.85, ton * 0.65, 0.9 if k2 < 0.85 else 0.65]
disa_aktar("kimen_no_bakuen", {"yanik": (S, px)})
if "--onizle" in sys.argv:
    onizle("kimen_no_bakuen", "F", yerlesim={"kutle": (-3, 0, 0), "kemer": (-3, 0, 0), "yuz": (0, 0, 0), "tasma": (1.6, 0, -1.6), "kul": (-3, 0, -2), "maske": (3.2, 0, 1.0), "iplik": (3.2, -1.2, 0.2)},
           renkler={"kemer": "O", "kul": "K", "maske": "O", "iplik": "B"},
           acilar=[("on", (0, -9, 0.3), (0, 0, 0.1), 6.5), ("capraz", (6, -6, 4), (0, 0, 0), 7.0)])
