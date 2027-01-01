# Kuroi Kaminari: Kuro Pansā v2 (Raiton rehberi kart 062, palet B): yerden kopup tek uzun sıçrayışla atılan kara panter.
# Kapalı koyu gövde (kısa burun, yüksek kürek kemikleri, açık çene) + omurga boyunca beyaz tel + böğürde kısmi kara şimşek damarları.
# Bacaklar iki parça (üst / alt, kökü 0'da; oyunda her kare döner), kuyruk ayrı (kalçayı gecikmeli izler).
# Köken: yer (0,0,0); sıçrayış pozunda gövde ekseni ~0.95 m yükseklikte. +Y = burun.
#   sert_govde      gövde + baş + çene            sert_damar   omurga teli + böğür damarları (B)
#   sert_govde_ou / sert_govde_oa   ön bacak üst / alt (kök omuz / dirsek, aşağı -Z)
#   sert_govde_au / sert_govde_aa   arka bacak üst / alt (kök kalça / diz)
#   sert_govde_ky   kuyruk (kök 0, -Y yönünde)
#   sert_dogus      yerde kara düğüm: dışa açılan kırık kara dikenler (R merkezden uca)
#   sert_tirman     hedefin bacaklarından yukarı tırmanan kara akımlar (R aşağıdan yukarı, 0..1.8 m)
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r61_70_yardim import *

ID = "kokuton_kuro_pansa"
basla(62)
Q = lambda ax, deg: Quaternion(Vector(ax), math.radians(deg))


def govde_renk(ob, sirt_z=0.5):
    renk_yaz(ob, lambda p, n: (0.5, 0.72 if n.z > sirt_z else 0.3, 0.5, 1.0))


# ---- gövde: gergin sıçrayış (göğüs önde derin, bel ince, kalça sıkı), yüksek kürek kemikleri, kısa burun, açık çene
g = metatop("govde", [
    ("E", (0, 0.32, 0.95), (0.27, 0.46, 0.32), None, 2.2),      # göğüs kafesi
    ("E", (0, -0.22, 0.97), (0.2, 0.46, 0.22), None, 2.0),      # bel
    ("E", (0, -0.72, 0.98), (0.25, 0.3, 0.27), None, 2.2),      # kalça
    ("E", (0.13, 0.42, 1.12), (0.1, 0.22, 0.12), Q((1, 0, 0), -15), 2.2),   # kürek kemikleri (yüksek)
    ("E", (-0.13, 0.42, 1.12), (0.1, 0.22, 0.12), Q((1, 0, 0), -15), 2.2),
    kap((0, 0.62, 1.04), (0, 0.92, 1.12), 0.16, 2.0),            # boyun
    ("E", (0, 1.06, 1.14), (0.16, 0.18, 0.14), None, 2.2),       # kafa (yuvarlak, kısa)
    ("E", (0, 1.24, 1.12), (0.09, 0.1, 0.075), None, 1.8),       # kısa burun
    kap((0, 1.0, 1.02), (0, 1.27, 0.93), 0.05, 1.4),             # alt çene (açık)
    ("E", (0.09, 1.02, 1.24), (0.05, 0.045, 0.075), Q((0, 1, 0), 20), 2.0),  # kulaklar
    ("E", (-0.09, 1.02, 1.24), (0.05, 0.045, 0.075), Q((0, 1, 0), -20), 2.0),
    ("E", (0.15, 0.48, 0.82), (0.11, 0.13, 0.15), None, 1.6),    # omuz başı (bacak kökü)
    ("E", (-0.15, 0.48, 0.82), (0.11, 0.13, 0.15), None, 1.6),
    ("E", (0.16, -0.72, 0.84), (0.13, 0.17, 0.17), None, 1.6),   # but
    ("E", (-0.16, -0.72, 0.84), (0.13, 0.17, 0.17), None, 1.6),
], cozunurluk=0.03)
print("govde", yumusat(g, 1000))
govde_renk(g)

# ---- bacaklar: kök 0, aşağı (-Z); üst / alt parça (kas üstte kalın, alta incelir). Pati alt parçanın ucunda
def bacak(ad, boy, r0, r1, kas, pati=False):
    og = [kap((0, 0, -0.02), (0, 0.0, -boy), (r0 + r1) * 0.5, 2.0), ("E", (0, 0, -boy * 0.3), kas, None, 2.0),
          ("E", (0, 0, -boy), (r1, r1, r1), None, 1.5)]
    if pati:
        og.append(("E", (0, 0.05, -boy - 0.03), (0.07, 0.1, 0.045), None, 2.0))
    ob = metatop(ad, og, cozunurluk=0.02)
    print(ad, yumusat(ob, 150))
    govde_renk(ob, 0.6)
    return ob

bacak("govde_ou", 0.36, 0.1, 0.07, (0.1, 0.12, 0.19))
bacak("govde_oa", 0.34, 0.07, 0.055, (0.07, 0.075, 0.13), True)
bacak("govde_au", 0.4, 0.11, 0.075, (0.13, 0.17, 0.22))
bacak("govde_aa", 0.42, 0.065, 0.055, (0.065, 0.085, 0.15), True)

# ---- kuyruk: kökten geriye ve hafif yukarı kıvrılan, uca incelen düzgün tüp
ky = [Vector((0, -0.11 * i, 0.06 * math.sin(i * 0.35) + 0.01 * i)) for i in range(13)]
kob = boru("govde_ky", ky, lambda u: 0.055 * (1 - 0.6 * u), m=8)
govde_renk(kob, 0.4)

