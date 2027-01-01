# Suiton: Hatō v2 (Suiton rehberi kart 050): tek yöne akan temiz dalga sırtı (palet W).
# sirt: 5.2 m genişlikte tek cephe; ön duvar koyu ve düzgün, tepe ince taraklı dudak öne kıvrılır, yan uçlar alçalıp geride kalır (+Y ileri);
# birlesim: iki yandan yükselip merkezde uzun çizgide birleşen iki alçak sırt; kopuk_iz: yerde kalan uzun, kesik köpük çizgisi.
# Çıkış: godot/data/fx_suiton_hato.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from s41_yardim import *

basla(50)
W2 = 2.6


def profil(s):
    """kesit: s 0 arka dip → 0.45 tepe → 0.75 dudak ucu (öne kıvrık) → 1 dudak altı (ön duvara döner). (y ileri, z yukarı)"""
    if s < 0.45:
        k = s / 0.45
        y = -1.6 + 1.5 * k                     # arkadan yükselen uzun sırt
        z = 2.2 * math.sin(k * math.pi * 0.5) ** 1.3
    elif s < 0.75:
        k = (s - 0.45) / 0.3
        a = k * math.pi * 0.85                  # tepeden öne kıvrılan dudak
        y = -0.1 + 0.7 * math.sin(a)
        z = 2.2 - 0.55 * (1 - math.cos(a)) + 0.25 * math.sin(a)
    else:
        k = (s - 0.75) / 0.25
        y = 0.6 - 0.45 * k                     # dudak altından ön duvara (koyu, düz) iner
        z = (2.2 - 0.55 * (1 - math.cos(math.pi * 0.85)) + 0.25 * math.sin(math.pi * 0.85)) * (1 - k) + 0.0 * k
        y = y * (1 - k) + 0.25 * k
    return y, z


def sirt(u, v):
    # u: genişlik (-W2..W2), v: kesit
    x = (u - 0.5) * 2 * W2
    e = abs(u - 0.5) * 2                        # 0 orta, 1 uç
    y, z = profil(v)
    olc = 1.0 - 0.55 * e ** 2                   # uçlar alçak
    geri = -0.9 * e ** 2                        # uçlar geride
    z *= olc
    y = y * (0.7 + 0.3 * olc) + geri
    # taraklı tepe: dudak bölgesinde ince dişler
    if 0.5 < v < 0.78:
        z += 0.08 * max(0.0, math.sin(x * 9.0)) * (1 - abs(v - 0.64) / 0.14)
    g = 0.85 if 0.6 < v < 0.76 else (0.8 if e > 0.9 else 0.0)
    return Vector((x, y, max(z, 0.0))), e, g, 0.5, 1.0 - 0.6 * e
yuzey(sirt, 26, 22, kutup=False).kur("sirt")

# birleşim: iki yandan merkeze kıvrılan alçak sırtlar (+Y boyunca 4 m)
bl = Y()
for sg in (-1, 1):
    def yan(u, v, sg=sg):
        y = 4.0 * u
        s = v * math.pi
        xc = sg * (0.9 - 0.6 * u)
        x = xc - math.cos(s) * 0.35 * sg
        z = math.sin(s) * (0.25 + 0.35 * u)
        return Vector((x, y, z)), u, (0.8 if 0.4 < v < 0.6 else 0.0), 0.5, 1.0 - 0.6 * (1 - u)
    bl.ekle(yuzey(yan, 12, 8, kutup=False, acik_v=True))
bl.kur("birlesim")


def iz(u, v):
    x = (u - 0.5) * 2 * W2 * 1.05
    y = (v - 0.5) * 0.55 * (1 - abs(u - 0.5) * 0.8) + 0.12 * math.sin(x * 1.3)
    z = 0.03 + 0.03 * math.sin(v * math.pi)
    hn = noise.noise(Vector((x * 1.8, y * 3, 2.7)))
    return Vector((x, y, z)), abs(u - 0.5) * 2, 0.9, 0.5, max(0.0, min(1.0, 0.6 + 0.6 * hn))
yuzey(iz, 26, 4, kutup=False, acik_v=True).kur("kopuk_iz")

disa_aktar("suiton_hato")
if "--onizle" in sys.argv:
    onizle_su("suiton_hato", "W", yerlesim={"birlesim": (0, -9, 0), "kopuk_iz": (0, -3, 0)},
              acilar=[("yan", (12, 0.5, 1.2), (0, -0.5, 1), 9.0), ("capraz", (-7, 7, 4), (0, -2, 0.8), 12.0), ("on", (0.5, 10, 1.2), (0, 0, 1), 7.0)])
