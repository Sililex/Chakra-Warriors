# Susanoo: Gōkakyū v2 (Katon rehberi kart 48, palet F): Susanoo çenesinden doğan iri, çok katlı ateş topu.
# Birim yarıçap (Godot'ta R = 1.6 + 0.5 S ile ölçeklenir). Eksen: +Y uçuş yönü (Godot -Z), +Z yukarı.
#   cekirdek : içte sıcak, loblu çekirdek (küre değil)
#   katman   : orta kat: tabanı ağır (aşağıya sarkan iri loblar), önü basık kütle öbeği
#   dis      : dış kat: alt yanlardan çıkıp yukarı ve geriye kıvrılan kalın alev dilleri (tepe kıvrımları yükselir)
#   tac      : boğazın ball'a bağlandığı arka yarıda kalın taç (geriye açılan halka diller)
#   bogaz    : ağızdan topa uzanan kalın boğaz (boy 1, +Y; topa doğru genişler)
#   dis_hatti: hazırlıkta Susanoo'nun diş hattının önünde toplanan yatay alev bandı (genişlik 1, X ekseni)
#   yayilma  : çarpmada alt yarının yere yayılan yassı alev tabakası (yarıçap 1)
#   ada0/ada1: etkin alanda kalan bağımsız alev adaları (boy ~1)
#   yanik dokusu
# Çıkış: godot/data/fx_susanoo_gokakyu.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v2_kit import *

ID = "susanoo_gokakyu"
basla(48)


def kaydir(y, d, olc=(1, 1, 1)):
    y.V = [Vector((v.x * olc[0], v.y * olc[1], v.z * olc[2])) + d for v in y.V]
    return y


# ---------------------------------------------------------------- 1) çekirdek
kaydir(kutle("cekirdek", 0.6, -0.55, 0.52, 0.9, loblar=4, kivrim=6, lob_guc=0.14, kiv_guc=0.05, gurultu=0.06, basik=0.6, evre=0.15, m=16, n=12), Vector((0, 0, -0.05))).kur("cekirdek")

# ---------------------------------------------------------------- 2) orta kat: ağır taban (aşağı sarkan loblar) + önü basık ana kütle
k = Yap()
k.ekle(kutle("k0", 0.9, -0.95, 0.82, 0.6, loblar=6, kivrim=8, lob_guc=0.2, kiv_guc=0.06, gurultu=0.08, basik=0.55, evre=0.4, m=16, n=12))
for i in range(4):   # alttaki ağır loblar
    a = math.radians(-90 + (i - 1.5) * 38)
    k.ekle(kaydir(kutle("l%d" % i, 0.42, -0.5, 0.42, 0.55, loblar=4, kivrim=5, lob_guc=0.18, kiv_guc=0.05, gurultu=0.06, basik=0.7, evre=0.2 + i * 0.17, m=10, n=8),
                  Vector((math.cos(a) * 0.48, -0.1 - 0.08 * i, math.sin(a) * 0.52)), (1, 1, 0.85)))
k.kur("katman")

# ---------------------------------------------------------------- 3) dış kat: alt yanlardan yukarı-geriye kıvrılan kalın diller; tepede yükselen kıvrımlar
d = Yap()
for i in range(9):
    a = math.radians(-150 + i * 37 + random.uniform(-8, 8))        # yan ve alt: kök çevrede
    yy = random.uniform(-0.3, 0.45)
    p0 = Vector((math.cos(a) * 0.8, yy, math.sin(a) * 0.82))
    yon = Vector((math.cos(a) * 0.5, -0.4, 0.75)).normalized()     # yukarı ve geriye
    boy = random.uniform(0.9, 1.5) * (1.15 if math.sin(a) > 0 else 0.85)
    yol = egri(p0, yon, boy, 2.2, n=9, dalga=0.5, evre=random.random())
    yol = [Vector((p.x, p.y, p.z + 0.25 * (j / 8) ** 2)) for j, p in enumerate(yol)]   # uçlar tepeye kıvrılır
    kal = random.uniform(0.2, 0.3)
    d.ekle(tup(yol, lambda u, kal=kal: (kal * (1 - u) ** 0.8 + 0.01, kal * 0.75 * (1 - u) ** 0.8 + 0.01), m=6, bas=0.8, ton=0.45, evre=random.random(), dondur=0.6))
