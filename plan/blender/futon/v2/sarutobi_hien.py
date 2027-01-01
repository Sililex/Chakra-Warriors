# Fūton: Hien v2 (Fūton rehberi kart 035, palet B): chakra bıçağından ayrılan uzun kesikler.
# uzanti: metal kenara paralel, bıçağın ortasından ucunun 0.9 m ötesine uzanan ince kama (1 m, +Y; oyunda bıçak eksenine hizalanır)
# hilal: savuruş sonunda uzantının dış bölümünden kopup ilerleyen ince hilal (2.2 m açıklık); A lekeli: söner­ken yırtılır
# kesik: yalnız gerçek isabette hedefte açılan tek ince çizgi
# Çıkış: godot/data/fx_sarutobi_hien.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from f31_40_yardim import *

basla(35)

# ---------------------------------------------------------------- uzantı: ince kama kesit, kenar hafif kavisli, uca incelir
n = 16
P = [Vector((0.025 * math.sin(i / (n - 1) * math.pi), i / (n - 1), 0.0)) for i in range(n)]
y = serit(P, lambda u: 0.05 * (1 - u) ** 0.5 + 0.004, lambda u, i: Vector((1, 0, 0)),
          G=lambda u, v: v * (0.4 + 0.6 * u), A=lambda u: 1.0 - 0.4 * u, kalin=0.3, nrm=lambda u, i: Vector((0, 0, 1)), faz=0.2)
y.kur("uzanti")

# ---------------------------------------------------------------- hilal: yatay, öne bombeli, iki uca incelen; A lekeli (yırtılma)
n = 27
P = []
for i in range(n):
    u = i / (n - 1)
    a = (u - 0.5) * 2.3
    P.append(Vector((math.sin(a) * 1.1, math.cos(a) * 0.45 - 0.25, 0.03 * math.sin(u * 11))))
yan = lambda u, i: Vector((math.sin((u - 0.5) * 2.3), math.cos((u - 0.5) * 2.3) * 0.45, 0)).normalized()
random.seed(5)
lek = [random.uniform(0.25, 1.0) for _ in range(n)]
y = serit(P, lambda u: 0.06 * (1 - abs(2 * u - 1)) ** 0.8 + 0.004, yan,
          G=lambda u, v: v * (1 - abs(2 * u - 1)) * 0.9, A=lambda u: lek[min(n - 1, int(u * (n - 1) + 0.5))] * (1 - 0.5 * abs(2 * u - 1)),
          kalin=0.3, nrm=lambda u, i: Vector((0, 0, 1)))
for k in range(len(y.R)):
    y.R[k] = abs(2 * y.R[k] - 1)
y.kur("hilal")

# ---------------------------------------------------------------- kesik: 0.8 m tek ince çizgi
n = 10
P = [Vector((0, (i / (n - 1) - 0.5) * 0.8, 0)) for i in range(n)]
y = serit(P, lambda u: 0.03 * (1 - abs(2 * u - 1)) ** 0.6 + 0.003, lambda u, i: Vector((1, 0, 0)), G=lambda u, v: v,
          kalin=0.2, nrm=lambda u, i: Vector((0, 0, 1)))
for k in range(len(y.R)):
    y.R[k] = abs(2 * y.R[k] - 1)
y.kur("kesik")

disa_aktar("sarutobi_hien")
if "--onizle" in sys.argv:
    onizle2("sarutobi_hien", "fB", yerlesim={"uzanti": (-1.6, -0.5, 1.0), "hilal": (0.4, 0, 1.0), "kesik": (2.1, -0.4, 1.0)}, acilar=[
        ("ust", (0.2, 0, 10), (0.2, 0, 0), 4.2),
        ("capraz", (-3, -4, 3.5), (0.2, 0, 1.0), 4.0)])
