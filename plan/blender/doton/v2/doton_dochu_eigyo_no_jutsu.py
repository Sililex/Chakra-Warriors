# Doton: Dochū Eigyo no Jutsu v2 (Doton rehberi kart 025, palet Y): balık gibi sessiz yanal süzülme.
# Kulaçlı yer altı tekniklerinden DAR iz ve düşük hareketle ayrılır: büyük taş sıçratma yok.
#   iz     : 1.2 m'lik dar oluk parçası (+Y ileri): ortada koyu ince yarık (R 0), iki yanda alçak toprak dudağı (G sırt).
#            A = kapanma sırası: dış kenar önce, en son orta çizgi (iz tek çizgide kapanır). Uçları sıfıra iner (parçalar üst üste biner).
#   dalis  : eğik dalış ağzı: önde yüksek, arkada alçak dudaklı elips, ortası koyu yarık (beden toprağa eğik girer).
#   kanat  : çıkışta yana açılan toprak kapağı (kökü menteşe, +X'e devrilir). Godot'ta iki yana çevrilip açılır.
import sys, os
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v2_kit import *
from d25_32_yardim import *

ID = "doton_dochu_eigyo_no_jutsu"
basla(25)


def iz_fn(u, v):
    y = (u - 0.5) * 1.2
    x = (v - 0.5) * 0.56
    ax = abs(x)
    uc = math.sin(math.pi * u) ** 0.6                       # uçlarda sıfıra
    dudak = math.exp(-((ax - 0.13) / 0.055) ** 2)           # iki alçak dudak
    yarik = math.exp(-(ax / 0.035) ** 2)
    sal = 0.012 * noise.noise(Vector((y * 3.0, x * 5.0, 1.3)))
    ic = 1.0 if ax < 0.13 else math.exp(-((ax - 0.13) / 0.06) ** 2)   # iki dudak arası zeminden az yukarıda (koyu yarık görünür)
    z = (0.065 * dudak + 0.012 * ic * (1 - yarik) + 0.006 * yarik) * uc + sal * uc - 0.045 * (1 - ic) - 0.02 * (1 - uc)
    R = 0.04 if ax < 0.045 else (1.0 if dudak > 0.5 else 0.55)
    G = 0.72 if dudak > 0.75 else 0.3
    A = 0.15 + 0.85 * (1.0 - min(1.0, ax / 0.28))           # dış kenar önce çözülür, orta çizgi en son
    return (x, y, z), R, G, 0.3 + 0.4 * u, A


izgara("iz", 14, 16, iz_fn)


def dalis_fn(u, v):
    a = v * math.tau
    r = u
    ex, ey = 0.45, 0.75                                      # ileri uzun elips (eğik giriş)
    on = max(0.0, math.sin(a))                               # +Y tarafı (ön dudak yüksek)
    dudak = math.exp(-((r - 0.72) / 0.16) ** 2)
    cuk = math.exp(-(r / 0.38) ** 2)
    k = 1.0 + 0.08 * noise.noise(Vector((math.cos(a) * 2, math.sin(a) * 2, 4.1)))
    x = math.cos(a) * r * ex * k
    y = math.sin(a) * r * ey * k
    z = dudak * (0.08 + 0.1 * on) - 0.18 * cuk - 0.02 * max(0.0, r - 0.92) / 0.08
    R = 0.03 if r < 0.4 else (1.0 if dudak > 0.45 else 0.6)
    G = 0.75 if dudak > 0.7 and on > 0.2 else 0.3
    return (x, y, z), R, G, v, 0.2 + 0.8 * (1.0 - r)


izgara("dalis", 10, 28, dalis_fn, kapali_v=True)


def kanat_fn(u, v):
    # u: boy (Y), v: kökten (menteşe, x=0) dışa / yukarı eğri kapak
    y = (u - 0.5) * 0.9
    uc = math.sin(math.pi * u) ** 0.5
    h = 0.34 * uc
    x = 0.05 * v + 0.04 * math.sin(v * math.pi)
    z = h * v
    kal = 0.05 * (1 - v) * uc
    x += kal
    R = v * 0.9 + 0.05
    G = 0.75 if v > 0.82 else 0.35
    return (x, y, z + 0.01 * noise.noise(Vector((y * 4, v * 3, 2.2)))), R, G, u, 1.0 - 0.6 * v


ob = izgara("kanat", 10, 6, kanat_fn)
# kapağa kalınlık: arka yüz (solidify)
md = ob.modifiers.new("kal", 'SOLIDIFY'); md.thickness = 0.06; md.offset = -1
bpy.context.view_layer.objects.active = ob
bpy.ops.object.modifier_apply(modifier="kal")

disa_aktar(ID)
if "--onizle" in sys.argv:
    onizle_d(ID, "dY", yerlesim={"iz": (0, 0, 0), "dalis": (0, 1.8, 0), "kanat": (0, -1.4, 0)},
             acilar=dort_aci((0, 0.2, 0), 4.0, 4.2))
