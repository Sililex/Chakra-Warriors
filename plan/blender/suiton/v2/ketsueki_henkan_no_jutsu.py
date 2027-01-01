# Ketsueki Henkan no Jutsu v2 (Suiton rehberi kart 015): kızıldan berrak suya dönüşen ince aktarım hattı.
#   ip    : birim boy (+Y 0 = hedef, 1 = avuç) ince akış ipi; ortası 0.35 m kavisli, hafif dalgalı, iki ucu incelir. Oyunda boy = mesafe.
#           R = hedef→avuç (dönüşüm çizgisi R üzerinde ilerler), G = ince köpük çizgisi
#   nabiz : hedefin göğsünde tek koyu kırmızı nabız (yassı, kenarı tırtıklı halka)
#   damla : hat boyunca akan iri damla (+Y ön)
#   avuc  : avuçta toplanan, kendi üstüne dönen berrak su (iki kıvrımlı lob)
#   halka : şifa anında avuçta kapanan halka (açık uçlu yay; oyunda kapanır)
import sys, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2")
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/suiton/v2")
from v2_kit import basla, disa_aktar
from s11_20_yardim import Su, bant, yuzey, damla_govde, onizle_su
from mathutils import Vector, noise

ID = "ketsueki_henkan_no_jutsu"
basla(15)

yol = [Vector((0.08 * math.sin(u * math.pi * 3), u, 0.35 * math.sin(u * math.pi))) for u in [i / 29 for i in range(30)]]
bant(yol, lambda i, u: (0, 0, 1), lambda u: 0.05 * (0.55 + 0.45 * math.sin(max(0.05, u) * math.pi)), lambda u: 0.04 * (0.55 + 0.45 * math.sin(max(0.05, u) * math.pi)), m=6,
     g_fn=lambda u, a: 1.0 if math.cos(a) > 0.8 else 0.0, b=0.5, kab=0.08).kur("ip")

def nabiz(u, v):
    a = v * math.tau
    r = 0.12 + 0.3 * u
    tir = 1.0 + 0.25 * max(0.0, math.sin(a * 7 + 0.4)) ** 2 * u
    return Vector((r * math.cos(a) * tir, 0.06 * math.sin(u * math.pi), r * math.sin(a) * tir)), u, (1.0 if u > 0.75 else 0.0), v, 1.0 - 0.8 * u
yuzey(4, 28, nabiz).kur("nabiz")

d = damla_govde(0.22, 0.06, m=10, n=8)
d.kur("damla")

av = Su()
for q in range(2):
    yl = []
    for i in range(16):
        u = i / 15
        a = q * math.pi + u * math.tau * 0.9
        rr = 0.07 + 0.05 * math.sin(u * math.pi)
        yl.append(Vector((rr * math.cos(a), rr * math.sin(a), -0.06 + 0.12 * u)))
    av.ekle(bant(yl, lambda i, u: (0, 0, 1), lambda u: 0.06 * math.sin(max(0.1, u) * math.pi) ** 0.6 + 0.01, lambda u: 0.045 * math.sin(max(0.1, u) * math.pi) ** 0.6 + 0.01, m=6,
                 g_fn=lambda u, a: 1.0 if math.cos(a) > 0.75 else 0.0, b=q / 2, evre=q * 3))
av.kur("avuc")

def halka(u, v):
    # u: yay boyunca (300°), v: kesit
    a = u * math.radians(320)
    th = v * math.tau
    rr = 0.16 + 0.018 * math.cos(th)
    return Vector((rr * math.cos(a), rr * math.sin(a), 0.014 * math.sin(th))), u, (1.0 if math.cos(th) > 0.3 else 0.1), 0.5, 1.0
yuzey(24, 6, halka).kur("halka")

disa_aktar(ID)
if "--onizle" in sys.argv:
    import bpy
    o = bpy.data.objects
    o["ip"].scale = (1, 3, 1)
    o["nabiz"].location = (-0.8, 0, 0.3); o["damla"].location = (0.6, 1.5, 0.5)
    o["avuc"].location = (0.8, 3.0, 0.2); o["halka"].location = (0.8, 3.0, 0.2)
    onizle_su(ID, "R", acilar=[("yan", (5, 1.5, 0.4), (0, 1.5, 0.3), 4.5), ("capraz", (3, -1, 2.5), (0, 1.5, 0.2), 4.5)],
              renkler={"avuc": "J", "halka": "J"})
