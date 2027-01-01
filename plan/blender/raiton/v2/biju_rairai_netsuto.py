# 091 Bijū no Rairai Netsutō (Raiton rehberi, palet A): Gyūki chakrasıyla dev lariat. Kol boyunca uzayan dış chakra kılıfı (kolun
# arkasına savrulan loblar + yüzeyde yürüyen kanallar), 16 m hat boyunca yatay savurma izi, ağır toz kütleleri, temas basınç halkası.
# Çıkış: godot/data/fx_biju_rairai_netsuto.bin   Eksen: +Y ileri (kılıfta kol ekseni), +Z yukarı, -X kılıfın savrulduğu arka.
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2")
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/raiton/v2")
from v2_kit import *
from r91_yardim import *

basla(91)

# ------------------------------------------------ 1) kılıf: omuzdan (y=0) yumruğun ötesine (y=1) uzanan dolgun chakra kütlesi
# kesit yarıçapı omuzda ince, dirsekten sonra şişer, yumrukta topuz; arka (-X) yüzü geriye çekik loblar
y = Y2()
n, m = 18, 12
halkalar = []
for i in range(n + 1):
    u = i / n
    r = 0.11 + 0.13 * math.sin(min(1.0, u / 0.8) * math.pi * 0.5) ** 1.4
    if u > 0.72:   # yumruk topuzu
        k = (u - 0.72) / 0.28
        r = (0.24 + 0.08 * math.sin(k * math.pi * 0.8)) * (1.0 - k ** 3) + 0.02
    hk = []
    for j in range(m):
        a = j / m * math.tau
        c, s = math.cos(a), math.sin(a)
        rr = r * (1.0 + 0.16 * math.sin(a * 4 + u * 7.0) + 0.1 * noise.noise(Vector((u * 4, c * 1.3, s * 1.3))))
        geri = max(0.0, -c) ** 1.5   # arka yüz (-X) dışa ve geriye çekilir
        p = Vector((c * rr * (1.0 + 0.55 * geri), u * 1.0 - 0.12 * geri * (0.4 + u), s * rr * 0.92))
        hk.append(y.nokta(p, u, 0.6 + 0.4 * (1 - geri), (u * 3) % 1.0, 0.55 + 0.45 * (1 - u), (u, j / m)))
    halkalar.append(hk)
for i in range(n):
    for j in range(m):
        y.F.append((halkalar[i][j], halkalar[i][(j + 1) % m], halkalar[i + 1][(j + 1) % m], halkalar[i + 1][j]))
uc = y.nokta(Vector((0, 1.03, 0)), 1.0, 1.0, 0.0, 0.6, (1.0, 0.5))
kk = y.nokta(Vector((0, -0.03, 0)), 0.0, 1.0, 0.0, 1.0, (0.0, 0.5))
for j in range(m):
    y.F.append((halkalar[n][j], halkalar[n][(j + 1) % m], uc))
    y.F.append((halkalar[0][(j + 1) % m], halkalar[0][j], kk))
# arkaya savrulan sivri loblar (Gyūki chakra pelerini gibi; kol hızlandıkça Godot'ta uzar)
for k in range(6):
    u0 = 0.18 + k * 0.13
    p0 = Vector((-0.2 - 0.05 * k, u0, random.uniform(-0.06, 0.06)))
    pts = cr([p0, p0 + Vector((-0.22, -0.08, 0.03)), p0 + Vector((-0.45, -0.2, 0.07 * (1 if k % 2 else -1))), p0 + Vector((-0.66, -0.36, 0.04))], 7)
    t = v2_kit.tup(pts, lambda u: (0.09 * (1 - u) ** 1.2 + 0.004, 0.05 * (1 - u) ** 1.2 + 0.004), m=5, bas=1.0, ton=0.5, kapa_bas=False)
    z = Y2()
    z.V, z.F, z.R, z.G, z.B, z.UV = t.V, t.F, [u0] * len(t.V), [0.3] * len(t.V), t.G, t.UV
    z.A = [0.4 + 0.3 * (1 - r_) for r_ in t.R]
    y.ekle(z)
y.kur("kilif")

# ------------------------------------------------ 2) kılıf yüzeyinde omuzdan yumruğa yürüyen elektrik kanalları (ana + lif)
ks = Y2()
for k in range(5):
    a0 = k / 5 * math.tau + random.uniform(-0.3, 0.3)
    pts = []
    for i in range(11):
        u = i / 10
        a = a0 + u * random.uniform(0.6, 1.4)
        r = 0.12 + 0.16 * u + 0.03
        pts.append(Vector((math.cos(a) * r * 1.2, 0.04 + u * 0.95, math.sin(a) * r)))
    pts = kirik(pts[0], pts[-1], 2, 0.0)[:1] + pts[1:]
    ks.ekle(kanal(pts, 0.05 if k < 2 else 0.028, g=1.0 if k < 2 else 0.3, faz=random.random(), r0=0.0, r1=1.0))
ks.kur("kol_simsek", sert=True)

