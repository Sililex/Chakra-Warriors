# Uchiha Kaenjin v2 (Katon rehberi kart 25, 2026-12-22): kızıl bariyer, kenarlarında yukarı koşan ateş. Palet F (kızıl ağırlıklı).
# Bir yan panel (kare düzenin bir kenarı): genişlik 9.2 m (r = 4.6), yükseklik 13 m; Godot'ta 4 kez döndürülür.
#   cerceve : yere oturan alt çubuk + iki köşe direği (yukarı koşan diller) + ince üst hat — kalın, arkadan bakınca da kalınlığı korunur
#   damar   : alt kenardan üst köşelere uzanan damarlar; aralarında görüş boşluğu
#   perde   : iç perde (ince ızgara; oyunda kesik desenle delinir: saydam katman yok, yalnız alfa kesme)
#   dalga   : engellenen vuruşta tek noktadan yayılan halkalar (panel düzleminde)
#   dil     : değen düşmanı yalayan kısa dil kümesi; el : parmak ucunda kızıl küçük alev
# Eksen: panel düzlemi X-Z (Blender), normal +Y = dışarı (Godot -Z). Çıkış: godot/data/fx_uchiha_kaenjin.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v2_kit import *

basla(25)
R = 4.6
H = 13.0

# ---------------------------------------------------------------- çerçeve
c = Yap()
alt = [Vector((-R + 2 * R * i / 20, 0.0, 0.18 + 0.05 * math.sin(i * 1.7))) for i in range(21)]
c.ekle(tup(alt, lambda u: (0.26, 0.26), m=6, bas=0.8, ton=0.62, evre=0.1, kapa_bas=False))
for sx in (-1, 1):   # köşe direkleri: üç sarmal dil yukarı koşar
    for k in range(3):
        ev = random.random()
        pts = [Vector((sx * R + 0.22 * math.sin(u * 9 + k * 2.1 + ev * 4), 0.18 * math.cos(u * 8 + k * 2.1), u * H * random.uniform(0.92, 1.04))) for u in (i / 15 for i in range(16))]
        c.ekle(tup(pts, lambda u: (0.32 * (1 - u * 0.65) + 0.02, 0.32 * (1 - u * 0.65) + 0.02), m=6, bas=0.8, ton=0.58 - 0.08 * k, evre=ev))
    for k in range(5):   # direkten dışa yalayan kısa diller (kenar canlı)
        z0 = random.uniform(1.0, H - 2.0)
        yol = egri(Vector((sx * R, 0, z0)), Vector((sx * 0.5, 0.0, 0.85)).normalized(), random.uniform(0.9, 1.6), 0.0, n=6, dalga=0.4, evre=random.random())
        c.ekle(tup(yol, lambda u: (0.16 * (1 - u) + 0.01, 0.16 * (1 - u) + 0.01), m=5, bas=0.6, ton=0.45))
ust = [Vector((-R + 2 * R * i / 20, 0.0, H - 0.1 + 0.18 * math.sin(i * 1.3))) for i in range(21)]
c.ekle(tup(ust, lambda u: (0.11, 0.11), m=5, bas=0.8, ton=0.5, evre=0.4, kapa_bas=False))
c.kur("cerceve")

# ---------------------------------------------------------------- damarlar: alttan üst köşelere (kemer gibi kıvrık), aralarda boşluk
d = Yap()
for sx in (-1, 1):
    for k in range(3):
        x0 = sx * random.uniform(0.3, 2.9) * (k + 1) / 3
        ev = random.random()
        pts = []
        for i in range(14):
            u = i / 13
            x = x0 + (sx * R - x0) * u ** 1.6
            z = H * u
            pts.append(Vector((x + 0.25 * math.sin(u * 7 + ev * 5), 0.06 * math.sin(u * 5), z)))
        d.ekle(tup(pts, lambda u: (0.17 * (1 - u * 0.5) + 0.02, 0.17 * (1 - u * 0.5) + 0.02), m=5, bas=0.7, ton=0.55, evre=ev))
