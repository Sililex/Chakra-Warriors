# Amaterasu v2 (Katon rehberi kart 07, 2026-12-22): bakış noktasından yukarı kıvrılan düzensiz siyah alevler.
# Uçan top YOK: alev doğrudan odakta, yüzeye yapışan ince siyah köklerden kancalı uçlar yükselir. Merkez karanlık, kenar mor gri.
# Parçalar: kok (yerde: 7 sürünen kök + her birinden yükselen ters kancalı uç; yarıçap 1), sar (gövdeye sarılan kökler: yarıçap 0.32,
# boy 1 → oyunda hedef boyu), tutus (tutuşma anı: odaktan fışkıran ince kancalı diller), yanık izi (kara-mor kurum).
# Köşe rengi R: kökten uca; B: ton (düşük = kara). Eksen: +Z yukarı. Çıkış: godot/data/fx_amaterasu.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v2_kit import *

basla(77)


def kanca(p0, yer_yon, surun, boy, kal, ton, evre, m=5, n=12):
    """yüzeyde sürünen ince kök → yukarı kalkan, ucu ters kanca gibi geri kıvrılan kara alev"""
    pts = []
    for i in range(n):
        u = i / (n - 1)
        if u < 0.35:                                   # sürünme (yüzeye yapışık)
            w = u / 0.35
            p = p0 + yer_yon * surun * w + Vector((0, 0, 0.02 + 0.03 * math.sin(w * 6 + evre)))
        else:                                          # yükselme + ters kanca
            w = (u - 0.35) / 0.65
            yan = Vector((-yer_yon.y, yer_yon.x, 0))
            p = p0 + yer_yon * (surun + 0.12 * w - 0.45 * w ** 3 * boy) + yan * 0.12 * math.sin(w * 4 + evre * 5) * boy \
                + Vector((0, 0, boy * (w ** 0.8) - 0.18 * boy * w ** 4))
        pts.append(p)
    return tup(pts, lambda u: (kal * (0.45 + 0.55 * math.sin(math.pi * min(1.0, 0.25 + u * 0.8))) * (1 - u) ** 0.4 + 0.006,
                               kal * 0.6 * (0.45 + 0.55 * math.sin(math.pi * min(1.0, 0.25 + u * 0.8))) * (1 - u) ** 0.4 + 0.005),
               m=m, bas=1.0, ton=ton, evre=evre, dondur=0.7)


# ---------------------------------------------------------------- 1) kok: yerde odak (yarıçap 1): 7 düzensiz kök + kancalı uçlar, ortada kısa kara topak
k = Yap()
for j in range(7):
    a = j / 7 * math.tau + random.uniform(-0.35, 0.35)
    yon = Vector((math.cos(a), math.sin(a), 0))
    r0 = random.uniform(0.05, 0.25)
    k.ekle(kanca(Vector((math.cos(a) * r0, math.sin(a) * r0, 0)), yon, random.uniform(0.3, 0.75), random.uniform(0.9, 1.8), random.uniform(0.13, 0.2),
                 random.uniform(0.25, 0.4), random.random()))
for j in range(3):   # ortadan yükselen iki uzun düzensiz dil
    a = random.uniform(0, math.tau)
    yon = Vector((math.cos(a), math.sin(a), 0))
    k.ekle(kanca(Vector((0, 0, 0)), yon, 0.08, random.uniform(1.6, 2.3), 0.16, 0.2, random.random(), m=6))
k.kur("kok")

