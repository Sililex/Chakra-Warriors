# Doton: Iwa no Michi v2 (Doton rehberi kart 045, palet T): hedefe doğru sıra sıra açılan kaya dişleri.
#   tas_dis0..2  öne (+Y, hedefe) yatık kaya dişi: gömülü kalın kök bloğu + üstünde kaymış sivri kama (katmanlı kesit), boy 2 m
#                (oyunda 2.0 + k*0.1), taban ~0.9 m
#   tas_kama     son çıkışın iri kaması: geniş taban, yarık yüzlü, 2.6 m
#   tas_sirt     geride ufalanan kısa sırt (diş çökünce kalır, 1.4 m boy, 0.45 m yükseklik)
#   tas_parca0..1 kırıntı
#   dokular: hat (ön ayaktan ileri yürüyen kırık zemin hattı parçası; dikey = ileri), catlak (diş dibi)
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from d41_48_yardim import *   # noqa
from d41_48_yardim import _ciz

ID = "doton_iwa_no_michi"
basla(45)
cikan = {}


def dis(ad, tohum, boy=2.0, taban=0.45, egim=0.45, kalin=1.0):
    random.seed(tohum)
    af = lambda p, m, b: max(0.0, min(1.0, (p.z + 0.6) / (boy + 0.6)))
    ps = []
    # kök bloğu: gömülü etek + 0.9 m'ye dek kalın
    kb = []
    for z, s in ((-0.6, 1.0), (0.0, 0.97), (0.85, 0.8)):
        for i in range(6):
            a = i / 6 * math.tau + random.uniform(-0.2, 0.2) + 0.3
            r = taban * s * random.uniform(0.88, 1.08) * kalin
            kb.append(Vector((math.cos(a) * r, math.sin(a) * r * 0.85 + (z > 0.5) * egim * 0.25, z + random.uniform(-0.04, 0.04))))
    ps.append(kaya(ad + "_k", kb, pah=0.035, kok_z=-0.02, kok_bant=0.25, a_fn=af, birles=12.0, keskin=30.0))
    # kama: kökün üstünden öne yatık sivri uç (biraz kaymış: tortu çizgisi)
    km = []
    ox = random.uniform(-0.06, 0.06)
    for i in range(5):
        a = i / 5 * math.tau + random.uniform(-0.2, 0.2)
        r = taban * 0.78 * random.uniform(0.85, 1.05) * kalin
        km.append(Vector((math.cos(a) * r + ox, math.sin(a) * r * 0.8 + egim * 0.2, 0.75)))
    for i in range(3):
        a = i / 3 * math.tau + random.uniform(-0.3, 0.3)
        r = taban * 0.3 * kalin
        km.append(Vector((math.cos(a) * r + ox, math.sin(a) * r + egim * 0.7, boy * 0.72)))
    km.append(Vector((ox + random.uniform(-0.05, 0.05), egim, boy)))   # uç öne yatık
    ps.append(kaya(ad + "_u", km, pah=0.03, kok_z=-5, a_fn=af, birles=12.0, keskin=28.0))
    return birlestir(ad, ps)


for v in range(3):
    o = dis("tas_dis%d" % v, 4500 + v * 13, 2.0, 0.45 + v * 0.03, 0.4 + v * 0.08)
    cikan[o.name] = ucgen_say(o)
o = dis("tas_kama", 4560, 2.6, 0.7, 0.7, 1.0)
cikan[o.name] = ucgen_say(o)

# ---------------------------------------------------------------- geride kalan kısa sırt: Y boyunca üç alçak kırık blok
random.seed(4570)
ps = []
for k in range(3):
    c = Vector((random.uniform(-0.08, 0.08), -0.5 + k * 0.5, 0))
    h = random.uniform(0.3, 0.48)
    pts = []
    for i in range(5):
        a = i / 5 * math.tau + random.uniform(-0.3, 0.3)
        r = random.uniform(0.26, 0.34)
        pts.append(c + Vector((math.cos(a) * r, math.sin(a) * r, -0.3)))
        pts.append(c + Vector((math.cos(a) * r * 0.7, math.sin(a) * r * 0.75, h * random.uniform(0.7, 1.0))))
    ps.append(kaya("sr_%d" % k, pts, pah=0.025, kok_z=-0.02, kok_bant=0.15, birles=12.0, keskin=30.0))
o = birlestir("tas_sirt", ps)
cikan[o.name] = ucgen_say(o)
for v in range(2):
    o = kaya("tas_parca%d" % v, tas_noktalari(0.15 - v * 0.04, 0.12, 0.1, n=10, puruz=0.25, tohum=4580 + v), pah=0.015, kok_z=-5, birles=12.0)
    cikan[o.name] = ucgen_say(o)


def doku_hat(S, tohum):
    """dikey (ileri) kırık zemin hattı: ana kırık + iki yana kısa kollar; uçları dokunun kenarına değer (parçalar uç uca eklenir)"""
    random.seed(tohum)
    px = [0.0] * (S * S * 4)
    yol = []
    x = 0.0
    for i in range(9):
        yol.append(Vector((x, -1.0 + i * 0.25)))
        x = max(-0.25, min(0.25, x + random.uniform(-0.14, 0.14)))
    yol[-1].x = 0.0
    yol[0].x = 0.0
    hat = [(yol, 0.07)]
    for i in range(1, 8, 2):
        q = yol[i]
        s_ = random.choice((-1, 1))
        hat.append(([q, q + Vector((s_ * random.uniform(0.25, 0.45), random.uniform(-0.1, 0.15)))], 0.035))
    _ciz(px, S, hat, (0.1, 0.075, 0.06))
    return (S, px)


print("UCGEN", cikan, "toplam", sum(cikan.values()))
disa_aktar(ID, {"hat": doku_hat(128, 45), "catlak": doku_catlak(128, 45, kol=5, ic=0.2, dal=1, kalin=0.05)}, seviye=0)
if "--onizle" in sys.argv:
    for k in range(9):
        ad = "tas_dis%d" % (k % 3) if k < 8 else "tas_kama"
        src = bpy.data.objects[ad]
        ob = src if k < 3 or k == 8 else bpy.data.objects.new(ad + "_k%d" % k, src.data)
        if ob is not src:
            bpy.context.scene.collection.objects.link(ob)
        ob.location = (random.uniform(-0.2, 0.2), 2.0 + k * 1.6, 0)
        ob.scale = (1, 1, (2.0 + k * 0.1) / 2.0) if k < 8 else (1, 1, 1)
        ob.rotation_euler = (random.uniform(-0.2, 0.2), random.uniform(-0.2, 0.2), random.uniform(-0.3, 0.3))
    bpy.data.objects["tas_sirt"].location = (2.0, 4.0, 0)
    for v in range(2):
        bpy.data.objects["tas_parca%d" % v].location = (2.2 + v * 0.5, 7, 0.1)
    onizle_isikli(ID, "T", acilar=[
        ("yan", (16, 9, 1.8), (0, 9, 1.0), 17.0),
        ("on", (0, -6, 2.2), (0, 6, 1.0), -30),
        ("omuz", (-3, -2.5, 3.2), (0, 6, 0.8), -30),
        ("ust", (0, 9, 20), (0, 9.01, 0), 17.0)])
