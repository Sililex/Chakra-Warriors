# Doton: Nentsuchi Otoshi v2 (Doton rehberi kart 064): gökten inen yapışkan kil parçaları. Palet K (açık, mat kil).
# Alan 4 m (oyundaki çamur zemini), düşüş noktaları +-3 m. Parçalar: katman (üstte kalın kil tabakası, altından iri damlalar sarkar),
# damla (kopan damla: uzun boyunlu, düşerken uzar), yama (yere yapışıp yassılan loblu kil), zemin (lobları birleşen etkin kil zemini),
# tel (ayak kalkınca uzayan kısa kil teli). Çıkış: godot/data/fx_doton_nentsuchi_otoshi.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from d57_yardim import *

basla(64)

# ---- katman: 4.3 m yarıçaplı, 0.5 m kalın, alt yüzü dalgalı kil tabakası + altından sarkan 7 iri damla
k = Yum()
N, M = 18, 7
hal = []
for i in range(1, M):
    th = math.pi * i / M
    hk = []
    for j in range(N):
        a = j / N * math.tau
        d = Vector((math.sin(th) * math.cos(a), math.sin(th) * math.sin(a), math.cos(th)))
        kk = 1 + 0.1 * math.sin(a * 5 + 0.7) + 0.08 * noise.noise(d * 1.6)
        p = Vector((d.x * 4.3 * kk, d.y * 4.3 * kk, d.z * (0.3 if d.z > 0 else 0.22)))
        if d.z < 0:
            p.z -= 0.08 * math.sin(a * 3 + th * 4) * math.sin(th)
        hk.append(k.nokta(p, 0.95 if d.z > -0.3 else 0.4, 0.3, j / N, 1.0 - 0.6 * math.sin(th) ** 4, (j / N, i / M)))
    hal.append(hk)
ust = k.nokta((0, 0, 0.32), 0.95, 0.3, 0.5, 1.0)
alt = k.nokta((0, 0, -0.24), 0.4, 0.3, 0.5, 1.0)
for j in range(N):
    k.F.append((ust, hal[0][j], hal[0][(j + 1) % N]))
    k.F.append((alt, hal[-1][(j + 1) % N], hal[-1][j]))
for i in range(len(hal) - 1):
    for j in range(N):
        k.F.append((hal[i][j], hal[i + 1][j], hal[i + 1][(j + 1) % N], hal[i][(j + 1) % N]))
from d57_yardim import _newell
yeni = []
for f in k.F:   # elipsoit normali: dışa (gradyan yönü)
    pp = [k.V[i] for i in f]
    o = sum(pp, Vector()) / len(pp)
    ref = Vector((o.x / 18.5, o.y / 18.5, o.z / 0.07))
    yeni.append(f if _newell(pp).dot(ref) >= 0 else tuple(reversed(f)))
k.F = yeni
for q in range(7):
    a = q / 7 * math.tau + random.uniform(-0.3, 0.3)
    rr = random.uniform(0.8, 3.0)
    d = damla(None, random.uniform(0.9, 1.25), random.uniform(0.36, 0.46), boyun=0.4, n=8, m=7, tohum=q)
    for i, v in enumerate(d.V):
        d.V[i] = v + Vector((math.cos(a) * rr, math.sin(a) * rr, -0.12 - 0.5 * 1.05))
    k.ekle(d)
k.kur("katman")

# ---- damla: kopan damla (Z boyunca: gövde altta, uzun boyun üstte), 0.8 m
damla(None, 0.8, 0.34, boyun=0.36, n=12, m=12, tohum=5.0).kur("damla")

# ---- yama: yere yapışan loblu kil (0.9 m)
lob_disk(0.95, 0.16, n=22, m=4, lob=5, lob_g=0.2, tohum=1.7, alt=-0.04, r_ust=1.0, kenar=0.55).kur("yama")

# ---- zemin: lobları birleşen etkin kil zemini (4.2 m), A kenardan içe
lob_disk(4.2, 0.07, n=40, m=5, lob=4, lob_g=0.12, tohum=2.4, alt=-0.05, r_ust=1.0, kenar=0.8).kur("zemin")

# ---- tel: ayak kalkınca kil teli (alt ve üst uçta kalın, ortası ince), 0.45 m
t = Yum()
N2, M2 = 8, 10
hal = []
for i in range(M2 + 1):
    u = i / M2
    r = 0.05 * (0.35 + 0.65 * (abs(u - 0.5) * 2) ** 1.6)
    hk = [t.nokta((math.cos(j / N2 * math.tau) * r, math.sin(j / N2 * math.tau) * r, 0.45 * u), 1.0, 0.3, 0.5, 1.0 - 0.8 * abs(u - 0.5) * 2) for j in range(N2)]
    hal.append(hk)
for i in range(M2):
    for j in range(N2):
        t.F.append((hal[i][j], hal[i][(j + 1) % N2], hal[i + 1][(j + 1) % N2], hal[i + 1][j]))
t.kur("tel")

disa_aktar("doton_nentsuchi_otoshi")
if "--onizle" in sys.argv:
    yer = {"katman": (0, 0, 4.5), "zemin": (0, 0, 0), "yama": (6.0, -2, 0), "damla": (6.0, 0, 1.5), "tel": (6.0, 2, 0)}
    onizle_d("doton_nentsuchi_otoshi", "K", yerlesim=yer, camur=["katman", "damla", "yama", "zemin", "tel"], acilar=[
        ("yan", (1.5, -22, 2.5), (1.5, 0, 2.5), 14.0),
        ("capraz", (-10, -12, 9), (1.5, 0, 1.5), 15.0),
        ("alt", (0, -9, 1.0), (0, 0, 4.3), 10.0),
    ])
