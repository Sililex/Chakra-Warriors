# Fūton rehberi 063 · Rasengan: Shunki — eldeki sarmalla eşzamanlı ani yaklaşma (palet R).
#   cekirdek : avuçtaki küçük yoğun Rasengan kütlesi (birim yarıçap; sarmal bantlar boylam boyunca akar → dönme)
#   lif      : üç farklı eğik düzlemde kırık akış lifleri (r 1.18, 280° yay) — çekirdeğin çevresinde
#   iz       : eski ve yeni konumu bağlayan kesik hız izi (birim boy +Y; beden kesitinde 8 ince çizgi; oyunda boyca uzatılır)
#   kalkis   : kalkış noktasında çöken basınç halkası (yatay 6 kırık yay)
#   varis    : yalnız gerçek temasta: hedefte açılan 6 sarmal kol (ileri eksene dik düzlemde)
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/futon/v2")
from f61_70_yardim import *
from v2_kit import basla, disa_aktar

ID = "rasengan_shunki"
basla(63)

ck = kure_kutle(1.0, m=18, n=10, ton=lambda la, lo: 0.62 + 0.3 * math.sin(lo * 3 + la * 5), r_fn=lambda la, lo: 0.05, puruz=0.04)
kur(ck, "cekirdek")

lf = []
for k, (rx, rz) in enumerate([(25, 0), (-35, 60), (70, 120)]):
    yol = yay(1.18, k * 2.0, k * 2.0 + math.radians(280), 30)
    s = serit(yol, lambda u: 0.13 * math.sin(math.pi * u) + 0.03, yukari=V(0, 0, 1), kama=0.35, G=0.9, B=k / 3, uvx=0.7)
    lf.append(donustur(s, don=(rx, 0, rz)))
kur(birles(*lf), "lif")

iz = []
random.seed(5)
for k in range(8):
    x = -0.42 + 0.84 * k / 7 + random.uniform(-0.06, 0.06)
    z = 0.15 + 1.6 * random.random()
    yol = [V(x * (1 - 0.4 * u), u, z + 0.08 * math.sin(u * math.pi)) for u in [i / 11 for i in range(12)]]
    iz.append(serit(yol, lambda u: 0.07 if k % 2 else 0.045, yukari=V(1, 0, 0) if k % 2 else V(0, 0, 1), kama=0.3, G=0.9, B=k / 8, uvx=0.12,
                    R=lambda u: 0.15 + 0.5 * u))
kur(birles(*iz), "iz")

kl = []
for k in range(6):
    a0 = k * math.tau / 6
    kl.append(serit(yay(1.0, a0, a0 + math.radians(42), 10), lambda u: 0.12, yukari=V(0, 0, 1), kama=0.4, G=0.8, B=k / 6, uvx=0.5,
                    R=lambda u: 0.3 + 0.4 * u))
kur(birles(*kl), "kalkis")

va = []
for k in range(6):
    a0 = k * math.tau / 6
    yol = []
    for i in range(16):
        u = i / 15
        a = a0 + 2.6 * u
        r = 0.3 + 2.3 * u ** 0.9
        yol.append(V(math.cos(a) * r, 0.6 * u * u, math.sin(a) * r))
    va.append(serit(yol, lambda u: 0.34 * (1 - u) + 0.04, yukari=V(0, 1, 0), kama=0.3, G=0.95, B=k / 6, uvx=0.9))
kur(birles(*va), "varis")

disa_aktar(ID)
if "--onizle" in sys.argv:
    RP = ["236AA3", "65CCED", "E0FCFF"]
    onizle(ID, {"cekirdek": ("ton", ["E0FCFF", "65CCED", "236AA3"]), "lif": ("akim", RP), "iz": ("akim", RP), "kalkis": ("akim", RP),
                "varis": ("akim", RP)},
           yerlesim={"iz": (4, 0, 0), "kalkis": (-4, 0, 0), "varis": (0, 6, 0)},
           acilar=[("on", (0, -10, 1.5), (0, 0, 0.8), 9.0), ("capraz", (8, -6, 6), (0, 2, 0.5), 10.0)])
