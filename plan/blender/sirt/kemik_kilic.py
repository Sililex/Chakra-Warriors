"""Kemik kılıç (tür: kemik_kilic). ÖZGÜN: bel kemiği dizisinden yontulmuş kılıç; dıştan boğum boğum dikenli sırt, içte yontulmuş uzun ağız, kaburga siper, eklem başlı topuz; kabzada bez (oyuncu rengi)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sirt_kit import *

E = Esya("kemik_kilic"); E.yerlestir()
g = E.o
h = V(-0.56, 1.0, 0).normalized(); w = h.cross(V(0, 0, 1)).normalized(); C = V(-0.106, 0.170, -0.044)
def yol(t):                                                          # t: siperden uca 0 -> 0.74, kabza eksi
    k = max(0.0, t) / 0.74; return C - h * t + w * (0.050 * k * k - 0.012 * math.sin(k * 9.5) * (1 - k * 0.5))
M_ = lambda t: cerceve(yol(t), yol(t - 0.012) - yol(t + 0.012))
# ağız: yontulmuş kemik namlu (omurların iç yanında)
N = 15; ts = [0.006 + 0.734 * i / (N - 1) for i in range(N)]
gen = lambda u: 0.040 * (1 - 0.35 * u) * (1 if u < 0.86 else max(0.02, (1 - u) / 0.14) ** 0.6)
namlu(g, [yol(t) for t in ts], w * -1.0, lambda u: 0.006 * (1 - u * 0.6), lambda u: gen(u) + 0.004 * math.sin(u * 40), lambda u: 0.0085 * (1 - 0.65 * u), "kemik")
# omurlar: her boğumda gövde + arkaya uzanan diken + iki yan çıkıntı
n = 13
for i in range(n):
    u = i / (n - 1); t = 0.030 + 0.640 * u; k = 1 - 0.55 * u; Mv = M_(t) @ Matrix.Translation(V(0.004 * k, 0, 0)) @ Matrix.Diagonal((k, k, k, 1))
    donel(g, [(0.55, 0.0235), (0.92, 0.0200), (0.72, 0.0040), (0.72, -0.0040), (0.95, -0.0200), (0.55, -0.0235)], 8, "kemik", Mv, sx=0.0180, sy=0.0195, uc0=True, uc1=True, s0=0.08, s1=0.30)
    Mk = eksen(Mv @ V(0.010, 0.004, 0), Mv.to_3x3().normalized() @ V(1, -0.62, 0)); b = (0.058 if i % 2 == 0 else 0.044) * k
    donel(g, [(1.0, 0.0), (0.80, b * 0.45), (0.42, b * 0.85), (0.0, b)], 5, "kemik", Mk, sx=0.0085 * k, sy=0.0070 * k, s0=0.3, s1=0.55)
    for sz in (-1, 1):
        My = eksen(Mv @ V(0.002, 0.004, sz * 0.012), Mv.to_3x3().normalized() @ V(0.25, -0.35, sz))
        donel(g, [(1.0, 0.0), (0.7, 0.012 * k), (0.0, 0.021 * k)], 4, "kemik", My, sx=0.0066 * k, sy=0.0066 * k, s0=0.3, s1=0.45)
# siper: aşağı kıvrılan üç çift kaburga
for i, (b, eg) in enumerate(((0.070, 0.050), (0.054, 0.030))):
    for sx in (-1, 1):
        P = catmull([M_(0.0) @ V(sx * 0.010, 0.008 * i, 0), M_(0.0) @ V(sx * b * 0.55, 0.012 + 0.012 * i, -0.004), M_(0.0) @ V(sx * b, -0.004 + 0.016 * i, -0.004), M_(0.0) @ V(sx * b * 1.02, -eg + 0.016 * i, 0.0)], 3)
        boru(g, P, [0.0092 * (1 - 0.86 * (q / (len(P) - 1)) ** 1.8) for q in range(len(P))], "kemik", 6, yassi=(0.9, 1.15))
donel(g, [(0.7, -0.022), (1.0, -0.014), (0.86, 0.0), (1.05, 0.016), (0.75, 0.026)], 10, "kemik", M_(0.0), sx=0.0225, sy=0.0215, uc0=True, uc1=True, s0=0.1, s1=0.35)
# kabza: bez sarılı kemik + eklem başı
kabza(g, lambda t: M_(-t), 0.020, 0.170, "sargi", (0.0158, 0.0178), 6, 0.90)
Mp = M_(-0.186)
for sx in (-1, 1):
    donel(g, [(0.0, -0.0175), (0.0125, -0.0130), (0.0175, 0.0), (0.0125, 0.0130), (0.0, 0.0175)], 9, "kemik", Mp @ Matrix.Translation(V(sx * 0.0125, 0.002, 0)), s0=0.1, s1=0.4)
donel(g, [(0.0162, -0.026), (0.0185, -0.014), (0.0150, 0.004)], 9, "kemik", Mp, uc0=True, s0=0.1, s1=0.4)
for c in "mf":
    ol = E.gv[c].olc
    serit_as(E, c, E.yer[c] @ (M_(-0.158) @ V(0, 0, -0.019)), 0.170 * ol, 0.032 * ol, "kumas", (1, 0, 0), (0.10, -1, -0.10), s1=0.6, tohum=2, n=5, dal=0.006)
# askı: iki yerde ham deri sırım + diş boncuklu örgü ip
for t in (0.105, 0.300):
    for q in (-1, 0, 1):
        Mq = M_(t + q * 0.0090); boru(g, [Mq @ V(-0.012 + math.sin(a) * 0.034, 0.005 * math.cos(a), math.cos(a) * 0.0225) for a in [2 * math.pi * j / 10 for j in range(10)]], 0.0044, "deri", 4, kapali=True, boy=0.12)
    kutu(g, Matrix.Translation(M_(t) @ V(-0.004, 0, 0.026)), 0.040, 0.046, 0.022, "deri", 0.006)
for c in "mf":
    ol = E.gv[c].olc; k = E.kay[c]
    P, Nn, Mt, i = capraz(E, c, 0.030, "deri", 1, 0.0048, 0.0014, 3, 0.16, tokali=False, oy=-0.026, kiv=0.0012)
    m = len(P)
    for q in range(-3, 4):                                           # göğüste sıralı dişler
        j = (i + q * 2) % m; k.tut(j); d = (P[(j + 1) % m] - P[j - 1]).normalized(); y = d.cross(Nn[j]).normalized(); y = y if y.y < 0 else -y
        o = P[j] + Nn[j] * 0.0075 * ol
        donel(k, [(0.0052 * ol, -0.013 * ol), (0.0066 * ol, 0.0), (0.0040 * ol, 0.018 * ol), (0.0, 0.030 * ol)], 6, "kemik", eksen(o, y), uc0=True, s0=0.3, s1=0.5)
    k.tut()
E.cikar()
