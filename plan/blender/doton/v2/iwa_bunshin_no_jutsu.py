# Iwa Bunshin no Jutsu v2 (Doton rehberi kart 027, palet D): taş eklemli sağlam kaya klonu.
# Klonun GERÇEK iskeletine bağlanan iri kaya levhaları (sert, birkaç geniş pah; eklemlerde boşluk kalır):
#   Godot ekseni: levha kemik boyunca +Y (0 → 1 birim boy), önü +Z (Blender -Y) tarafında yay; kemik boyuna ve kişinin boyuna ölçeklenir.
#   tas_kaval (baldır), tas_uyluk (uyluk), tas_pazu (üst kol), tas_kol (ön kol), tas_govde (göğüs / sırt), tas_kalca (kalça kuşağı),
#   tas_omuz (omuz kapağı). Kesit: dış yüz açık (R 1), iç / kenar koyu (R 0.1); üst kırık kenar G sırt.
#   tas_parca0..2 : dağılırken dökülen iri gövde parçaları.
import sys, os
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v2_kit import *
from d25_32_yardim import *

ID = "iwa_bunshin_no_jutsu"
basla(27)


def levha(ad, boy, r, yay, n, kal=0.028, y0=0.06, y1=0.94, tohum=0.0, egim=0.0):
    """Kemik ekseni (Blender Z = Godot Y) çevresinde n geniş yüzlü yay levha; yay derece, önü Blender -Y.
    Her yüz kendi köşeleriyle (keskin pah). Üst / alt kenar kırık (yüz başına farklı yükseklik)."""
    V, F, R, G, B, UV, A = [], [], [], [], [], [], []

    def yuz(pts, r_, g_):
        i0 = len(V)
        for p in pts:
            V.append(Vector(p)); R.append(r_); G.append(g_); B.append(0.5); UV.append((p[0], p[2])); A.append(1.0 - 0.6 * p[2])
        F.append(tuple(range(i0, i0 + len(pts))))

    a0 = math.radians(-90 - yay / 2)
    kose = []
    for i in range(n + 1):
        a = a0 + math.radians(yay) * i / n
        alt = y0 + 0.05 * noise.noise(Vector((i * 1.3, tohum, 0.5)))
        ust = y1 - 0.06 * abs(noise.noise(Vector((i * 1.7, tohum, 3.1))))
        rr = r * (1.0 + 0.06 * noise.noise(Vector((i * 0.9, tohum, 7.7))))
        kose.append((a, alt * boy, ust * boy, rr))
    for i in range(n):
        a, al, us, rr = kose[i]
        b, bl, bu, rb = kose[i + 1]
        # dış yüz: tek geniş düzlem (iki köşe arası düz), üstte hafif içe pah
        o = [(math.cos(a) * rr, math.sin(a) * rr, al), (math.cos(b) * rb, math.sin(b) * rb, bl),
             (math.cos(b) * rb, math.sin(b) * rb, bu - 0.03 * boy), (math.cos(a) * rr, math.sin(a) * rr, us - 0.03 * boy)]
        yuz(o, 1.0, 0.4)
        ri, rbi = rr - kal * 0.45, rb - kal * 0.45
        pah = [(math.cos(a) * rr, math.sin(a) * rr, us - 0.03 * boy), (math.cos(b) * rb, math.sin(b) * rb, bu - 0.03 * boy),
               (math.cos(b) * rbi, math.sin(b) * rbi, bu), (math.cos(a) * ri, math.sin(a) * ri, us)]
        yuz(pah, 1.0, 0.78)
        ic_a, ic_b = rr - kal, rb - kal
        ust_k = [(math.cos(a) * ri, math.sin(a) * ri, us), (math.cos(b) * rbi, math.sin(b) * rbi, bu),
                 (math.cos(b) * ic_b, math.sin(b) * ic_b, bu), (math.cos(a) * ic_a, math.sin(a) * ic_a, us)]
        yuz(ust_k, 0.5, 0.7)
        alt_k = [(math.cos(b) * rb, math.sin(b) * rb, bl), (math.cos(a) * rr, math.sin(a) * rr, al),
                 (math.cos(a) * ic_a, math.sin(a) * ic_a, al), (math.cos(b) * ic_b, math.sin(b) * ic_b, bl)]
        yuz(alt_k, 0.1, 0.25)
        ic = [(math.cos(b) * ic_b, math.sin(b) * ic_b, bl), (math.cos(a) * ic_a, math.sin(a) * ic_a, al),
              (math.cos(a) * ic_a, math.sin(a) * ic_a, us), (math.cos(b) * ic_b, math.sin(b) * ic_b, bu)]
        yuz(ic, 0.05, 0.2)
    for uc, s in ((kose[0], -1), (kose[-1], 1)):
        a, al, us, rr = uc
        pts = [(math.cos(a) * rr, math.sin(a) * rr, al), (math.cos(a) * rr, math.sin(a) * rr, us - 0.03 * boy),
               (math.cos(a) * (rr - kal * 0.45), math.sin(a) * (rr - kal * 0.45), us), (math.cos(a) * (rr - kal), math.sin(a) * (rr - kal), us),
               (math.cos(a) * (rr - kal), math.sin(a) * (rr - kal), al)]
        if s > 0:
            pts = list(reversed(pts))
        yuz(pts, 0.3, 0.35)
    ob = nesne(ad, V, F, R, G, B, UV, A)
    for pl in ob.data.polygons:
        pl.use_smooth = False
    ob["sert"] = 1
    if egim:
        ob.rotation_euler = (math.radians(egim), 0, 0)
    return ob


