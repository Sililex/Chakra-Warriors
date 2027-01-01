# Fūton: Mugen Sajin Daitoppa v2 (Fūton rehberi kart 024, palet S): kalın kum önü taşıyan dev hava patlaması.
# Hazırlık: zeminden kullanıcıya akan ince kum damarları. Cephe: yarım kum duvarı (Godot'ta aynalanıp iki yarı): altta iri koyu
# yumrular, üstte açık kum tepeleri öne kıvrılır; arkasında hava çizgileri; yana savrulan kum yayları. Merkez koridoru iki yarının
# ayrılmasıyla açılır. Çıkış: godot/data/fx_futon_mugen_sajin_daitoppa.bin
import sys, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2")
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/futon/v2")
from v2_kit import basla, disa_aktar, Yap
from f21_30_yardim import *

basla(24)
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))


def kabarcik(y, c, rx, ry, rz, hmax, m=9, n=5, one=0.0):
    """yuvarlak kum kabarcığı (taban kesik); one: üst kısmı öne (+Y) kıvrılır. B = yükseklik tonu"""
    halka = []
    for i in range(n + 1):
        el = -0.4 + (math.pi / 2 + 0.4) * i / n
        hk = []
        for j in range(m):
            a = j / m * math.tau
            p = Vector((c.x + math.cos(a) * math.cos(el) * rx, c.y + math.sin(a) * math.cos(el) * ry, c.z + math.sin(el) * rz))
            p.z = max(p.z, 0.0)
            hv = min(1.0, p.z / hmax)
            p.y += one * hv * hv
            hk.append(y.nokta(p, 0.45 * hv ** 1.6, random.random() * 0.1, 0.22 + 0.72 * hv ** 0.9, (j / m, i / n)))
        halka.append(hk)
    for i in range(n):
        for j in range(m):
            y.F.append((halka[i][j], halka[i][(j + 1) % m], halka[i + 1][(j + 1) % m], halka[i + 1][j]))
    hv = min(1.0, (c.z + rz) / hmax)
    tp = y.nokta(c + Vector((0, one * hv * hv, rz)), 0.45 * hv ** 1.6, 0.0, 0.22 + 0.72 * hv ** 0.9, (0.5, 1.0))
    for j in range(m):
        y.F.append((halka[n][j], halka[n][(j + 1) % m], tp))


# 1) yarım cephe (x 0.4 .. 4.2): altta iri koyu yumrular, üstte küçülen açık tepeler öne kıvrılır
y = Yap()
H = 2.6
for k in range(5):
    x = 0.7 + k * 0.85 + random.uniform(-0.1, 0.1)
    s = 1.0 - k * 0.1
    kabarcik(y, Vector((x, random.uniform(-0.2, 0.2), 0.0)), 0.75 * s, 0.7 * s, 1.0 * s, H)
for k in range(4):
    x = 0.9 + k * 0.95 + random.uniform(-0.15, 0.15)
    s = 1.0 - k * 0.12
    kabarcik(y, Vector((x, 0.15, 1.05 * s)), 0.6 * s, 0.55 * s, 0.75 * s, H, one=0.5)
for k in range(3):
    x = 1.0 + k * 1.1 + random.uniform(-0.15, 0.15)
    kabarcik(y, Vector((x, 0.35, 1.75 - k * 0.25)), 0.38, 0.36, 0.45, H, m=8, n=5, one=0.7)
y.kur("kum_cephe")

# 2) zeminden kullanıcıya çekilen ince kum damarları (uç = kullanıcı, kök = ileri zeminde); yerde yatar
y = Yap()
for k in range(8):
    a = math.radians(-55 + 110 * k / 7) + random.uniform(-0.06, 0.06)
    boy = random.uniform(5.0, 7.5)
    pts = []
    for i in range(14):
        u = i / 13
        r = boy * (1 - u) + 0.4
        aa = a + 0.25 * math.sin(u * 3 + k)
        pts.append(Vector((math.sin(aa) * r, math.cos(aa) * r, 0.05 + 0.25 * u * u)))
    y.ekle(serit(pts, lambda u: 0.16 * (1 - u) ** 0.4 + 0.01, yan=lambda i, u, t: t.cross(Z), r=lambda u: u, g=0.25, kama=0.2, uv_boy=2.0))
y.kur("damar")

# 3) cephenin ardında hava çizgileri (yarım; geri uzanır, hafif yükselir)
y = Yap()
for k in range(5):
    x = 0.5 + k * 0.8
    z = 0.6 + (k % 3) * 0.55
    boy = random.uniform(2.5, 4.0)
    pts = [Vector((x + 0.2 * math.sin(u * 4 + k), -0.6 - boy * u, z + 0.25 * math.sin(u * 3 + k))) for u in [i / 11 for i in range(12)]]
    y.ekle(serit(pts, lambda u: 0.12 * (1 - u) ** 0.5 + 0.01, yan=lambda i, u, t: Z, r=lambda u: u, g=0.7, kama=0.1, uv_boy=2.0))
y.kur("hava")

# 4) yana savrulan kum yayları (yarım): cephenin dış ucundan dışa-geri kıvrılır
y = Yap()
for k in range(3):
    z = 0.3 + k * 0.6
    pts = [Vector((3.8 + 2.6 * u, -1.4 * u * u + 0.3, z + 0.5 * math.sin(u * math.pi))) for u in [i / 13 for i in range(14)]]
    y.ekle(serit(pts, lambda u: 0.35 * (1 - u) ** 0.6 + 0.02, yan=lambda i, u, t: Z, r=lambda u: u, g=0.4, kama=0.2, uv_boy=1.5))
y.kur("yan")

disa_aktar("futon_mugen_sajin_daitoppa")
if "--onizle" in sys.argv:
    onizle_f("futon_mugen_sajin_daitoppa", "fS", yerlesim={"damar": (0, -10, 0)},
             renkler={"hava": "fH"},
             acilar=[("on", (2, 12, 2), (2, 0, 1.2), 9.0), ("capraz", (10, 8, 7), (2, -1, 0.5), 12.0), ("ust", (0, -5, 16), (0, -4.99, 0), 16.0)])
