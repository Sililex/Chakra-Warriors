# Kirigakure no Jutsu v2 (Suiton rehberi kart 017): yere çöken, görüş hattını katman katman örten yoğun sis.
# Oyun: savaş sisi kümeleri (küme yarıçapı 4.2 m × ölçek 1.05-1.35, görüş 7 m yukarıya dek). Her küme üç katlı:
#   alt : yere çöken alçak koyu banka (geniş, basık, birbirine değen loblar; kıyısı yere oturur)
#   orta: üstüne binen daha açık kat (aralıklı loblar)
#   ust : seyrek, en açık üst katlar
#   pus : başlangıçta yapandan yere yayılan alçak halka pus (birim yarıçap; oyunda alan yarıçapına büyür)
# Saydam bulanık katman YOK: opak, kesik kenarlı katlar; A kıyıda düşük → dağılırken kenarlar parçalı açılır.
import sys, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2")
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/suiton/v2")
from v2_kit import basla, disa_aktar
from s11_20_yardim import Su, yuzey, onizle_su
from mathutils import Vector, noise

ID = "kirigakure_no_jutsu"
basla(17)


def lob(cx, cy, z0, rx, ry, h, ev, kenar_r):
    """basık, loblu sis yastığı: altı düz (z0), üstü kabarık; A = merkezden uzaklık (kenar önce açılır)"""
    def f(u, v):
        a = v * math.tau
        # u: 0 alt merkez → 0.5 kıyı → 1 üst tepe
        if u < 0.5:
            s = u / 0.5
            rr = s
            zz = z0 + h * 0.08 * s
        else:
            s = (u - 0.5) / 0.5
            rr = math.cos(s * math.pi / 2) ** 0.8
            zz = z0 + h * (0.08 + 0.92 * math.sin(s * math.pi / 2) ** 1.4)
        kab = 1.0 + 0.16 * noise.noise(Vector((math.cos(a) * 1.8 + ev, math.sin(a) * 1.8, zz * 0.8))) + 0.11 * math.sin(a * 6 + ev) + 0.06 * math.sin(a * 11 + ev * 2)
        x = cx + math.cos(a) * rx * rr * kab
        y = cy + math.sin(a) * ry * rr * kab
        d = math.hypot(x, y) / kenar_r
        return Vector((x, y, zz)), u, 0.0, (ev % 1.0), max(0.05, 1.0 - 0.75 * d ** 1.5)
    return yuzey(6, 16, f)


R = 4.4
alt = Su()
for q in range(3):
    a = q * math.tau / 3 + random.uniform(-0.3, 0.3)
    d = random.uniform(1.4, 2.0)
    alt.ekle(lob(math.cos(a) * d, math.sin(a) * d, -0.15, random.uniform(3.0, 3.5), random.uniform(2.5, 3.0), random.uniform(1.0, 1.3), q * 1.7, R * 1.1))
alt.ekle(lob(0, 0, -0.15, 3.2, 3.0, 1.5, 9.1, R * 1.1))
alt.kur("alt")

orta = Su()
for q in range(3):
    a = q * math.tau / 3 + random.uniform(-0.4, 0.4) + 0.5
    d = random.uniform(1.0, 1.8)
    orta.ekle(lob(math.cos(a) * d, math.sin(a) * d, random.uniform(1.0, 1.3), random.uniform(2.2, 2.7), random.uniform(1.8, 2.2), random.uniform(0.8, 1.1), q * 2.3 + 0.4, R))
orta.kur("orta")

ust = Su()
for q in range(2):
    a = q * math.pi + random.uniform(-0.5, 0.5) + 1.1
    d = random.uniform(0.6, 1.4)
    ust.ekle(lob(math.cos(a) * d, math.sin(a) * d, random.uniform(1.9, 2.3), random.uniform(1.5, 1.9), random.uniform(1.2, 1.5), random.uniform(0.7, 0.9), q * 3.1 + 0.9, R * 0.8))
ust.kur("ust")

def pus(u, v):
    a = v * math.tau
    rr = 0.6 + 0.4 * u
    kab = 1.0 + 0.12 * noise.noise(Vector((math.cos(a) * 2.5, math.sin(a) * 2.5, 3.3)))
    return Vector((rr * math.cos(a) * kab, rr * math.sin(a) * kab, 0.55 * math.sin(u * math.pi) ** 0.7)), u, 0.0, v, 1.0 - 0.7 * u
yuzey(6, 40, pus).kur("pus")

disa_aktar(ID)
if "--onizle" in sys.argv:
    import bpy
    bpy.data.objects["pus"].location = (9, 0, 0)
    bpy.data.objects["pus"].scale = (3, 3, 1.5)
    onizle_su(ID, "K", acilar=[("yan", (3, -20, 2), (3, 0, 1.8), 20.0), ("capraz", (14, -14, 10), (3, 0, 0.5), 22.0)])
