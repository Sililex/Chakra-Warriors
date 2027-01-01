# Doton: Doryūkatsu (Doton rehberi kart 009, palet T): toprak ikiye ayrılır, iki yanda eşit olmayan kaya tabakalarıyla açılan sırtlar,
# ortada kesintisiz yol. Parçalar (Godot'ta her 2 m'lik kesit için):
#   sirt0..2 : bir yan sırt (2.3 m boy, ~1.7 m yükseklik + 0.6 m gömülü etek). İç yüz (-X, yola bakan) üç eşit olmayan tabaka basamağı,
#              dış yüz (+X) yatık yamaç ve sarkık toprak. Sert: düz geniş yüzler + tek dilim pah.
#   dikis    : hazırlıkta ön çizgide beliren koyu dikiş; sırt diplerinde yırtılmış zemin yarığı (yere yatık ince yarık)
#   cakil0..2: yan duvardan düşüp tabana oturan küçük çakıllar
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/doton/v2")
from d0916_yardim import *

basla(91)


def r_sirt(co, pah, n, fi):
    r = max(0.0, min(1.0, (co.z - 0.12) / 1.2 + 0.18))
    g = 0.85 if (pah and n.z > 0.25) else 0.3
    return (r, g, (fi % 7) / 7.0, 0.1 + 0.9 * ((fi * 0.618) % 1.0))


def sirt(ad, tohum, kalin):
    """kalin: üç tabakanın kalınlıkları (alt → üst), eşit değil"""
    rng = random.Random(tohum)
    bm = bm_bos()
    z = -0.6
    x_ic = -0.22
    for i, h in enumerate(kalin):
        hh = h + (0.6 if i == 0 else 0.0)
        gen = 1.05 - i * 0.2 + rng.uniform(-0.05, 0.05)
        boy = 2.3 - i * rng.uniform(0.15, 0.3)
        k = kaya_bm((gen, boy, hh), kesik=2 + i, pah=0.05, tohum=tohum * 10 + i, kes_min=0.41, kes_max=0.47,
                    egik=(rng.uniform(-0.12, -0.04), rng.uniform(-0.06, 0.06)))
        # iç yüz yola bakan basamak: her üst tabaka biraz geri (dışa) çekilir
        bm_tasi(k, kay=(x_ic + gen * 0.5 + i * rng.uniform(0.08, 0.16), rng.uniform(-0.12, 0.12), z + hh * 0.5),
                don=(rng.uniform(-2, 2), rng.uniform(-3, 3), rng.uniform(-3, 3)))
        bm_ekle(bm, k)
        k.free()
        z += hh - 0.02
    # dış yamaçta sarkık toprak topağı (sert değil ama aynı parça: kaba pah)
    k = kaya_bm((0.6, 1.4, 0.55), kesik=5, pah=0.06, tohum=tohum * 7 + 3)
    bm_tasi(k, kay=(0.75, rng.uniform(-0.3, 0.3), 0.05), don=(0, -25, 0))
    bm_ekle(bm, k)
    k.free()
    return kaya_nesne(ad, bm, r_sirt)


s0 = sirt("sirt0", 1, (0.55, 0.38, 0.72))
s1 = sirt("sirt1", 2, (0.7, 0.5, 0.42))
s2 = sirt("sirt2", 3, (0.45, 0.62, 0.55))


# dikiş: yere yatık koyu yarık (ince, kenarı kırık), 2.2 m
y = Yap()
n = 14
for i in range(n + 1):
    u = i / n
    yy = -1.1 + 2.2 * u
    w = 0.07 * (0.6 + 0.4 * math.sin(u * 9.0)) * (1.0 - abs(u - 0.5) * 0.6)
    xo = 0.025 * math.sin(u * 7.0)
    y.nokta((xo - w, yy, 0.012), 0.0, 0.1, 0.0, (0, u))
    y.nokta((xo, yy, -0.01), 0.0, 0.1, 0.0, (0.5, u))
    y.nokta((xo + w, yy, 0.012), 0.0, 0.1, 0.0, (1, u))
for i in range(n):
    a = i * 3
    y.F += [(a, a + 3, a + 4, a + 1), (a + 1, a + 4, a + 5, a + 2)]
yap_nesne("dikis", y)

for i, (bx, tz) in enumerate([((0.17, 0.13, 0.12), 5), ((0.12, 0.2, 0.1), 6), ((0.22, 0.15, 0.13), 7)]):
    kaya_nesne("cakil%d" % i, kaya_bm(bx, kesik=5, pah=0.015, tohum=40 + tz, alt_duz=False))

disa_aktar("doton_doryukatsu")

if "--onizle" in sys.argv:
    # iki kesit art arda: sağ sırtlar +X, sol sırtlar 180° döndürülmüş -X; ortada yol
    import copy
    yer = []
    for k in range(3):
        for sx in (-1, 1):
            src = bpy.data.objects["sirt%d" % ((k + (sx > 0)) % 3)]
            o = src.copy(); o.data = src.data
            bpy.context.scene.collection.objects.link(o)
            o.location = (sx * 1.25, k * 2.0, 0)
            o.rotation_euler = (0, math.radians(18), 0 if sx > 0 else math.pi)
            dd = bpy.data.objects["dikis"].copy(); dd.data = bpy.data.objects["dikis"].data
            bpy.context.scene.collection.objects.link(dd)
            dd.location = (sx * 1.0, k * 2.0, 0)
    for nm in ("sirt0", "sirt1", "sirt2"):
        bpy.data.objects[nm].location = (0, -40, 0)
    bpy.data.objects["dikis"].location = (0, -1.8, 0)
    for i in range(3):
        bpy.data.objects["cakil%d" % i].location = (-0.3 + i * 0.3, 1.0 + i * 1.1, 0.06)
    onizle_d("doton_doryukatsu", "T", [
        ("on", (0, -9, 2.2), (0, 2, 0.6), -35),
        ("yan", (10, 2, 1.0), (0, 2, 0.6), 9.0),
        ("omuz", (1.0, -4.0, 1.8), (0, 3, 0.5), -24),
        ("ust", (0, 2, 14), (0, 2, 0), 9.0)])
