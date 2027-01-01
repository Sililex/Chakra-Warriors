# Fūton: Fūjin no Jutsu v2 (Fūton rehberi kart 023, palet S): ağızdan yere inen dar toz jeti → iki yana yığılan koyu, opak toz
# lobları (karnabahar öbekleri, alt koyu / üst açık keskin bantlı) → üstte ince gri duman şeritleri. Saydam sis YOK: görüşü opak
# öbekler kapatır; akış kesilince öbekler yere oturur (üstten erir), üst şeritler yana açılır.
# Çıkış: godot/data/fx_futon_fujin_no_jutsu.bin
import sys, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2")
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/futon/v2")
from v2_kit import basla, disa_aktar, Yap, nesne
from f21_30_yardim import *

basla(23)
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))


def obek(ad, R0, H, tepe, tohum, m=10, n=7):
    """Toz öbeği = birbirine gömülü yuvarlak kabarcıklar (karnabahar silüeti): tabanda geniş ikisi, üstte küçülenler.
    R = yükseklik oranı * 0.4 (tepeden erir), B = ton (alt koyu → üst açık)."""
    random.seed(tohum)
    y = Yap()
    kab = [(Vector((0.35 * R0, 0, 0)), R0 * 0.75), (Vector((-0.4 * R0, 0.15 * R0, 0)), R0 * 0.7)]
    for k in range(tepe - 2):
        a = random.uniform(0, math.tau)
        h = (k + 1) / (tepe - 1)
        rr = R0 * (0.62 - 0.28 * h) * random.uniform(0.85, 1.1)
        kab.append((Vector((math.cos(a) * R0 * 0.55 * (1 - h * 0.6), math.sin(a) * R0 * 0.45 * (1 - h * 0.6), H * 0.75 * h)), rr))
    for (c, rr) in kab:
        halka = []
        for i in range(n + 1):
            el = -0.35 + (math.pi / 2 + 0.35) * i / n
            hk = []
            for j in range(m):
                a = j / m * math.tau
                p = c + Vector((math.cos(a) * math.cos(el) * rr, math.sin(a) * math.cos(el) * rr, math.sin(el) * rr * 0.9))
                p.z = max(p.z, 0.0)
                hv = min(1.0, p.z / (H * 1.1))
                hk.append(y.nokta(p, 0.4 * hv ** 1.5, random.random() * 0.1, 0.25 + 0.68 * hv ** 0.8, (j / m, i / n)))
            halka.append(hk)
        for i in range(n):
            for j in range(m):
                y.F.append((halka[i][j], halka[i][(j + 1) % m], halka[i + 1][(j + 1) % m], halka[i + 1][j]))
        hv = min(1.0, (c.z + rr * 0.9) / (H * 1.1))
        tp = y.nokta(c + Vector((0, 0, rr * 0.9)), 0.4 * hv ** 1.5, 0.0, 0.25 + 0.68 * hv ** 0.8, (0.5, 1.0))
        for j in range(m):
            y.F.append((halka[n][j], halka[n][(j + 1) % m], tp))
    return y


# 1) dar jet: ağızdan öne-aşağı inen 6 ince şerit (kök ağızda; uzunluk 1 birim = Godot'ta mesafeye ölçeklenir, -Z boyunca 0..8 m)
y = Yap()
for k in range(6):
    a = k / 6 * math.tau
    pts = []
    for i in range(18):
        u = i / 17
        rr = 0.12 + 0.55 * u ** 1.4
        pts.append(Vector((math.cos(a + u * 1.6) * rr, 8.0 * u, -1.45 * u ** 1.3 + math.sin(a + u * 1.6) * rr * 0.6)))
    y.ekle(serit(pts, lambda u: 0.1 + 0.22 * u, r=lambda u: u * 0.85, g=0.3, kama=0.15, uv_boy=3.0))
y.kur("jet")

# 2) toz öbekleri: üç çeşit (Godot'ta 7 kopya, iki yana yığılır)
for k in range(3):
    obek("kum_obek%d" % k, [1.3, 1.1, 1.5][k], [1.5, 1.7, 1.3][k], [6, 7, 5][k], 40 + k).kur("kum_obek%d" % k)

# 3) üstte ince gri duman şeritleri: geniş yatay, yana açılan (kök merkezde, uçlar yanlara)
y = Yap()
for k in range(5):
    s = -1 if k % 2 else 1
    z0 = 2.0 + k * 0.35
    pts = [Vector((s * (0.3 + 4.2 * u), 0.6 * math.sin(u * 3 + k) + (k - 2) * 0.5, z0 + 0.5 * math.sin(u * math.pi))) for u in [i / 15 for i in range(16)]]
    y.ekle(serit(pts, lambda u: 0.55 * (1 - u) ** 0.5 + 0.04, yan=lambda i, u, t: Y, r=lambda u: u, g=0.15, kama=0.12, uv_boy=1.5))
y.kur("perde")

disa_aktar("futon_fujin_no_jutsu")
if "--onizle" in sys.argv:
    onizle_f("futon_fujin_no_jutsu", "fS",
             yerlesim={"kum_obek0": (-2.2, 9, 0), "kum_obek1": (0.3, 10.5, 0), "kum_obek2": (2.4, 9.4, 0), "perde": (0, 9.5, 0)},
             acilar=[("yan", (-14, 4, 2), (0, 4, 1), 14.0), ("capraz", (-9, -4, 8), (0, 7, 0.5), 14.0)],
             renkler={"perde": ["C9C3B8", "8E8880", "5E5A55"]})
