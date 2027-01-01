# Bōchō Gudōdama v2 (Katon rehberi kart 37, palet O): ufku yavaşça örten TEK kusursuz koyu küre.
# Parçalar: kure (yarıçap 1, kesintisiz eğrisel yüzey; ince açık kenar gölgelendiricide sabit kalınlıkta), halka (etkin sınırda
# beliren ve içeri kapanan soluk ince yer halkası), pul (kenarın arkasında kaybolan silinen toz pulu), iz dokusu (silinmiş zemin).
# Çıkış: godot/data/fx_bocho_gudodama.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v2_kit import *

basla(37)


def kure(ad, R=1.0, m=48, n=28):
    """kutupları da düzgün, dikişsiz küre: tek ortak topoloji (form değişimi ölçekle)"""
    y = Yap()
    hal = []
    for i in range(1, n):
        th = math.pi * i / n
        hk = []
        for j in range(m):
            a = j / m * math.tau
            p = Vector((math.sin(th) * math.cos(a), math.sin(th) * math.sin(a), math.cos(th))) * R
            hk.append(y.nokta(p, 0.0, 0.0, 0.2, (j / m, i / n)))
        hal.append(hk)
    for i in range(len(hal) - 1):
        for j in range(m):
            y.F.append((hal[i][j], hal[i + 1][j], hal[i + 1][(j + 1) % m], hal[i][(j + 1) % m]))
    ust = y.nokta(Vector((0, 0, R)), 0.0, 0.0, 0.2, (0.5, 0.0))
    alt = y.nokta(Vector((0, 0, -R)), 0.0, 0.0, 0.2, (0.5, 1.0))
    for j in range(m):
        y.F.append((ust, hal[0][j], hal[0][(j + 1) % m]))
        y.F.append((alt, hal[-1][(j + 1) % m], hal[-1][j]))
    return y


# ---------------------------------------------------------------- 1) küre (2.6k üçgen; büyük yüzey tek katman, iç içe saydam kat yok)
kure("kure").kur("kure")

# ---------------------------------------------------------------- 2) sınır halkası: yerde yatay ince bant (yarıçap 1), iç kenar keskin
h = Yap()
M = 96
for j in range(M + 1):
    a = j / M * math.tau
    for k, (r, z) in enumerate(((0.965, 0.0), (1.0, 0.012), (1.012, 0.0))):
        h.nokta(Vector((math.cos(a) * r, math.sin(a) * r, z)), k / 2, 0.0, 0.8, (j / M, k / 2))
for j in range(M):
    o = j * 3
    h.F.append((o, o + 3, o + 4, o + 1))
    h.F.append((o + 1, o + 4, o + 5, o + 2))
h.kur("halka")

# ---------------------------------------------------------------- 3) silinen pul: köşeli ince yaprak (6 üçgen), kenarın arkasına çekilir
random.seed(5)
p = Yap()
pts = [Vector((0, 0, 0))] + [Vector((math.cos(a) * r, math.sin(a) * r * 0.55, random.uniform(-0.01, 0.01)))
                             for a, r in ((0.0, 0.06), (1.1, 0.045), (2.3, 0.05), (3.3, 0.065), (4.4, 0.04), (5.4, 0.05))]
for q in pts:
    p.nokta(q, 0.0, 0.0, 0.5, (0.5, 0.5))
for i in range(6):
    p.F.append((0, 1 + i, 1 + (i + 1) % 6))
p.kur("pul")

# ---------------------------------------------------------------- silinmiş zemin izi: düz soluk gri disk, keskin koyu kenar, çevrede ince açık çizgi
S = 256
px = [0.0] * (S * S * 4)
for yy_ in range(S):
    for xx in range(S):
        x = xx / S * 2 - 1; z = yy_ / S * 2 - 1
        r = math.hypot(x, z)
        i = (yy_ * S + xx) * 4
        if r < 0.80:      # pürüzsüz, silinmiş: tek düz ton (doku gürültüsü yok)
            px[i:i + 4] = [0.20, 0.20, 0.24, 0.78]
        elif r < 0.84:    # keskin koyu sınır
            px[i:i + 4] = [0.03, 0.03, 0.04, 0.95]
        elif r < 0.86:    # dar açık kenar
            px[i:i + 4] = [0.78, 0.79, 0.86, 0.85]
disa_aktar("bocho_gudodama", {"iz": (S, px)})
if "--onizle" in sys.argv:
    onizle("bocho_gudodama", "O", yerlesim={"kure": (0, 0, 1.0), "halka": (0, 0, 0), "pul": (2.2, 0, 0.3)},
           acilar=[("yan", (0, -8, 1.0), (0, 0, 1.0), 5.0), ("ust", (0, -0.01, 9), (0, 0, 0), 5.0)])
