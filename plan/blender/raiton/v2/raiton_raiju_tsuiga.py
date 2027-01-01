# 031 Raiton: Raijū Tsuiga v2 (Raiton rehberi kart 031, palet D): iz süren tek yıldırım tazısı.
# Kapalı koyu ana gövde + kısmi elektrik damarları (rehber: tazıda uzun burun, öne uzanan göğüs, ince bel). Parçalar kendi
# eklem noktasında (oyun her kare döndürür: dörtnala koşu, baş hedefe döner, kuyruk kalçayı gecikmeli izler, çene kapanır).
# Çıkış: godot/data/fx_raiton_raiju_tsuiga.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r3140_yardim import *

basla(31)
T = lambda p: Matrix.Translation(-Vector(p))
SIRT = lambda u, a: 0.78 if math.sin(a) > 0.55 else 0.3

# ---------------------------------------------------------------- eklem noktaları (oyun bunları kullanır; gd'deki EKLEM ile aynı)
OMUZ = V(0, 0.22, 0.78)
KALCA = V(0, -0.66, 0.80)
BOYUN = V(0, 0.36, 0.92)
CENE = V(0, 0.70, 1.0)
KUYRUK = V(0, -0.90, 0.86)
DIRSEK = V(0, -0.04, -0.36)    # omuza göre
DIZ = V(0, 0.12, -0.30)        # kalçaya göre

# ---------------------------------------------------------------- gövde: kalça → ince bel → derin göğüs (A: önden arkaya belirir)
st = [((0, -0.97, 0.80), 0.06, 0.06), ((0, -0.86, 0.81), 0.16, 0.19), ((0, -0.70, 0.79), 0.19, 0.24), ((0, -0.52, 0.81), 0.165, 0.19),
      ((0, -0.36, 0.85), 0.14, 0.14), ((0, -0.20, 0.86), 0.15, 0.17), ((0, -0.02, 0.84), 0.19, 0.25), ((0, 0.16, 0.82), 0.21, 0.30),
      ((0, 0.32, 0.86), 0.19, 0.27), ((0, 0.44, 0.93), 0.12, 0.15)]
g = loft(st, m=20, G_fn=SIRT, A_fn=lambda u: 0.35 + 0.6 * u)
g.tasi(Matrix.Identity(4))
g.kur("govde")

# ---------------------------------------------------------------- baş + boyun (uzun burun) + öne yatık kulaklar
bs = [((0, 0.30, 0.86), 0.12, 0.15), ((0, 0.42, 0.94), 0.12, 0.14), ((0, 0.53, 1.01), 0.115, 0.13), ((0, 0.63, 1.06), 0.125, 0.13),
      ((0, 0.74, 1.07), 0.115, 0.11), ((0, 0.85, 1.04), 0.08, 0.08), ((0, 0.97, 1.01), 0.058, 0.06), ((0, 1.08, 0.99), 0.036, 0.042),
      ((0, 1.13, 0.985), 0.015, 0.02)]
b = loft(bs, m=16, G_fn=SIRT, A_fn=lambda u: 1.0)
for sx in (-1, 1):   # kulak: geniş üçgen taban kafatasında, ucu öne-yukarı yatık, yassı (yaprak)
    ku = [((sx * 0.07, 0.64, 1.13), 0.055, 0.02), ((sx * 0.085, 0.69, 1.20), 0.045, 0.016), ((sx * 0.095, 0.75, 1.27), 0.028, 0.011), ((sx * 0.1, 0.81, 1.32), 0.004, 0.004)]
    b.ekle(loft(ku, m=10, G_fn=lambda u, a: 0.8, A_fn=lambda u: 1.0))
b.tasi(T(BOYUN)).kur("bas")

# alt çene (menteşe noktasında)
ce = [((0, 0.70, 0.98), 0.06, 0.035), ((0, 0.82, 0.965), 0.055, 0.03), ((0, 0.94, 0.955), 0.04, 0.024), ((0, 1.05, 0.955), 0.018, 0.014)]
loft(ce, m=10, G_fn=lambda u, a: 0.3, A_fn=lambda u: 1.0).tasi(T(CENE)).kur("cene")

