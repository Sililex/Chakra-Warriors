# Raiton kart 013 · Shiden Kago (palet V): dört köşede dar ışık izi → gökten dört kol iner → aralarına yatay mor teller gerilir (merkez açık)
# → kapanışta teller içe bükülüp dipte söner. Taş sütunlu kafesle karışmaz: dikmeler de elektrik, kalın gövde yok.
# Parçalar: isaret (köşe izi, 0.6 m dik), kol0-1 (gökten inen 9 m, R=0 tepede), dikme (köşe direği 2 m, R=0 yerde),
# tel0-2 (2.26 m yatay, +Y), bukuk0-2 (aynı tel içe (-X) bükülmüş). Çıkış: godot/data/fx_shiden_kago.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r1120_yardim import *

basla(13)
rnd = random.Random(13)
L0 = 2.26

# köşe izi: zeminde üç kısa çentik + tek ince dik iz
y = YapA()
for k in range(3):
    a = k * math.tau / 3 + rnd.uniform(-0.3, 0.3)
    q = kirik_yol(Vector((0, 0, 0.03)), Vector((math.cos(a) * 0.35, math.sin(a) * 0.35, 0.03)), derin=2, sapma=0.25, rnd=rnd, duz=(1, 1, 0.1))
    kanal(y, q, 0.025, g=0.3, b=k / 3, sivri=0.6)
kanal(y, kirik_yol(Vector((0, 0, 0)), Vector((0.02, 0, 0.6)), derin=2, sapma=0.15, rnd=rnd), 0.022, g=0.8, b=0.5, sivri=0.5)
y.kur("isaret")

# gökten inen kol: tepe (R=0) → yer; dar, az çatallı
for k in range(2):
    r = random.Random(30 + k)
    y = YapA()
    ana = kirik_yol(Vector((r.uniform(-0.5, 0.5), r.uniform(-0.5, 0.5), 9.0)), Vector((0, 0, 0)), derin=5, sapma=0.08, rnd=r)
    kanal(y, ana, lambda u: 0.06 + 0.02 * u, g=1.0, b=0.2, sivri=0.0)
    dallar(y, ana, 4, 1.4, 0.022, r, g=0.0, b0=0.4, aci=35.0, u_ar=(0.1, 0.6), egim=lambda d: (d + Vector((0, 0, -0.5))).normalized())
    y.kur("kol%d" % k)

# köşe direği: yerden 2 m, ince, iki yanda tel bağlantısı için kısa diken
y = YapA()
ana = kirik_yol(Vector((0, 0, 0)), Vector((0, 0, 2.0)), derin=4, sapma=0.05, rnd=rnd)
kanal(y, ana, 0.045, g=1.0, b=0.3, sivri=0.1)
dallar(y, ana, 3, 0.35, 0.016, rnd, g=0.0, b0=0.6, aci=70.0, u_ar=(0.15, 0.85))
y.kur("dikme")


# tel: köşeden köşeye; hafif sarkma + yanal kırık; bukuk: aynı tel, ortası içe (-X) ~0.8 m bükülmüş ve aşağı sarkmış
def tel(ad, tohum, buk):
    r = random.Random(tohum)
    y = YapA()
    n = 17
    pts = []
    for i in range(n):
        u = i / (n - 1)
        s = math.sin(math.pi * u)
        p = Vector((0, u * L0, -0.06 * s))
        if buk:
            p += Vector((-0.85 * s ** 1.3, 0, -0.25 * s))
        if 0 < i < n - 1:
            p += Vector((r.uniform(-0.05, 0.05), 0, r.uniform(-0.06, 0.06)))
        pts.append(p)
    kanal(y, pts, 0.035, g=1.0, b=r.random(), sivri=0.0)
    # ikinci ince lif: ana telin çevresinde dolanır
    q = [p + Vector((0.05 * math.sin(i * 1.9 + tohum), 0, 0.06 * math.cos(i * 1.6 + tohum))) for i, p in enumerate(pts)]
    kanal(y, q, 0.014, g=0.0, b=r.random(), sivri=0.0)
    y.kur(ad)


for k in range(3):
    tel("tel%d" % k, 50 + k, False)
    tel("bukuk%d" % k, 50 + k, True)

disa_aktar("shiden_kago")
if "--onizle" in sys.argv:
    # kafes yerleşimi: köşeler (±0.8 ±0.8) * √2 yarıçap 1.6
    kose = [Vector((1.13, 1.13, 0)), Vector((-1.13, 1.13, 0)), Vector((-1.13, -1.13, 0)), Vector((1.13, -1.13, 0))]
    for i, p in enumerate(kose):
        kopya("dikme", tuple(p), yeni="dk%d" % i)
        kopya("isaret", tuple(p), yeni="is%d" % i)
    for i in range(4):
        a, b = kose[i], kose[(i + 1) % 4]
        aci = math.degrees(math.atan2(b.y - a.y, b.x - a.x)) - 90
        for h, z in enumerate((0.35, 1.0, 1.65)):
            kopya("tel%d" % h, (a.x, a.y, z), (0, 0, aci), yeni="t%d%d" % (i, h))
            kopya("bukuk%d" % h, (a.x + 6, a.y, z), (0, 0, aci), yeni="b%d%d" % (i, h))
    kopya("kol0", tuple(kose[0]), yeni="k0")
    for ad in ("isaret", "kol0", "kol1", "dikme", "tel0", "tel1", "tel2", "bukuk0", "bukuk1", "bukuk2"):
        bpy.data.objects[ad].hide_render = True
    onizle_r("shiden_kago", "V", acilar=[("capraz", (-6, -8, 5), (3, 0, 1.2), 11.0), ("ust", (3, 0, 20), (3, 0, 0), 11.0), ("yan", (0, -14, 3), (0, 0, 3), 10.0)])
