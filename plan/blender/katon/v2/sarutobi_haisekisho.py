# Katon: Haisekishō v2 (Katon rehberi kart 06, 2026-12-22): kül perdesinin içinde geç tutuşan damarlar.
# Parçalar: serit (ağızdan çıkan ince kül şeridi), kul (kül perdesi: altı yoğun iri loblar, üstü parçalı kömür grisi loblar;
# A = ağızdan uzaklık sırası → oyunda öne doğru kabarır), noktalar (perdenin içinde donuk kızıl köz noktaları),
# damar (tutuşma: ağızdan perdenin içine çatallanarak yürüyen ateş damarları; A = yürüme sırası), cep (her vuruş noktasında
# içten patlayan ateş cebi), yanık izi (uzun kül izi). Eksen: +Y ileri (Godot -Z), +Z yukarı; perde kökü yerde, ağız z=1.5.
# Çıkış: godot/data/fx_sarutobi_haisekisho.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v2_kit import *

basla(66)
BOY = 13.5


def alfa(ob, fn):
    vc = ob.data.color_attributes["Col"].data
    for i, v in enumerate(ob.data.vertices):
        c = vc[i].color
        vc[i].color = (c[0], c[1], c[2], max(0.0, min(1.0, fn(v.co, c[0]))))


def lob(merkez, r, bas, ton, evre, m=10, n=7, kesik=0.0):
    """yassı, kesik kenarlı kül lobu (küre değil: altı düz, üstü kabarık, yanları dalgalı)"""
    y = Yap()
    halka = []
    for i in range(1, n):
        th = i / n * math.pi
        hk = []
        for j in range(m):
            a = j / m * math.tau
            rr = r * (1.0 + 0.16 * math.sin(a * 3 + evre * 9) + kesik * (0.5 - random.random()))
            z = math.cos(th) * r * bas
            if z < 0:
                z *= 0.45                                   # altı basık
            p = Vector((math.cos(a) * math.sin(th) * rr, math.sin(a) * math.sin(th) * rr * 0.9, z))
            hk.append(y.nokta(merkez + p, max(0.0, math.cos(th)) * 0.7, evre, ton + 0.25 * max(0.0, math.cos(th)), (i / n, j / m)))
        halka.append(hk)
    ust = y.nokta(merkez + Vector((0, 0, r * bas)), 0.7, evre, ton + 0.25, (0.0, 0.5))
    alt = y.nokta(merkez + Vector((0, 0, -r * bas * 0.45)), 0.0, evre, ton, (1.0, 0.5))
    for j in range(m):
        y.F.append((halka[0][(j + 1) % m], halka[0][j], ust))
        y.F.append((halka[-1][j], halka[-1][(j + 1) % m], alt))
    for i in range(len(halka) - 1):
        for j in range(m):
            y.F.append((halka[i][j], halka[i][(j + 1) % m], halka[i + 1][(j + 1) % m], halka[i + 1][j]))
    return y


# ---------------------------------------------------------------- 1) serit: ağızdan (0,0,0) öne uzanan ince kül şeridi (boy 1)
pts = [Vector((0.03 * math.sin(u * 8), u, -0.08 * u * u + 0.02 * math.cos(u * 6))) for u in [i / 11 for i in range(12)]]
tup(pts, lambda u: (0.05 + 0.1 * u, 0.025 + 0.05 * u), m=7, bas=1.0, ton=0.55, dondur=1.5).kur("serit")

