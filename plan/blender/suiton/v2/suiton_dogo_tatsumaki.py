# Suiton: Dogō Tatsumaki v2 (Suiton rehberi kart 011): kullanıcıyı merkezinde taşıyan 13 m su hortumu.
# Oyun: R = 3.6, H = 13 (etki silindiri), çekim halkası R*2.2. Parçalar (Godot ayrı döndürür):
#   kanal  : yerde suya bakan, içe sarmal akan 5 taban kanalı (dış uçta köpük başı) — alt girdap içe çeker
#   bogaz  : 0-4.5 m dar boğaz: sıkı sarılmış 3 kalın sargı (eteği yerde açık)
#   sargi  : 3-13 m geniş, aralıklı 3 sargı (aralardan içerisi görünür); üst kenarı kırılan köpük
#   tepe   : tepedeki kesik dudak (dağılırken önce yağmura döner)
#   ic     : kullanıcının üstünde durduğu burgulu iç kütle (0-2.2 m)
#   dil    : savrulan hedefle dış halkadan kopan su dili
#   yut    : atılanı yutan küçük çanak
#   yagmur : tepe çözülürken düşen tek yağmur çizgisi
#   dagil  : sonunda yere yığılan halka dalga (birim yarıçap)
import sys, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2")
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/suiton/v2")
from v2_kit import basla, disa_aktar
from s11_20_yardim import Su, bant, yuzey, donustur, islak_dokusu, onizle_su
from mathutils import Vector, noise

ID = "suiton_dogo_tatsumaki"
basla(11)
R = 3.6
H = 13.0


def sarmal(z0, z1, r_fn, tur, th0, n=34):
    return [Vector((r_fn((z - z0) / (z1 - z0)) * math.cos(th0 + tur * math.tau * (z - z0) / (z1 - z0)),
                    r_fn((z - z0) / (z1 - z0)) * math.sin(th0 + tur * math.tau * (z - z0) / (z1 - z0)), z))
            for z in [z0 + (z1 - z0) * i / (n - 1) for i in range(n)]]


def dik(yol):
    # şeridin geniş ekseni: hortum eksenine (Z) yakın; sargı dikey bant gibi durur
    return lambda i, u: (0, 0, 1)


# --- kanal: yerde içe sarmal akan taban kanalları
k = Su()
for q in range(5):
    th = q * math.tau / 5 + random.uniform(-0.2, 0.2)
    yol = []
    for i in range(22):
        u = i / 21
        r = 8.2 - 6.0 * u
        a = th + 1.5 * u + 0.15 * math.sin(u * 7 + q)
        yol.append(Vector((r * math.cos(a), r * math.sin(a), 0.12 + 0.35 * u * u)))
    b = bant(yol, lambda i, u: (0, 0, 1), lambda u: 0.16 + 0.2 * u, lambda u: 0.75 - 0.35 * u, m=6,
             g_fn=lambda u, a: 1.0 if (u < 0.12 and math.sin(a) > -0.2) or math.cos(a) > 0.75 else 0.15,
             a_fn=lambda u, a: 0.35 + 0.65 * u, b=q / 5, evre=q)
    # yatay şerit: geniş eksen yere paralel olsun diye 90° çevir (yerel)
    k.ekle(b)
for i, v in enumerate(k.V):   # basıklaştır: kanal yere yatık, yüksekliği az
    k.V[i] = Vector((v.x, v.y, 0.12 + (v.z - 0.12) * 0.45))
k.kur("kanal")

# --- bogaz: sıkı 3 sargı, eteği yerde açık
bg = Su()
for q in range(3):
    def rf(u):
        return 2.6 - 1.5 * math.sin(min(1.0, u / 0.6) * math.pi / 2) + 0.9 * max(0.0, u - 0.6) / 0.4
    yol = sarmal(0.0, 4.6, rf, 1.25, q * math.tau / 3, 30)
    bg.ekle(bant(yol, lambda i, u: (0, 0, 1), lambda u: 0.62, lambda u: 0.2 + 0.08 * (1 - u), m=6,
                 g_fn=lambda u, a: 1.0 if math.sin(a) > 0.0 and math.cos(a) > 0.55 else 0.1,
                 a_fn=lambda u, a: 1.0 - 0.3 * u, b=q / 3, evre=q * 2))
bg.kur("bogaz")

# --- sargi: geniş, aralıklı 3 sargı
sg = Su()
for q in range(3):
    def rf(u):
        return 2.0 + (R * 1.25 - 2.0) * u ** 1.2
    yol = sarmal(3.2, H, rf, 1.6 - q * 0.1, q * math.tau / 3 + 0.4, 36)
    sg.ekle(bant(yol, lambda i, u: (0, 0, 1), lambda u: 0.75 + 0.55 * u, lambda u: 0.26 + 0.1 * u, m=6,
                 g_fn=lambda u, a: 1.0 if (math.cos(a) > 0.6) or u > 0.93 else 0.12,
                 a_fn=lambda u, a: 1.0 - 0.75 * u, b=q / 3, evre=q * 3 + 1))
