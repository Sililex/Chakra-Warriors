# Katon: Enryūheki v2 (Katon rehberi kart 55): kıvrılmış ejderin gövdesinden örülen savunma duvarı.
# Ölçü gerçek metre: duvar yarıçapı 5.2 m (oyundaki R). Godot açısı a için nokta: x = -sin a * R, z = -cos a * R  →  Blender (bx, by) = (-sin a, cos a) * R.
# Parçalar: govde0 / govde1 (60°'lik gövde dilimi, a = 0 → -60°: dalgalı gövde borusu + üst sınırı çizen sırt dikenleri + alt sınırı çizen kıvrık karın;
# aralardan karşı taraf görünür), kuyruk (a = 0 ucunda incelen kuyruk), kafa (+Y bakan ejder başı: burun, alt çene, geriye yatık boynuz, yelpaze kulak,
# bıyık), pul (mermi eritme noktasında beyazlaşan pul kümesi), iz (halka yanık dokusu). Çıkış: godot/data/fx_katon_enryuheki.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v2_kit import *

R = 5.2
basla(55)


def nokta(a, r, h):
    return Vector((-math.sin(a) * r, math.cos(a) * r, h))


def govde_h(u):
    """gövde ekseninin yüksekliği: dilim başına iki dalga (uçlarda aynı evre → dilimler kesintisiz birleşir)"""
    return 1.55 + 0.55 * math.sin(u * math.tau * 2)


# ---------------------------------------------------------------- 1) gövde dilimleri (iki çeşit, sırayla dizilir)
for v in range(2):
    random.seed(550 + v)
    g = Yap()
    yol = []
    for i in range(19):
        u = i / 18
        yol.append(nokta(-u * math.pi / 3, R + 0.12 * math.sin(u * math.tau * 3 + v), govde_h(u)))
    g.ekle(tup(yol, lambda u: (0.42 + 0.06 * math.sin(u * 20), 0.42 + 0.06 * math.sin(u * 20)), m=6, bas=0.8, ton=0.62, evre=v * 0.4, kapa_bas=False))
    # sırt dikenleri: üst sınır (geriye, +a yönüne yatık, ucu kıvrık)
    for k in range(6):
        u = (k + 0.3 + random.uniform(-0.15, 0.15)) / 6
        a = -u * math.pi / 3
        p0 = nokta(a, R, govde_h(u) + 0.3)
        geri = (nokta(a + 0.05, R, 0) - nokta(a, R, 0)).normalized()
        boy = random.uniform(1.0, 1.5) * (1.0 + 0.3 * math.cos(u * math.tau * 2))
        pts = [p0 + Vector((0, 0, boy * t)) + geri * 0.55 * t * t + Vector((0, 0, -0.15 * t ** 3)) for t in [j / 6 for j in range(7)]]
        g.ekle(tup(pts, lambda t: (0.26 * (1 - t) ** 0.7 + 0.01, 0.26 * (1 - t) ** 0.7 + 0.01), m=5, bas=0.35, ton=0.55, evre=random.random()))
    # karın: alt sınır, yere doğru inip içe kıvrılan diller
    for k in range(5):
        u = (k + 0.55 + random.uniform(-0.1, 0.1)) / 5
        a = -u * math.pi / 3
        h0 = govde_h(u) - 0.35
        ic = random.choice((-1, 1))
        pts = []
        for j in range(7):
            t = j / 6
            r_ = R + ic * 0.35 * math.sin(t * math.pi * 1.2)
            pts.append(nokta(a + 0.04 * t, r_, h0 - (h0 - 0.15) * min(1.0, t * 1.25) + 0.25 * max(0.0, t - 0.8) * 5))
        g.ekle(tup(pts, lambda t: (0.2 * (1 - t) ** 0.6 + 0.01, 0.2 * (1 - t) ** 0.6 + 0.01), m=5, bas=0.6, ton=0.45, evre=random.random()))
    g.kur("govde%d" % v)

