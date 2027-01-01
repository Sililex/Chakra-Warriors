# Fūton rehberi 066 · Fūton: Sasandan — yelpaze halinde sert kum bilyeleri (palet S).
# +Y uçuş yönü.
#   bilye       : rüzgârla sıkıştırılmış kum bilyesi; önü sivri ve keskin, arkası yuvarlak (0.36 m), üst-ön açık, alt-arka koyu bant
#   tas_iz      : bilyenin arkasında kısa dağınık granül izi (18 küçük kırık tane, koni içinde, -Y) — ayrı kök
#   tas_sicrama : yüzeye çarpan tanelerin geri sıçradığı küçük koni (14 tane, +Z normal yönünde açılır)
#   odak        : hazırlıkta kum tanelerinin sıkıştığı küçük koyu odak (birim yarıçap, pürüzlü)
#   nefes       : ağızdan yelpaze açılan beş kısa kum akımı (6 m)
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/futon/v2")
from f61_70_yardim import *
from v2_kit import basla, disa_aktar

ID = "futon_sasandan"
basla(66)

# bilye: enlem boyunca profil — önde sivri uç, arkada dolgun
y = Yap()
m, n = 14, 10
hk = []
for i in range(n + 1):
    s = i / n                            # 0 arka, 1 ön uç
    yy = -0.12 + 0.36 * s
    r = 0.13 * math.sin(math.pi / 2 * s / 0.62) ** 0.7 if s < 0.62 else 0.13 * (1 - (s - 0.62) / 0.38) ** 1.3
    sat = []
    for j in range(m):
        a = math.tau * j / m
        p = V(math.cos(a) * r, yy, math.sin(a) * r * 0.9)
        ton = 0.45 + 0.35 * s + 0.12 * math.sin(a)
        sat.append(y.nokta(p, 0.05, 0.3, ton, (j / m, s)))
    hk.append(sat)
for i in range(n):
    for j in range(m):
        y.F.append((hk[i][j], hk[i][(j + 1) % m], hk[i + 1][(j + 1) % m], hk[i + 1][j]))
kur(y, "bilye")


def tane(merkez, boy, ton, evre):
    """düzensiz küçük kırık tane (4 köşeli, temiz geniş yüzler)"""
    z = Yap()
    q = Matrix.Rotation(evre * 7.0, 3, 'Z') @ Matrix.Rotation(evre * 3.0, 3, 'X')
    ks = [V(1, 0, -0.5), V(-0.6, 0.8, -0.4), V(-0.5, -0.9, -0.3), V(0.1, 0.0, 1.0)]
    ids = [z.nokta(merkez + q @ (k * boy), 0.05, evre, ton + 0.1 * k.z, (0, 0)) for k in ks]
    for f in [(0, 1, 2), (0, 3, 1), (1, 3, 2), (2, 3, 0)]:
        z.F.append(tuple(ids[i] for i in f))
    return z


random.seed(66)
iz = [tane(V(random.gauss(0, 0.05 + 0.08 * s), -0.15 - 1.1 * s, random.gauss(0, 0.04 + 0.06 * s)), 0.025 + 0.025 * random.random(),
           0.35 + 0.4 * random.random(), random.random()) for s in [random.random() for _ in range(18)]]
kur(birles(*iz), "tas_iz", sert=True)

sc = []
for k in range(14):
    a = random.random() * math.tau
    h = random.random()
    sc.append(tane(V(math.cos(a) * (0.05 + 0.3 * h), math.sin(a) * (0.05 + 0.3 * h), 0.05 + 0.45 * h), 0.03 + 0.03 * random.random(),
                   0.3 + 0.4 * random.random(), random.random()))
kur(birles(*sc), "tas_sicrama", sert=True)

od = kure_kutle(1.0, m=12, n=8, ton=lambda la, lo: 0.25 + 0.15 * math.sin(lo * 3 + la * 2), r_fn=lambda la, lo: 0.05, puruz=0.18, evre=0.4)
kur(od, "odak")

nf = []
for k in range(5):
    a = math.radians(-14 + 7 * k)
    yol = [V(math.sin(a) * (0.4 + 6.0 * u), math.cos(a) * (0.4 + 6.0 * u), 0.3 * math.sin(math.pi * u)) for u in [i / 15 for i in range(16)]]
    nf.append(serit(yol, lambda u: 0.12 + 0.35 * u, yukari=V(0, 0, 1), kama=0.25, G=0.6, B=k / 5, uvx=1.0))
kur(birles(*nf), "nefes")

disa_aktar(ID)
if "--onizle" in sys.argv:
    SP = ["76543D", "B88E5E", "E9CF98"]
    T = ["E9CF98", "B88E5E", "76543D"]
    onizle(ID, {"bilye": ("ton", T), "tas_iz": ("ton", T), "tas_sicrama": ("ton", T), "odak": ("ton", T), "nefes": ("akim", SP)},
           yerlesim={"tas_sicrama": (1.2, 0, 0), "odak": (-1.2, 0, 0), "nefes": (0, 1.5, 0)},
           acilar=[("yakin", (2.0, -2.0, 1.2), (0, -0.4, 0), 3.0), ("ust", (0, 3, 12), (0, 3, 0), 9.0)])
