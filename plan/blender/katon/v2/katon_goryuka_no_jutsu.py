# Katon: Gōryūka no Jutsu v2 (Katon rehberi kart 16): yukarı ayrılıp dik dalan KISA BOYUNLU ejder başları.
# Baş: yassı kafatası + açık alt çene (ayrı parça, dalışta açılır), V kaş, arkaya yatan iki boynuz, yanlara uzanan iki bıyık,
# beyaz-sıcak göz yumruları, üst çenede kısa dişler. Kısa boyun + geriye yatan alev yelesi ayrı (hızla uzar).
# Temas: iki bıyık yere yana açılır (biyik), ters taç (uçları dışa-aşağı devrilen diller), küçük yer alevi, yanık dokusu.
# Üç baş 6.000 üçgeni paylaşır. Çıkış: godot/data/fx_katon_goryuka_no_jutsu.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v2_kit import *
from k16_22_yardim import *

ID = "katon_goryuka_no_jutsu"
basla(16)

# ---------------------------------------------------------------- 1) kafa: kafatası + üst çene (+Y burun), dişler, kaş, göz, boynuz, bıyık
kafa = Yap()
# kafatası: arkada geniş ve basık, buruna doğru incelir (kesit: dikey rx, yatay ry)
pk = puruzsuz([(0, -0.55, 0.06), (0, -0.1, 0.1), (0, 0.4, 0.04), (0, 0.85, -0.02)], 10)
def kafa_r(u):
    v = 0.30 * (1 - 0.55 * u ** 1.3) if u > 0.2 else 0.24 + 0.3 * u
    h = 0.44 * (1 - 0.62 * u ** 1.1) if u > 0.15 else 0.32 + 0.8 * u
    return (v, h)
kt = tup(pk, kafa_r, m=12, bas=1.0, ton=0.72, evre=0.1)
r_kanal(kt, lambda r, v: r * 0.25)                       # katı baş: yırtılmaz
b_kanal(kt, lambda b, v, r: 0.46 + 0.3 * max(0.0, v.y) / 0.85 + (0.1 if v.z > 0.14 else 0.0))   # burun ve tepe sıcak
kafa.ekle(kt)
# üst çene dişleri: ağız kenarında kısa sivri diller (aşağı)
for s in (-1, 1):
    for k in range(4):
        yy = 0.2 + k * 0.17
        p0 = Vector((s * (0.30 - k * 0.05), yy, -0.1))
        d = tup([p0, p0 + Vector((0, 0.02, -0.08)), p0 + Vector((s * -0.01, 0.04, -0.17))], lambda u: (0.045 * (1 - u) + 0.004, 0.045 * (1 - u) + 0.004), m=4, ton=1.0)
        r_kanal(d, lambda r, v: 0.1)
        kafa.ekle(d)
# V kaş: burun sırtının ortasından geriye-dışa-yukarı iki kalın sırt (önden ve üstten V)
for s in (-1, 1):
    kp = puruzsuz([(s * 0.04, 0.5, 0.2), (s * 0.18, 0.25, 0.3), (s * 0.34, 0.0, 0.4), (s * 0.42, -0.18, 0.46)], 7)
    k = tup(kp, lambda u: (0.07 * (1 - 0.5 * u) + 0.01, 0.1 * (1 - 0.6 * u) + 0.01), m=5, ton=0.95, evre=0.3)
    r_kanal(k, lambda r, v: 0.15 + 0.4 * r)
    kafa.ekle(k)
# göz: kaşın altında beyaz-sıcak yumru
for s in (-1, 1):
    g = kutle("goz", 0.12, -0.12, 0.08, 1.15, loblar=3, lob_guc=0.1, kiv_guc=0.0, gurultu=0.02, m=8, n=5)
    donustur(g, (1.0, 1.0, 0.6), (0, 0, s * -25), (s * 0.3, 0.12, 0.24))
    r_kanal(g, lambda r, v: 0.0)
    kafa.ekle(g)
