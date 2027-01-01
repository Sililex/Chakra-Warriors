# Shī Ō (C0) v2 (Doton rehberi kart 080, palet K): gövdeden yayılan son büyük enerji dalgası.
# Parçalar: dikis (göğüste yoğunlaşan tek soluk çizgi: ince mercek levha, dikey), cekirdek (merkezde kısa beyaz basık kubbe, yarıçap 1),
# halka (merkezden çepere giden geniş enerji halkası: kalın, iç kenarı keskin, dış kenarı loblu; yarıçap 1), toz (halkanın ardından
# yükselen ağır toz duvarı: halka boyunca uzun loblar, yarıçap 1, boy ~0.6), sert_kul (yağan kara kül pulu).
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kil_yardim import *

basla(80)
ID = "shi_o"

# ---------------------------------------------------------------- göğüs dikişi: dikey ince mercek (boy 0.6, en 0.05)
y = Yap()
N = 14
for i in range(N + 1):
    u = i / N
    z = (u - 0.5) * 0.6
    w = 0.028 * math.sin(u * math.pi) ** 0.8
    for s in (-1, 1):
        y.nokta((w * s, 0.012 * math.sin(u * math.pi), z), 0.0, 0.2, 0.5, (u, 0.5 + 0.5 * s))
for i in range(N):
    a = i * 2
    y.F.append((a, a + 1, a + 3, a + 2))
nesne("sert_dikis", y.V, y.F, y.R, y.G, y.B, y.UV, A=[1.0 - abs(uv[0] - 0.5) * 1.6 for uv in y.UV])

# ---------------------------------------------------------------- merkez kubbesi (basık, beyaz)
patlama("cekirdek", 1.0, loblar=12, basik=(1.0, 1.0, 0.7), tohum=51, yukari=0.6, lob_r=(0.3, 0.45), azalt_oran=0.18)

# ---------------------------------------------------------------- enerji halkası: kesit = iç kenarda keskin duvar, dışa doğru incelen sırt
y = Yap()
NA = 120
prof = [(0.86, 0.0), (0.9, 0.07), (0.95, 0.09), (1.0, 0.06), (1.04, 0.02), (1.06, 0.0)]
for j in range(NA):
    a = j / NA * math.tau
    lob = 1.0 + 0.025 * math.sin(a * 11) + 0.015 * noise.noise(Vector((math.cos(a) * 3, math.sin(a) * 3, 0.2)))
    for k, (r, z) in enumerate(prof):
        rr = r if k == 0 else 0.86 + (r - 0.86) * lob
        y.nokta((math.cos(a) * rr, math.sin(a) * rr, z * lob), 0.05 + 0.9 * (k / (len(prof) - 1)), 0.2, 0.5, (j / NA, k / (len(prof) - 1)))
M = len(prof)
for j in range(NA):
    for k in range(M - 1):
        a = j * M + k; b = ((j + 1) % NA) * M + k
        y.F.append((a, b, b + 1, a + 1))
nesne("sert_halka", y.V, y.F, y.R, y.G, y.B, y.UV, A=[0.25 + 0.75 * (0.5 + 0.5 * noise.noise(Vector(v) * 6.0)) for v in y.V])

# ---------------------------------------------------------------- ağır toz duvarı (yarıçap 1, boy ~0.6), uzun loblar
random.seed(12)
el = []
for i in range(30):
    a = i / 30 * math.tau + random.uniform(-0.04, 0.04)
    rr = 1.0 + random.uniform(-0.05, 0.05)
    h = random.uniform(0.25, 0.45)
    el.append(elips((math.cos(a) * rr, math.sin(a) * rr, h * 0.45), random.uniform(0.09, 0.12), (1.2, 1.2, h / 0.11 * 0.55), k=4.0))
    el.append(top((math.cos(a) * rr * 0.98, math.sin(a) * rr * 0.98, h * 0.95), random.uniform(0.07, 0.1), k=4.0))
mb("toz", el, res=0.03, colfn=lambda co, no: (0.2 + 0.8 * max(0.0, min(1.0, co.z * 3.0)), 0.85 if no.z > 0.7 else 0.2, 0.5,
                                             max(0.02, min(1.0, 0.25 + co.z * 1.4 + 0.3 * noise.noise(co * 6.0)))), azalt_oran=0.035)
mb("kul", [elips((0, 0, 0), 0.06, (1.2, 0.9, 0.25)), elips((0.04, 0.02, 0.0), 0.04, (1.0, 1.0, 0.25))], res=0.012,
   colfn=lambda co, no: (1.0, 0.2, 0.5, 0.5 + 0.5 * noise.noise(co * 30)), azalt_oran=0.2)

disa_aktar(ID, {"kurum": kurum_dokusu(256, 53, koyu=0.04, ic=0.6, isin=13)})
if "--onizle" in sys.argv:
    onizle_isik(ID, renkler={"cekirdek": "PAT", "sert_halka": "PAT", "sert_dikis": "PAT", "toz": "DUMAN", "kul": "KOYU"}, varsayilan="K",
                yerlesim={"sert_dikis": (-2.5, 0, 1.0), "cekirdek": (0, 0, 0), "sert_halka": (0, 0, 0), "toz": (2.8, 0, 0), "kul": (-2.5, 1, 0.3)},
                acilar=[("capraz", (-4, 7, 4), (0, 0, 0.3), 7.5), ("yan", (8, 0.1, 0.6), (0, 0, 0.4), 7.5)])
