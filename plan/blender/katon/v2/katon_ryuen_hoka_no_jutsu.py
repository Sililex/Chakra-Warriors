# Katon: Ryūen Hōka no Jutsu v2 (Katon rehberi kart 32, palet F + kaynak refs/fx/katon_ryuen_hoka_no_jutsu): öne yayılan uzun burunlu ejder başları.
# Kaynaktaki baş: uzun burun, sırıtan sivri dişler, yukarı kıvrık diş / boynuz, yuvarlak parlak göz, arkaya savrulan sivri alev yelesi.
# Parçalar ayrı (çözülme sırası: çene → üst baş → yele → boynuz son): ust, cene, ic (karanlık çene boşluğu), dis, goz, yele, boynuz.
# kaynak = aynı sıcak kaynaktan ayrılan kısa boyunlar (ağızda), patla = temasta yıldız gibi açılan diller. 5 baş 6.000 üçgeni paylaşır.
# Çıkış: godot/data/fx_katon_ryuen_hoka_no_jutsu.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v2_kit import *
from yanik_doku import yanik, onizle2 as onizle

basla(32)


def ss(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def loft(y0, y1, kesit, n=10, m=12, ton=lambda u, th: 0.6, rr=lambda u: 0.1 + 0.3 * u, evre=0.3):
    """Y boyunca halkalar (u=0 y0 önde): kesit(u) -> (rx, z_alt, z_ust); iki ucu kapalı"""
    y = Yap()
    hal = []
    for i in range(n + 1):
        u = i / n
        yy = y0 + (y1 - y0) * u
        rx, za, zu = kesit(u)
        zc = (za + zu) / 2; rz = (zu - za) / 2
        hk = []
        for j in range(m):
            th = j / m * math.tau
            p = Vector((math.cos(th) * rx, yy, zc + math.sin(th) * rz))
            p += Vector((noise.noise(p * 3 + Vector((evre, 0, 0))), 0, noise.noise(p * 3 + Vector((0, 2, evre))))) * 0.025
            hk.append(y.nokta(p, rr(u), evre, ton(u, th), (u, j / m)))
        hal.append(hk)
    for i in range(n):
        for j in range(m):
            y.F.append((hal[i][j], hal[i][(j + 1) % m], hal[i + 1][(j + 1) % m], hal[i + 1][j]))
    on = y.nokta(Vector((0, y0 + 0.03, (kesit(0)[1] + kesit(0)[2]) / 2)), rr(0), evre, ton(0, 0), (0, .5))
    ar = y.nokta(Vector((0, y1 - 0.03, (kesit(1)[1] + kesit(1)[2]) / 2)), rr(1), evre, ton(1, 0), (1, .5))
    for j in range(m):
        y.F.append((hal[0][(j + 1) % m], hal[0][j], on))
        y.F.append((hal[n][j], hal[n][(j + 1) % m], ar))
    return y


# ---------------------------------------------------------------- 1) üst baş: uzun burun (önde dar, alçak) → arkada yükselen kafatası
def ust_k(u):
    return (0.1 + 0.34 * ss(0.0, 0.75, u), 0.02, 0.1 + 0.42 * ss(0.05, 0.85, u) ** 0.9)
loft(0.9, -0.55, ust_k, n=9, m=10, ton=lambda u, th: 0.62 + 0.25 * math.sin(th) * (1 - u), rr=lambda u: 0.05 + 0.3 * u, evre=0.2).kur("ust")

# ---------------------------------------------------------------- 2) alt çene: üst başın altında, arada ağız boşluğu
def cene_k(u):
    return (0.08 + 0.26 * ss(0.0, 0.8, u), -0.12 - 0.08 - 0.12 * u, -0.1)
loft(0.78, -0.35, cene_k, n=8, m=10, ton=lambda u, th: 0.5, rr=lambda u: 0.05 + 0.25 * u, evre=0.5).kur("cene")

# ---------------------------------------------------------------- 3) karanlık çene boşluğu (ağız içi; en koyu bant)
loft(0.7, -0.3, lambda u: (0.07 + 0.2 * u, -0.1, 0.03), n=4, m=8, ton=lambda u, th: 0.0, rr=lambda u: 0.3, evre=0.7).kur("ic")

# ---------------------------------------------------------------- 4) dişler: üstte aşağı, altta yukarı sivri; önde yukarı kıvrık uzun diş (kaynakta)
d = Yap()
for s in (-1, 1):
    for i in range(5):
        u = 0.12 + i * 0.13
        yy = 0.9 + (-0.55 - 0.9) * u * 0.62
        rx = ust_k(u * 0.62)[0] * 0.85
        L_ = 0.13 if i else 0.2
        pts = [Vector((s * rx, yy, 0.03 - L_ * v)) for v in (0, 0.5, 1)]
        d.ekle(tup(pts, lambda v: (0.035 * (1 - v) + 0.003, 0.035 * (1 - v) + 0.003), m=3, bas=0.7, ton=1.0, kapa_bas=False))
    for i in range(4):
        yy = 0.7 - i * 0.17
        rx = cene_k(i * 0.17)[0] * 0.85
        pts = [Vector((s * rx, yy, -0.12 + 0.11 * v)) for v in (0, 0.5, 1)]
        d.ekle(tup(pts, lambda v: (0.03 * (1 - v) + 0.003, 0.03 * (1 - v) + 0.003), m=3, bas=0.7, ton=1.0, kapa_bas=False))
    # alt çeneden yukarı kıvrılan uzun diş (kaynaktaki sivri diş)
    pts = [Vector((s * 0.12, 0.62 - 0.05 * v, -0.15 + 0.42 * v + 0.05 * v * v)) for v in [k / 4 for k in range(5)]]
    d.ekle(tup(pts, lambda v: (0.05 * (1 - v) + 0.004, 0.05 * (1 - v) + 0.004), m=5, bas=0.7, ton=0.95))
d.kur("dis")

# ---------------------------------------------------------------- 5) gözler: yanlarda, kafatasının dışına taşan yuvarlak parlak badem (önden de okunur)
g = Yap()
for s in (-1, 1):
    u = 0.36
    yy = 0.9 + (-0.55 - 0.9) * u
    rx = ust_k(u)[0]
    # göz akı: kafatası yanından dışa ve öne taşan parlak badem
    pts = [Vector((s * (rx + 0.03 + 0.02 * math.sin(v * math.pi)), yy + 0.13 - 0.26 * v, 0.3 + 0.04 * math.sin(v * math.pi))) for v in [k / 5 for k in range(6)]]
    g.ekle(tup(pts, lambda v: (0.1 * math.sin(math.pi * min(1, v * 0.86 + 0.07)) + 0.012, 0.1 * math.sin(math.pi * min(1, v * 0.86 + 0.07)) + 0.012), m=6, bas=0.75, ton=1.0))
    # bebek: en koyu bant, gözün önünde küçük nokta
    pts = [Vector((s * (rx + 0.1), yy + 0.05 - 0.08 * v, 0.31)) for v in (0, 0.5, 1)]
    g.ekle(tup(pts, lambda v: (0.035, 0.035), m=5, bas=0.9, ton=0.0))
g.kur("goz")

# ---------------------------------------------------------------- 6) yele: kafatasının arkasından geriye ve yukarı savrulan sivri diller
y = Yap()
for k in range(6):
    a = math.radians(-60 + k * 24 + random.uniform(-6, 6))   # üstte ve iki yanda (alt boş)
    p0 = Vector((math.sin(a) * 0.38, -0.4 + random.uniform(-0.08, 0.08), 0.28 + math.cos(a) * 0.3))
    yon = Vector((math.sin(a) * 0.5, -1.0, 0.35 + math.cos(a) * 0.4)).normalized()
    boy = random.uniform(1.0, 1.7) * (1.2 if abs(k - 2.5) < 1.5 else 1.0)
    ev = random.random()
    pts = []
    for i in range(8):
        u = i / 7
        pts.append(p0 + yon * boy * u + Vector((0, 0, 0.25 * u * u)) + Vector((0.1 * math.sin(u * 5 + ev * 6), 0, 0.08 * math.cos(u * 4 + ev * 5))) * u)
    kal = random.uniform(0.15, 0.22)
    y.ekle(tup(pts, lambda u, kal=kal: (kal * (1 - u) ** 0.8 + 0.008, kal * 0.7 * (1 - u) ** 0.8 + 0.008), m=4, bas=0.6, ton=random.uniform(0.45, 0.6), evre=ev))
y.kur("yele")

# ---------------------------------------------------------------- 7) boynuzlar: kafatası üstünden geriye kıvrılan iki sivri boynuz (en son söner)
b = Yap()
for s in (-1, 1):
    p0 = Vector((s * 0.2, -0.15, 0.48))
    pts = [p0 + Vector((s * 0.1 * v, -0.55 * v, 0.42 * v - 0.18 * v ** 2.5)) for v in [i / 6 for i in range(7)]]
    b.ekle(tup(pts, lambda v: (0.08 * (1 - v) ** 0.9 + 0.005, 0.08 * (1 - v) ** 0.9 + 0.005), m=5, bas=0.9, ton=0.9))
b.kur("boynuz")

# ---------------------------------------------------------------- 8) kaynak: tek sıcak kökten yelpaze gibi ayrılan beş kısa boyun (ağızda)
kk = Yap()
for k in range(5):
    yon = Vector(((k - 2) * 0.35, 1.0, 0.3 + 0.1 * abs(k - 2))).normalized()
    pts = [yon * 0.7 * (i / 6) + Vector((0, 0, 0.05 * math.sin(i))) for i in range(7)]
    kk.ekle(tup(pts, lambda u: (0.1 + 0.06 * u, 0.1 + 0.06 * u), m=6, bas=0.8, ton=0.85, kapa_bas=True))
kk.kur("kaynak")

# ---------------------------------------------------------------- 9) temas: yıldız gibi açılan diller (her yöne, yarıçap ~1)
p = Yap()
for k in range(8):
    z = -0.6 + 1.5 * k / 7
    a = k * 2.4
    yon = Vector((math.cos(a) * math.sqrt(max(0, 1 - z * z)), math.sin(a) * math.sqrt(max(0, 1 - z * z)), z)).normalized()
    pts = egri(Vector((0, 0, 0)), yon, random.uniform(0.8, 1.2), 0.0, n=7, dalga=0.3, evre=random.random())
    p.ekle(tup(pts, lambda u: (0.2 * (1 - u) ** 0.8 + 0.01, 0.2 * (1 - u) ** 0.8 + 0.01), m=5, bas=0.6, ton=0.65))
p.kur("patla")

disa_aktar("katon_ryuen_hoka_no_jutsu", {"yanik": yanik(256, 2.3)})
if "--onizle" in sys.argv:
    onizle("katon_ryuen_hoka_no_jutsu", "F", yerlesim={"kaynak": (4, 0, 0), "patla": (6.5, 0, 0)},
           acilar=[("yan", (-6, 0, 0.3), (0, 0, 0.2), 4.5), ("on", (2.5, 7, 1.2), (2.5, 0, 0.1), 9.0), ("capraz", (-3.5, 3.5, 2.0), (0, 0, 0.1), 4.0)])
