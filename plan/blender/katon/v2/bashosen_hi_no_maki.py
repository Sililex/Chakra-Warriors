# Bashōsen: Hi no Maki v2 (Katon rehberi kart 09): yelpaze kanatlarından ayrılan TARAKLI alev cephesi.
# Parçalar (ayrı koleksiyon mantığı: sınır / hacim / artık iz ayrı):
#   serit   : yelpaze kenarından çıkan üç şerit, aynı yayda birleşir (elde, kısa ömürlü)
#   cephe   : 22 m genişliğinde yay biçimli cephe; alçak, hızlı ön kenar + yükselip geriye katlanan tarak dişleri
#   kivrim  : cephenin arkasında ağır akan alçak kıvrımlar (uzakta gizlenir)
#   kul     : son dişin döndüğü ince kül şeridi (K paleti)
#   doku "tarak": zeminde sıcak tarak izi (dişli yanık şeritleri)
# Eksen: Blender +Y = ilerleme yönü (Godot -Z). Cephe kökü y=0, x = -11..11.
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v2_kit import *

basla(9)
W = 11.0


def yay_y(x):
    """cephe yayı: ortası önde, kanatlar geride (yelpazenin savurduğu yay)"""
    return -0.018 * x * x


# ---------------------------------------------------------------- 1) cephe
c = Yap()
# alçak ön kenar: yay boyunca kalın, yassı taban bandı (en sıcak, en hızlı)
yol = [Vector((x, yay_y(x) + 0.9, 0.35 + 0.08 * math.sin(x * 1.3))) for x in [-W + i * (2 * W) / 33 for i in range(34)]]
c.ekle(tup(yol, lambda u: (0.55, 0.75 - 0.25 * abs(u - 0.5)), m=7, bas=0.55, ton=0.84, evre=0.1))
# tarak dişleri: kökten yukarı çıkıp geriye katlanan geniş, yassı diller; uzun / kısa sırayla (tarak ritmi)
N = 15
for k in range(N):
    x0 = -W + 0.6 + k * (2 * W - 1.2) / (N - 1) + random.uniform(-0.25, 0.25)
    uzun = k % 2 == 0
    boy = (5.4 if uzun else 3.6) * (1.0 - 0.35 * (abs(x0) / W) ** 2) * random.uniform(0.9, 1.1)
    ev = random.random()
    pts = []
    for i in range(10):
        u = i / 9
        # önce dik yükselir, sonra geriye (−Y) katlanır, uç hafif aşağı kıvrılır
        yy = yay_y(x0) + 0.6 - boy * 0.55 * u ** 1.6
        zz = 0.3 + boy * math.sin(min(1.0, u * 1.15) * math.pi * 0.5) - 0.6 * max(0.0, u - 0.75) * boy * 0.4
        xx = x0 + 0.25 * math.sin(u * 4 + ev * 6) * u
        pts.append(Vector((xx, yy, zz)))
    gen = random.uniform(0.75, 0.95)
    c.ekle(tup(pts, lambda u, gen=gen: (gen * (1 - u) ** 0.75 + 0.03, 0.3 * (1 - u) ** 0.9 + 0.02), m=6, bas=1.0, ton=0.6 if uzun else 0.52, evre=ev, dondur=0.4))
    if uzun:   # dişin ucunda ayrık sivri uç (tarağın kesik ucu)
        o = pts[6]
        y2 = egri(o, (pts[7] - pts[6]).normalized() + Vector((random.choice([-0.5, 0.5]), 0, 0.3)), boy * 0.32, 0.6, n=6, evre=ev)
        c.ekle(tup(y2, lambda u: (0.24 * (1 - u) + 0.01, 0.1 * (1 - u) + 0.01), m=5, bas=1.0, ton=0.46, kapa_bas=False))
c.kur("cephe")

# ---------------------------------------------------------------- 2) arka kıvrımlar (ağır, kızıl; yere yakın geriye yuvarlanır)
kv = Yap()
for k in range(12):
    x0 = -W + 1.0 + k * (2 * W - 2) / 11 + random.uniform(-0.3, 0.3)
    ev = random.random()
    pts = []
    for i in range(9):
        u = i / 8
        a = u * math.pi * 1.1
        # geriye yuvarlanan dalga: önce yukarı-geri, sonra aşağı dönüp yere yaslanır
        pts.append(Vector((x0 + 0.4 * math.sin(u * 3 + ev), yay_y(x0) - 1.2 - 2.4 * u, 0.25 + 1.3 * math.sin(a) + 0.2 * math.sin(u * 6 + ev * 4))))
    kv.ekle(tup(pts, lambda u: (1.25 * (1 - u) ** 0.6 + 0.05, 0.35 * (1 - u) ** 0.8 + 0.03), m=6, bas=1.0, ton=0.36, evre=ev, dondur=0.6))
