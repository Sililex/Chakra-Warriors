# Katon Renkei: Karura v2 (Katon rehberi kart 47, palet F): iki akıştan şekillenen çengelli gagalı büyük ateş kuşu.
# Eksen: +Y kuşun önü (Godot -Z), +Z yukarı. Kanat parçaları kendi ekleminde (0,0,0) başlar, +X'e uzanır (sol kanat Godot'ta aynalanır):
#   govde (göğüs kütlesi + boyun + baş + çengelli gaga + geriye savrulan tepelik), kanat_kol (omuz→dirsek, arkasında ikincil tüyler),
#   kanat_on (dirsek→bilek, tüyler), kanat_tuy (bilekten açılan ayrı uzun telekler), kuyruk (yelpaze kuyruk, üstten okunur),
#   jet (ağızdan çıkan, burularak göğüste birleşen iki üfleme akışı; boy 1), tuy (çarpmada ayrılan tüy biçimli kıvılcım),
#   halka (yere yayılan alçak alev halkası), yanik dokusu. Eklem yerleri Godot betiğinde (OMUZ, DIRSEK, BILEK, KUYRUK).
# Çıkış: godot/data/fx_katon_karura.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v2_kit import *

ID = "katon_karura"
basla(47)


def kaydir(y, d):
    y.V = [v + d for v in y.V]
    return y


def tuy_yolu(p0, yon, boy, kiv=0.25, n=8, kalk=0.08):
    """tüy: yönde uzanır, ucu geriye (-Y) ve hafif yukarı kıvrılır"""
    pts = []
    for i in range(n):
        u = i / (n - 1)
        d = (yon * (1 - u * kiv) + Vector((0, -1, 0)) * u * kiv).normalized()
        pts.append(Vector(p0) if i == 0 else pts[-1] + d * boy / (n - 1) + Vector((0, 0, kalk * u * boy / (n - 1) * 3)))
    return pts


def yassi(w, uc=0.006):
    """kanat düzleminde geniş, dikeyde ince tüy kesiti"""
    return lambda u: (0.012 * (1 - u) + 0.003, w * (1 - u) ** 0.75 + uc)


# ---------------------------------------------------------------- 1) gövde: göğüs kütlesi + boyun + baş + çengelli gaga + tepelik
g = kutle("govde", 0.5, -0.55, 0.27, 0.62, loblar=5, kivrim=7, lob_guc=0.2, kiv_guc=0.05, gurultu=0.06, basik=0.75, evre=0.2, m=16, n=12)
boyun = [Vector((0, 0.38, 0.05)), Vector((0, 0.5, 0.11)), Vector((0, 0.62, 0.17)), Vector((0, 0.72, 0.2))]
g.ekle(tup(boyun, lambda u: (0.13 - 0.05 * u, 0.12 - 0.05 * u), m=10, ton=0.7, evre=0.4))
bas = kaydir(kutle("bas", 0.16, -0.12, 0.1, 0.78, loblar=3, kivrim=5, lob_guc=0.15, kiv_guc=0.04, gurultu=0.03, basik=0.8, evre=0.6, m=12, n=8), Vector((0, 0.82, 0.22)))
g.ekle(bas)
gaga = [Vector((0, 0.95, 0.235)), Vector((0, 1.03, 0.235)), Vector((0, 1.1, 0.22)), Vector((0, 1.15, 0.19)), Vector((0, 1.17, 0.15)), Vector((0, 1.155, 0.105))]
g.ekle(tup(gaga, lambda u: (0.045 * (1 - u) ** 0.8 + 0.004, 0.038 * (1 - u) ** 0.8 + 0.004), m=8, ton=1.0, evre=0.1))   # çengel aşağı döner
alt_gaga = [Vector((0, 0.95, 0.2)), Vector((0, 1.03, 0.19)), Vector((0, 1.08, 0.175))]
g.ekle(tup(alt_gaga, lambda u: (0.025 * (1 - u) + 0.003, 0.022 * (1 - u) + 0.003), m=6, ton=0.9))
for k in range(3):   # tepelik: başın arkasından geriye ve yukarı savrulan alev dilleri
    yol = egri(Vector((0.03 * (k - 1), 0.78, 0.29)), Vector((0.12 * (k - 1), -0.6, 0.8)).normalized(), 0.32 - 0.05 * abs(k - 1), 1.8, n=7, dalga=0.3, evre=k * 0.3)
    g.ekle(tup(yol, lambda u: (0.035 * (1 - u) + 0.003, 0.025 * (1 - u) + 0.003), m=6, ton=0.55))