# ------------------------------------------------ 3) hat: 16 m'lik yatay savurma izi (birim boy, Godot'ta Z ölçeklenir); kol yüksekliğinde
# sağa doğru açık geniş bant (iç kenar gövde, dış kenar yumruk yolu) + dış kenarda iki kırık kanal
h = Y2()
N = 40
yol = [Vector((0.35, u, 1.35)) for u in [i / (N - 1) for i in range(N)]]
bant = serit(yol, lambda u: 0.45 + 1.55 * u ** 0.6, lambda i, u: (1, 0, 0.08 * math.sin(i * 0.9)), g=1.0, af=lambda u: u)
h.ekle(bant)
for k in range(2):
    pts = []
    for i in range(24):
        u = i / 23
        pts.append(Vector((0.35 + (0.45 + 1.55 * u ** 0.6) * (0.9 - 0.25 * k) + random.uniform(-0.12, 0.12), u + random.uniform(-0.01, 0.01),
                           1.35 + random.uniform(-0.15, 0.15) * (1 - 0.5 * u))))
    h.ekle(kanal(pts, 0.11 - 0.04 * k, g=1.0 if k == 0 else 0.45, faz=random.random(), af=lambda u: u))
h.kur("hat", sert=True)

# ------------------------------------------------ 4) ağır toz kütleleri (katı, yuvarlak; patchy çözülür) 2 çeşit
for v in range(2):
    random.seed(140 + v)
    t = Y2()
    nn, mm = 10, 14
    hl = []
    for i in range(nn + 1):
        th = i / nn * math.pi
        hk = []
        for j in range(mm):
            ph = j / mm * math.tau
            d = Vector((math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph), math.cos(th)))
            r = 0.5 * (1.0 + 0.42 * noise.noise(d * 2.6 + Vector((v * 3.1, 0, 0))) + 0.14 * math.sin(ph * 3 + v) * math.sin(th * 2))
            p = Vector((d.x * r * 1.25, d.y * r, max(-0.12, d.z * r * 0.75)))
            hk.append(t.nokta(p, 1.0, 1.0 if d.z > 0.25 else 0.0, random.random(), 0.25 + 0.75 * noise.noise(d * 3.0 + Vector((0, v, 0))) * 0.5 + 0.375, (j / mm, i / nn)))
        hl.append(hk)
    for i in range(nn):
        for j in range(mm):
            t.F.append((hl[i][j], hl[i + 1][j], hl[i + 1][(j + 1) % mm], hl[i][(j + 1) % mm]))
    t.kur("toz%d" % v)

# ------------------------------------------------ 5) basınç boşalması: temas yönüne dik (XZ düzlemi, +Y'ye bakan) kırık halka + dışa çatallar
random.seed(95)
b = Y2()
pts = []
for i in range(33):
    a = i / 32 * math.tau
    r = 1.0 + random.uniform(-0.1, 0.1)
    pts.append(Vector((math.cos(a) * r, random.uniform(-0.05, 0.05), math.sin(a) * r)))
pts[-1] = pts[0]
b.ekle(kanal(pts, 0.14, g=1.0, faz=0.3, r0=0.0, r1=0.0, uc=1.0))
for k in range(9):
    a = k / 9 * math.tau + random.uniform(-0.2, 0.2)
    p0 = Vector((math.cos(a), 0, math.sin(a)))
    b.ekle(kanal(kirik(p0, p0 * random.uniform(1.6, 2.0) + Vector((0, random.uniform(0.1, 0.4), 0)), 5, 0.12), 0.07, g=0.4, faz=random.random(), r0=0.2, r1=1.0, uc=0.15))
b.kur("basinc", sert=True)

# ------------------------------------------------ 6) varışta fırlayan kesekler (temiz pahlı)
for k in range(3):
    kesek("kesek%d" % k, [0.22, 0.16, 0.12][k], 300 + k)

disa_aktar("biju_rairai_netsuto")
if "--onizle" in sys.argv:
    A = ["224CB8", "4FAFFF", "CBF9FF"]
    T = ["49362F", "90664B", "D0A274"]
    onizle_r("biju_rairai_netsuto", {"*": (A, 'e'), "toz0": (T, 'k'), "toz1": (T, 'k'), "kesek0": (T, 'k'), "kesek1": (T, 'k'), "kesek2": (T, 'k'), "kilif": (A, 'k')},
             yerlesim={"kilif": (-3, 0, 1.3), "kol_simsek": (-3, 0, 1.3), "hat": (0, -0.5, -1.3), "toz0": (5, 0, 0), "toz1": (6.5, 0, 0), "basinc": (5.5, 3, 1), "kesek0": (8, 0, 0), "kesek1": (8.8, 0, 0), "kesek2": (9.5, 0, 0)},
             acilar=[("ust", (2.5, 0.5, 12), (2.5, 0.5, 0), 14.0), ("yan", (2.5, -10, 1.5), (2.5, 0.5, 0.5), 14.0), ("kilif", (-6, -1, 2.5), (-3, 0.5, 1.3), 3.0)])