sg.kur("sargi")

# --- tepe: kesik dudak (tırtıklı, dışa kıvrık taç)
def tepe(u, v):
    a = v * math.tau
    dis = 1.0 + 0.1 * max(0.0, math.sin(a * 13 + 0.7)) ** 3 + 0.3 * noise.noise(Vector((math.cos(a) * 1.6, math.sin(a) * 1.6, 0.4)))
    rr = R * 1.25 * (1.0 + 0.28 * u * dis)
    zz = H - 0.3 + 0.9 * math.sin(u * math.pi * 0.8) * dis - 0.6 * u * u
    return Vector((rr * math.cos(a), rr * math.sin(a), zz)), u, (1.0 if u > 0.72 else 0.2), v, 0.25 + 0.5 * (1 - u)
tp = yuzey(5, 56, tepe)
# kalınlık: iç yüze kaydırılmış ikinci kat yerine tek yüz (cull kapalı) — tepe incedir
tp.kur("tepe")

# --- ic: burgulu iç kütle (üç iplik sıkıca birbirine sarılır)
ic = Su()
for q in range(3):
    yol = sarmal(0.0, 2.3, lambda u: 0.5 + 0.35 * (1 - u) * (1 - u), 1.1, q * math.tau / 3, 18)
    ic.ekle(bant(yol, lambda i, u: (0, 0, 1), lambda u: 0.45, lambda u: 0.32, m=6,
                 g_fn=lambda u, a: 1.0 if u > 0.88 else 0.1, b=q / 3, evre=q * 5))
ic.kur("ic")

# --- dil: dıştan kopup dışa kıvrılan dil (yerel +Y dışa, kök orijinde)
yol = [Vector((0.25 * math.sin(u * 2.5), 4.2 * u, 0.9 * math.sin(u * math.pi) - 0.6 * u * u)) for u in [i / 15 for i in range(16)]]
d = bant(yol, lambda i, u: (0, 0, 1), lambda u: 0.55 * (1 - u) ** 0.8 + 0.05, lambda u: 0.22 * (1 - u) + 0.04, m=6,
         g_fn=lambda u, a: 1.0 if u > 0.55 or math.cos(a) > 0.6 else 0.1, a_fn=lambda u, a: 1.0 - 0.8 * u, b=0.3)
d.kur("dil")

# --- yut: çanak (alt kapalı, kenarı tırtıklı)
def yut(u, v):
    a = v * math.tau
    rr = 0.15 + 0.55 * u
    tir = 0.18 * max(0.0, math.sin(a * 7)) ** 2 * u
    return Vector((rr * math.cos(a), rr * math.sin(a), 0.5 * u * u + tir)), u, (1.0 if u > 0.7 else 0.0), v, 1.0 - 0.7 * u
yuzey(4, 18, yut).kur("yut")

# --- yagmur: tek uzun damla çizgisi (Z boyunca)
yg = bant([Vector((0, 0, -0.35 + 0.7 * i / 5)) for i in range(6)], lambda i, u: (1, 0, 0),
          lambda u: 0.045 * math.sin(max(0.08, u) * math.pi) ** 0.5, lambda u: 0.04 * math.sin(max(0.08, u) * math.pi) ** 0.5, m=5,
          g_fn=lambda u, a: 0.0, b=0.5)
yg.kur("yagmur")

# --- dagil: yere yığılan halka dalga (birim yarıçap; tepe çizgisi kıvrık, ön yüzü köpüklü)
def dg(u, v):
    a = v * math.tau
    # u: kesit boyunca iç taban → tepe → dış taban
    s = u
    rr = 0.75 + 0.35 * s + 0.04 * noise.noise(Vector((math.cos(a) * 3, math.sin(a) * 3, 1.0)))
    zz = 0.55 * math.sin(s * math.pi) ** 0.8 * (1.0 + 0.3 * max(0.0, math.sin(a * 11)) ** 4) + 0.12 * max(0.0, s - 0.5)
    return Vector((rr * math.cos(a), rr * math.sin(a), zz)), s, (1.0 if 0.45 < s < 0.75 else 0.1), v, 1.0 - 0.6 * abs(s - 0.5)
yuzey(8, 48, dg).kur("dagil")

disa_aktar(ID, dokular={"islak": islak_dokusu(64, 3.1)})
if "--onizle" in sys.argv:
    onizle_su(ID, "W", acilar=[("yan", (0, -30, 6.5), (0, 0, 6.5), 26.0), ("ust", (0, -0.01, 30), (0, 0, 0), 22.0),
                               ("omuz", (6, -16, 3), (0, 0, 5.5), 26.0)], gizle=("dil", "yut", "yagmur", "dagil"))
