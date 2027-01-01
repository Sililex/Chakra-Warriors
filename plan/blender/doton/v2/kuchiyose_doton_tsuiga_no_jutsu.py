# Kuchiyose: Doton: Tsuiga no Jutsu v2 (Doton rehberi kart 028, palet D): topraktan hedefe ulaşan ninja köpekleri.
# Yalnız TOPRAK kısmı (köpekler oyunun kendi Blender modelleri / klipleri, çağrı sistemi aynen):
#   kabarti : yer altında koşan köpeğin önünde iten küçük toprak kabartısı (+Y ileri): önü dik ve yarık, arkası uzun alçak iz;
#             tepesinde koyu ince yarık (R 0), kırık sırt (G). A: arkadan öne kapanır.
#   agiz    : köpeğin burnu ve ön patileri çıkarken açılan ağız: kırık dudaklı halka, ortası koyu delik.
#   tas_topak0..2 : ağızdan kalkıp yana düşen iri kesekler (sert, birkaç geniş pah).
import sys, os
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v2_kit import *
from d25_32_yardim import *

ID = "kuchiyose_doton_tsuiga_no_jutsu"
basla(28)


def kab_fn(u, v):
    # u: boy (0 arka → 1 ön), v: çevre değil enine (-1..1)
    y = -0.75 + 1.05 * u
    x = (v - 0.5) * 0.62
    ax = abs(x) / 0.31
    prof = (u ** 1.6) * (1.0 - max(0.0, (u - 0.86) / 0.14) ** 2 * 0.9)   # arkadan öne yükselir, önü dik düşer
    en = max(0.0, 1.0 - ax ** 2)
    yarik = math.exp(-(x / 0.03) ** 2) * (u > 0.35)
    n = noise.noise(Vector((x * 5, y * 4, 1.1)))
    z = 0.3 * prof * en ** 0.8 - 0.05 * yarik * prof + 0.02 * n * en - 0.04 * (1 - en)
    R = 0.04 if yarik > 0.5 else min(1.0, 0.25 + prof * 1.2)
    G = 0.74 if (prof > 0.6 and ax < 0.5 and yarik < 0.3) else 0.35
    return (x * (0.8 + 0.25 * u), y, z), R, G, u, 0.15 + 0.85 * u


izgara("kabarti", 16, 12, kab_fn)


def agiz_fn(u, v):
    a = v * math.tau
    r = u
    k = 1.0 + 0.12 * noise.noise(Vector((math.cos(a) * 2.2, math.sin(a) * 2.2, 3.3)))
    dudak = math.exp(-((r - 0.62) / 0.18) ** 2) * (0.8 + 0.4 * abs(math.sin(a * 2.5 + 0.7)))
    cuk = math.exp(-(r / 0.42) ** 2)
    x, y = math.cos(a) * r * 0.6 * k, math.sin(a) * r * 0.6 * k
    z = 0.16 * dudak - 0.25 * cuk - 0.04 * max(0.0, r - 0.9) / 0.1
    R = 0.02 if r < 0.42 else (1.0 if dudak > 0.4 else 0.5)
    G = 0.76 if dudak > 0.75 else 0.3
    return (x, y, z), R, G, v, 0.2 + 0.8 * (1 - r)


izgara("agiz", 10, 26, agiz_fn, kapali_v=True)
for i in range(3):
    sert("tas_topak%d" % i, tas_nokta(0.13 - i * 0.02, 0.1, 0.08, n=10 + i, tohum=i * 2.3 + 0.4, basik=0.7), b=i / 3)

disa_aktar(ID)
if "--onizle" in sys.argv:
    onizle_d(ID, "dD", yerlesim={"kabarti": (0, 0, 0), "agiz": (0, 1.4, 0), "tas_topak0": (0.8, 1.3, 0.1), "tas_topak1": (1.1, 1.0, 0.1), "tas_topak2": (1.2, 1.5, 0.1)},
             acilar=dort_aci((0.3, 0.5, 0.1), 2.6, 2.8))
