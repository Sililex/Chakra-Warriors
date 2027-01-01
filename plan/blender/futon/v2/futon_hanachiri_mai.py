# Fūton: Hanachiri Mai v2 (Fūton rehberi kart 031, palet D): yaprakların arasına saklanan kesik.
# Parçalar: yaprak0-2 (üç ayrı biçim, katı, ışık alır; aynı yaprak farklı açılarla kullanılır), yarim_s / yarim_g (yaprak0'ın kesikle
# ayrılan iki yarısı), yay (ortadan geçen kesici hilal: ince kama kesit, iki uca incelen), iz (yerde kalan kesik çizgisi, 1 m, uzatılır).
# Çıkış: godot/data/fx_futon_hanachiri_mai.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from f31_40_yardim import *

basla(31)


def yaprak(boy, en, kivrim, uc, ad=None, yari=0):
    """Gerçek yaprak: sivri uç, yuvarlak taban, orta damarda V kırımı, uca doğru kıvrılır. yari: 0 tam, -1 sol yarı, +1 sağ yarı"""
    V, F = [], []
    nu, nv = 6, 3
    vs = [j / (nv - 1) * 2 - 1 for j in range(nv)]
    if yari == -1:
        vs = [-1 + j / (nv - 1) for j in range(nv)]
    elif yari == 1:
        vs = [j / (nv - 1) for j in range(nv)]
    for i in range(nu):
        u = i / (nu - 1)
        w = en * (math.sin(math.pi * min(1.0, u * 1.08)) ** 0.8) * (1.0 - 0.25 * u) + 0.003
        for v in vs:
            x = v * w
            y_ = u * boy - boy * 0.45
            z = abs(v) * w * 0.22 + kivrim * u * u * boy   # orta damar kırımı + uca kıvrım
            z += uc * math.sin(u * 3.0) * v * w
            V.append(Vector((x, y_, z)))
    for i in range(nu - 1):
        for j in range(nv - 1):
            a = i * nv + j
            F.append((a, a + 1, a + nv + 1, a + nv))

    def renk(k, p):
        v = abs(p.x) / (en + 1e-4)
        return (0.82, 0.86, 0.8) if v < 0.12 else (1.0, 1.0, 1.0)   # orta damar biraz açık (oyunda yaprak rengiyle çarpılır)
    return katı(ad, V, F, renk)


yaprak(0.2, 0.065, 0.18, 0.15, "yaprak0")
yaprak(0.16, 0.075, -0.12, -0.2, "yaprak1")
yaprak(0.24, 0.05, 0.3, 0.1, "yaprak2")
yaprak(0.2, 0.065, 0.18, 0.15, "yarim_s", -1)
yaprak(0.2, 0.065, 0.18, 0.15, "yarim_g", 1)

# ---------------------------------------------------------------- kesici hilal: öne bombeli, 2.4 m açıklık, yatay düzlemde
# R = |2u-1| (ortadan iki uca incelir ve önce orta görünür), G ön kenarda (v=1) yüksek; A uçlarda düşük (önce uçlar erir)
n = 25
pts = []
for i in range(n):
    u = i / (n - 1)
    a = (u - 0.5) * 2.1
    pts.append(Vector((math.sin(a) * 1.2, math.cos(a) * 0.55 - 0.3, 0.04 * math.sin(u * 9))))
yan = lambda u, i: Vector((math.sin((u - 0.5) * 2.1), math.cos((u - 0.5) * 2.1) * 0.55, 0)).normalized()
y = serit(pts, lambda u: 0.09 * (1 - abs(2 * u - 1)) ** 0.7 + 0.005, yan,
          G=lambda u, v: v * (1 - abs(2 * u - 1)), A=lambda u: 1.0 - 0.6 * abs(2 * u - 1), kalin=0.25,
          nrm=lambda u, i: Vector((0, 0, 1)))
for k in range(len(y.R)):
    y.R[k] = abs(2 * y.R[k] - 1)
y.kur("yay")

# ---------------------------------------------------------------- yerde kalan kesik çizgisi (1 m, +Y boyunca; oyunda yol boyuna uzatılır)
n = 12
pts = [Vector((0.02 * math.sin(i * 1.7), i / (n - 1), 0.0)) for i in range(n)]
y = serit(pts, lambda u: 0.05 * (1 - abs(2 * u - 1)) ** 0.5 + 0.004, lambda u, i: Vector((1, 0, 0)),
          G=lambda u, v: 0.3, A=lambda u: 0.4 + 0.6 * (1 - u))
y.kur("iz")

disa_aktar("futon_hanachiri_mai")
if "--onizle" in sys.argv:
    yer = {"yaprak0": (-0.6, 0.6, 0.6), "yaprak1": (-0.2, 0.6, 0.6), "yaprak2": (0.2, 0.6, 0.6),
           "yarim_s": (0.6, 0.6, 0.6), "yarim_g": (0.75, 0.6, 0.6), "yay": (0, 0, 0.3), "iz": (1.6, -0.6, 0)}
    onizle2("futon_hanachiri_mai", "fD", kati=("yaprak0", "yaprak1", "yaprak2", "yarim_s", "yarim_g"), yerlesim=yer, acilar=[
        ("ust", (0.2, 0.2, 10), (0.2, 0.2, 0), 3.4),
        ("capraz", (-2.5, -2.5, 2.0), (0, 0.2, 0.3), 3.0),
        ("yaprak", (0.1, -0.4, 1.6), (0.1, 0.6, 0.6), 1.7)])
