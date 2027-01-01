# Earth Release: Rock Shelter v2 (Doton rehberi kart 040, palet S): dostların üstünü örten dışbükey taş sığınak.
# Parçalar (Blender: +Z yukarı; her levha / ayak kendi menteşesinde, oyunda 8 dilimin 7'sine dizilir, arka dilim açık kalır):
#   tas_ayak0..2  : dış çemberde alçak destek ayakları (r 2.6), tabanı gömülü koyu kök
#   tas_levha0..2 : geniş eğik levha; menteşe dış alt kenarda (0,0,0), +Y dışarı, levha içeri ve yukarı uzanır (r 2.6 → 0.9, z 0 → 2.25);
#                   iki dışbükey kuşaktan (alt / üst), iç yüz sakin toprak rengi (kök bandı yalnız tabanda)
#   tas_kilit     : tepede levhaları birleştiren kilit taşı
#   tas_kiymik0..1: dış vuruşta dışarı düşen kıymıklar
# Çıkış: godot/data/fx_earth_release_rock_shelter.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from d33_40_yardim import *

basla(40)
ID = "earth_release_rock_shelter"
R0 = 2.6
YARI = math.radians(21.5)   # dilim yarı açısı (45° dilim, ince derz)
toplam = 0


def kus(ra, za, rb, zb, kal, kay_a=0.0, kay_b=0.0):
    """dilim kuşağı: dış yüz (ra,za)-(rb,zb), iç yüz kal kadar içeride; menteşe koordinatında (y = r - R0)"""
    pts = []
    for r, z, kk in ((ra, za, kay_a), (rb, zb, kay_b)):
        for s in (-1, 1):
            w = r * math.tan(YARI) * random.uniform(0.92, 1.0)
            pts.append(Vector((s * w + kk, r - R0, z)))
            ri = r - kal
            wi = ri * math.tan(YARI) * random.uniform(0.9, 1.0)
            pts.append(Vector((s * wi + kk, ri - R0 - 0.05, z - kal * 0.45)))
    return pts


# ---------------------------------------------------------------- levhalar (3 çeşit)
for v in range(3):
    random.seed(400 + v)
    p1 = kus(R0, 0.0, 2.32 + random.uniform(-0.05, 0.05), 1.25, 0.36)
    p2 = kus(2.36, 1.18, 0.95 + random.uniform(-0.08, 0.05), 2.22 + random.uniform(-0.05, 0.05), 0.32, 0.0, random.uniform(-0.06, 0.06))
    # iç yüz sakin: R kök bandı yalnız en altta
    rf = lambda p: 0.05 + 0.95 * max(0.0, min(1.0, (p.z + 0.02) / 0.22))
    a1 = kaya("tas_lv%d_a" % v, p1, pah=0.04, r_fn=rf, keskin=30.0, a_fn=lambda p, m, b: 0.6 + 0.4 * min(1.0, p.z / 2.2))
    a2 = kaya("tas_lv%d_b" % v, p2, pah=0.04, keskin=30.0, a_fn=lambda p, m, b: 0.3 + 0.4 * min(1.0, p.z / 2.2))
    toplam += ucgen_say(birlestir("tas_levha%d" % v, [a1, a2]))

# ---------------------------------------------------------------- destek ayakları (0.6 x 0.5 x 0.55, menteşe tabanın ortası)
for v in range(3):
    random.seed(410 + v)
    pts = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            pts.append(Vector((sx * 0.32 * random.uniform(0.85, 1.1), sy * 0.28 * random.uniform(0.85, 1.1) + 0.12, -0.3)))
            pts.append(Vector((sx * 0.26 * random.uniform(0.8, 1.0), sy * 0.2 * random.uniform(0.8, 1.0) + 0.1 + 0.06 * sy, 0.42 + random.uniform(-0.06, 0.08))))
    pts.append(Vector((random.uniform(-0.1, 0.1), 0.25, 0.5)))
    toplam += ucgen_say(kaya("tas_ayak%d" % v, pts, pah=0.035, kok_z=-0.08, kok_bant=0.12, keskin=30.0))

# ---------------------------------------------------------------- kilit taşı: tepe (z 2.05-2.55), yedigen, alt yüzü levhaların içine oturur
random.seed(420)
pts = []
for i in range(7):
    a = i / 7 * math.tau + random.uniform(-0.15, 0.15)
    pts.append(Vector((math.cos(a) * 1.05, math.sin(a) * 1.05, 2.08 + random.uniform(-0.03, 0.03))))
    pts.append(Vector((math.cos(a) * 0.78, math.sin(a) * 0.78, 2.42 + random.uniform(-0.04, 0.04))))
pts.append(Vector((0.05, -0.04, 2.56)))
toplam += ucgen_say(kaya("tas_kilit", pts, pah=0.04, keskin=28.0))

for v in range(2):
    random.seed(430 + v)
    toplam += ucgen_say(kaya("tas_kiymik%d" % v, tas_noktalari(0.13, 0.08, 0.05, n=8, puruz=0.3), pah=0.01))

print("TOPLAM UCGEN", toplam)
disa_aktar(ID)
if "--onizle" in sys.argv:
    # oyundaki gibi diz: 8 dilimin 7'si (arka = -Y açık), ayaklar levha aralarında
    for ob in list(bpy.context.scene.objects):
        if ob.name.startswith("tas_levha"):
            ob.hide_render = True
    for i in range(8):
        a = i / 8 * math.tau
        if i == 4:
            continue
        for src, rad, ad in ((bpy.data.objects["tas_levha%d" % (i % 3)], 0.0, "L%d" % i),):
            o = src.copy(); o.data = src.data; o.hide_render = False
            bpy.context.scene.collection.objects.link(o)
            o.matrix_world = Matrix.Rotation(a, 4, 'Z') @ Matrix.Translation((0, R0, 0))
        ay = bpy.data.objects["tas_ayak%d" % (i % 3)].copy()
        bpy.context.scene.collection.objects.link(ay)
        aa = a + math.pi / 8
        ay.matrix_world = Matrix.Rotation(aa, 4, 'Z') @ Matrix.Translation((0, R0 + 0.05, 0))
    for n in ("tas_ayak0", "tas_ayak1", "tas_ayak2"):
        bpy.data.objects[n].hide_render = True
    yer = {"tas_kiymik0": (4.0, 0, 0.1), "tas_kiymik1": (4.3, 0.3, 0.1)}
    onizle_isikli(ID, "S", yer, [("on", (0, 9, 2.0), (0, 0, 1.0), 7.5), ("yan", (9, 0, 2.0), (0, 0, 1.0), 7.5),
                                 ("ust", (0, -0.01, 10), (0, 0, 0), 7.5), ("arka_omuz", (1.5, -7.5, 3.4), (0, 0, 1.0), -28)])