for i in range(3):   # tepe kıvrımları: üstten geriye büklüm
    p0 = Vector((random.uniform(-0.35, 0.35), random.uniform(-0.2, 0.4), 0.85))
    yol = egri(p0, Vector((random.uniform(-0.2, 0.2), -0.3, 1.0)).normalized(), random.uniform(0.7, 1.1), 3.0, n=9, dalga=0.6, evre=random.random())
    d.ekle(tup(yol, lambda u: (0.22 * (1 - u) ** 0.8 + 0.01, 0.16 * (1 - u) ** 0.8 + 0.01), m=6, bas=0.8, ton=0.5, evre=random.random(), dondur=0.8))
d.kur("dis")

# ---------------------------------------------------------------- 4) taç: arka yarıda geriye açılan kalın halka diller
t = Yap()
for i in range(8):
    a = i / 8 * math.tau + random.uniform(-0.15, 0.15)
    p0 = Vector((math.cos(a) * 0.62, -0.55, math.sin(a) * 0.62))
    yon = Vector((math.cos(a) * 0.7, -0.8, math.sin(a) * 0.7 + 0.2)).normalized()
    yol = egri(p0, yon, random.uniform(0.6, 0.95), 0.8, n=8, dalga=0.35, evre=random.random())
    t.ekle(tup(yol, lambda u: (0.2 * (1 - u) ** 0.75 + 0.01, 0.14 * (1 - u) ** 0.75 + 0.01), m=5, bas=0.8, ton=0.55, evre=random.random()))
t.kur("tac")

# ---------------------------------------------------------------- 5) boğaz: ağız (y=0, ince) → top (y=1, kalın); burulmuş yassı kesit
pts = [Vector((0.03 * math.sin(i * 0.9), i / 11, 0.02 * math.cos(i * 1.1))) for i in range(12)]
b = tup(pts, lambda u: (0.12 + 0.4 * u ** 1.3, 0.1 + 0.34 * u ** 1.3), m=10, bas=1.0, ton=0.75, evre=0.3, kapa_bas=True, dondur=1.5)
b.R = [0.15 * (1 - r) for r in b.R]   # boğazın ucu (topa giren kısım) yırtılmasın: R ters ve küçük
b.kur("bogaz")

# ---------------------------------------------------------------- 6) diş hattı: yatay alev bandı (X boyunca genişlik 1), dişlerin önünde
dh = Yap()
for i in range(7):
    x = -0.5 + i / 6
    p0 = Vector((x, 0.0, 0.0))
    yol = egri(p0, Vector((x * 0.6, 0.6, 0.5)).normalized(), random.uniform(0.18, 0.32) * (1.2 - abs(x)), 1.0, n=7, dalga=0.4, evre=random.random())
    dh.ekle(tup(yol, lambda u: (0.08 * (1 - u) ** 0.8 + 0.005, 0.06 * (1 - u) ** 0.8 + 0.005), m=5, ton=0.7))
bant = [Vector((-0.52 + i / 13 * 1.04, 0.0, 0.03 * math.sin(i * 1.4))) for i in range(14)]
dh.ekle(tup(bant, lambda u: (0.07, 0.05), m=6, ton=0.85))
dh.kur("dis_hatti")

# ---------------------------------------------------------------- 7) yayılma: yere yayılan yassı alev tabakası (loblu kenar + kısa diller)
random.seed(4807)
y = Yap()
HN, AN = 5, 30
hk = []
for i in range(HN + 1):
    r = 0.12 + 0.88 * i / HN
    hk.append([y.nokta(Vector((math.cos(j / AN * math.tau) * r * (1 + 0.12 * math.sin(j * 0.9 + 1) * r), math.sin(j / AN * math.tau) * r * (1 + 0.12 * math.sin(j * 0.9 + 1) * r),
                               0.18 * (1 - r) ** 1.5 + 0.02)), r, 0.4, 0.62, (r, j / AN)) for j in range(AN)])
