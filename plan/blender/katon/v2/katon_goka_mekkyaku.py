# Katon: Gōka Mekkyaku v2 (Katon rehberi kart 17): ufuk boyunca uzanan, ÜST ÇİZGİSİ PARÇALI alev duvarı.
# Duvar yan yana geçen geniş perdelerden kurulur (3 perde çeşidi; her birinin tepesi 3-5 dile ayrılır, yükseklikleri farklı),
# altta kesintisiz taban rulosu (tehdit sınırı), ağızdan merkezden iki yana açılan yelpaze nefes, bitişte merkezde yukarı taşan
# son sıcak kıvrım, arkada kalan alçak alev artığı, uzamış yanık izi. Büyük teknik: ~6.000 üçgen.
# Ölçü: perde 8 m geniş (X), 10 m yüksek (Z), önü +Y. Godot perdeleri cephe genişliğince dizer ve yüksekliklerini kare kare oynatır.
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v2_kit import *
from k16_22_yardim import *
from firca_kit import darbe

ID = "katon_goka_mekkyaku"
basla(17)

# ---------------------------------------------------------------- 1) perdeler: geniş gövde dili + tepede ayrılan diller
for v in range(3):
    random.seed(170 + v)
    pd = Yap()
    # gövde: tabanda 8 m geniş, yukarı doğru daralan yassı ana dil (öne hafif eğik), kök bandı sıcak
    gp = puruzsuz([(0, 0, 0), (0, 0.2, 1.6), (0.2 * (v - 1), 0.35, 3.2), (0.3 * (v - 1), 0.3, 4.4)], 8)
    gv = tup(gp, lambda u: (4.3 * (1 - 0.3 * u ** 3) + 0.1, 0.8 * (1 - 0.3 * u) + 0.05), m=14, bas=1.0, ton=0.6, evre=v * 0.3, kapa_bas=True)
    r_kanal(gv, lambda r, p: r * 0.35)
    b_kanal(gv, lambda b, p, r: 0.42 + 0.4 * max(0.0, 1.0 - p.z / 3.0) * (1.0 if p.y > 0.2 else 0.5))   # kökte sıcak sarı bant, üstte turuncu
    pd.ekle(gv)
    # tepe dilleri: farklı boy, bir kısmı öne bir kısmı geriye kıvrık; parçalı üst çizgi
    n = 3 + v % 2 + (1 if v == 2 else 0)
    for k in range(n):
        x0 = (k / (n - 1) - 0.5) * 6.4 + random.uniform(-0.4, 0.4)
        z0 = random.uniform(2.4, 3.6)
        boy = random.uniform(3.5, 6.5) * (1.3 if k == n // 2 else 1.0)
        on = random.choice((-1, 1)) * random.uniform(0.3, 1.0)
        pts = [Vector((x0, 0.2, z0)), Vector((x0 * 1.05, 0.2 + on * 0.2, z0 + boy * 0.35)),
               Vector((x0 * 1.1 + random.uniform(-0.6, 0.6), 0.2 + on * 0.6, z0 + boy * 0.7)),
               Vector((x0 * 1.12 + random.uniform(-0.8, 0.8), 0.2 + on * 1.3, z0 + boy))]
        gen = random.uniform(1.1, 1.7)
        pd.ekle(tup(puruzsuz(pts, 8), lambda u, gen=gen: (gen * (1 - u) ** 0.8 + 0.02, 0.5 * (1 - u) ** 0.8 + 0.02), m=6, bas=1.0, ton=0.62, evre=random.random()))
    # ön yüzde akış yönünde birkaç keskin sarı damar (yüzeyde yukarı)
    for k in range(3):
        x0 = random.uniform(-2.6, 2.6)
        pts = [Vector((x0, 0.75, 0.6)), Vector((x0 * 0.95, 0.85, 2.4)), Vector((x0 * 0.85, 0.8, 4.4))]
        dm = tup(puruzsuz(pts, 6), lambda u: (0.35 * (1 - u) + 0.03, 0.12, ), m=5, bas=1.0, ton=1.0, evre=random.random())
        pd.ekle(dm)
    pd.kur("perde%d" % v)

# ---------------------------------------------------------------- 2) taban rulosu: 8 m'lik kesintisiz alçak alev bandı (yan yana dizilir, uçları bindirilir)
random.seed(175)
tb = Yap()
pts = [Vector((-4.6 + 9.2 * i / 15, 0.4 + 0.15 * math.sin(i * 1.3), 0.9 + 0.12 * math.sin(i * 2.1))) for i in range(16)]
t = tup(pts, lambda u: (1.1 + 0.15 * math.sin(u * 19), 1.0), m=10, bas=1.0, ton=0.8, evre=0.4, kapa_bas=False)
r_kanal(t, lambda r, p: 0.15 + 0.1 * math.sin(p.x * 3))      # boylu boyunca katı (tehdit sınırı oynamaz)
tb.ekle(t)
for k in range(9):                                            # tabandan öne yalayan kısa diller
    x0 = -4.0 + k * 1.0 + random.uniform(-0.3, 0.3)
    yp = egri(Vector((x0, 0.9, 0.6)), Vector((0, 0.8, 0.6)).normalized(), random.uniform(1.0, 1.8), 0.0, n=6, dalga=0.4, evre=random.random())
    tb.ekle(tup(yp, lambda u: (0.45 * (1 - u) ** 0.8 + 0.01, 0.3 * (1 - u) ** 0.8 + 0.01), m=5, bas=0.6, ton=0.6))
tb.kur("taban")

# ---------------------------------------------------------------- 3) nefes: merkezden iki yana açılan 8 yırtık şerit; ortada nişan boşluğu (10 m, +Y)
random.seed(176)
nf = Yap()
for k in range(8):
    s = -1 if k < 4 else 1; q = k % 4
    a = math.radians(s * (7 + q * 9)); d = Vector((math.sin(a), math.cos(a), 0)); yn = Vector((d.y, -d.x, 0)); L = 10.0 - 1.1 * q + random.uniform(-0.8, 0.5)
    pts = [d * L * t + yn * s * 0.55 * math.sin(t * 3.4 + q) * t + Vector((0, 0, (0.35 - 0.3 * (q % 2)) * t + 0.35 * math.sin(t * 5 + k) * t)) for t in [i / 12 for i in range(13)]]
    ey = math.radians(random.uniform(25, 75) * (1 if q % 2 else -1))
    nf.ekle(darbe(pts, lambda u, q=q: (0.07 + 0.62 * u ** 0.8 * (1 - u ** 3.0)) * (1.1 - 0.13 * q) + 0.01, lambda u, ey=ey, yn=yn: yn * math.cos(ey + u) + Vector((0, 0, 1)) * math.sin(ey + u),
                  kavis=0.35, ton=0.62 - 0.07 * q, evre=k * 0.13, r_us=1.3))
nf.kur("nefes")

# ---------------------------------------------------------------- 4) son sıcak kıvrım: merkezden yukarı taşıp öne devrilen kalın dil (12 m)
random.seed(177)
kv = Yap()
pts = puruzsuz([(0, 0, 0), (0.3, 0.4, 4.0), (0.1, 1.2, 8.0), (-0.4, 3.0, 11.0), (-0.6, 5.0, 11.6), (-0.5, 6.4, 10.2)], 14)
kv.ekle(tup(pts, lambda u: (2.0 * (1 - u) ** 0.7 + 0.04, 1.3 * (1 - u) ** 0.7 + 0.04), m=10, bas=1.0, ton=0.85, evre=0.2))
for s in (-1, 1):
    pts2 = puruzsuz([(s * 0.8, 0.2, 3.0), (s * 2.0, 0.4, 6.0), (s * 2.6, 1.4, 8.4), (s * 2.4, 2.6, 9.0)], 9)
    kv.ekle(tup(pts2, lambda u: (0.8 * (1 - u) ** 0.8 + 0.02, 0.5 * (1 - u) ** 0.8 + 0.02), m=6, ton=0.6))
kv.kur("kivrim")

# ---------------------------------------------------------------- 5) artık: alçak, geniş yanan zemin öbeği (6 m çap), sık kısa diller
random.seed(178)
ak = Yap()
for k in range(11):
    a = random.uniform(0, math.tau); rr = random.uniform(0.3, 2.8)
    p0 = Vector((math.cos(a) * rr, math.sin(a) * rr, 0))
    h = random.uniform(0.6, 1.6) * (1.2 - rr / 4)
    pts = [p0 + Vector((0.05 * math.sin(i + k), 0.05 * math.cos(i), h * i / 6)) for i in range(7)]
    ak.ekle(tup(pts, lambda u: (0.35 * (1 - u) ** 0.7 + 0.01, 0.3 * (1 - u) ** 0.7 + 0.01), m=5, bas=0.6, ton=random.uniform(0.4, 0.65)))
ak.kur("artik")

disa_aktar(ID, {"yanik": iz_dokusu(256, 17.0, uzun=1.6)})
if "--onizle" in sys.argv:
    onizle2(ID, "F", yerlesim={"perde0": (-8, 0, 0), "perde1": (0, 0, 0), "perde2": (8, 0, 0), "taban": (0, 0, 0), "nefes": (0, -14, 0), "kivrim": (18, 0, 0), "artik": (0, -20, 0)},
            acilar=[("on", (2, 30, 6), (2, 0, 6), 36.0), ("capraz", (-20, 22, 14), (4, -4, 3), 40.0), ("ust", (2, -8, 40), (2, -8, 0), 44.0)])
