# Suiton: Suigun Suima no Jutsu v2 (Suiton rehberi kart 097): yüzeyden yükselen sudan savaşçılar. Palet D.
# Parçalar: govde (baş, omuz, göğüs; bel aşağı su sütununa dönüp birikintiye akar; 2.0 m) · kol (omuzdan sarkan kol + yumruk; köken omuz)
# · taban (ayaktaki dönen birikinti, yarıçap 1) · islak dokusu. Çözülme sırası (A) tepeden aşağı: vurulan / dağılan gövde bacaklara dökülür.
# Çıkış: godot/data/fx_suiton_suigun_suima.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from s091_yardim import *

basla(97)

# (z, rx, ry) halkaları: tepeden tabana
HALKA = [(2.02, 0.0, 0.0), (1.98, 0.1, 0.1), (1.88, 0.17, 0.17), (1.74, 0.15, 0.15), (1.64, 0.11, 0.1), (1.58, 0.42, 0.2),
         (1.46, 0.5, 0.25), (1.24, 0.38, 0.24), (1.0, 0.22, 0.18), (0.8, 0.2, 0.18), (0.5, 0.26, 0.24), (0.22, 0.36, 0.34),
         (0.08, 0.55, 0.52), (0.0, 0.62, 0.6)]


def ara(z):
    for (z0, a0, b0), (z1, a1, b1) in zip(HALKA[:-1], HALKA[1:]):
        if z1 <= z <= z0:
            w = (z0 - z) / max(1e-6, z0 - z1)
            w = w * w * (3 - 2 * w)
            return a0 + (a1 - a0) * w, b0 + (b1 - b0) * w
    return HALKA[-1][1], HALKA[-1][2]


def govde(u, v):
    a = v * math.tau
    z = 2.02 * (1 - u) + 0.0 * u
    rx, ry = ara(z)
    if u >= 1.0:
        rx = ry = 0.0
    on = 1.0 + (0.12 if math.sin(a) > 0 and 0.9 < z < 1.5 else 0.0) * math.sin(a)      # göğüs önde dolgun
    kip = 1.0 + 0.05 * n3(math.cos(a) * 2, math.sin(a) * 2, z * 3)
    p = Vector((math.cos(a) * rx * kip, math.sin(a) * ry * kip * on, z))
    g = 0.0
    if z < 0.16:
        g = 0.78                                   # tabanda kırılan kıyı köpüğü
    elif abs(z - 1.56) < 0.05 and abs(math.cos(a)) > 0.8:
        g = 0.7                                    # omuz uçları
    elif z < 0.9 and ((v * 5 + z * 1.6) % 1.0) < 0.1:
        g = 0.68                                   # sütunda aşağı sarmal akış şeritleri
    return p, max(0.0, 0.6 - z * 0.3), g, 0.3, 0.15 + 0.85 * (1.0 - z / 2.05)


yuzey(govde, 30, 20).kur("govde")

# kol: köken omuz (0,0,0), aşağı ve hafif öne; ucunda yumruk
kl = boru([Vector((0, 0, 0)), Vector((0.03, 0.08, -0.32)), Vector((0.02, 0.18, -0.6)), Vector((0, 0.24, -0.72))],
          lambda u: 0.11 - 0.03 * u + 0.02 * math.sin(math.pi * u), nu=12, nv=8,
          foam=lambda u, v: 0.7 if u > 0.88 else 0.0, alfa=lambda u, v: 0.5 + 0.4 * u, faz=0.6)
kl.ekle(yuzey(lambda u, v: (Vector((0, 0.27, -0.8)) + Vector((math.cos(v * math.tau) * math.sin(math.pi * u) * 0.12, math.sin(v * math.tau) * math.sin(math.pi * u) * 0.13,
                                                              math.cos(math.pi * u) * 0.12)), 1.0, 0.0, 0.6, 0.9), 6, 8))
kl.kur("kol")


# taban: yassı dönen birikinti, sarmal köpük
def taban(u, v):
    a = v * math.tau
    r = math.sin(math.pi * u) ** 0.5
    ust = u < 0.5
    z = (0.05 + 0.04 * math.exp(-((r - 0.85) / 0.1) ** 2)) if ust else -0.03
    g = 0.72 if ust and (((v * 3 + r * 1.4) % 1.0) < 0.1 or r > 0.9) else 0.0
    return Vector((math.cos(a) * r, math.sin(a) * r, z)), r, g, 0.5, 1.0 - 0.8 * r


yuzey(taban, 10, 24).kur("taban")

disa_aktar("suiton_suigun_suima", {"islak": islak_doku(128, 3.1, golcuk=True)})
if "--onizle" in sys.argv:
    onizle_su("suiton_suigun_suima", "sD", yerlesim={"kol": (0.5, 0, 1.5), "taban": (0, 0, 0)},
              acilar=[("on", (0, 8, 1.2), (0, 0, 1.0), 4.0), ("capraz", (5, 5, 3), (0, 0, 1.0), 4.0)])
