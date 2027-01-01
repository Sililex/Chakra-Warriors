# Katon: Karyūdan v2 (Katon rehberi kart 39, palet F): SABİT ejder ağzından atılan ayrı alev çekirdekleri.
# Ejder başı (kök = boğaz, oyuncunun ağzında; +Y ileri): üst çene + kaşlar + geriye kıvrık boynuzlar + yele + bıyık + dişler;
# alt çene AYRI parça (menteşe kökte, oyunda her atışta açılıp kapanır, baş yerinde kalır); damak ayrı (atışta aydınlanır, sonra soğur).
# Mermi: iğ biçimli ayrı çekirdek + iki kısa burgu dil (ejder mermiyle UÇMAZ). Çarpma: mermi ileri doğru üç dilime yarılır. Uzun yanık izi.
# Çıkış: godot/data/fx_katon_karyudan.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v2_kit import *

basla(39)


def tasi(y, d):
    for i in range(len(y.V)):
        y.V[i] = y.V[i] + Vector(d)
    return y


def olc(y, s):
    for i in range(len(y.V)):
        v = y.V[i]
        y.V[i] = Vector((v.x * s[0], v.y * s[1], v.z * s[2]))
    return y


def kalin(r0, r1=0.006, us=0.9):
    return lambda u: (r0 * (1 - u) ** us + r1, r0 * (1 - u) ** us + r1)


# ---------------------------------------------------------------- 1) üst çene + kafatası (burun önde basık, kafa arkada geniş)
b = Yap()
b.ekle(tasi(olc(kutle("u", 1.25, -0.05, 0.36, 0.7, loblar=3, kivrim=5, lob_guc=0.1, kiv_guc=0.05, gurultu=0.05, basik=0.45, evre=0.3, m=16, n=12),
                (1.0, 1.0, 0.55)), (0, 0, 0.14)))
# kaşlar: gözün üstünde gerilmiş kalın sırt, geriye ve yukarı kalkar
for s in (1, -1):
    yol = [Vector((s * (0.16 + 0.05 * u), 0.82 - 0.55 * u, 0.25 + 0.2 * u ** 1.5)) for u in [i / 7 for i in range(8)]]
    b.ekle(tup(yol, kalin(0.085, 0.01, 0.7), m=6, bas=0.6, ton=0.62))
    # boynuz: kaştan geriye kıvrık, ucu yukarı
    yol = [Vector((s * (0.18 + 0.2 * u), 0.3 - 0.95 * u, 0.36 + 0.55 * u ** 1.6)) for u in [i / 8 for i in range(9)]]
    b.ekle(tup(yol, kalin(0.09, 0.006, 1.0), m=6, bas=0.8, ton=0.5))
    # bıyık: burun yanından geriye-aşağı uzun ince kıvrım
    yol = [Vector((s * (0.2 + 0.25 * u), 1.05 - 1.2 * u, 0.06 - 0.35 * math.sin(u * 2.4))) for u in [i / 9 for i in range(10)]]
    b.ekle(tup(yol, kalin(0.04, 0.004, 0.8), m=5, bas=0.7, ton=0.45))
    # dişler: üst çeneden aşağı iki sivri diş
    for dy in (1.0, 0.72):
        b.ekle(tup([Vector((s * 0.15, dy, 0.02)), Vector((s * 0.15, dy + 0.01, -0.07)), Vector((s * 0.14, dy + 0.02, -0.16))], kalin(0.035, 0.002), m=4, bas=1.0, ton=0.95))
# yele: başın arkasından geriye savrulan alev dilleri (kökte kalın)
for k in range(6):
    a = math.radians(-60 + k * 24 + random.uniform(-6, 6))
    p0 = Vector((math.sin(a) * 0.26, 0.05, 0.18 + math.cos(a) * 0.22))
    yon = Vector((math.sin(a) * 0.6, -0.5, math.cos(a) * 0.7)).normalized()
    yol = egri(p0, yon, random.uniform(0.6, 1.0), 3.0, n=7, dalga=0.4, evre=random.random())
    b.ekle(tup(yol, kalin(0.13, 0.008, 0.85), m=6, bas=0.5, ton=0.42, dondur=0.6))
b.kur("bas")

# ---------------------------------------------------------------- 2) alt çene: ayrı; menteşe kökte (0, 0.12, 0), ağız kapalıyken üst çenenin altında
c = tasi(olc(kutle("c", 1.1, 0.12, 0.26, 0.6, loblar=3, kivrim=4, lob_guc=0.08, kiv_guc=0.04, gurultu=0.04, basik=0.5, evre=0.6, m=12, n=9),
             (0.95, 1.0, 0.42)), (0, 0, -0.1))
