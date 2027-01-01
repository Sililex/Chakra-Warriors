# Suiton: Teppunokyū: Kaiten v2 (Suiton rehberi kart 013): üzerinde silahlı kullanıcı taşıyan eğik girdap.
#   girdap : ayak altındaki sığ girdap: dört sarmal kol içe ve aşağı kıvrılır (üst yüz ayak düzlemi, Z=0), alt ucu 1 m aşağıda burgu
#   kilic  : silahın dairesel izi: suyun üstünde ayrı kat, 300° ince hilal (yarıçap 1.7, Z=0 düzlemi), dış kenarı köpük
#   kesik  : vuruş anında köpük yayını bölen iki ayrık dudak (+Y kesik yönü)
#   topla  : başlangıçta ayak çevresinden yükselip içe kapanan altı kısa dil
#   tac    : inişte ayak altında açılan yassı taç
import sys, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2")
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/suiton/v2")
from v2_kit import basla, disa_aktar
from s11_20_yardim import Su, bant, yuzey, islak_dokusu, onizle_su
from mathutils import Vector, noise

ID = "suiton_teppunokyu_kaiten"
basla(13)

# --- girdap: dört sarmal kol (dış üst → iç alt)
g = Su()
for q in range(4):
    yol = []
    for i in range(26):
        u = i / 25
        r = 1.75 * (1 - u) ** 0.85 + 0.08
        a = q * math.tau / 4 + u * math.tau * 0.95
        z = -0.05 - 1.05 * u ** 1.6
        yol.append(Vector((r * math.cos(a), r * math.sin(a), z)))
    g.ekle(bant(yol, lambda i, u: (0, 0, 1), lambda u: 0.2 + 0.12 * (1 - u), lambda u: 0.34 * (1 - u) + 0.08, m=6,
                g_fn=lambda u, a: 1.0 if (u < 0.1 and math.sin(a) > 0.5) or (math.cos(a) > 0.85 and math.sin(a) > -0.2) else 0.08,
                a_fn=lambda u, a: 1.0 - 0.5 * (1 - u), b=q / 4, evre=q * 2))
# orta düz yüz: ayak altında sakin su (ortası temiz)
def orta(u, v):
    a = v * math.tau
    r = 0.95 * u
    return Vector((r * math.cos(a), r * math.sin(a), -0.08 - 0.25 * (1 - u) ** 2)), 0.2, 0.0, 0.5, 1.0
g.ekle(yuzey(4, 20, orta))
g.kur("girdap")

# --- kilic: ince hilal (Z=0 düzleminde, 300°), dış kenar köpük; baş kalın kuyruk ince
def kilic(u, v):
    # u: yay boyunca 0 kuyruk → 1 baş; v: kesit (iç → dış → iç kapalı)
    a = u * math.radians(300)
    gen = 0.04 + 0.26 * u ** 1.5
    kal = 0.015 + 0.04 * u
    th = v * math.tau
    rr = 1.7 + math.cos(th) * gen
    zz = math.sin(th) * kal
    return Vector((rr * math.cos(a), rr * math.sin(a), zz)), u, (1.0 if math.cos(th) > 0.2 else 0.3), 0.5, 0.15 + 0.85 * u
yuzey(40, 8, kilic).kur("kilic")

# --- kesik: iki ayrık dudak (+Y yönünde, ±X'e açılır)
k = Su()
for sgn in (-1, 1):
    yol = [Vector((sgn * (0.05 + 0.55 * u * u), -0.3 + 1.1 * u, 0.25 * math.sin(u * math.pi))) for u in [i / 11 for i in range(12)]]
    k.ekle(bant(yol, lambda i, u: (0, 0, 1), lambda u: 0.22 * math.sin(max(0.08, u) * math.pi) ** 0.6, lambda u: 0.05, m=6,
                g_fn=lambda u, a: 1.0 if u > 0.35 else 0.3, a_fn=lambda u, a: 1.0 - 0.8 * u, b=0.5 + 0.2 * sgn))
k.kur("kesik")

# --- topla: altı dil yerden yükselip içe kıvrılır
t = Su()
for q in range(6):
    th = q * math.tau / 6 + 0.3
    yol = [Vector((math.cos(th) * (1.5 - 1.1 * u), math.sin(th) * (1.5 - 1.1 * u), 1.1 * math.sin(u * math.pi * 0.7))) for u in [i / 11 for i in range(12)]]
    t.ekle(bant(yol, lambda i, u: (math.cos(th), math.sin(th), 0), lambda u: 0.22 * (1 - u) + 0.05, lambda u: 0.1, m=6,
                g_fn=lambda u, a: 1.0 if u > 0.6 else 0.1, a_fn=lambda u, a: 1.0 - 0.7 * u, b=q / 6, evre=q))
t.kur("topla")

# --- tac: yassı taç (alçak, geniş, kenarı tırtıklı)
def tac(u, v):
    a = v * math.tau
    rr = 0.3 + 1.2 * u
    tir = 1.0 + 0.5 * max(0.0, math.sin(a * 10 + 1.0)) ** 3 * u
    return Vector((rr * math.cos(a), rr * math.sin(a), 0.32 * math.sin(u * math.pi * 0.85) * tir)), u, (1.0 if u > 0.6 else 0.1), v, 1.0 - 0.75 * u
yuzey(6, 40, tac).kur("tac")

disa_aktar(ID, dokular={"islak": islak_dokusu(64, 5.7, 1.0)})
if "--onizle" in sys.argv:
    import bpy
    bpy.data.objects["kilic"].location = (0, 0, 1.0)
    bpy.data.objects["kesik"].location = (4, 0, 0.5)
    bpy.data.objects["topla"].location = (-4, 0, 0)
    bpy.data.objects["tac"].location = (8, 0, 0)
    onizle_su(ID, "W", acilar=[("yan", (2, -12, 1.5), (2, 0, 0.3), 16.0), ("capraz", (8, -9, 6), (2, 0, 0), 16.0)])
