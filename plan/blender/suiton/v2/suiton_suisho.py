# Suiton: Suishō v2 (Suiton rehberi kart 014): avuç içinden iten dolgun su sütunu.
# Oyun: 13 m, yarım açı 14° (uçta ~3 m yarıçap), yükseklik 2.8.
#   jet  : +Y boyunca 13 m sütun; el kadar dar kök (0.25) hızla genişler; düzenli kesitler, uzunlamasına damarlar (oluk + köpük çizgisi,
#          tek yönde akar), önde kırılan tırtıklı dudak. A: kök düşük (akış kesilince kökten kopar)
#   kok  : avuçta püskürme yakası (dar, kısa)
#   yaka : göğse çarpan akışın ayrıldığı yassı yaka (+Y akış yönü; halka dışa ve geriye kıvrılır)
import sys, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2")
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/suiton/v2")
from v2_kit import basla, disa_aktar
from s11_20_yardim import Su, yuzey, onizle_su, islak_dokusu
from mathutils import Vector, noise

ID = "suiton_suisho"
basla(14)
L = 13.0
DAMAR = 7


def jet(u, v):
    a = v * math.tau
    z = u * L
    r = 0.25 + 2.2 * (1.0 - math.exp(-u * 3.2)) + 0.5 * u
    r *= 1.0 + 0.07 * math.sin(u * math.pi * 7 - 0.5) * min(1.0, u * 6)   # düzenli kesitler (kabaran dilimler)
    if u < 0.04:
        r = 0.25 * (0.4 + 0.6 * u / 0.04)
    ol = math.cos(a * DAMAR + u * 2.2)          # damarlar hafif burgulu, tek yönde
    r *= 1.0 + 0.07 * ol + 0.05 * noise.noise(Vector((math.cos(a) * 2, math.sin(a) * 2, u * 9)))
    on = max(0.0, (u - 0.9) / 0.1)
    r *= 1.0 + 0.35 * on * on + 0.2 * on * max(0.0, math.sin(a * 9 + 1.3))   # önde mantar gibi kıvrılan dudak
    z += 0.5 * on * math.sin(a * 5 + 0.4) - 0.9 * on * on
    g = 1.0 if (ol > 0.86 and u > 0.08) or u > 0.93 else 0.05
    return Vector((r * math.cos(a), z, r * math.sin(a) * 0.82)), u, g, 0.5, 0.08 + 0.92 * u
j = yuzey(28, 32, jet)
# ön kapak: hafif basık alın
n0 = len(j.V)
mrk = j.nokta(Vector((0, L - 0.2, 0)), 1.0, 1.0, 0.5, 1.0, (1.0, 0.5))
son = [i for i in range(len(j.V) - 1 - 32, len(j.V) - 1)]
for q in range(32):
    j.F.append((son[q], son[(q + 1) % 32], mrk))
j.kur("jet")

def kok(u, v):
    a = v * math.tau
    r = 0.18 + 0.32 * u
    tir = 1.0 + 0.3 * max(0.0, math.sin(a * 6)) ** 2 * u
    return Vector((r * math.cos(a) * tir, 0.35 * u - 0.1, r * math.sin(a) * tir)), u, (1.0 if u > 0.6 else 0.1), v, 1.0 - 0.7 * u
yuzey(4, 24, kok).kur("kok")

def yaka(u, v):
    a = v * math.tau
    # u: iç kenar (göğüs) → dış dudak; dışa açılıp akış yönünde (+Y) ileri kıvrılır
    r = 0.35 + 1.3 * u
    tir = 1.0 + 0.22 * max(0.0, math.sin(a * 9 + 0.6)) ** 2 * u
    y = 0.9 * u * u - 0.15 * u
    return Vector((r * math.cos(a) * tir, y, r * math.sin(a) * tir * 0.9)), u, (1.0 if u > 0.55 else 0.15), v, 1.0 - 0.8 * u
yuzey(6, 40, yaka).kur("yaka")

disa_aktar(ID, dokular={"islak": islak_dokusu(64, 8.3, 2.2)})
if "--onizle" in sys.argv:
    import bpy
    bpy.data.objects["yaka"].location = (5, 6, 0)
    bpy.data.objects["kok"].location = (0, -1, 0)
    onizle_su(ID, "J", acilar=[("yan", (16, 6.5, 1), (0, 6.5, 0), 18.0), ("omuz", (-2.5, -4, 1.6), (0, 8, 0), 12.0),
                               ("capraz", (9, -2, 6), (1, 6.5, 0), 16.0)])
