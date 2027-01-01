# Suiton: Kokuu no Jutsu v2 (Suiton rehberi kart 057): koyu, ağır ve yanabilir yağmur. Palet Y + yağ vurgusu (#282433).
# fiskir: ağızdan göğe fışkıran kalın kara sıvı sütunu (boy 1 = +Z; oyunda uzatılır)
# bulut: alanın tepesinde kararmış ağır kütle, altından sarkan iri damla memeleri (yarıçap ~1, oyunda 5-6 m)
# damla: düşen kalın kesik iz (alt uçta ağır baş); leke: yere düşen damlanın yassı sıçraması; gol: birleşen yağ adaları (yarıçap 1)
# Eksen: +Y ileri (Godot -Z), +Z yukarı. Çıkış: godot/data/fx_suiton_kokuu_no_jutsu.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from s51_yardim import *

basla(57)

# fışkırma sütunu: dönerek yükselen, boğumlu kalın sıvı
pts = [Vector((0.06 * math.sin(i * 0.9), 0.06 * math.cos(i * 0.7), i / 11)) for i in range(12)]
t = tup(pts, lambda u: (0.12 * (1.0 + 0.25 * math.sin(u * 14)) * (1 - 0.4 * u) + 0.02, 0.12 * (1.0 + 0.25 * math.sin(u * 14 + 1)) * (1 - 0.4 * u) + 0.02),
        m=8, bas=1.0, evre=0.3, dondur=3.0)
kanal(t, G=lambda p, r, uv: 0.7 if math.sin(r * 30 + uv[1] * 9) > 0.9 else 0.05, B=0.3, A=lambda p, r, uv: 1.0 - 0.9 * r)
kur(t, "fiskir")

# bulut: yassı loblu kütle + altta 9 sarkan damla memesi
g = kutle("bulut_g", 0.9, -0.9, 1.0, 0.5, loblar=7, kivrim=9, lob_guc=0.22, kiv_guc=0.08, gurultu=0.1, m=22, n=12, basik=0.6, evre=0.4)
kanal(g, G=lambda p, r, uv: 0.68 if (p.z > 0.55 and math.sin(uv[1] * 40) > 0.7) else 0.05, B=0.4, A=lambda p, r, uv: 1.0 - 0.6 * abs(r - 0.5) * 2)
donustur(g, (1.0, 0.38, 1.0), (90, 0, 0))   # ileri ekseni yukarı (yassı bulut)
M = [g]
for k in range(9):
    a = k / 9 * math.tau + random.uniform(-0.3, 0.3)
    rr = random.uniform(0.2, 0.75)
    p0 = Vector((math.cos(a) * rr, math.sin(a) * rr, -0.18))
    boy = random.uniform(0.25, 0.6)
    yol = [p0 + Vector((0, 0, -boy * i / 6)) for i in range(7)]
    mm = tup(yol, lambda u: (0.08 + 0.1 * math.sin(u * math.pi * 0.95) ** 2 * u, 0.08 + 0.1 * math.sin(u * math.pi * 0.95) ** 2 * u), m=8, bas=1.0, evre=k / 9)
    kanal(mm, G=0.05, B=k / 9, A=lambda p, r, uv: 1.0 - 0.8 * r)
    M.append(mm)
kur(birlestir(*M), "bulut")

# düşen damla: üstte ince kesik iz, altta ağır baş (iz ve baş arasında boşluk)
iz = tup([Vector((0, 0, 0.35 + 0.65 * i / 6)) for i in range(7)], lambda u: (0.035 * (1 - u) + 0.004, 0.035 * (1 - u) + 0.004), m=6, bas=1.0, evre=0.1)
kanal(iz, G=0.05, B=0.1, A=lambda p, r, uv: 1.0 - 0.9 * r)
bas_ = tup([Vector((0, 0, -0.05 + 0.33 * i / 5)) for i in range(6)], lambda u: (0.07 * math.sin(min(1.0, (1 - u) * 1.6 + 0.15) * math.pi * 0.5) + 0.006,) * 2, m=8, bas=1.0, evre=0.2)
kanal(bas_, G=lambda p, r, uv: 0.7 if (r < 0.25 and math.cos(uv[1] * math.tau) > 0.6) else 0.05, B=0.2, A=1.0)
kur(birlestir(iz, bas_), "damla")


def leke_yap(ad, n_ada, R, tohum, NR=30, NH=3, sert=False):
    """yassı, loblu yağ adaları; kenarda yanardöner şerit (G)."""
    y = Yap()
    random.seed(tohum)
    for k in range(n_ada):
        if k == 0:
            cx, cy, r0 = 0.0, 0.0, R
        else:
            a = random.uniform(0, math.tau)
            d = random.uniform(0.55, 0.95) * R
            cx, cy, r0 = math.cos(a) * d, math.sin(a) * d, random.uniform(0.18, 0.35) * R
        base = len(y.V)
        for i in range(NR):
            a = i / NR * math.tau
            kenar = r0 * (0.82 + 0.16 * noise.noise(Vector((math.cos(a) * 2 + k, math.sin(a) * 2, tohum))) + 0.06 * math.sin(a * 5 + k))
            for j in range(NH + 1):
                s = j / NH
                p = Vector((cx + math.cos(a) * kenar * s, cy + math.sin(a) * kenar * s, 0.02 * (1 - s * s) + 0.004))
                y.nokta(p, s, 0.85 if j == NH else (0.62 if (j == NH - 1 and i % 4 == 0) else 0.03), k / max(1, n_ada), (s, i / NR))
        for i in range(NR):
            for j in range(NH):
                a_, b_ = base + i * (NH + 1) + j, base + ((i + 1) % NR) * (NH + 1) + j
                y.F.append((a_, b_, b_ + 1, a_ + 1))
    y.A = [1.0 - 0.7 * r for r in y.R]
    kur(y, ad, sert=sert)


leke_yap("leke", 3, 1.0, 5.7, NR=20, NH=2, sert=True)   # 60 tane düşer: bölünmez, az üçgen
leke_yap("gol", 9, 0.78, 7.1)

print("UCGEN (bölmeden önce)", ucgen_say())
disa_aktar("suiton_kokuu_no_jutsu")
if "--onizle" in sys.argv:
    onizle_su("suiton_kokuu_no_jutsu", "YAG", yerlesim={"fiskir": (-3, 0, 0), "bulut": (0, 0, 2.5), "damla": (-1.8, 0, 0), "leke": (3, 0, 0), "gol": (0, 0, 0)},
              acilar=[("capraz", (-5, -6, 4), (0, 0, 1), 8.0), ("ust", (0, -0.5, 9), (0, 0, 0), 8.0)])
