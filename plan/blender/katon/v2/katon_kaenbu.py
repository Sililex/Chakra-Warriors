# Katon: Kaenbu no Jutsu v2 (Katon rehberi kart 51): dönen bedenin arkasında kalan katmanlı sıcak sis.
# Parçalar: kurdele (bileklerden çıkan sarmal duman-alev şeridi, dönüşle savrulur), sis_alt (yere yakın, dışa yuvarlanan kızıl kıvrımlar = sınır),
# sis_ust (üstte kesik kenarlı gri kül katları = hacim), yanma (içerideki gerçek yanma vuruşunda kısa yerel parlama), iz (artık: halka biçimli kavruk iz).
# Yarıçap 1 tasarlandı; oyunda etkin alan 4.5 m'ye ölçeklenir. Çıkış: godot/data/fx_katon_kaenbu.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v2_kit import *
from firca_kit import darbe

basla(51)

# ---------------------------------------------------------------- 1) kurdele: iki bilekten çıkan, 1.3 tur dışa ve aşağı açılan yassı sarmal şerit
k = Yap()
for s in range(2):
    a0 = s * math.pi
    pts = []
    for i in range(22):
        u = i / 21
        a = a0 + u * math.tau * 1.3
        r = 0.9 + 1.4 * u ** 1.2
        z = 1.25 - 0.85 * u + 0.12 * math.sin(u * 9 + s)
        pts.append(Vector((math.cos(a) * r, math.sin(a) * r, z)))
    k.ekle(tup(pts, lambda u: (0.2 * (1 - u) ** 0.6 + 0.02, 0.2 * (1 - u) ** 0.6 + 0.02), m=6, bas=0.22, ton=0.55, evre=s * 0.5, dondur=1.5))
    for j in range(3):   # şeritten geriye kopan kısa kıvrımlar
        o = pts[5 + j * 5]
        t = (pts[6 + j * 5] - o).normalized()
        y2 = egri(o, (-t + Vector((0, 0, 0.6))).normalized(), 0.55, 0.6, n=6, dalga=0.3, evre=random.random())
        k.ekle(tup(y2, lambda u: (0.09 * (1 - u) + 0.01, 0.09 * (1 - u) + 0.01), m=5, bas=0.4, ton=0.45, kapa_bas=False))
k.kur("kurdele")

# ---------------------------------------------------------------- 2) sis_alt: yere yakın kızıl kıvrımlar; dışa doğru yuvarlanan dalga tepeleri (sınır çizgisi)
h = Yap()
N = 12
for i in range(N):
    a = i / N * math.tau + random.uniform(-0.1, 0.1)
    dr = Vector((math.cos(a), math.sin(a), 0))
    yan = Vector((-math.sin(a), math.cos(a), 0))
    r0 = random.uniform(0.74, 0.84)
    rho = random.uniform(0.11, 0.16)
    pts = []
    for j in range(10):
        u = j / 9
        th = u * math.pi * 1.45          # dalga gibi: yükselir, tepeden dışa devrilir, aşağı kıvrılır
        pts.append(dr * (r0 + 0.22 * u + rho * math.sin(th)) + Vector((0, 0, 0.03 + rho * 1.6 * (1 - math.cos(th)) * (1.0 - 0.3 * u)))
                   + yan * 0.05 * math.sin(u * 4 + i))
    h.ekle(tup(pts, lambda u: (0.075 * (1 - u) ** 0.6 + 0.012, 0.075 * (1 - u) ** 0.6 + 0.012), m=5, bas=0.6, ton=0.62, evre=i / N))
    # alçak yatık dil: dışa doğru yere yakın yalayan kızıl dil (sınırı uzaktan okutur)
    a2 = a + math.pi / N
    d2 = Vector((math.cos(a2), math.sin(a2), 0))
    p2 = [d2 * (0.8 + 0.28 * u) + Vector((0, 0, 0.03 + 0.1 * math.sin(u * math.pi))) for u in [j / 7 for j in range(8)]]
    h.ekle(tup(p2, lambda u: (0.06 * (1 - u) + 0.01, 0.06 * (1 - u) + 0.01), m=5, bas=0.5, ton=0.5, evre=random.random()))
cember = [Vector((math.cos(i / 40 * math.tau) * 0.86, math.sin(i / 40 * math.tau) * 0.86, 0.05 + 0.03 * math.sin(i * 2.3))) for i in range(42)]
h.ekle(tup(cember, lambda u: (0.11, 0.11), m=6, bas=0.5, ton=0.7))
h.kur("sis_alt")

