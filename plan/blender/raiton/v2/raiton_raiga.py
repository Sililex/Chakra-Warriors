# Raiton: Raiga v2 (Raiton rehberi kart 050): tek koyu bulut altından kalın şimşek. Palet G (gök ve alan).
# Parçalar: lob (tek mat bulut lobu: altı düz, üstü kabarık; oyunda 7 lob hedefin üstünde içe toplanır), catlak (ilk ince çatlak:
# buluttan yere 12 m kırık yol + yan dallar), ana (aynı kırıkları izleyen kalın merkez), yildiz (yerde kısa beyaz yıldız),
# toz (alçak toz halkası: topaklı, yerde genişler), el (kılıçtan / elden göğe kısa çağrı çizgisi).
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r41_50_yardim import *

ID = "raiton_raiga"
basla(50)

# --- lob: basık kabarık kütle (r 0.9, yükseklik 0.55), altı düz
def lb(u):
    k = math.sin(math.pi * u) ** 0.7
    return (0.9 * k + 0.01, 0.9 * k + 0.01)
lob = boru([Vector((0, -0.9 + 1.8 * i / 11, 0)) for i in range(12)], lb, m=14, b=0.5, g=0.3)
for i, v in enumerate(lob.V):
    z = v.z * (0.62 if v.z > 0 else 0.22)
    lob.V[i] = Vector((v.x, v.y, z)) + Vector((0, 0, 0.12 * math.sin(v.x * 4 + v.y * 3) * max(0, v.z)))
lob.kur("lob")

# --- ortak kırık yol (çatlak ve ana aynı kırıkları izler): 12 m yukarıdan yere
random.seed(77)
yol = kirik((0, 0, 12), (0, 0, 0), 14, 1.1, tohum=4.0)
ct = kanal(yol, 0.09, 0.07, g=0.6, b=0.2)
ct.ekle(dal_kur(yol, 5, 2.2, 0.06, g=0.25, sapma=0.3, yon=(0, 0, -0.6), tohum=9.0, aralik=(0.1, 0.7)))
ct.kur("catlak", sert=True)
an = kanal(yol, 0.55, 0.42, g=1.0, b=0.5)
an.kur("ana", sert=True)

# --- yıldız: yerde (yukarı bakan) 6 kısa sivri ışın
yz = Y()
for k in range(6):
    a = k / 6 * math.tau + 0.2
    L = 1.6 if k % 2 == 0 else 0.9
    pts = [Vector((0, 0, 0.03)), Vector((math.cos(a) * L * 0.5, math.sin(a) * L * 0.5, 0.03)), Vector((math.cos(a) * L, math.sin(a) * L, 0.03))]
    yz.ekle(kanal(pts, 0.4, 0.0, g=1.0, b=k / 6, capraz=False, egim=90.0))
yz.kur("yildiz", sert=True)

# --- toz: alçak topaklı halka (r 1, yükseklik 0.3)
tz = Y()
for k in range(10):
    a = k / 10 * math.tau
    c = Vector((math.cos(a), math.sin(a), 0.1))
    tz.ekle(boru(egri(c + Vector((-math.sin(a) * 0.25, math.cos(a) * 0.25, 0)), c, c + Vector((math.sin(a) * 0.25, -math.cos(a) * 0.25, 0)), n=6),
                 lambda u: (0.2 * math.sin(math.pi * u) ** 0.6 + 0.02, 0.15 * math.sin(math.pi * u) ** 0.6 + 0.02), m=8, g=0.4, b=k / 10))
tz.kur("toz")

# --- el: elden göğe kısa çağrı çizgisi (1.6 m yukarı)
el = Y()
pts = kirik((0, 0, 0), (0.1, 0.05, 1.6), 6, 0.12, tohum=12.0)
el.ekle(kanal(pts, 0.07, 0.02, g=1.0, b=0.5))
el.ekle(dal_kur(pts, 2, 0.35, 0.02, g=0.3, tohum=13.0))
el.kur("el", sert=True)

disa_aktar(ID)

if "--onizle" in sys.argv:
    import bpy
    so = bpy.data.objects
    ren = {"lob": ("BULUT", "govde"), "catlak": ("G", "kanal"), "ana": ("G", "kanal"), "yildiz": ("G", "kanal"), "toz": ("TOPRAK", "govde"), "el": ("G", "kanal")}
    so["lob"].location = (0, 0, 12.3)
    for k in range(6):
        a = k / 6 * math.tau
        o2 = so["lob"].copy(); o2.data = so["lob"].data; bpy.context.scene.collection.objects.link(o2)
        o2.location = (math.cos(a) * 1.3, math.sin(a) * 1.3, 12.2 + 0.2 * math.sin(k)); o2.scale = (0.8,) * 3
        ren[o2.name] = ("BULUT", "govde")
    so["catlak"].location = (3, 0, 0)
    so["el"].location = (-3, 0, 0)
    onizle(ID, ren, [("yan", (0, -30, 6.5), (0, 0, 6.5), 16.0), ("yer", (6, -6, 3), (0, 0, 0.5), 6.0)])
