"""Yay ve sadak (tür: yay_sadak). ÖZGÜN: örgü kutu sadak (oyuncu rengi) lake kenarlı, içinde yelpaze gibi açılan yedi ok; arkasında alt kolu kısa, rattan sarımlı büyük yay ve kirişi. İki çapraz askı."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sirt_kit import *

E = Esya("yay_sadak"); E.yerlestir()
g = E.o
# --- sadak: yukarı doğru genişleyen köşeli örgü kutu
h = V(-0.29, 1.0, 0).normalized(); M = cerceve(V(-0.045, 0.010, -0.074), h)
kasa(g, M, dortgen(0.062, 0.030, 0.012), [(0.115, 1.0, 1.0), (0.04, 0.95, 0.96), (-0.06, 0.88, 0.92), (-0.16, 0.80, 0.88), (-0.225, 0.74, 0.84)], "orgu", 0.0, 0.95, kapak=(False, True))
kasa(g, M, dortgen(0.057, 0.025, 0.010), [(0.030, 0.9, 0.9), (0.116, 1.0, 1.0)], "karanlik", kapak=(True, False))      # içi
def ters(g, D, y):                                                   # ağız kenarı: lake çember
    boru(g, [M @ V(x, y, z) for x, z in D], 0.0058, "lake", 5, kapali=True)
ters(g, dortgen(0.0615, 0.0295, 0.012), 0.115)
bilezik(g, M, 0.0610, 0.0305, 0.020, 0.000, "lake", 0.012); bilezik(g, M, 0.0515, 0.0290, -0.200, -0.232, "lake", 0.012, daral=0.94)
for sx in (-1, 1):                                                   # köşe çıtaları
    boru(g, [M @ V(sx * 0.0600, 0.108, -0.026), M @ V(sx * 0.0545, -0.040, -0.0255), M @ V(sx * 0.0475, -0.205, -0.0235)], 0.0042, "ahsap_koyu", 5)
donel(g, [(0.020, 0.0), (0.0195, 0.0035), (0.013, 0.0052), (0.0, 0.0056)], 10, "pirinc", eksen(M @ V(0, 0.010, -0.0305), V(0, 0, -1)))
donel(g, [(0.0105, 0.004), (0.0080, 0.0090), (0.0, 0.0105)], 8, "lake", eksen(M @ V(0, 0.010, -0.0305), V(0, 0, -1)))
for i in range(7):                                                   # oklar
    x = -0.040 + 0.080 * i / 6; z = 0.010 if i % 2 else -0.008
    ok(g, M @ V(x * 0.72, 0.050, z), h + (M.to_3x3() @ V(1, 0, 0)) * (x * 2.1) + V(0, 0, z * 2.0), 0.250 + (0.030, 0.0, 0.045, 0.020, 0.052, 0.008, 0.028)[i], don=i * 0.7)
# --- yay (sırta yakın katman): alt kol kısa, ters yatık
a = V(0.36, 1.0, 0).normalized(); Y = cerceve(V(0.060, -0.030, -0.024), a)
def yay(t):                                                          # t -0.42 .. 0.62; tutma yeri 0
    u = t / 0.62 if t > 0 else t / 0.42; q = abs(u)
    return Y @ V(0.105 * (q ** 2.2) - 0.110 * max(0, q - 0.80) ** 1.4 * 2.2 - 0.036 * math.sin(math.pi * min(1, q)) * 0.3, t, 0)
ts = [-0.42, -0.385, -0.33, -0.25, -0.16, -0.06, 0.06, 0.18, 0.30, 0.40, 0.49, 0.555, 0.60, 0.62]
rk = lambda t: 0.0070 + 0.0065 * (1 - abs(t / (0.62 if t > 0 else 0.42)) ** 1.5)
boru(g, [yay(t) for t in ts], [rk(t) for t in ts], "ahsap_koyu", 7, yassi=(0.80, 1.15), boy=0.40)
boru(g, [yay(t) for t in (-0.055, -0.020, 0.020, 0.060)], 0.0162, "sargi", 8, uc0=True, uc1=True, t0=0.0, t1=1.0, boy=0.30)
for t in (-0.34, -0.23, -0.115, 0.120, 0.235, 0.345, 0.455):         # rattan sarımlar
    boru(g, [yay(t - 0.011), yay(t), yay(t + 0.011)], [rk(t) * 1.28] * 3, "halat", 7, uc0=True, uc1=True, boy=0.045)
for t, d in ((-0.42, -1), (0.62, 1)):
    donel(g, [(0.0090, -0.010), (0.0098, 0.004), (0.0060, 0.012), (0.0, 0.014)], 7, "pirinc", eksen(yay(t), (yay(t) - yay(t - d * 0.02))))
boru(g, [yay(-0.415), (yay(-0.415) + yay(0.612)) / 2, yay(0.612)], 0.0021, "kordon_koyu", 4)
# yayı ve sadağı askıya bağlayan parçalar
kutu(g, Matrix.Translation(V(-0.030, 0.000, -0.028)) @ Matrix.Rotation(0.28, 4, 'Z'), 0.070, 0.200, 0.034, "deri", 0.008)
for c in "mf":
    capraz(E, c, 0.042, "kusak", 1, 0.0050, 0.0030, 4, 0.75, tokali=False, kiv=0.0016, oy=-0.025)
    P, N, Mt, i = capraz(E, c, 0.022, "deri_kayis", -1, 0.0110, 0.0006, 2, 0.45, "pirinc", oy=-0.050, egim=(0.105, 0.175))
E.cikar()
