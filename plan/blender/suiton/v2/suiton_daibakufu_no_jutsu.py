# Suiton: Daibakufu no Jutsu v2 (Suiton rehberi kart 037, palet W): yatağı dolduran kalın ve coşkun çağlayan.
# girdap: önde yerden yükselen koyu burgulu su kütlesi (yarıçap 3, boy 12; kök yerde). Sonra öne devrilip dalgaya döner.
# dalga: 16 m enli, 6 m boylu çağlayan ön hattı: birbirini geçen iri kütleler, çukur girdaplar, beyaz yalnız yüksek sırtlarda
# (kök yerde, ileri +Y). sel: dalganın ardında akan 16 × 8 m sel yatağı parçası (akış oluklu, alçak). serpinti: ortadan dik kalkan
# serpinti perdesi (dalga sonunda / engelde). Çıkış: godot/data/fx_suiton_daibakufu_no_jutsu.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from s3140_yardim import *

basla(37)

# ---------------------------------------------------------------- girdap: burgulu loblu sütun
yol = [Vector((0.3 * math.sin(i * 0.4), 0.0, 12.0 * i / 17)) for i in range(18)]
def k_gir(u, a):
    r = 3.0 * (1 - 0.45 * u) * (0.75 + 0.25 * math.sin(min(1.0, u * 3) * math.pi * 0.5))
    lob = 1 + 0.2 * math.sin(a * 4 - u * 9.0)              # dört burgulu lob
    return (math.cos(a) * r * lob, math.sin(a) * r * lob)
gir = govde(yol, k_gir, m=20, uc_bas=False, gfn=lambda u, a: 0.8 if math.sin(a * 4 - u * 9.0) > 0.86 else 0.0,
            afn=lambda u: 1.0 - 0.8 * u, rfn=lambda u: 0.1 + 0.4 * u)
gir.kur("girdap")

# ---------------------------------------------------------------- dalga: yan yana birbirini geçen kütleler (her biri kıvrık dudaklı)
dl = Y2()
for k in range(5):
    x0 = -6.4 + k * 3.2 + random.uniform(-0.3, 0.3)
    hk = random.uniform(4.6, 6.2)
    one = random.uniform(-0.6, 0.8)
    ev = random.random() * 9
    def f_kut(u, v, x0=x0, hk=hk, one=one, ev=ev):
        # u: arkadan (y=-7) öne sırt ve dudak, v: yanlar (kütle eni 4.4 m)
        x = x0 + (v * 2 - 1) * 2.4
        uc = 1 - abs(v * 2 - 1) ** 2.2
        PR = [(-7.0, 0.0), (-4.5, 0.25), (-2.2, 0.62), (-0.6, 0.92), (0.4, 1.0), (1.2, 0.86), (1.55, 0.6), (1.2, 0.42), (0.75, 0.42), (0.7, 0.2), (0.9, 0.0)]
        P = [Vector((0, yy, zz)) for yy, zz in PR]
        P = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]
        seg = len(P) - 3
        s_ = u * seg
        i = min(int(s_), seg - 1)
        q = s_ - i
        p0, p1, p2, p3 = P[i], P[i + 1], P[i + 2], P[i + 3]
        pp = 0.5 * ((2 * p1) + (-p0 + p2) * q + (2 * p0 - 5 * p1 + 4 * p2 - p3) * q * q + (-p0 + 3 * p1 - 3 * p2 + p3) * q ** 3)
        h = hk * (0.3 + 0.7 * uc ** 0.6)
        yy = pp.y + one + 0.4 * math.sin(x * 0.9 + ev)
        z = pp.z * h
        if u < 0.5:   # sırtta akan oluklar
            z += 0.18 * math.sin(x * 2.6 + ev) * sm(u / 0.15) * (1 - sm((u - 0.35) / 0.15))
        g = 0.85 if 0.47 < u < 0.64 and uc > 0.4 else 0.0     # beyaz yalnız yüksek sırtta / dudakta
        return (Vector((x, yy, z)), 0.2 + 0.8 * sm((u - 0.3) / 0.4), g, 1.0 - 0.5 * abs(v * 2 - 1) - 0.3 * sm((u - 0.5) / 0.3))
    dl.ekle(izgara(f_kut, 18, 8, b=random.random()))
# çukur girdaplar: dalga yüzünde içe kıvrılan halkalar
for k in range(3):
    c = Vector((-4.5 + k * 4.5, 0.6, 2.2 + random.uniform(-0.4, 0.6)))
    def f_cuk(u, v, c=c):
        a = v * math.tau
        r = 0.9 * (1 - 0.6 * u)
        p = c + Vector((math.cos(a + u * 4) * r, 0.25 - 0.6 * u, math.sin(a + u * 4) * r))
        return (p, 0.5, 0.0, 0.8)
    dl.ekle(izgara(f_cuk, 5, 14, kapali_v=True, b=0.3, ters=True))
dl.kur("dalga")

# ---------------------------------------------------------------- sel: akış oluklu yatak parçası (16 × 8, kenarları yere gömülür)
def f_sel(u, v):
    x = (v * 2 - 1) * 8.0
    yy = 4.0 - 8.0 * u
    k = 1 - abs(v * 2 - 1) ** 4
    z = 0.55 * k + 0.12 * math.sin(x * 1.3 + yy * 0.25) * k + 0.08 * noise.noise(Vector((x * 0.3, yy * 0.3, 0.5))) - 0.25 * (1 - k)
    g = 0.75 if math.sin(x * 1.3 + yy * 0.25) > 0.88 and k > 0.5 else (0.5 if k < 0.35 else 0.0)
    return (Vector((x, yy, z)), 0.3, g, 0.9 - 0.4 * abs(v * 2 - 1))
izgara(f_sel, 8, 20, b=0.5).kur("sel")

# ---------------------------------------------------------------- serpinti: ortadan dik kalkan perde (en 6 m, boy 7 m), uçları dil dil
def f_ser(u, v):
    x = (v * 2 - 1) * 3.0
    dil = 0.5 + 0.5 * math.cos(x * 2.1)
    z = 7.0 * u * (0.55 + 0.45 * dil) * (1 - 0.4 * abs(v * 2 - 1))
    yy = 0.8 * math.sin(u * math.pi * 0.8) + 0.3 * math.sin(x * 1.5)
    return (Vector((x, yy, z)), u, 0.85 if u > 0.6 and dil > 0.4 else 0.0, 1.0 - 0.85 * u)
kat(izgara(f_ser, 10, 14, b=0.7), 0.15).kur("serpinti")

disa_aktar("suiton_daibakufu_no_jutsu", {"islak": islak_doku(192, 17.3, uzun=1.4, damar=1.0)})
if "--onizle" in sys.argv:
    onizle_su("suiton_daibakufu_no_jutsu", "W", yerlesim={"girdap": (-14, 0, 0), "sel": (0, -12, 0), "serpinti": (14, 0, 0)},
              acilar=[("capraz", (14, 22, 10), (0, -2, 2), 38.0), ("yan", (40, 0, 3), (0, 0, 3), 22.0), ("ust", (0, -2, 40), (0, -3, 0), 40.0)])
