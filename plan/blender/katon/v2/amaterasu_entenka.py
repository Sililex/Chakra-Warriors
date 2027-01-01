# Amaterasu: Entenka v2 (Katon rehberi kart 08, 2026-12-22): omuz ve kalçayı çevreleyen dışa kıvrık kara alev zırhı.
# Oyunda zırh GERÇEK Susanoo'nun kemiklerine bağlanır (eski oynanış: Spine / Chest / UpperChest / kollar / Neck). Her parça kemik ekseni (+Z,
# Godot +Y) çevresinde halka: önü (−Y, Godot +Z = karakterin önü) seyrek, dışı dikenli; eller ve bakış açık kalır.
# Parçalar: omuz (göğüs / omuz kafesi: yanlarda uzun, dışa ve yukarı kıvrılan kancalar), kalca (bel / kalça eteği: dışa-aşağı açılıp ucu
# yukarı kıvrılan diller), kol (kol kolluğu: ince halka + kısa dışa kancalar), sirt (sırt çizgisinden yükselen ilk büyük kıvrım),
# diken (yaklaşma temasında o sektörde açılan diken demeti; +Y Godot -Z yönüne değil +X dışa), yanık yok (zırh).
# Çıkış: godot/data/fx_amaterasu_entenka.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v2_kit import *

basla(88)


def kanca_dis(p0, dis, yuk, boy, kal, ton, evre, n=10, m=5, ters=0.35):
    """kökten dışa çıkan, yukarı kalkan, ucu içe/geriye kanca gibi dönen kara alev"""
    pts = []
    for i in range(n):
        u = i / (n - 1)
        p = p0 + dis * (boy * (0.75 * u - ters * u ** 3)) + Vector((0, 0, yuk * boy * (u ** 0.9) - 0.1 * boy * u ** 4))
        p += Vector((-dis.y, dis.x, 0)) * 0.06 * boy * math.sin(u * 5 + evre * 6)
        pts.append(p)
    return tup(pts, lambda u: (kal * (1 - u) ** 0.55 + 0.005, kal * 0.55 * (1 - u) ** 0.55 + 0.004), m=m, bas=1.0, ton=ton, evre=evre, dondur=0.6)


def halka(R, z, kal, ton):
    pts = [Vector((math.cos(i / 24 * math.tau) * R, math.sin(i / 24 * math.tau) * R, z + 0.03 * math.sin(i * 1.7))) for i in range(26)]
    return tup(pts, lambda u: (kal, kal * 0.6), m=5, bas=1.0, ton=ton, kapa_bas=False)


def on_seyrek(a):
    """önü (−Y) seyrek: önde 0.25, yanda / arkada 1"""
    return 0.25 + 0.75 * min(1.0, abs(math.sin(a + math.pi / 2) + 1.0) * 0.9) if math.sin(a) < -0.55 else 1.0


# ---------------------------------------------------------------- 1) omuz kafesi (yarıçap 1): yanlarda (±X) uzun kancalar, arkada orta, önde seyrek kısa
o = Yap()
o.ekle(halka(1.0, 0.0, 0.07, 0.25))
for j in range(14):
    a = j / 14 * math.tau + random.uniform(-0.08, 0.08)
    if math.sin(a) < -0.6 and j % 2 == 0:
        continue                                            # önde seyrek: eller ve bakış açık
    yan = abs(math.cos(a))
    boy = (0.55 + 0.75 * yan ** 2) * random.uniform(0.85, 1.15)
    dis = Vector((math.cos(a), math.sin(a), 0))
    o.ekle(kanca_dis(Vector((math.cos(a), math.sin(a), 0.0)), dis, 1.1 + 0.4 * yan, boy, 0.11 + 0.05 * yan, 0.28 + 0.1 * yan, random.random()))
o.kur("omuz")

# ---------------------------------------------------------------- 2) kalça eteği: dışa-aşağı açılıp ucu yukarı kıvrılan diller
k = Yap()
k.ekle(halka(1.0, 0.0, 0.06, 0.22))
for j in range(12):
    a = j / 12 * math.tau + random.uniform(-0.1, 0.1)
    if math.sin(a) < -0.7:
        continue
    dis = Vector((math.cos(a), math.sin(a), 0))
    boy = random.uniform(0.6, 0.9)
    pts = []
    for i in range(10):
        u = i / 9
        pts.append(Vector((math.cos(a), math.sin(a), 0)) + dis * boy * (0.8 * u) + Vector((0, 0, -0.45 * boy * math.sin(math.pi * u * 0.8) + 0.5 * boy * u ** 3)))
    k.ekle(tup(pts, lambda u: (0.1 * (1 - u) ** 0.6 + 0.005, 0.06 * (1 - u) ** 0.6 + 0.004), m=5, bas=1.0, ton=0.3, dondur=0.5))