# ---------------------------------------------------------------- bacaklar (tek takım; oyun sağ/sol yerleştirir)
BACAK = {
    "on_ust": [((0, 0.02, 0.06), 0.065, 0.085), ((0, 0.0, -0.05), 0.08, 0.10), ((0, -0.02, -0.20), 0.058, 0.065), ((0, -0.04, -0.36), 0.042, 0.045)],
    "on_alt": [((0, 0.0, 0.03), 0.042, 0.042), ((0, 0.0, -0.18), 0.032, 0.034), ((0, 0.02, -0.33), 0.03, 0.03), ((0, 0.06, -0.39), 0.042, 0.026),
               ((0, 0.12, -0.40), 0.036, 0.018)],
    "arka_ust": [((0, -0.04, 0.08), 0.10, 0.13), ((0, 0.0, -0.06), 0.115, 0.15), ((0, 0.07, -0.20), 0.08, 0.09), ((0, 0.12, -0.30), 0.048, 0.05)],
    "arka_alt": [((0, 0.0, 0.03), 0.048, 0.05), ((0, -0.08, -0.12), 0.038, 0.045), ((0, -0.14, -0.22), 0.03, 0.032), ((0, -0.11, -0.40), 0.027, 0.028),
                 ((0, -0.08, -0.47), 0.032, 0.022), ((0, -0.01, -0.49), 0.036, 0.017)],
}
for ad, ist in BACAK.items():
    loft(ist, m=10, A_fn=lambda u: 0.8).kur(ad)

# kuyruk (kalçanın arkasından geriye ve hafif yukarı)
ky = [((0, 0.0, 0.0), 0.05, 0.05), ((0, -0.18, 0.06), 0.045, 0.045), ((0, -0.38, 0.08), 0.035, 0.035), ((0, -0.58, 0.05), 0.022, 0.022), ((0, -0.72, 0.01), 0.008, 0.008)]
loft(ky, m=8, A_fn=lambda u: 0.4).kur("kuyruk")

# ---------------------------------------------------------------- elektrik damarları (D, ışıksız kanal)
# gövde: sırt omurgası + kaburgalardan inen kısa damarlar + kalça yayı
dg = Y()
sirt = [V(0, y, z + rz + 0.012) for (_, y, z), rx, rz in [((0,) + s[0][1:], s[1], s[2]) for s in st[1:]]]
sirt = list(reversed(sirt))          # önden arkaya: R 0 → 1
ana = []
for i in range(len(sirt) - 1):
    ana += simsek_yol(sirt[i], sirt[i + 1], 2, 0.12, 10 + i)[:-1]
ana.append(sirt[-1])
dg.ekle(kanal(ana, lambda u: 0.05 - 0.02 * u, G=1.0, B=0.1))
rnd = random.Random(5)
for k, (y0, z0, rz, rx) in enumerate([(0.24, 0.82, 0.30, 0.21), (0.06, 0.84, 0.25, 0.19), (-0.12, 0.86, 0.18, 0.15), (-0.66, 0.79, 0.24, 0.19)]):
    for sx in (-1, 1):
        pts = []
        for i in range(7):
            a = math.pi / 2 - i / 6 * 1.6
            pts.append(V(sx * math.cos(a) * (rx + 0.012), y0 - i * 0.025 * (1 if k < 3 else -1), z0 + math.sin(a) * (rz + 0.012)))
        pts = [p + V(0, rnd.uniform(-0.02, 0.02), 0) for p in pts]
        dg.ekle(kanal(pts, lambda u: 0.03 * (1 - 0.7 * u) + 0.004, G=0.45, B=0.3 + 0.1 * k, R=(0.2 + 0.2 * k, 0.3 + 0.2 * k)))
dg.kur("damar_govde", sert=True)