# birim boy (1): Godot'ta kemik boyuna ölçeklenir. r birim boya oranla.
levha("tas_kaval", 1.0, 0.2, 200, 5, kal=0.07, y0=0.08, y1=0.9, tohum=1.0)
levha("tas_uyluk", 1.0, 0.27, 210, 5, kal=0.08, y0=0.1, y1=0.88, tohum=2.0)
levha("tas_pazu", 1.0, 0.25, 220, 5, kal=0.08, y0=0.12, y1=0.86, tohum=3.0)
levha("tas_kol", 1.0, 0.22, 200, 5, kal=0.07, y0=0.1, y1=0.88, tohum=4.0)
levha("tas_govde", 1.0, 0.62, 150, 5, kal=0.12, y0=0.05, y1=0.95, tohum=5.0)
levha("tas_kalca", 1.0, 0.75, 300, 8, kal=0.12, y0=0.0, y1=0.55, tohum=6.0)
# omuz kapağı: üst yarım kubbe dilimi
P = []
for i in range(14):
    a = i / 14 * math.tau
    for zz, rr in ((0.0, 0.5), (0.25, 0.42), (0.42, 0.22)):
        P.append(Vector((math.cos(a) * rr * (1 + 0.08 * math.sin(a * 3)), math.sin(a) * rr * 0.85, zz)))
sert("tas_omuz", P, b=0.2)
for i in range(3):
    sert("tas_parca%d" % i, tas_nokta(0.17 - i * 0.03, 0.12, 0.1 - i * 0.015, n=10 + i, tohum=2.0 + i, basik=0.6), b=i / 3)

disa_aktar(ID)
if "--onizle" in sys.argv:
    yer = {"tas_kaval": (0, 0, 0), "tas_uyluk": (0.7, 0, 0), "tas_pazu": (1.4, 0, 0), "tas_kol": (2.1, 0, 0),
           "tas_govde": (3.1, 0, 0), "tas_kalca": (4.6, 0, 0), "tas_omuz": (5.8, 0, 0.3), "tas_parca0": (6.6, 0, 0),
           "tas_parca1": (7.1, 0, 0), "tas_parca2": (7.5, 0, 0)}
    onizle_d(ID, "dD", yerlesim=yer, acilar=dort_aci((3.7, 0, 0.5), 6.0, 8.5))
