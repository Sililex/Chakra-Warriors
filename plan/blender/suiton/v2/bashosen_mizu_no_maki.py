# Bashōsen: Mizu no Maki v2 (Suiton rehberi kart 066, palet W): yelpaze kanatları dıştan içe su şeritleri toplar; savuruşta paralel
# akıntılar önde tek dalgaya birleşir; 24 m genişliğinde dalga duvarı ileri koşar (kıvrılan tepe, kırılan dudakta köpük); sürüklenenlerin
# çevresinde V izleri açılıp arkadan kapanır; sonunda dalga yere kırılıp yayılır.
# Nesneler: serit (yelpaze çevresi sarmal şeritler), akinti (paralel dilli akıntı), dalga (duvar), tac (dalga sırtı sıçraması),
# viz (V izi), kir (kırılan yayılma). Çıkış: godot/data/fx_bashosen_mizu_no_maki.bin
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/suiton/v2")
from s6170_yardim import *

basla(66)

# ---------------------------------------------------------------- 1) dalga: kapalı kesit (ileri f, yükseklik h), X boyunca süpürülür. Ön = Blender +Y
PROF = [(-4.5, 0.0), (-3.0, 0.8), (-1.5, 2.4), (0.0, 3.8), (1.2, 4.6), (2.4, 4.5), (3.3, 3.9), (3.75, 3.0), (3.5, 2.45),
        (3.1, 2.75), (2.5, 3.35), (1.8, 3.5), (1.3, 3.0), (1.2, 2.0), (1.5, 1.0), (2.2, 0.25), (2.65, -0.25), (0.0, -0.35), (-3.0, -0.3)]
KOP = {5: 0.6, 6: 0.85, 7: 0.9, 8: 0.9, 9: 0.85, 10: 0.6, 15: 0.6, 16: 0.9}   # tepe dudağı ve yere vuran ön taban köpüklü
M = len(PROF)


def kesit_al(a):
    f = a / math.tau * M
    i = int(f) % M
    t = f - int(f)
    p0, p1 = PROF[i], PROF[(i + 1) % M]
    return (p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t), i


W = 12.0
yol = [Vector((-W + 2 * W * i / 20, 0, 0)) for i in range(21)]


def zarf(u):
    x = abs(u * 2 - 1)
    return max(0.05, 1 - x ** 3.5)


def k_dalga(u, a):
    (f, h), i = kesit_al(a)
    e = zarf(u) * (1 + 0.13 * math.sin(u * 17 + 0.5) + 0.06 * math.sin(u * 41))
    return (h * e, -(f * (0.85 + 0.15 * zarf(u)) + 0.15 * math.sin(u * 9)))   # x: yukarı (nrm=Z), z: bn = -Y → ileri


def c_dalga(u, a, p):
    (f, h), i = kesit_al(a)
    g = KOP.get(i, 0.0)
    if i in (6, 7, 8) and math.sin(u * 23 + i) < -0.6:
        g = 0.0   # dudakta kesik köpük
    return (g, 1.0 - 0.5 * abs(u * 2 - 1) ** 2)


dg = supur(yol, k_dalga, m=38, renk=c_dalga, nrm_fn=lambda u, p: Vector((0, 0, 1)), b=0.3)
for i, p in enumerate(dg.V):   # R: dudağa doğru artar (tepede salınım)
    dg.R[i] = min(1.0, max(0.0, (p.z - 2.0) / 2.4)) if p.y > 0.3 else 0.0
dg.kur("dalga")

# ---------------------------------------------------------------- 2) akıntı: yelpazeden çıkan beş yassı dil, önde (y=7) genişleyip yan yana kapanır
ak = S()
for k in range(5):
    xi = k - 2
    pts = [Vector((xi * (0.18 + 1.75 * u ** 1.3), 7.0 * u, 0.9 * (1 - u) + 0.25 + 0.35 * math.sin(u * math.pi))) for u in [i / 9 for i in range(10)]]
    ak.ekle(supur(pts, lambda u, a: (math.cos(a) * (0.12 + 0.12 * u), math.sin(a) * (0.12 + 1.0 * u) * 0.9), m=6,
                  nrm_fn=lambda u, p: Vector((0, 0, 1)),
                  renk=lambda u, a, p: (0.8 if (math.cos(a) > 0.5 and math.sin(u * 13 + k) > 0.3) else 0.0, 1.0 - 0.3 * u), b=k / 5, kapa=(True, False)))
for i, p in enumerate(ak.V):
    ak.R[i] = min(1.0, p.y / 7.0)
ak.kur("akinti")

