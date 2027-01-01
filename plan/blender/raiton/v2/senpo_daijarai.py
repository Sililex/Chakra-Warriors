# 100 Senpō: Daijarai (Raiton rehberi, palet D yeşil sennin yılanı #085C49 · #36DA87 · #C6FFCE): yeşil sennin akımından kıvrılan yılanlar.
# 1) govde: birim boy (y 0 kuyruk → 1 boyun) elektrik gövdesi; X kesitli ana omurga + iki yan sırt kanalı + ince lifler; Godot'taki
#    kendi gölgelendiricisi bu düz gövdeyi yılanın gerçek yoluna (eski hesaptaki sinüslü yol) her karede oturtur.
# 2) bas: koyu zümrüt üçgen üst çene kabuğu (iki göz BOŞLUĞU delik), 3) cene: alt çene, 4) bas_kenar: başın kenarında açık yeşil kontur
#    + göz çevresi halkaları, 5) dil: uzun çatallı dil. Baş -Y ekseninde boyuna bağlanır, +Y burun.
# Çıkış: godot/data/fx_senpo_daijarai.bin   Eksen: +Y ileri, +Z yukarı.
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2")
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/raiton/v2")
from v2_kit import *
from r91_yardim import *

basla(100)

# ------------------------------------------------ 1) gövde (kuyruk incelir, boyunda kalın); A: baştan kuyruğa çözülme sırası Godot'ta
g = Y2()
N = 40
ana = [Vector((0.0, i / (N - 1), 0.0)) for i in range(N)]
g.ekle(kanal(ana, 0.16, g=1.0, faz=0.0, uc=1.0, kok=0.25))
for k, s in enumerate([-1, 1]):
    pts = [Vector((s * 0.05 * (0.3 + 0.7 * u), u, 0.04 * math.sin(u * 23 + k))) for u in [i / (N - 1) for i in range(N)]]
    g.ekle(kanal(pts, 0.045, g=0.45, faz=0.3 + k * 0.3, uc=1.0, kok=0.3))
g.ekle(dallar(ana, 10, 0.16, 0.35, 0.02, g=0.05, u0=0.15, u1=0.95, n=4))
g.kur("govde", sert=True)


# ------------------------------------------------ 2-3) baş kabukları: ızgara üst yüz + alt yüz + kenar, göz delikleri atlanır
def kabuk(ad, boy, gen, ust, alt, delik=()):
    y = Y2()
    NU, NV = 11, 8
    def w(u):
        return gen * (0.55 + 0.45 * math.sin(min(1.0, u * 1.6) * math.pi * 0.5)) * (1.0 - u ** 2.2 * 0.92)
    top, bot = {}, {}
    for i in range(NU + 1):
        u = i / NU
        for j in range(NV + 1):
            v = j / NV * 2 - 1
            x = v * w(u)
            yy = -0.05 + u * boy
            z1 = ust * (1 - v * v) ** 0.6 * (1 - 0.55 * u)
            z0 = -alt * (1 - v * v) ** 0.6 * (1 - 0.6 * u)
            top[i, j] = y.nokta(Vector((x, yy, z1)), 1.0, 1.0 if abs(v) < 0.6 else 0.0, 0.0, 1.0, (u, (v + 1) / 2))
            bot[i, j] = y.nokta(Vector((x, yy, z0)), 0.3, 0.0, 0.0, 1.0, (u, (v + 1) / 2))
    def delikte(i, j):
        u = (i + 0.5) / NU; v = (j + 0.5) / NV * 2 - 1
        return any(((u - du) / 0.07) ** 2 + ((v - dv) / 0.2) ** 2 < 1.0 for du, dv in delik)
    for i in range(NU):
        for j in range(NV):
            if delikte(i, j):
                continue
            y.F.append((top[i, j], top[i, j + 1], top[i + 1, j + 1], top[i + 1, j]))
            y.F.append((bot[i, j], bot[i + 1, j], bot[i + 1, j + 1], bot[i, j + 1]))
    for i in range(NU):   # yan kenarlar
        y.F.append((top[i, 0], top[i + 1, 0], bot[i + 1, 0], bot[i, 0]))
        y.F.append((top[i, NV], bot[i, NV], bot[i + 1, NV], top[i + 1, NV]))
    for j in range(NV):   # arka ve burun kapakları
        y.F.append((top[0, j], bot[0, j], bot[0, j + 1], top[0, j + 1]))
        y.F.append((top[NU, j], top[NU, j + 1], bot[NU, j + 1], bot[NU, j]))
    return y


GOZ = [(0.36, -0.5), (0.36, 0.5)]
kabuk("bas", 0.62, 0.26, 0.11, 0.03, GOZ).kur("bas")
kabuk("cene", 0.52, 0.21, 0.02, 0.06).kur("cene")

# ------------------------------------------------ 4) kenar konturu + göz halkaları (açık yeşil, ışık)
k_ = Y2()
NU = 16
def wk(u):
    return 0.26 * (0.55 + 0.45 * math.sin(min(1.0, u * 1.6) * math.pi * 0.5)) * (1.0 - u ** 2.2 * 0.92)
for s in (-1, 1):
    pts = [Vector((s * wk(u) * 1.02, -0.05 + u * 0.62, 0.012)) for u in [i / NU for i in range(NU + 1)]]
    k_.ekle(kanal(pts, 0.03, g=1.0, faz=0.2, uc=0.6))
for du, dv in GOZ:
    cx = dv * wk(du); cy = -0.05 + du * 0.62
    pts = [Vector((cx + math.cos(a) * 0.05, cy + math.sin(a) * 0.045, 0.07)) for a in [i / 12 * math.tau for i in range(13)]]
    k_.ekle(kanal(pts, 0.022, g=1.0, faz=0.5, r0=1.0, r1=1.0, uc=1.0))
k_.kur("bas_kenar", sert=True)

# ------------------------------------------------ 5) çatallı dil: burundan öne uzun, sonunda iki ayrık uç
d_ = Y2()
govd = cr([Vector((0, 0.45, -0.01)), Vector((0, 0.75, 0.01)), Vector((0, 0.95, -0.02))], 8)
d_.ekle(kanal(govd, 0.03, g=0.6, faz=0.1, uc=0.8))
for s in (-1, 1):
    d_.ekle(kanal(cr([govd[-1], govd[-1] + Vector((s * 0.05, 0.1, 0.01)), govd[-1] + Vector((s * 0.09, 0.2, 0.03))], 6), 0.022, g=0.4, faz=0.4, r0=0.7, r1=1.0, uc=0.1))
d_.kur("dil", sert=True)

disa_aktar("senpo_daijarai")
if "--onizle" in sys.argv:
    DY = ["085C49", "36DA87", "C6FFCE"]
    KZ = ["C6FFCE", "36DA87", "053A2E"]
    onizle_r("senpo_daijarai", {"*": (DY, 'e'), "bas": (KZ, 'k'), "cene": (KZ, 'k')}, yerlesim={"govde": (-1.2, -0.5, 0), "cene": (0, 0, -0.08)},
             acilar=[("ust", (-0.3, 0.3, 4), (-0.3, 0.3, 0), 2.2), ("capraz", (1.5, -1.2, 1.0), (0, 0.3, 0), 1.4)])
