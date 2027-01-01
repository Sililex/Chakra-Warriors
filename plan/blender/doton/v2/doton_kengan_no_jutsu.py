# Doton: Kengan no Jutsu (Doton rehberi kart 012, palet A): parmak eklemlerini saran taş eldiven.
# El çerçevesi (oyunda kemiklerden kurulur): Blender +Z = parmak yönü (bilekten boğuma), -Y = el sırtı, +Y = avuç, sağ elde başparmak -X.
# Ölçü: bilek 0, boğum çizgisi z = 0.09 (yetişkin el; oyunda gerçek el boyuna ölçeklenir). Avuç tarafı açık: el açılırken plaka sıkışmaz.
#   bilek / sirt / bogum / bas (+ _L aynalı) : bilekten boğuma sırayla kilitlenen dört plaka grubu; başparmak ayrı
#   cakil0..1 : oluşurken yerden ele uçan, temasta ileri sıçrayan küçük çakıl
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/doton/v2")
from d0916_yardim import *

basla(1212)


def renk(co, pah, n, fi):
    # R: el sırtında dış yüz 1, bileğe / avuca dönen yüzler koyu kök bandına yakın; G: üste / öne bakan pahlar ışık alan sırt
    r = 0.12 if n.y > 0.5 else min(1.0, 0.35 + max(0.0, -n.y) * 0.65 + max(0.0, n.z) * 0.4)
    g = 0.85 if (pah and (n.y < -0.2 or n.z > 0.4)) else 0.3
    return (r, g, (fi % 4) / 4.0, 0.15 + 0.85 * ((fi * 0.618) % 1.0))


def grup(ad, parcalar):
    bm = bm_bos()
    for (boyut, kay, don, tohum, kes) in parcalar:
        k = kaya_bm(boyut, kesik=kes, pah=min(boyut) * 0.16, tohum=tohum, kes_min=0.38, kes_max=0.47, alt_duz=False)
        bm_tasi(k, kay=kay, don=don)
        bm_ekle(bm, k)
        k.free()
    return bm


GRUP = {
    # bilek manşeti: sırt + iki yan plaka (avuç tarafı açık)
    "bilek": [((0.085, 0.03, 0.05), (0.0, -0.035, -0.015), (6, 0, 0), 1, 3),
              ((0.025, 0.06, 0.045), (0.05, -0.008, -0.018), (0, 0, 8), 2, 3),
              ((0.025, 0.06, 0.045), (-0.05, -0.008, -0.018), (0, 0, -8), 3, 3)],
    # el sırtı: iki üst üste binen geniş plaka
    "sirt": [((0.1, 0.032, 0.06), (0.002, -0.04, 0.035), (-4, 0, 2), 4, 4),
             ((0.085, 0.028, 0.045), (-0.004, -0.05, 0.062), (-10, 0, -3), 5, 3)],
    # boğum: dört ayrı, öne taşan sivri çıkıntı + alttaki bağ plakası
    "bogum": [((0.1, 0.035, 0.028), (0.0, -0.035, 0.088), (-6, 0, 0), 6, 3)] +
             [((0.026, 0.045, 0.04), (-0.036 + i * 0.024, -0.02, 0.112), (-25, 0, (i - 1.5) * 4), 10 + i, 4) for i in range(4)],
    # başparmak: ayrı plaka (sağ elde -X)
    "bas": [((0.03, 0.035, 0.05), (-0.058, -0.005, 0.03), (0, 15, -20), 20, 4)],
}

for ad, pc in GRUP.items():
    kaya_nesne(ad, grup(ad, pc), renk)
    # sol el: X aynası (yüz yönü düzeltilir)
    bm = grup(ad, pc)
    bmesh.ops.scale(bm, vec=(-1, 1, 1), verts=bm.verts[:])
    bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    kaya_nesne(ad + "_L", bm, renk)

for i, bx in enumerate([(0.05, 0.04, 0.035), (0.035, 0.05, 0.03)]):
    kaya_nesne("cakil%d" % i, kaya_bm(bx, kesik=5, pah=0.005, tohum=40 + i, alt_duz=False))

disa_aktar("doton_kengan_no_jutsu")

if "--onizle" in sys.argv:
    # basit yumruk vekili (gri), eldivenin el üzerinde nasıl durduğunu görmek için
    for ad in GRUP:
        bpy.data.objects[ad + "_L"].location = (0.3, 0, 0)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.05, location=(0, 0.0, 0.06))
    el = bpy.context.active_object
    el.scale = (0.95, 0.75, 1.35)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.05, location=(0.3, 0.0, 0.06))
    el2 = bpy.context.active_object
    el2.scale = (0.95, 0.75, 1.35)
    for i in range(2):
        bpy.data.objects["cakil%d" % i].location = (0.12 + i * 0.07, 0.25, 0)
    onizle_d("doton_kengan_no_jutsu", "A", [
        ("on", (0.15, -0.05, 0.6), (0.15, 0, 0.05), 0.5),
        ("yan", (0.9, 0, 0.06), (0.15, 0, 0.06), 0.45),
        ("omuz", (-0.25, -0.45, 0.35), (0.15, 0, 0.05), 0.5),
        ("ust", (0.15, -0.6, 0.06), (0.15, 0, 0.06), 0.5)], zemin=False)
