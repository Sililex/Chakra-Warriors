# Katon: Bakufū Ranbu v2 (Katon rehberi kart 14): YATAY eksen çevresinde burulan, geniş ağızlı ateş burgusu (palet F, büyük bütçe).
# Parçalar: burgu  (iki geniş alev bandı, aralarında açık spiral kanal; önde sarım çapı büyür; bantların arka kenarında geriye yatık diller)
#           ic     (eksendeki ince, burulmuş sıcak çekirdek; ağızdan besleme akışı olarak da kullanılır)
#           hava   (hazırlıkta ağız önünde dönmeye başlayan ince hava çizgileri)
#           acilim (temas: dış sargı yere yana açılır; düz, yerde yatan iki spiral kol + yukarı kıvrık diller)
#           doku "yanik": sarmal yanık izi
# Eksen: burgu ekseni Blender +Y (Godot -Z), merkez orijin, boy 12 m (y -6..+6), arka yarıçap 1.2, ön (ağız) 7.5.
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v2_kit import *

basla(14)
Y0, Y1 = -6.0, 6.0
TUR = 2.25
SEG, ENS = 88, 5


def yaricap(s):
    return 1.2 + 6.3 * s ** 1.5


# ---------------------------------------------------------------- 1) burgu: iki geniş bant (vida kanadı gibi kıvrık şerit)
b = Yap()
adim = (Y1 - Y0) / TUR
for bant in range(2):
    th0 = bant * math.pi
    ev = 0.2 + 0.5 * bant
    satir = []
    for i in range(SEG + 1):
        s = i / SEG
        th = th0 + s * TUR * math.tau
        r = yaricap(s)
        yc = Y0 + (Y1 - Y0) * s
        w = adim * (0.24 + 0.14 * s)                       # bant eni (eksen boyunca); kanal açık kalır
        radial = Vector((math.cos(th), 0, math.sin(th)))
        hk = []
        for j in range(ENS):
            v = j / (ENS - 1)
            kv = 2 * v - 1                                 # -1 arka kenar, +1 ön kenar
            kenar_dal = 0.18 * noise.noise(Vector((s * 14, v * 2, ev * 9))) * abs(kv)
            p = radial * (r * (1.0 - 0.13 * (1 - kv * kv)) + kenar_dal * r * 0.3) + Vector((0, yc + kv * w * 0.5, 0))
            R = 0.12 + 0.88 * abs(kv) ** 1.4
            ton = 0.5 + 0.3 * s - 0.1 * (1 - s) ** 2
            hk.append(b.nokta(p, R, ev, ton, (s * 7.0, v)))
        satir.append(hk)
    for i in range(SEG):
        for j in range(ENS - 1):
            b.F.append((satir[i][j], satir[i + 1][j], satir[i + 1][j + 1], satir[i][j + 1]))
    # bantların arka kenarından geriye (-Y) ve dışa yatık diller (yön okunsun: diller hep geriye akar)
    for i in range(4, SEG, 5):
        s = i / SEG
        th = th0 + s * TUR * math.tau
        r = yaricap(s)
        yc = Y0 + (Y1 - Y0) * s - adim * (0.24 + 0.14 * s) * 0.5
        radial = Vector((math.cos(th), 0, math.sin(th)))
        teg = Vector((-math.sin(th), 0, math.cos(th)))
        p0 = radial * r * 0.98 + Vector((0, yc + 0.1, 0))
        boy = random.uniform(1.0, 2.2) * (0.6 + 0.6 * s)
        yon = (Vector((0, -1, 0)) + radial * 0.5 - teg * 0.4).normalized()
        yol = egri(p0, yon, boy, 0.0, n=6, dalga=0.3, evre=random.random())
        g0 = random.uniform(0.25, 0.42) * (0.6 + 0.7 * s)
        b.ekle(tup(yol, lambda u, g0=g0: (g0 * (1 - u) ** 0.8 + 0.01, g0 * 0.35 * (1 - u) + 0.01), m=5, bas=1.0, ton=0.42, evre=ev))
b.kur("burgu")

# ---------------------------------------------------------------- 2) iç çekirdek: eksende burulmuş ince sıcak akış (y -6 → +3)
ic = Yap()
for k in range(3):
    a0 = k / 3 * math.tau
    pts = []
    for i in range(16):
        u = i / 15
        a = a0 + u * 3.0 * math.tau
        rr = 0.25 + 0.55 * u
        pts.append(Vector((math.cos(a) * rr, Y0 + 9.0 * u, math.sin(a) * rr)))
    ic.ekle(tup(pts, lambda u: (0.32 * (1 - 0.6 * u) + 0.02, 0.22 * (1 - 0.6 * u) + 0.02), m=5, bas=1.0, ton=0.95 - 0.1 * k, evre=k * 0.3))