# ---- damarlar: omurga boyunca beyaz tel (G=1, R burundan kuyruğa), böğürde kısa kara şimşek damarları
y = Y()
sirt = yuzeye(g, [Vector((0, 0.9 - 1.75 * j / 16, 1.3)) for j in range(17)], 0.012)
serit(y, kirik(sirt[0], sirt[0], 1, 0) if False else sirt, 0.05, g=1.0, b=0.2, a=1.0, sivri=(0.4, 0.3))
for s in (-1, 1):
    for k in range(3):
        y0 = 0.45 - k * 0.5
        rough = [Vector((s * 0.4, y0 - 0.08 * j + random.uniform(-0.04, 0.04), 1.15 - 0.09 * j + random.uniform(-0.04, 0.04))) for j in range(6)]
        pts = yuzeye(g, rough, 0.012)
        serit(y, pts, 0.03, g=0.45, b=random.random(), a=0.6, r0=(1.05 - y0) / 1.85, r1=(1.05 - y0) / 1.85 + 0.2, sivri=(0.5, 0.1))
# yüz: göz çizgisi ve çene kenarı (anime panterin açık kenarı)
for s in (-1, 1):
    pts = yuzeye(g, [Vector((s * 0.2, 1.0 + 0.05 * j, 1.2 - 0.015 * j)) for j in range(5)], 0.01)
    serit(y, pts, 0.022, g=0.6, b=0.9, a=0.9, r0=0.0, r1=0.08, sivri=(0.6, 0.1))
y.kur("sert_damar")

# ---- doğuş: yerde kara düğüm, 9 kırık diken dışa ve yukarı açılır
y = Y()
for i in range(9):
    th = i / 9 * math.tau + random.uniform(-0.2, 0.2)
    d = Vector((math.cos(th), math.sin(th), 0))
    up = random.uniform(0.35, 1.1)
    boy = random.uniform(0.9, 1.6)
    p1 = d * boy + Vector((0, 0, up))
    pts = kirik((0, 0, 0.05), p1, 6, 0.12)
    serit(y, pts, 0.1 if i % 3 == 0 else 0.05, g=1.0 if i % 3 == 0 else 0.4, b=random.random(), a=0.5 + 0.5 * (i % 3 == 0), sivri=(0.9, 0.05))
    dal(y, pts, 1, 0.35, 0.03, g=0.2, a=0.3, aralik=(0.4, 0.8), parca=3)
# düğümün yere yatık kara halkası (kısa kırık yaylar)
for i in range(6):
    a0 = i / 6 * math.tau
    pts = [Vector((math.cos(a0 + u * 0.8) * (0.55 + random.uniform(-0.06, 0.06)), math.sin(a0 + u * 0.8) * (0.55 + random.uniform(-0.06, 0.06)), 0.04)) for u in [j / 4 for j in range(5)]]
    serit(y, pts, 0.07, g=0.7, b=random.random(), a=0.8, r0=0.25, r1=0.45, kat=1, aci0=math.pi / 2, sivri=(0.3, 0.3))
y.kur("sert_dogus")

# ---- tırmanış: hedefin bacaklarından yukarı 4 kara akım
y = Y()
for i in range(4):
    th = i / 4 * math.tau + random.uniform(-0.3, 0.3)
    pts = []
    for j in range(9):
        u = j / 8
        a = th + u * random.uniform(1.2, 2.2)
        rr = 0.24 + 0.08 * math.sin(u * 5 + i)
        pts.append(Vector((math.cos(a) * rr, math.sin(a) * rr, u * 1.8)))
    serit(y, pts, 0.06 if i % 2 == 0 else 0.035, g=1.0 if i % 2 == 0 else 0.45, b=random.random(), a=0.7, sivri=(0.6, 0.05))
    dal(y, pts, 2, 0.25, 0.025, g=0.2, a=0.3, parca=3, aralik=(0.3, 0.9))
y.kur("sert_tirman")

disa_aktar(ID)

if "--onizle" in sys.argv:
    pal = ["090B16", "202344", "B9E6FF"]
    gp = ["3B4270", "1A1D33", "07080F"]
    # sıçrayış pozunda bacakları yerleştir (oyundaki gibi): ön bacak öne uzanır, arka geriye iter
    def yer(ad, loc, rx, ust=None):
        o = bpy.data.objects[ad].copy(); o.data = bpy.data.objects[ad].data
        bpy.context.scene.collection.objects.link(o)
        if ust:
            o.parent = ust
        o.location = loc; o.rotation_euler = (math.radians(rx), 0, 0)
        return o
    for s in (-1, 1):
        u = yer("sert_govde_ou", (s * 0.15, 0.48, 0.85), 65)
        yer("sert_govde_oa", (0, 0, -0.36), 20, u)
        u = yer("sert_govde_au", (s * 0.16, -0.72, 0.86), -50)
        yer("sert_govde_aa", (0, 0, -0.4), -30, u)
    for ad in ("sert_govde_ou", "sert_govde_oa", "sert_govde_au", "sert_govde_aa"):
        bpy.data.objects[ad].hide_render = True
    bpy.data.objects["govde_ky"].location = (0, -0.95, 1.0)
    bpy.data.objects["sert_dogus"].location = (0, 3.2, 0)
    bpy.data.objects["sert_tirman"].location = (0, -3.4, 0)
    onizle3(ID, pal, gp, acilar=[("yan", (8, 0, 1.0), (0, 0, 0.9), 8.0), ("capraz", (4, 4, 3), (0, 0.3, 0.8), 4.0), ("ust", (0, 0, 9), (0, 0, 0), 8.0)])
