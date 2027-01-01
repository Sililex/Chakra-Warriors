# Enton: Susanoo Kagutsuchi no Yumiya v2 (Katon rehberi kart 43, palet B): dev yaydan çıkan siyah ok ve arkasındaki iki kesik iz.
# ok: düz, dar, köşeli gövde (silindir değil: dört yüzlü ince bıçak kesiti) + sivri köşeli uç + kuyrukta kara alev tüyleri (+Y ileri, boy 1.4).
# sarim: uca sarılan kara alev, TERS kancalı diller (geriye kıvrılıp uca doğru kanca atar).
# iz: okun arkasında iki paralel, kesik kenarlı ince şerit (boy 1; oyunda gerçek temas uzunluğuna ölçeklenir, doku sıkıştırılmaz: kesikler köşe başına).
# yildiz: vuruşta uçtan dışa açılan dikenli Enton yıldızı (yarıçap 1). Çıkış: godot/data/fx_susanoo_kagutsuchi_no_yumiya.bin
# Oyuna BAĞLANMADI (Susanoo bedeni / yay pozu Susanoo sisteminde; ayrıntı rapor).
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v2_kit import *

basla(43)

# ---------------------------------------------------------------- 1) ok gövdesi: elmas kesitli ince bıçak + köşeli uç + kara alev tüyleri
o = Yap()
L = 1.4
kes = [(0.022, 0), (0, 0.012), (-0.022, 0), (0, -0.012)]   # elmas kesit (x, z)
hal = []
for i, y in enumerate((-0.62, 0.48)):
    hk = [o.nokta(Vector((x, y, z)), 0.0 if i == 0 else 0.3, 0.1, 0.3, (i, j / 4)) for j, (x, z) in enumerate(kes)]
    hal.append(hk)
for j in range(4):
    o.F.append((hal[0][j], hal[0][(j + 1) % 4], hal[1][(j + 1) % 4], hal[1][j]))
# uç: dört kanatlı sivri köşeli baş
bas = [Vector((0.09, 0.5, 0)), Vector((0, 0.5, 0.03)), Vector((-0.09, 0.5, 0)), Vector((0, 0.5, -0.03))]
ust = o.nokta(Vector((0, 0.8, 0)), 0.6, 0.1, 0.9, (1, 0.5))
bi = [o.nokta(p, 0.4, 0.1, 0.6, (0.9, j / 4)) for j, p in enumerate(bas)]
geri = [o.nokta(Vector((p.x * 0.6, 0.44, p.z * 0.6)), 0.35, 0.1, 0.4, (0.85, j / 4)) for j, p in enumerate(bas)]
for j in range(4):
    o.F.append((bi[j], bi[(j + 1) % 4], ust))
    o.F.append((geri[j], geri[(j + 1) % 4], bi[(j + 1) % 4], bi[j]))
# kuyruk tüyleri: geriye savrulan, uçları ters kanca kara alev dilleri
for k in range(4):
    a = k * math.pi / 2 + math.pi / 4
    p0 = Vector((math.cos(a) * 0.02, -0.5, math.sin(a) * 0.02))
    pts = [p0 + Vector((math.cos(a) * 0.12 * u ** 0.8, -0.32 * u, math.sin(a) * 0.12 * u ** 0.8)) + Vector((-math.sin(a), 0, math.cos(a))) * 0.05 * u ** 2 for u in [i / 6 for i in range(7)]]
    o.ekle(tup(pts, lambda u: (0.04 * (1 - u) ** 0.7 + 0.004, 0.012), m=4, bas=1.0, ton=0.35))
o.kur("ok")

# ---------------------------------------------------------------- 2) uca sarılan kara alev: geriye akıp TERS kanca atan diller
s = Yap()
for k in range(6):
    a = k / 6 * math.tau + random.uniform(-0.2, 0.2)
    pts = []
    for i in range(10):
        u = i / 9
        r = 0.035 + 0.06 * math.sin(u * math.pi) + 0.02 * u
        y = 0.62 - 0.55 * u
        aa = a + 1.6 * u
        p = Vector((math.cos(aa) * r, y, math.sin(aa) * r))
        if u > 0.75:   # ters kanca: uç ileri ve içeri döner
            w = (u - 0.75) / 0.25
            p += Vector((-math.cos(aa) * 0.06 * w, 0.12 * w * w, -math.sin(aa) * 0.06 * w))
        pts.append(p)
    s.ekle(tup(pts, lambda u: (0.045 * math.sin(math.pi * min(1, 0.15 + 0.85 * u)) ** 0.6 + 0.004,) * 2, m=5, bas=0.5, ton=0.5, dondur=0.5))
s.kur("sarim")

# ---------------------------------------------------------------- 3) iki kesik iz: paralel ince şeritler (y 0 → -1), kenarı basamaklı kesik
z = Yap()
for sg in (1, -1):
    N = 24
    ilk = len(z.V)
    for i in range(N + 1):
        u = i / N
        x0 = sg * 0.07
        kes_ = 0.012 if (i % 3) else 0.004              # kesik kenar: her üçüncü adımda daralır
        gen = (0.018 + kes_) * (1 - u) ** 0.6 + 0.002
        y = -u
        z.nokta(Vector((x0 - gen, y, 0)), u, 0.2 * sg, 0.45, (u, 0.0))
        z.nokta(Vector((x0 + gen, y, 0)), u, 0.2 * sg, 0.45, (u, 1.0))
    for i in range(N):
        a_ = ilk + i * 2
        z.F.append((a_, a_ + 1, a_ + 3, a_ + 2))
z.kur("iz")

# ---------------------------------------------------------------- 4) dikenli Enton yıldızı: 9 diken dışa (yarıçap 1), geri kancalı + iç çekirdek
y_ = Yap()
for k in range(9):
    a = k / 9 * math.tau + random.uniform(-0.1, 0.1)
    el = random.uniform(-0.35, 0.55)
    d = Vector((math.cos(a) * math.cos(el), math.sin(el), math.sin(a) * math.cos(el)))
    boy = random.uniform(0.75, 1.05)
    pts = []
    for i in range(8):
        u = i / 7
        p = d * boy * u
        if u > 0.7:   # ters kanca
            w = (u - 0.7) / 0.3
            yan = d.cross(Vector((0, 0, 1)) if abs(d.z) < 0.9 else Vector((1, 0, 0))).normalized()
            p += yan * 0.12 * w * w - d * 0.08 * w
        pts.append(p)
    y_.ekle(tup(pts, lambda u: (0.13 * (1 - u) ** 0.9 + 0.006, 0.13 * (1 - u) ** 0.9 + 0.006), m=5, bas=0.7, ton=0.55))
y_.ekle(kutle("c", 0.25, -0.25, 0.25, 0.3, loblar=5, kivrim=4, lob_guc=0.25, kiv_guc=0.1, gurultu=0.06, basik=0.7, evre=0.2, m=12, n=8))
y_.kur("yildiz")

bpy.context.view_layer.update()
disa_aktar("susanoo_kagutsuchi_no_yumiya")
if "--onizle" in sys.argv:
    from grup_onizle import grup_onizle
    grup_onizle("susanoo_kagutsuchi_no_yumiya", "B", {"ok": ["ok", "sarim", "iz"], "yildiz": ["yildiz"]},
                olcek={"ok": 2.2, "yildiz": 3.0}, acilar=("yan", "capraz", "ust"))