# ---------------------------------------------------------------- 2) kul: devrilen fırça perdeleri (lob / küre yok). Her perde yerden kalkar,
# öne yatar, tepesi dışa kıvrılır ve yırtık biter; üstte kopmuş virgül biçimli kül darbeleri. R = tepeye yakınlık (yırtılma)
k = Yap()
for s_, (xs, taraf, bas_u, boy_k) in enumerate([(-0.75, -1, 0.10, 0.80), (0.75, 1, 0.04, 0.86), (-0.35, -1, 0.0, 1.0), (0.38, 1, 0.16, 1.06), (0.0, 1, 0.30, 1.22)]):
    N, M = 54, 11
    satir = []
    for a in range(N + 1):
        q = a / N
        u = bas_u + (1.0 - bas_u) * q
        w = 0.7 + 2.9 * u ** 0.8
        uc = math.sin(math.pi * min(1.0, q * 1.04 + 0.03)) ** 0.45          # iki uçta incelen darbe
        tepe = 0.62 + 0.38 * abs(math.sin(q * 8.5 + s_ * 1.9)) ** 0.7 + 0.10 * math.sin(q * 23 + s_)
        H = (1.0 + 1.9 * u ** 0.6) * boy_k * tepe * uc
        hk = []
        for b in range(M + 1):
            v = b / M
            th = v * 2.75
            x = xs * w + taraf * (0.18 + 0.42 * H) * (1 - math.cos(th)) * 0.62 + 0.16 * math.sin(q * 11 + s_ * 2 + v * 2)
            z = H * (math.sin(th) if th < math.pi / 2 else 1.0 - 0.55 * (1 - math.sin(th))) - 0.08
            y_ = 0.8 + (BOY - 1.8) * u + 1.1 * v * v * tepe
            hk.append(k.nokta(Vector((x, y_, z)), v ** 1.6, s_ * 0.17, 0.34 + 0.30 * v, (q * 3.2, v)))
        satir.append(hk)
    for a in range(N):
        for b in range(M):
            k.F.append((satir[a][b], satir[a + 1][b], satir[a + 1][b + 1], satir[a][b + 1]))
for i in range(11):                                         # kopan darbeler
    u = 0.12 + 0.86 * i / 10
    w = 0.7 + 2.9 * u ** 0.8
    o = Vector((random.uniform(-0.75, 0.75) * w, 0.8 + (BOY - 2.2) * u, 1.7 + 1.5 * u ** 0.6 + random.uniform(-0.1, 0.5)))
    L = random.uniform(0.9, 1.7); don = random.choice((-1, 1))
    pts = [o + Vector((don * 0.45 * math.sin(t * 2.6), L * (t - 0.3), 0.55 * math.sin(t * 2.3))) for t in [n_ / 9 for n_ in range(10)]]
    k.ekle(tup(pts, lambda t: (0.30 * math.sin(math.pi * min(1, t * 0.92 + 0.06)) ** 0.8 + 0.01, 0.09 * (1 - t) + 0.01), m=6, bas=1.0, ton=0.6, dondur=0.9))
ob = k.kur("kul")
alfa(ob, lambda co, r: co.y / BOY)

# ---------------------------------------------------------------- 3) noktalar: perdenin içinde dağınık donuk kızıl köz noktaları (36 küçük sekizyüzlü)
nk = Yap()
for i in range(36):
    u = random.uniform(0.05, 1.0)
    yy = 0.8 + (BOY - 1.2) * u
    w = 0.8 + 2.8 * u ** 0.8
    c = Vector((random.uniform(-0.8, 0.8) * w, yy, random.uniform(0.5, 2.4 + 0.8 * u)))
    s = random.uniform(0.05, 0.1)
    ids = [nk.nokta(c + Vector(d) * s, 0.0, random.random(), 0.3, (0.5, 0.5)) for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1.4), (0, 0, -1.4))]
    for a_, b_, c_ in ((0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)):
        nk.F.append((ids[a_], ids[b_], ids[c_]))
nk.kur("noktalar")

# ---------------------------------------------------------------- 4) damar: ağız önünden (0, 0.6, 1.5) perdenin içine çatallanarak yürüyen ateş damarları
dm = Yap()


def dal(p0, yon, boy, kal, derin):
    n = 9
    pts = []
    p = Vector(p0)
    d = Vector(yon).normalized()
    for i in range(n):
        pts.append(p.copy())
        d = (d + Vector((random.uniform(-0.35, 0.35), random.uniform(-0.05, 0.15), random.uniform(-0.25, 0.25)))).normalized()
        d.y = max(0.35, d.y); d = d.normalized()
        p = p + d * boy / (n - 1)
    dm.ekle(tup(pts, lambda u, kal=kal: (kal * (1 - 0.7 * u) + 0.01, kal * 0.7 * (1 - 0.7 * u) + 0.01), m=4, bas=1.0, ton=0.85, kapa_bas=False, dondur=0.5))
    if derin < 2:
        for j in range(2):
            o = pts[random.randint(3, 6)]
            dal(o, Vector((random.uniform(-1, 1), 1.0, random.uniform(-0.5, 0.6))), boy * 0.55, kal * 0.6, derin + 1)