d.kur("damar")

# ---------------------------------------------------------------- iç perde: 14 x 18 ızgara; R = yükseklik (uç), B = düşük ton (koyu kızıl)
p = Yap()
NX, NZ = 14, 18
idx = {}
for i in range(NX + 1):
    for j in range(NZ + 1):
        x = -R + 2 * R * i / NX
        z = H * j / NZ
        idx[(i, j)] = p.nokta(Vector((x, -0.05 + 0.08 * math.sin(i * 0.9 + j * 0.6), z)), j / NZ, (i / NX) * 0.9, 0.42 - 0.12 * j / NZ, (j / NZ, i / NX))
for i in range(NX):
    for j in range(NZ):
        p.F.append((idx[(i, j)], idx[(i + 1, j)], idx[(i + 1, j + 1)], idx[(i, j + 1)]))
p.kur("perde")

# ---------------------------------------------------------------- temas halkaları (yarıçap 1; panel düzleminde, X-Z)
w = Yap()
for k in range(3):
    rr = 0.45 + 0.3 * k
    pts = [Vector((math.cos(i / 32 * math.tau) * rr, 0.0, math.sin(i / 32 * math.tau) * rr)) for i in range(33)]
    w.ekle(tup(pts, lambda u, k=k: (0.07 - 0.015 * k, 0.07 - 0.015 * k), m=4, bas=1.0, ton=0.85 - 0.2 * k, evre=k * 0.3, kapa_bas=False))
w.kur("dalga")

# ---------------------------------------------------------------- değen düşmanı yalayan dil kümesi (+Z yukarı, kök orijinde)
dl = Yap()
for k in range(4):
    a = k / 4 * math.tau + random.uniform(-0.3, 0.3)
    yol = egri(Vector((math.cos(a) * 0.15, math.sin(a) * 0.15, 0)), Vector((math.cos(a) * 0.4, math.sin(a) * 0.4, 0.9)).normalized(), random.uniform(0.6, 1.0), 0.0, n=6, dalga=0.4, evre=random.random())
    dl.ekle(tup(yol, lambda u: (0.14 * (1 - u) ** 0.8 + 0.008, 0.14 * (1 - u) ** 0.8 + 0.008), m=5, bas=0.6, ton=0.6))
dl.kur("dil")

el = Yap()
for k in range(5):
    yol = egri(Vector(((k - 2) * 0.025, 0, 0)), Vector(((k - 2) * 0.2, 0.1, 1)).normalized(), 0.14 + 0.03 * (k % 2), 0.0, n=5, evre=random.random())
    el.ekle(tup(yol, lambda u: (0.02 * (1 - u) + 0.003, 0.02 * (1 - u) + 0.003), m=4, bas=0.8, ton=0.55))
el.kur("el")

# ---------------------------------------------------------------- zemin izi: kare kavruk çerçeve (kenarlar koyu, iç açık)
S = 192
px = [0.0] * (S * S * 4)
for yy_ in range(S):
    for xx in range(S):
        x = xx / S * 2 - 1; z = yy_ / S * 2 - 1
        hd = max(abs(x), abs(z))
        n2 = noise.noise(Vector((x * 7, z * 7, 1.3)))
        i = (yy_ * S + xx) * 4
        k2 = abs(hd - 0.78 + 0.03 * n2)
        if k2 < 0.07:
            px[i:i + 4] = [0.06, 0.04, 0.03, 0.92]
        elif k2 < 0.14 and n2 > -0.1:
            px[i:i + 4] = [0.16, 0.1, 0.07, 0.6]
disa_aktar("uchiha_kaenjin", {"iz": (S, px)})
if "--onizle" in sys.argv:
    onizle("uchiha_kaenjin", "F", yerlesim={"dalga": (0, -1, 6), "dil": (7, 0, 0), "el": (7, 0, 3)},
           acilar=[("on", (0, -30, 6.5), (0, 0, 6.5), 17.0), ("capraz", (16, -16, 14), (0, 0, 5), 20.0)])
