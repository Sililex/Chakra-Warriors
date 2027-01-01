# Katon: Endan v2 (Katon rehberi kart 01 + kullanıcı tarifi 2026-12-22): önden arkaya küçülen üç sıkı, oval alev mermisi.
# Her gövde: sarı alın (çekirdek), kızıl kesikler, geriye kıvrılan asimetrik taç (dış diller), kuyruk; patlama parçaları; yanık izi.
# Üç mermi 2.500 üçgeni paylaşır: mermi parçaları düşük çözünürlüklü. Çıkış: godot/data/fx_katon_endan.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v2_kit import *

basla(7)

# ---------------------------------------------------------------- 1) iç çekirdek (Ø ~0.66, boy ~1.0)
kutle("cekirdek", 0.42, -0.6, 0.33, 1.0, loblar=4, kivrim=5, lob_guc=0.15, kiv_guc=0.05, gurultu=0.07, evre=0.1, m=12, n=9).kur("cekirdek")

# ---------------------------------------------------------------- 2) ana ateş gövdesi (Ø 1.2, boy 1.5) + yan sivri diller
g = kutle("govde", 0.55, -0.95, 0.6, 0.72, loblar=6, kivrim=8, lob_guc=0.28, kiv_guc=0.07, gurultu=0.1, evre=0.45, m=16, n=11)
for k in range(5):   # gövdeden geriye kıvrılan sivri yan diller (gövdenin parçası)
    a = k / 5 * math.tau + random.uniform(-0.2, 0.2)
    u0 = random.uniform(0.15, 0.45)
    yy = 0.55 + (-0.95 - 0.55) * u0
    p0 = Vector((math.cos(a) * 0.5, yy, math.sin(a) * 0.46))
    yon = Vector((math.cos(a) * 0.6, 0.1, math.sin(a) * 0.6))
    yol = egri(p0, yon, random.uniform(0.6, 0.95), 3.5, n=7, dalga=0.3, evre=random.random())
    g.ekle(tup(yol, lambda u: (0.16 * (1 - u) ** 0.9 + 0.01, 0.16 * (1 - u) ** 0.9 + 0.01), m=5, bas=0.5, ton=0.62))
g.kur("govde")

# ---------------------------------------------------------------- 3) dış alevler: 11 farklı boy, kıvrık, bazıları çatallı
d = Yap()
for k in range(7):
    a = k / 7 * math.tau + random.uniform(-0.25, 0.25)
    u0 = random.uniform(0.0, 0.35)
    yy = 0.6 + (-0.9 - 0.6) * u0
    rr = 0.6 * (min(1.0, (u0 / 0.18) ** 0.55) if u0 < 0.18 else 1.0)
    p0 = Vector((math.cos(a) * rr * 0.95, yy, math.sin(a) * rr * 0.9))
    yon = Vector((math.cos(a) * 0.6, 0.05, math.sin(a) * 0.6)).normalized()
    boy = random.uniform(0.7, 1.9)
    ev = random.random()
    yol = egri(p0, yon, boy, 4.0, n=7, dalga=0.5, evre=ev)
    kal = random.uniform(0.16, 0.24)
    d.ekle(tup(yol, lambda u, kal=kal: (kal * (1 - u) ** 0.8 + 0.008, kal * (1 - u) ** 0.8 + 0.008), m=5, bas=0.42, ton=0.38, evre=ev, dondur=0.8))
    if k % 3 == 1:   # çatal: yolun ortasından ikinci, ince uç
        orta = yol[4]
        yon2 = ((yol[5] - yol[4]).normalized() + Vector((math.sin(a + 1.4), 0, math.cos(a + 1.4))) * 0.7).normalized()
        yol2 = egri(orta, yon2, boy * 0.5, 2.0, n=8, dalga=0.4, evre=ev + 0.3)
        d.ekle(tup(yol2, lambda u, kal=kal: (kal * 0.6 * (1 - u) ** 0.8 + 0.006, kal * 0.6 * (1 - u) ** 0.8 + 0.006), m=7, bas=0.42, ton=0.34, evre=ev, kapa_bas=False))
d.kur("dis")

