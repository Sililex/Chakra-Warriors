# Kōmu Kekkaijutsu v2 (Suiton rehberi kart 055): sınırı hissedilen kızıl algı sisi. Palet R (kızıl akış).
# Sis = opak, kesik kenarlı yatay şerit katları, aralarında boşluk (yarı saydam bulanık katman yok; kural 25).
# kiyi: zemine oturan alçak sis eteği, 30° yay parçası (yarıçap 1; oyunda 12 parça, her biri kendi zemin yüksekliğine oturur)
# kusak0 / kusak1: sınırda ters akan iki şerit katı (30° parça, iki farklı kopuk deseni)
# ic0..2: içerde süzülen kısa yatay şeritler; nefes: ağızdan çıkan kısa kıvrık kızıl üfürük
# Eksen: +Y ileri (Godot -Z), +Z yukarı. Çıkış: godot/data/fx_komu_kekkaijutsu.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from s51_yardim import *

basla(55)


def yay(a0, a1, h0, h1, kal, n=12, m=4, tohum=0.0, uc_kes=0.18, ust_kirik=0.25, kopuk_bant=True):
    """yarıçap 1 yatay yay şeridi (XY düzleminde açı, Z yükseklik). Üst kenarı kırık, uçları incelip kesilir."""
    y = Yap()
    rows = []
    for ic in (0, 1):
        for i in range(n + 1):
            u = i / n
            a = math.radians(a0 + (a1 - a0) * u)
            uc = min(u, 1 - u) / uc_kes
            ince = min(1.0, uc) ** 0.6
            ust = h1 - (h1 - h0) * (1 - ince) * 0.5 - ust_kirik * (h1 - h0) * max(0.0, noise.noise(Vector((u * 6, tohum, 0.3))))
            alt = h0 + (h1 - h0) * (1 - ince) * 0.5
            row = []
            for j in range(m + 1):
                w = j / m
                z = alt + (ust - alt) * w
                bomb = math.sin(w * math.pi)
                r = 1.0 + (kal * bomb * ince if ic == 0 else -kal * bomb * ince)
                p = Vector((math.cos(a) * r, math.sin(a) * r, z))
                g = 0.7 if (kopuk_bant and w > 0.8 and noise.noise(Vector((u * 9, tohum, 2.0))) > 0.1) else 0.05
                row.append(y.nokta(p, u, g, tohum % 1.0, (u, w)))
            rows.append(row)
    N = n + 1
    for i in range(n):
        for j in range(m):
            a, b = rows[i][j], rows[i + 1][j]
            c, d = rows[i + 1][j + 1], rows[i][j + 1]
            y.F.append((a, b, c, d))
            a, b = rows[N + i][j], rows[N + i + 1][j]
            c, d = rows[N + i + 1][j + 1], rows[N + i][j + 1]
            y.F.append((d, c, b, a))
    y.A = [1.0 - 0.9 * abs(r - 0.5) * 2 for r in y.R]   # uçlardan söner
    return y


# zemine oturan etek: alçak, kalın, iç kenarı loblu
e = yay(0, 30, -0.1, 0.32, 0.12, n=12, m=3, tohum=0.2, uc_kes=0.02, ust_kirik=0.5)
kur(e, "kiyi")
# sınır kuşakları: 30° içinde iki kopuk parça (aralarında boşluk)
k0 = birlestir(yay(0, 17, 0.0, 0.42, 0.05, n=9, m=3, tohum=1.3), yay(20, 29, 0.08, 0.38, 0.05, n=6, m=3, tohum=2.1))
kur(k0, "kusak0")
k1 = birlestir(yay(2, 11, 0.0, 0.3, 0.05, n=6, m=3, tohum=3.7), yay(14, 30, 0.05, 0.4, 0.05, n=9, m=3, tohum=4.4))
kur(k1, "kusak1")
# iç şeritler: farklı uzunlukta yatay kesik şeritler (yarıçap 1, oyunda 2-6 m)
for v, (a1, h) in enumerate(((40, 0.18), (65, 0.26), (25, 0.14))):
    t = yay(0, a1, 0.0, h, 0.03, n=10 + v * 3, m=3, tohum=5.0 + v, uc_kes=0.25)
    kur(t, "ic%d" % v)
# nefes: ağızdan öne kıvrılarak açılan 3 kısa şerit dil
N_ = []
for k in range(3):
    ev = k / 3
    pts = crr([Vector((0, 0, 0)), Vector((0.06 * (k - 1), 0.35, 0.03)), Vector((0.16 * (k - 1), 0.8, 0.12 * (k - 1) + 0.05)),
               Vector((0.26 * (k - 1) + 0.05, 1.2, 0.02))], 9)
    t = serit(pts, lambda u: 0.03 + 0.11 * math.sin(u * math.pi) ** 0.7, lambda u: 0.012 + 0.02 * math.sin(u * math.pi), ton_evre=ev)
    kanal(t, G=lambda p, r, uv: 0.7 if r > 0.8 else 0.05, B=ev, A=lambda p, r, uv: 1.0 - 0.9 * r)
    N_.append(t)
kur(birlestir(*N_), "nefes")

print("UCGEN (bölmeden önce)", ucgen_say())
disa_aktar("komu_kekkaijutsu")
if "--onizle" in sys.argv:
    onizle_su("komu_kekkaijutsu", "R", yerlesim={"kusak0": (0, 0, 0.5), "kusak1": (0, 0, 1.1), "ic0": (-1.5, 0, 0.3), "ic1": (-1.5, 0, 0.8),
                                                    "ic2": (-1.5, 0, 1.3), "nefes": (1.5, -1, 0.5)},
              acilar=[("capraz", (4, -4, 2.5), (0, 0, 0.6), 4.0), ("ust", (0, 0, 8), (0, 0.01, 0), 4.0)])
