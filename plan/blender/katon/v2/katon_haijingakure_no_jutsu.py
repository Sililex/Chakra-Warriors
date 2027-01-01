# Katon: Haijingakure no Jutsu v2 (Katon rehberi kart 20, palet K): içinde sönük közler yüzen GENİŞ KÜL ÖRTÜSÜ.
# Büyük mat katmanlar altta sık (kul_alt, 3 çeşit, yassı, loblu, kesik kenarlı), üstte aralıklı öbekler (kul_ust, 2 çeşit);
# altı koyu üstü açık (K: #382F34 → #796458 → #CCA079). Kullanıcıya bağlı kısa katman: omuz-çene dönüşüyle görüş hattına
# serilen kavisli kül bandı (serpinti). Temasta küçük yerel kızarma (kizar: alçak kor öbeği, F). Kül izi dokusu.
# Mühür / boş el yok. Çıkış: godot/data/fx_katon_haijingakure_no_jutsu.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v2_kit import *
from k16_22_yardim import *
from firca_kit import darbe

ID = "katon_haijingakure_no_jutsu"
basla(20)


def ust_acik(y, z0, z1):
    """altı koyu üstü açık: B kanalı yükseklikle"""
    return b_kanal(y, lambda b, p, r: 0.25 + 0.7 * max(0.0, min(1.0, (p.z - z0) / (z1 - z0))))


# ---------------------------------------------------------------- 1) alt katmanlar: merkez çevresinde dolanan, dışa devrilen alçak kül darbeleri (yığın / lob yok)
for v in range(3):
    random.seed(200 + v)
    a = Yap()
    for k in range(5 + v):
        a0 = k / (5 + v) * math.tau + random.uniform(-0.3, 0.3); rr = random.uniform(0.35, 0.95); L = random.uniform(1.3, 2.1); yk = random.uniform(0.30, 0.52)
        yp = [Vector((math.cos(a0 + L * t) * (rr + 0.28 * t), math.sin(a0 + L * t) * (rr + 0.28 * t), yk * 0.8 + 0.10 * math.sin(t * 5 + k))) for t in [i / 11 for i in range(12)]]
        dg_ = random.uniform(0.5, 0.95)
        a.ekle(darbe(yp, lambda u, yk=yk: yk * math.sin(math.pi * min(1, u * 0.93 + 0.05)) ** 0.6 + 0.01,
                     lambda u, a0=a0, L=L, dg_=dg_: Vector((math.cos(a0 + L * u) * dg_, math.sin(a0 + L * u) * dg_, 1)), kavis=0.55, ton=0.36 + 0.09 * (k % 3), evre=random.random(), r_us=2.0, r0=0.12, kat=2.0))
    a.kur("kul_alt%d" % v)

# ---------------------------------------------------------------- 2) üst katlar: aralıklı, yatık virgül darbeleri
for v in range(2):
    random.seed(210 + v)
    u_ = Yap()
    for k in range(3):
        a0 = k * 2.1 + v; L = random.uniform(1.6, 2.4)
        yp = [Vector((math.cos(a0 + L * t) * (0.45 + 0.3 * t), math.sin(a0 + L * t) * (0.45 + 0.3 * t), 0.15 * k + 0.16 * math.sin(t * 4))) for t in [i / 10 for i in range(11)]]
        u_.ekle(darbe(yp, lambda u: 0.17 * math.sin(math.pi * min(1, u * 0.9 + 0.06)) ** 0.7 + 0.006, lambda u, a0=a0, L=L: Vector((math.cos(a0 + L * u), math.sin(a0 + L * u), 0.55)),
                      kavis=0.5, ton=0.6, evre=random.random(), r_us=1.6, r0=0.2, kat=1.5))
    u_.kur("kul_ust%d" % v)

# ---------------------------------------------------------------- 3) serpinti: ağızdan görüş hattına serilen kavisli kül bandı (6 m, +Y), soldan sağa süpürülür
random.seed(220)
sp = Yap()
for k in range(7):
    u = k / 6
    a = math.radians(-50 + 100 * u)
    c = Vector((math.sin(a) * (1.5 + 4.0 * u), math.cos(a) * (1.5 + 4.0 * u), 0.2 * math.sin(u * 5)))
    h = kutle("s", 0.4, -0.4, 0.35 + 0.35 * u, 0.55, loblar=5, kivrim=7, lob_guc=0.3, kiv_guc=0.1, gurultu=0.14, basik=0.75, evre=random.random(), m=10, n=6)
    donustur(h, (1.4, 1.0, 0.5), (0, 0, math.degrees(-a)), c)
    sp.ekle(h)
ust_acik(sp, -0.6, 0.6)
r_kanal(sp, lambda r, p: 0.3 + 0.3 * r)
sp.kur("serpinti")

# ---------------------------------------------------------------- 4) yerel kızarma: alçak, küçük kor öbeği + 3 kısa dil (F; kül içinde an be an parlar)
random.seed(230)
kz = Yap()
kb = kutle("k", 0.2, -0.2, 0.22, 0.9, loblar=4, lob_guc=0.2, gurultu=0.05, basik=0.7, m=8, n=5)
donustur(kb, (1, 1, 0.5), (90, 0, 0), (0, 0, 0.06))
kz.ekle(kb)
for k in range(3):
    a = k / 3 * math.tau
    p0 = Vector((math.cos(a) * 0.1, math.sin(a) * 0.1, 0.05))
    kz.ekle(tup([p0, p0 + Vector((0.03, 0, 0.15)), p0 + Vector((0.0, 0.03, 0.3))], lambda u: (0.07 * (1 - u) + 0.004, 0.06 * (1 - u) + 0.004), m=5, ton=0.6))
kz.kur("kizar")

disa_aktar(ID, {"kul": iz_dokusu(256, 20.0, koyu=(0.16, 0.22, 0.3), renk=(1.0, 0.95, 0.92))})
if "--onizle" in sys.argv:
    onizle2(ID, "K", yerlesim={"kul_alt0": (-2.5, 0, 0), "kul_alt1": (0, 0, 0), "kul_alt2": (2.5, 0, 0), "kul_ust0": (-1, 0.5, 1.3), "kul_ust1": (1.2, -0.3, 1.5), "serpinti": (0, -9, 0), "kizar": (0, 1.6, 0.2)},
            renkler={"kizar": "F"},
            acilar=[("capraz", (-7, 8, 4), (0, -1, 0.6), 11.0), ("yan", (-14, 0, 0.8), (0, 0, 0.8), 8.0), ("ust", (0, -4, 20), (0, -4, 0), 16.0)])
