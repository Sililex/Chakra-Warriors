# Raiton: Sandāgēto v2 (Raiton rehberi kart 053, palet G): gökyüzünü kaplayan geniş yıldırım yağışı.
# Bulut: farklı yüksekliklerde üst üste binen üç alt yüz katmanı (opak, sarkık loblu, ışık alan kenar; A = seyrelme sırası, delik delik açılır).
# Kanal: buluttan yere 26 m tek ana omurga (R üstte 0 → yerde 1, yukarıdan aşağı koşar), aralarda koyu boşluk bırakan seyrek çatallar
# (yere yaklaştıkça kısalır). İki çeşit. Zemin: yere yatık radyal kökler (bağımsız söner). El: göğe dik kısa bağ.
# Çıkış: godot/data/fx_raiton_sandageto.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r51_60_yardim import *

basla(53)
UP = Vector((0, 0, 1))
H = 26.0

# ---------------------------------------------------------------- 1) bulut katmanları (alt yüz sarkık loblu, üst yüz basık kubbe)
def katman(ad, cx, cy, cz, rx, ry, kal, tohum):
    y = Y()
    NR, NS = 7, 20
    alt, ust = [], []
    for i in range(NR + 1):
        u = i / NR
        ha, hu = [], []
        for j in range(NS):
            a = j / NS * math.tau
            sinir = 1.0 + 0.18 * noise.noise(Vector((math.cos(a) * 1.3, math.sin(a) * 1.3, tohum)))
            r = u * sinir
            x, yy = math.cos(a) * r * rx, math.sin(a) * r * ry
            lob = noise.noise(Vector((x * 0.22, yy * 0.22, tohum + 3.0)))
            sark = kal * (0.55 + 0.6 * lob) * (1.0 - u ** 2.2)
            pa = Vector((cx + x, cy + yy, cz - sark))
            pu = Vector((cx + x, cy + yy, cz + kal * 0.35 * (1.0 - u ** 2)))
            # G: lob kenarları / dış çeper ışık alır; R: derin alt orta koyu
            g = 1.0 if (u > 0.86 or lob > 0.32) else 0.3
            rr = 0.1 if (u < 0.5 and lob < -0.1) else 1.0
            aa = 0.35 + 0.6 * (0.5 + 0.5 * noise.noise(Vector((x * 0.3, yy * 0.3, tohum + 7.0)))) * (1.0 - 0.5 * u)
            ha.append(y.nokta(pa, rr, g, tohum % 1.0, (u, j / NS), aa))
            hu.append(y.nokta(pu, 1.0, 0.3, tohum % 1.0, (u, j / NS), aa))
        alt.append(ha); ust.append(hu)
    for i in range(NR):
        for j in range(NS):
            j2 = (j + 1) % NS
            y.F.append((alt[i][j], alt[i][j2], alt[i + 1][j2], alt[i + 1][j]))   # alt yüz aşağı bakar
            y.F.append((ust[i][j], ust[i + 1][j], ust[i + 1][j2], ust[i][j2]))
    for j in range(NS):   # çeper dikişi
        j2 = (j + 1) % NS
        y.F.append((alt[NR][j], alt[NR][j2], ust[NR][j2], ust[NR][j]))
    return y


bl = Y()
bl.ekle(katman("a", 0.0, 0.0, H + 1.0, 8.5, 7.0, 2.6, 0.3))
bl.ekle(katman("b", 3.5, -2.5, H + 2.6, 7.0, 6.0, 2.2, 1.7))
bl.ekle(katman("c", -3.8, 2.8, H + 3.8, 7.5, 6.5, 2.4, 2.9))
bl.kur("bulut")

# ---------------------------------------------------------------- 2) kanallar: 26 m, yukarıdan aşağı (R 0 üst → 1 yer); seyrek, kısalan çatallar
for v in range(2):
    yol = md_yol(Vector((0, 0, H)), Vector((0, 0, 0)), 5, 0.2)
    kn = serit(yol, lambda u: 0.2 * (1.0 - 0.35 * u), 1.0, 0.2 + v * 0.4, 0.0, 1.0, a_fn=lambda u: 1.0)
    kn.ekle(dallar(yol, 5, lambda u: 6.5 * (1.0 - u) + 0.8, 0.55, w=0.09, u_aralik=(0.05, 0.75), ince=2, genlik=0.28,
                   a_fn=lambda u: 0.6 - 0.3 * u))
    kn.kur("sert_kanal%d" % v, True)

# ---------------------------------------------------------------- 3) zemin: yere yatık radyal kökler (2.5 m) + kısa dikey sıçrama
z = Y()
for k in range(7):
    a = k / 7 * math.tau + random.uniform(-0.35, 0.35)
    p1 = Vector((math.cos(a), math.sin(a), 0)) * random.uniform(1.6, 2.8)
    yol = md_yol(Vector((0, 0, 0.02)), p1, 3, 0.25, dik=UP)
    for p in yol:
        p.z = 0.03
    z.ekle(serit(yol, lambda u: 0.07 * (1.0 - 0.8 * u), 0.6, random.random(), 0.0, 1.0, a_fn=lambda u: 1.0 - 0.7 * u, kat=2, oran0=0.4))
    j = len(yol) // 2
    t = (yol[j + 1] - yol[j]).normalized()
    q = md_yol(yol[j], yol[j] + (t + UP.cross(t) * random.choice((-1, 1))).normalized() * 0.8, 2, 0.3, dik=UP)
    for p in q:
        p.z = 0.03
    z.ekle(serit(q, lambda u: 0.025 * (1 - 0.8 * u), 0.0, random.random(), 0.4, 1.0, a_fn=lambda u: 0.3, kat=2, oran0=0.4))
for k in range(4):
    a = random.uniform(0, math.tau)
    yol = md_yol(Vector((0, 0, 0)), Vector((math.cos(a) * 0.5, math.sin(a) * 0.5, random.uniform(0.9, 1.5))), 2, 0.3)
    z.ekle(serit(yol, lambda u: 0.04 * (1 - 0.7 * u), 0.45, random.random(), 0.0, 1.0, a_fn=lambda u: 0.5))
z.kur("sert_zemin", True)

# ---------------------------------------------------------------- 4) el bağı: avuçtan göğe 3 m ince kanal (+Z)
yol = md_yol(Vector((0, 0, 0)), Vector((0, 0, 3.0)), 3, 0.25)
eb = serit(yol, lambda u: 0.035 * (1.0 - 0.6 * u), 0.45, 0.5, 0.0, 1.0, a_fn=lambda u: 1.0 - 0.5 * u)
eb.ekle(dallar(yol, 2, 0.4, 0.7, w=0.015, u_aralik=(0.2, 0.8), g=0.0))
eb.kur("sert_el", True)

doku = {"yanik": lichtenberg(160, 53, kollar=9, boy=0.95, kalin=0.03, cekirdek=0.2, sapma=0.55)}
disa_aktar("raiton_sandageto", doku)
if "--onizle" in sys.argv:
    onizle2("raiton_sandageto", "G", yerlesim={"sert_kanal1": (5, 2, 0), "sert_zemin": (0, 0, 0), "sert_el": (-6, 0, 0)},
            acilar=[("yan", (0, -60, 14), (0, 0, 14), 40.0), ("alttan", (8, -22, 2), (0, 0, 24), 34.0), ("zemin", (4, -5, 5), (0, 0, 0), 8.0)],
            govdeler={"bulut": ["8FA6C8", "3A4A6E", "1B2338"]})
