# Doton: Ganseki Ame v2 (Doton rehberi kart 043, palet T): yukarı fırlatılıp hedefe yağan kayalar.
#   tas_kopuk0..1  çağıranın önünde zeminden sökülüp göğe fırlayan levha topak (alt yüzü koyu kök toprağı, üstü ışık alan kabuk)
#   tas_kaya0..2   yağan bloklar (~1 m, oyunda 0.7-1.4 ölçek): iki katmanlı kesit (ana gövde + kaymış üst tabaka), bir yanı
#                  taze kırık düz yüz; ağır, köşeli, birbirine benzemeyen üç blok
#   tas_kenar      her düşüşün krater ağzı: 6 kısa, dışa kalkık kabuk (yarıçap ~1)
#   tas_parca0..1  kırıntı
#   dokular: golge (düşen bloğun daralan gölgesi), catlak (krater yarığı)
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from d41_48_yardim import *   # noqa

ID = "iwao_ganseki_ame"
basla(43)
cikan = {}


def kes(pts, n, d):
    """n yönündeki d düzleminin ötesindeki noktaları düzleme indir (taze kırık düz yüz)"""
    out = []
    for p in pts:
        k = p.dot(n) - d
        out.append(p - n * k if k > 0 else p)
    return out


for v in range(3):
    random.seed(4300 + v * 11)
    sx, sy, sz = (0.55, 0.45, 0.42), (0.6, 0.4, 0.38), (0.48, 0.5, 0.45)
    rx, ry, rz = (sx, sy, sz)[v]
    ana = tas_noktalari(rx, ry, rz, n=14, puruz=0.2, tohum=4300 + v * 11)
    nk = Vector((random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(-0.3, 0.3))).normalized()
    ana = kes(ana, nk, rx * 0.55)
    af = lambda p, m, b: max(0.0, min(1.0, 0.5 + 0.5 * p.z / 0.5 + 0.1 * noise.noise(p * 3)))
    ps = [kaya("kg%d" % v, ana, pah=0.035, kok_z=-5, a_fn=af, birles=14.0, keskin=32.0)]
    # kaymış üst tabaka (katmanlı kesit: tortu kat çizgisi)
    ust = tas_noktalari(rx * 0.85, ry * 0.8, 0.14, n=10, puruz=0.15, tohum=4301 + v * 11)
    ox, oy = random.uniform(-0.1, 0.1), random.uniform(-0.1, 0.1)
    ust = [p + Vector((ox, oy, rz * 0.82)) for p in ust]
    ps.append(kaya("ku%d" % v, ust, pah=0.03, kok_z=-5, a_fn=af, birles=14.0, keskin=32.0))
    o = birlestir("tas_kaya%d" % v, ps)
    cikan[o.name] = ucgen_say(o)

# ---------------------------------------------------------------- sökülen levha topak: üstü kabuk, altı kök toprağı (R düşük = koyu)
for v in range(2):
    random.seed(4330 + v)
    pts = []
    for i in range(7):
        a = i / 7 * math.tau + random.uniform(-0.25, 0.25)
        r = random.uniform(0.45, 0.6) * (1.0 - 0.15 * v)
        pts.append(Vector((math.cos(a) * r, math.sin(a) * r * 0.85, random.uniform(0.05, 0.12))))
        pts.append(Vector((math.cos(a) * r * 0.7, math.sin(a) * r * 0.6, -random.uniform(0.3, 0.45))))
    pts.append(Vector((0, 0, -0.55)))
    o = kaya("tas_kopuk%d" % v, pts, pah=0.03, kok_z=-0.12, kok_bant=0.12, birles=12.0, keskin=30.0)
    cikan[o.name] = ucgen_say(o)

# ---------------------------------------------------------------- krater ağzı: 6 kısa dışa kalkık kabuk
random.seed(4340)
lv = []
for k in range(6):
    a = k / 6 * math.tau + random.uniform(-0.2, 0.2)
    d = Vector((math.cos(a), math.sin(a), 0))
    yan = Vector((-d.y, d.x, 0))
    c = d * random.uniform(0.85, 1.05)
    w = random.uniform(0.28, 0.36)
    eg = math.tan(math.radians(random.uniform(25, 40)))
    pts = []
    for j in range(5):
        b = j / 5 * math.tau + random.uniform(-0.3, 0.3)
        rr = random.uniform(0.7, 1.0)
        q0 = c + yan * math.cos(b) * w * rr + d * math.sin(b) * 0.22 * rr
        r_ = (q0 - c).dot(d)
        for t_ in (-0.06, 0.06):
            q = q0.copy()
            q.z = -r_ * eg + t_ + 0.04
            pts.append(q)
    lv.append(kaya("ke_%d" % k, pts, pah=0.02, kok_z=-0.04, kok_bant=0.12, birles=10.0, keskin=30.0))
o = birlestir("tas_kenar", lv)
cikan[o.name] = ucgen_say(o)
for v in range(2):
    o = kaya("tas_parca%d" % v, tas_noktalari(0.18 - v * 0.05, 0.14, 0.11, n=10, puruz=0.25, tohum=4350 + v), pah=0.015, kok_z=-5, birles=12.0)
    cikan[o.name] = ucgen_say(o)

print("UCGEN", cikan, "toplam", sum(cikan.values()))
disa_aktar(ID, {"golge": doku_leke(128, 43, sinir=0.82, renk=(0.06, 0.05, 0.05), alfa=0.55, kenar=0.0),
                "catlak": doku_catlak(256, 43, kol=7, ic=0.22, dal=1, kalin=0.035, halka=0.5)}, seviye=0)
if "--onizle" in sys.argv:
    for v in range(3):
        bpy.data.objects["tas_kaya%d" % v].location = (v * 1.6 - 1.6, 0, 0.45)
    for v in range(2):
        bpy.data.objects["tas_kopuk%d" % v].location = (v * 1.4 - 0.7, 2.2, 1.0)
    bpy.data.objects["tas_kenar"].location = (0, -2.6, 0)
    for v in range(2):
        bpy.data.objects["tas_parca%d" % v].location = (2.6 + v * 0.5, -2.6, 0.12)
    onizle_isikli(ID, "T", acilar=[
        ("on", (0, -12, 1.5), (0, 0, 0.6), 6.5),
        ("yan", (12, 0.3, 1.5), (0, 0, 0.6), 6.5),
        ("omuz", (-3.5, -7, 3.2), (0, 0, 0.5), -32),
        ("ust", (0, -0.2, 14), (0, 0, 0), 7.5)])