# ---------------------------------------------------------------- 2) sar: gövdeye (yarıçap 0.32, boy 0→1) sarılan kökler, yer yer dışa kalkan kancalar
s = Yap()
for j in range(5):
    a0 = j / 5 * math.tau + random.uniform(-0.3, 0.3)
    tur = random.uniform(0.35, 0.7) * random.choice((-1, 1))
    pts = []
    for i in range(14):
        u = i / 13
        a = a0 + tur * math.tau * u
        r = 0.32 + 0.03 * math.sin(u * 9 + j)
        pts.append(Vector((math.cos(a) * r, math.sin(a) * r, 0.02 + u * random.uniform(0.75, 0.95))))
    s.ekle(tup(pts, lambda u: (0.045 * (1 - u * 0.5) + 0.006, 0.03 * (1 - u * 0.5) + 0.005), m=5, bas=1.0, ton=0.25, evre=random.random()))
    for q in range(2):   # sarmaldan dışa ve yukarı kalkan ters kanca
        o = pts[4 + q * 5]
        dis = Vector((o.x, o.y, 0)).normalized()
        h = random.uniform(0.3, 0.5)
        kp = [o + dis * (0.18 * v - 0.12 * v ** 3) + Vector((0, 0, h * v ** 0.8 - 0.06 * v ** 4)) for v in [i / 7 for i in range(8)]]
        s.ekle(tup(kp, lambda u: (0.07 * (1 - u) ** 0.6 + 0.005, 0.045 * (1 - u) ** 0.6 + 0.004), m=5, bas=1.0, ton=0.35, kapa_bas=False))
s.kur("sar")

# ---------------------------------------------------------------- 3) tutus: odaktan fışkıran ince kancalı diller (tutuşma anı)
t = Yap()
for j in range(9):
    a = random.uniform(0, math.tau)
    yon = Vector((math.cos(a), math.sin(a), 0))
    t.ekle(kanca(Vector((math.cos(a) * 0.1, math.sin(a) * 0.1, 0)), yon, random.uniform(0.05, 0.2), random.uniform(1.2, 2.2), random.uniform(0.05, 0.08), 0.3, random.random(), n=10))
t.kur("tutus")

# ---------------------------------------------------------------- yanık izi: kara, kenarı mor-gri, köklü kurum
S = 256
px = [0.0] * (S * S * 4)
for yy_ in range(S):
    for xx in range(S):
        x = xx / S * 2 - 1; z = yy_ / S * 2 - 1
        r = math.hypot(x, z); a = math.atan2(z, x)
        kol = abs(math.sin(a * 3.5 + 2.0 * noise.noise(Vector((x * 2, z * 2, 0.4)))))
        sinir = 0.42 + 0.4 * kol ** 6 + 0.05 * noise.noise(Vector((x * 4, z * 4, 1.1)))
        i = (yy_ * S + xx) * 4
        if r < sinir:
            k_ = r / sinir
            if k_ < 0.85:
                px[i:i + 4] = [0.02, 0.015, 0.03, 0.95]
            else:
                px[i:i + 4] = [0.2, 0.13, 0.25, 0.75]           # mor-gri kenar
disa_aktar("amaterasu", {"yanik": (S, px)})
if "--onizle" in sys.argv:
    def cek(acilar):
        sc = bpy.context.scene; cam = sc.camera
        for ad, loc, hedef, olcek in acilar:
            cam.location = loc
            cam.rotation_euler = (Vector(hedef) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
            cam.data.ortho_scale = olcek
            sc.render.filepath = os.path.join(KOK, "Ekran görüntüleri", "2026-12-22", "BLENDER_amaterasu_%s.png" % ad)
            bpy.ops.render.render(write_still=True)
            print("ONIZLEME", sc.render.filepath)
    ob = bpy.data.objects
    ob["sar"].scale = (1, 1, 1.8); ob["sar"].location = (3, 0, 0)
    ob["tutus"].location = (-3, 0, 0)
    onizle("amaterasu", "B", acilar=[("yan", (0, -12, 1.0), (0, 0, 1.0), 9.0)])
    bpy.context.scene.world.color = (0.55, 0.6, 0.65)       # açık zeminde kara alev okunuyor mu
    cek([("capraz", (6, -7, 4), (0, 0, 0.8), 9.0), ("ust", (0, 0, 10), (0, 0.01, 0), 9.0)])
