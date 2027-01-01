# Uramiame v2 (Suiton rehberi kart 093): koyu alçak buluttan süren keskin yağmur. Palet K.
# Parçalar: bulut_a / bulut_b (tabanı düz, kenarları kırık iki yarı; birlikte tek bulut, sonunda yarılıp ayrılır; gerçek boy 17 m)
# · cizgi (iğne gibi ince yağmur çizgisi, Godot +Y boyunca 1.6 m; parçacık) · kisa (ikinci tabakanın kısa çizgisi) · tac (yerde kısa taç)
# · islak dokusu (alan gölü). Çıkış: godot/data/fx_uramiame.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from s091_yardim import *

basla(93)


def yari(cx, ev, R=6.2, H=2.3):
    rnd = random.Random(int(ev * 100))
    puf = [(rnd.uniform(-0.75, 0.75) * R, rnd.uniform(-0.7, 0.7) * R, rnd.uniform(1.6, 2.8), rnd.uniform(0.6, 1.2)) for _ in range(8)]

    def kabar(x, y):
        return max(math.exp(-((x - px) ** 2 + (y - py) ** 2) / (sr * sr)) * a for px, py, sr, a in puf)

    def fn(u, v):
        a = v * math.tau
        rr = math.sin(math.pi * u) ** 0.45
        kir = 1.0 + 0.14 * n3(math.cos(a) * 1.8, math.sin(a) * 1.8, ev) + 0.1 * max(0.0, math.sin(a * 9 + ev * 4)) ** 8 - 0.12 * max(0.0, math.sin(a * 5 + ev)) ** 12
        x = math.cos(a) * R * rr * kir * 1.12
        y = math.sin(a) * R * rr * kir
        if u < 0.5:
            kb = kabar(x, y)
            lob = 0.35 + 1.1 * kb + 0.12 * n3(x * 0.9, y * 0.9, ev + 7.0)
            z = H * math.cos(math.pi * u) ** 0.5 * lob
        else:
            z = -0.12 - 0.15 * n3(x * 0.5, y * 0.5, ev) * (1 - rr)      # düz taban, hafif sarkıntı
        g = 0.0
        if 0.05 < u < 0.4 and kabar(x, y) > 0.55 and n3((x + cx) * 0.6, y * 0.6, ev + 11.0) > 0.0:
            g = 0.7                                                     # üstte seyrek açık katlar
        return Vector((x + cx, y, z)), rr * 0.3, g, ev % 1.0, 1.0 - 0.75 * rr ** 2
    return yuzey(fn, 18, 30)


yari(-2.9, 1.3).kur("bulut_a")
yari(2.9, 4.7, 5.8, 2.0).kur("bulut_b")

# yağmur çizgisi: Blender Z (Godot +Y) boyunca, alt ucu sivri (düşüş yönü), üstü incelen kuyruk
cz = boru([Vector((0, 0, -0.8)), Vector((0, 0, 0.0)), Vector((0, 0, 0.8))], lambda u: 0.035 * math.sin(math.pi * min(1.0, u * 1.25)) ** 0.5 + 0.004,
          nu=6, nv=5, foam=lambda u, v: 0.75 if u < 0.25 else 0.0, faz=0.2)
cz.kur("cizgi")
kz = boru([Vector((0, 0, -0.35)), Vector((0, 0, 0.0)), Vector((0, 0, 0.35))], lambda u: 0.03 * math.sin(math.pi * min(1.0, u * 1.25)) ** 0.5 + 0.004,
          nu=5, nv=5, foam=lambda u, v: 0.0, faz=0.6)
kz.kur("kisa")


# yerde kısa taç (yarıçap ~0.35): düşen damla değince açılır
def tac(u, v):
    a = v * math.tau
    dis = max(0.0, math.cos(a * 6 + 0.5)) ** 3
    h = (0.12 + 0.3 * dis) * u
    r = 0.18 + 0.2 * u ** 1.5
    return Vector((math.cos(a) * r, math.sin(a) * r, h)), u, 0.8 if u > 0.6 else 0.0, 0.5, 1.0 - 0.7 * u


tc = yuzey(tac, 4, 18, kapali=True, kutup=False)
tc.kur("tac")

disa_aktar("uramiame", {"islak": islak_doku(256, 9.3, golcuk=True)})
if "--onizle" in sys.argv:
    onizle_su("uramiame", "sK", yerlesim={"cizgi": (0, -9, 0), "kisa": (1, -9, 0), "tac": (3, -9, 0)},
              acilar=[("yan", (0, -40, 4), (0, 0, 0.5), 22.0), ("capraz", (20, -20, 14), (0, 0, 0), 24.0), ("alt", (0, -6, -25), (0, 0, 0), 22.0)])