for k in range(4):   # göğüste birleşen iki akışın izi: göğüs üstünde burulan iki kalın dil
    s = 1 if k % 2 else -1
    yol = [Vector((s * 0.1 * math.cos(u * 4 + k), 0.45 - 0.7 * u, -0.05 + 0.1 * math.sin(u * 4 + k))) for u in [i / 8 for i in range(9)]]
    g.ekle(tup(yol, lambda u: (0.06 * (1 - u) + 0.01, 0.05 * (1 - u) + 0.01), m=6, ton=0.85, evre=k * 0.2))
g.kur("govde")

# ---------------------------------------------------------------- 2) kanat kolu: omuz → dirsek (0.5), arkada ikincil tüyler
kk = Yap()
kemik = [Vector((0.5 * u, 0.02 * math.sin(u * math.pi), 0.06 * math.sin(u * math.pi))) for u in [i / 7 for i in range(8)]]
kk.ekle(tup(kemik, lambda u: (0.06 - 0.02 * u, 0.07 - 0.02 * u), m=8, ton=0.75, evre=0.1))
for i in range(6):
    x = 0.05 + i * 0.085
    yol = tuy_yolu((x, 0.0, 0.03), Vector((0.25 + i * 0.05, -1, 0)).normalized(), 0.42 + 0.03 * math.sin(i * 2), kiv=0.15)
    kk.ekle(tup(yol, yassi(0.055), m=6, ton=0.55, evre=random.random()))
kk.kur("kanat_kol")

# ---------------------------------------------------------------- 3) kanat önü: dirsek → bilek (0.42), tüyler daha dışa açık
ko = Yap()
kemik = [Vector((0.42 * u, 0.03 * math.sin(u * math.pi), 0.03 * math.sin(u * math.pi))) for u in [i / 6 for i in range(7)]]
ko.ekle(tup(kemik, lambda u: (0.045 - 0.015 * u, 0.05 - 0.015 * u), m=8, ton=0.75, evre=0.3))
for i in range(5):
    x = 0.04 + i * 0.085
    yol = tuy_yolu((x, 0.0, 0.02), Vector((0.45 + i * 0.12, -1, 0)).normalized(), 0.4 + 0.04 * i, kiv=0.2)
    ko.ekle(tup(yol, yassi(0.05), m=6, ton=0.55, evre=random.random()))
ko.kur("kanat_on")

# ---------------------------------------------------------------- 4) ayrı uzun telekler: bilekten parmak gibi açılır
kt = Yap()
for i in range(5):
    a = math.radians(20 - i * 24)                 # dışa (+X) → geriye (-Y)
    yon = Vector((math.cos(a), math.sin(a), 0))
    boy = [0.72, 0.78, 0.74, 0.64, 0.55][i]
    yol = tuy_yolu((0.0, -0.01 * i, 0.0), yon, boy, kiv=0.3, kalk=0.12)
    kt.ekle(tup(yol, yassi(0.05, 0.004), m=6, ton=0.6 - 0.04 * i, evre=random.random()))
kt.kur("kanat_tuy")

# ---------------------------------------------------------------- 5) yelpaze kuyruk: 7 tüy geriye açılır, uçları yukarı kıvrık
ky = Yap()
for i in range(7):
    a = math.radians(-90 + (i - 3) * 15)
    yon = Vector((math.cos(a), math.sin(a), 0.05))
    boy = 0.75 + 0.15 * (1 - abs(i - 3) / 3)
    yol = tuy_yolu((0, 0, 0), yon.normalized(), boy, kiv=0.0, kalk=0.15)
    ky.ekle(tup(yol, yassi(0.06, 0.005), m=6, ton=0.5, evre=random.random()))
ky.kur("kuyruk")

# ---------------------------------------------------------------- 6) jet: ağızdan çıkan iki üfleme akışı (boy 1, +Y), burularak uçta birleşir
jt = Yap()
for s in (0, math.pi):
    pts = []
    for i in range(16):
        u = i / 15
        rr = 0.07 * (1 - u) ** 0.7
        a = s + u * math.tau * 1.3
        pts.append(Vector((math.cos(a) * rr, u, math.sin(a) * rr)))
    jt.ekle(tup(pts, lambda u: (0.035 + 0.06 * u, 0.035 + 0.06 * u), m=7, ton=0.85, evre=s * 0.1))
