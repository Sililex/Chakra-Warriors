# Doton: Keijūgan no Jutsu (Doton rehberi kart 016, palet A): ağırlığı azalan serbest uçuş.
#   kirinti0..2 : yerden süzülüp yükselen az sayıda yassı kırıntı (hafiflik), uçarken belde ağır ağır dolanır
#   halka       : inişte açılan dar toz halkası (kesik üst kenarlı alçak opak halka, yere yatık, r = 0.55 m)
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/doton/v2")
from d0916_yardim import *

basla(1616)

for i, (b, ks) in enumerate([((0.09, 0.07, 0.035), 6), ((0.06, 0.08, 0.03), 7), ((0.11, 0.06, 0.04), 6)]):
    kaya_nesne("kirinti%d" % i, kaya_bm(b, kesik=ks, pah=0.007, tohum=160 + i, kes_min=0.26, kes_max=0.4, alt_duz=False))

# halka: iç kenar alçak, dış kenar dalgalı ve kesik (taç), yüzü açık toz rengi, dibi koyu
y = Yap()
m, n = 40, 4
halka = []
for i in range(n + 1):
    u = i / n
    hk = []
    for j in range(m):
        a = j / m * math.tau
        r = 0.47 + 0.16 * u
        tep = 0.09 * (0.6 + 0.4 * abs(math.sin(a * 7 + 0.4))) * math.sin(u * math.pi) + (0.0 if u in (0.0, 1.0) else 0.01)
        hk.append(y.nokta((math.cos(a) * r, math.sin(a) * r, tep), 0.1 if u in (0.0, 1.0) else 0.9, 0.75 if 0.3 < u < 0.7 else 0.3,
                          0.0, (j / m, u)))
    halka.append(hk)
for i in range(n):
    for j in range(m):
        y.F.append((halka[i][j], halka[i][(j + 1) % m], halka[i + 1][(j + 1) % m], halka[i + 1][j]))
hA = [0.3 + 0.7 * abs(math.sin((k % m) * 0.9)) for k in range(len(y.V))]
yap_nesne("halka", y, A=hA)

disa_aktar("doton_keijugan_no_jutsu")

if "--onizle" in sys.argv:
    for i in range(3):
        bpy.data.objects["kirinti%d" % i].location = (-0.3 + i * 0.3, 0, 0.5 + i * 0.15)
    onizle_d("doton_keijugan_no_jutsu", "A", [
        ("on", (0, -2.2, 1.0), (0, 0, 0.3), -35),
        ("yan", (2.0, 0, 0.4), (0, 0, 0.35), 1.6),
        ("omuz", (-0.8, 1.6, 1.2), (0, 0, 0.3), -30),
        ("ust", (0, 0, 3), (0, 0, 0), 1.8)])
