# Raiton kart 018 · Girochin Doroppu (palet A): yüksekten inen yıldırım baltası tekme. Elektrik baldırın arkasından taşar, topuk tepe noktasını
# geçince uzun bir yayla aşağı iner; topuk altında yatay basınç diski ve kısa toz; yerde yarık kalır.
# Parçalar: baldir (diz → topuk arkasından taşan yaylar, 0.45 m, +Y), yay (7 m yükseklikten öne kavisli iniş izi, kök tepede),
# disk (yatay basınç diski, yarıçap 1), sert_yarik (yıldız yarık, ışık alır), tas0-2 (pahlı kırıntı), toz0-1 (opak toz kabarığı). Çıkış: fx_girochin_doroppu.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r1120_yardim import *

basla(18)
rnd = random.Random(18)

# baldır: kemik ekseni boyunca 4 yay; arka tarafa (-Z model) taşar, uçta topuktan sarkar
y = YapA()
for k in range(4):
    o = Vector((rnd.uniform(-0.05, 0.05), 0, -0.05 - 0.03 * k))
    q = kirik_yol(o, Vector((rnd.uniform(-0.06, 0.06), 0.45 + 0.08 * k, -0.18 - 0.06 * k)), derin=3, sapma=0.2, rnd=rnd)
    kanal(y, q, 0.026 if k % 2 == 0 else 0.015, g=1.0 if k % 2 == 0 else 0.0, b=k / 4, sivri=0.5)
y.kur("baldir")

# iniş yayı: tepede (0, -1.2, 7) → yere (0, 0, 0); öne doğru kavis (balta savuruşu), kök tepede
y = YapA()
pts = []
for i in range(25):
    u = i / 24
    a = math.pi * 0.5 * u
    pts.append(Vector((0, -2.4 + 2.4 * math.sin(a) + 0.5 * math.sin(math.pi * u), 7.0 * math.cos(a))))
pts = [p + Vector((rnd.uniform(-0.04, 0.04), rnd.uniform(-0.03, 0.03), 0)) for p in pts]
kanal(y, pts, lambda u: 0.03 + 0.06 * u, g=1.0, b=0.2, sivri=0.0)
q = [p + Vector((0.12 * math.sin(i * 1.3), -0.08, 0.05 * math.cos(i * 1.7))) for i, p in enumerate(pts)]
kanal(y, q, 0.015, g=0.0, b=0.6, sivri=0.0)
y.kur("yay")

# basınç diski: yatay kırık halka (r 1) + içte ikinci küçük halka + dışa 10 diken
y = YapA()
for rr, w, g in ((1.0, 0.05, 1.0), (0.55, 0.03, 0.4)):
    n = 37
    pts = [Vector((math.cos(i / (n - 1) * math.tau) * rr * (1 + rnd.uniform(-0.06, 0.06)), math.sin(i / (n - 1) * math.tau) * rr * (1 + rnd.uniform(-0.06, 0.06)), 0.08 + rnd.uniform(-0.03, 0.03))) for i in range(n)]
    pts[-1] = pts[0].copy()
    kanal(y, pts, w, g=g, b=rr, sivri=0.0)
for k in range(10):
    a = k * math.tau / 10 + rnd.uniform(-0.2, 0.2)
    p0 = Vector((math.cos(a), math.sin(a), 0.08))
    kanal(y, kirik_yol(p0, p0 * 1.5 + Vector((0, 0, 0.05)), derin=2, sapma=0.2, rnd=rnd, duz=(1, 1, 0.2)), 0.02, g=0.0, b=0.5, r0=0.5, r1=1.0, sivri=0.6)
y.kur("disk")

# yıldız yarık: 7 kol, ortada çukur (koyu)
kollar = []
for k in range(7):
    a = k * math.tau / 7 + rnd.uniform(-0.25, 0.25)
    L = rnd.uniform(1.6, 2.8)
    pts = kirik_yol(Vector((0, 0, 0)), Vector((math.cos(a) * L, math.sin(a) * L, 0)), derin=3, sapma=0.16, rnd=rnd, duz=(1, 1, 0))
    kollar.append(DO.serit("sert_yarik_%d" % k, pts, lambda u: 0.3 * (1 - u) + 0.05, R=0.04, G=0.3, B=0.5, A=lambda u: 0.3 + 0.6 * u, kal=0.03, yuk=0.01))
bpy.ops.object.select_all(action='DESELECT')
for o in kollar:
    o.select_set(True)
bpy.context.view_layer.objects.active = kollar[0]
bpy.ops.object.join()
kollar[0].name = "sert_yarik"
kollar[0]["sert"] = 1

for k in range(3):
    s = 0.14 + 0.06 * k
    DO.kaya("tas%d" % k, DO.elips_nokta(8, s * 1.3, s, s * 0.8, tohum=3 + k * 1.7, puruz=0.25), pah=0.025, R=0.5, A=1.0, B=0.3, birlestir=14.0)


def toz(ad, tohum):
    def fn(u, v):
        a = u * math.tau
        th = v * math.pi * 0.55
        d = Vector((math.cos(a) * math.sin(th), math.sin(a) * math.sin(th), math.cos(th)))
        k = 1.0 + 0.22 * noise.noise(d * 2.4 + Vector((tohum, 0, 0))) + 0.12 * math.sin(a * 4 + tohum)
        p = Vector((d.x * 0.6, d.y * 0.6, d.z * 0.4)) * k
        p.z = max(0.0, p.z)
        return p

    def renk(u, v, p):
        h = min(1.0, p.z / 0.42)
        return (0.05 if h < 0.15 else 0.6, 0.75 if h > 0.65 else 0.3, 0.5, 0.3 + 0.65 * (0.5 + 0.5 * noise.noise(p * 3.0 + Vector((tohum, 1, 0)))))
    return DO.izgara_yuzey(ad, 12, 6, fn, renk)


toz("toz0", 0.9)
toz("toz1", 3.1)

disa_aktar("girochin_doroppu")
if "--onizle" in sys.argv:
    bpy.data.objects["baldir"].location = (-3, 0, 1.0)
    bpy.data.objects["yay"].location = (0, 0, 0)
    bpy.data.objects["disk"].location = (0, 0, 0)
    for k in range(3):
        bpy.data.objects["tas%d" % k].location = (1.6 + k * 0.5, -1.5, 0.15)
    bpy.data.objects["toz0"].location = (-1.4, -0.9, 0)
    bpy.data.objects["toz1"].location = (1.2, 0.9, 0)
    onizle_r("girochin_doroppu", "A", kati={"sert_yarik": ["4A4550", "2A2730", "141218"], "tas": "dT", "toz": ["C9AE8A", "9C8466", "5E4E3E"]},
             acilar=[("yan", (12, 0, 3.5), (0, 0, 3.5), 9.0), ("capraz", (-6, -7, 5), (0, 0, 0.5), 7.0)], gece=False)
