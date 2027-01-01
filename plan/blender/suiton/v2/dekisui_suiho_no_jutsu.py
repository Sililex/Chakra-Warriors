# Dekisui Suihō no Jutsu v2 (Suiton rehberi kart 020): bedenden uzayıp hedef başını kavrayan su kılıfı.
#   kol       : ön koldan hedefe uzanan ince akış (+Y birim boy, 0 = el, 1 = baş; yana hafif kavis). A: uca doğru düşük (kökten uzar)
#   bag       : tutuş sürerken el ile kılıf arasındaki ince bağ (birim boy, ortası aşağı sarkar). A: ortada düşük (koparken ortadan incelir)
#   kese      : başı saran, ağırlıkla aşağı sarkan su kılıfı (merkez başta, alt kısmı damla gibi uzar)
#   kabarcik  : kılıf içinde yukarı çıkan küçük hava kabarcığı (yassı mercek)
import sys, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2")
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/suiton/v2")
from v2_kit import basla, disa_aktar
from s11_20_yardim import Su, bant, yuzey, onizle_su
from mathutils import Vector, noise

ID = "dekisui_suiho_no_jutsu"
basla(20)

yol = [Vector((0.18 * math.sin(u * math.pi), u, 0.12 * math.sin(u * math.pi * 2))) for u in [i / 23 for i in range(24)]]
bant(yol, lambda i, u: (0, 0, 1), lambda u: 0.07 * (1 - 0.5 * u) + 0.02, lambda u: 0.055 * (1 - 0.5 * u) + 0.015, m=6,
     g_fn=lambda u, a: 1.0 if math.cos(a) > 0.8 else 0.0, a_fn=lambda u, a: 1.0 - 0.85 * u, b=0.5, kab=0.15).kur("kol")

yol = [Vector((0.0, u, -0.22 * math.sin(u * math.pi))) for u in [i / 19 for i in range(20)]]
bant(yol, lambda i, u: (0, 0, 1), lambda u: 0.035 + 0.02 * abs(u - 0.5) * 2, lambda u: 0.03 + 0.015 * abs(u - 0.5) * 2, m=6,
     g_fn=lambda u, a: 0.0, a_fn=lambda u, a: 0.1 + 0.9 * abs(u - 0.5) * 2, b=0.5, kab=0.1).kur("bag")

def kese(u, v):
    a = v * math.tau
    # u: 0 tepe → 1 alt uç; altta ağırlıkla sarkar
    th = u * math.pi
    r = 0.3 * math.sin(th) ** 0.85 * (1.0 + 0.3 * math.sin(u * math.pi) * u) * (1.0 + 0.08 * math.sin(a * 3 + u * 5) * u)
    z = 0.32 * math.cos(th) - 0.42 * u ** 3
    kab = 1.0 + 0.06 * noise.noise(Vector((math.cos(a) * 2, math.sin(a) * 2, u * 3)))
    g = 1.0 if u < 0.12 else 0.0
    return Vector((r * math.cos(a) * kab, r * math.sin(a) * kab * 0.95, z)), 0.5 * u, g, v, 1.0 - 0.5 * (1 - u)
k = yuzey(14, 24, kese)
k.kur("kese")

def kab(u, v):
    a = v * math.tau
    th = u * math.pi
    r = 0.035 * math.sin(th)
    return Vector((r * math.cos(a), r * math.sin(a), 0.022 * math.cos(th))), 0.0, (1.0 if u < 0.3 else 0.0), 0.5, 1.0
yuzey(5, 10, kab).kur("kabarcik")

disa_aktar(ID)
if "--onizle" in sys.argv:
    import bpy
    o = bpy.data.objects
    o["kol"].scale = (1, 3, 1); o["bag"].location = (1, 0, 0); o["bag"].scale = (1, 3, 1)
    o["kese"].location = (0, 3.2, 0.2); o["kabarcik"].location = (0.6, 3.2, 0.2)
    onizle_su(ID, "W", acilar=[("capraz", (3, -1.5, 2), (0.3, 1.6, 0.1), 4.6)], renkler={"kabarcik": "B"})