c0 = y.nokta(Vector((0, 0, 0.2)), 0.0, 0.4, 0.7, (0, 0.5))
for j in range(AN):
    y.F.append((c0, hk[0][j], hk[0][(j + 1) % AN]))
for i in range(HN):
    for j in range(AN):
        q = (j + 1) % AN
        y.F.append((hk[i][j], hk[i + 1][j], hk[i + 1][q], hk[i][q]))
for i in range(12):
    a = i / 12 * math.tau + random.uniform(-0.2, 0.2)
    r = random.uniform(0.45, 0.95)
    p0 = Vector((math.cos(a) * r, math.sin(a) * r, 0.02))
    yol = egri(p0, Vector((math.cos(a) * 0.6, math.sin(a) * 0.6, 0.8)).normalized(), random.uniform(0.2, 0.4), 0.0, n=6, dalga=0.3, evre=random.random())
    y.ekle(tup(yol, lambda u: (0.08 * (1 - u) + 0.004, 0.06 * (1 - u) + 0.004), m=5, ton=0.5))
y.kur("yayilma")

# ---------------------------------------------------------------- 8) alev adaları (2 çeşit)
for vv in range(2):
    random.seed(4820 + vv)
    ad = Yap()
    for q in range(4 + vv):
        a = q / (4 + vv) * math.tau + random.uniform(-0.4, 0.4)
        p0 = Vector((math.cos(a) * 0.15, math.sin(a) * 0.15, 0))
        yol = egri(p0, Vector((math.cos(a) * 0.3, math.sin(a) * 0.3, 1.0)).normalized(), random.uniform(0.55, 1.0), 0.0, n=8, dalga=0.5, evre=random.random())
        ad.ekle(tup(yol, lambda u: (0.15 * (1 - u) ** 0.8 + 0.005, 0.11 * (1 - u) ** 0.8 + 0.005), m=6, ton=random.uniform(0.45, 0.65)))
    ad.kur("ada%d" % vv)

# ---------------------------------------------------------------- yanık izi
S = 256
px = [0.0] * (S * S * 4)
for yy in range(S):
    for xx in range(S):
        x = xx / S * 2 - 1; z = yy / S * 2 - 1
        r = math.hypot(x, z); a = math.atan2(z, x)
        sinir = 0.74 + 0.15 * noise.noise(Vector((math.cos(a) * 1.7, math.sin(a) * 1.7, 5.3))) + 0.06 * math.sin(a * 8)
        n2 = noise.noise(Vector((x * 5, z * 5, 3.1)))
        i = (yy * S + xx) * 4
        if r < sinir + 0.05 * n2:
            kk = r / sinir
            ton = 0.05 if kk < 0.55 + 0.15 * n2 else (0.12 if kk < 0.85 else 0.2)
            px[i:i + 4] = [ton * 1.25, ton * 0.85, ton * 0.6, 0.92 if kk < 0.85 else 0.7]
        elif r < sinir + 0.12 and n2 > 0.1:
            px[i:i + 4] = [0.22, 0.15, 0.1, 0.55]
disa_aktar(ID, {"yanik": (S, px)})
if "--onizle" in sys.argv:
    bpy.data.objects["bogaz"].location = (0, -2.6, 0)
    onizle(ID, "F", yerlesim={"dis_hatti": (3.5, 1.5, 0), "yayilma": (4.0, -1.5, -0.8), "ada0": (6.0, 1.0, -0.8), "ada1": (6.3, -0.3, -0.8)},
           acilar=[("yan", (-9, 0, 0.5), (0, 0, 0.3), 4.6), ("capraz", (-5, 5, 3), (1.5, -0.5, 0), 9.0), ("ust", (2, -0.5, 12), (2, -0.5, 0), 10.0)])