for s in (1, -1):
    c.ekle(tup([Vector((s * 0.12, 0.95, -0.04)), Vector((s * 0.12, 0.96, 0.04)), Vector((s * 0.11, 0.97, 0.12))], kalin(0.03, 0.002), m=4, bas=1.0, ton=0.95))
# çene altı sakal dilleri
for k in range(3):
    yol = egri(Vector(((k - 1) * 0.1, 0.6 - k * 0.12, -0.18)), Vector(((k - 1) * 0.2, -0.3, -0.9)).normalized(), 0.45, 2.2, n=6, evre=random.random())
    c.ekle(tup(yol, kalin(0.07, 0.005), m=5, bas=0.6, ton=0.38))
c.kur("cene")

# ---------------------------------------------------------------- 3) damak: ağzın içinde parlak yassı şerit (atışta açılır, sonra soğur)
d = tasi(olc(kutle("d", 1.05, 0.15, 0.2, 1.0, loblar=2, kivrim=3, lob_guc=0.05, kiv_guc=0.03, gurultu=0.02, basik=0.6, evre=0.1, m=10, n=6),
             (1.0, 1.0, 0.25)), (0, 0, 0.0))
d.kur("damak")

# ---------------------------------------------------------------- 4) mermi: iğ biçimli çekirdek + iki burgu dil (−Y geriye)
m = Yap()
m.ekle(kutle("m", 0.35, -0.75, 0.17, 0.95, loblar=3, kivrim=4, lob_guc=0.1, kiv_guc=0.05, gurultu=0.03, basik=0.6, evre=0.2, m=10, n=8))
for h in range(2):
    pts = []
    for i in range(10):
        u = i / 9
        a = u * math.tau * 1.2 + h * math.pi
        pts.append(Vector((math.cos(a) * 0.12 * (0.5 + u), 0.05 - 1.4 * u, math.sin(a) * 0.12 * (0.5 + u))))
    m.ekle(tup(pts, kalin(0.07, 0.004, 1.0), m=5, bas=0.6, ton=0.55))
m.kur("mermi")

# ---------------------------------------------------------------- 5) yarılma: üç dilim, temas noktasından ileri (+Y) ve dışa açılır
yr = Yap()
for k in range(3):
    a = k / 3 * math.tau + 0.3
    yon = Vector((math.cos(a) * 0.55, 1.0, math.sin(a) * 0.55)).normalized()
    yol = egri(Vector((0, 0, 0)), yon, 1.3, -0.6, n=8, dalga=0.3, evre=k * 0.3)
    yr.ekle(tup(yol, kalin(0.2, 0.008, 0.75), m=6, bas=0.4, ton=0.6, dondur=0.5))
for k in range(5):   # kısa kırık kıvılcım dilleri
    a = random.uniform(0, math.tau)
    yon = Vector((math.cos(a) * 0.9, random.uniform(0.2, 0.8), math.sin(a) * 0.9)).normalized()
    yr.ekle(tup(egri(Vector((0, 0.1, 0)), yon, random.uniform(0.4, 0.7), 0.0, n=5), kalin(0.06, 0.004), m=4, bas=0.5, ton=0.8))
yr.kur("yarik")

bpy.context.view_layer.update()

# ---------------------------------------------------------------- uzun yanık izi (atış yönünde uzayan, ucu çatallı)
S = 256
px = [0.0] * (S * S * 4)
for yy_ in range(S):
    for xx in range(S):
        x = xx / S * 2 - 1; z = yy_ / S * 2 - 1
        w = 0.32 * (1 - abs(z) ** 2) + 0.05 * noise.noise(Vector((x * 3, z * 4, 0.5)))
        i = (yy_ * S + xx) * 4
        if abs(x) < w and abs(z) < 0.95:
            k = abs(x) / max(w, 0.01)
            ton = 0.05 if k < 0.5 else (0.12 if k < 0.85 else 0.2)
            px[i:i + 4] = [ton * 1.3, ton * 0.85, ton * 0.55, 0.9 if k < 0.85 else 0.65]
disa_aktar("katon_karyudan", {"yanik": (S, px)})
if "--onizle" in sys.argv:
    from grup_onizle import grup_onizle
    bpy.data.objects["cene"].rotation_euler = (math.radians(-28), 0, 0)   # önizlemede ağız açık
    bpy.data.objects["cene"].location = (0, 0, 0)
    grup_onizle("katon_karyudan", "F", {"bas": ["bas", "cene", "damak"], "mermi": ["mermi"], "yarik": ["yarik"]},
                olcek={"bas": 3.2, "mermi": 2.4, "yarik": 3.0}, yuk={"bas": 0.1}, acilar=("yan", "capraz", "on"))
