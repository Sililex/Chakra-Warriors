# Mizu Tatsumaki v2 (Suiton rehberi kart 019): kullanıcının çevresini saran kısa, kalın su silindiri (uzun huni / seyahat izi YOK).
# Oyun: R = 2.6, H = 5.0.
#   cidar  : iki iç içe geçen kalın, geniş sarmal tabaka (aralarında ince eğik yarıklar); iç çekirdek boş
#   merkez : ayak çevresinde ters dönen alçak iç akış halkası
#   sargi  : hazırlıkta ayak çevresinden yükselen bitişik iki sargı (yarıçap 0.6 → 2.6)
#   bukum  : dış yüzeye çarpan atışın çevresel akışla bükülen izi (yay, uç ince)
#   yayil  : bitişte yere yatay yayılan alçak dalga halkası (birim yarıçap)
import sys, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2")
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/suiton/v2")
from v2_kit import basla, disa_aktar
from s11_20_yardim import Su, bant, yuzey, islak_dokusu, onizle_su
from mathutils import Vector, noise

ID = "mizu_tatsumaki"
basla(19)
R = 2.6
H = 5.0


def sarmal(z0, z1, rf, tur, th0, n):
    out = []
    for i in range(n):
        u = i / (n - 1)
        a = th0 + tur * math.tau * u
        r = rf(u)
        out.append(Vector((r * math.cos(a), r * math.sin(a), z0 + (z1 - z0) * u)))
    return out


c = Su()
for q in range(2):
    yol = sarmal(-0.1, H + 0.2, lambda u: R * (1.0 + 0.04 * math.sin(u * math.pi * 3)), 1.15, q * math.pi, 40)
    c.ekle(bant(yol, lambda i, u: (0, 0, 1), lambda u: 1.25 + 0.15 * math.sin(u * 7), lambda u: 0.3, m=6,
                g_fn=lambda u, a: 1.0 if math.cos(a) > 0.82 or u > 0.95 else 0.05,
                a_fn=lambda u, a: 1.0 - 0.45 * u, b=q / 2, evre=q * 4))
c.kur("cidar")

mk = Su()
for q in range(3):
    yol = sarmal(0.05, 0.5, lambda u: 1.0 + 0.35 * u, 0.75, q * math.tau / 3, 18)
    mk.ekle(bant(yol, lambda i, u: (0, 0, 1), lambda u: 0.18, lambda u: 0.14, m=6,
                 g_fn=lambda u, a: 1.0 if math.cos(a) > 0.8 else 0.0, a_fn=lambda u, a: 1.0 - 0.6 * u, b=q / 3, evre=q))
mk.kur("merkez")

sg = Su()
for q in range(2):
    yol = sarmal(0.0, H * 0.9, lambda u: 0.6 + (R - 0.6) * u ** 0.6, 1.3, q * math.pi + 0.3, 30)
    sg.ekle(bant(yol, lambda i, u: (0, 0, 1), lambda u: 0.35 + 0.2 * u, lambda u: 0.16, m=6,
                 g_fn=lambda u, a: 1.0 if u > 0.85 or math.cos(a) > 0.8 else 0.05, a_fn=lambda u, a: 1.0 - 0.8 * u, b=0.3 + q * 0.4, evre=q * 2))
sg.kur("sargi")

yol = [Vector((R * math.cos(u * 1.1), R * math.sin(u * 1.1), 0.0)) for u in [i / 15 for i in range(16)]]
bant(yol, lambda i, u: (0, 0, 1), lambda u: 0.22 * (1 - u) + 0.03, lambda u: 0.09 * (1 - u) + 0.02, m=6,
     g_fn=lambda u, a: 1.0 if u < 0.2 or math.cos(a) > 0.7 else 0.1, a_fn=lambda u, a: 1.0 - 0.85 * u, b=0.5).kur("bukum")

def yayil(u, v):
    a = v * math.tau
    rr = 0.7 + 0.3 * u
    h = 0.45 * math.sin(u * math.pi) ** 0.8 * (1.0 + 0.25 * max(0.0, math.sin(a * 12)) ** 4)
    return Vector((rr * math.cos(a), rr * math.sin(a), h)), u, (1.0 if 0.4 < u < 0.7 else 0.05), v, 1.0 - 0.6 * abs(u - 0.5)
yuzey(6, 48, yayil).kur("yayil")

disa_aktar(ID, dokular={"islak": islak_dokusu(64, 4.4)})
if "--onizle" in sys.argv:
    import bpy
    o = bpy.data.objects
    o["sargi"].location = (7, 0, 0); o["bukum"].location = (0, 0, 2.5); o["yayil"].location = (13, 0, 0); o["yayil"].scale = (3, 3, 1)
    onizle_su(ID, "W", acilar=[("yan", (6, -24, 2.5), (6, 0, 2.5), 22.0), ("capraz", (12, -14, 9), (5, 0, 1.5), 22.0)])
