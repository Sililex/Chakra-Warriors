# Suiton: Gōsuikyaku no Jutsu v2 (Suiton rehberi kart 018): uyluk ve baldırda toplanan su gücüyle düz tekme.
#   basinc : bacak boyunca alttan üste yürüyen basınç bileziği (yarıçap 0.14, Z ekseni = bacak; dalgalı dudak)
#   jet    : kalkışta topuktan geriye açılan alçak jet (+Y jet yönü, yere yakın yassı)
#   koni   : tekmede ayak tabanından yayılan su (+Y tekme yönü; tabanda dar, dışa ve geriye kıvrılan dudaklar)
import sys, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2")
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/suiton/v2")
from v2_kit import basla, disa_aktar
from s11_20_yardim import Su, bant, yuzey, onizle_su
from mathutils import Vector, noise

ID = "suiton_gosuikyaku_no_jutsu"
basla(18)

def basinc(u, v):
    # u: kesit (0..1 kapalı), v: çevre
    a = v * math.tau
    th = u * math.tau
    rr = 0.15 + 0.035 * math.cos(th)
    h = 0.06 * math.sin(th) + 0.02 * math.sin(a * 5)
    return Vector((rr * math.cos(a), rr * math.sin(a), h)), 0.5, (1.0 if math.cos(th) > 0.4 and math.sin(th) > 0 else 0.0), v, 1.0
yuzey(8, 24, basinc).kur("basinc")

j = Su()
for sgn in (-1, 1):
    yol = [Vector((sgn * (0.05 + 0.25 * u), 1.6 * u, 0.05 + 0.25 * math.sin(u * math.pi) * (1 - 0.3 * u))) for u in [i / 13 for i in range(14)]]
    j.ekle(bant(yol, lambda i, u: (1, 0, 0), lambda u: 0.05 + 0.14 * u, lambda u: 0.045 + 0.02 * u, m=6,
                g_fn=lambda u, a: 1.0 if u > 0.6 or math.cos(a) > 0.75 else 0.1, a_fn=lambda u, a: 1.0 - 0.85 * u, b=0.5 + 0.2 * sgn))
j.kur("jet")

def koni(u, v):
    a = v * math.tau
    # u: taban (0) → dudak (1): önce ileri, sonra dışa ve geriye kıvrılır
    r = 0.1 + 0.9 * u ** 0.9
    tir = 1.0 + 0.3 * max(0.0, math.sin(a * 8 + 0.5)) ** 2 * u
    y = 0.9 * math.sin(u * math.pi * 0.75) - 0.25 * u * u
    return Vector((r * math.cos(a) * tir, y, r * math.sin(a) * tir)), u, (1.0 if u > 0.6 else 0.1), v, 1.0 - 0.8 * u
yuzey(8, 36, koni).kur("koni")

disa_aktar(ID)
if "--onizle" in sys.argv:
    import bpy
    bpy.data.objects["jet"].location = (2, 0, 0)
    bpy.data.objects["koni"].location = (4.5, 0, 0.8)
    onizle_su(ID, "J", acilar=[("capraz", (6, -5, 4), (2.3, 0.4, 0.3), 7.0)])
