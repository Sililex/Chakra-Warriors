# Katon: Tenrō v2 (Katon rehberi kart 42, palet S): göğüste kapalı bir ateş mührü, kaçışta içten yanan çizgiler.
# Hedefin göğüs kemiği uzayında (eski bant ile aynı gövde elipsi: x yarı ekseni ~0.21, ön-arka ~0.165; z -0.42..0.32; ön = +Y).
# damga: avucun bastığı yerde kapalı mühür (halka + köşeli parmaklık + iç kare), hep görünür.
# formul: damgadan açılan KÖŞELİ formül çizgileri (yatay / dikey basamaklı yollar + kısa yazı çentikleri), gövdeyi sarıp sırtta buluşur.
#   köşe rengi R = damgadan yol boyu uzaklık (0..1): oyunda açılma (damgadan dışa), içten dışa yanma, uçlardan silinme bununla.
#   UV.y = şerit enine (0..1): ortası kızıl, kenarı koyu bordo.
# alev: tutuşmada gövdeden fışkıran kıvrık diller (R kökten uca). Çıkış: godot/data/fx_katon_tenro.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v2_kit import *

basla(42)
AX, BY = 0.212, 0.168
KAL = 0.0105   # şerit yarı genişliği


def yuzey(th, z, dis=0.0):
    """gövde elipsi üstünde nokta + dış normal (th = 0 ön, + sağ)"""
    n = Vector((math.sin(th) / AX, math.cos(th) / BY, 0)).normalized()
    p = Vector((math.sin(th) * AX, math.cos(th) * BY, z)) + n * dis
    return p, n


class Serit:
    def __init__(s):
        s.y = Yap()

    def yol(s, noktalar, d0, kal=KAL, adim=0.012):
        """noktalar: [(th, z)], köşeli çoklu çizgi; d0 = başlangıçtaki yol uzaklığı (m). Döner: bitişteki uzaklık"""
        d = d0
        for (t0, z0), (t1, z1) in zip(noktalar[:-1], noktalar[1:]):
            p0, _ = yuzey(t0, z0)
            p1, _ = yuzey(t1, z1)
            boy = (p1 - p0).length
            n = max(1, int(boy / adim))
            sol, sag = [], []
            for i in range(n + 1):
                u = i / n
                th = t0 + (t1 - t0) * u
                z = z0 + (z1 - z0) * u
                p, nr = yuzey(th, z, 0.004)
                q, _ = yuzey(t0 + (t1 - t0) * min(1, u + 0.01), z0 + (z1 - z0) * min(1, u + 0.01), 0.004)
                tg = (q - p).normalized() if (q - p).length > 1e-6 else Vector((0, 0, 1))
                yn = nr.cross(tg).normalized()
                dd = d + boy * u
                sol.append(s.y.nokta(p - yn * kal, dd, 0.0, 0.0, (dd, 0.0)))
                sag.append(s.y.nokta(p + yn * kal, dd, 0.0, 0.0, (dd, 1.0)))
            for i in range(n):
                s.y.F.append((sol[i], sol[i + 1], sag[i + 1], sag[i]))
            d += boy
        return d

    def centik(s, th, z, d, dik=True, boy=0.03):
        """yazı çentiği: yola dik kısa çizgi (köşeli formül yazısı)"""
        if dik:
            return s.yol([(th, z - boy / 2), (th, z + boy / 2)], d, kal=KAL * 0.55, adim=0.03)
        dt = boy / AX
        return s.yol([(th - dt / 2, z), (th + dt / 2, z)], d, kal=KAL * 0.55, adim=0.03)


# ---------------------------------------------------------------- 1) formül çizgileri (iki yan simetrik)
f = Serit()
Z0 = 0.05
TUM = []
for sg in (1, -1):
    # a) omuza basamaklı çapraz yol → omuz üstünden sırta
    yol = [(0.18 * sg, Z0), (0.18 * sg, 0.12), (0.45 * sg, 0.12), (0.45 * sg, 0.2), (0.75 * sg, 0.2), (0.75 * sg, 0.29), (1.25 * sg, 0.29), (1.25 * sg, 0.22), (2.2 * sg, 0.22), (2.2 * sg, 0.12), (math.pi * sg, 0.12)]
    TUM.append((yol, 0.09))
    # b) kalçaya basamaklı çapraz yol → yandan sırta
    yol = [(0.18 * sg, Z0), (0.18 * sg, -0.04), (0.38 * sg, -0.04), (0.38 * sg, -0.16), (0.7 * sg, -0.16), (0.7 * sg, -0.28), (1.05 * sg, -0.28), (1.05 * sg, -0.38), (1.9 * sg, -0.38), (1.9 * sg, -0.25), (math.pi * sg, -0.25)]
    TUM.append((yol, 0.09))
    # c) bel çevresi: yatay kuşak, aralarda kısa basamaklar
    yol = [(0.18 * sg, Z0), (0.6 * sg, Z0), (0.6 * sg, 0.0), (1.4 * sg, 0.0), (1.4 * sg, 0.06), (2.4 * sg, 0.06), (2.4 * sg, -0.02), (math.pi * sg, -0.02)]
    TUM.append((yol, 0.09))
