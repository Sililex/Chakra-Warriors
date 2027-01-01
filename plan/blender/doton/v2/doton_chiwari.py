# Doton: Chiwari v2 (Doton rehberi kart 046, palet T): önde kapanarak sıkıştıran derin yarık.
#   tas_yaka0..1  yarığın iki yakasındaki kalın zemin levhası: menteşe dış alt kenarda (x = 0), iç kenar +X'te (1.15 m);
#                 üç katlı kesit (üst kabuk / orta / kök), iç yüzde düşey tabakalar görünür (yarık duvarı)
#   tas_dolgu     kurtulmada yarığı geri dolduran alçak moloz şeridi (Y boyunca 2 m)
#   tas_parca0..1 kenardan içeri kayan taş / kırıntı
#   dokular: yarik (derin koyu yarık: ortası kara, kenara doğru tabaka bantları; Y = ileri), kesik (avuçtan koşan ince koyu kesik)
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from d41_48_yardim import *   # noqa
from d41_48_yardim import _ciz

ID = "doton_chiwari"
basla(46)
cikan = {}


def yaka(ad, tohum):
    random.seed(tohum)
    L = 0.95   # yarı boy (Y)
    W = 1.15   # en (X, içe)
    ps = []
    katlar = [(-0.6, -0.25, 1.0), (-0.25, 0.05, 0.98), (0.05, 0.22, 0.96)]   # (alt, üst, iç kenar oranı)
    for i, (z0, z1, ik) in enumerate(katlar):
        pts = []
        kx = random.uniform(-0.04, 0.04)
        for z in (z0, z1):
            for yv in (-L, -L * 0.3, L * 0.35, L):
                yy = yv * random.uniform(0.92, 1.0)
                pts.append(Vector((0.02 + random.uniform(-0.03, 0.03), yy, z)))   # dış (menteşe) kenar
                pts.append(Vector((W * ik + kx + random.uniform(-0.07, 0.07), yy * random.uniform(0.9, 1.0), z + random.uniform(-0.02, 0.02))))
        af = lambda p, m, b: max(0.0, min(1.0, 0.3 + 0.6 * (p.x / W)))
        ps.append(kaya("%s_%d" % (ad, i), pts, pah=0.03 if i == 2 else 0.025, kok_z=-0.3 if i == 0 else -5, kok_bant=0.2, a_fn=af, birles=8.0, keskin=26.0))
    return birlestir(ad, ps)


for v in range(2):
    o = yaka("tas_yaka%d" % v, 4600 + v * 9)
    cikan[o.name] = ucgen_say(o)

random.seed(4630)
ps = []
for k in range(4):
    c = Vector((random.uniform(-0.15, 0.15), -0.75 + k * 0.5, 0))
    ps.append(kaya("dl_%d" % k, [c + p for p in tas_noktalari(0.32, 0.3, 0.22, n=10, puruz=0.2, tohum=4631 + k, alt_duz=-0.05)],
                   pah=0.02, kok_z=-0.04, kok_bant=0.12, birles=12.0))
o = birlestir("tas_dolgu", ps)
cikan[o.name] = ucgen_say(o)
for v in range(2):
    o = kaya("tas_parca%d" % v, tas_noktalari(0.2 - v * 0.05, 0.16, 0.13, n=10, puruz=0.25, tohum=4640 + v), pah=0.016, kok_z=-5, birles=12.0)
    cikan[o.name] = ucgen_say(o)


def doku_yarik(S, tohum):
    """yarık (üstten): ortada kesik kenarlı kara çekirdek, iki yanda koyu kahve tabaka bantları (derinlik), kenar sınırı kırık.
    Y (dokunun dikeyi) = ileri; uçlar dokunun kenarına değer (segmentler uç uca)."""
    random.seed(tohum)
    px = [0.0] * (S * S * 4)
    t = random.uniform(0, 9)
    for yy in range(S):
        v = yy / S * 2 - 1
        orta = 0.06 * math.sin(v * 3.1 + t) + 0.03 * math.sin(v * 9 + t * 2)
        g0 = 0.17 + 0.05 * noise.noise(Vector((v * 3, t, 0.5)))
        g1 = 0.36 + 0.06 * noise.noise(Vector((v * 2.5, t, 1.7)))
        g2 = 0.5 + 0.06 * noise.noise(Vector((v * 4, t, 3.1)))
        for xx in range(S):
            x = xx / S * 2 - 1
            d = abs(x - orta)
            i4 = (yy * S + xx) * 4
            if d < g0:
                px[i4:i4 + 4] = [0.03, 0.025, 0.022, 0.97]
            elif d < g1:
                ton = 0.13 if (int((d - g0) / 0.05) % 2 == 0) else 0.17   # düşey tabakalar (üstten bantlı görünür)
                px[i4:i4 + 4] = [ton * 1.2, ton * 0.9, ton * 0.72, 0.95]
            elif d < g2:
                px[i4:i4 + 4] = [0.28, 0.2, 0.15, 0.75]
    return (S, px)


def doku_kesik(S, tohum):
    random.seed(tohum)
    px = [0.0] * (S * S * 4)
    yol = []
    x = 0.0
    for i in range(9):
        yol.append(Vector((x, -1.0 + i * 0.25)))
        x = max(-0.15, min(0.15, x + random.uniform(-0.1, 0.1)))
    yol[0].x = yol[-1].x = 0.0
    _ciz(px, S, [(yol, 0.09)], (0.07, 0.055, 0.045))
    return (S, px)


print("UCGEN", cikan, "toplam", sum(cikan.values()))
disa_aktar(ID, {"yarik": doku_yarik(128, 46), "kesik": doku_kesik(128, 47)}, seviye=0)
if "--onizle" in sys.argv:
    import mathutils
    # iki yaka levhası yarığa doğru kalkmış (iç kenar yukarı 32°), aralarında dolgu
    for v, s in ((0, -1), (1, 1)):
        ob = bpy.data.objects["tas_yaka%d" % v]
        ob.location = (-s * (1.05 + 0.575), 0, 0)
        ob.rotation_euler = mathutils.Euler((0, math.radians(-32) if s > 0 else math.radians(-32), 0 if s > 0 else math.pi))
    bpy.data.objects["tas_dolgu"].location = (0, 3, 0)
    for v in range(2):
        bpy.data.objects["tas_parca%d" % v].location = (2.5 + v * 0.5, 3, 0.12)
    onizle_isikli(ID, "T", acilar=[
        ("on", (0, -10, 1.6), (0, 0, 0.3), 5.5),
        ("yan", (10, 0.3, 1.6), (0, 0, 0.3), 5.5),
        ("omuz", (-2.5, -6, 3.2), (0, 0.5, 0), -30),
        ("ust", (0, 0.5, 12), (0, 0.51, 0), 7.0)])
