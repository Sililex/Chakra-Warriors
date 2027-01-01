# Raijū Hashiri no Jutsu: Sō v2 (Raiton rehberi kart 048): iki yandan kapanan mavi tazı çifti. Palet D (canlı form).
# Tazı: uzun burun ve öne uzanan derin göğüs (rehber kural 3). Parçalar kendi pivotlarında; Godot dörtnalı her kare kurar:
# govde (pivot kök = yer, kalçadan göğse), bas (pivot boyun dibi: boyun + uzun burunlu kafa), cene (pivot menteşe),
# bacak_on (pivot omuz, düz), bacak_arka (pivot kalça, diz / topuk kırığı), kuyruk (pivot kuyruk kökü, geriye),
# damar (gövde yanındaki kısmi elektrik damarı), odak (hazırlıkta ortak odaktan ayrılan iki burun çizgisi), isir (ısırık parlaması).
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r41_50_yardim import *

ID = "raiju_hashiri_so"
basla(48)

# --- gövde: kalça (y -0.55) → göğüs (y 0.5); göğüs derin ve aşağı sarkık, bel ince
def gv(u):
    # u 0 kalça .. 1 göğüs önü
    if u < 0.12:
        k = (u / 0.12) ** 0.6
    elif u > 0.9:
        k = ((1 - u) / 0.1) ** 0.6
    else:
        k = 1.0
    bel = 1.0 - 0.32 * math.exp(-((u - 0.42) / 0.16) ** 2)
    gen = (0.13 + 0.05 * u) * bel
    der = (0.15 + 0.1 * u ** 1.5) * bel
    return (gen * k + 0.01, der * k + 0.01)
yol = egri((0, -0.58, 0.66), (0, -0.1, 0.63), (0, 0.3, 0.6), (0, 0.55, 0.62), n=16)
gov = boru(yol, gv, m=14, b=0.5, rfn=lambda u, q: 1.0 if math.cos(q) > 0.85 else (0.45 if math.cos(q) > 0.1 else 0.1))
# göğsü aşağı sarkıt (alt yarı öne-aşağı)
for i, v in enumerate(gov.V):
    u = gov.R[i]
    if v.z < 0.6 and u > 0.6:
        gov.V[i] = Vector((v.x, v.y + 0.04 * (u - 0.6), v.z - 0.08 * (u - 0.6) * (0.6 - v.z) * 6))
gov.kur("govde")

# --- baş: boyun dibinden (0,0,0) yukarı-ileri boyun, sonra uzun burunlu kafa; burun +Y
def bs(u):
    if u < 0.45:      # boyun
        w = 0.1 - 0.02 * u
    elif u < 0.62:    # kafatası
        w = 0.1 + 0.03 * math.sin((u - 0.45) / 0.17 * math.pi)
    else:             # uzun burun, sivrilir
        w = 0.1 * (1 - (u - 0.62) / 0.38) ** 0.9 + 0.025
    return (w * 0.95, w * 1.05)
by = egri((0, 0, 0), (0, 0.12, 0.17), (0, 0.24, 0.27), (0, 0.4, 0.3), (0, 0.62, 0.26), n=16)
bas = boru(by, bs, m=12, b=0.6, rfn=lambda u, q: 1.0 if math.cos(q) > 0.85 else 0.25)
# kulaklar: kafatası üstünde iki geriye yatık sivri kulak
for s in (-1, 1):
    ky = egri((s * 0.05, 0.3, 0.36), (s * 0.08, 0.22, 0.45), (s * 0.1, 0.12, 0.5), n=6)
    bas.ekle(boru(ky, lambda u: (0.035 * (1 - u) + 0.005, 0.02 * (1 - u) + 0.004), m=6, g=0.9, b=0.7))
bas.kur("bas")

# --- çene: menteşe (0,0,0) → ileri 0.3, ince
cy = egri((0, 0, 0), (0, 0.15, -0.01), (0, 0.3, 0.0), n=8)
cene = boru(cy, lambda u: (0.055 * (1 - u) + 0.015, 0.025 * (1 - u) + 0.01), m=8, g=0.2, b=0.4)
cene.kur("cene")