for k_ in range(4):
    dal(Vector((0, 0.6, 1.5)), Vector(((k_ - 1.5) * 0.35, 1.0, 0.05 * (k_ % 2))), random.uniform(6.5, 9.0), 0.11, 0)
ob = dm.kur("damar")
alfa(ob, lambda co, r: co.y / BOY)

# ---------------------------------------------------------------- 5) cep: içten patlayan ateş cebi (yarıçap ~1): kızıl taban lobu + dışa kıvrılan 7 dil
cp = Yap()
cp.ekle(kutle("_c", 0.45, -0.45, 0.55, 0.6, loblar=5, kivrim=6, lob_guc=0.25, kiv_guc=0.1, gurultu=0.1, basik=0.7, evre=0.4, m=14, n=9))
for j in range(7):
    a = j / 7 * math.tau + random.uniform(-0.2, 0.2)
    el = random.uniform(-0.3, 0.7)
    yon = Vector((math.cos(a) * math.cos(el), math.sin(a) * math.cos(el), math.sin(el) + 0.25)).normalized()
    pts = egri(yon * 0.3, yon, random.uniform(0.8, 1.2), 0.0, n=8, dalga=0.3, evre=random.random())
    pts = [p + Vector((0, 0, 0.35 * (i / 7) ** 2)) for i, p in enumerate(pts)]
    cp.ekle(tup(pts, lambda u: (0.2 * (1 - u) ** 0.7 + 0.008, 0.14 * (1 - u) ** 0.7 + 0.006), m=6, bas=1.0, ton=0.7, dondur=0.6))
cp.kur("cep")

# ---------------------------------------------------------------- yanık izi: uzun, kenarı dağınık kül izi (dokuda +V = ileri)
S = 256
px = [0.0] * (S * S * 4)
for yy_ in range(S):
    for xx in range(S):
        x = xx / S * 2 - 1; z = yy_ / S
        w = 0.25 + 0.7 * z ** 0.7
        n2 = noise.noise(Vector((x * 5, z * 7, 4.4)))
        i = (yy_ * S + xx) * 4
        kk = abs(x) / w
        if kk < 0.95 + 0.2 * n2 and 0.04 < z < 0.97 + 0.03 * n2:
            ton = 0.16 if n2 > 0.2 else (0.1 if kk < 0.6 else 0.22)       # kül: grimsi, yer yer koyu
            px[i:i + 4] = [ton * 1.1, ton * 1.0, ton * 0.95, 0.85 if kk < 0.7 else 0.6]
disa_aktar("sarutobi_haisekisho", {"yanik": (S, px)})
if "--onizle" in sys.argv:
    def cek(acilar):
        sc = bpy.context.scene; cam = sc.camera
        for ad, loc, hedef, olcek in acilar:
            cam.location = loc
            cam.rotation_euler = (Vector(hedef) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
            cam.data.ortho_scale = olcek
            sc.render.filepath = os.path.join(KOK, "Ekran görüntüleri", "2026-12-22", "BLENDER_sarutobi_haisekisho_%s.png" % ad)
            bpy.ops.render.render(write_still=True)
            print("ONIZLEME", sc.render.filepath)
    ob = bpy.data.objects
    ob["serit"].location = (6, -1, 1.5); ob["serit"].scale = (1, 2.5, 1)
    ob["cep"].location = (7, 6, 1.5); ob["cep"].scale = (1.6, 1.6, 1.6)
    ob["damar"].location = (-9, 0, 0)
    onizle("sarutobi_haisekisho", "K", renkler={"damar": "F", "cep": "F", "noktalar": "S"},
           acilar=[("ust", (0, 7, 30), (0, 7.01, 0), 22.0)])
    cek([("yan", (22, 7, 2.0), (0, 7, 1.6), 17.0), ("capraz", (12, -6, 9), (0, 7, 1), 17.0)])
