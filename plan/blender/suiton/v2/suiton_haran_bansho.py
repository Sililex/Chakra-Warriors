# Suiton: Haran Banshō v2 (Suiton rehberi kart 092): birbirini kesen dalga sırtlarından çalkantılı alan. Palet W.
# Parçalar: havuz (yapanın altında dönen koyu göl, yarıçap 1; oyunda 4.5) · sirt0/1 (merminin taşıdığı kıvrık kırılan sırt, 2.6 m geniş =
# mermi yarıçapı 1.3) · sicra (sırtların kesişiminde / sonunda dik serpinti) · yay (bitişteki çapraz sönüm yayı; tam halka değil) · damla.
# Çıkış: godot/data/fx_suiton_haran_bansho.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from s091_yardim import *

basla(92)


# ---------------------------------------------------------------- havuz: yassı mercek; üstte sarmal köpük kolları, kıyıda kabarık kenar
def havuz(u, v):
    a = v * math.tau
    r = math.sin(math.pi * u) ** 0.55
    ust = u < 0.5
    rim = math.exp(-((r - 0.9) / 0.07) ** 2)
    z = (0.06 + 0.1 * rim + 0.02 * n3(math.cos(a) * 3 * r, math.sin(a) * 3 * r, 1.0)) if ust else -0.04
    r *= 1.0 + 0.05 * math.sin(a * 5 + 1.0)
    g = 0.0
    if ust:
        kol = (v * 4 + r * 1.3) % 1.0
        if 0.2 < r < 0.85 and kol < 0.11:
            g = 0.72
        if rim > 0.6 and n3(math.cos(a) * 4, math.sin(a) * 4, 2.0) > -0.1:
            g = 0.7
    return Vector((math.cos(a) * r, math.sin(a) * r, z)), r, g, 0.3, 1.0 - 0.8 * r


yuzey(havuz, 14, 32).kur("havuz")


# ---------------------------------------------------------------- dalga sırtı: genişlik boyunca öne bükük yay, profil tabandan yükselip öne kıvrılan dudak
PROF = [(-0.55, -0.75), (-0.3, -0.2), (0.0, 0.35), (0.3, 0.85), (0.7, 0.95), (1.0, 0.7), (1.05, 0.4)]


def sirt_yap(evre, gen=1.45):
    def fn(t, s):
        s2 = s * 2 - 1
        e = max(0.08, (1.0 - abs(s2) ** 2.4)) ** 0.5
        q = egri_nokta([Vector((0, y, z)) for y, z in PROF], t)
        tepe = 1.0 + 0.16 * math.sin(s2 * 6.5 + evre) * min(1.0, t * 1.5)
        y = q.y * e - 0.55 * s2 * s2
        z = -0.75 + (q.z + 0.75) * e * tepe
        x = s2 * gen
        g = 0.82 if t > 0.72 else (0.72 if abs(s2) > 0.86 and t > 0.3 else 0.0)
        return Vector((x, y, z)), t, g, evre % 1.0, 1.0 - 0.45 * t - 0.4 * abs(s2)
    on = yuzey(fn, 14, 18, kapali=False, kutup=False)
    # arka yüz: kalınlık (ince levha değil, gövdeli dalga)
    arka = yuzey(lambda t, s: (lambda q: (q[0] + Vector((0, -0.16 * (1 - t) - 0.05, -0.04)), *q[1:]))(fn(t, s)), 14, 18, kapali=False, kutup=False, ters=True)
    on.ekle(arka)
    return on


sirt_yap(0.3).kur("sirt0")
random.seed(5)
sirt_yap(2.1, 1.35).kur("sirt1")

# ---------------------------------------------------------------- dik serpinti: tabandan yukarı fırlayan, uçları dışa savrulan diller
sc = Su()
for k in range(7):
    a = k / 7 * math.tau + random.uniform(-0.3, 0.3)
    h = random.uniform(1.3, 2.8)
    acil = random.uniform(0.15, 0.5)
    pts = [Vector((math.cos(a) * (0.15 + acil * t * t), math.sin(a) * (0.15 + acil * t * t), h * t)) for t in (0, 0.33, 0.66, 1.0)]
    kal = random.uniform(0.14, 0.22)
    sc.ekle(boru(pts, lambda u, kal=kal: kal * (1 - u) ** 0.7 + 0.015, nu=10, nv=7, foam=lambda u, v: 0.78 if u > 0.55 else 0.0,
                 alfa=lambda u, v: 1.0 - u * 0.85, faz=random.random()))
# taban taç
sc.ekle(yuzey(lambda u, v: (Vector((math.cos(v * math.tau) * (0.35 + 0.25 * u), math.sin(v * math.tau) * (0.35 + 0.25 * u),
                                    (0.35 + 0.3 * max(0.0, math.cos(v * math.tau * 6)) ** 3) * u)), u, 0.75 if u > 0.6 else 0.0, 0.5, 1.0 - 0.6 * u),
              4, 24, kapali=True, kutup=False))
sc.kur("sicra")

# ---------------------------------------------------------------- sönüm yayı: 150° açık yay, alçak sırt (yarıçap 1, oyunda büyür)
yay = boru([Vector((math.cos(math.radians(a)), math.sin(math.radians(a)), 0.05)) for a in range(-75, 76, 15)],
           lambda u: 0.13 * (math.sin(math.pi * u) ** 0.6) + 0.01, nu=22, nv=8, bas=0.45,
           foam=lambda u, v: 0.75 if (0.1 < v < 0.4) and 0.12 < u < 0.88 else 0.0, alfa=lambda u, v: 1.0 - abs(u - 0.5) * 1.4, faz=0.8)
yay.kur("yay")

dm = yuzey(lambda u, v: (Vector((math.cos(v * math.tau) * 0.16 * math.sin(math.pi * u) ** 0.8 * (1.0 - 0.55 * u),
                                 0.18 - 0.55 * u,
                                 math.sin(v * math.tau) * 0.14 * math.sin(math.pi * u) ** 0.8 * (1.0 - 0.55 * u))), u, 0.7 if u < 0.15 else 0.0, 0.3, 1.0),
           8, 8)
dm.kur("damla")

disa_aktar("suiton_haran_bansho", {"islak": islak_doku(256, 4.2, kol=0)})
if "--onizle" in sys.argv:
    onizle_su("suiton_haran_bansho", "sW",
              yerlesim={"havuz": (0, 0, 0), "sirt0": (-4, 0, 1), "sirt1": (4, 0, 1), "sicra": (0, -4, 0), "yay": (0, 4, 0), "damla": (6, -4, 0)},
              acilar=[("on", (0, 18, 3), (0, 0, 0.5), 14.0), ("capraz", (12, 12, 8), (0, 0, 0.5), 14.0), ("ust", (0, 0, 20), (0, 0, 0), 14.0)])
