# Suiton: Teppunokyū v2 (Suiton rehberi kart 012): hedefler arasında keskin dönen tek akıntı.
#   bas   : burgulu baş (+Y ileri): öne doğru birbirine sarılıp mercek gibi dolgun bir alına kapanan üç iplik
#   seg   : iz parçası: iki iplik birbirine sarılı kısa akıntı kolu (oyunda gerçek yol boyunca dizilir; arka kıvrım eski yönü korur)
#   tac   : her gerçek geçişte küçük köpük halkası (+Y yönüne açılır)
#   sar   : hedefin çevresinde bir kez dönen sargı (dikey sarmal)
#   patla : son hedefte tam çözülme: dışa kıvrılan dudaklar + ortada çöken kütle
import sys, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2")
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/suiton/v2")
from v2_kit import basla, disa_aktar
from s11_20_yardim import Su, bant, yuzey, donustur, onizle_su
from mathutils import Vector, noise

ID = "suiton_teppunokyu"
basla(12)

# --- bas: üç iplik (arka 0 → ön 1) dönerek alına toplanır; alın dolgun mercek
b = Su()
for q in range(3):
    yol = []
    for i in range(20):
        u = i / 19
        r = 0.55 * (1 - u) ** 0.7 + 0.08
        a = q * math.tau / 3 + 2.2 * u * math.tau * 0.5
        yol.append(Vector((r * math.cos(a), -1.9 + 2.1 * u, r * math.sin(a))))
    b.ekle(bant(yol, lambda i, u: (0, 1, 0), lambda u: 0.36 * (0.5 + 0.5 * u), lambda u: 0.2 + 0.08 * u, m=6,
                g_fn=lambda u, a: 1.0 if math.cos(a) > 0.7 or u > 0.85 else 0.1,
                a_fn=lambda u, a: 0.3 + 0.7 * u, b=q / 3, evre=q * 3))
def mercek(u, v):
    a = v * math.tau
    # u: 0 arka kenar → 1 ön tepe; önü basık dolgun alın
    r = 0.62 * math.cos(u * math.pi / 2) ** 0.6
    yy = 0.0 + 0.45 * math.sin(u * math.pi / 2) ** 1.3
    tir = 1.0 + 0.06 * math.sin(a * 5 + u * 4)
    return Vector((r * math.cos(a) * tir, yy, r * math.sin(a) * tir)), 1.0, (1.0 if u > 0.8 else 0.25), 0.5, 1.0
b.ekle(yuzey(6, 24, mercek))
b.kur("bas")

# --- seg: iz parçası (+Y ileri, uzunluk 1.2, kök -0.6..+0.6); uçlara doğru çözülme önce
sg = Su()
for q in range(2):
    yol = []
    for i in range(14):
        u = i / 13
        a = q * math.pi + u * math.pi * 1.1
        yol.append(Vector((0.36 * math.cos(a), -0.65 + 1.3 * u, 0.32 * math.sin(a))))
    sg.ekle(bant(yol, lambda i, u: (0, 1, 0), lambda u: 0.3, lambda u: 0.17, m=6, kapa=False,
                 g_fn=lambda u, a: 1.0 if math.cos(a) > 0.72 else 0.05,
                 a_fn=lambda u, a: 1.0 - 0.6 * abs(u - 0.5), b=q / 2 + 0.25, evre=q * 7))
sg.kur("seg")

# --- tac: köpük halkası (+Y'ye açılan, kenarı tırtıklı)
def tac(u, v):
    a = v * math.tau
    rr = 0.35 + 0.5 * u
    dis = 1.0 + 0.3 * max(0.0, math.sin(a * 8 + 0.3)) ** 2 * u
    return Vector((rr * math.cos(a) * dis, 0.55 * u * u * dis, rr * math.sin(a) * dis)), u, (1.0 if u > 0.55 else 0.2), v, 1.0 - 0.8 * u
yuzey(4, 32, tac).kur("tac")

# --- sar: hedef çevresinde dönen sarmal (Z yukarı, yarıçap 0.65, 0..2.1 m)
yol = []
for i in range(30):
    u = i / 29
    a = u * math.tau * 1.35
    yol.append(Vector((0.65 * math.cos(a), 0.65 * math.sin(a), 0.1 + 2.0 * u)))
bant(yol, lambda i, u: (0, 0, 1), lambda u: 0.28 * math.sin(max(0.06, u) * math.pi) ** 0.5 + 0.04, lambda u: 0.11, m=6,
     g_fn=lambda u, a: 1.0 if math.cos(a) > 0.65 else 0.1, a_fn=lambda u, a: 1.0 - 0.7 * u, b=0.4).kur("sar")

# --- patla: dışa kıvrılan 7 dudak (ortası çöken kütle)
p = Su()
for q in range(7):
    th = q * math.tau / 7 + random.uniform(-0.2, 0.2)
    boy = random.uniform(1.0, 1.5)
    yol = [Vector((math.cos(th) * (0.2 + boy * u), math.sin(th) * (0.2 + boy * u), 0.9 * math.sin(u * 2.4) * (1 - 0.3 * u))) for u in [i / 11 for i in range(12)]]
    p.ekle(bant(yol, lambda i, u: (0, 0, 1), lambda u: 0.3 * (1 - u) + 0.05, lambda u: 0.13 * (1 - u) + 0.03, m=6,
                g_fn=lambda u, a: 1.0 if u > 0.5 else 0.2, a_fn=lambda u, a: 1.0 - 0.85 * u, b=q / 7, evre=q))
def kutle(u, v):
    a = v * math.tau
    r = 0.55 * math.sin(max(0.02, u) * math.pi / 2 + math.pi / 2) if False else 0.6 * (1 - u * u)
    return Vector((r * math.cos(a), r * math.sin(a), 0.5 * math.sin(u * math.pi / 2))), u, 0.2, 0.5, 0.6 + 0.4 * (1 - u)
p.ekle(yuzey(5, 20, kutle))
p.kur("patla")

disa_aktar(ID)
if "--onizle" in sys.argv:
    import bpy
    bpy.data.objects["seg"].location = (0, -1.8, 0)
    bpy.data.objects["tac"].location = (3, 0, 0)
    bpy.data.objects["sar"].location = (-3, 0, -1)
    bpy.data.objects["patla"].location = (6, 0, -0.5)
    onizle_su(ID, "W", acilar=[("yan", (1.5, -0.5, 12), (1.5, -0.5, 0), 12.0), ("capraz", (8, -8, 5), (1.5, 0, 0), 12.0)])