# ---------------------------------------------------------------- 2) kuyruk: a = 0 ucundan geriye (+a) incelen, yukarı kıvrılan kuyruk + iki yüzgeç dili
random.seed(556)
k_ = Yap()
pts = [nokta(0.02 + 0.32 * t, R + 0.1 * math.sin(t * 4), govde_h(0) + 0.9 * t * t) for t in [j / 9 for j in range(10)]]
k_.ekle(tup(pts, lambda t: (0.42 * (1 - t) ** 0.8 + 0.01, 0.42 * (1 - t) ** 0.8 + 0.01), m=6, bas=0.8, ton=0.55, kapa_bas=False))
for s in (-1, 1):
    o = pts[6]
    yon = Vector((0, 0, 1)) + (nokta(0.3, R + s, 0) - nokta(0.3, R, 0)) * 0.8
    y2 = egri(o, yon.normalized(), 0.9, 0.3, n=6, dalga=0.3, evre=random.random())
    k_.ekle(tup(y2, lambda t: (0.18 * (1 - t) + 0.01, 0.18 * (1 - t) + 0.01), m=5, bas=0.35, ton=0.6))
k_.kur("kuyruk")

# ---------------------------------------------------------------- 3) kafa: +Y'ye bakan ejder başı (merkez orijin, ~2.6 m)
random.seed(557)
h = Yap()
# kafatası + burun: önü basık uzun kütle
kafa = kutle("_", 1.45, -0.6, 0.55, 0.6, loblar=4, kivrim=6, lob_guc=0.18, kiv_guc=0.05, gurultu=0.05, basik=1.1, evre=0.2, m=12, n=10)
for i, p in enumerate(kafa.V):   # uzun, basık ejder kafası: burun alçalır, alın kabarır
    on = max(0.0, p.y) / 1.45
    kafa.V[i] = Vector((p.x * (0.85 - 0.3 * on), p.y, p.z * (0.62 - 0.22 * on) - 0.12 * on + 0.1 * max(0.0, 0.4 - abs(p.y - 0.1))))
h.ekle(kafa)
# alt çene: açık ağız, aşağı ve öne
cene = kutle("_", 0.95, -0.35, 0.3, 0.62, loblar=3, kivrim=5, lob_guc=0.15, kiv_guc=0.04, gurultu=0.04, basik=1.2, evre=0.5, m=10, n=7)
for i, p in enumerate(cene.V):
    yy, zz = p.y, p.z
    cene.V[i] = Vector((p.x * 0.9, yy * 0.97 + 0.05, zz * 0.6 - 0.42 - 0.25 * max(0.0, yy)))
h.ekle(cene)
# geriye yatık iki boynuz + yelpaze kulak (beşer ince dil) + uzun bıyık
for s in (-1, 1):
    p0 = Vector((s * 0.3, -0.1, 0.4))
    by = [p0 + Vector((s * 0.25 * t, -1.6 * t, 0.55 * t + 0.35 * t * t)) for t in [j / 7 for j in range(8)]]
    h.ekle(tup(by, lambda t: (0.14 * (1 - t) ** 0.8 + 0.008, 0.14 * (1 - t) ** 0.8 + 0.008), m=5, bas=0.8, ton=0.7))
    for k in range(5):
        aa = -0.5 + k * 0.32
        q0 = Vector((s * 0.5, -0.35, 0.05))
        yon = Vector((s * math.cos(aa), -0.75, math.sin(aa) + 0.2)).normalized()
        y2 = egri(q0, yon, 0.9 - abs(k - 2) * 0.12, 1.2, n=6, dalga=0.2, evre=random.random())
        h.ekle(tup(y2, lambda t: (0.12 * (1 - t) ** 0.8 + 0.006, 0.12 * (1 - t) ** 0.8 + 0.006), m=4, bas=0.35, ton=0.5))
    bi = [Vector((s * 0.35, 1.05, -0.05)) + Vector((s * 0.9 * t, -1.5 * t, -0.3 * math.sin(t * 3.5))) for t in [j / 8 for j in range(9)]]
    h.ekle(tup(bi, lambda t: (0.05 * (1 - t) + 0.005, 0.05 * (1 - t) + 0.005), m=4, bas=1.0, ton=0.6, kapa_bas=False))
    # göz: koyu oyuk yerine sıcak beyaz yarık (alnın yanında küçük yassı dil)
    gz = [Vector((s * 0.42, 0.55 - 0.25 * t, 0.32 + 0.06 * t)) for t in [j / 4 for j in range(5)]]
    h.ekle(tup(gz, lambda t: (0.07, 0.035), m=4, bas=1.0, ton=1.0))
