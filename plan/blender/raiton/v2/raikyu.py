# Raikyū v2 (Raiton rehberi kart 049): içi ağ biçiminde yıldırım küresi. Palet E.
# Parçalar: ic (iç içe çapraz kesen kırık yaylar, r 0.2), kabuk (dış kabukta kopuk yay parçaları: aralarda koyu boşluk, r 0.32),
# halka (hazırlıkta avuç etrafında kapanan üç eğri çizgi: her biri 120°, R ile yürür), iz (kısa art iz, +Y kök),
# dal (temasta örgünün çözülüp dışa savrulan ince dalları), yarik (yerde çatallı yanık yarık; yukarı bakan tek şerit).
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r41_50_yardim import *

ID = "raikyu"
basla(49)


def yay(r, n_eks, aci0, aci1, adim, sapma, tohum):
    """n_eks normalli büyük daire üstünde aci0..aci1 arası kırık yay"""
    n = Vector(n_eks).normalized()
    ref = Vector((0, 0, 1)) if abs(n.z) < 0.9 else Vector((1, 0, 0))
    e1 = n.cross(ref).normalized(); e2 = n.cross(e1)
    pts = []
    for i in range(adim + 1):
        q = math.radians(aci0 + (aci1 - aci0) * i / adim)
        p = (e1 * math.cos(q) + e2 * math.sin(q)) * r
        p += Vector(((random.random() - .5), (random.random() - .5), (random.random() - .5))) * sapma
        pts.append(p)
    return pts


ic = Y()
for k, ne in enumerate([(1, 0, 0), (0, 1, 0), (0, 0, 1), (1, 1, 0.3), (-0.4, 1, 1)]):
    ic.ekle(kanal(yay(0.2, ne, 0, 360, 16, 0.03, k), 0.035, 0.035, g=1.0 if k < 3 else 0.6, b=k / 5))
ic.kur("ic", sert=True)

kb = Y()
for k in range(9):
    ne = (random.random() - .5, random.random() - .5, random.random() - .5)
    a0 = random.random() * 360
    kb.ekle(kanal(yay(0.32, ne, a0, a0 + 70 + random.random() * 60, 7, 0.04, k + 10), 0.05, 0.02, g=0.8, b=k / 9, a0=1.0, a1=0.6))
kb.kur("kabuk", sert=True)

hl = Y()
for k in range(3):
    pts = yay(0.28, (0, 0, 1), k * 120, k * 120 + 118, 10, 0.02, k + 30)
    hl.ekle(kanal(pts, 0.04, 0.02, g=1.0, b=k / 3))
hl.kur("halka", sert=True)

iz = kanal(kirik((0, 0, 0), (0, -0.7, 0), 6, 0.05, tohum=3), 0.09, 0.01, g=0.6, b=0.2, a0=1.0, a1=0.3)
iz.kur("iz", sert=True)

dl = Y()
for k in range(12):
    z = random.uniform(-0.7, 0.9); q = random.random() * math.tau
    e = Vector((math.cos(q) * math.sqrt(1 - z * z), math.sin(q) * math.sqrt(1 - z * z), z)) * random.uniform(0.9, 1.4)
    pts = kirik(e * 0.18, e, 5, 0.12, tohum=k * 1.3, uc_sabit=False)
    dl.ekle(kanal(pts, 0.05, 0.0, g=1.0 if k % 4 == 0 else 0.35, b=k / 12))
dl.kur("dal", sert=True)

yr = Y()
for k in range(4):
    a = k / 4 * math.tau + random.random() * 0.8
    e = Vector((math.cos(a) * 1.9, math.sin(a) * 1.9, 0.0))
    pts = kirik((0, 0, 0.02), e, 6, 0.3, tohum=k * 3, uc_sabit=False)
    for p in pts:
        p.z = 0.02
    yr.ekle(kanal(pts, 0.2, 0.02, g=0.8, b=k / 4, capraz=False, egim=90.0))
    br = dal_kur(pts, 2, 0.6, 0.07, g=0.3, tohum=k * 7, aralik=(0.3, 0.8))
    for i, p in enumerate(br.V):
        br.V[i] = Vector((p.x, p.y, 0.02))
    yr.ekle(br)
yr.kur("yarik", sert=True)

disa_aktar(ID)

if "--onizle" in sys.argv:
    import bpy
    so = bpy.data.objects
    ren = {n: ("E", "kanal") for n in ("ic", "kabuk", "halka", "iz", "dal", "yarik")}
    so["halka"].location = (-1.2, 0, 0); so["dal"].location = (1.6, 0, 0); so["yarik"].location = (4.5, 0, 0)
    so["iz"].location = (0, -0.3, 0)
    onizle(ID, ren, [("on", (1.5, -8, 1), (1.5, 0, 0), 8.0), ("yakin", (0.6, -2.5, 0.8), (0, 0, 0), 1.4)])