# ---------------------------------------------------------------- 4) kuyruk: 5 kıvrımlı, incelen şerit (yassı tüp) + arasında küçük parçalar
ky = Yap()
for k in range(3):
    a = k / 3 * math.tau + random.uniform(-0.3, 0.3)
    p0 = Vector((math.cos(a) * 0.3, -0.75, math.sin(a) * 0.28))
    boy = random.uniform(2.0, 3.0)
    ev = random.random()
    pts = []
    for i in range(8):
        u = i / 7
        pts.append(Vector((math.cos(a) * (0.3 + 0.12 * u) + 0.18 * math.sin(u * 7 + ev * 6) * u,
                           -0.75 - boy * u,
                           math.sin(a) * (0.28 + 0.1 * u) + 0.16 * math.cos(u * 6 + ev * 5) * u)))
    gen = random.uniform(0.36, 0.46)
    ky.ekle(tup(pts, lambda u, gen=gen: (gen * (1 - u) ** 1.1 + 0.006, gen * (1 - u) ** 1.1 + 0.006), m=5, bas=0.28, ton=0.24, evre=ev, dondur=2.5))
for k in range(3):
    a = random.uniform(0, math.tau)
    p0 = Vector((math.cos(a) * 0.5, random.uniform(-1.3, -2.6), math.sin(a) * 0.45))
    yol = egri(p0, Vector((math.cos(a), -0.4, math.sin(a))).normalized(), random.uniform(0.25, 0.5), 1.2, n=6, evre=random.random())
    ky.ekle(tup(yol, lambda u: (0.08 * (1 - u) + 0.005, 0.08 * (1 - u) + 0.005), m=6, bas=0.5, ton=0.3))
ky.kur("kuyruk")

# ---------------------------------------------------------------- 5) kopan parça (kuyruktan düşüp havada kısa yanar)
yol = egri(Vector((0, 0, 0)), Vector((0.3, -0.2, 0.9)).normalized(), 0.45, 1.0, n=7, dalga=0.4, evre=0.2)
tup(yol, lambda u: (0.12 * (1 - u) ** 0.8 + 0.006, 0.12 * (1 - u) ** 0.8 + 0.006), m=8, bas=0.55, ton=0.4).kur("parca")

# ---------------------------------------------------------------- 6) patlama kolları: 3 çeşit, kök merkezde, +Y dışa doğru, ucu yukarı (+Z) kıvrılır
for v in range(3):
    random.seed(30 + v)
    ky = Yap()
    boy = [1.75, 1.45, 1.95][v]
    pts = []
    for i in range(14):
        u = i / 13
        pts.append(Vector((0.18 * math.sin(u * 5 + v * 2) * u, boy * u, 0.05 + 0.75 * u ** 2.2 + 0.12 * math.sin(u * 7 + v) * u)))
    ky.ekle(tup(pts, lambda u: (0.44 * (1 - u) ** 0.7 + 0.01, 0.44 * (1 - u) ** 0.7 + 0.01), m=10, bas=0.5, ton=0.6, evre=v * 0.31))
    for k in range(2):   # yan sürgün diller
        o = pts[5 + k * 3]
        y2 = egri(o, Vector(((-1) ** k * 0.4, 0.85, 0.35)).normalized(), boy * 0.3, 0.0, n=7, evre=random.random())
        y2 = [Vector((p.x, p.y, p.z + 0.4 * (i / 6) ** 2)) for i, p in enumerate(y2)]
        ky.ekle(tup(y2, lambda u: (0.2 * (1 - u) ** 0.8 + 0.006, 0.2 * (1 - u) ** 0.8 + 0.006), m=7, bas=0.5, ton=0.5, kapa_bas=False))
    ky.kur("kol%d" % v)

