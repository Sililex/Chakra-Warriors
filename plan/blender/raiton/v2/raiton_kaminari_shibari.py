# Raiton: Kaminari Shibari v2 (Raiton rehberi kart 054, palet E): hedef çevresine kapanan elektrik zincirleri.
# İki karşılıklı zincir halkası (bel ve göğüs): oval baklalar, her ikincisi zincir ekseninde çeyrek tur dönük (gerçek zincir dizilişi).
# Baklalar katı (ışık alan 3 bant: dış üst sırt açık, iç yüz koyu); aralarından geçen ince akım lifleri ayrı parça; kilit düğümleri ayrı.
# Fırlatma köprüsü: elden hedefe 1 m kanal (+Y boyunca uzatılır). Çıkış: godot/data/fx_raiton_kaminari_shibari.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r51_60_yardim import *

basla(54)
UP = Vector((0, 0, 1))


def bakla(merkez, teg, dik, uzun=0.11, gen=0.055, kal=0.016, m=7, n=16):
    """Oval bakla (stadyum yolu boyunca tüp). teg: zincir yönü, dik: baklanın düzlem normali"""
    y = Y()
    yan = teg.cross(dik).normalized()
    yol = []
    for i in range(n):
        a = i / n * math.tau
        # stadyum: düz kenarlı oval
        x = math.cos(a) * uzun
        z = math.sin(a) * gen
        yol.append(merkez + teg * x + yan * z)
    halka = []
    for i in range(n):
        p = yol[i]
        t = (yol[(i + 1) % n] - yol[i - 1]).normalized()
        dis = (p - merkez); dis -= t * dis.dot(t); dis.normalize()
        bn = t.cross(dis).normalized()
        hk = []
        for j in range(m):
            b = j / m * math.tau
            q = p + (dis * math.cos(b) + bn * math.sin(b)) * kal
            ust = (dis * math.cos(b) + bn * math.sin(b))
            g = 1.0 if ust.dot(UP) > 0.55 or (math.cos(b) > 0.7 and ust.dot(UP) > 0.0) else 0.3
            r = 0.1 if math.cos(b) < -0.6 else 1.0   # iç yüz koyu
            hk.append(y.nokta(q, r, g, 0.5, (i / n, j / m)))
        halka.append(hk)
    for i in range(n):
        for j in range(m):
            a_, b_ = halka[i][j], halka[i][(j + 1) % m]
            c_, d_ = halka[(i + 1) % n][(j + 1) % m], halka[(i + 1) % n][j]
            y.F.append((a_, b_, c_, d_))   # dış yüz dışa
    return y


def zincir(R, adet, tohum):
    y = Y()
    for k in range(adet):
        a = k / adet * math.tau
        c = Vector((math.cos(a) * R, math.sin(a) * R, 0.03 * math.sin(a * 3 + tohum)))
        teg = Vector((-math.sin(a), math.cos(a), 0))
        dik = UP if k % 2 == 0 else Vector((math.cos(a), math.sin(a), 0))   # her ikinci bakla çeyrek tur
        y.ekle(bakla(c, teg, dik, uzun=R * math.pi / adet * 0.95))
    return y


R0, R1 = 0.5, 0.44
zincir(R0, 14, 0.3).kur("halka0", True)
zincir(R1, 12, 1.1).kur("halka1", True)

# ---------------------------------------------------------------- akım: baklaların arasından geçen ince kırık lif (halka başına iki tur, iç içe)
for h, R in enumerate((R0, R1)):
    a_ = Y()
    for s in range(2):
        pts = []
        for i in range(37):
            a = i / 36 * math.tau
            rr = R + random.uniform(-0.03, 0.03)
            pts.append(Vector((math.cos(a) * rr, math.sin(a) * rr, random.uniform(-0.035, 0.035))))
        a_.ekle(serit(pts, lambda u: 0.008 + 0.004 * math.sin(u * 40), 0.3 if s == 0 else 0.0, s * 0.5, 0.0, 1.0,
                      a_fn=lambda u, s=s: 0.4 if s else 0.8, ref=UP))
    a_.kur("sert_akim%d" % h, True)

# ---------------------------------------------------------------- kilit düğümleri: halkada dört karşılıklı noktada kısa yıldız
for h, R in enumerate((R0, R1)):
    d = Y()
    for k in range(4):
        a = k / 4 * math.tau + h * 0.4
        c = Vector((math.cos(a) * R, math.sin(a) * R, 0))
        for j in range(5):
            b = j / 5 * math.tau
            uc = c + Vector((math.cos(a) * math.cos(b), math.sin(a) * math.cos(b), math.sin(b))) * 0.13 + Vector((math.cos(a), math.sin(a), 0)) * 0.05
            d.ekle(serit(md_yol(c, uc, 2, 0.3), lambda u: 0.012 * (1 - 0.7 * u), 0.6, k / 4, 0.0, 1.0))
    d.kur("sert_dugum%d" % h, True)

# ---------------------------------------------------------------- fırlatma köprüsü: 1 m (+Y)
yol = md_yol(Vector((0, 0, 0)), Vector((0, 1, 0)), 4, 0.18)
fr = serit(yol, lambda u: 0.03 * (1.0 - 0.3 * u), 1.0, 0.0, 0.0, 1.0)
fr.ekle(dallar(yol, 3, 0.12, 0.6, w=0.012, u_aralik=(0.2, 0.8), ince=1))
fr.kur("sert_firlat", True)

disa_aktar("raiton_kaminari_shibari")
if "--onizle" in sys.argv:
    onizle2("raiton_kaminari_shibari", "E",
            yerlesim={"halka0": (0, 0, 0.8), "sert_akim0": (0, 0, 0.8), "sert_dugum0": (0, 0, 0.8),
                      "halka1": (0, 0, 1.25), "sert_akim1": (0, 0, 1.25), "sert_dugum1": (0, 0, 1.25), "sert_firlat": (1.5, 0, 1)},
            acilar=[("yan", (0.5, -4, 1.4), (0.5, 0, 1.0), 2.6), ("ust", (0, -1.2, 4), (0, 0, 1.0), 1.6)],
            govdeler={"halka0": ["E8FCFF", "64CFFF", "225BD7"], "halka1": ["E8FCFF", "64CFFF", "225BD7"]})
