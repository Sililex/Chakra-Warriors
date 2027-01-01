# Suiton: Hōmatsu Rappa v2 (Suiton rehberi kart 045): önden gelen köpük dalgası ve kaygan tortu (palet B).
# kopuk0/1: yuvarlanan iri köpük adası (birbirine kaynamış kabarcık tümsekleri, altı basık); taban: beyaz, parçalı (delikli) kaygan tortu,
# kenarı net sırt; kabarcik: tek kabarcık (üstte uzun soğuk yay); akis: ağız çıkışında kabarcık karışmış berrak su dili; kirinti: küçük köpük.
# Çıkış: godot/data/fx_suiton_homatsu_rappa.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from s41_yardim import *

basla(45)


def ada(tohum, R, nk=11):
    rnd = random.Random(tohum)
    mer = []
    for _ in range(nk):
        z = rnd.uniform(-0.3, 1.0); a = rnd.uniform(0, math.tau)
        mer.append((Vector((math.sqrt(1 - z * z) * math.cos(a), math.sqrt(1 - z * z) * math.sin(a), z)), rnd.uniform(0.55, 0.85)))
    def f(u, v):
        a = v * math.tau
        th = u * math.pi
        n = Vector((math.sin(th) * math.cos(a), math.sin(th) * math.sin(a), math.cos(th)))
        # kabarcık tümsekleri: birkaç frekansta yuvarlak lob (sivri değil)
        b = max(math.exp(-((n - c).length / w) ** 2 * 1.3) for c, w in mer)
        r = R * (0.72 + 0.32 * b)
        p = n * r
        if p.z < -0.25 * R:
            p.z = -0.25 * R + (p.z + 0.25 * R) * 0.25   # altı basık (yere oturur)
        g = 0.75 if (b < 0.1) else 0.0              # tümsek aralarındaki dar kenarda ince renk yansıması
        return p, u, g, 0.5, 0.6 + 0.4 * (1 - u)
    return f
yuzey(ada(1.3, 0.6), 16, 24).kur("kopuk0", kapali=True)
yuzey(ada(4.7, 0.6), 16, 24).kur("kopuk1", kapali=True)
yuzey(ada(8.1, 0.18, 5), 8, 10).kur("kirinti", kapali=True)


# taban: loblu düz tortu (yarıçap 1), A gürültülü → Godot'ta sonum ~0.35'te parçalı delikler; kenar sırtı net
def taban(u, v):
    a = v * math.tau
    R = 0.9 + 0.12 * noise.noise(Vector((math.cos(a) * 1.5, math.sin(a) * 1.5, 0.2))) + 0.05 * math.sin(a * 7)
    r = R * u
    z = 0.03 + (0.06 * math.sin((u - 0.86) / 0.14 * math.pi) if u > 0.86 else 0.01 * noise.noise(Vector((r * math.cos(a) * 4, r * math.sin(a) * 4, 1))))
    p = Vector((math.cos(a) * r, math.sin(a) * r, z))
    hn = noise.noise(Vector((p.x * 2.6, p.y * 2.6, 3.3)))
    A = 0.62 + 0.55 * hn if u < 0.86 else 1.0          # kenar sırtı sağlam kalır, iç parçalı
    g = 0.75 if 0.9 < u < 0.97 else 0.0
    return p, u, g, 0.5, max(0.0, min(1.0, A))
yuzey(taban, 10, 40, kutup=False).kur("taban")


def kab(u, v):
    a = v * math.tau
    th = u * math.pi
    n = Vector((math.sin(th) * math.cos(a), math.sin(th) * math.sin(a), math.cos(th)))
    g = 0.8 if (0.18 < th < 0.75 and math.cos(a) > 0.2) else 0.0      # üstte uzun yay
    return n * 0.1, u, g, 0.5, 1.0
yuzey(kab, 8, 10).kur("kabarcik", kapali=True)


# ağız çıkışı: ileri-aşağı 1.3 m berrak su dili, içinde beyaz kabarcık lekeleri (G)
yol = [Vector((0.03 * math.sin(i), 1.3 * i / 9, -0.45 * (i / 9) ** 1.6)) for i in range(10)]
t = tup(yol, lambda u: (0.09 + 0.22 * u, 0.08 + 0.16 * u), m=10, bas=1.0, ton=0.5)
y = Y()
for i in range(len(t.V)):
    p = t.V[i]
    hn = noise.noise(p * 7.0)
    y.nokta(p, t.R[i], 0.8 if hn > 0.25 else 0.0, 0.5, t.UV[i], 1.0 - 0.8 * t.R[i])
y.F = t.F
y.kur("akis", kapali=True)

disa_aktar("suiton_homatsu_rappa")
if "--onizle" in sys.argv:
    onizle_su("suiton_homatsu_rappa", "B", yerlesim={"kopuk0": (0, 0, 0.5), "kopuk1": (1.3, 0.3, 0.5), "kirinti": (2.2, 0, 0.2), "taban": (0.6, 0, 0), "kabarcik": (-1.2, 0, 1.2), "akis": (-2.5, -1, 1.5)},
              acilar=[("capraz", (-5, -5, 4), (0.5, 0, 0.4), 5.5), ("ust", (0.7, 0.2, 9), (0.6, 0, 0), 3.0)])
