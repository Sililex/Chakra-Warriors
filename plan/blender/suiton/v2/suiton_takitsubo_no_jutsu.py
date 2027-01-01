# Suiton: Takitsubo no Jutsu v2 (Suiton rehberi kart 047): zeminden taşıp kenara doğru süpüren yapay şelale (palet W).
# kaynak: yerde düzensiz, kabaran, yer yer kopuk kaynak halkası (r ~2.6); fiskiran: yukarı fışkıran kalın, loblu sütun (r 1.6, 6 m, tepe dudağı köpüklü);
# perde: tepeden dışa kıvrılıp dökülen 6 kalın perde, aralarında hava boşlukları (A üstten alta: Godot'ta yukarıdan aşağı dökülür);
# supurme: dipte yatay süpüren alçak sırt (r 1); sis: dipte alçak, kesik sis öbekleri (K). Çıkış: godot/data/fx_suiton_takitsubo_no_jutsu.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from s41_yardim import *

basla(47)


def kaynak(u, v):
    a = v * math.tau
    s = u * math.pi
    R = 2.6 + 0.35 * noise.noise(Vector((math.cos(a) * 1.3, math.sin(a) * 1.3, 0.4))) + 0.15 * math.sin(a * 5)
    rr = R + 0.55 * (0.5 - math.cos(s) * 0.5) - 0.25
    z = math.sin(s) * (0.35 + 0.2 * noise.noise(Vector((math.cos(a) * 3, math.sin(a) * 3, 1.1))))
    A = 0.55 + 0.6 * noise.noise(Vector((math.cos(a) * 2.2, math.sin(a) * 2.2, 5.0))) if 0.2 < u < 0.8 else 1.0
    return Vector((math.cos(a) * rr, math.sin(a) * rr, z)), u, (0.8 if 0.4 < u < 0.6 else 0.0), 0.5, max(0.0, min(1.0, A))
yuzey(kaynak, 6, 40, kutup=False).kur("kaynak")


def fiskiran(u, v):
    a = v * math.tau
    # u: 0 dip → 1 tepe (tepe dudağı dışa açılır)
    h = 6.0 * u
    r = 1.6 * (1.0 - 0.25 * u) * (1.0 + 0.12 * math.sin(a * 5 + u * 6) + 0.08 * noise.noise(Vector((math.cos(a) * 2, math.sin(a) * 2, u * 3))))
    if u > 0.85:
        r += (u - 0.85) / 0.15 * 0.9
        h -= ((u - 0.85) / 0.15) ** 2 * 0.6
    g = 0.85 if u > 0.86 else (0.7 if math.sin(a * 5 + u * 6) > 0.85 else 0.0)
    return Vector((math.cos(a) * r, math.sin(a) * r, h)), u, g, 0.5, 1.0 - 0.7 * u
yuzey(fiskiran, 16, 28, kutup=False).kur("fiskiran")

# perdeler: tepeden (r 1.9, z 5.6) dışa kıvrılıp aşağı (r 3.5, z 0); kalın, aralarında boşluk
pd = Y()
for k in range(6):
    a0 = k / 6 * math.tau + random.uniform(-0.1, 0.1)
    gen_a = random.uniform(0.55, 0.75)        # her perde ~35-43 derece; aralarda boşluk
    def perde(u, v, a0=a0, gen_a=gen_a, ev=random.random()):
        # u: 0 tepe → 1 dip ; v: perde genişliği
        a = a0 + (v - 0.5) * gen_a
        s = u
        r = 1.9 + 1.0 * math.sin(min(1.0, s * 2.0) * math.pi * 0.5) + 0.6 * s * s + 0.12 * math.sin(v * 9 + ev * 6) * s
        z = 5.6 * (1 - s) + 0.45 * math.sin(min(1.0, s * 2.5) * math.pi) - 0.05
        z = max(z, 0.02)
        kal = 0.18 * (1 - 0.5 * s)
        p = Vector((math.cos(a) * r, math.sin(a) * r, z))
        kenar = abs(v - 0.5) * 2
        g = 0.85 if (s < 0.08 or kenar > 0.82 or s > 0.9) else 0.0
        return p, s, g, ev, 1.0 - s
    sh = yuzey(perde, 14, 8, kutup=False, acik_v=True)
    pd.ekle(sh)
pd.kur("perde")


def supurme(u, v):
    a = v * math.tau
    s = u * math.pi
    rr = 1.0 + 0.14 * (0.5 - math.cos(s) * 0.5) + 0.03 * math.sin(a * 7)
    z = math.sin(s) ** 1.3 * 0.12 * (1 + 0.35 * noise.noise(Vector((math.cos(a) * 3, math.sin(a) * 3, 0.5))))
    g = 0.85 if 0.4 < u < 0.7 else 0.0
    return Vector((math.cos(a) * rr, math.sin(a) * rr, z)), u, g, 0.5, 1.0
yuzey(supurme, 6, 44, kutup=False).kur("supurme")

# sis: dipte 8 alçak, yassı, kesik kenarlı öbek (halka üzerinde)
ss = Y()
for k in range(8):
    a0 = k / 8 * math.tau + random.uniform(-0.15, 0.15)
    c0 = Vector((math.cos(a0) * 3.6, math.sin(a0) * 3.6, 0.35))
    R = random.uniform(0.45, 0.7)
    ev = random.random()
    def obek(u, v, c0=c0, R=R, ev=ev):
        a = v * math.tau
        th = u * math.pi
        n = Vector((math.sin(th) * math.cos(a), math.sin(th) * math.sin(a), math.cos(th)))
        r = R * (1 + 0.2 * noise.noise(n * 1.7 + Vector((ev * 9, 0, 0))))
        p = c0 + Vector((n.x * r * 1.4, n.y * r * 1.4, n.z * r * 0.6))
        return p, u, 0.0, ev, 0.5 + 0.5 * (1 - u)
    ss.ekle(yuzey(obek, 6, 8))
ss.kur("sis")

disa_aktar("suiton_takitsubo_no_jutsu")
if "--onizle" in sys.argv:
    onizle_su("suiton_takitsubo_no_jutsu", "W", yerlesim={"kaynak": (-8, 0, 0), "supurme": (8, 0, 0), "sis": (8, -6, 0)},
              renkler={"sis": "K"},
              acilar=[("yan", (0.5, -20, 4), (0, 0, 2.8), 22.0), ("capraz", (-12, -12, 10), (0, 0, 2), 14.0)])
