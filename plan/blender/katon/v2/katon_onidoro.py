# Katon: Onidōrō v2 (Katon rehberi kart 65; kaynak refs/demon_lantern/firephantom2.png, Blood Prison): havada süzülen ateş fenerleri
# oni yüzüne döner. Parçalar (her fener ~800 üçgen; 12 fener büyük saldırı bütçesini LOD ile paylaşır):
#   top      fener: yukarı kıvrılan alev başı (yüz yokken görünen tek şekil)
#   tac      baş çevresinden yükselen alev dilleri / iki yanda boynuz gibi uzun diller
#   ic       maskenin arkasındaki akkor çekirdek: göz ve ağız boşluklarından görünür
#   yuz_ust  maske üstü: alın, çatık kaş sırtları (koyu bant), çekik göz çukurları, üst diş sırası
#   yuz_alt  maske altı: elmacık, sivri çene, alt köpek dişleri (temasta aşağı açılır)
#   goz      iki çekik, parlayan göz (iç köşe aşağıda: öfke)
#   iz       uçarken arkaya akan iki kısa dil
#   sutun    temas: ağızdan doğan dik, burgulu alev sütunu (3.6 m)
#   parca    maskeden yırtılıp kalkan parça
# Eksen: +Y = yüzün baktığı yön (Godot -Z, uçuş yönü), +Z yukarı. Çıkış godot/data/fx_katon_onidoro.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v2_kit import *

basla(65)


def dondur_dik(y):
    """kutle Y boyunca kurulur (arka = -Y); arkayı yukarı (+Z) çevir"""
    y.V = [Vector((v.x, v.z, -v.y)) for v in y.V]
    return y


# ---------------------------------------------------------------- 1) fener başı: önü basık, tepesi loblara ayrılıp sivrilen alev başı
top = dondur_dik(kutle("top", 0.42, -0.62, 0.42, 0.62, loblar=5, kivrim=6, lob_guc=0.3, kiv_guc=0.07, gurultu=0.08, m=10, n=7, basik=0.7, evre=0.2))
top.V = [Vector((v.x * 0.95, v.y * 0.6 - 0.16, v.z)) for v in top.V]
top.kur("top")

# ---------------------------------------------------------------- 2) taç: baş kenarından yükselen diller, iki yanda uzun boynuz dili
t = Yap()
for k, (x, z0, boy, kal, yan) in enumerate([(-0.36, 0.30, 0.95, 0.12, -0.35), (0.36, 0.30, 0.95, 0.12, 0.35), (-0.14, 0.44, 0.55, 0.10, -0.1),
                                           (0.16, 0.44, 0.62, 0.10, 0.12), (-0.46, 0.02, 0.5, 0.09, -0.5), (0.46, 0.02, 0.5, 0.09, 0.5)]):
    ev = random.random()
    pts = []
    for i in range(6):
        u = i / 5
        pts.append(Vector((x + yan * 0.35 * u + 0.05 * math.sin(u * 5 + ev * 6), -0.05 - 0.18 * u, z0 + boy * u)))
    t.ekle(tup(pts, lambda u, kal=kal: (kal * (1 - u) ** 0.8 + 0.006, kal * (1 - u) ** 0.8 + 0.006), m=4, bas=0.55, ton=0.5, evre=ev))
t.kur("tac")

# ---------------------------------------------------------------- 3) akkor çekirdek (maskenin arkasında; boşluklardan görünür)
ic = dondur_dik(kutle("ic", 0.3, -0.3, 0.3, 1.05, loblar=3, kivrim=4, lob_guc=0.1, kiv_guc=0.03, gurultu=0.03, m=10, n=6, basik=0.6, evre=0.5))
ic.V = [Vector((v.x * 1.05, v.y * 0.5 + 0.06, v.z * 1.1 - 0.12)) for v in ic.V]
ic.kur("ic")


# ---------------------------------------------------------------- 4) maske: ön yüzeyi kabarık oni yüzü (ızgara; dış çizgi sivri çeneli)
def gen(z):
    """yüksekliğe göre yarım genişlik: geniş alın / elmacık, aşağıda sivri çene"""
    if z > 0.28:
        return 0.44 * math.sqrt(max(0.0, 1 - ((z - 0.28) / 0.24) ** 2)) + 0.02
    if z > -0.18:
        return 0.44 + 0.04 * math.sin((z + 0.18) / 0.46 * math.pi)
    return 0.44 * (max(0.0, z + 0.72) / 0.54) ** 1.25


