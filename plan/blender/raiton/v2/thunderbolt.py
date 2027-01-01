# Raiton: Sandāboruto v2 (Raiton rehberi kart 058, palet G): hedef üstüne doğrudan düşen dar yıldırım (bulutsuz).
# Odak: inişten önce yerde içe bakan altı kısa çentikli küçük halka (0.75 m). Kanal: 30 m, dar, keskin kırıklı tek omurga;
# yan çatallar yukarıda uzun, yere yaklaştıkça kısalır (R üst 0 → yer 1). Radyal: ayak çevresinde açılan kısa yere yatık çizgiler.
# İp: iki el arasından göğe ince iğne. Çıkış: godot/data/fx_thunderbolt.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r51_60_yardim import *

basla(58)
UP = Vector((0, 0, 1))
HY = 30.0

od = Y()
for k in range(6):
    a = k / 6 * math.tau
    p0 = Vector((math.cos(a) * 0.75, math.sin(a) * 0.75, 0.03))
    p1 = Vector((math.cos(a + 0.12) * 0.42, math.sin(a + 0.12) * 0.42, 0.03))
    od.ekle(serit([p0, (p0 + p1) * 0.5 + Vector((random.uniform(-0.05, 0.05), random.uniform(-0.05, 0.05), 0)), p1],
                  lambda u: 0.035 * (1 - 0.6 * u), 0.6, k / 6, 0.0, 1.0, kat=2, oran0=0.4))
od.kur("sert_odak", True)

yol = md_yol(Vector((0, 0, HY)), Vector((0, 0, 0)), 5, 0.13)
kn = serit(yol, lambda u: 0.13 * (1.0 - 0.3 * u), 1.0, 0.3, 0.0, 1.0)
kn.ekle(dallar(yol, 6, lambda u: 4.0 * (1.0 - u) ** 1.3 + 0.25, 0.5, w=0.05, u_aralik=(0.05, 0.92), ince=1, genlik=0.3,
               a_fn=lambda u: 0.55 - 0.25 * u))
kn.kur("sert_kanal", True)

rd = Y()
for k in range(8):
    a = k / 8 * math.tau + random.uniform(-0.2, 0.2)
    p1 = Vector((math.cos(a), math.sin(a), 0)) * random.uniform(0.9, 1.4)
    y_ = md_yol(Vector((0, 0, 0.03)), p1, 2, 0.22, dik=UP)
    for p in y_:
        p.z = 0.03
    rd.ekle(serit(y_, lambda u: 0.045 * (1 - 0.8 * u), 0.55, random.random(), 0.0, 1.0, a_fn=lambda u: 1 - 0.6 * u, kat=2, oran0=0.4))
rd.kur("sert_radyal", True)

ip = md_yol(Vector((0, 0, 0)), Vector((0, 0, 1.4)), 3, 0.12)
serit(ip, lambda u: 0.022 * (1 - 0.7 * u), 0.45, 0.2, 0.0, 1.0).kur("sert_ip", True)

doku = {"yanik": lichtenberg(128, 58, kollar=8, boy=0.8, kalin=0.028, cekirdek=0.15, sapma=0.5)}
disa_aktar("thunderbolt", doku)
if "--onizle" in sys.argv:
    onizle2("thunderbolt", "G", yerlesim={"sert_radyal": (0, 0, 0), "sert_odak": (3, 0, 0), "sert_ip": (-2, 0, 0)},
            acilar=[("yan", (0, -60, 15), (0, 0, 15), 32.0), ("zemin", (2, -4, 3.5), (1, 0, 0.3), 6.0)])
