# Doton: Ganteppō v2 (Doton rehberi kart 062): ağızdan kısa aralıklarla altı taş. Palet T (koyu, sıkı taş).
# Parçalar: tas_mermi (0.3 m boy, uçuş yönü +Y = Godot -Z, birkaç geniş pahlı düzlem), cekirdek (ağız önünde oluşan küçük toprak
# çekirdeği), iz (her merminin kendi kısa izi: arkaya incelen kuru toprak dili, kuyruk önce çözülür; seri tek ize birleşmez),
# tas_kiymik0..1 (temas kıymıkları). Çıkış: godot/data/fx_doton_ganteppo.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from d57_yardim import *

basla(62)

# ---- tas_mermi: kesit 6 köşeli düzensiz, boyuna 0.3; ön kapak ışık alan sırt, arka koyu
ol = [(math.cos(a) * r, math.sin(a) * r * 0.85) for a, r in zip([i / 6 * math.tau + 0.25 for i in range(6)], [0.12, 0.1, 0.13, 0.11, 0.125, 0.1])]
p = prizma(ol, 0.3, 0.045, (1.0, 0.72), (0.12, 0.2), kat=[(0.35, 0.15, 0.2), (1.0, 0.6, 0.3)])
p.kur("tas_mermi")

# ---- cekirdek: ağız önünde toplanan toprak çekirdeği (yumuşak)
topak(0.1, n=10, m=7, tohum=0.3, basik=0.9, g=0.2, R=0.9).kur("cekirdek")

# ---- iz: mermi arkasında 0.9 m, arkaya incelen kuru toprak dili (-Y), kuyruk (uç) önce çözülür
iz = Yum()
N, M = 8, 10
hal = []
for i in range(M + 1):
    u = i / M
    r = 0.085 * (1 - u) ** 0.8 + 0.004
    hk = []
    for j in range(N):
        a = j / N * math.tau + u * 2.0
        kk = 1 + 0.25 * math.sin(a * 2 + u * 7) * u
        hk.append(iz.nokta((math.cos(a) * r * kk, -0.05 - 0.9 * u, math.sin(a) * r * kk * 0.8), 0.9 - 0.6 * u, 0.3, j / N, 1.0 - 0.9 * u, (u, j / N)))
    hal.append(hk)
for i in range(M):
    for j in range(N):
        iz.F.append((hal[i][j], hal[i][(j + 1) % N], hal[i + 1][(j + 1) % N], hal[i + 1][j]))
on = iz.nokta((0, 0.0, 0), 0.9, 0.3, 0.5, 1.0)
for j in range(N):
    iz.F.append((hal[0][(j + 1) % N], hal[0][j], on))
from d57_yardim import _radyal_duzelt
iz.kur("iz")

# ---- tas_kiymik: temas kıymıkları (sivri, yassı)
for q in range(2):
    random.seed(6200 + q)
    ol2 = [(-0.05, -0.03), (0.06, -0.04), (0.02 + random.uniform(0, 0.03), 0.09), (-0.03, 0.05)]
    k = prizma(ol2, 0.035, 0.01, (1.0, 0.7), (0.1, 0.2), kat=[(1.0, 0.5, 0.3)])
    k.kur("tas_kiymik%d" % q)

disa_aktar("doton_ganteppo")
if "--onizle" in sys.argv:
    yer = {"tas_mermi": (0, 0, 0.5), "iz": (0, -0.15, 0.5), "cekirdek": (0.7, 0, 0.5), "tas_kiymik0": (1.1, 0, 0.5), "tas_kiymik1": (1.3, 0, 0.5)}
    onizle_d("doton_ganteppo", "T", yerlesim=yer, camur=["iz", "cekirdek"], zemin=False, acilar=[
        ("yan", (8, 0, 0.6), (0, -0.4, 0.5), 2.2),
        ("capraz", (3, 3, 2.5), (0.4, -0.3, 0.5), 2.2),
    ])