uzun = []
for yol, d0 in TUM:
    d1 = f.yol(yol, d0)
    uzun.append(d1)
    # her basamak köşesinde yazı çentikleri (iki-üç kısa dik çizgi)
    d = d0
    for (t0, z0), (t1, z1) in zip(yol[:-1], yol[1:]):
        p0, _ = yuzey(t0, z0); p1, _ = yuzey(t1, z1)
        boy = (p1 - p0).length
        yatay = abs(z1 - z0) < 1e-4
        n = int(boy / 0.05)
        for i in range(1, n):
            u = i / n
            th = t0 + (t1 - t0) * u; z = z0 + (z1 - z0) * u
            if yatay:
                f.centik(th, z + (0.022 if i % 2 else -0.022), d + boy * u, dik=True, boy=0.022)
            else:
                f.centik(th + (0.1 if i % 2 else -0.1), z, d + boy * u, dik=False, boy=0.018)
        d += boy
DMAX = max(uzun)
# R'yi 0..1'e indir (damga 0, en uzak uç 1)
for i in range(len(f.y.R)):
    f.y.R[i] = min(1.0, f.y.R[i] / DMAX)
    f.y.UV[i] = (f.y.R[i], f.y.UV[i][1])
f.y.kur("formul")

# ---------------------------------------------------------------- 2) damga: ön göğüste kapalı mühür (ön düzlemde, +Y'ye bakar)
dm = Yap()
CY = BY + 0.006
def halka_s(r, kal, n=28):
    ilk = len(dm.V)
    for i in range(n + 1):
        a = i / n * math.tau
        for k, rr in enumerate((r - kal, r + kal)):
            dm.nokta(Vector((math.cos(a) * rr, CY, Z0 + math.sin(a) * rr)), 0.0, 0.0, 0.0, (0.0, float(k)))
    for i in range(n):
        o = ilk + i * 2
        dm.F.append((o, o + 2, o + 3, o + 1))
def cubuk(p0, p1, kal):
    a = Vector((p0[0], CY, p0[1])); b = Vector((p1[0], CY, p1[1]))
    yn = Vector((-(p1[1] - p0[1]), 0, p1[0] - p0[0])).normalized() * kal
    o = len(dm.V)
    for p, k in ((a - yn, 0.0), (b - yn, 0.0), (b + yn, 1.0), (a + yn, 1.0)):
        dm.nokta(p, 0.0, 0.0, 0.0, (0.0, k))
    dm.F.append((o, o + 1, o + 2, o + 3))
halka_s(0.085, 0.009)
halka_s(0.055, 0.006)
for k in range(4):   # köşeli parmaklık: dört dik kol halkaya ulaşır
    a = k * math.pi / 2 + math.pi / 4
    cubuk((math.cos(a) * 0.02, Z0 + math.sin(a) * 0.02), (math.cos(a) * 0.08, Z0 + math.sin(a) * 0.08), 0.006)
for (x0, z0, x1, z1) in ((-0.022, -0.022, 0.022, -0.022), (0.022, -0.022, 0.022, 0.022), (0.022, 0.022, -0.022, 0.022), (-0.022, 0.022, -0.022, -0.022)):
    cubuk((x0, Z0 + z0), (x1, Z0 + z1), 0.005)   # iç kare
# damga gövdeye otursun: düzlemi elipse doğru hafif bük (x büyüdükçe geri)
for i, v in enumerate(dm.V):
    th = math.asin(max(-1, min(1, v.x / AX)))
    dm.V[i] = Vector((v.x, math.cos(th) * BY + 0.006, v.z))
dm.kur("damga")

# ---------------------------------------------------------------- 3) içten yanma dilleri (gövde yüzeyinden çıkıp yukarı kıvrılır)
al = Yap()
for k in range(9):
    th = k / 9 * math.tau + random.uniform(-0.2, 0.2)
    z0 = random.uniform(-0.35, 0.25)
    p0, n0 = yuzey(th, z0, 0.0)
    pts = []
    boy = random.uniform(0.6, 1.15)
    for i in range(9):
        u = i / 8
        p = p0 + n0 * (0.12 * math.sin(u * 2.5)) + Vector((0, 0, boy * u)) + Vector((-n0.y, n0.x, 0)) * 0.08 * math.sin(u * 5 + k)
        pts.append(p)
    al.ekle(tup(pts, lambda u: (0.075 * math.sin(math.pi * min(1, 0.2 + 0.8 * u)) ** 0.7 + 0.008,) * 2, m=6, bas=0.6, ton=0.62, dondur=0.6))
al.kur("alev")

bpy.context.view_layer.update()
disa_aktar("katon_tenro")
print("FORMUL_YOL_M", round(DMAX, 3))
if "--onizle" in sys.argv:
    from grup_onizle import grup_onizle
    grup_onizle("katon_tenro", "S", {"damga": ["formul", "damga"], "alev": ["alev", "formul", "damga"]},
                renkler={"alev": "F"}, olcek={"damga": 1.0, "alev": 2.6}, yuk={"damga": -0.05, "alev": 0.3}, acilar=("on", "yan", "capraz"))
