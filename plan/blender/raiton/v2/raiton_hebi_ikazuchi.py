# Raiton: Hebi Ikazuchi v2 (Raiton rehberi kart 041): yassı başlı takip yılanı. Palet D (canlı form).
# Parçalar (her biri kendi pivotunda; Godot dizer): bas (üst kafa, pivot = boyun), cene (alt çene, pivot = menteşe), goz (iki ince ışık gözü),
# alin (gözler arasında üçgen alın çizgisi), govde (tek omur parçası, beden dünyadaki izi bunlarla izler), damar (omur üstü kısmi elektrik damarı),
# kuyruk (sivri uç), kiv_ust / kiv_alt (ısırıkta kapanan iki sivri kıvılcım), iz_yer (alçak yanık çatlağı).
# Çalıştır: blender -b -t 3 --python raiton_hebi_ikazuchi.py -- --onizle
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r41_50_yardim import *

ID = "raiton_hebi_ikazuchi"
basla(41)

# --- üst kafa: yassı, arkası geniş üçgen alın, burun sivri; pivot boyun (y=0), burun +Y 0.95
def kafa_r(u):
    # u 0 boyun .. 1 burun; arkada keskin çene köşeleri (u≈0.28), öne doğru düz daralan üçgen, burun sivri
    if u < 0.28:
        w = 0.15 + 0.16 * (u / 0.28) ** 1.6
    else:
        w = 0.31 * (1.0 - (u - 0.28) / 0.72) ** 1.08 + 0.03
    h = w * (0.38 if u > 0.25 else 0.55) + 0.02
    return (w, h)

yol = egri((0, 0.0, 0.0), (0, 0.35, 0.02), (0, 0.7, 0.0), (0, 0.95, -0.03), n=13)
bas = boru(yol, kafa_r, m=14, b=0.6, rfn=lambda u, q: 1.0 if abs(math.sin(q)) < 0.35 and math.cos(q) > 0 else 0.3)
# alt yüz düzleşsin (çene buraya oturur): z < -h*0.3 olan köşeleri yukarı bastır
for i, v in enumerate(bas.V):
    if v.z < -0.03:
        bas.V[i] = Vector((v.x, v.y, -0.03 + (v.z + 0.03) * 0.35))
bas.kur("bas")

# --- alt çene: pivot menteşe (0,0,0), ileri +Y 0.85; ince, sivri
def cene_r(u):
    w = 0.2 * (1.0 - u ** 1.5) + 0.03
    return (w, w * 0.28)
cy = egri((0, 0.0, 0.0), (0, 0.4, -0.02), (0, 0.85, 0.0), n=10)
cene = boru(cy, cene_r, m=10, b=0.4, g=0.2)
cene.kur("cene")

# --- gözler: kafanın üstünde iki ince, öne çekik ışık yarığı
gz = Y()
for s in (-1, 1):
    p = [Vector((s * 0.12, 0.36, 0.13)), Vector((s * 0.16, 0.48, 0.125)), Vector((s * 0.14, 0.6, 0.105))]
    gz.ekle(kanal(egri(*p, n=6), 0.075, 0.03, g=1.0, b=0.2))
gz.kur("goz", sert=True)

# --- alın: iki göz arasında üçgen (iki göz iç ucu + arkada tepe noktası), açık çekirdekli ince çizgi
al = Y()
A_ = Vector((-0.09, 0.6, 0.115)); B_ = Vector((0.09, 0.6, 0.115)); C_ = Vector((0.0, 0.24, 0.14))
for a, b in ((A_, B_), (B_, C_), (C_, A_)):
    pts = [a.lerp(b, k / 4) + Vector((0, 0, 0.01 * math.sin(k * 1.3))) for k in range(5)]
    al.ekle(kanal(pts, 0.045, 0.045, g=0.8, b=0.5))
al.kur("alin", sert=True)

# --- omur parçası: 0.62 m boy, yanları basık, sırtta açık omurga çizgisi (G); pivot ortada, ileri +Y
def omur_r(u):
    k = min(1.0, math.sin(math.pi * u) * 2.0) ** 0.7
    return (0.16 * k + 0.01, 0.125 * k + 0.01)
oy = [Vector((0, -0.34 + 0.68 * k / 9, 0)) for k in range(10)]
om = boru(oy, omur_r, m=10, b=0.5, rfn=lambda u, q: 1.0 if math.cos(q) > 0.82 else (0.45 if math.cos(q) > 0.2 else 0.1))
om.kur("govde")

# --- damar: omurun yanından geçen kısa kırık elektrik (kısmi), iki varyant gibi davranır (Godot aynalar)
dm = Y()
pts = kirik((0.12, -0.3, 0.06), (0.1, 0.3, 0.09), 6, 0.05, tohum=2.0)
dm.ekle(kanal(pts, 0.04, 0.03, g=1.0, b=0.4))
dm.ekle(dal_kur(pts, 2, 0.16, 0.02, g=0.3, yon=(0.6, 0, 0.3), tohum=5.0))
dm.kur("damar", sert=True)

