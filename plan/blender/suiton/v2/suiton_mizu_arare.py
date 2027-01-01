# Suiton: Mizu Arare v2 (Suiton rehberi kart 101): seri küçük dolu mermileri. Palet J.
# Parçalar (ayrı kökler): boncuk (kaynakta her çıkışta parlayan tane), bas (tane başı: önü kör, kısa beyaz ön kenar),
# iz (kısa kesik iz: ince ip + iki geride kalan damla, arada boşluk), tac (yüzeyde küçük nokta sıçrama tacı).
# Çıkış: godot/data/fx_suiton_mizu_arare.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from s101_110_yardim import *

basla(101)

# ---- bas: Ø 0.2, boy 0.42; ön (u=0) kör yarım küre, arka hızla incelir; ön %20 köpük (basınç kenarı)
yol = [Vector((0, 0.2 - 0.42 * i / 9, 0)) for i in range(10)]
def r_bas(u):
    if u < 0.3:
        k = math.sqrt(max(0.0, 1 - ((0.3 - u) / 0.3) ** 2))
        r = 0.1 * (0.25 + 0.75 * k)
    else:
        r = 0.1 * (1 - (u - 0.3) / 0.7) ** 1.3 + 0.008
    return (r, r * 0.92)
cubuk(yol, r_bas, m=7, foam=lambda u, a: 0.75 if u < 0.16 else (0.3 if u < 0.3 else 0.0), alfa=lambda u: 1.0 - 0.5 * u).kur("bas")

# ---- iz: ince ip (0.55 m) + iki ayrı geride kalan damla; A kuyruktan önce söner
iz = YA()
yol = [Vector((0.01 * math.sin(i), -0.18 - 0.55 * i / 7, 0.012 * math.cos(i * 1.3))) for i in range(8)]
iz.ekle(cubuk(yol, lambda u: (0.035 * (1 - u) + 0.004, 0.03 * (1 - u) + 0.004), m=5, alfa=lambda u: 1.0 - 0.9 * u))
for k, (yy, rr) in enumerate([(-0.92, 0.035), (-1.12, 0.024)]):
    p = [Vector((0.02 * (k - 0.5), yy + 0.05, 0.01)), Vector((0.02 * (k - 0.5), yy, 0.01)), Vector((0.02 * (k - 0.5), yy - 0.08, 0.01))]
    iz.ekle(cubuk(p, lambda u, rr=rr: (rr * math.sin(math.pi * (0.15 + 0.85 * u)) + 0.004,) * 2, m=5, alfa=lambda u, k=k: 0.4 - 0.2 * k))
iz.kur("iz")

# ---- tac: Ø ~0.7 küçük nokta sıçraması (Z yukarı = yüzey normali): 7 dışa kıvrılan ince diken + alçak çanak
tac = YA()
for k in range(7):
    a = k / 7 * math.tau + random.uniform(-0.25, 0.25)
    d = Vector((math.cos(a), math.sin(a), 0))
    boy = random.uniform(0.14, 0.26)
    pts = [d * (0.08 + 0.95 * boy * t) + Vector((0, 0, boy * math.sin(t * 2.2) * 0.75)) for t in [i / 4 for i in range(5)]]
    tac.ekle(cubuk(pts, lambda u: (0.045 * (1 - u) + 0.008,) * 2, m=4, foam=lambda u, a: 0.8 if u > 0.55 else 0.2, alfa=lambda u: 1.0 - 0.7 * u))
tac.ekle(dondur_profil([(0.0, 0.0), (0.07, 0.015), (0.12, 0.05), (0.14, 0.08)], m=9,
                       foam=lambda u, a: 0.7 if u > 0.8 else 0.0, alfa=lambda u, a: 1.0 - 0.4 * u))
tac.kur("tac")

# ---- boncuk: kaynakta parlayan küçük mercek tane (Ø 0.12), kenarı kesik beyaz
boncuk = dondur_profil([(0.0, -0.045), (0.05, -0.035), (0.065, 0.0), (0.05, 0.035), (0.0, 0.045)], m=7,
                       foam=lambda u, a: 0.75 if 0.35 < u < 0.65 and math.sin(a * 3) > -0.3 else 0.0)
boncuk.donustur(don=(90, 0, 0)).kur("boncuk")

disa_aktar("suiton_mizu_arare", seviye=1)

if "--onizle" in sys.argv:
    yer = {"bas": (0, 0, 0.6), "iz": (0, 0, 0.6), "tac": (1.4, 0, 0), "boncuk": (-0.8, 0.3, 0.6)}
    for ad, p in yer.items():
        bpy.data.objects[ad].location = p
    goster("suiton_mizu_arare", "sJ", acilar=[("yan", (6, -0.3, 0.5), (0, -0.3, 0.5), 3.0), ("capraz", (4, -3, 3), (0.3, -0.3, 0.3), 3.0)])
