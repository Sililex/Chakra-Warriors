# Uchiha Ryū: Higasa no Mai v2 (Katon rehberi kart 35, palet F + kaynak refs/fx/uchiha_ryu_higasa_no_mai): tantō ucundan ayrılıp açılan ince alev halesi.
# tanto = elde tutulan kısa kılıç (+Y boyunca: sap 0..0.14, ağız 0.16..0.62); kaplama = ağız boyunca yalayıp geriye savrulan alev
# hale = çıkış yönüne dik düzlemde (XZ) yarıçap 4 m'lik İNCE hilal: ortası kalın, uçlar sivri, iç boşluk açık; dış kenarında arkaya (-Y)
#        savrulan kesik diller. Godot'ta yarıçap büyürken yay incelir (gölgelendirici). tuy = çarpan kesimden geriye savrulan ince turuncu tüy.
# Çıkış: godot/data/fx_uchiha_ryu_higasa_no_mai.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v2_kit import *
from yanik_doku import onizle2 as onizle

basla(35)

# ---------------------------------------------------------------- 1) tantō (metal: Godot'ta düz malzeme)
t = Yap()
sap = [Vector((0, 0.0, 0)), Vector((0, 0.07, 0)), Vector((0, 0.14, 0))]
t.ekle(tup(sap, lambda u: (0.018, 0.018), m=6, bas=1.0, ton=0.0, kapa_bas=True))
tsuba = [Vector((0, 0.14, 0)), Vector((0, 0.16, 0))]
t.ekle(tup(tsuba, lambda u: (0.045, 0.045), m=8, bas=0.6, ton=0.0))
bic = [Vector((0, 0.16 + 0.46 * i / 6, 0.006 * (i / 6) ** 2)) for i in range(7)]
t.ekle(tup(bic, lambda u: (0.022 * (1 - u ** 3) + 0.002, 0.005), m=4, bas=1.0, ton=0.0))
t.kur("tanto")

# ---------------------------------------------------------------- 2) ağız boyunca alev kaplaması: kesici kenardan çıkıp geriye savrulan diller
k = Yap()
for j in range(7):
    u0 = 0.2 + j * 0.065
    ev = random.random()
    pts = [Vector((0.02 + 0.03 * math.sin(v * 4 + ev * 6) * v, u0 - 0.06 * v, 0.02 + 0.22 * v * (1.0 - 0.3 * j / 6))) for v in [i / 5 for i in range(6)]]
    k.ekle(tup(pts, lambda v: (0.04 * (1 - v) ** 0.8 + 0.004, 0.03 * (1 - v) ** 0.8 + 0.004), m=5, bas=0.7, ton=0.7, evre=ev))
pts = [Vector((0, 0.17 + 0.45 * i / 9, 0.012)) for i in range(10)]
k.ekle(tup(pts, lambda v: (0.03, 0.012), m=5, bas=1.0, ton=0.85, kapa_bas=True))
k.kur("kaplama")

# ---------------------------------------------------------------- 3) hale: ince hilal (açı -105..105° üstten; yarıçap 4), uçları öne kıvrık
h = Yap()
N = 40; M = 6; R = 4.0; A = math.radians(105)
hal = []
for i in range(N + 1):
    u = i / N
    a = -A + 2 * A * u
    w = math.sin(math.pi * u) ** 0.7           # ortası kalın, uçlar sivri
    rd = Vector((math.sin(a), 0, math.cos(a)))
    c = rd * R + Vector((0, 0.9 * (abs(u - 0.5) * 2) ** 2, 0))   # uçlar öne (+Y) kıvrılır: hilal hafif çanak
    hk = []
    for j in range(M):
        th = j / M * math.tau
        p = c + rd * math.cos(th) * (0.32 * w + 0.02) + Vector((0, 1, 0)) * math.sin(th) * (0.07 * w + 0.01)
        # iç kenar sıcak (açık), dış kenar soğuk
        ton = 0.62 + 0.3 * (-math.cos(th)) * w
        hk.append(h.nokta(p, 0.0, u * 3.7 % 1.0, ton, (u, j / M)))
    hal.append(hk)
for i in range(N):
    for j in range(M):
        h.F.append((hal[i][j], hal[i][(j + 1) % M], hal[i + 1][(j + 1) % M], hal[i + 1][j]))
for j in range(M - 2):   # uç kapakları
    h.F.append((hal[0][0], hal[0][j + 1], hal[0][j + 2]))
    h.F.append((hal[N][0], hal[N][j + 2], hal[N][j + 1]))
for j in range(14):   # dış kenardan geriye savrulan kesik diller (kesik kenar)
    u = 0.08 + 0.84 * j / 13
    a = -A + 2 * A * u
    w = math.sin(math.pi * u) ** 0.7
    rd = Vector((math.sin(a), 0, math.cos(a)))
    tg = Vector((math.cos(a), 0, -math.sin(a)))
    p0 = rd * (R + 0.2 * w) + Vector((0, 0.9 * (abs(u - 0.5) * 2) ** 2, 0))
    boy = random.uniform(0.5, 1.0) * (0.5 + w)
    pts = [p0 + rd * 0.35 * v * boy + Vector((0, -1.0, 0)) * v * boy + tg * 0.15 * v * v for v in [i / 5 for i in range(6)]]
    h.ekle(tup(pts, lambda v, w=w: ((0.14 * w + 0.03) * (1 - v) ** 0.8 + 0.005, 0.05 * (1 - v) + 0.004), m=4, bas=1.0, ton=0.5))
h.kur("hale")

# ---------------------------------------------------------------- 4) tüy: kavisli ince turuncu dil (0.7 m)
pts = [Vector((0.08 * math.sin(v * 3), 0.7 * v, 0.12 * v * v)) for v in [i / 6 for i in range(7)]]
tup(pts, lambda v: (0.05 * math.sin(math.pi * min(1, v * 0.85 + 0.12)) + 0.004, 0.015), m=4, bas=1.0, ton=0.45).kur("tuy")

disa_aktar("uchiha_ryu_higasa_no_mai")
if "--onizle" in sys.argv:
    onizle("uchiha_ryu_higasa_no_mai", "F", yerlesim={"tanto": (-6, 0, 0), "kaplama": (-6, 0, 0), "tuy": (6, 0, 0)},
           acilar=[("on", (0, -12, 1.5), (0, 0, 1.5), 15.0), ("ust", (0, 0, 12), (0, 0, 0), 15.0), ("kilic", (-5.4, -0.3, 0.3), (-6, 0.4, 0), 1.0)])
