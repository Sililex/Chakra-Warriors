# Doton: Sunaodori v2 (Doton rehberi kart 057): kullanıcı etrafında keskin kum girdabı. Palet M (kuru kum: yansıma yok).
# Etki alanı 4.5 m (oyundaki vuruş yarıçapı) -> dış sınır 4.5 m'de biter; alt bölüm dar ve hızlı (2.6-3.5 m, 0.1-1.0 m yükseklik),
# yüz hizası seyrek çizgili (3.9-4.5 m, 1.2-2.3 m). Parçalar: zemin (kum örtüsü), tepe (alçak kum tepeleri halkası),
# alt (sık, kalın kum perdeleri), ust (seyrek ince çizgiler). Çıkış: godot/data/fx_doton_sunaodori.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from d57_yardim import *

basla(57)


def sarmal(a0, aci, r0, r1, z0, z1, n=16):
    return [Vector((math.cos(a0 + aci * i / (n - 1)) * (r0 + (r1 - r0) * i / (n - 1)),
                    math.sin(a0 + aci * i / (n - 1)) * (r0 + (r1 - r0) * i / (n - 1)),
                    z0 + (z1 - z0) * i / (n - 1) + 0.06 * math.sin(i * 0.9 + a0 * 3))) for i in range(n)]


# ---- zemin: ayak dibinden yayılan kum örtüsü (kenarı yuvarlak dudak, lob)
lob_disk(4.7, 0.06, n=30, m=4, lob=7, lob_g=0.07, tohum=0.3, alt=-0.08, r_ust=0.9).kur("zemin")

# ---- tepe: girdabın dibinde dönen alçak kum tepeleri (teğet yönde uzamış, 7 lob) -> iç kütle
t = Yum()
for k in range(7):
    a = k / 7 * math.tau + random.uniform(-0.12, 0.12)
    tp = topak(0.6, n=8, m=5, tohum=k * 0.7, basik=0.8, g=0.15, b=k / 7)
    rr = random.uniform(3.0, 3.4)
    M = Matrix.Rotation(a + math.pi * 0.5, 3, 'Z')
    sx = random.uniform(1.9, 2.5)
    for i, v in enumerate(tp.V):
        p = Vector((v.x * sx, v.y, max(v.z, -0.05)))   # teğet (yerel X) boyunca uzun
        tp.V[i] = M @ p + Vector((math.cos(a) * rr, math.sin(a) * rr, 0.08))
        tp.R[i] = 0.1 if v.z < -0.04 else 0.9
    t.ekle(tp)
t.kur("tepe")

# ---- alt: sık, kalın kum perdeleri (dar, hızlı); uçlar sivri, kuyruk (u=0) önce çözülür
al = Yum()
for k in range(5):
    a0 = k / 5 * math.tau + random.uniform(-0.2, 0.2)
    yol = sarmal(a0, random.uniform(2.0, 2.6), 2.5 + random.uniform(0, 0.2), 3.3 + random.uniform(0, 0.25),
                 0.35 + random.uniform(0, 0.15), 0.95 + random.uniform(0, 0.25))
    w = random.uniform(0.6, 0.95)
    al.ekle(serit(yol, lambda u, w=w: w * math.sin(math.pi * u) ** 0.55 + 0.02, 0.07,
                  r_fn=lambda u: 0.85, a_fn=lambda u: 0.15 + 0.85 * u, b=k / 5))
al.kur("alt")

# ---- ust: yüz hizasında seyrek, ince, uzun kum çizgileri (yana dağılan ince perde)
us = Yum()
for k in range(6):
    a0 = k / 6 * math.tau + random.uniform(-0.3, 0.3)
    yol = sarmal(a0, random.uniform(1.3, 1.9), 3.9 + random.uniform(0, 0.2), 4.3 + random.uniform(0, 0.15),
                 1.2 + random.uniform(0, 0.5), 1.6 + random.uniform(0, 0.6), n=14)
    w = random.uniform(0.18, 0.3)
    us.ekle(serit(yol, lambda u, w=w: w * math.sin(math.pi * u) ** 0.7 + 0.01, 0.035,
                  r_fn=lambda u: 0.9, a_fn=lambda u: 0.1 + 0.9 * u, b=k / 6))
us.kur("ust")

disa_aktar("doton_sunaodori")
if "--onizle" in sys.argv:
    onizle_d("doton_sunaodori", "M", camur=["zemin", "tepe", "alt", "ust"], acilar=[
        ("ust", (0, 0, 20), (0, 0.001, 0), 11.0),
        ("yan", (0, -20, 1.2), (0, 0, 1.2), 11.0),
        ("omuz", (0.8, -9, 3.0), (0, 0, 0.8), 11.0),
        ("capraz", (-12, -12, 9), (0, 0, 0.8), 12.0),
    ])
