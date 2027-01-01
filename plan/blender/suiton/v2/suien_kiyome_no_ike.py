# Suien: Kiyome no Ike v2 (Suiton rehberi kart 106): dostları besleyen sakin, eşmerkezli kutsal havuz. Palet G.
# Parçalar (yarıçap 1; oyunda 5.5): halka (açılışta ayak altından yayılan ince halka), havuz (sığ, sakin disk: ortası temiz, yalnız
# kıyı kesik köpük; A kıyıda düşük -> bitişte su içeri çekilir), dalga (içten dışa yayılan alçak sakin halka), nokta (şifa alan dostun
# bileğine çıkan küçük ışık tanesi), kir (arınmada bir kez dışarı atılan kirli halka). Çıkış: godot/data/fx_suien_kiyome_no_ike.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from s101_110_yardim import *

basla(106)


def havuz(u, v):
    r = u
    a = v * math.tau
    kenar = 1.0 + 0.04 * gn((math.cos(a) * 2, math.sin(a) * 2, 0), 1.0, 1)
    rr = r * kenar
    z = 0.06 - 0.03 * (1 - r * r) + 0.006 * math.sin(r * 22)
    kp = 0.75 if r > 0.95 else (0.62 if (r > 0.88 and math.sin(a * 13) > 0.3) else 0.0)
    return (Vector((math.cos(a) * rr, math.sin(a) * rr, z)), r, kp, (a / math.tau * 4) % 1.0, 1.0 - 0.85 * r ** 1.5)
yuzey(havuz, 10, 40, kapali_v=True).kur("havuz")


def halka(u, v):
    a = v * math.tau
    w = 0.035
    r = 1.0 - w + w * 2 * u
    z = 0.07 + 0.04 * math.sin(u * math.pi)
    return (Vector((math.cos(a) * r, math.sin(a) * r, z)), u, 0.8 if 0.3 < u < 0.7 else 0.4, v, 1.0)
yuzey(halka, 3, 48, kapali_v=True).kur("halka")


def dalga(u, v):
    a = v * math.tau
    r = 0.96 + 0.04 * u
    z = 0.065 + 0.03 * math.sin(u * math.pi)
    return (Vector((math.cos(a) * r, math.sin(a) * r, z)), u, 0.0, v, 1.0 - 0.6 * abs(math.sin(a * 3)))
yuzey(dalga, 3, 48, kapali_v=True).kur("dalga")

# nokta: yukarı sivrilen küçük ışık tanesi (boy 0.14)
cubuk([Vector((0, 0, -0.04)), Vector((0, 0, 0.02)), Vector((0, 0, 0.1))], lambda u: ((0.035 * math.sin(math.pi * (0.25 + 0.75 * u)) * (1 - u) ** 0.5 + 0.004),) * 2,
      m=6, foam=lambda u, a: 0.85).kur("nokta")

# kir: dışa atılan kirli halka (yarıçap 0.6, dişli dış kenar)
def kir(u, v):
    a = v * math.tau
    r = 0.4 + 0.2 * u + 0.06 * max(0.0, math.sin(a * 9)) * u
    z = 0.25 * math.sin(u * math.pi) * (1 - 0.5 * u)
    return (Vector((math.cos(a) * r, math.sin(a) * r, z)), u, 0.0, v, 1.0 - 0.8 * u)
yuzey(kir, 4, 40, kapali_v=True).kur("kir")

disa_aktar("suien_kiyome_no_ike", seviye=1)

if "--onizle" in sys.argv:
    bpy.data.objects["halka"].location = (0, 0, 0.0)
    bpy.data.objects["dalga"].scale = (0.6, 0.6, 1)
    bpy.data.objects["nokta"].location = (1.6, 0, 0.3)
    bpy.data.objects["kir"].location = (1.6, 1.2, 0)
    goster("suien_kiyome_no_ike", "sG", renkler={"kir": ["8C8466", "5E5440", "3A3326"]},
           acilar=[("capraz", (3, -3, 2.2), (0.3, 0.2, 0), 4.5), ("ust", (0.3, -0.01, 6), (0.3, 0, 0), 4.0)])