kv.kur("kivrim")

# ---------------------------------------------------------------- 3) yelpaze şeritleri: üç kanat ucundan çıkar, 4 m'de aynı yayda birleşir
s = Yap()
for k in range(3):
    ax = (k - 1) * 0.55
    ev = random.random()
    pts = []
    for i in range(12):
        u = i / 11
        # kökte kanat ucunda ayrık, ileride yayın üstünde birleşir (x açılır, sonra yay boyunca yana yayılır)
        xx = ax * (1 - u) + (k - 1) * 7.5 * u ** 1.8
        pts.append(Vector((xx, 0.2 + 4.2 * u, 0.0 + 0.5 * math.sin(u * math.pi) - 0.9 * u + 0.15 * math.sin(u * 7 + ev * 5))))
    s.ekle(tup(pts, lambda u: (0.08 + 0.12 * u, 0.12 + 0.55 * math.sin(min(1, u * 1.2) * math.pi * 0.5) * (1 - 0.4 * u)), m=6, bas=1.0, ton=0.78 - k * 0.04, evre=ev, dondur=1.2))
s.kur("serit")

# ---------------------------------------------------------------- 4) kül şeridi (son diş incelir, kül olur)
kl = Yap()
yol = [Vector((x, yay_y(x) - 0.4 + 0.1 * math.sin(x * 2.1), 0.15 + 0.12 * abs(math.sin(x * 0.9)))) for x in [-W + i * (2 * W) / 29 for i in range(30)]]
kl.ekle(tup(yol, lambda u: (0.22, 0.32), m=5, bas=0.6, ton=0.5, evre=0.4))
for k in range(8):   # kopuk kül pulları
    x0 = random.uniform(-W, W)
    yol = egri(Vector((x0, yay_y(x0) - 0.4, 0.2)), Vector((random.uniform(-0.3, 0.3), -0.4, 1.0)).normalized(), random.uniform(0.6, 1.2), 0.5, n=5, evre=random.random())
    kl.ekle(tup(yol, lambda u: (0.08 * (1 - u) + 0.01, 0.14 * (1 - u) + 0.01), m=4, bas=1.0, ton=0.65))
kl.kur("kul")

# ---------------------------------------------------------------- tarak izi dokusu: ilerleme yönünde (doku v) uzanan dişli yanık şeritleri
S = 256
px = [0.0] * (S * S * 4)
DIS = 11
for yy_ in range(S):
    for xx in range(S):
        x = xx / S; z = yy_ / S
        i = (yy_ * S + xx) * 4
        f = x * DIS
        dis = f - math.floor(f)                        # dişin içindeki konum
        n2 = noise.noise(Vector((x * 9, z * 4, 2.2)))
        uz = 0.55 + 0.35 * noise.noise(Vector((math.floor(f) * 1.7, 0.5, 0.3)))   # her dişin kendi boyu
        gen = 0.32 * (1.0 - z / max(0.2, uz)) + 0.05 * n2  # diş uca doğru incelir
        kenar = min(x, 1 - x) * 8
        if z < uz and abs(dis - 0.5) < gen and kenar > 0.25:
            k = abs(dis - 0.5) / max(0.01, gen)
            ton = 0.05 if k < 0.5 else 0.12
            a = (0.9 if k < 0.7 else 0.65) * min(1.0, kenar)
            px[i:i + 4] = [ton * 1.3, ton * 0.85, ton * 0.6, a]
        elif z < 0.12 + 0.05 * n2 and kenar > 0.25:   # dişleri bağlayan taban yanığı
            px[i:i + 4] = [0.09, 0.06, 0.045, 0.85]
disa_aktar("bashosen_hi_no_maki", {"tarak": (S, px)})
if "--onizle" in sys.argv:
    def _kam(*a):   # önizleme kamerası: dik eksen yukarı (kitin varsayılanı bazı açılarda ters çeviriyor)
        cam = bpy.context.scene.camera
        f = cam.rotation_euler.to_matrix() @ Vector((0, 0, -1))
        cam.rotation_euler = f.to_track_quat('-Z', 'Y').to_euler()
    bpy.app.handlers.render_pre.append(_kam)
    onizle("bashosen_hi_no_maki", "F", yerlesim={"serit": (0, -9, 0), "kul": (0, -14, 0)}, renkler={"kul": "K", "kivrim": "F"},
           acilar=[("ust", (0, -5, 40), (0, -5, 0), 32.0), ("capraz", (16, 10, 7), (0, -2, 2), 26.0), ("on", (0, 25, 2.5), (0, 0, 2.5), 26.0)])
