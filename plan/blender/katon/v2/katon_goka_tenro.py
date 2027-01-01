# Katon: Gōka Tenrō v2 (Katon rehberi kart 67, palet S mühür kızılı; kaynak refs/kusa/Great_Fire_Heavenly_Prison.png, Blood Prison son dövüş):
# avuçta kızıl mühür girdabı; avuç göğse basılınca temas noktasından burgulu kızıl mühür bantları uzuvlara yayılır, bütün beden kızıl alev
# ağıyla sarılır; bastırma bitince ağ merkeze çekilip kaybolur (küçük Tenrō damgası kalır: Tenrō sisteminin kendi damgası).
#   avuc   avuç önünde dönen kızıl girdap: altı sivri sarmal kol + akkor göz (eksen +Y)
#   damga  temas mührü: merkezden dışa burgulu halat bantlar (yıldız / çapraz; R = merkezden uzaklık)   XZ düzlemi, ön +Y
#   ag     beden ağı: silindir (yarıçap 1, boy 1) üstünde burgulu halat bantlar; R = temas noktasından (ön, %55 boy) uzaklık
#   yalaz  bedenden yükselen kızıl alev dilleri halkası (yarıçap 1, boy 1)
# Halat görünümü: her bantta köşe tonu çapraz sırayla açık / koyu (keskin bant gölgelendiricide burgu çizgisi olur).
# Eksen: +Y ön (Godot -Z), +Z yukarı. Çıkış godot/data/fx_katon_goka_tenro.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v2_kit import *

basla(67)


def halat(yol, kal, m=6, acik=0.95, koyu=0.42, R=None, ev=None):
    """burgulu halat bant: tup + çapraz açık / koyu ton sırası (R verilirse köşe başına yeniden yazılır)"""
    y = tup(yol, lambda u: (kal * (1 - 0.35 * u) + 0.01, kal * 0.55 * (1 - 0.35 * u) + 0.008), m=m, bas=1.0, ton=acik,
            evre=random.random() if ev is None else ev, dondur=0.0)
    n = len(yol)
    for i in range(n):
        for j in range(m):
            k = i * m + j
            y.B[k] = acik if ((i + j) % 4) < 2 else koyu
            if R:
                y.R[k] = R(y.V[k])
    for k in range(n * m, len(y.V)):
        if R:
            y.R[k] = R(y.V[k])
    return y


# ---------------------------------------------------------------- 1) avuç girdabı
a = Yap()
for k in range(6):
    a0 = k / 6 * math.tau
    pts = []
    for i in range(9):
        u = i / 8
        an = a0 + u * 2.4
        r = 0.05 + 0.42 * u
        pts.append(Vector((math.cos(an) * r, -0.06 * u, math.sin(an) * r)))
    a.ekle(tup(pts, lambda u: (0.05 + 0.07 * math.sin(u * math.pi), 0.025), m=4, bas=1.0, ton=0.8 - 0.35 * (k % 2), evre=k * 0.17))
a.ekle(kutle("_", 0.08, -0.12, 0.12, 1.1, loblar=3, kivrim=4, m=8, n=5, evre=0.4))
a.kur("avuc")

# ---------------------------------------------------------------- 2) temas mührü: yıldız / çapraz burgulu bantlar (merkez 0, uç 1 m)
d = Yap()
for k in range(7):
    an = k / 7 * math.tau + random.uniform(-0.15, 0.15)
    boy = random.uniform(0.75, 1.05)
    pts = [Vector((math.cos(an + 0.25 * u) * boy * u, 0.02 * math.sin(u * 5), math.sin(an + 0.25 * u) * boy * u)) for u in [i / 9 for i in range(10)]]
    d.ekle(halat(pts, 0.07, m=6, R=lambda p: min(1.0, p.length)))
cem = [Vector((math.cos(i / 24 * math.tau) * 0.26, 0.01, math.sin(i / 24 * math.tau) * 0.26)) for i in range(25)]
d.ekle(halat(cem, 0.05, m=5, R=lambda p: 0.26))
d.kur("damga")

# ---------------------------------------------------------------- 3) beden ağı: silindir yüzünde temastan dağılan burgulu bantlar
TEMAS = Vector((0.0, 1.0, 0.55))


def uzak(p):
    return min(1.0, (p - TEMAS).length / 1.6)


g = Yap()
for k in range(8):   # temastan çevreye sarılan bantlar: açı ilerler, boy iner / çıkar
    hedef_z = [0.05, 0.2, 0.35, 0.95, 1.0, 0.75, 0.1, 0.5][k]
    yon = 1 if k % 2 else -1
    sw = random.uniform(1.6, 2.8)
    pts = []
    for i in range(14):
        u = i / 13
        an = math.pi / 2 + yon * sw * u
        z = 0.55 + (hedef_z - 0.55) * u + 0.04 * math.sin(u * 7 + k)
        pts.append(Vector((math.cos(an) * 1.0, math.sin(an) * 1.0, z)))
    g.ekle(halat(pts, 0.06, m=5, R=uzak))
for zz in (0.3, 0.78):   # iki kuşak
    pts = [Vector((math.cos(i / 28 * math.tau + 1.57) * 1.02, math.sin(i / 28 * math.tau + 1.57) * 1.02, zz + 0.03 * math.sin(i * 0.9))) for i in range(29)]
    g.ekle(halat(pts, 0.05, m=5, R=uzak))
g.kur("ag")

# ---------------------------------------------------------------- 4) bedenden yükselen kızıl diller
yl = Yap()
for k in range(9):
    an = k / 9 * math.tau + random.uniform(-0.2, 0.2)
    z0 = random.uniform(0.0, 0.5)
    boy = random.uniform(0.45, 0.8)
    ev = random.random()
    pts = [Vector((math.cos(an) * (1.0 + 0.1 * u), math.sin(an) * (1.0 + 0.1 * u), z0 + boy * u)) + Vector((0.06 * math.sin(u * 6 + ev * 5), 0, 0)) for u in [i / 6 for i in range(7)]]
    yl.ekle(tup(pts, lambda u: (0.2 * (1 - u) ** 0.8 + 0.006, 0.08 * (1 - u) ** 0.8 + 0.004), m=5, bas=1.0, ton=0.7, evre=ev))
yl.kur("yalaz")

disa_aktar("katon_goka_tenro")
if "--onizle" in sys.argv:
    import k65_onizle
    k65_onizle.onizle("katon_goka_tenro", "S",
                      yerlesim={"avuc": (-2.6, 0, 1.0), "damga": (0, 0, 1.0), "ag": (2.8, 0, 0), "yalaz": (5.4, 0, 0)},
                      acilar=[("on", (1.4, 9, 0.7), (1.4, 0, 0.7), 9.0), ("capraz", (6, 7, 4), (1.4, 0, 0.6), 9.0)])
