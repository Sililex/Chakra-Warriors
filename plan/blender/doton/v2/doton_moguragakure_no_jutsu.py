# Doton: Moguragakure no Jutsu (Doton rehberi kart 015, palet Y): köstebek gibi dalış ve alçak tünel izi.
#   agiz      : dalış / çıkış ağzı: koyu yarık çukur + çevresinde kırık topak dudak (yere yatık, r ~1 m)
#   sirt0..2  : yer altında ilerlerken üstte yürüyen alçak, ortası ince yarıklı kırık toprak sırtı (0.9 m boy, Y = ileri)
#   topak0..2 : geriye / yana savrulan, çıkışta önkolların üstünden dökülen toprak topakları (pahlı, kuru)
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/doton/v2")
from d0916_yardim import *

basla(1515)

# ağız: koyu merkez (zeminin hemen üstünde) + 9 kırık dudak topağı tek parça
bm = bm_bos()
for i in range(9):
    a = i / 9 * math.tau + random.uniform(-0.2, 0.2)
    r = random.uniform(0.8, 1.0)
    k = kaya_bm((random.uniform(0.35, 0.5), random.uniform(0.25, 0.35), random.uniform(0.18, 0.3)), kesik=6, pah=0.025,
                tohum=150 + i, kes_min=0.33, kes_max=0.44)
    bm_tasi(k, kay=(math.cos(a) * r, math.sin(a) * r, 0.04), don=(random.uniform(-15, 15), -25, math.degrees(a)))
    bm_ekle(bm, k)
    k.free()
kaya_nesne("agiz_dudak", bm, lambda co, pah, n, fi: (0.15 if (co.x * n.x + co.y * n.y) < 0 else min(1.0, 0.3 + co.z * 2.5),
                                                      0.85 if (pah and n.z > 0.3) else 0.3, 0.0, 0.2 + 0.8 * ((fi * 0.618) % 1.0)))
y = Yap()
m = 20
mer = y.nokta((0, 0, 0.03), 0.0, 0.2, 0.0, (0.5, 0.5))
hk = []
for j in range(m):
    a = j / m * math.tau
    rr = 0.85 * (1 + 0.15 * noise.noise(Vector((math.cos(a) * 2, math.sin(a) * 2, 0.4))))
    hk.append(y.nokta((math.cos(a) * rr, math.sin(a) * rr, 0.035), 0.05, 0.2, 0.0, (0.5 + 0.5 * math.cos(a), 0.5 + 0.5 * math.sin(a))))
for j in range(m):
    y.F.append((mer, hk[j], hk[(j + 1) % m]))
yap_nesne("agiz_kuyu", y)

# sırt: alttan itilip ortasından yarılan kabuk: iki yassı pahlı toprak levhası çadır gibi kalkar, aralarında koyu yarık
for i in range(3):
    rng = random.Random(190 + i)
    bm = bm_bos()
    for sx in (-1, 1):
        for q in range(2):
            boy = rng.uniform(0.36, 0.5)
            k = kaya_bm((rng.uniform(0.26, 0.34), boy, 0.09), kesik=4, pah=0.02, tohum=200 + i * 10 + q * 2 + (sx > 0),
                        kes_min=0.36, kes_max=0.46, yon_fn=lambda r: Vector((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-0.2, 0.2))))
            bm_tasi(k, kay=(sx * rng.uniform(0.13, 0.17), (q - 0.5) * 0.46 + rng.uniform(-0.04, 0.04), 0.07 + rng.uniform(0, 0.03)),
                    don=(rng.uniform(-6, 6), sx * rng.uniform(18, 28), rng.uniform(-8, 8)))
            bm_ekle(bm, k)
            k.free()
    kaya_nesne("sirt%d" % i, bm, lambda co, pah, n, fi: (0.1 if n.z < 0.2 else min(1.0, 0.35 + co.z * 3.0),
                                                       0.85 if (pah and n.z > 0.3) else 0.3, 0.0, 0.2 + 0.8 * ((fi * 0.618) % 1.0)))

for i, bx in enumerate([(0.2, 0.16, 0.13), (0.15, 0.22, 0.12), (0.24, 0.18, 0.16)]):
    kaya_nesne("topak%d" % i, kaya_bm(bx, kesik=7, pah=0.018, tohum=170 + i, kes_min=0.3, kes_max=0.4, alt_duz=False))

disa_aktar("doton_moguragakure_no_jutsu")

if "--onizle" in sys.argv:
    for i in range(3):
        bpy.data.objects["sirt%d" % i].location = (0, 1.2 + i * 0.95, 0)
    for i in range(3):
        bpy.data.objects["topak%d" % i].location = (-1.2 + i * 0.3, 0.6, 0.1)
    onizle_d("doton_moguragakure_no_jutsu", "Y", [
        ("on", (0, -4.5, 2.0), (0, 1.2, 0.0), -30),
        ("yan", (4.5, 1.5, 0.5), (0, 1.5, 0.1), 5.0),
        ("omuz", (1.0, -2.2, 1.6), (0, 1.5, 0), -24),
        ("ust", (0, 1.5, 7), (0, 1.5, 0), 5.0)])
