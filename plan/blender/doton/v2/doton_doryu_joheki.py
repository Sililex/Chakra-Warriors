# Doton: Doryū Jōheki (Doton rehberi kart 011, palet S): uzun ve yüksek tabakalı sur (18 m x 7 m x 1.6 m, oyundaki çarpışma kutusuyla aynı).
# Eksen: duvar X boyunca, ön yüz (düşmana bakan, Godot +Z) Blender -Y. Taban z = 0, üst ~7.0 (hafif kırık), etek z = -2'ye kadar gömülü.
#   modul0..2 : 2 m'lik duvar modülü: eşit olmayan kalınlıkta yatay tortu şeritleri (her şerit kendi pahlı kayası), yüzler y = ±0.72
#   payanda0..1: modül eklemlerindeki dikey payanda (ön yüzde y = -0.86'ya kadar taşar, birkaç boğum), tepesi kırık
#   temel     : hazırlıkta zemin boyunca çizilen tek kalın temel (alçak, 2.1 m'lik dilim)
#   pul0..2   : darbede yüzeyden dökülen küçük pullar
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/doton/v2")
from d0916_yardim import *

basla(1111)


def r_duvar(co, pah, n, fi):
    r = max(0.0, min(1.0, (co.z - 0.35) / 3.5 + 0.18))
    g = 0.85 if (pah and n.z > 0.2) else (0.45 if n.z > 0.85 else 0.3)
    return (r, g, (fi % 9) / 9.0, 0.1 + 0.9 * max(0.0, min(1.0, co.z / 7.2 * 0.7 + 0.3 * ((fi * 0.618) % 1.0))))


ustten = lambda r: Vector((r.uniform(-0.5, 0.5), r.uniform(-0.6, 0.6), 1.0))     # yalnız üst kenarı kıran düzlemler
yandan = lambda r: Vector((r.uniform(-0.15, 0.15), r.choice((-1, 1)) * r.uniform(0.6, 1.0), r.uniform(-0.6, 0.6)))   # ön / arka yüzü kıran


def modul(ad, tohum):
    rng = random.Random(tohum)
    bm = bm_bos()
    # eşit olmayan tortu şeritleri (alttan üste), toplam 7.0 + 2 m etek
    kat = [2.0 + rng.uniform(0.6, 1.0)]
    while sum(kat) < 8.4:
        kat.append(rng.choice((0.55, 0.8, 1.05, 1.3, 0.7)))
    kat[-1] += 9.0 - sum(kat)
    z = -2.0
    for i, h in enumerate(kat):
        son = i == len(kat) - 1
        gen = 2.0 - rng.uniform(0.0, 0.06)
        kal = 1.44 - (0.06 if i % 2 else 0.0)
        hh = h + (rng.uniform(-0.25, 0.2) if son else 0.0)
        k = kaya_bm((gen, kal, hh), kesik=(3 if son else 2), pah=0.06, tohum=tohum * 20 + i,
                    kes_min=(0.36 if son else 0.44), kes_max=(0.45 if son else 0.48), yon_fn=(ustten if son else yandan),
                    egik=(rng.uniform(-0.05, 0.05), 0.0))
        bm_tasi(k, kay=(rng.uniform(-0.02, 0.02), rng.uniform(-0.05, 0.05), z + hh * 0.5))
        bm_ekle(bm, k)
        k.free()
        z += h
    return kaya_nesne(ad, bm, r_duvar)


def payanda(ad, tohum):
    rng = random.Random(tohum)
    bm = bm_bos()
    z = -2.0
    boy = [2.6, 2.4, 2.2, 1.95]
    for i, h in enumerate(boy):
        gen = 0.62 - i * 0.04
        d = 0.42 - i * 0.03
        son = i == len(boy) - 1
        k = kaya_bm((gen, d, h + (0.15 if son else 0.0)), kesik=(4 if son else 2), pah=0.05, tohum=tohum * 10 + i,
                    kes_min=0.38, kes_max=0.47, yon_fn=(ustten if son else None))
        bm_tasi(k, kay=(rng.uniform(-0.03, 0.03), -0.86 + d * 0.5, z + h * 0.5))
        bm_ekle(bm, k)
        k.free()
        z += h
    return kaya_nesne(ad, bm, r_duvar)


for i in range(3):
    modul("modul%d" % i, 11 + i)
for i in range(2):
    payanda("payanda%d" % i, 31 + i)

# temel: zemin boyunca alçak, kalın kırık kaide (ön ve arkada duvardan biraz taşar)
bm = bm_bos()
for i in range(2):
    k = kaya_bm((1.1, 1.9, 0.9), kesik=3, pah=0.05, tohum=60 + i, kes_min=0.40, kes_max=0.47, yon_fn=ustten)
    bm_tasi(k, kay=(-0.5 + i * 1.0, 0, -0.2))
    bm_ekle(bm, k)
    k.free()
kaya_nesne("temel", bm, lambda co, pah, n, fi: (max(0.0, min(1.0, 0.1 + co.z * 0.6)), 0.85 if (pah and n.z > 0.2) else 0.3, 0.0, 0.2 + 0.8 * ((fi * 0.618) % 1.0)))

for i, bx in enumerate([(0.28, 0.06, 0.2), (0.2, 0.05, 0.26), (0.32, 0.07, 0.16)]):
    kaya_nesne("pul%d" % i, kaya_bm(bx, kesik=4, pah=0.012, tohum=80 + i, alt_duz=False))

disa_aktar("doton_doryu_joheki")

if "--onizle" in sys.argv:
    for k in range(9):
        src = bpy.data.objects["modul%d" % (k % 3)]
        o = src.copy(); o.data = src.data; bpy.context.scene.collection.objects.link(o)
        o.location = (-8.0 + k * 2.0, 0, 0)
    for k in range(10):
        src = bpy.data.objects["payanda%d" % (k % 2)]
        o = src.copy(); o.data = src.data; bpy.context.scene.collection.objects.link(o)
        o.location = (-9.0 + k * 2.0, 0, 0)
    for k in range(9):
        src = bpy.data.objects["temel"]
        o = src.copy(); o.data = src.data; bpy.context.scene.collection.objects.link(o)
        o.location = (-8.0 + k * 2.0, 0, 0)
    for nm in ("modul0", "modul1", "modul2", "payanda0", "payanda1", "temel"):
        bpy.data.objects[nm].location = (0, 60, 0)
    for i in range(3):
        bpy.data.objects["pul%d" % i].location = (2 + i * 0.6, -2.0, 0.1)
    onizle_d("doton_doryu_joheki", "S", [
        ("on", (3, -26, 3.5), (0, 0, 3.5), -35),
        ("yan", (24, -6, 3.0), (0, 0, 3.5), -35),
        ("omuz", (-2.5, 9, 2.0), (2, -2, 4.0), -18),
        ("ust", (0, 0, 30), (0, 0, 0), 21.0)])
