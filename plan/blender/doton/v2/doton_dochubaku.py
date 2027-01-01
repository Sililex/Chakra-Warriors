# Doton: Dochūbaku v2 (Doton rehberi kart 058): yerin altından kırılan dik patlama. Palet T.
# Parçalar: kabar (patlamadan önce kabaran yumuşak toprak kubbesi), tas_plaka0..3 (kubbenin yarılan kalın dilimleri: üstü ışık alan
# toprak, yanı katmanlı, altı koyu kök — yukarı yararken koyu alt yüzler görünür), sutun (alttan yükselen ince toz sütunu, kuru),
# cukur (kalan çukur + kabarık kenar), tas_kenar (çukur kenarına dikilen pahlı kırıklar), tas_parca0..1 (savrulan küçük parçalar).
# Etki alanı 3.5 m (oyundaki vuruş yarıçapı): kabar 1.7 m, plakalar 3-3.5 m'ye iner, çukur kenarı 2.4 m. Çıkış: godot/data/fx_doton_dochubaku.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from d57_yardim import *

basla(58)

# ---- kabar: kabaran kubbe (merkez 0.55 m), kenarı yere gömülü
lob_disk(1.75, 0.55, n=26, m=5, lob=5, lob_g=0.08, tohum=0.4, alt=-0.15, r_ust=1.0, kenar=0.45).kur("kabar")

# ---- tas_plaka: kubbenin dilimleri (dış yön +X), ağırlık merkezi kökte; kalınlık 0.42
KAT = [(0.25, 0.08, 0.2), (0.8, 0.6, 0.3), (1.0, 0.85, 0.7)]   # altı koyu kök, orta ana yüz, üstte ışık alan ince toprak şeridi
for k in range(4):
    random.seed(580 + k)
    aci = math.radians(random.uniform(70, 95))
    r0, r1 = 0.15, random.uniform(1.6, 1.85)
    ol = []
    n_dis = 5
    for i in range(n_dis + 1):   # dış kenar: birkaç geniş kırık
        a = -aci / 2 + aci * i / n_dis
        rr = r1 * (1 + (random.uniform(-0.08, 0.06) if 0 < i < n_dis else 0))
        ol.append((math.cos(a) * rr, math.sin(a) * rr))
    ol.append((math.cos(aci / 2) * r0 * 2.2, math.sin(aci / 2) * r0 * 2.2))
    ol.append((r0, 0.0))
    ol.append((math.cos(-aci / 2) * r0 * 2.2, math.sin(-aci / 2) * r0 * 2.2))
    ol = list(reversed(ol))
    p = prizma(ol, 0.42, 0.07, (1.0, 0.7), (0.05, 0.1), kat=KAT, b=k / 4)
    p.don(rot=(90, 0, 0))   # kalınlık Z (üst +Z ışık alan, alt -Z koyu kök)
    m = sum(p.V, Vector()) / len(p.V)
    p.don(kay=(-m.x, -m.y, -m.z))
    p.kur("tas_plaka%d" % k)

random.seed(5800)
# ---- sutun: alttan yükselen ince toz sütunu (kuru, kesik lob kenarlı); A aşağıdan yukarı (önce dip çözülür)
s = Yum()
N, M = 12, 14
hal = []
for i in range(M + 1):
    u = i / M
    z = 6.0 * u
    r = 0.42 + 0.45 * u ** 0.8
    hk = []
    for j in range(N):
        a = j / N * math.tau + u * 1.4
        k_ = 1 + 0.22 * math.sin(a * 3 + u * 9) * u + 0.12 * noise.noise(Vector((math.cos(a), math.sin(a), u * 4)))
        hk.append(s.nokta((math.cos(a) * r * k_, math.sin(a) * r * k_, z), 0.85, 0.3, j / N, 0.1 + 0.9 * u, (u, j / N)))
    hal.append(hk)
ust = s.nokta((0, 0, 6.35), 0.9, 0.3, 0.5, 1.0)
for i in range(M):
    for j in range(N):
        s.F.append((hal[i][j], hal[i][(j + 1) % N], hal[i + 1][(j + 1) % N], hal[i + 1][j]))
for j in range(N):
    s.F.append((hal[M][j], hal[M][(j + 1) % N], ust))
s.kur("sutun")

