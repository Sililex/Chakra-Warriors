# Doton: Iwagakure no Jutsu v2 (Doton rehberi kart 035, palet Y): kaya yüzeyine karışan silüet.
# İki yarım kaya kütlesi (sol / sağ), her biri boy boyunca yatay tortu katmanlarından (taş damarları gövde boyunca, her katın kırık
# sırtı ışık alır); menteşe ARKADA: yarımlar arkadan öne kapanır, ön kenarlar en son buluşur → tek doğal kaya çıkıntısı (~1.8 x 1.5 x 2.5 m).
# Çıkışta dış yüzden aşağı kayan ince kabuk levhaları (3 çeşit) + tabanda iki küçük taş. Çözülme sırası (A) tepeden aşağı.
# Eksen: Blender +Y = atanın önü (Godot -Z), menteşe noktası (0, -0.72, 0). Çıkış: godot/data/fx_doton_iwagakure_no_jutsu.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from d33_40_yardim import *

basla(35)
ID = "doton_iwagakure_no_jutsu"
H = 2.5
toplam = 0
A_yuk = lambda p, m, b: 1.0 - 0.85 * max(0.0, min(1.0, p.z / (H + 0.1))) + 0.04 * noise.noise(p * 2.0)


def katman_noktalari(s, z0, z1, rx, ry, kay, n=7):
    """s: -1 sol / +1 sağ; yarım elips (arka → yan → ön), orta çizgide düz yüz (iki yarım bitişir)"""
    pts = []
    for z, k in ((z0, 1.0), (z1, 0.94)):
        for i in range(n + 1):
            a = -math.pi / 2 + math.pi * i / n
            r = 1.0 + random.uniform(-0.07, 0.05)
            x = s * (math.cos(a) * rx * k * r)
            y = math.sin(a) * ry * k * r + kay
            if i in (0, n):
                x = 0.0
            pts.append(Vector((x, y, z + random.uniform(-0.03, 0.03) * (1 if z > 0.05 else 0))))
    return pts


for s, ad in ((-1, "sol"), (1, "sag")):
    random.seed(350 + (s > 0))
    parcalar = []
    zs = [-0.35, 0.55, 1.05, 1.75, 2.15, H]
    yas = [0.0, 0.08, -0.04, 0.1, -0.06]          # katlar dışa / içe taşar (düzensiz tortu, düz kule değil)
    for i in range(len(zs) - 1):
        u = i / (len(zs) - 2)
        rx = 0.95 * (1.0 - 0.45 * u ** 1.8) + yas[i] + random.uniform(-0.04, 0.04)
        ry = 0.8 * (1.0 - 0.4 * u ** 1.5) + yas[i] * 0.6 + random.uniform(-0.03, 0.03)
        kay = -0.18 * u + random.uniform(-0.05, 0.05)                          # bütün kütle arkaya yatık
        pts = katman_noktalari(s, zs[i], zs[i + 1], rx, ry, kay, n=6)
        r_fn = (lambda p: 0.05 + 0.95 * max(0.0, min(1.0, (p.z + 0.1) / 0.25))) if i == 0 else None
        parcalar.append(kaya("tas_%s_%d" % (ad, i), pts, pah=0.045, r_fn=r_fn, a_fn=A_yuk, keskin=48.0, birles=18.0, evre=i * 0.1))
    ob = birlestir("tas_yarim_" + ad, parcalar)
    toplam += ucgen_say(ob)

# ---------------------------------------------------------------- ince kabuk levhaları (dış yüzden aşağı kayar): ~0.5 x 0.6 x 0.06, hafif kavisli
for v in range(3):
    random.seed(3520 + v)
    pts = []
    w, h = random.uniform(0.38, 0.55), random.uniform(0.45, 0.7)
    for i in range(5):
        x = (-0.5 + i / 4) * w
        bk = 0.06 * (1 - (2 * i / 4 - 1) ** 2)   # kavis
        for z in (0.0, h * random.uniform(0.75, 1.0) * (1 - 0.3 * abs(2 * i / 4 - 1))):
            pts.append(Vector((x, bk, z)))
            pts.append(Vector((x, bk - 0.055, z)))
    toplam += ucgen_say(kaya("tas_kabuk%d" % v, pts, pah=0.012, a_fn=lambda p, m, b: 0.3 + 0.7 * p.z / 0.7, keskin=25.0))

# ---------------------------------------------------------------- tabanda küçük taşlar (yarı gömülü)
for v in range(2):
    random.seed(3530 + v)
    pts = tas_noktalari(0.22, 0.18, 0.16, n=9, puruz=0.2)
    toplam += ucgen_say(kaya("tas_kucuk%d" % v, pts, pah=0.015, kok_z=-0.05, kok_bant=0.1))

print("TOPLAM UCGEN", toplam)
disa_aktar(ID)
if "--onizle" in sys.argv:
    yer = {"tas_kabuk0": (2.3, 0, 0.4), "tas_kabuk1": (2.9, 0, 0.4), "tas_kabuk2": (3.5, 0, 0.4),
           "tas_kucuk0": (1.0, 0.6, 0.0), "tas_kucuk1": (-1.0, -0.4, 0.0)}
    onizle_isikli(ID, "Y", yer, [("on", (0.6, 7, 1.4), (0.6, 0, 1.2), 5.0), ("yan", (7, 0, 1.4), (0, 0, 1.2), 5.0),
                                 ("ust", (0.6, 0, 8), (0.6, 0, 0), 5.0), ("omuz", (1.5, -4.5, 2.6), (0.3, 0, 1.2), -30)])
    # açık hâl (yarımlar arkadaki menteşeden 70° açılmış)
    for ad, s in (("tas_yarim_sol", -1), ("tas_yarim_sag", 1)):
        o = bpy.data.objects[ad]
        o.matrix_world = Matrix.Translation((0, -0.72, 0)) @ Matrix.Rotation(math.radians(-70 * s), 4, 'Z') @ Matrix.Translation((0, 0.72, 0))
    onizle_isikli(ID, "Y", {}, [("acik_ust", (0, 0, 8), (0, 0, 0), 5.0)], zemin=False)