def goz_ic(x, z):
    """çekik göz: iç köşe aşağıda (öfke); 0 merkez, 1 kenar"""
    dx, dz = abs(x) - 0.2, z - 0.06
    a = -0.42
    rx = dx * math.cos(a) - dz * math.sin(a)
    rz = dx * math.sin(a) + dz * math.cos(a)
    return math.hypot(rx / 0.13, rz / 0.05)


def kas(x, z):
    """çatık kaş sırtı: gözün üstünde, içe ve aşağı inen kalın bant"""
    dx = abs(x) - 0.2
    zc = 0.17 + 0.16 * dx
    return abs(z - zc) < 0.06 and abs(dx) < 0.17


def derin(x, z):
    w = max(0.05, gen(z))
    q = min(1.0, abs(x) / w)
    d = 0.2 * math.sqrt(max(0.0, 1 - q * q)) + 0.06
    if kas(x, z):
        d += 0.05
    if goz_ic(x, z) < 1.25:
        d -= 0.04
    if abs(x) < 0.05 and -0.1 < z < 0.12:     # burun köprüsü
        d += 0.05 * (1 - abs(x) / 0.05)
    return d


AGIZ_Z = -0.3
NX, NZ = 13, 20
Z0, Z1 = -0.74, 0.52
for parca, zalt, zust in (("yuz_ust", AGIZ_Z, Z1), ("yuz_alt", Z0, AGIZ_Z)):
    y = Yap()
    idx = {}
    nz = max(3, round(NZ * (zust - zalt) / (Z1 - Z0)))
    for j in range(nz + 1):
        z = zalt + (zust - zalt) * j / nz
        w = gen(z)
        for i in range(NX + 1):
            x = (-1 + 2 * i / NX) * max(w, 0.02)
            h = (z - Z0) / (Z1 - Z0)
            g = goz_ic(x, z)
            ton = 0.5 + 0.27 * h
            if kas(x, z):
                ton = 0.12 + 0.27 * h            # koyu kaş bandı
            elif g < 1.35:
                ton = 0.05                        # göz çukuru: en koyu
            elif abs(z - AGIZ_Z) < 0.075 and abs(x) < 0.24:
                ton = 0.08                        # dudak çizgisi
            elif abs(x) > w * 0.86:
                ton = 0.28 + 0.27 * h             # dış kontur koyu
            idx[(i, j)] = y.nokta(Vector((x, derin(x, z), z)), 0.1 + 0.6 * h, 0.3, ton, (h, i / NX))
    for j in range(nz):
        for i in range(NX):
            y.F.append((idx[(i, j)], idx[(i + 1, j)], idx[(i + 1, j + 1)], idx[(i, j + 1)]))
    # dişler: üstte aşağı bakan sıra, altta iki yukarı köpek dişi
    disler = [(-0.15, 0.05), (-0.07, 0.07), (0.0, 0.06), (0.08, 0.07), (0.16, 0.05)] if parca == "yuz_ust" else [(-0.12, 0.11), (0.12, 0.11)]
    for (dx, boy) in disler:
        yon = -1 if parca == "yuz_ust" else 1
        zb = AGIZ_Z + (0.02 if parca == "yuz_ust" else -0.03)
        db = derin(dx, zb) + 0.015
        a = y.nokta(Vector((dx - 0.03, db, zb)), 0.2, 0.3, 0.92, (0.5, 0.0))
        b = y.nokta(Vector((dx + 0.03, db, zb)), 0.2, 0.3, 0.92, (0.5, 1.0))
        c = y.nokta(Vector((dx, db + 0.02, zb + yon * boy)), 0.2, 0.3, 1.0, (0.6, 0.5))
        d = y.nokta(Vector((dx, db - 0.03, zb)), 0.2, 0.3, 0.8, (0.5, 0.5))
        y.F += [(a, b, c), (b, d, c), (d, a, c)]
    y.kur(parca)

# ---------------------------------------------------------------- 5) gözler: çekik, öne çıkık parlak badem
gz = Yap()
for s in (-1, 1):
    m = 8
    mer = gz.nokta(Vector((s * 0.2, derin(s * 0.2, 0.06) + 0.02, 0.06)), 0.0, 0.6, 1.25, (0.5, 0.5))
    hal = []
    for k in range(m):
        a = k / m * math.tau
        rx, rz = 0.12 * math.cos(a), 0.035 * math.sin(a) * (1.0 + 0.4 * math.cos(a) * s)
        an = 0.42 * s
        x = s * 0.2 + rx * math.cos(an) - rz * math.sin(an)
        z = 0.06 + rx * math.sin(an) + rz * math.cos(an)
        hal.append(gz.nokta(Vector((x, derin(x, z) + 0.012, z)), 0.0, 0.6, 1.0, (0.5, k / m)))
    for k in range(m):
        gz.F.append((hal[k], hal[(k + 1) % m], mer))
