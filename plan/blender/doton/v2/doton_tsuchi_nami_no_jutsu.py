# Doton: Tsuchi Nami no Jutsu v2 (Doton rehberi kart 026, palet T): art arda üç toprak kabarması.
#   sirt      : dalga cephesinin bir dilimi (X 1 m genişlik, Godot'ta yay boyunca 15 dilim yan yana, üst üste biner; boy 1 m birim,
#               oyunda tepe yüksekliğiyle ölçeklenir). Kesit: arkada yumuşak yamaç, tepe hafif öne eğik, önde dik ve KATMANLI kesit
#               (açık tortu çizgileri G), dibi zeminin içine gömülü koyu kök (R). A: önce tepe çözülür.
#   dudak     : üçüncü dalganın öne devrilen üst dudağı; köken = menteşe (tepenin arka üst kenarı), +Y'ye (öne) devrilir.
#   tas_kesek0..2 : kırılmada kopan iri toprak kesekleri (sert, birkaç geniş pah).
import sys, os
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v2_kit import *
from d25_32_yardim import *

ID = "doton_tsuchi_nami_no_jutsu"
basla(26)

PROF = [(-0.95, -0.28), (-0.9, 0.0), (-0.62, 0.3), (-0.3, 0.68), (-0.02, 0.94), (0.16, 1.0), (0.28, 0.9),
        (0.31, 0.66), (0.29, 0.4), (0.31, 0.16), (0.34, 0.0), (0.36, -0.28)]
uz = [0.0]
for i in range(1, len(PROF)):
    uz.append(uz[-1] + math.dist(PROF[i], PROF[i - 1]))


def prof(t):
    s = t * uz[-1]
    for i in range(1, len(PROF)):
        if s <= uz[i] or i == len(PROF) - 1:
            w = (s - uz[i - 1]) / max(1e-6, uz[i] - uz[i - 1])
            a, b = PROF[i - 1], PROF[i]
            return a[0] + (b[0] - a[0]) * w, a[1] + (b[1] - a[1]) * w


def sirt_fn(u, v):
    x = u - 0.5
    hx = 1.0 - abs(2 * x) ** 4                                # uçta sıfır: dilim kapalı (komşusu üstüne biner)
    y, z = prof(v)
    n = noise.noise(Vector((x * 2.6, y * 2.2, z * 2.0 + 0.7)))
    zz = z * hx + (0.05 * n * hx if 0.0 < z < 0.97 else 0.0)
    yy = y * (0.9 + 0.1 * hx) + 0.04 * n
    R = min(1.0, max(0.0, (z + 0.02) / 0.26))
    on = y > 0.24 and 0.02 < z < 0.86
    katman = on and ((z * 4.6 + 0.15 * n) % 1.0) < 0.16
    G = 0.76 if z > 0.9 else (0.7 if katman else (0.42 if y < 0 else 0.3))
    A = 1.0 - 0.75 * max(0.0, z)
    return (x * 1.04, yy, zz), R, G, u, A


izgara("sirt", 10, 26, sirt_fn)

# dudak: tepeden öne kıvrılan, kalın, ucu aşağı sarkan dil (köken menteşede)
DP = [(0.0, 0.0), (0.18, 0.06), (0.36, 0.04), (0.5, -0.06), (0.58, -0.2)]


def dudak_fn(u, v):
    x = u - 0.5
    hx = 1.0 - 0.5 * abs(2 * x) ** 3
    k = v * (len(DP) - 1)
    i = min(int(k), len(DP) - 2)
    w = k - i
    y = DP[i][0] + (DP[i + 1][0] - DP[i][0]) * w
    z = DP[i][1] + (DP[i + 1][1] - DP[i][1]) * w
    n = noise.noise(Vector((x * 3, v * 2, 5.5)))
    return (x * 1.02, y * hx, z * hx + 0.03 * n), 0.6 + 0.4 * (1 - v), 0.76 if v < 0.55 else 0.4, u, 1.0 - 0.8 * v


ob = izgara("dudak", 10, 8, dudak_fn)
md = ob.modifiers.new("kal", 'SOLIDIFY'); md.thickness = 0.14; md.offset = -1
bpy.context.view_layer.objects.active = ob
bpy.ops.object.modifier_apply(modifier="kal")

for i in range(3):
    sert("tas_kesek%d" % i, tas_nokta(0.26 - i * 0.04, 0.2 - i * 0.02, 0.17 - i * 0.02, n=11 + i, tohum=i * 1.7, basik=0.7), b=i / 3.0)

disa_aktar(ID)
if "--onizle" in sys.argv:
    onizle_d(ID, "dT", yerlesim={"sirt": (0, 0, 0), "dudak": (0, 0.1, 1.0), "tas_kesek0": (1.3, 0, 0.2), "tas_kesek1": (1.8, 0.3, 0.2), "tas_kesek2": (2.2, -0.2, 0.2)},
             acilar=dort_aci((0.6, 0, 0.4), 3.2, 3.4))
