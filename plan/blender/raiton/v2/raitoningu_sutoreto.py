# 037 Raitoningu Sutorēto v2 (Raiton rehberi kart 037, palet A): yıldırım sarılı düz yumruk.
# halka: boğumlarda sıkışan ince halka (yumruk ekseni +Y çevresinde); kol: omuzdan bileğe yürüyen akım (birim boy, oyun iki kemik
# arasına gerer); baski: temasta hedef yüzeyine basılıp dışa açılan halka + kısa kollar; iz: atılışta yerde iki ince yanık çizgi dokusu.
# Çıkış: godot/data/fx_raitoningu_sutoreto.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r3140_yardim import *

basla(37)
rnd = random.Random(37)
h = Y()
for k in range(2):
    h.ekle(kanal(halka_yol(V(0, 0, 0), 0.11 + 0.02 * k, 18, 0.12, 370 + k, eksen="y", z=k * 0.03), lambda u: 0.018, G=1.0 - 0.6 * k, B=k * 0.5))
h.kur("halka", sert=True)
kl = Y()
om = simsek_yol(V(0, 0, 0), V(0, 1, 0), 4, 0.1, 371)
kl.ekle(kanal(om, lambda u: 0.035, G=1.0, B=0.0))
kl.ekle(dallar(om, 4, 0.18, 0.3, G=0.3, gen0=0.015, tohum=372))
kl.kur("kol", sert=True)
b = Y()
b.ekle(kanal(halka_yol(V(0, 0, 0), 0.3, 28, 0.08, 373, eksen="y"), lambda u: 0.05, G=1.0, B=0.0))
for k in range(8):
    a = k / 8 * math.tau + rnd.uniform(-0.2, 0.2)
    p0 = V(math.cos(a) * 0.3, 0, math.sin(a) * 0.3)
    b.ekle(kanal(simsek_yol(p0, p0 * 2.6 + V(0, -0.15, 0), 3, 0.25, 380 + k), lambda u: 0.035 * (1 - 0.8 * u) + 0.004, G=0.5, B=k / 8))
b.kur("baski", sert=True)
S = 128
px = [0.0] * (S * S * 4)
for yy in range(S):
    for xx in range(S):
        x = xx / S * 2 - 1; z = yy / S * 2 - 1
        i = (yy * S + xx) * 4
        for c0 in (-0.35, 0.35):
            w = 0.05 * (1 - abs(z) ** 2) + 0.01 * noise.noise(V(x * 4, z * 9, 3.7))
            if abs(x - c0 - 0.04 * math.sin(z * 9)) < w:
                px[i:i + 4] = [0.04, 0.06, 0.12, 0.85]
disa_aktar("raitoningu_sutoreto", {"iz": (S, px)})
if "--onizle" in sys.argv:
    onizle_sira("raitoningu_sutoreto", "A", yukseklik=0.3)
