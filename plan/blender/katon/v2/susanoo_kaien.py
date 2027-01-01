# Susanoo: Kaien v2 (Katon rehberi kart 36, palet F): matkap mızrağın oluklarında dönen kırmızı ateş.
# Mızrağın kendisi Susanoo'nun kendi matkabı (oyunda Susanoo sistemi); burada yalnız ateş: matkabın sarmal oluğunu (3.5 tur, Susanoo._drill ile
# aynı eğri) izleyen ince alev şeridi + oluğun YALNIZ GERİDEKİ yüzünden (dönüşün tersine ve tabana doğru) savrulan diller; uç net (son %20 boş).
# spiral = her gerçek darbede uçta açılan küçük spiral kor çıkışı (+Y ileri). Çıkış: godot/data/fx_susanoo_kaien.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v2_kit import *
from yanik_doku import onizle2 as onizle

basla(36)
L, R0 = 2.6, 0.34


def G2B(x, y, z):   # Godot (x, y, z) -> Blender
    return Vector((x, -z, y))


def oluk(t, ek=0.0):
    a = t * math.tau * 3.5
    rad = R0 * (1 - 0.76 * t) if t < 0.5 else R0 * 1.24 * (1 - t)
    rad += ek
    return (-math.sin(a) * rad, -math.cos(a) * rad, -L * t), rad, a


# ---------------------------------------------------------------- 1) oluk şeridi + geride kalan yüzden savrulan diller (matkapla birlikte döner)
s = Yap()
pts = [G2B(*oluk(0.02 + 0.78 * i / 60, 0.02)[0]) for i in range(61)]
s.ekle(tup(pts, lambda u: (0.045 * (1 - 0.6 * u) + 0.01, 0.03 * (1 - 0.6 * u) + 0.008), m=4, bas=1.0, ton=0.7, dondur=0.0))
for j in range(24):
    t = 0.04 + 0.74 * j / 23 + random.uniform(-0.01, 0.01)
    (gx, gy, gz), rad, a = oluk(t, 0.015)
    trail = Vector((gy, -gx, 0)).normalized()          # dönüşün (+Z ekseni, x→y) tersi
    out = Vector((gx, gy, 0)).normalized()
    d = (trail * 0.85 + Vector((0, 0, 1)) * 0.55 + out * 0.35).normalized()
    boy = random.uniform(0.3, 0.5) * (1.0 - 0.55 * t)
    p0 = Vector((gx, gy, gz))
    yol = []
    for i in range(6):
        u = i / 5
        q = p0 + d * boy * u + out * 0.08 * u * u + Vector((0, 0, 1)) * 0.1 * u * u
        yol.append(G2B(q.x, q.y, q.z))
    kal = 0.07 * (1.0 - 0.5 * t)
    s.ekle(tup(yol, lambda u, kal=kal: (kal * (1 - u) ** 0.8 + 0.004, kal * 0.6 * (1 - u) ** 0.8 + 0.004), m=4, bas=1.0, ton=random.uniform(0.5, 0.68)))
s.kur("sarmal")

# ---------------------------------------------------------------- 2) spiral kor çıkışı: uç ekseni (+Y) çevresinde dışa sarmallanan altı dil
p = Yap()
for j in range(6):
    a0 = j / 6 * math.tau
    yol = []
    for i in range(8):
        u = i / 7
        a = a0 + u * 2.2
        r = 0.05 + 0.75 * u
        yol.append(Vector((math.cos(a) * r, 0.25 * u - 0.15 * u * u, math.sin(a) * r)))
    p.ekle(tup(yol, lambda u: (0.11 * (1 - u) ** 0.8 + 0.005, 0.06 * (1 - u) ** 0.8 + 0.004), m=5, bas=1.0, ton=0.75))
p.kur("spiral")

disa_aktar("susanoo_kaien")
if "--onizle" in sys.argv:
    onizle("susanoo_kaien", "F", yerlesim={"spiral": (2.0, 1.3, 0)},
           acilar=[("yan", (0, 1.3, 8), (0.6, 1.3, 0), 3.6), ("on", (0, 6, 0.1), (0, 0, 0), 1.6), ("capraz", (-3, 3.5, 2.5), (0.3, 1.3, 0), 3.6)])
