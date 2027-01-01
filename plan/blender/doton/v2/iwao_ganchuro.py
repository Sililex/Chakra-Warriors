# Doton: Ganchūrō no Jutsu v2 (Doton rehberi kart 041, palet S): çubukları ayrı kaya kafesi.
# Hedef çevresinde 6 ayrı kaya sütunu (3 çeşit): üst üste üç kat (her kat bir öncekinden ince, katlar arası yatay tortu
# çıkıntısı), geniş pahlı düz yüzler, kırık eğik tepe. Sütun tepeleri arasına kilit takozları çakılır (aralık çıkış gibi
# okunmasın); her sütunun dibinde kalkık zemin kabuğu halkası. Kırılma kırıntıları + taban çatlak dokusu.
# Çıkış: godot/data/fx_iwao_ganchuro.bin   (Blender +Z yukarı, sütun tabanı z = 0 zemin çizgisi, -0.7'ye dek gömülü etek)
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from d41_48_yardim import *   # noqa

ID = "iwao_ganchuro"
basla(41)
H = 4.0   # eski sütun boyu (oyundaki 4 m)


def halka(n, rx, z, duz=0.12, don=0.0, ox=0.0, oy=0.0, zf=None):
    out = []
    for i in range(n):
        a = i / n * math.tau + don + random.uniform(-0.18, 0.18)
        k = 1 + random.uniform(-duz, duz)
        p = Vector((math.cos(a) * rx * k + ox, math.sin(a) * rx * k * 0.92 + oy, z))
        if zf:
            p.z = zf(p)
        out.append(p)
    return out


def sutun(ad, tohum):
    random.seed(tohum)
    a_fn = lambda p, m, b: max(0.0, min(1.0, (p.z + 0.7) / (H + 0.7)))   # dipten çözülür (dipten kırılma)
    parcalar = []
    # kat 0: gömülü etekten 1.5 m'ye (en kalın)
    ox, oy = random.uniform(-0.03, 0.03), random.uniform(-0.03, 0.03)
    p0 = halka(7, 0.5, -0.7, don=0.2) + halka(7, 0.47, 0.6, 0.1, 0.25) + halka(7, 0.44, 1.55, 0.1, 0.3, ox, oy)
    parcalar.append(kaya(ad + "_0", p0, pah=0.045, kok_z=-0.02, kok_bant=0.3, a_fn=a_fn, birles=10.0, keskin=32.0))
    # kat 1: 1.5 - 2.95 (biraz içe, hafif kayık)
    ox2, oy2 = ox + random.uniform(-0.05, 0.05), oy + random.uniform(-0.05, 0.05)
    p1 = halka(6, 0.4, 1.5, 0.1, 0.5, ox2, oy2) + halka(6, 0.37, 2.95, 0.1, 0.55, ox2, oy2)
    parcalar.append(kaya(ad + "_1", p1, pah=0.04, kok_z=-5, a_fn=a_fn, birles=10.0, keskin=32.0))
    # kat 2: 2.9 - kırık eğik tepe (3.7 .. 4.05)
    ox3, oy3 = ox2 + random.uniform(-0.04, 0.04), oy2 + random.uniform(-0.04, 0.04)
    egim = random.uniform(0.35, 0.55)
    tepe = lambda p: H - 0.12 + (p.x - ox3) * egim + random.uniform(-0.05, 0.05)
    p2 = halka(6, 0.33, 2.9, 0.1, 0.1, ox3, oy3) + halka(6, 0.28, 0, 0.12, 0.15, ox3, oy3, zf=tepe)
    p2.append(Vector((ox3 - 0.05, oy3 + 0.02, H + 0.02)))   # kırık tepenin ikinci düzlemi
    parcalar.append(kaya(ad + "_2", p2, pah=0.035, kok_z=-5, a_fn=a_fn, birles=12.0, keskin=30.0))
    return birlestir(ad, parcalar)


cikan = {}
for v in range(3):
    o = sutun("tas_sutun%d" % v, 410 + v * 7)
    cikan[o.name] = ucgen_say(o)

# ---------------------------------------------------------------- kilit takozu (iki komşu sütun tepesi arası; X boyunca 0.95 m, uçları sivrilen)
random.seed(4150)
pk = []
for sx in (-1, 1):   # uçlar: sütunlara gömülen dar ağız
    for z in (-0.16, 0.16):
        for yv in (-0.13, 0.13):
            pk.append(Vector((sx * random.uniform(0.5, 0.56), yv * random.uniform(0.7, 0.95), z * random.uniform(0.7, 0.9))))
