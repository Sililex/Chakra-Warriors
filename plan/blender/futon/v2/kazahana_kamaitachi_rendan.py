# Fūton: Kamaitachi Rendan v2 (Fūton rehberi kart 041, palet B): art arda beş KANCALI rüzgâr orağı.
# orak  : yatay, öne dışbükey ince kama hilal; iki ucu geriye ve içe kanca gibi kıvrılır; içte kısa ikinci ince çizgi (iç boşluk açık kalır)
# iz    : orağın kanca uçlarından ve ortasından geriye uzanan üç ince çizgi (ayrı kök; Godot'ta boyu mermiden, erken çarpmada kesilir)
# kesik : hedefte kalan tek ince düz çizgi;  yarim_s / yarim_g : ikiye ayrılan orağın iki yarısı (kancalar dışa savrulur)
# Çıkış: godot/data/fx_kazahana_kamaitachi_rendan.bin
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/futon/v2")
from f41_yardim import *

basla(41)
ID = "kazahana_kamaitachi_rendan"
UST = lambda u, p, t: (0, 0, 1)
MERKEZ = Vector((0, -0.55, 0))


def orak_yol(a0, a1, n):
    """merkez arkada; a=90° öne bakan tepe. a<10° ve a>170° kanca: yarıçap küçülür → uç içe ve geriye kıvrılır"""
    def rf(u):
        a = a0 + (a1 - a0) * u
        d = max(0.0, math.radians(12) - a, a - math.radians(168))
        return 1.0 - 0.62 * (d / math.radians(30)) ** 1.2
    return yay(MERKEZ, 1.0, a0, a1, n, r_fn=rf)


def orak_gen(a0, a1, tam_a0=math.radians(-18), tam_a1=math.radians(198)):
    def g(u):
        a = a0 + (a1 - a0) * u
        k = (a - tam_a0) / (tam_a1 - tam_a0)      # 0..1 bütün orak boyunca
        orta = math.sin(min(1.0, max(0.0, k)) * math.pi)
        return 0.035 + 0.27 * orta ** 1.4
    return g


def orak_G(a0, a1):
    def g(u, v):
        a = a0 + (a1 - a0) * u
        k = (a - math.radians(-18)) / math.radians(216)
        return 0.25 + 0.75 * math.sin(min(1.0, max(0.0, k)) * math.pi)
    return g


# ---------------------------------------------------------------- orak (tam)
y = Yap()
a0, a1 = math.radians(-18), math.radians(198)
serit(y, orak_yol(a0, a1, 30), orak_gen(a0, a1), UST, G=orak_G(a0, a1), B=0.2, sirt=0.16, kesit=4, r0=0.1, r1=0.1)
# iç ince çizgi: daha küçük yarıçap, kısa, arkada (iç boşluk korunur)
ic = yay(MERKEZ + Vector((0, -0.08, 0)), 0.72, math.radians(42), math.radians(138), 14)
serit(y, ic, lambda u: 0.02 + 0.06 * math.sin(u * math.pi), UST, G=0.35, B=0.6, sirt=0.1, kesit=3, r0=0.1, r1=0.1)
kur(y, "orak")

# ---------------------------------------------------------------- iki yarı (temas sonrası ayrılır): orta 90°'den bölünür
for ad, b0, b1 in (("yarim_s", math.radians(90), math.radians(198)), ("yarim_g", math.radians(90), math.radians(-18))):
    y = Yap()
    serit(y, orak_yol(b0, b1, 16), orak_gen(b0, b1), UST, G=orak_G(b0, b1), B=0.2, sirt=0.16, kesit=4, r0=0.1, r1=0.1)
    kur(y, ad)

# ---------------------------------------------------------------- iz: kanca uçlarının ve tepenin geriye uzanan ince çizgileri (kök 0 → kuyruk -1)
y = Yap()
for x, z, w in ((-0.62, 0.0, 0.035), (0.0, 0.0, 0.06), (0.62, 0.0, 0.035)):
    pts = [Vector((x * (1.0 - 0.15 * i / 11), -i / 11.0, z)) for i in range(12)]
    serit(y, pts, lambda u, w=w: w * (1.0 - 0.8 * u), UST, G=lambda u, v: 0.6 * (1 - u), B=0.5, sirt=0.1, kesit=3)
kur(y, "iz")

# ---------------------------------------------------------------- kesik: hedefte tek ince çizgi (X boyunca 2.4 m, ortası biraz kalın)
y = Yap()
pts = [Vector((-1.2 + 2.4 * i / 15, 0, 0.04 * math.sin(i / 15 * math.pi))) for i in range(16)]
serit(y, pts, lambda u: 0.012 + 0.05 * math.sin(u * math.pi) ** 0.7, lambda u, p, t: (0, 1, 0), G=lambda u, v: math.sin(u * math.pi), B=0.5, sirt=0.05, kesit=3, r0=0.1, r1=0.1)
kur(y, "kesik")

disa_aktar(ID)
if "--onizle" in sys.argv:
    onizle2(ID, "fB", yerlesim={"yarim_s": (3.2, 0, 0), "yarim_g": (3.2, 0, 0), "iz": (0, -0.25, 0), "kesik": (6, 0, 0)},
            acilar=[("ust", (2.5, -0.5, 12), (2.5, -0.4, 0), 8.5), ("capraz", (-3, 4, 3), (1.5, -0.5, 0), 8.0), ("arka", (0, -8, 0.4), (0, 0, 0), 4.0)])