k.kur("kalca")

# ---------------------------------------------------------------- 3) kol kolluğu: ince halka + 5 kısa dışa kanca (kemik ekseni boyunca hafif geriye)
kl = Yap()
kl.ekle(halka(1.0, 0.0, 0.08, 0.25))
for j in range(5):
    a = j / 5 * math.tau + random.uniform(-0.2, 0.2)
    dis = Vector((math.cos(a), math.sin(a), 0))
    kl.ekle(kanca_dis(Vector((math.cos(a), math.sin(a), 0.0)), dis, 0.9, random.uniform(0.45, 0.7), 0.1, 0.3, random.random(), n=8))
kl.kur("kol")

# ---------------------------------------------------------------- 4) sırt kıvrımı: sırt çizgisinden (+Y, Godot −Z = arka) yükselen büyük ters kanca
pts = []
for i in range(14):
    u = i / 13
    pts.append(Vector((0.08 * math.sin(u * 5), 0.25 + 0.6 * u - 0.55 * u ** 3, 2.4 * u ** 0.85 - 0.35 * u ** 4)))
tup(pts, lambda u: (0.28 * (1 - u) ** 0.5 + 0.01, 0.16 * (1 - u) ** 0.5 + 0.008), m=7, bas=1.0, ton=0.32, dondur=0.8).kur("sirt")

# ---------------------------------------------------------------- 5) diken demeti: köken 0, dışa (+X) açılan 5 sivri diken (temas sektörü)
d = Yap()
for j in range(5):
    el = (j - 2) * 0.32
    dis = Vector((math.cos(el), 0.0, math.sin(el))).normalized()
    pts = [dis * 0.9 * u + Vector((0, 0.08 * math.sin(u * 4 + j), 0)) for u in [i / 6 for i in range(7)]]
    d.ekle(tup(pts, lambda u: (0.09 * (1 - u) ** 0.8 + 0.003, 0.06 * (1 - u) ** 0.8 + 0.003), m=5, bas=1.0, ton=0.4))
d.kur("diken")

disa_aktar("amaterasu_entenka")
if "--onizle" in sys.argv:
    def cek(acilar):
        sc = bpy.context.scene; cam = sc.camera
        for ad, loc, hedef, olcek in acilar:
            cam.location = loc
            cam.rotation_euler = (Vector(hedef) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
            cam.data.ortho_scale = olcek
            sc.render.filepath = os.path.join(KOK, "Ekran görüntüleri", "2026-12-22", "BLENDER_amaterasu_entenka_%s.png" % ad)
            bpy.ops.render.render(write_still=True)
            print("ONIZLEME", sc.render.filepath)
    ob = bpy.data.objects
    # zırhın gövdedeki yerleşimi (önizleme): omuz kafesi göğüste, etek belde, kolluklar yanda, sırt kıvrımı arkada
    ob["omuz"].location = (0, 0, 1.45); ob["omuz"].scale = (0.42, 0.3, 0.42)
    ob["kalca"].location = (0, 0, 0.95); ob["kalca"].scale = (0.34, 0.26, 0.4)
    ob["kol"].location = (0.55, 0, 1.2); ob["kol"].scale = (0.12, 0.12, 0.3); ob["kol"].rotation_euler = (0, math.radians(15), 0)
    kp = ob["kol"].copy(); bpy.context.scene.collection.objects.link(kp); kp.location = (-0.55, 0, 1.2); kp.rotation_euler = (0, math.radians(-15), 0)
    ob["sirt"].location = (0, 0.1, 1.1); ob["sirt"].scale = (0.4, 0.4, 0.4)
    ob["diken"].location = (2.0, 0, 1.2)
    onizle("amaterasu_entenka", "B", acilar=[("on", (0, -8, 1.3), (0, 0, 1.3), 3.6)])
    bpy.context.scene.world.color = (0.55, 0.6, 0.65)
    cek([("yan", (8, 0, 1.3), (0, 0, 1.3), 3.6), ("capraz", (4, -5, 3.2), (0, 0, 1.2), 3.8), ("ust", (0, 0, 9), (0, 0.01, 1), 3.0)])
