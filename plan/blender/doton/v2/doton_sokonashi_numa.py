# Doton: Sokonashi Numa v2 (Doton rehberi kart 030, palet M): içeri çöken ağır bataklık.
# Zemin takımı yatay (XY, +Z yukarı), yarıçap 6 m (eski etki alanı):
#   havuz     : yassı balçık diski; R = merkezden kenara (0 merkez: koyu derin tabaka, 1 kenar: açık nemli), kenarda kalkık balçık dudağı,
#               dış kenar zeminin altına kıvrılır. A = kapanma sırası (kenar önce kurur). UV.x = yarıçap, UV.y = açı (damar deseni).
#   ada0..2   : yüzeydeki büyük balçık kabuğu adaları (kalın kenarlı, üstü hafif kubbe); merkezde alçalıp gömülürler.
#   tas_kenar0..2 : kenardaki kuru toprak parçaları (sert, geniş pahlı): ağır ağır gömülür.
#   kabarcik  : kapanışta yüzeye çıkan iri hava cebi (kalın çeperli kubbe).
#   yaka      : batan bacağı saran ağır balçık halkası (iç yarıçap ~0.3 m, topaklı).
import sys, os
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v2_kit import *
from d25_32_yardim import *

ID = "doton_sokonashi_numa"
basla(30)
RAD = 6.0


def havuz_fn(u, v):
    a = v * math.tau
    k = 1.0 + 0.045 * noise.noise(Vector((math.cos(a) * 1.8, math.sin(a) * 1.8, 0.4))) + 0.02 * math.sin(a * 9)
    r = u * RAD * k
    dudak = math.exp(-((u - 0.9) / 0.045) ** 2)
    z = 0.03 + 0.03 * u * u + 0.12 * dudak - 0.16 * max(0.0, (u - 0.95) / 0.05)
    z += 0.012 * noise.noise(Vector((math.cos(a) * r * 0.8, math.sin(a) * r * 0.8, 2.0))) * (u < 0.85)
    R = min(1.0, max(0.0, (u - 0.12) / 0.55))
    return (math.cos(a) * r, math.sin(a) * r, z), R, 0.3, v, 1.0 - u * 0.95


izgara("havuz", 14, 40, havuz_fn, kapali_v=True)


def ada(ad, rad, tohum):
    def fn(u, v):
        a = v * math.tau
        k = 1.0 + 0.22 * noise.noise(Vector((math.cos(a) * 1.3, math.sin(a) * 1.3, tohum))) + 0.08 * math.sin(a * 3 + tohum)
        r = u * rad * k
        kenar = max(0.0, (u - 0.82) / 0.18)
        z = 0.09 + 0.05 * (1 - u * u) - 0.22 * kenar ** 1.5
        R = 1.0 if u < 0.82 else 0.15
        G = 0.7 if 0.7 < u < 0.86 else 0.35
        return (math.cos(a) * r, math.sin(a) * r, z), R, G, u, 1.0 - 0.7 * u
    izgara(ad, 7, 22, fn, kapali_v=True)


ada("ada0", 1.0, 1.0)
ada("ada1", 0.75, 2.6)
ada("ada2", 0.55, 4.1)
for i in range(3):
    sert("tas_kenar%d" % i, tas_nokta(0.35 - i * 0.06, 0.26, 0.18 - i * 0.02, n=11 + i, tohum=0.9 + i * 1.4, basik=0.55, alt=0.6), b=i / 3)


def kab_fn(u, v):
    a = v * math.tau
    el = u * math.pi * 0.5
    r = 0.5 * math.cos(el) + 0.06 * (1 - u) ** 4
    z = 0.46 * math.sin(el) - 0.04
    n = 0.025 * noise.noise(Vector((math.cos(a) * 2, math.sin(a) * 2, u * 2 + 3)))
    return (math.cos(a) * (r + n), math.sin(a) * (r + n), z), 0.25 + 0.75 * u, 0.3, v, 0.2 + 0.8 * (1 - u)


izgara("kabarcik", 10, 24, kab_fn, kapali_v=True)


def yaka_fn(u, v):
    a = u * math.tau
    b = v * math.tau
    R0 = 0.42 + 0.04 * math.sin(a * 5 + 1.0)
    rr = 0.12 * (1.0 + 0.25 * noise.noise(Vector((math.cos(a) * 2, math.sin(a) * 2, b * 0.3 + 6))))
    x = (R0 + rr * math.cos(b)) * math.cos(a)
    y = (R0 + rr * math.cos(b)) * math.sin(a)
    z = rr * math.sin(b) * 0.8 + 0.02 * math.sin(a * 3)
    return (x, y, z), 0.3 + 0.7 * max(0.0, math.sin(b)), 0.3, u, 0.3 + 0.7 * max(0.0, -math.sin(b) * 0.5 + 0.5)


ob = izgara("yaka", 28, 10, yaka_fn)
# yaka: u ve v kapalı halka; izgara u'yu kapatmıyor → son halkayı ilkine kaynak
bpy.context.view_layer.objects.active = ob
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.remove_doubles(threshold=0.004)
bpy.ops.object.mode_set(mode='OBJECT')

disa_aktar(ID)
if "--onizle" in sys.argv:
    onizle_d(ID, "dM", camurlar=("havuz", "yaka", "kabarcik"),
             yerlesim={"havuz": (0, 0, 0), "ada0": (-1.5, 0.8, 0), "ada1": (1.8, -1.2, 0), "ada2": (0.2, 2.6, 0),
                       "tas_kenar0": (5.2, 0.8, 0.05), "tas_kenar1": (-4.8, -2.5, 0.05), "tas_kenar2": (2.0, 5.0, 0.05),
                       "kabarcik": (-0.3, -0.5, 0), "yaka": (3.0, 2.0, 0.1)},
             acilar=dort_aci((0, 0, 0), 9.0, 13.0))