# ---------------------------------------------------------------- 3) sis_ust: gri kül katları; dönüşle savrulmuş kopuk, dalgalı yay perdeler (üç kat, aralıklı: üstten içerisi görünür)
for v in range(2):
    random.seed(510 + v)
    u_ = Yap()
    for kat in range(3):
        n = [4, 3, 3][kat]
        for i in range(n):
            a0 = i / n * math.tau + kat * 0.9 + random.uniform(-0.3, 0.3)
            span = random.uniform(0.9, 1.5)
            rr = [0.92, 0.68, 0.42][kat] * random.uniform(0.9, 1.05)
            zz = [0.42, 0.72, 1.0][kat] + random.uniform(-0.06, 0.06)
            ev = random.random()
            pts = []
            for j in range(14):
                u = j / 13
                a = a0 + span * u
                r = rr * (1.0 + 0.08 * math.sin(u * 5 + ev * 6))
                pts.append(Vector((math.cos(a) * r, math.sin(a) * r, zz + 0.12 * math.sin(u * 3.0 + ev * 4) + 0.1 * u)))
            for q in range(3):                    # her kat üç ince, farklı boyda çizgi: arası açık, ucu kopuk
                bas_ = q * 2; son_ = 14 - (2 - q) * random.choice((0, 1, 2))
                yp = [pp + Vector((0, 0, (q - 1) * 0.085)) + pp.normalized() * 0.05 * (q - 1) for pp in pts[bas_:son_]]
                hh = random.uniform(0.028, 0.052)
                u_.ekle(darbe(yp, lambda u, hh=hh: hh * math.sin(math.pi * min(1.0, u * 0.92 + 0.05)) ** 0.8 + 0.003,
                              lambda u, a0=a0, span=span: Vector((math.cos(a0 + span * u) * 0.55, math.sin(a0 + span * u) * 0.55, 1.0)),
                              kavis=0.35, m=4, ton=0.62 - kat * 0.08, evre=random.random(), r_us=1.2, r0=0.12))
    u_.kur("sis_ust%d" % v)

# ---------------------------------------------------------------- 4) yanma: içerideki yanma vuruşunda kısa yerel parlama (5 kısa dil yukarı)
random.seed(57)
y = Yap()
for i in range(5):
    a = i / 5 * math.tau + random.uniform(-0.3, 0.3)
    p0 = Vector((math.cos(a) * 0.08, math.sin(a) * 0.08, 0))
    pts = [p0 + Vector((math.cos(a) * 0.12 * u + 0.04 * math.sin(u * 6 + i), math.sin(a) * 0.12 * u, 0.5 * u * random.uniform(0.8, 1.2))) for u in [j / 7 for j in range(8)]]
    y.ekle(tup(pts, lambda u: (0.09 * (1 - u) ** 0.7 + 0.008, 0.09 * (1 - u) ** 0.7 + 0.008), m=6, bas=0.6, ton=0.8))
y.kur("yanma")

# ---------------------------------------------------------------- artık iz dokusu: halka biçimli kavruk iz (ortası açık, kenarı isli, kesik lekeler)
S = 256
px = [0.0] * (S * S * 4)
for yy in range(S):
    for xx in range(S):
        x = xx / S * 2 - 1; z = yy / S * 2 - 1
        r = math.hypot(x, z); a = math.atan2(z, x)
        n1 = noise.noise(Vector((math.cos(a) * 2.0, math.sin(a) * 2.0, r * 3.0)))
        i = (yy * S + xx) * 4
        dis = 0.86 + 0.07 * n1 + 0.03 * math.sin(a * 11)
        ic = 0.55 + 0.1 * n1
        if ic < r < dis:
            k_ = (r - ic) / (dis - ic)
            ton = 0.08 if 0.25 < k_ < 0.75 else 0.16
            px[i:i + 4] = [ton * 1.2, ton * 0.9, ton * 0.7, 0.85 if 0.2 < k_ < 0.85 else 0.55]
        elif r < ic and noise.noise(Vector((x * 6, z * 6, 2.0))) > 0.35:
            px[i:i + 4] = [0.2, 0.15, 0.12, 0.45]
disa_aktar("katon_kaenbu", {"iz": (S, px)})
if "--onizle" in sys.argv:
    onizle("katon_kaenbu", "F", yerlesim={"kurdele": (-3.2, 0, 0), "sis_alt": (0, 0, 0), "sis_ust0": (0, 0, 0), "sis_ust1": (3, 0, 0), "yanma": (3, -2.5, 0)},
           renkler={"sis_ust0": "K", "sis_ust1": "K"},
           acilar=[("ust", (0, -1, 12), (0, -1, 0), 9.0), ("capraz", (-5, -7, 4), (0, 0, 0.6), 7.0)])