for xv in (-0.22, 0.2):   # ortası kalın kama (aşağı sarkık göbek)
    for z in (-0.3, 0.24):
        for yv in (-0.21, 0.21):
            pk.append(Vector((xv + random.uniform(-0.05, 0.05), yv * random.uniform(0.9, 1.1), z * random.uniform(0.9, 1.1))))
o = kaya("tas_kilit", pk, pah=0.03, kok_z=-5, birles=10.0, keskin=30.0)
cikan[o.name] = ucgen_say(o)

# ---------------------------------------------------------------- taban kabuğu: sütun dibinde 5 kalkık zemin levhası (dışa yatık), yarıçap ~0.6
random.seed(4160)
lv = []
for k in range(5):
    a = k / 5 * math.tau + random.uniform(-0.2, 0.2)
    d = Vector((math.cos(a), math.sin(a), 0))
    yan = Vector((-d.y, d.x, 0))
    c = d * random.uniform(0.6, 0.72)
    w = random.uniform(0.2, 0.28)
    eg = random.uniform(0.35, 0.6)   # dışa yatık (iç kenar yukarı)
    pts = []
    for j in range(5):   # düzensiz beşgen kırık kabuk (kare karo değil)
        b = j / 5 * math.tau + random.uniform(-0.3, 0.3)
        rr = random.uniform(0.6, 1.0)
        q0 = c + yan * math.cos(b) * w * rr + d * math.sin(b) * 0.17 * rr
        r_ = (q0 - c).dot(d)
        for t_ in (-0.045, 0.045):
            q = q0.copy()
            q.z = -r_ * eg + t_ + 0.02
            pts.append(q)
    lv.append(kaya("tas_taban_%d" % k, pts, pah=0.02, kok_z=-0.08, kok_bant=0.12, birles=10.0, keskin=30.0))
o = birlestir("tas_taban", lv)
cikan[o.name] = ucgen_say(o)

# ---------------------------------------------------------------- kırılma kırıntıları (2 çeşit)
for v in range(2):
    o = kaya("tas_parca%d" % v, tas_noktalari(0.16 - v * 0.04, 0.12, 0.1, n=10, puruz=0.25, tohum=4170 + v), pah=0.015, kok_z=-5, birles=12.0)
    cikan[o.name] = ucgen_say(o)

print("UCGEN", cikan, "toplam", sum(cikan.values()))
disa_aktar(ID, {"catlak": doku_catlak(256, 41, kol=6, ic=0.18, dal=2, kalin=0.03, halka=0.42)}, seviye=0)
if "--onizle" in sys.argv:
    # 6 sütun kafes düzeninde (yarıçap 1.6, tepeler içe 0.1 rad), aralarında kilitler
    for k in range(6):
        a = k * math.tau / 6
        ad = "tas_sutun%d" % (k % 3)
        src = bpy.data.objects[ad]
        ob = src if k < 3 else bpy.data.objects.new(ad + "_k%d" % k, src.data)
        if k >= 3:
            bpy.context.scene.collection.objects.link(ob)
        ob.location = (math.cos(a) * 1.6, math.sin(a) * 1.6, 0)
        ob.rotation_euler = (0, 0, 0)
        ob.rotation_mode = 'QUATERNION'
        ic = Vector((-math.cos(a), -math.sin(a), 0))
        ob.rotation_quaternion = Vector((0, 0, 1)).rotation_difference((Vector((0, 0, 1)) + ic * 0.1).normalized())
        tb = bpy.data.objects["tas_taban"] if k == 0 else bpy.data.objects.new("tb%d" % k, bpy.data.objects["tas_taban"].data)
        if k > 0:
            bpy.context.scene.collection.objects.link(tb)
        tb.location = ob.location
        a2 = (k + 0.5) * math.tau / 6
        kl = bpy.data.objects["tas_kilit"] if k == 0 else bpy.data.objects.new("kl%d" % k, bpy.data.objects["tas_kilit"].data)
        if k > 0:
            bpy.context.scene.collection.objects.link(kl)
        r_ = (1.6 - 0.33) * math.cos(math.pi / 6)
        kl.location = (math.cos(a2) * r_, math.sin(a2) * r_, 3.3)
        kl.rotation_euler = (0, 0, a2 + math.pi / 2)
    for k in range(2):
        bpy.data.objects["tas_parca%d" % k].location = (3.2 + k * 0.6, -2.5, 0.1)
    onizle_isikli(ID, "S", acilar=[
        ("on", (0, -14, 2.2), (0, 0, 2.0), 7.0),
        ("yan", (14, 0.5, 2.2), (0, 0, 2.0), 7.0),
        ("omuz", (-3.5, -9, 3.0), (0, 0, 1.6), -35),
        ("ust", (0, -0.3, 16), (0, 0, 0), 7.5)])