# yele: sırttan ve boyundan geriye-yukarı kalkan ince lifler (G = 0: sık değişir)
yl = Y()
for i in range(26):
    u = i / 25
    y = 0.30 - u * 1.1
    z = 0.84 + 0.25 * (1 - u) ** 2 + 0.17
    if y > 0.0:
        z = 1.07 if y > 0.2 else 1.02
    p0 = V(rnd.uniform(-0.03, 0.03), y, z - 0.04)
    d = V(rnd.uniform(-0.25, 0.25), -0.7, 1.0).normalized()
    yl.ekle(kanal(simsek_yol(p0, p0 + d * rnd.uniform(0.1, 0.24), 2, 0.3, 100 + i), lambda u: 0.022 * (1 - u) + 0.003, G=0.0, B=rnd.random(), R=(u, u + 0.05)))
yl.kur("yele", sert=True)

# baş: kafatası üstünden buruna + kulağa + çene altı
db = Y()
db.ekle(kanal(simsek_yol(V(0, 0.40, 1.09), V(0, 1.10, 1.03), 3, 0.05, 7), lambda u: 0.04 - 0.025 * u, G=1.0, B=0.2))
for sx in (-1, 1):
    db.ekle(kanal(simsek_yol(V(sx * 0.06, 0.64, 1.16), V(sx * 0.1, 0.81, 1.33), 2, 0.1, 8 + sx), lambda u: 0.02 * (1 - u) + 0.003, G=0.45, B=0.5))
    db.ekle(kanal(simsek_yol(V(sx * 0.125, 0.60, 1.05), V(sx * 0.06, 0.94, 1.0), 2, 0.1, 9 + sx), lambda u: 0.018 * (1 - u) + 0.003, G=0.4, B=0.6))
db.tasi(T(BOYUN)).kur("damar_bas", sert=True)
dc = Y()
dc.ekle(kanal(simsek_yol(V(0, 0.72, 0.94), V(0, 1.05, 0.935), 2, 0.08, 12), lambda u: 0.022 * (1 - u) + 0.004, G=0.5, B=0.7))
dc.tasi(T(CENE)).kur("damar_cene", sert=True)

# bacak damarları: bacağın ön yüzünde, istasyonları izler (parça koordinatında)
for ad, ist in BACAK.items():
    on = [Vector(c) + V(0, rz + 0.008, 0) for c, rx, rz in ara_istasyon(ist, 2)]
    on = [p + V(random.uniform(-0.012, 0.012), random.uniform(0, 0.012), 0) if 0 < i < len(on) - 1 else p for i, p in enumerate(on)]
    dy = Y()
    dy.ekle(kanal(on, lambda u: 0.026 * (1 - 0.5 * u) + 0.004, G=0.7, B=0.4))
    dy.kur("damar_" + ad, sert=True)

# kuyruk: kuyruktan öteye uzayan üç akım teli
dk = Y()
for k in range(3):
    pts = simsek_yol(V(0, 0, 0.02), V((k - 1) * 0.14, -1.15, 0.12 + 0.1 * (k % 2)), 4, 0.12, 40 + k)
    dk.ekle(kanal(pts, lambda u: 0.035 * (1 - u) + 0.004, G=0.8 if k == 1 else 0.3, B=k * 0.3))
dk.kur("kuyruk_damar", sert=True)

# ---------------------------------------------------------------- oluşum kümesi: önde yoğun kısa şimşekler bir noktaya akar (burnun çıkacağı yer)
ol = Y()
for k in range(14):
    a = rnd.uniform(0, math.tau); e = rnd.uniform(-0.6, 0.8)
    p0 = V(math.cos(a) * math.cos(e), math.sin(a) * math.cos(e) * 0.6, math.sin(e)) * rnd.uniform(0.35, 0.75)
    ol.ekle(kanal(simsek_yol(p0, V(0, 0.15, 0), 3, 0.22, 200 + k), lambda u: 0.035 * (0.4 + 0.6 * u) + 0.004, G=0.3 + 0.5 * (k % 3 == 0), B=rnd.random(), R=(0.0, 1.0)))
ol.kur("olusum", sert=True)

# ---------------------------------------------------------------- boşalma: sırt hattı öne fırlar (kalın omurga + çatallar), R kökten uca
bo = Y()
om = simsek_yol(V(0, -1.0, 0.9), V(0, 2.6, 1.0), 5, 0.12, 300)
bo.ekle(kanal(om, lambda u: 0.09 * (1 - 0.6 * u) + 0.01, G=1.0, B=0.0))
bo.ekle(dallar(om, 9, 0.9, 0.3, G=0.45, gen0=0.045, tohum=301, aralik=(0.35, 0.95), alt_dal=1))
bo.kur("bosalma", sert=True)

