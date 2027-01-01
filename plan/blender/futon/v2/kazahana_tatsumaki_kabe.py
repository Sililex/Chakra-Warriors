# Fūton: Tatsumaki Kabe v2 (Fūton rehberi kart 043, palet S): kullanıcının çevresinde dönen kumlu hortum duvarı (yarıçap ~4 m).
# taban : koyu, opak, dalgalı üst kenarlı alçak kum bandı (yerden kalkan taneler silindirik kenara dizilmiş; 0-1.4 m)
# sargi : üç ayrı, aralıklı üst sargı şeridi (1.0 → 4.3 m yükselir; aralarından içerideki oyuncu görünür)
# ic    : dört kısa ince iç akım çizgisi (ters yöne, daha hızlı döner)
# sav   : mermi savrulunca dışa kıvrılan tek kum şeridi;  kesik : yaklaşanda çevre boyunca ince kesik yayı
# Eksen: +Z yukarı, merkez kullanıcının ayağı. Çıkış: godot/data/fx_kazahana_tatsumaki_kabe.bin
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/futon/v2")
from f41_yardim import *

basla(43)
ID = "kazahana_tatsumaki_kabe"

# ---------------------------------------------------------------- taban: kalın halka bant, iç / dış yüz + üst dudak (opak kum, 3 bant)
y = Yap()
M = 48      # çevre
H = 4       # yükseklik satırı
R0 = 3.85
def ust(a):
    return 1.05 + 0.28 * math.sin(a * 5 + 0.4) + 0.14 * math.sin(a * 11 + 1.3) + 0.08 * noise.noise(Vector((math.cos(a) * 2, math.sin(a) * 2, 0.5)))
def yaricap(a, h):
    return R0 + 0.12 * math.sin(a * 7 + h * 3) + 0.1 * noise.noise(Vector((math.cos(a) * 3, math.sin(a) * 3, h * 2)))
satirlar = []
# dış yüz aşağıdan yukarı, üst dudak, iç yüz yukarıdan aşağı → kapalı kesit
for i in range(H * 2 + 1):
    sr = []
    for j in range(M):
        a = j / M * math.tau
        top = ust(a)
        if i <= H:            # dış yüz
            h = i / H
            r = yaricap(a, h) + 0.22 * (1 - h) ** 2
        else:                 # iç yüz
            h = 1 - (i - H) / H
            r = yaricap(a, h) - 0.3 - 0.1 * (1 - h)
        z = top * h
        ton = 0.2 + 0.42 * h ** 1.5        # koyu taban → orta tepe
        sr.append(y.nokta(Vector((math.cos(a) * r, math.sin(a) * r, z)), 0.25 * h, 0.3, ton, (j / M * 4, i / (H * 2))))
    satirlar.append(sr)
for i in range(len(satirlar) - 1):
    for j in range(M):
        a_, b_ = satirlar[i][j], satirlar[i][(j + 1) % M]
        c_, d_ = satirlar[i + 1][(j + 1) % M], satirlar[i + 1][j]
        y.F.append((a_, b_, c_, d_))
kur(y, "taban")

# ---------------------------------------------------------------- sargı: üç aralıklı helis şerit (her biri ~200° döner, 1.0 → 4.3 m)
y = Yap()
for k in range(3):
    a0 = k * math.tau / 3
    pts = []
    for i in range(34):
        u = i / 33
        a = a0 + u * math.radians(200)
        r = 4.0 + 0.45 * u + 0.08 * math.sin(u * 9 + k)
        pts.append(Vector((math.cos(a) * r, math.sin(a) * r, 1.0 + 3.3 * u ** 0.9)))
    # şerit düzlemi: dışa bakan (radyal) normal → duvar gibi dik, kesit yukarı-aşağı açılır
    serit(y, pts, lambda u, k=k: 0.55 * (1 - u) ** 0.5 + 0.05, lambda u, p, t: (p.x, p.y, 0), G=lambda u, v: 0.3 + 0.5 * (1 - u), B=k / 3, sirt=0.12, kesit=4)
kur(y, "sargi")

# ---------------------------------------------------------------- iç akım: dört kısa ince çizgi, ters yön (oyunda ters döner)
y = Yap()
for k in range(4):
    a0 = k * math.tau / 4 + 0.4
    pts = []
    for i in range(16):
        u = i / 15
        a = a0 - u * math.radians(110)
        r = 3.45 - 0.15 * u
        pts.append(Vector((math.cos(a) * r, math.sin(a) * r, 0.5 + 0.9 * k / 3 + 1.2 * u)))
    serit(y, pts, lambda u: 0.07 * (1 - u) + 0.01, lambda u, p, t: (p.x, p.y, 0), G=0.25, B=0.5 + k * 0.1, sirt=0.1, kesit=3)
kur(y, "ic")

# ---------------------------------------------------------------- sav: kökten (0,0,0) dışa (+Y) ve yukarı kıvrılan kum şeridi (2.2 m)
y = Yap()
pts = []
for i in range(20):
    u = i / 19
    a = u * math.radians(150)
    pts.append(Vector((0.55 * (1 - math.cos(a)) * (1 + u), 1.9 * u, 0.6 * math.sin(a) * u + 0.5 * u ** 2)))
serit(y, pts, lambda u: 0.42 * (1 - u) ** 0.7 + 0.02, lambda u, p, t: (0, 0, 1), G=lambda u, v: 0.7 * (1 - u), B=0.5, sirt=0.15, kesit=4)
kur(y, "sav")

# ---------------------------------------------------------------- kesik: yarıçap 4.3'te çevresel ince yay (±25°), +Y yönünde ortalı
y = Yap()
pts = [Vector((math.sin(a) * 4.3, math.cos(a) * 4.3, 0.04 * math.sin(i))) for i, a in enumerate([math.radians(-25 + 50 * i / 17) for i in range(18)])]
serit(y, pts, lambda u: 0.015 + 0.07 * math.sin(u * math.pi), lambda u, p, t: (0, 0, 1), G=lambda u, v: math.sin(u * math.pi), B=0.5, sirt=0.08, kesit=3, r0=0.1, r1=0.1)
kur(y, "kesik")

disa_aktar(ID)
if "--onizle" in sys.argv:
    onizle2(ID, "fS", yerlesim={"sav": (8, 0, 1), "kesik": (8, -4, 0)}, kip={"taban": "kutle"}, renkler={"kesik": "fB"},
            acilar=[("yan", (0, -14, 2.2), (0, 0, 2.0), 11.0), ("ust", (2, 0, 16), (2, 0.2, 0), 15.0), ("capraz", (8, -9, 7), (2, 0, 1.4), 15.0)])
