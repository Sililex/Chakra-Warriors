# Katon: Gōen no Jutsu v2 (Katon rehberi kart 19): ağızdan çıkan KALIN, SÜREKLİ ve DÜZ alev huzmesi (yağ kolu, ejder başı,
# seri mermi yok). Huzme 2.5 m'lik açık uçlu kesitlerden dizilir (boy gerçek temasla sınırlanınca doku sıkışmaz):
# sarı-beyaz çekirdek + kanallı turuncu kılıf + akış yönünde uzanan parlak damarlar + yana açılan kısa dış diller.
# Ağız kökü dar (dudak), ön uç yuvarlak itiş başı; engelde iki yana ayrılan sıcak yaka; nefes kesilince ileri süzülen son damar.
# Godot -Z = Blender +Y (akış yönü). Çıkış: godot/data/fx_katon_goen_no_jutsu.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v2_kit import *
from k16_22_yardim import *

ID = "katon_goen_no_jutsu"
basla(19)
L = 2.5

# ---------------------------------------------------------------- 1) kesit: çekirdek + kanallı kılıf (açık uçlu, art arda dizilir)
ks = Yap()
ks.ekle(boru(0, L, lambda u: 0.34, m=10, n=5, ton=1.0, evre=0.1, r_sabit=0.05))
ks.ekle(boru(0, L, lambda u: 0.62 + 0.04 * math.sin(u * math.tau), m=14, n=6, ton=0.55, evre=0.4, oluk=5, oluk_guc=0.16, r_sabit=0.2))
ks.kur("kesit")

# ---------------------------------------------------------------- 2) damarlar: kılıf üstünde akış yönünde uzanan parlak şeritler (hafif sarmal)
random.seed(191)
dm = Yap()
for k in range(5):
    a0 = k / 5 * math.tau + random.uniform(-0.2, 0.2)
    pts = []
    for i in range(7):
        u = i / 6
        a = a0 + 0.35 * u
        rr = 0.66 + 0.03 * math.sin(u * 7 + k)
        pts.append(Vector((math.cos(a) * rr, -0.15 + (L + 0.3) * u, math.sin(a) * rr)))
    d = tup(pts, lambda u: (0.05 + 0.06 * math.sin(u * math.pi), 0.12 + 0.1 * math.sin(u * math.pi)), m=4, bas=1.0, ton=1.0, evre=random.random(), kapa_bas=True)
    r_kanal(d, lambda r, p: 0.1)
    dm.ekle(d)
dm.kur("damar")

# ---------------------------------------------------------------- 3) dış diller: kesit halkasından yana-ileri açılan kısa diller
random.seed(192)
dl = Yap()
for k in range(6):
    a = k / 6 * math.tau + random.uniform(-0.3, 0.3)
    yy = random.uniform(0.2, L - 0.4)
    p0 = Vector((math.cos(a) * 0.6, yy, math.sin(a) * 0.6))
    yon = Vector((math.cos(a) * 0.75, 0.65, math.sin(a) * 0.75)).normalized()
    yp = egri(p0, yon, random.uniform(0.5, 0.95), -0.6, n=6, dalga=0.3, evre=random.random())
    dl.ekle(tup(yp, lambda u: (0.16 * (1 - u) ** 0.8 + 0.006, 0.11 * (1 - u) ** 0.8 + 0.006), m=5, bas=0.55, ton=0.45))
dl.kur("dil")

# ---------------------------------------------------------------- 4) ağız kökü: dar dudaktan kesit çapına açılan 1.2 m'lik huni (sarı)
ag = Yap()
ag.ekle(boru(0, 1.2, lambda u: 0.1 + 0.52 * u ** 0.8, m=12, n=5, ton=0.85, evre=0.6, oluk=5, oluk_guc=0.12 , r_sabit=0.1))
ag.kur("agiz")

# ---------------------------------------------------------------- 5) ön uç: kesitin önünde yuvarlak itiş başı + öne kıvrılan diller (engel yokken)
random.seed(195)
uc = kutle("uc", 1.0, -0.1, 0.78, 0.7, loblar=5, kivrim=7, lob_guc=0.15, kiv_guc=0.06, gurultu=0.08, basik=0.45, evre=0.3, m=14, n=8)
r_kanal(uc, lambda r, p: 0.15 + 0.3 * r)
for k in range(6):
    a = k / 6 * math.tau + random.uniform(-0.3, 0.3)
    p0 = Vector((math.cos(a) * 0.6, 0.7, math.sin(a) * 0.55))
    yp = egri(p0, Vector((math.cos(a) * 0.8, 0.5, math.sin(a) * 0.8)).normalized(), random.uniform(0.7, 1.2), 1.5, n=6, dalga=0.3, evre=random.random())
    uc.ekle(tup(yp, lambda u: (0.2 * (1 - u) ** 0.8 + 0.006, 0.14 * (1 - u) ** 0.8 + 0.006), m=5, bas=0.55, ton=0.6))
uc.kur("uc")

# ---------------------------------------------------------------- 6) yaka: engelde iki yana ayrılan sıcak alev (yüzey düzleminde ±X, geriye kıvrık), 3 m
random.seed(196)
yk = Yap()
for s in (-1, 1):
    for k in range(4):
        z = (k - 1.5) * 0.45
        pts = puruzsuz([(s * 0.2, 0, z), (s * 1.2, -0.25, z * 1.4 + 0.1 * k), (s * 2.3, -0.9, z * 1.8), (s * 2.9, -1.9, z * 2.0 + 0.3)], 9)
        yk.ekle(tup(pts, lambda u: (0.42 * (1 - u) ** 0.8 + 0.01, 0.28 * (1 - u) ** 0.8 + 0.01), m=6, bas=0.6, ton=0.7 - 0.08 * k, evre=random.random()))
gb = kutle("gb", 0.4, -0.5, 0.75, 0.95, loblar=5, lob_guc=0.2, gurultu=0.06, basik=0.5, m=12, n=6)
r_kanal(gb, lambda r, p: 0.1)
yk.ekle(gb)
yk.kur("yaka")

# ---------------------------------------------------------------- 7) son damar: nefes kesilince ileri süzülen uzun ince alev şeridi
tup(puruzsuz([(0, 0, 0), (0.1, 0.8, 0.05), (-0.05, 1.7, 0.1), (0.05, 2.6, 0.0)], 10),
    lambda u: (0.22 * math.sin(max(0.05, u) * math.pi) ** 0.6 + 0.01, 0.3 * math.sin(max(0.05, u) * math.pi) ** 0.6 + 0.01), m=6, ton=0.9, evre=0.3).kur("son")

disa_aktar(ID, {"yanik": iz_dokusu(256, 19.0, uzun=2.2)})
if "--onizle" in sys.argv:
    onizle2(ID, "F", yerlesim={"kesit": (0, 1.2, 0), "damar": (0, 1.2, 0), "dil": (0, 1.2, 0), "agiz": (0, 0, 0), "uc": (0, 3.7, 0), "yaka": (0, 10, 0), "son": (3, 2, 0)},
            acilar=[("yan", (-14, 4, 0.5), (0, 4, 0.5), 12.0), ("capraz", (-6, -3, 4), (0, 4, 0), 10.0), ("on", (0, 20, 0.3), (0, 0, 0.3), 7.0)])