# --- kuyruk: uca doğru sivrilen, hafif kıvrık; pivot kök, ileri +Y kök yönü (uç -Y)
def ky_r(u):
    k = (1.0 - u) ** 1.2
    return (0.13 * k + 0.008, 0.1 * k + 0.008)
kyy = egri((0, 0.1, 0), (0, -0.4, 0.02), (0.05, -0.9, 0.0), (0.12, -1.3, -0.02), n=12)
ky = boru(kyy, ky_r, m=10, b=0.5, rfn=lambda u, q: 1.0 if math.cos(q) > 0.82 else 0.2)
ky.kur("kuyruk")

# --- ısırık kıvılcımları: iki sivri, kırık uçlu diş (üst aşağı, alt yukarı kapanır); pivot kök, uç -Z / +Z
for ad, s in (("kiv_ust", -1), ("kiv_alt", 1)):
    kv = Y()
    pts = kirik((0, 0, 0), (0, 0.12, s * 0.42), 5, 0.04, tohum=9.0 + s)
    kv.ekle(kanal(pts, 0.11, 0.0, g=1.0, b=0.8))
    kv.ekle(dal_kur(pts, 2, 0.14, 0.03, g=0.35, yon=(0, 0.5, 0), tohum=11.0 + s))
    kv.kur(ad, sert=True)

# --- yer izi: alçak, kesik dallı yanık çatlağı (yere yatık şerit; tek şerit, yukarı bakar)
yz = Y()
for k in range(5):
    a = k / 5 * math.tau + random.random() * 0.6
    pts = kirik((0, 0, 0.02), (math.cos(a) * 1.4, math.sin(a) * 1.4, 0.02), 5, 0.22, tohum=k * 2.1, uc_sabit=False)
    for p in pts:
        p.z = 0.02
    yz.ekle(kanal(pts, 0.16, 0.02, g=0.6, b=k / 5, capraz=False, egim=90.0, a0=1.0, a1=0.3))
yz.kur("iz_yer", sert=True)

disa_aktar(ID)

if "--onizle" in sys.argv:
    ren = {"bas": ("D", "canli"), "cene": ("D", "canli"), "goz": ("D", "kanal"), "alin": ("D", "kanal"), "govde": ("D", "canli"),
           "damar": ("D", "kanal"), "kuyruk": ("D", "canli"), "kiv_ust": ("D", "kanal"), "kiv_alt": ("D", "kanal"), "iz_yer": ("D", "kanal")}
    # yılanı bir S yolu boyunca diz (önizleme): kafa + 7 omur + kuyruk
    import bpy
    so = bpy.data.objects
    so["cene"].location = (0, 0.05, -0.04); so["cene"].rotation_euler = (math.radians(-28), 0, 0)
    for n in ("goz", "alin"):
        so[n].location = (0, 0, 0)
    so["kiv_ust"].location = (2.5, 1.2, 0.3); so["kiv_alt"].location = (2.5, 1.2, -0.3)
    so["iz_yer"].location = (2.5, 1.0, -0.6)
    om = so["govde"]; dmr = so["damar"]
    for k in range(8):
        y = -0.3 - k * 0.3
        x = 0.35 * math.sin(k * 0.8)
        if k == 0:
            om.location = (x, y, 0)
            om.rotation_euler = (0, 0, -0.35 * math.cos(k * 0.8))
            dmr.location = (x, y, 0)
            continue
        o2 = om.copy(); o2.data = om.data; bpy.context.scene.collection.objects.link(o2)
        o2.location = (x, y, 0); o2.rotation_euler = (0, 0, -0.35 * math.cos(k * 0.8)); o2.scale = (1 - k * 0.06,) * 3
        if k % 2 == 0:
            d2 = dmr.copy(); d2.data = dmr.data; bpy.context.scene.collection.objects.link(d2)
            d2.location = o2.location; d2.rotation_euler = o2.rotation_euler; d2.scale = (-1 if k % 4 else 1, 1, 1)
            ren[d2.name] = ("D", "kanal")
        ren[o2.name] = ("D", "canli")
    so["kuyruk"].location = (0.35 * math.sin(8 * 0.8), -0.3 - 8 * 0.3, 0)
    so["kuyruk"].scale = (0.55,) * 3
    onizle(ID, ren, [("ust", (0, -1.0, 10), (0, -1.0, 0), 4.5), ("yan", (8, -1.2, 0.3), (0, -1.2, 0.0), 6.0),
                     ("bas", (1.6, 2.2, 1.0), (0, 0.4, 0), 1.6), ("bas_ust", (0, 0.4, 5), (0, 0.4, 0), 1.4)])
