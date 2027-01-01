# Suien: Chakra Junkan — Suiton rehberi kart 111. Chakra yollarını izleyen çift yeşil dolaşım şeridi (G paleti).
# Parçalar (Blender +Y = ileri / akış yönü, +Z yukarı):
#   serit  : bedenin çevresinde dönen yassı su şeridi; yatay (XY) yay ~290°, yarıçap 0.55, kalın yuvarlak baş + incelen kuyruk.
#            Kapalı halka değil (kubbe izlenimi yok). Oyunda iki tane, ters eğimli, ters yönde döner.
#   kol    : göğüsten omuza / bileğe uzanan akış parçası: 0 → +Y 1 m (oyunda kemikler arasına gerilir), ince, burgulu köpük çizgisi
#   kaynak : göğüsteki küçük girdap düğümü (3 kıvrık dil); güçlenen teknikte bir an parlar
import sys, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2")
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/suiton/v2")
from v2_kit import basla, disa_aktar
from s111_114_yardim import *
from mathutils import Vector

ID = "suien_chakra_junkan"
basla(111)

# ---- şerit: yay boyunca baş (u=1) önde; akış yönü = baş yönü
N = 34
pts = []
YAY = math.radians(290)
for i in range(N):
    u = i / (N - 1)
    a = -YAY * (1 - u)                     # kuyruk geride, baş a=0'da
    r = 0.55 * (1 + 0.04 * math.sin(u * 9))
    pts.append(Vector((math.cos(a) * r, math.sin(a) * r, 0.03 * math.sin(u * 5.5))))


def gen(u):      # dikey genişlik: kuyruk ince → gövde → yuvarlak baş
    if u > 0.93:
        return 0.13 * math.sqrt(max(0.0, 1 - (u - 0.93) / 0.07)) + 0.01
    return 0.02 + 0.11 * u ** 0.7


def kal(u):
    return 0.012 + 0.03 * u ** 1.2


def renk(u, s):
    # köpük: başın ön dudağı + üst kenarda kesik lekeler; ortası temiz
    f = 0.85 if u > 0.9 else (0.7 if (s > 0.75 and math.sin(u * 37) > 0.55) else 0.0)
    return (1 - u, f, 0.3, 0.15 + 0.85 * u)   # R: kuyruk oynak; A: kuyruk önce çözülür


s = serit(pts, kal, gen, 3, renk)
# şerit dikey dursun: serit() ilk ölçüyü binormal (yatay yayda yarıçap yönü) → kalınlık, ikinciyi normal (≈ Z) → dikey genişlik
kur(s, "serit")

# ---- kol akışı: 0 → +Y 1 m, hafif burgu
kp = []
for i in range(18):
    u = i / 17
    kp.append(Vector((0.012 * math.sin(u * 11), u, 0.012 * math.cos(u * 9))))
k = serit(kp, lambda u: 0.075 * (1 - 0.55 * u) * min(1, u * 8 + 0.3), lambda u: 0.05 * (1 - 0.5 * u) * min(1, u * 8 + 0.3), 2,
          lambda u, s_: (u, 0.8 if (s_ > 0.6 and math.sin(u * 23) > 0.2) or u > 0.94 else 0.0, 0.5, 1.0 - 0.85 * u))
kur(k, "kol")

# ---- kaynak: göğüs girdabı (3 kıvrık dil, merkez düğüm); +Y bedenden dışarı
dil = []
for j in range(3):
    a0 = j / 3 * math.tau
    yp = []
    for i in range(12):
        u = i / 11
        a = a0 + u * 2.4
        r = 0.03 + 0.11 * u
        yp.append(Vector((math.cos(a) * r, 0.02 * (1 - u), math.sin(a) * r)))
    dil.append(serit(yp, lambda u: 0.06 * (1 - u) + 0.01, lambda u: 0.03 * (1 - u) + 0.006, 2,
                     lambda u, s_: (u, 0.85 if u > 0.75 else (0.6 if s_ > 0.5 else 0.0), 0.6, 1.0 - 0.8 * u)))
dug = dondur([(-0.03, 0.002, (0, 0.2, 0.5, 1)), (-0.015, 0.035, (0, 0.2, 0.5, 1)), (0.01, 0.04, (0, 0.5, 0.5, 1)),
              (0.035, 0.022, (0, 0.8, 0.5, 1)), (0.045, 0.002, (0, 0.9, 0.5, 1))], m=10)
kur(birles(dug, *dil), "kaynak")

disa_aktar(ID, seviye=1)

if "--onizle" in sys.argv:
    import bpy
    sv = bpy.data.objects["serit"]
    sv.location = (0, 0, 1.0); sv.rotation_euler = (math.radians(22), 0, 0)
    s2 = sv.copy(); s2.data = sv.data; bpy.context.scene.collection.objects.link(s2)
    s2.location = (0, 0, 1.25); s2.rotation_euler = (math.radians(-22), 0, math.radians(180)); s2.scale = (0.92, 0.92, 0.92)
    kb = bpy.data.objects["kol"]
    kb.location = (0.0, 0.1, 1.35); kb.rotation_euler = (0, math.radians(-65), math.radians(-80)); kb.scale = (0.45, 0.45, 0.45)
    bpy.data.objects["kaynak"].location = (0, -0.25, 1.35)
    onizle_su(ID, "G", insan=(0, 0), acilar=[
        ("on", (0, -6, 1.3), (0, 0, 1.1), 2.6),
        ("capraz", (4, -3.5, 3.2), (0, 0, 1.1), 2.6),
        ("ust", (0.01, -0.01, 7), (0, 0, 1), 2.0),
    ])