ic.kur("ic")

# ---------------------------------------------------------------- 3) hava çizgileri: ince, açık sarmal çizgiler (1 m çap, 2 m boy)
h = Yap()
for k in range(5):
    a0 = k / 5 * math.tau + random.uniform(-0.2, 0.2)
    pts = []
    for i in range(14):
        u = i / 13
        a = a0 + u * 1.4 * math.tau
        rr = 0.15 + 0.5 * u
        pts.append(Vector((math.cos(a) * rr, 2.0 * u, math.sin(a) * rr)))
    h.ekle(tup(pts, lambda u: (0.012 + 0.012 * math.sin(u * math.pi), 0.012 + 0.012 * math.sin(u * math.pi)), m=3, bas=1.0, ton=0.8, evre=random.random()))
h.kur("hava")

# ---------------------------------------------------------------- 4) açılım: yerde (XY düzlemi) yana açılan iki spiral kol + yukarı kıvrılan diller (yarıçap ~9)
a = Yap()
for kol in range(2):
    th0 = kol * math.pi
    pts = []
    for i in range(30):
        u = i / 29
        th = th0 + u * 1.6 * math.pi
        rr = 1.0 + 8.0 * u ** 0.9
        pts.append(Vector((math.cos(th) * rr, math.sin(th) * rr, 0.25 + 0.15 * math.sin(u * 9))))
    a.ekle(tup(pts, lambda u: (0.35 + 0.6 * math.sin(u * math.pi) * (1 - 0.4 * u), 1.0 + 1.4 * math.sin(u * math.pi)), m=6, bas=1.0, ton=0.6, evre=kol * 0.5))
    for i in range(2, 29, 4):
        u = i / 29
        p = pts[i]
        dis = Vector((p.x, p.y, 0)).normalized()
        yol = egri(p, (dis * 0.5 + Vector((0, 0, 1))).normalized(), random.uniform(1.0, 2.4) * (1.1 - 0.5 * u), -1.5, n=6, dalga=0.3, evre=random.random())
        yol = [Vector((q.x, q.y, p.z + (q.z - p.z) + (q - p).length * 0.2)) for q in yol]
        a.ekle(tup(yol, lambda u2: (0.4 * (1 - u2) ** 0.8 + 0.01, 0.18 * (1 - u2) + 0.01), m=5, bas=1.0, ton=0.5, kapa_bas=False))
a.kur("acilim")

# ---------------------------------------------------------------- sarmal yanık dokusu
S = 256
px = [0.0] * (S * S * 4)
for yy_ in range(S):
    for xx in range(S):
        x = xx / S * 2 - 1; z = yy_ / S * 2 - 1
        r = math.hypot(x, z); th = math.atan2(z, x)
        i = (yy_ * S + xx) * 4
        if r > 0.95:
            continue
        kol = math.sin(th * 2 - r * 9.0 + 0.4 * noise.noise(Vector((x * 4, z * 4, 0.7))))
        if kol > 0.1 - 0.5 * (1 - r) or r < 0.18:
            ton = 0.05 if kol > 0.55 or r < 0.18 else 0.12
            a_ = 0.9 if r < 0.75 else 0.9 * (0.95 - r) / 0.2
            px[i:i + 4] = [ton * 1.25, ton * 0.85, ton * 0.6, max(0.0, a_)]
disa_aktar("katon_bakufu_ranbu", {"yanik": (S, px)})
if "--onizle" in sys.argv:
    def _kam(*a_):
        cam = bpy.context.scene.camera
        f = cam.rotation_euler.to_matrix() @ Vector((0, 0, -1))
        cam.rotation_euler = f.to_track_quat('-Z', 'Y').to_euler()
    bpy.app.handlers.render_pre.append(_kam)
    onizle("katon_bakufu_ranbu", "F", yerlesim={"hava": (-9, -4, 0), "acilim": (22, 0, -6)},
           acilar=[("ust", (6, 0, 50), (6, 0, 0), 40.0), ("capraz", (20, -16, 10), (0, 0, 0), 24.0), ("on", (0, 30, 0), (0, 0, 0), 20.0)])
