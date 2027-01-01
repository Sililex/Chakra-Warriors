# Mizufūsen no Jutsu v2 (Suiton rehberi kart 095): esnek boyunlu su balonu. Palet B.
# Parçalar: balon (önü dolgun, içteki su öne yığılmış, arkası tepede tek küçük düğüme toplanan elastik zar; yarıçap ~0.38 = mermi 0.35)
# · dugum (tepedeki düğüm + kısa boyun) · zar (temasta yanlardan açılan yırtık zar yaprağı) · sacilma (itiş yönüne yayılan yassı su yelpazesi)
# · islak dokusu. Çıkış: godot/data/fx_mizufusen_no_jutsu.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from s091_yardim import *

basla(95)
R = 0.38


# balon: u 0 ön (+Y) → 1 arka; önü dolgun ve alta sarkık, arka boyuna incelir
def balon(u, v):
    a = v * math.tau
    pr = math.sin(math.pi * u) ** (0.6 if u < 0.5 else 0.9)
    y = R * (1.0 - 2.15 * u) + 0.05
    rr = R * pr * (1.08 - 0.25 * u)
    x = math.cos(a) * rr
    z = math.sin(a) * rr * (0.95 if math.sin(a) > 0 else 1.06) - 0.05 * pr * (1 - u)
    # zar parıltısı: yalnız dar bir yay şeridi (ışık tarafında soğuk uzun yay)
    g = 0.7 if (0.18 < u < 0.42 and 0.18 < v < 0.3) else 0.0
    return Vector((x, y, z)), 0.3 + 0.7 * u, g, 0.4, 1.0


yuzey(balon, 16, 18).kur("balon")

# düğüm: arka tepede kısa boyun + küçük düğüm topu
dg = boru([Vector((0, -0.3, 0.0)), Vector((0, -0.44, 0.05)), Vector((0, -0.51, 0.11))], lambda u: 0.05 * (1 - 0.4 * u) + 0.01, nu=6, nv=8,
          foam=lambda u, v: 0.0, faz=0.7)
dg.ekle(yuzey(lambda u, v: (Vector((0, -0.53, 0.15)) + Vector((math.cos(v * math.tau) * math.sin(math.pi * u), math.sin(v * math.tau) * math.sin(math.pi * u),
                                                              math.cos(math.pi * u))) * 0.055, 1.0, 0.75 if u < 0.4 else 0.0, 0.7, 1.0), 6, 8))
dg.kur("dugum")


# zar yaprağı: küre parçası, dış kenarı dişli yırtık
def zar(u, v):
    el = math.radians(-50 + 100 * v)
    az = math.radians(70 * u)
    dis = 1.0 + 0.25 * max(0.0, math.sin(v * 14)) ** 2 * u
    r = R * (1.0 + 0.4 * u) * dis
    p = Vector((math.sin(az) * math.cos(el) * r, math.cos(az) * math.cos(el) * r * 0.6, math.sin(el) * r))
    return p, u, 0.75 if u > 0.8 else 0.0, 0.5, 1.0 - 0.8 * u


zr = yuzey(zar, 8, 10, kapali=False, kutup=False)
zr.kur("zar")


# saçılma: itiş yönüne (+Y) açılan yassı yelpaze, ön kenarı dilli, köpüklü
def sac(u, v):
    a = math.radians(-70 + 140 * v)
    dil = 1.0 + 0.35 * max(0.0, math.cos(v * 22)) ** 3
    r = (0.15 + 1.5 * u) * (dil if u > 0.6 else 1.0)
    z = 0.25 * math.sin(math.pi * u) * (1 - 0.5 * u) + 0.02
    return Vector((math.sin(a) * r, math.cos(a) * r, z)), u, 0.8 if u > 0.78 else 0.0, 0.6, 1.0 - 0.85 * u


yuzey(sac, 8, 22, kapali=False, kutup=False).kur("sacilma")

disa_aktar("mizufusen_no_jutsu", {"islak": islak_doku(128, 2.2, kol=7, golcuk=False)})
if "--onizle" in sys.argv:
    onizle_su("mizufusen_no_jutsu", "sB", yerlesim={"zar": (1.2, 0, 0), "sacilma": (3, 0, 0)},
              acilar=[("yan", (6, -1, 0.5), (1.2, 0, 0), 4.5), ("capraz", (4, 5, 3), (1.2, 0, 0), 4.5)])
