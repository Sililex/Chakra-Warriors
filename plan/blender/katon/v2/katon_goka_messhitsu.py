# Katon: Gōka Messhitsu v2 (Katon rehberi kart 18): ÖNE DEVRİLEN kalın bir alev dalgası (Mekkyaku'nun dik perdesinin tersine:
# tek, yuvarlanan tepe). Kesit: arkadan yükselen kalın sırt → tepe → öne taşan ve kendi üzerine kıvrılan ön dudak; dudağın
# altında gölgeli boşluk (koyu ayrı kütle), dudak kenarında öne-aşağı saçılan kesik diller, arkada seyrek is öbekleri,
# geçtiği yerde hızla kararan alçak alev şeridi; kırılmada ileri savrulan kıvılcım dilleri.
# Ölçü: dalga 20 m geniş (X, Godot'ta yelpaze genişliğine ölçeklenir), ~6 m yüksek, önü +Y. Büyük teknik ≤ 6.000 üçgen.
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v2_kit import *
from k16_22_yardim import *
from firca_kit import darbe

ID = "katon_goka_messhitsu"
basla(18)
W = 10.0

# ---------------------------------------------------------------- 1) dalga: yan yana binen 9 geniş fırça darbesi; her biri sırttan kalkar, tepede
# öne devrilir ve dudağı kendi üzerine kıvrılarak yırtılır. Boyları farklı: tepe çizgisi kesik, tek kabuk yok
random.seed(180)
dg = Yap()
for kat_, (nk, ol, ton_, geri) in enumerate([(9, 1.0, 0.62, 0.0), (7, 0.74, 0.30, 0.9)]):
    for k in range(nk):
        x0 = ((k + 0.5) / nk - 0.5) * 2 * W + random.uniform(-0.35, 0.35)
        e = min(1.0, abs(x0) / W); s = ol * (1 - 0.42 * e ** 2.2) * random.uniform(0.84, 1.16); kay = random.uniform(-0.9, 0.9)
        cz = [(-3.4, 0.0), (-2.2, 1.9), (-0.7, 4.3), (1.2, 5.9), (3.2, 5.7), (4.5, 4.3), (4.4, 2.7), (3.3, 2.1), (2.6, 2.7)]
        yp = puruzsuz([(x0 + kay * (i / 8) ** 1.5, a * (0.8 + 0.2 * s) - geri - 1.3 * e ** 2, b * s) for i, (a, b) in enumerate(cz)], 15)
        en0 = W / nk * random.uniform(1.15, 1.4)
        dg.ekle(darbe(yp, lambda u, en0=en0: en0 * (0.75 + 0.5 * math.sin(math.pi * min(1, u * 1.25))) * (1 - max(0, (u - 0.62) / 0.38) ** 1.6) + 0.03,
                      lambda u: Vector((1, 0, 0)), kavis=0.30, ton=ton_ + random.uniform(-0.08, 0.1), evre=random.random(), r_us=2.2))
dg.kur("dalga")

# ---------------------------------------------------------------- 2) dudak altındaki gölgeli boşluk: koyu kızıl, içeri gömük
random.seed(181)
bp = [Vector((-W * 0.86 + 2 * W * 0.86 * i / 13, 2.1 + 0.15 * math.sin(i * 1.7), 3.3 + 0.2 * math.cos(i * 1.3))) for i in range(14)]
bs = tup(bp, lambda u: (0.9, 1.1), m=8, bas=1.0, ton=0.02, evre=0.6, kapa_bas=True)
r_kanal(bs, lambda r, p: 0.05)
bs.kur("bosluk")

# ---------------------------------------------------------------- 3) dudak kenarı dilleri: öne-aşağı saçılan kesik diller (dalga ile birlikte)
random.seed(182)
dl = Yap()
for k in range(13):
    x0 = (k / 12 - 0.5) * 2 * W * 0.85 + random.uniform(-0.4, 0.4)
    e = min(1.0, abs(x0) / W)
    z0 = 3.6 * (1 - 0.55 * e ** 3)
    p0 = Vector((x0, 3.6 - 1.2 * e ** 3, z0))
    yon = Vector((random.uniform(-0.2, 0.2), 0.8, random.uniform(-0.9, -0.2))).normalized()
    yp = egri(p0, yon, random.uniform(2.0, 3.6), 0.0, n=6, dalga=0.5, evre=random.random())
    dl.ekle(tup(yp, lambda u: (0.7 * (1 - u) ** 0.8 + 0.01, 0.5 * (1 - u) ** 0.8 + 0.01), m=5, bas=0.6, ton=0.55, evre=random.random()))
