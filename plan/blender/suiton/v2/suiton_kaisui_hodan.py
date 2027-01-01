# Suiton: Kaisui Hōdan v2 (Suiton rehberi kart 007): rakibin 9 m üstünde dört yandan akan sularla toplanan ağır kütle, iner ve yayvan çöker.
# kutle: altı sarkık, sarmal köpük bantlı basık damla (yarıçap ~2.4; A: alttan çözülür). topla: yerden kütleye kıvrılarak tırmanan dört su kolu
#   (kök yerde 3.2 m uzakta, uç merkezde 9 m yukarıda; R = kol boyu → oyunda kol ucu büyür). cok: yere yayılan kalın halka dalga + dışa devrilen
#   dilli taç (yarıçap 1; oyunda 4.2 ile ölçeklenir). islak: geniş leke dokusu.
import sys, os, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v2_kit import basla, disa_aktar
from s001_yardim import *
import bpy
from mathutils import Vector, noise

basla(77)
random.seed(7)

# kutle
NA, NB = 40, 22
hk = []
for i in range(NB + 1):
    v = i / NB                     # 0 alt uç → 1 üst
    th = math.pi * (1 - v)
    ring = []
    for j in range(NA):
        a = j / NA * math.tau
        r = 2.4 * math.sin(th)
        z = -2.0 * math.cos(th)
        if z < 0:
            z *= 1.25              # alt sarkık
            r *= 1.0 + 0.12 * math.sin(th) * math.cos(3 * a + v * 4)
        n = noise.noise(Vector((math.cos(a) * 1.3, math.sin(a) * 1.3, v * 3)))
        r *= 1 + 0.06 * n
        ring.append(Vector((math.cos(a) * r, math.sin(a) * r, z * 0.85)))
    hk.append(ring)


def kk(i, j, p):
    v = i / NB
    a = j / NA * math.tau
    bant = math.sin(a * 2 + v * 9.0)
    g = 0.8 if bant > 0.82 else (0.7 if v > 0.9 else 0.0)
    return (v, g, (j % 7) / 7, 0.05 + 0.9 * v)


ku = halkali([list(reversed(r)) for r in hk], kk)
ku.kur("kutle")

# topla: dört kol (oyunda her biri ayrı açıyla değil, tek parça; kök r=3.2, z=-9 → uç merkez)
tp = Y2()
for k in range(4):
    a = k / 4 * math.tau + 0.5
    pts = []
    for i in range(30):
        u = i / 29
        r = 3.2 * (1 - u) ** 1.2 + 0.2
        aa = a + 1.4 * u
        pts.append(Vector((math.cos(aa) * r, math.sin(aa) * r, -9.0 + 9.0 * (1 - (1 - u) ** 1.7))))
    tp.ekle(serit_tup(pts, lambda u: (0.3 + 0.35 * u, 0.3 + 0.35 * u), m=8,
                      kanal=lambda u, j, p: (u, 0.8 if j in (0, 1) else 0.1, u, 0.05 + 0.95 * u)))
tp.kur("topla")

# cok: yer halkası dalgası + dışa devrilen taç dilleri (yarıçap 1)
ck = Y2()
ring = []
for i in range(48):
    a = i / 48 * math.tau
    ring.append([Vector((math.cos(a) * (0.75 + 0.18 * math.cos(b)), math.sin(a) * (0.75 + 0.18 * math.cos(b)), 0.12 + 0.12 * math.sin(b))) for b in [j / 8 * math.tau for j in range(8)]])
ring.append(ring[0])
ck.ekle(halkali(ring, lambda i, j, p: (0.2, 0.8 if j in (1, 2, 3) else 0.1, 0.5, 0.9), kapa_on=False, kapa_arka=False))
for k in range(14):
    a = k / 14 * math.tau + random.uniform(-0.15, 0.15)
    d = Vector((math.cos(a), math.sin(a), 0)); yan = Vector((-math.sin(a), math.cos(a), 0))
    boy = random.uniform(0.5, 1.0)
    ck.ekle(yaprak(d * 0.7 + yan * 0.12, d * 0.7 - yan * 0.12, d * (1.0 + 0.4 * boy) + Vector((0, 0, 0.9 * boy)), kal=0.05, n=5, m=6,
                   kivir=d * 0.25 - Vector((0, 0, 0.1)), kanal=lambda u, v, p: (u, 0.85 if u > 0.6 else 0.15, 0.5, 1.0 - 0.8 * u)))
ck.kur("cok")

S = 128
px = [0.0] * (S * S * 4)
for yy in range(S):
    for xx in range(S):
        x = xx / S * 2 - 1; z = yy / S * 2 - 1
        r = math.hypot(x, z); a = math.atan2(z, x)
        sinir = 0.74 + 0.14 * noise.noise(Vector((math.cos(a) * 2.1, math.sin(a) * 2.1, 4.4)))
        i = (yy * S + xx) * 4
        if r < sinir:
            px[i:i + 4] = [0.05, 0.075, 0.1, 0.6 if r / sinir < 0.65 else 0.42]
disa_aktar("suiton_kaisui_hodan", {"islak": (S, px)})

if "--onizle" in sys.argv:
    sc = bpy.context.scene
    ob = {o.name: o for o in sc.objects}
    ob["kutle"].location = (0, 0, 9.0)
    ob["topla"].location = (0, 0, 9.0)
    ob["cok"].location = (7, 0, 0); ob["cok"].scale = (4.2, 4.2, 4.2)

    def poz(t):
        for o in sc.objects:
            if o.type == 'MESH' and o.data.materials:
                sonum_ayarla(o, 0.0)

    acilar = [("on", (0.5, 22.0, 6.0), (2.5, 0, 4.5), 40, None), ("yan", (22.0, -4.0, 6.0), (2.5, 0, 4.5), 40, None),
              ("omuz", (0.6, -18.0, 3.0), (2.5, 0, 5.0), 40, None), ("tepe", (2.5, 0, 30), (2.5, 0, 0), None, 22.0)]
    onizle_tam("suiton_kaisui_hodan", {"kutle": "W", "topla": "W", "cok": "W"}, acilar, poz=poz,
               seridler=[("dur", 0.0, ((18.0, -10.0, 6.0), (2.5, 0, 4.5), 40, None))], olcek=(-4.0, 0, 0))
