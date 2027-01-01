# Fūma Shuriken: Kage Fūsha v2 (Fūton rehberi kart 036, palet D): dört kıvrık metal kanat, açık göbek (merkez deliği korunur).
# govde: yatay (XY) düzlemde birim yarıçaplı Fūma shuriken: göbek halkası (delik 0.09) + dört süpürülmüş kanat; kenarlar bilenmiş
#        (açık çelik bant), gövde koyu çelik; katı, ışık alır. Oyunda 2.3 m yarıçapa ölçeklenir.
# iz: dönüş kavsini izleyen yatay hava şeridi (birim yarıçap, 100°; baş = shuriken, kuyruk incelir)
# Çıkış: godot/data/fx_fuma_kaze_guruma.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from f31_40_yardim import *

basla(36)

KOYU = (0.2, 0.22, 0.25)
ACIK = (0.78, 0.81, 0.84)
y = YapA()


def kanat(a0):
    """kökten uca süpürülen kanat; üst + alt yüz, ortada sırt, kenar keskin"""
    nu, nv = 8, 5
    ust, alt = [], []
    for i in range(nu):
        u = i / (nu - 1)
        r = 0.2 + 0.8 * u
        sup = a0 - 0.95 * u ** 1.4                   # uca doğru geriye süpürülür
        gen = 0.3 * (1 - u) ** 0.9 * (1 + 0.6 * math.sin(math.pi * min(1, u * 1.6))) + 0.006
        r1, r2 = [], []
        for j in range(nv):
            v = j / (nv - 1) * 2 - 1
            a = sup + v * gen / max(r, 0.2) * (0.75 if v > 0 else 1.0)   # ön kenar (v>0) daha dar ve keskin
            rr = r + 0.06 * (1 - v * v) * (1 - u)
            p = Vector((math.cos(a) * rr, math.sin(a) * rr, 0.0))
            kal = 0.045 * (1 - abs(v)) ** 1.2 * (1 - 0.7 * u) + 0.002
            renk = ACIK if abs(v) > 0.62 else KOYU
            r1.append(y.nokta(p + Vector((0, 0, kal)), *renk, (0, 0)))
            r2.append(y.nokta(p - Vector((0, 0, kal)), *renk, (0, 0)))
        ust.append(r1); alt.append(r2)
    for i in range(nu - 1):
        for j in range(nv - 1):
            y.F.append((ust[i][j], ust[i][j + 1], ust[i + 1][j + 1], ust[i + 1][j]))
            y.F.append((alt[i][j], alt[i + 1][j], alt[i + 1][j + 1], alt[i][j + 1]))
    for i in range(nu - 1):   # kenar dikişi (alt-üst)
        for j in (0, nv - 1):
            if j == 0:
                y.F.append((ust[i][j], ust[i + 1][j], alt[i + 1][j], alt[i][j]))
            else:
                y.F.append((ust[i][j], alt[i][j], alt[i + 1][j], ust[i + 1][j]))


for k in range(4):
    kanat(k * math.pi / 2)

# göbek: delikli halka (döndürülmüş profil)
prof = [(0.09, 0.0), (0.1, 0.05), (0.16, 0.075), (0.24, 0.06), (0.27, 0.0), (0.24, -0.06), (0.16, -0.075), (0.1, -0.05)]
m = 20
hal = []
for i in range(m):
    a = i / m * math.tau
    hk = []
    for (r, z) in prof:
        renk = ACIK if r < 0.11 or r > 0.25 else (0.32, 0.3, 0.3)
        hk.append(y.nokta(Vector((math.cos(a) * r, math.sin(a) * r, z)), *renk, (0, 0)))
    hal.append(hk)
np_ = len(prof)
for i in range(m):
    for j in range(np_):
        a_, b_ = hal[i][j], hal[i][(j + 1) % np_]
        c_, d_ = hal[(i + 1) % m][(j + 1) % np_], hal[(i + 1) % m][j]
        y.F.append((a_, d_, c_, b_))
ob = y.kur("govde")
ob["kati"] = 1
ob["metal"] = 1

# ---------------------------------------------------------------- iz (Godot'ta baş açı 0'da, kuyruk dönüşün gerisinde)
n = 30
P = []
for i in range(n):
    b = -1.75 * i / (n - 1)
    P.append(Vector((math.cos(b), -math.sin(b), 0.0)))
iz = serit(P, lambda u: 0.13 * (1 - u) ** 0.7 + 0.008, lambda u, i: Vector((0, 0, 1)),
           G=lambda u, v: (1 - u) * v, A=lambda u: 1 - 0.6 * u, kalin=0.2, nrm=lambda u, i: Vector((P[i].x, P[i].y, 0)).normalized())
iz.kur("iz")

disa_aktar("fuma_kaze_guruma")
if "--onizle" in sys.argv:
    onizle2("fuma_kaze_guruma", "fD", yerlesim={"govde": (0, 0, 0.8), "iz": (0, 0, 0.8)}, acilar=[
        ("ust", (0, 0, 8), (0, 0, 0), 2.8),
        ("capraz", (-2.5, -3, 2.6), (0, 0, 0.8), 2.8)])