for k in range(8):                                    # sırttan geriye kalkan kısa diller (dalga yürürken arkada yırtılır)
    x0 = (k / 7 - 0.5) * 2 * W * 0.7 + random.uniform(-0.5, 0.5)
    p0 = Vector((x0, -1.0, 3.6))
    yp = egri(p0, Vector((0, -0.5, 0.85)).normalized(), random.uniform(1.4, 2.4), 1.2, n=6, dalga=0.4, evre=random.random())
    dl.ekle(tup(yp, lambda u: (0.5 * (1 - u) ** 0.8 + 0.01, 0.25 * (1 - u) ** 0.8 + 0.01), m=5, bas=0.6, ton=0.45))
dl.kur("diller")

# ---------------------------------------------------------------- 4) seyrek is öbeği (mat koyu, kesik kenarlı) 2 çeşit
for v in range(2):                                    # taş gibi öbek değil: kıvrılıp incelen iki is darbesi
    i_ = Yap()
    for k in range(3):
        a0 = k * 2.2 + v
        yp = [Vector((math.cos(a0 + 2.0 * t) * (0.3 + 0.4 * t), math.sin(a0 + 2.0 * t) * (0.3 + 0.4 * t), 0.9 * t - 0.4 + 0.2 * k)) for t in [q / 9 for q in range(10)]]
        i_.ekle(darbe(yp, lambda u: 0.20 * math.sin(math.pi * min(1, u * 0.9 + 0.06)) ** 0.8 + 0.006, lambda u, a0=a0: Vector((math.cos(a0 + 2 * u), math.sin(a0 + 2 * u), 0.4)), kavis=0.4, ton=0.5, evre=random.random(), r0=0.2))
    i_.kur("is%d" % v)

# ---------------------------------------------------------------- 5) art şeridi: dalganın geçtiği yerde alçak alev bandı (20 m, X), hızla kararır
random.seed(185)
ar = Yap()
pts = [Vector((-W + 2 * W * i / 17, 0.2 * math.sin(i * 1.9), 0.25)) for i in range(18)]
ab = tup(pts, lambda u: (0.6, 0.35), m=6, bas=1.0, ton=0.45, kapa_bas=False)
r_kanal(ab, lambda r, p: 0.2)
ar.ekle(ab)
for k in range(12):
    x0 = -W * 0.9 + 2 * W * 0.9 * k / 11 + random.uniform(-0.5, 0.5)
    pts2 = [Vector((x0 + 0.05 * math.sin(i), 0.1 * i / 6, 1.3 * random.uniform(0.6, 1.0) * i / 6)) for i in range(7)]
    ar.ekle(tup(pts2, lambda u: (0.35 * (1 - u) ** 0.7 + 0.01, 0.25 * (1 - u) ** 0.7 + 0.01), m=5, bas=0.6, ton=0.5))
ar.kur("art")

# ---------------------------------------------------------------- 6) kırılma kıvılcım dili: ince, uzun, ileri savrulan (tek parça, çoklu örnek)
tup(egri(Vector((0, 0, 0)), Vector((0, 1, 0.25)).normalized(), 1.6, -0.4, n=7, dalga=0.3, evre=0.5),
    lambda u: (0.12 * (1 - u) ** 0.7 + 0.005, 0.08 * (1 - u) ** 0.7 + 0.005), m=5, bas=0.6, ton=0.85).kur("kivilcim")

disa_aktar(ID, {"yanik": iz_dokusu(256, 18.0, koyu=(0.03, 0.07, 0.13), uzun=0.62)})
if "--onizle" in sys.argv:
    onizle2(ID, "F", yerlesim={"is0": (-6, -8, 4), "is1": (4, -8, 5), "art": (0, -14, 0), "kivilcim": (14, 4, 2)},
            renkler={"is0": "K", "is1": "K"},
            acilar=[("yan", (-30, 1, 3), (0, 1, 3), 14.0), ("capraz", (-16, 18, 10), (0, -2, 2.5), 28.0), ("on", (0, 30, 3), (0, 0, 3), 26.0)])