# ---- cukur: kalan çukur (koyu dip) + kabarık kenar (ışık alan sırt); A kenardan içe
c = Yum()
N2 = 30
prof = [(0.0, 0.04, 0.02, 0.2), (0.7, 0.05, 0.05, 0.3), (1.35, 0.1, 0.3, 0.6), (1.85, 0.22, 1.0, 0.9), (2.15, 0.26, 1.0, 1.0),
        (2.5, 0.08, 0.7, 0.6), (2.75, -0.06, 0.4, 0.3)]
rings = []
for (r, z, R, A) in prof:
    hk = []
    for j in range(N2):
        a = j / N2 * math.tau
        k_ = 1 + 0.07 * math.sin(a * 5 + 1.3) + 0.05 * noise.noise(Vector((math.cos(a) * 1.5, math.sin(a) * 1.5, 0.7)))
        hk.append(c.nokta((math.cos(a) * r * k_, math.sin(a) * r * k_, z), R, 0.75 if R >= 1.0 else 0.3, 0.5, A, (r, j / N2)))
    rings.append(hk)
for i in range(len(rings) - 1):
    for j in range(N2):
        c.F.append((rings[i][j], rings[i + 1][j], rings[i + 1][(j + 1) % N2], rings[i][(j + 1) % N2]))
from d57_yardim import _yuzey_yukari
_yuzey_yukari(c)
c.kur("cukur")

# ---- tas_kenar: çukur kenarına dışa yatık dikilen 7 pahlı kırık (tek nesne)
ke = Duz()
for k in range(7):
    a = k / 7 * math.tau + random.uniform(-0.2, 0.2)
    w, h = random.uniform(0.45, 0.7), random.uniform(0.45, 0.75)
    ol = [(-w / 2, -0.3), (w / 2, -0.3), (w * 0.35, h * random.uniform(0.7, 0.95)), (random.uniform(-0.1, 0.1), h), (-w * 0.4, h * 0.75)]
    p = prizma(ol, 0.22, 0.05, (0.9, 0.7), (0.4, 0.3), kat=[(0.5, 0.3, 0.3), (1.0, 0.8, 0.5)], b=k / 7)
    p.don(rot=(0, 0, 0))
    p.don(rot=(-random.uniform(20, 35), 0, 0))           # dışa yatık
    p.don(rot=(0, 0, math.degrees(a) - 90), kay=(math.cos(a) * 2.05, math.sin(a) * 2.05, 0.05))
    ke.ekle(p)
ke.kur("tas_kenar")

# ---- tas_parca: savrulan küçük pahlı parçalar (0.25-0.3 m)
for k in range(2):
    random.seed(5900 + k)
    ol = [(math.cos(a) * random.uniform(0.11, 0.16), math.sin(a) * random.uniform(0.1, 0.15)) for a in [i / 5 * math.tau for i in range(5)]]
    p = prizma(ol, 0.18, 0.035, (1.0, 0.75), (0.1, 0.2), kat=[(1.0, 0.6, 0.3)])
    p.kur("tas_parca%d" % k)

disa_aktar("doton_dochubaku")
if "--onizle" in sys.argv:
    yer = {"kabar": (-5, 0, 0), "sutun": (0, 3.5, 0), "cukur": (0, 0, 0), "tas_kenar": (0, 0, 0),
           "tas_plaka0": ((4.5, 0, 0.6), (0, 0, 0)), "tas_plaka1": ((4.5, -2.5, 0.6), (0, 160, 0)), "tas_plaka2": ((6.8, 0, 0.6), (0, 0, 30)),
           "tas_plaka3": ((6.8, -2.5, 0.6), (40, 0, 0)), "tas_parca0": (-5, -3, 0.2), "tas_parca1": (-4, -3, 0.2)}
    onizle_d("doton_dochubaku", "T", yerlesim=yer, camur=["sutun"], acilar=[
        ("ust", (0.5, 0, 20), (0.5, 0.001, 0), 15.0),
        ("yan", (0.5, -20, 2.0), (0.5, 0, 2.0), 15.0),
        ("capraz", (-9, -12, 8), (0.5, 0, 1.0), 13.0),
        ("yakin", (3, -6, 3), (5.5, -1, 0.5), 5.0),
    ])