# --- bacaklar: pivot üstte (0,0,0), pati aşağıda z -0.6
def bacak(ad, pts, r0, r1):
    yy = egri(*pts, n=12)
    b = boru(yy, lambda u: ((r0 + (r1 - r0) * u), (r0 + (r1 - r0) * u) * 1.15), m=8, b=0.5, g=0.3)
    # pati: öne uzanan küçük yassı uç
    p = yy[-1]
    b.ekle(boru(egri(p + Vector((0, -0.03, 0.0)), p + Vector((0, 0.08, -0.02)), p + Vector((0, 0.13, -0.02)), n=5),
                lambda u: (0.04 * (1 - 0.5 * u), 0.025), m=8, b=0.5, g=0.2))
    b.kur(ad)
bacak("bacak_on", [(0, 0, 0), (0, 0.03, -0.25), (0, -0.01, -0.45), (0, 0.02, -0.6)], 0.065, 0.03)
bacak("bacak_arka", [(0, 0, 0), (0, 0.12, -0.2), (0, -0.05, -0.38), (0, -0.02, -0.6)], 0.08, 0.03)

# --- kuyruk: kökten geriye, uca doğru incelip hafif yukarı kıvrılır
kq = egri((0, 0, 0), (0, -0.25, 0.05), (0, -0.5, 0.14), (0, -0.7, 0.24), n=12)
kuy = boru(kq, lambda u: (0.045 * (1 - u) + 0.008, 0.05 * (1 - u) + 0.008), m=8, b=0.5, rfn=lambda u, q: 1.0 if math.cos(q) > 0.8 else 0.3)
kuy.kur("kuyruk")

# --- damar: gövde yanından kalçadan omza kısmi kırık elektrik
dm = Y()
for s in (-1, 1):
    pts = kirik((s * 0.15, -0.4, 0.7), (s * 0.19, 0.4, 0.66), 7, 0.04, tohum=s * 3.0)
    dm.ekle(kanal(pts, 0.035, 0.025, g=1.0, b=0.4))
    dm.ekle(dal_kur(pts, 2, 0.14, 0.015, g=0.3, yon=(s * 0.4, 0, -0.6), tohum=s * 7.0))
dm.kur("damar", sert=True)

# --- odak: ortak noktadan iki yana ayrılan iki burun çizgisi (V), ileri +Y
od = Y()
for s in (-1, 1):
    pts = kirik((0, 0, 0), (s * 0.35, 0.6, 0.0), 5, 0.04, tohum=s * 5.0)
    od.ekle(kanal(pts, 0.05, 0.01, g=1.0, b=0.5))
od.kur("odak", sert=True)

# --- isir: ısırık anı kısa yıldız (6 kırık ışın, XZ düzleminde değil: her yöne)
ir = Y()
for k in range(6):
    a = k / 6 * math.tau
    e = Vector((math.cos(a) * 0.45, 0.15 * math.sin(a * 2), math.sin(a) * 0.45))
    ir.ekle(kanal(kirik((0, 0, 0), e, 4, 0.07, tohum=k * 2.2), 0.09, 0.0, g=1.0 if k % 2 == 0 else 0.5, b=k / 6))
ir.kur("isir", sert=True)

disa_aktar(ID)

if "--onizle" in sys.argv:
    import bpy
    so = bpy.data.objects
    ren = {n: ("D", "canli") for n in ("govde", "bas", "cene", "bacak_on", "bacak_arka", "kuyruk")}
    ren.update({n: ("D", "kanal") for n in ("damar", "odak", "isir")})
    so["bas"].location = (0, 0.45, 0.8)
    so["cene"].location = (0, 0.45 + 0.42, 0.8 + 0.2); so["cene"].rotation_euler = (math.radians(-20), 0, 0)
    so["bacak_on"].location = (0.12, 0.38, 0.6); so["bacak_on"].rotation_euler = (math.radians(25), 0, 0)
    so["bacak_arka"].location = (0.12, -0.45, 0.62); so["bacak_arka"].rotation_euler = (math.radians(-30), 0, 0)
    for n, x in (("bacak_on", -0.12), ("bacak_arka", -0.12)):
        o2 = so[n].copy(); o2.data = so[n].data; bpy.context.scene.collection.objects.link(o2)
        o2.location = (x, so[n].location.y, so[n].location.z); o2.rotation_euler = (-so[n].rotation_euler.x * 0.6, 0, 0)
        ren[o2.name] = ("D", "canli")
    so["kuyruk"].location = (0, -0.58, 0.68)
    so["odak"].location = (2, 0, 0.8); so["isir"].location = (2, 1.2, 0.8)
    onizle(ID, ren, [("yan", (6, 0.2, 0.6), (0, 0.2, 0.6), 2.8), ("capraz", (3.5, 3.5, 2.2), (0, 0.1, 0.5), 2.8)])