# boynuzlar: kafanın arkasından geriye yatarak yükselen, uçta hafif aşağı kıvrık (boğa değil, geriye süpürülmüş)
for s in (-1, 1):
    bp = puruzsuz([(s * 0.24, -0.25, 0.3), (s * 0.34, -0.6, 0.62), (s * 0.4, -1.0, 0.86), (s * 0.35, -1.4, 0.92), (s * 0.26, -1.7, 0.82)], 10)
    b = tup(bp, lambda u: (0.16 * (1 - u) ** 0.9 + 0.008, 0.13 * (1 - u) ** 0.9 + 0.008), m=6, ton=0.36, evre=0.5 + s * 0.1, dondur=0.6)
    r_kanal(b, lambda r, v: r * 0.6)
    kafa.ekle(b)
# bıyıklar: burun kenarından yana ve geriye uzayan, dalgalı ince diller
for s in (-1, 1):
    wp = puruzsuz([(s * 0.16, 0.78, -0.02), (s * 0.45, 0.6, -0.05), (s * 0.8, 0.2, 0.05), (s * 1.0, -0.35, -0.05), (s * 1.15, -0.9, 0.1)], 12)
    w = tup(wp, lambda u: (0.05 * (1 - u) + 0.006, 0.07 * (1 - u) + 0.006), m=5, ton=0.5, evre=0.7 + s * 0.1)
    kafa.ekle(w)
kafa.kur("kafa")

# ---------------------------------------------------------------- 2) alt çene (ayrı: dalışta açılır). Kök menteşede (0,-0.25,-0.05)
cn = Yap()
cp = puruzsuz([(0, -0.25, -0.05), (0, 0.2, -0.24), (0, 0.6, -0.5)], 8)
c = tup(cp, lambda u: (0.09 * (1 - 0.5 * u) + 0.01, 0.32 * (1 - 0.65 * u) + 0.02), m=10, ton=0.55, evre=0.2)
r_kanal(c, lambda r, v: r * 0.3)
cn.ekle(c)
for s in (-1, 1):
    for k in range(3):
        p0 = Vector((s * (0.22 - k * 0.05), 0.15 + k * 0.17, -0.12))
        d = tup([p0, p0 + Vector((0, 0.02, 0.08)), p0 + Vector((0, 0.03, 0.15))], lambda u: (0.04 * (1 - u) + 0.004, 0.04 * (1 - u) + 0.004), m=4, ton=1.0)
        r_kanal(d, lambda r, v: 0.1)
        cn.ekle(d)
cn.kur("cene")

# ---------------------------------------------------------------- 3) kısa boyun + geriye yatan yele (hızla Godot'ta uzar)
by = Yap()
np_ = puruzsuz([(0, -0.35, 0.0), (0, -0.9, -0.08), (0, -1.5, -0.02), (0, -2.1, 0.08)], 9)
bt = tup(np_, lambda u: (0.3 * (1 - 0.6 * u) + 0.02, 0.34 * (1 - 0.6 * u) + 0.02), m=10, ton=0.55, evre=0.4, dondur=1.5)
r_kanal(bt, lambda r, v: 0.2 + 0.8 * r)
by.ekle(bt)
for k in range(7):                       # yele dilleri: boyun sırtından ve yanlarından geriye-yukarı kıvrılır
    a = math.radians(-70 + k * 23)
    u0 = 0.1 + 0.11 * (k % 4)
    yy = -0.35 - 1.6 * u0
    p0 = Vector((math.sin(a) * 0.28, yy, math.cos(a) * 0.26))
    yon = Vector((math.sin(a) * 0.6, -0.5, math.cos(a) * 0.45)).normalized()
    ev = random.random()
    yp = egri(p0, yon, random.uniform(0.7, 1.2), 3.0, n=7, dalga=0.4, evre=ev)
    by.ekle(tup(yp, lambda u: (0.13 * (1 - u) ** 0.8 + 0.006, 0.16 * (1 - u) ** 0.8 + 0.006), m=5, bas=0.45, ton=0.35, evre=ev, dondur=0.8))
by.kur("boyun")

