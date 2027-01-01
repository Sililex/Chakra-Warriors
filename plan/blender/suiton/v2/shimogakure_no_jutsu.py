# Shimogakure no Jutsu v2 (Suiton rehberi kart 056): kırağı parçalarının arasında çözülen silüet. Palet K (sis ve yağış) + buz tonu.
# sert_kristal: tek kırağı kristali (boy 1, altıgen, sivri; düz yüzlü = her yüz ayrı ton yansıtır; bölünmez)
# sert_kume: yerde biten küçük kristal öbeği; ortu: yerde ince kırağı örtüsü (yarıçap 1, tüylü kesik kenar)
# perde: soğuk sis perdesi (opak, kat kat, aralarında boşluk; 3 m boy, 2.6 m en)
# Eksen: +Y ileri (Godot -Z), +Z yukarı. Çıkış: godot/data/fx_shimogakure_no_jutsu.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from s51_yardim import *

basla(56)


def duz_yuzlu(y_src):
    """Paylaşılan köşeleri yüz başına ayırır (düz normal: temiz geniş yüzler)."""
    z = Yap()
    z.A = []
    A = getattr(y_src, "A", None) or [1.0] * len(y_src.V)
    for f in y_src.F:
        ids = []
        for i in f:
            ids.append(z.nokta(y_src.V[i], y_src.R[i], y_src.G[i], y_src.B[i], y_src.UV[i]))
            z.A.append(A[i])
        z.F.append(tuple(ids))
    return z


def kristal(boy=1.0, r=0.12, ev=0.0):
    y = Yap()
    n = 6
    halkalar = []
    for (yy, rr) in ((0.0, r * 0.55), (boy * 0.18, r), (boy * 0.72, r * 0.85)):
        hk = []
        for j in range(n):
            a = j / n * math.tau + ev
            rj = rr * (1.0 + 0.18 * math.sin(j * 2.3 + ev * 5))
            hk.append(y.nokta(Vector((math.cos(a) * rj, yy, math.sin(a) * rj)), yy / boy, 0.05, ev, (yy / boy, j / n)))
        halkalar.append(hk)
    for k in range(2):
        for j in range(n):
            a, b = halkalar[k][j], halkalar[k][(j + 1) % n]
            c, d = halkalar[k + 1][(j + 1) % n], halkalar[k + 1][j]
            y.F.append((a, d, c, b))
    uc = y.nokta(Vector((0.02, boy, 0.01)), 1.0, 0.8, ev, (1.0, 0.5))
    for j in range(n):
        y.F.append((halkalar[2][j], uc, halkalar[2][(j + 1) % n]))
    kok = y.nokta(Vector((0, -0.04, 0)), 0.0, 0.05, ev, (0.0, 0.5))
    for j in range(n):
        y.F.append((halkalar[0][(j + 1) % n], kok, halkalar[0][j]))
    y.A = [1.0 - 0.8 * r_ for r_ in y.R]
    return y


kur(duz_yuzlu(kristal(1.0, 0.13, 0.2)), "sert_kristal", sert=True)

# yerde kristal öbeği: 5 kristal, yerden dışa eğik
K = []
for k in range(5):
    t = kristal(random.uniform(0.25, 0.55), random.uniform(0.04, 0.07), k * 0.7)
    a = k / 5 * 360 + random.uniform(-20, 20)
    egim = random.uniform(10, 40) if k else 5
    from mathutils import Matrix
    Rm = Matrix.Rotation(math.radians(a), 3, 'Z') @ Matrix.Rotation(math.radians(90 - egim), 3, 'X')
    t.V = [Rm @ v + Vector((math.cos(math.radians(a)) * 0.05 * k, math.sin(math.radians(a)) * 0.05 * k, 0)) for v in t.V]
    K.append(t)
kur(duz_yuzlu(birlestir(*K)), "sert_kume", sert=True)

# yer kırağı örtüsü: ince, tüylü kenarlı, düzensiz
o = Yap()
NR, NH = 48, 4
for i in range(NR):
    a = i / NR * math.tau
    kenar = 0.75 + 0.18 * noise.noise(Vector((math.cos(a) * 2, math.sin(a) * 2, 0.4))) + (0.14 if i % 3 == 0 else 0.0)
    for j in range(NH + 1):
        s = j / NH
        r = kenar * s
        o.nokta(Vector((math.cos(a) * r, math.sin(a) * r, 0.015 * (1 - s))), s, 0.75 if (j == NH and i % 3 == 0) else 0.05, 0.4, (s, i / NR))
for i in range(NR):
    for j in range(NH):
        a_, b_ = i * (NH + 1) + j, ((i + 1) % NR) * (NH + 1) + j
        o.F.append((a_, b_, b_ + 1, a_ + 1))
o.A = [1.0 - 0.7 * r for r in o.R]
kur(o, "ortu")

# sis perdesi: 3 kat yatay kesik şerit, kavisli, aralarında boşluk; üst kenar kırık
P = []
for k, (z0, z1, gen) in enumerate(((0.0, 0.9, 1.3), (1.05, 1.9, 1.15), (2.05, 2.9, 0.9))):
    pts = crr([Vector((-gen, -0.15 * k, 0)), Vector((0, 0.18, 0)), Vector((gen, -0.1 * k, 0))], 10)
    y = Yap()
    rows = []
    for i, p in enumerate(pts):
        u = i / (len(pts) - 1)
        uc = min(u, 1 - u) / 0.2
        ince = min(1.0, uc) ** 0.7
        ust = z1 - (z1 - z0) * 0.35 * max(0.0, noise.noise(Vector((u * 5, k, 0.7)))) - (z1 - z0) * 0.3 * (1 - ince)
        alt = z0 + (z1 - z0) * 0.3 * (1 - ince)
        row = []
        for j in range(4):
            w = j / 3
            for ic in (0, 1):
                pass
            row.append(y.nokta(Vector((p.x, p.y + 0.06 * math.sin(w * math.pi), alt + (ust - alt) * w)), u, 0.7 if (w > 0.9 and i % 2) else 0.05, k / 3, (u, w)))
        rows.append(row)
    for i in range(len(rows) - 1):
        for j in range(3):
            y.F.append((rows[i][j], rows[i + 1][j], rows[i + 1][j + 1], rows[i][j + 1]))
    y.A = [1.0 - 0.85 * abs(r - 0.5) * 2 for r in y.R]
    P.append(y)
kur(birlestir(*P), "perde")

print("UCGEN (bölmeden önce)", ucgen_say())
disa_aktar("shimogakure_no_jutsu")
if "--onizle" in sys.argv:
    onizle_su("shimogakure_no_jutsu", "K", yerlesim={"sert_kristal": (-2, 0, 0.5), "sert_kume": (-1, 0, 0), "ortu": (1, 0, 0), "perde": (3.5, 0, 0)},
              renkler={"sert_kristal": "BUZ", "sert_kume": "BUZ"},
              acilar=[("on", (0.5, -9, 1.5), (0.5, 0, 1.2), 8.0), ("capraz", (-5, -6, 4), (0.5, 0, 0.8), 8.0)])
