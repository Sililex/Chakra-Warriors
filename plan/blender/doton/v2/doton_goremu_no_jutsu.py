# Doton: Gōremu no Jutsu (Doton rehberi kart 013, palet D): geniş omuzlu ağır taş golem — eklemli gövde.
# Her uzuv ayrı parça ve kendi EKLEMİNDE (0,0,0 = boğumun tabanı / dönme noktası), uzuv eklem noktasından aşağı (-Z) uzanır;
# eklem yerleri EKLEM tablosunda (Blender metre, +Y = golemin önü, +Z yukarı; toplam boy ~3.6 m, oyundaki golemle aynı).
# Omuz / diz eklemlerinde hareket boşluğu bırakıldı (kaya katmanları dönüşte çarpışmaz). Kaya: geniş pahlı düz yüzler (bölünmez).
# OYUNA BAĞLANMADI: golem gövdesi ve yürüyüşü ortak çağrı varlığı sisteminde (yapay zekâlı savaşçı); bkz. rapor.
import sys, json
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/doton/v2")
from d0916_yardim import *

basla(1313)

EKLEM = {   # parça: (eklem konumu, ebeveyn)
    "kalca": ((0, 0, 1.45), None),
    "govde": ((0, 0.05, 1.75), "kalca"),
    "bas": ((0, -0.45, 3.35), "govde"),
    "omuz_R": ((1.12, 0.0, 3.05), "govde"), "omuz_L": ((-1.12, 0.0, 3.05), "govde"),
    "onkol_R": ((1.42, -0.15, 2.0), "omuz_R"), "onkol_L": ((-1.42, -0.15, 2.0), "omuz_L"),
    "yumruk_R": ((1.48, -0.45, 1.0), "onkol_R"), "yumruk_L": ((-1.48, -0.45, 1.0), "onkol_L"),
    "uyluk_R": ((0.55, 0.05, 1.35), "kalca"), "uyluk_L": ((-0.55, 0.05, 1.35), "kalca"),
    "baldir_R": ((0.62, -0.05, 0.75), "uyluk_R"), "baldir_L": ((-0.62, -0.05, 0.75), "uyluk_L"),
    "ayak_R": ((0.66, 0.0, 0.2), "baldir_R"), "ayak_L": ((-0.66, 0.0, 0.2), "baldir_L"),
}


def renk(co, pah, n, fi):
    # R: alt yüzler / eklem içleri koyu kök bandı, dış yüz açık; G: üste bakan pahlar ışık alan sırt
    r = 0.1 if n.z < -0.55 else min(1.0, 0.45 + n.z * 0.4 + 0.2)
    g = 0.85 if (pah and n.z > 0.15) else 0.3
    return (r, g, (fi % 6) / 6.0, 0.1 + 0.9 * ((fi * 0.618) % 1.0))


def parca(ad, kayalar):
    """kayalar: [(boyut, kay(eklemden), don, tohum, kesik)] → tek sert parça, eklem (0,0,0)"""
    bm = bm_bos()
    for (b, k_, d_, t_, ks) in kayalar:
        k = kaya_bm(b, kesik=ks + 6, pah=min(b) * 0.09, tohum=t_, kes_min=0.31, kes_max=0.41, alt_duz=False)
        bm_tasi(k, kay=k_, don=d_)
        bm_ekle(bm, k)
        k.free()
    return kaya_nesne(ad, bm, renk)


parca("kalca", [((1.3, 0.85, 0.55), (0, 0, -0.1), (0, 0, 0), 1, 6), ((0.9, 0.6, 0.35), (0, -0.05, 0.25), (0, 0, 0), 2, 4)])
# gövde: kambur geniş göğüs kafesi + öne eğik sırt plakaları, dar bel (eklem 1.75'te)
parca("govde", [((0.95, 0.75, 0.6), (0, 0, 0.3), (0, 0, 0), 3, 5),
                ((1.9, 1.15, 1.05), (0, 0.05, 1.05), (-8, 0, 0), 4, 8),
                ((1.25, 0.6, 0.85), (0, -0.55, 1.0), (-14, 0, 0), 5, 5),      # göğüs plakası
                ((1.5, 0.7, 0.6), (0, 0.45, 1.55), (18, 0, 0), 6, 6)])        # kambur sırt
parca("bas", [((0.62, 0.55, 0.5), (0, -0.05, 0.15), (-6, 0, 0), 7, 7), ((0.8, 0.32, 0.22), (0, -0.2, 0.36), (-12, 0, 0), 8, 4)])
for sx, s in ((1, "R"), (-1, "L")):
    parca("omuz_" + s, [((0.95, 1.0, 0.7), (0.2 * sx, 0.02, 0.12), (0, 0, -18 * sx), 10 + sx, 7),     # omuz zırhı (eklem üstünde boşluklu)
                       ((0.55, 0.55, 0.85), (0.15 * sx, -0.07, -0.55), (0, 0, -6 * sx), 12 + sx, 5)])  # üst kol
    parca("onkol_" + s, [((0.5, 0.5, 0.45), (0.03 * sx, 0, -0.05), (0, 0, 0), 14 + sx, 5),            # dirsek kayası
                        ((0.62, 0.6, 0.8), (0.03 * sx, -0.12, -0.55), (12, 0, 0), 16 + sx, 6)])       # aşağı genişleyen ön kol
    parca("yumruk_" + s, [((0.78, 0.62, 0.55), (0, -0.05, -0.25), (0, 0, 0), 18 + sx, 7)] +
                        [((0.2, 0.26, 0.3), ((i - 1.5) * 0.19, -0.28, -0.5), (-15, 0, 0), 30 + i + sx * 5, 4) for i in range(4)])
    parca("uyluk_" + s, [((0.62, 0.62, 0.7), (0.04 * sx, 0, -0.3), (0, 0, 6 * sx), 20 + sx, 6)])
    parca("baldir_" + s, [((0.42, 0.38, 0.3), (0, -0.2, 0.0), (0, 0, 0), 22 + sx, 5),                 # diz kayası
                         ((0.55, 0.55, 0.55), (0.02 * sx, 0, -0.3), (0, 0, 0), 24 + sx, 6)])
    parca("ayak_" + s, [((0.78, 1.05, 0.38), (0.02 * sx, -0.12, -0.05), (0, 0, 0), 26 + sx, 6)])

disa_aktar("doton_goremu_no_jutsu")
with open("D:/Naruto 3D Game/plan/blender/doton/v2/doton_goremu_no_jutsu_eklem.json", "w") as f:
    json.dump({k: {"eklem_godot": [v[0][0], v[0][2], -v[0][1]], "ebeveyn": v[1]} for k, v in EKLEM.items()}, f, indent=1)

if "--onizle" in sys.argv:
    for ad, (p, _) in EKLEM.items():
        bpy.data.objects[ad].location = p
    onizle_d("doton_goremu_no_jutsu", "D", [
        ("on", (0, -12, 2.2), (0, 0, 1.9), -40),
        ("yan", (12, 0, 2.0), (0, 0, 1.9), -40),
        ("omuz", (3.5, 7, 3.2), (0, 0, 1.9), -28),
        ("ust", (6, -6, 6), (0, 0, 1.8), -32)])