gz.kur("goz")

# ---------------------------------------------------------------- 6) uçuş izi: başın arkasından (−Y) akan iki kısa dil
iz = Yap()
for k in range(2):
    ev = random.random()
    s = -1 if k == 0 else 1
    pts = [Vector((s * (0.12 + 0.06 * u) + 0.08 * math.sin(u * 6 + ev * 5) * u, -0.25 - 1.4 * u, 0.1 + 0.25 * u + 0.08 * math.cos(u * 5 + ev) * u)) for u in [i / 6 for i in range(7)]]
    iz.ekle(tup(pts, lambda u: (0.2 * (1 - u) ** 1.1 + 0.006, 0.2 * (1 - u) ** 1.1 + 0.006), m=5, bas=0.45, ton=0.4, evre=ev, dondur=1.5))
iz.kur("iz")

# ---------------------------------------------------------------- 7) temas sütunu: dik, burgulu, tepesi dillere ayrılan alev (taban Ø ~1.3, boy 3.6)
random.seed(651)
st = Yap()
for k in range(5):
    a0 = k / 5 * math.tau + random.uniform(-0.2, 0.2)
    ev = random.random()
    boy = random.uniform(2.9, 3.7)
    pts = []
    for i in range(10):
        u = i / 9
        a = a0 + u * 2.2                       # burgu
        r = 0.42 * (1 - u) ** 0.6 + 0.05
        pts.append(Vector((math.cos(a) * r, math.sin(a) * r, boy * u)))
    st.ekle(tup(pts, lambda u: (0.38 * (1 - u) ** 0.75 + 0.01, 0.38 * (1 - u) ** 0.75 + 0.01), m=6, bas=0.6, ton=0.62 if k % 2 else 0.45, evre=ev, dondur=1.2))
for k in range(4):   # tabanda dışa kıvrılan kısa diller
    a = k / 4 * math.tau + 0.4
    p0 = Vector((math.cos(a) * 0.3, math.sin(a) * 0.3, 0.05))
    pts = [p0 + Vector((math.cos(a) * 0.6 * u, math.sin(a) * 0.6 * u, 0.9 * u ** 1.6)) for u in [i / 6 for i in range(7)]]
    st.ekle(tup(pts, lambda u: (0.2 * (1 - u) ** 0.8 + 0.006, 0.2 * (1 - u) ** 0.8 + 0.006), m=5, bas=0.5, ton=0.5))
st.kur("sutun")

# ---------------------------------------------------------------- 8) yırtılan maske parçası (kesik kenarlı yassı pul)
pc = Yap()
pts = [Vector((0.05 * math.sin(i), 0.0, 0.3 * i / 5)) for i in range(6)]
pc.ekle(tup(pts, lambda u: (0.14 * (1 - u) ** 0.6 + 0.01, 0.03), m=5, bas=1.0, ton=0.4))
pc.kur("parca")

# ---------------------------------------------------------------- yanık izi dokusu: ortası kömür, dışa sivri alev izi çatlakları
S = 192
px = [0.0] * (S * S * 4)
for yy_ in range(S):
    for xx in range(S):
        x = xx / S * 2 - 1; z = yy_ / S * 2 - 1
        r = math.hypot(x, z); a = math.atan2(z, x)
        sinir = 0.6 + 0.14 * noise.noise(Vector((math.cos(a) * 1.4, math.sin(a) * 1.4, 2.3)))
        isin = abs(math.sin(a * 4.5 + 0.7)) ** 6 * 0.3     # dışa sivri dil izleri
        i = (yy_ * S + xx) * 4
        if r < sinir + isin:
            k = r / (sinir + isin)
            ton = 0.05 if k < 0.5 else (0.11 if k < 0.82 else 0.18)
            px[i:i + 4] = [ton * 1.3, ton * 0.8, ton * 0.6, 0.9 if k < 0.82 else 0.65]
disa_aktar("katon_onidoro", {"yanik": (S, px)})
if "--onizle" in sys.argv:
    import k65_onizle
    k65_onizle.onizle("katon_onidoro", "F",
           yerlesim={"iz": (0, 0, 0), "sutun": (3.0, 0, -1.6), "parca": (4.6, 0, 0)},
           acilar=[("on", (1.6, 8, 0.6), (1.6, 0, 0.6), 5.0), ("capraz", (-3, 5, 2.0), (1.2, 0, 0.5), 5.5)])
