# Raiton kart 015 · Iwa Nadare (palet G + kaya T): ince elektrik yamaca koşar → kopma noktası çatlar → iri kırıklar eğim aşağı yuvarlanır,
# yanlarında toz sırtları; alt kenarlarıyla yere çarpıp küçük parçalara ayrılır.
# Parçalar: dalga0-1 (4 m zemine yatık çok telli koşu, +Y), kopus (kopma noktasında kısa yaylar), sert_catlak (kopma çatlağı, ışık alır),
# kaya0-2 (Ø ~1 m pahlı iri kırık; geniş temiz düzlemler), tel (kayaya yapışık ince yay), kirik0-2 (küçük parça), toz0-1 (opak toz sırtı).
# Çıkış: godot/data/fx_iwa_nadare.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r1120_yardim import *

basla(15)
rnd = random.Random(15)

# ---------------------------------------------------------------- 1) yamaca koşan dalga: 3 ince, birbirine dolanan tel (biri ana)
for k in range(2):
    r = random.Random(10 + k)
    y = YapA()
    for j in range(3):
        o = Vector((r.uniform(-0.25, 0.25), 0, 0))
        q = kirik_yol(Vector((0, 0, 0.12)) + o, Vector((0, 4.0, 0.12)) + o * 0.5, derin=4, sapma=0.1, rnd=r, duz=(1, 1, 0.25))
        kanal(y, q, 0.045 if j == 0 else 0.02, g=1.0 if j == 0 else 0.0, b=j / 3, sivri=0.0)
        if j == 0:
            dallar(y, q, 2, 0.6, 0.016, r, g=0.0, b0=0.5, aci=50.0, yukari=(0, 0, 1), derin=2,
                   egim=lambda d: Vector((d.x, d.y, d.z * 0.2 + 0.05)).normalized())
    y.kur("dalga%d" % k)

# ---------------------------------------------------------------- 2) kopma noktası: yukarı ve yana kısa yaylar
y = YapA()
for k in range(7):
    a = k * math.tau / 7 + rnd.uniform(-0.3, 0.3)
    uc = Vector((math.cos(a) * rnd.uniform(0.6, 1.3), math.sin(a) * rnd.uniform(0.6, 1.3), rnd.uniform(0.2, 1.4)))
    kanal(y, kirik_yol(Vector((0, 0, 0.1)), uc, derin=3, sapma=0.25, rnd=rnd), 0.04 if k % 2 == 0 else 0.02, g=1.0 if k % 2 == 0 else 0.0, b=k / 7, sivri=0.5)
y.kur("kopus")

# kopma çatlağı: merkezden 6 kırık kol (zemine yatık koyu yarık)
yol_say = 0
for k in range(6):
    a = k * math.tau / 6 + rnd.uniform(-0.25, 0.25)
    L = rnd.uniform(1.4, 2.4)
    pts = kirik_yol(Vector((0, 0, 0)), Vector((math.cos(a) * L, math.sin(a) * L, 0)), derin=3, sapma=0.18, rnd=rnd, duz=(1, 1, 0))
    ob = DO.serit("sert_catlak_%d" % k, pts, lambda u: 0.22 * (1 - u) + 0.04, R=0.04, G=0.3, B=0.5, A=lambda u: 0.3 + 0.6 * u, kal=0.03, yuk=0.01)
# tek nesne: kolları birleştir
bpy.ops.object.select_all(action='DESELECT')
kollar = [o for o in bpy.context.scene.objects if o.name.startswith("sert_catlak_")]
for o in kollar:
    o.select_set(True)
bpy.context.view_layer.objects.active = kollar[0]
bpy.ops.object.join()
kollar[0].name = "sert_catlak"
kollar[0]["sert"] = 1

# ---------------------------------------------------------------- 3) iri kaya kırıkları (Ø ~1 m, 0.5 yarıçap; oyunda s ile büyür)
for k in range(3):
    pts = DO.elips_nokta(10 + k, 0.55 + 0.05 * k, 0.48, 0.44 - 0.03 * k, tohum=k * 2.1 + 0.4, puruz=0.22)
    DO.kaya("kaya%d" % k, pts, pah=0.06, R=lambda p: 0.05 if p.z < -0.33 else 0.6, A=1.0, B=0.3, birlestir=14.0)

# kayaya yapışık ince yay (yuvarlanırken kayayla döner)
y = YapA()
for k in range(3):
    a0 = rnd.uniform(0, math.tau)
    pts = []
    for i in range(8):
        u = i / 7
        a = a0 + u * 1.8
        e = math.radians(-30 + 60 * u + k * 15)
        pts.append(Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))) * 0.56)
    kanal(y, pts, 0.022, g=1.0 if k == 0 else 0.0, b=k / 3, sivri=0.4)
y.kur("tel")

# küçük kırıklar
for k in range(3):
    s = 0.13 + 0.05 * k
    DO.kaya("kirik%d" % k, DO.elips_nokta(8, s * 1.3, s, s * 0.75, tohum=5 + k, puruz=0.25), pah=0.025, R=0.5, A=1.0, B=0.3, birlestir=14.0)["sert"] = 1


# ---------------------------------------------------------------- 4) toz sırtı: opak, yere oturan uzun kabarık (yumuşak; alt bölümle)
def toz(ad, tohum):
    def fn(u, v):
        a = u * math.tau
        th = v * math.pi * 0.55
        d = Vector((math.cos(a) * math.sin(th), math.sin(a) * math.sin(th), math.cos(th)))
        k = 1.0 + 0.18 * noise.noise(d * 2.2 + Vector((tohum, 0, 0))) + 0.1 * math.sin(a * 3 + tohum)
        p = Vector((d.x * 0.45, d.y * 0.7, d.z * 0.42)) * k
        p.z = max(0.0, p.z)
        return p

    def renk(u, v, p):
        h = min(1.0, p.z / 0.45)
        return (0.05 if h < 0.15 else 0.6, 0.75 if h > 0.65 else 0.3, 0.5, 0.3 + 0.65 * (0.5 + 0.5 * noise.noise(p * 3.0 + Vector((tohum, 1, 0)))))
    return DO.izgara_yuzey(ad, 12, 6, fn, renk)


toz("toz0", 0.4)
toz("toz1", 2.2)

disa_aktar("iwa_nadare")
if "--onizle" in sys.argv:
    bpy.data.objects["dalga0"].location = (-6, -4, 0)
    bpy.data.objects["dalga1"].location = (-6, 0.2, 0)
    bpy.data.objects["kopus"].location = (-2, 2, 0)
    bpy.data.objects["sert_catlak"].location = (-2, 2, 0)
    for k in range(3):
        bpy.data.objects["kaya%d" % k].location = (1.5 + k * 1.4, -1.5, 0.45)
        bpy.data.objects["kirik%d" % k].location = (1.5 + k * 0.7, -3.0, 0.15)
    bpy.data.objects["tel"].location = (1.5, -1.5, 0.45)
    bpy.data.objects["toz0"].location = (2.0, 1.0, 0)
    bpy.data.objects["toz1"].location = (3.2, 1.3, 0)
    onizle_r("iwa_nadare", "G", kati={"kaya": "dT", "kirik": "dT", "toz": ["C9AE8A", "9C8466", "5E4E3E"], "sert_catlak": ["4A4550", "2A2730", "141218"]},
             acilar=[("capraz", (-7, -9, 6), (0, -0.5, 0.5), 11.0), ("yakin", (5, -6, 2.5), (2.8, -1.5, 0.4), 4.5), ("ust", (0, 0, 20), (0, 0, 0), 13.0)], gece=False)
