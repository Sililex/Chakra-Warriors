# Doton: Kakōgan v2 (Doton rehberi kart 029, palet A): parlatılmış sert taş yüzeyi.
# Yumruğu saran cilalı sert taş (birim boy: Godot'ta el kemiği + parmak boyuna ölçeklenir; kemik ekseni Blender Z = Godot Y):
#   tas_eldiven : yumruğu saran kabuk: az sayıda GENİŞ, temiz düzlem (cilalanmış), alın tarafında keskin pahlar. G = sırt (ışık alan kenar).
#   tas_mafsal  : boğumların üstünde öne çıkan sert vuruş sırtı (darbe çizgisi burada parlar).
#   tas_bilek   : bileği saran üç geniş pahlı kuşak levhası.
import sys, os
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v2_kit import *
from d25_32_yardim import *

ID = "doton_kakogan"
basla(29)

# kabuk: bilekten (z 0) boğumlara (z 0.95), alın düz ve geniş
P = []
for zz, rx, ry in ((0.0, 0.42, 0.34), (0.3, 0.55, 0.42), (0.62, 0.6, 0.46), (0.88, 0.56, 0.42)):
    for k in range(6):
        a = k / 6 * math.tau + (0.3 if zz > 0.5 else 0.0)
        P.append(Vector((math.cos(a) * rx, math.sin(a) * ry, zz)))
for x in (-0.38, 0.0, 0.38):
    P.append(Vector((x, 0.0, 1.0)))
P += [Vector((-0.3, -0.28, 0.98)), Vector((0.3, -0.28, 0.98)), Vector((-0.3, 0.28, 0.98)), Vector((0.3, 0.28, 0.98))]
sert("tas_eldiven", P, b=0.3, sirt_esik=0.7, kok_alt=-0.1)

# boğum sırtı: alın üstünde öne ve yana çıkan uzun sert kama
M = []
for x in (-0.5, -0.17, 0.17, 0.5):
    M += [Vector((x, -0.47, 0.72)), Vector((x, -0.47, 0.98)), Vector((x * 0.95, -0.3, 1.06)), Vector((x, -0.25, 0.7))]
M += [Vector((0, -0.6, 0.86))]
sert("tas_mafsal", M, b=0.6, sirt_esik=0.3)

# bilek kuşağı: üç levha (120° aralık)
for k in range(3):
    a0 = k / 3 * math.tau
    Q = []
    for da in (-0.85, 0.0, 0.85):
        for zz, rr in ((-0.18, 0.47), (0.05, 0.5), (0.12, 0.44)):
            for t in (0.0, 0.1):
                r2 = rr - t
                Q.append(Vector((math.cos(a0 + da) * r2, math.sin(a0 + da) * r2, zz)))
    ob = sert("tas_bilek%d" % k, Q, b=0.1 + k * 0.2, sirt_esik=0.2)

disa_aktar(ID)
if "--onizle" in sys.argv:
    onizle_d(ID, "dA", yerlesim={"tas_eldiven": (0, 0, 0), "tas_mafsal": (0, 0, 0), "tas_bilek0": (0, 0, 0), "tas_bilek1": (0, 0, 0), "tas_bilek2": (0, 0, 0)},
             acilar=dort_aci((0, 0, 0.45), 2.2, 2.0))