# yele: başın arkasından boyna akan diller
for k in range(6):
    a = k / 6 * math.tau
    p0 = Vector((math.cos(a) * 0.35, -0.5, math.sin(a) * 0.3 + 0.1))
    y2 = egri(p0, Vector((math.cos(a) * 0.4, -1.0, math.sin(a) * 0.4 + 0.2)).normalized(), 1.1, 0.4, n=6, dalga=0.3, evre=random.random())
    h.ekle(tup(y2, lambda t: (0.17 * (1 - t) ** 0.7 + 0.008, 0.17 * (1 - t) ** 0.7 + 0.008), m=5, bas=0.5, ton=0.5))
h.kur("kafa")

# ---------------------------------------------------------------- 4) pul kümesi: üst üste binen yassı mercek pullar (mermi eritme noktası)
random.seed(558)
p_ = Yap()
for k in range(9):
    o = Vector((random.uniform(-0.35, 0.35), random.uniform(-0.1, 0.1), random.uniform(-0.3, 0.3)))
    pts = [o + Vector((0, 0, 0.32 * t)) for t in [j / 4 for j in range(5)]]
    p_.ekle(tup(pts, lambda t: (0.17 * math.sin(math.pi * min(1, t * 0.9 + 0.1)) + 0.01, 0.05), m=5, bas=1.0, ton=0.9, evre=random.random()))
p_.kur("pul")

# ---------------------------------------------------------------- yanık dokusu: ince halka iz (duvarın tabanı)
S = 256
px = [0.0] * (S * S * 4)
for yy in range(S):
    for xx in range(S):
        x = xx / S * 2 - 1; z = yy / S * 2 - 1
        r = math.hypot(x, z); a = math.atan2(z, x)
        n1 = noise.noise(Vector((math.cos(a) * 3, math.sin(a) * 3, 0.9)))
        i = (yy * S + xx) * 4
        if abs(r - 0.85) < 0.07 + 0.03 * n1:
            k = abs(r - 0.85) / 0.1
            ton = 0.05 if k < 0.5 else 0.13
            px[i:i + 4] = [ton * 1.2, ton * 0.85, ton * 0.6, 0.9 if k < 0.7 else 0.55]
disa_aktar("katon_enryuheki", {"iz": (S, px)})
if "--onizle" in sys.argv:
    # önizleme için altı dilimi halka hâlinde (Godot'taki gibi) çoğalt
    import mathutils
    for k in range(1, 6):
        kaynak = bpy.data.objects["govde%d" % (k % 2)]
        ob = kaynak.copy(); ob.data = kaynak.data.copy()
        bpy.context.scene.collection.objects.link(ob)
        ob.rotation_euler = (0, 0, -k * math.pi / 3)
    onizle("katon_enryuheki", "F", yerlesim={"kafa": (40, 0, 0), "pul": (0, 0, 2)},
           acilar=[("ust", (0, 0, 20), (0, 0, 0), 14.0), ("capraz", (-12, -10, 7), (0, 0, 1.5), 15.0), ("kafa", (30, 0.0, 0.3), (40, 0.0, 0.0), 6.0), ("kafa2", (34, 7, 3), (40, 0.0, 0.0), 6.0)])