# yerde temas kolları: yere yatık (yatay şerit + dik şerit), dışa kırık
yk = Y()
for k in range(7):
    a = k / 7 * math.tau + rnd.uniform(-0.3, 0.3)
    p1 = V(math.cos(a), math.sin(a), 0) * rnd.uniform(1.6, 2.6)
    yol = simsek_yol(V(0, 0, 0.03), p1 + V(0, 0, 0.03), 4, 0.25, 400 + k, yan=V(0, 0, 1))
    yol = [V(p.x, p.y, 0.03 + 0.02 * abs(math.sin(i))) for i, p in enumerate(yol)]
    yk.ekle(kanal(yol, lambda u: 0.07 * (1 - 0.75 * u) + 0.006, G=0.8 if k % 2 == 0 else 0.45, B=k / 7))
    yk.ekle(dallar(yol, 2, 0.6, 0.3, G=0.2, gen0=0.03, tohum=410 + k, aralik=(0.3, 0.8)))
yk.kur("yer_kol", sert=True)

# ---------------------------------------------------------------- dokular: Lichtenberg yanığı + pati izi
S = 256
yanik = lichtenberg(S, 31, kol=8, dal=3)
P = 64
pati = [0.0] * (P * P * 4)
for yy in range(P):
    for xx in range(P):
        x = xx / P * 2 - 1; z = yy / P * 2 - 1
        i = (yy * P + xx) * 4
        icinde = (x / 0.42) ** 2 + ((z + 0.25) / 0.36) ** 2 < 1.0
        for tx, tz in ((-0.45, 0.35), (-0.16, 0.6), (0.16, 0.6), (0.45, 0.35)):
            if (x - tx) ** 2 + (z - tz) ** 2 < 0.04:
                icinde = True
        if icinde:
            pati[i:i + 4] = [0.04, 0.06, 0.1, 0.8]
disa_aktar("raiton_raiju_tsuiga", {"yanik": (S, yanik), "pati": (P, pati)})

if "--onizle" in sys.argv:
    # tazıyı oyundaki gibi topla (önizleme)
    yer = {"bas": BOYUN, "damar_bas": BOYUN, "cene": BOYUN + (CENE - BOYUN), "damar_cene": CENE, "kuyruk": KUYRUK, "kuyruk_damar": KUYRUK,
           "on_ust": OMUZ + V(0.12, 0, 0), "damar_on_ust": OMUZ + V(0.12, 0, 0), "on_alt": OMUZ + DIRSEK + V(0.12, 0, 0), "damar_on_alt": OMUZ + DIRSEK + V(0.12, 0, 0),
           "arka_ust": KALCA + V(0.13, 0, 0), "damar_arka_ust": KALCA + V(0.13, 0, 0), "arka_alt": KALCA + DIZ + V(0.13, 0, 0), "damar_arka_alt": KALCA + DIZ + V(0.13, 0, 0),
           "olusum": V(0, 3.5, 1.0), "bosalma": V(0, 0, 3.0), "yer_kol": V(0, -4.5, 0)}
    G3 = ["2C6CC0", "143E80", "081A3C"]
    onizle_r("raiton_raiju_tsuiga",
             simsek={n: "D" for n in ("damar_govde", "yele", "damar_bas", "damar_cene", "damar_on_ust", "damar_on_alt", "damar_arka_ust", "damar_arka_alt", "kuyruk_damar", "olusum", "bosalma", "yer_kol")},
             govde={n: G3 for n in ("govde", "bas", "cene", "on_ust", "on_alt", "arka_ust", "arka_alt", "kuyruk")},
             yerlesim=yer,
             acilar=[("yan", (7, 0.3, 1.2), (0, 0.3, 1.2), 4.2), ("capraz", (4.5, 4.5, 2.6), (0, 0.2, 0.9), 3.4), ("parca", (9, 0, 2.5), (0, -1.0, 1.8), 9.5)])