# ---------------------------------------------------------------- 7) yer halkası: yatay yayılan alçak alev bandı + yukarı kıvrılan diller (yarıçap 1, Godot'ta ölçeklenir)
random.seed(51)
h = Yap()
N = 12
for k in range(N):
    a = k / N * math.tau + random.uniform(-0.1, 0.1)
    r0 = 1.0 + random.uniform(-0.08, 0.08)
    p0 = Vector((math.cos(a) * r0 * 0.75, math.sin(a) * r0 * 0.75, 0.0))
    yon = Vector((math.cos(a) * 0.9, math.sin(a) * 0.9, 0.35)).normalized()
    pts = []
    boy = random.uniform(0.45, 0.9)
    for i in range(9):
        u = i / 8
        pts.append(p0 + Vector((math.cos(a), math.sin(a), 0)) * 0.35 * u + Vector((0, 0, boy * u ** 1.3)) + Vector((-math.sin(a), math.cos(a), 0)) * 0.08 * math.sin(u * 5 + k))
    h.ekle(tup(pts, lambda u: (0.2 * (1 - u) ** 0.8 + 0.008, 0.2 * (1 - u) ** 0.8 + 0.008), m=8, bas=0.45, ton=0.45))
# dilleri birleştiren alçak taban bandı
cember = [Vector((math.cos(i / 36 * math.tau) * 0.82, math.sin(i / 36 * math.tau) * 0.82, 0.05 + 0.04 * math.sin(i * 1.7))) for i in range(38)]
h.ekle(tup(cember, lambda u: (0.2, 0.2), m=6, bas=0.45, ton=0.55))
h.kur("halka")

# ---------------------------------------------------------------- 8) duman öbeği (kat kat, keskin kenarlı; Godot'ta eriyerek kaybolur) 2 çeşit
for v in range(2):
    kutle("duman%d" % v, 0.4, -0.4, 0.42, 0.5, loblar=5 + v, kivrim=6, lob_guc=0.3, kiv_guc=0.12, gurultu=0.16, basik=0.8, evre=0.7 + v * 0.2, m=24, n=16).kur("duman%d" % v)

# ---------------------------------------------------------------- 9) küçük yerde kalan alev dili + 10) taş parçası
random.seed(77)
yol = [Vector((0.04 * math.sin(i), 0.03 * math.cos(i * 1.3), 0.55 * i / 9)) for i in range(10)]
tup(yol, lambda u: (0.13 * (1 - u) ** 0.7 + 0.006, 0.13 * (1 - u) ** 0.7 + 0.006), m=8, bas=0.6, ton=0.5).kur("dil")
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.08)
tas = bpy.context.active_object
tas.name = "tas"
for vx in tas.data.vertices:
    vx.co *= random.uniform(0.6, 1.3)
    vx.co.z *= 0.6
vc = tas.data.color_attributes.new("Col", 'FLOAT_COLOR', 'POINT')
for i in range(len(tas.data.vertices)):
    vc.data[i].color = (0.0, 0.0, 0.0, 1.0)

# ---------------------------------------------------------------- yanık izi dokusu (düzensiz siyah-kahve leke, kenarı kesik)
S = 256
px = [0.0] * (S * S * 4)
for yy_ in range(S):
    for xx in range(S):
        x = xx / S * 2 - 1; z = yy_ / S * 2 - 1
        r = math.hypot(x, z)
        a = math.atan2(z, x)
        sinir = 0.72 + 0.16 * noise.noise(Vector((math.cos(a) * 1.6, math.sin(a) * 1.6, 0.3))) + 0.07 * math.sin(a * 7)
        n2 = noise.noise(Vector((x * 5, z * 5, 1.7)))
        i = (yy_ * S + xx) * 4
        if r < sinir + 0.05 * n2:
            k = r / sinir
            ton = 0.05 if k < 0.55 + 0.15 * n2 else (0.12 if k < 0.85 else 0.2)
            px[i:i + 4] = [ton * 1.25, ton * 0.85, ton * 0.6, 0.92 if k < 0.85 else 0.7]
        elif r < sinir + 0.12 and n2 > 0.1:   # kenarda kopuk lekeler
            px[i:i + 4] = [0.22, 0.15, 0.1, 0.55]
disa_aktar("katon_endan", {"yanik": (S, px)})
if "--onizle" in sys.argv:
    onizle("katon_endan", "F", yerlesim={"parca": (3.2, 0, 1.6), "kol0": (5, 0, 0), "kol1": (6.5, 0, 0), "kol2": (8, 0, 0), "halka": (6.5, -3, 0), "duman0": (9.5, 0, 1.5), "duman1": (9.5, -2, 1.5), "dil": (3.2, -2.5, 0), "tas": (3.2, -3.5, 0)},
           renkler={"duman0": "K", "duman1": "K", "tas": "K"})