# ---------------------------------------------------------------- 4) uçuş kıvılcım parçası (yeleden kopan, kısa yanar)
p = tup(egri(Vector((0, 0, 0)), Vector((0.2, -0.3, 0.9)).normalized(), 0.5, 1.2, n=6, dalga=0.4, evre=0.2),
        lambda u: (0.1 * (1 - u) ** 0.8 + 0.006, 0.12 * (1 - u) ** 0.8 + 0.006), m=6, bas=0.55, ton=0.45)
p.kur("parca")

# ---------------------------------------------------------------- 5) ters taç: yerden çıkıp dışa ve aşağı devrilen 9 dil (yarıçap ~1, Godot'ta ölçeklenir)
random.seed(61)
tc = Yap()
for k in range(9):
    a = k / 9 * math.tau + random.uniform(-0.12, 0.12)
    d = Vector((math.cos(a), math.sin(a), 0))
    h = random.uniform(1.2, 1.9)
    r0 = 0.35
    pts = [d * r0, d * (r0 + 0.1) + Vector((0, 0, h * 0.45)), d * (r0 + 0.35) + Vector((0, 0, h * 0.85)),
           d * (r0 + 0.8) + Vector((0, 0, h * 0.95)), d * (r0 + 1.2) + Vector((0, 0, h * 0.7)), d * (r0 + 1.4) + Vector((0, 0, h * 0.35))]
    tc.ekle(tup(puruzsuz(pts, 10), lambda u: (0.26 * (1 - u) ** 0.8 + 0.01, 0.2 * (1 - u) ** 0.8 + 0.01), m=6, bas=0.6, ton=0.6, evre=random.random()))
# taban: alçak sıcak yumru
tb = kutle("tb", 0.5, -0.5, 0.55, 0.95, loblar=6, lob_guc=0.2, kiv_guc=0.08, gurultu=0.08, basik=0.8, m=14, n=8)
donustur(tb, (1.0, 0.45, 1.0), (90, 0, 0), (0, 0, 0.2))
r_kanal(tb, lambda r, v: r * 0.4)
tc.ekle(tb)
tc.kur("tac")

# ---------------------------------------------------------------- 6) yere açılan bıyık (tek kol; Godot iki yana aynalı koyar), +X dışa
bp = puruzsuz([(0.3, 0, 0.1), (1.2, 0.3, 0.25), (2.2, 0.15, 0.35), (3.1, -0.3, 0.3), (3.8, -0.9, 0.5)], 14)
tup(bp, lambda u: (0.2 * (1 - u) ** 0.7 + 0.01, 0.3 * (1 - u) ** 0.7 + 0.01), m=6, bas=0.5, ton=0.55, evre=0.3).kur("biyik")

# ---------------------------------------------------------------- 7) yerde kalan küçük alev öbeği (3 dil)
random.seed(71)
ya = Yap()
for k in range(3):
    a = k / 3 * math.tau + random.uniform(-0.3, 0.3)
    p0 = Vector((math.cos(a) * 0.25, math.sin(a) * 0.25, 0))
    pts = [p0 + Vector((math.cos(a) * 0.1 * i / 7 + 0.05 * math.sin(i + k), math.sin(a) * 0.1 * i / 7, 0.9 * (0.6 + 0.4 * k / 2) * i / 7)) for i in range(8)]
    ya.ekle(tup(pts, lambda u: (0.2 * (1 - u) ** 0.7 + 0.006, 0.2 * (1 - u) ** 0.7 + 0.006), m=6, bas=0.6, ton=0.55))
ya.kur("yer")

disa_aktar(ID, {"yanik": iz_dokusu(256, 16.0)})
if "--onizle" in sys.argv:
    onizle2(ID, "F", yerlesim={"cene": (0, 0, 0), "boyun": (0, 0, 0), "parca": (0, 3.5, 1.5), "tac": (0, -10, 0), "biyik": (4, -14, 0), "yer": (-4, -10, 0)},
           acilar=[("ust", (0, -6, 20), (0, -6, 0), 18.0), ("capraz", (-4, 5, 2.5), (0, -0.5, 0), 5.0), ("yan", (-9, -0.5, 0.3), (0, -0.5, 0.3), 5.0),
                   ("tac", (-7, -3, 4), (0, -10, 0.8), 9.0)])