# ---------------------------------------------------------------- 3) şeritler: yelpaze çevresinde dıştan içe dolanan dört su şeridi (XZ dik düzlem, Godot'ta yelpazeye)
sr = S()
for k in range(4):
    a0 = k / 4 * math.tau
    pts = []
    for i in range(14):
        u = i / 13
        r = 1.5 - 1.3 * u
        a = a0 + 2.4 * u
        pts.append(Vector((math.cos(a) * r, 0.25 * math.sin(u * 4 + k), math.sin(a) * r)))
    sr.ekle(supur(pts, lambda u, a: (math.cos(a) * (0.03 + 0.06 * u), math.sin(a) * (0.03 + 0.06 * u)), m=6,
                  renk=lambda u, a, p: (0.8 if u < 0.15 else 0.0, 0.3 + 0.7 * u), b=k / 4))
sr.kur("serit")

# ---------------------------------------------------------------- 4) taç: dalga sırtından kalkan dik sıçrama (6 kavisli dil, 2 m)
tc = S()
for k in range(6):
    yp = levha(0.5, 0.03, random.uniform(1.4, 2.1), 0.12, nu=5, nv=2, kivir=0.5, sivri=0.9,
               renk=lambda u, v, p: (0.85 if u > 0.55 else 0.0, 1.0 - 0.7 * u), b=random.random())
    a = (k - 2.5) * 0.32
    yp.don(lambda q, a=a: Matrix.Rotation(a, 3, 'Y') @ (Matrix.Rotation(-1.25, 3, 'X') @ q))
    tc.ekle(yp)
for i, p in enumerate(tc.V):
    tc.R[i] = min(1.0, max(0.0, p.z / 2.0))
tc.kur("tac")

# ---------------------------------------------------------------- 5) V izi: sürüklenenin önünde birleşip geriye (Blender -Y) açılan iki köpüklü sırt
vz = S()
for sx in (-1, 1):
    pts = [Vector((sx * 1.2 * u ** 0.9, 0.4 - 3.2 * u, 0.12 * (1 - u))) for u in [i / 8 for i in range(9)]]
    vz.ekle(supur(pts, lambda u, a: (math.cos(a) * (0.16 * (1 - 0.5 * u)), math.sin(a) * (0.22 * (1 - 0.6 * u))), m=6,
                  nrm_fn=lambda u, p: Vector((0, 0, 1)),
                  renk=lambda u, a, p: (0.85 if math.cos(a) > 0.0 else 0.0, 1.0 - 0.8 * u), b=0.5 + 0.2 * sx))
vz.kur("viz")

# ---------------------------------------------------------------- 6) kırılma: dalganın yere yığılıp ileri yayıldığı geniş, alçak, önü dilli örtü (24 x ~8 m)
kr = S()
yk = [Vector((-W + 2 * W * i / 24, 0, 0)) for i in range(25)]
KR = [(-3.0, 0.0), (-1.2, 0.9), (1.0, 1.3), (3.0, 0.9), (4.6, 0.35), (5.2, 0.0), (2.0, -0.15), (-1.5, -0.15)]


def k_kir(u, a):
    f_ = a / math.tau * len(KR)
    i = int(f_) % len(KR); t = f_ - int(f_)
    p0, p1 = KR[i], KR[(i + 1) % len(KR)]
    f, h = p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t
    dil = 1.0 + (0.35 * max(0.0, math.sin(u * 37)) ** 2 if f > 3.5 else 0.0)   # ön kenarda diller
    return (h * zarf(u), -(f * dil))


kr.ekle(supur(yk, k_kir, m=16, nrm_fn=lambda u, p: Vector((0, 0, 1)),
              renk=lambda u, a, p: (0.85 if (2 <= int(a / math.tau * 8) % 8 <= 4) else 0.0, 1.0 - 0.6 * abs(u * 2 - 1)), b=0.6))
kr.kur("kir")

disa_aktar("bashosen_mizu_no_maki", {"islak": islak_doku(128, 12.5)})
if "--onizle" in sys.argv:
    onizle_su("bashosen_mizu_no_maki", "sW", yerlesim={"dalga": (0, 0, 0), "akinti": (0, -16, 0), "serit": (-16, 0, 2), "tac": (0, 8, 3), "viz": (8, -8, 0), "kir": (0, 16, 0)},
              acilar=[("yan", (30, -2, 3), (0, 0, 2), 34), ("capraz", (-20, -22, 18), (0, 0, 1.5), 40), ("dalga", (-10, 14, 5), (0, 0, 2.5), 26)])