jt.kur("jet")

# ---------------------------------------------------------------- 7) tüy biçimli kıvılcım (çarpmada ayrılan)
yol = tuy_yolu((0, 0, 0), Vector((0, 1, 0)), 0.32, kiv=-0.4, kalk=0.1)
tup(yol, lambda u: (0.01 * (1 - u) + 0.002, 0.045 * math.sin(math.pi * min(1, u * 1.3 + 0.1)) + 0.004), m=5, ton=0.7).kur("tuy")

# ---------------------------------------------------------------- 8) yer halkası: yatay yayılan alçak alev, dışa yatık sivri diller (yarıçap 1)
random.seed(4708)
h = Yap()
N = 10
for k in range(N):
    a = k / N * math.tau + random.uniform(-0.1, 0.1)
    p0 = Vector((math.cos(a) * 0.7, math.sin(a) * 0.7, 0.0))
    pts = []
    boy = random.uniform(0.35, 0.7)
    for i in range(6):
        u = i / 5
        pts.append(p0 + Vector((math.cos(a), math.sin(a), 0)) * 0.45 * u + Vector((0, 0, boy * u ** 1.4)))
    h.ekle(tup(pts, lambda u: (0.17 * (1 - u) ** 0.8 + 0.006, 0.12 * (1 - u) ** 0.8 + 0.006), m=6, bas=1.0, ton=0.5))
cember = [Vector((math.cos(i / 28 * math.tau) * 0.8, math.sin(i / 28 * math.tau) * 0.8, 0.04)) for i in range(30)]
h.ekle(tup(cember, lambda u: (0.16, 0.08), m=5, ton=0.6))
h.kur("halka")

# ---------------------------------------------------------------- yanık izi: iki kanat açıklığında yayvan kavruk leke
S = 256
px = [0.0] * (S * S * 4)
for yy in range(S):
    for xx in range(S):
        x = xx / S * 2 - 1; z = yy / S * 2 - 1
        r = math.hypot(x * 0.8, z * 1.15)
        a = math.atan2(z, x)
        sinir = 0.75 + 0.14 * noise.noise(Vector((math.cos(a) * 2.0, math.sin(a) * 2.0, 4.1))) + 0.08 * math.sin(a * 6)
        n2 = noise.noise(Vector((x * 5, z * 5, 2.2)))
        i = (yy * S + xx) * 4
        if r < sinir + 0.05 * n2:
            k = r / sinir
            ton = 0.05 if k < 0.5 + 0.15 * n2 else (0.11 if k < 0.85 else 0.19)
            px[i:i + 4] = [ton * 1.25, ton * 0.85, ton * 0.6, 0.92 if k < 0.85 else 0.7]
        elif r < sinir + 0.12 and n2 > 0.1:
            px[i:i + 4] = [0.22, 0.15, 0.1, 0.55]
disa_aktar(ID, {"yanik": (S, px)})
if "--onizle" in sys.argv:
    OM = Vector((0.17, 0.15, 0.1))
    bpy.data.objects["kanat_kol"].location = OM
    bpy.data.objects["kanat_on"].location = OM + Vector((0.5, 0, 0))
    bpy.data.objects["kanat_tuy"].location = OM + Vector((0.92, 0, 0))
    for ad, d in (("kanat_kol", 0), ("kanat_on", 0.5), ("kanat_tuy", 0.92)):
        o = bpy.data.objects[ad].copy()
        bpy.context.scene.collection.objects.link(o)
        o.scale = (-1, 1, 1)
        o.location = Vector((-OM.x - d, OM.y, OM.z))
    bpy.data.objects["kuyruk"].location = (0, -0.5, 0.0)
    onizle(ID, "F", yerlesim={"jet": (2.8, -1.0, 0), "tuy": (2.6, 0.8, 0), "halka": (4.2, 0, 0)},
           acilar=[("ust", (1.2, 0, 12), (1.2, 0, 0), 6.5), ("capraz", (-3, 3.5, 2.2), (0, 0, 0), 4.5), ("on", (0, 5, 0.6), (0, 0, 0.1), 3.6)])
