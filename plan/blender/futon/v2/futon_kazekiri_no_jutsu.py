# Fūton: Kazekiri no Jutsu v2 (Fūton rehberi kart 022, palet B): temiz ön kenarlı tek yatay rüzgâr kesiti.
# Uzun hilal: orta hattı DÜZ, iki uçtaki ince kancalar geriye akar; arkasında koyu ince ikinci ağız ve kısa akım çizgileri.
# Hazırlık: kolun önünde kısa yatay süpürme yayı. Temas: yüzeyde tek uzun ince yarık çizgisi. Yelpaze modeli YOK.
# Çıkış: godot/data/fx_futon_kazekiri_no_jutsu.bin
import sys, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2")
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/futon/v2")
from v2_kit import basla, disa_aktar, Yap
from f21_30_yardim import *

basla(22)
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))


def kesit_yolu(yari, kanca, geri, n=30):
    """düz orta (|x| < yari) + uçlarda geriye kıvrılan kanca"""
    anah = [(-yari - kanca * 0.55, -geri, 0.0), (-yari - kanca * 0.35, -geri * 0.35, 0.0), (-yari, 0, 0), (0, 0.02, 0),
            (yari, 0, 0), (yari + kanca * 0.35, -geri * 0.35, 0.0), (yari + kanca * 0.55, -geri, 0.0)]
    return yumusak(anah, n)


# 1) ana kesit: ön kenar açık (G 1), ortası kalın, kancalar incelir (R uçlara doğru 1)
y = Yap()
pts = kesit_yolu(1.25, 0.9, 0.9)
y.ekle(serit(pts, lambda u: 0.34 * (1 - abs(2 * u - 1)) ** 0.35 + 0.012, yan=lambda i, u, t: t.cross(Z), r=lambda u: abs(2 * u - 1) ** 1.6, g=1.0, kama=0.1))
# ardında ince koyu ikinci ağız (dar dış çizgi), daha kısa
pts2 = [p + Vector((0, -0.32, 0.0)) for p in kesit_yolu(1.0, 0.6, 0.6, 24)]
y.ekle(serit(pts2, lambda u: 0.1 * (1 - abs(2 * u - 1)) ** 0.5 + 0.008, yan=lambda i, u, t: t.cross(Z), r=lambda u: abs(2 * u - 1) ** 1.4, g=0.1, kama=0.06, b=0.4))
y.kur("kesit")

# 2) arkada kısa akım çizgileri (kesitin ortasından geriye, düz)
y = Yap()
for k in range(4):
    x0 = (k - 1.5) * 0.55 + random.uniform(-0.1, 0.1)
    boy = random.uniform(1.6, 2.6)
    pts = [Vector((x0 * (1 - 0.15 * u), -0.45 - boy * u, 0.04 * math.sin(u * 5 + k))) for u in [i / 11 for i in range(12)]]
    y.ekle(serit(pts, lambda u: 0.06 * (1 - u) ** 0.5 + 0.008, yan=lambda i, u, t: t.cross(Z), r=lambda u: u, g=0.35, kama=0.08, uv_boy=2.0))
y.kur("iz")

# 3) hazırlık süpürmesi: kolun önünde soldan sağa yatay kısa yay (kök sağda = savuruşun sonu)
pts = yay((0, -0.2, 0), 1.0, math.radians(160), math.radians(20), 20, "z")
serit(pts, lambda u: 0.16 * math.sin(math.pi * u) ** 0.6 + 0.01, yan=lambda i, u, t: Z, r=lambda u: 1 - u, g=0.7, kama=0.15).kur("savur")

# 4) yüzeyde tek uzun ince yarık çizgisi (XY düzlemi = yüzey; Godot'ta +Y yüzey normali), hafif kırık
anah = [(-1.7, 0.05, 0), (-0.8, -0.03, 0), (0.1, 0.04, 0), (0.9, -0.02, 0), (1.7, 0.03, 0)]
pts = yumusak(anah, 26)
serit(pts, lambda u: 0.13 * (1 - abs(2 * u - 1)) ** 0.4 + 0.006, yan=lambda i, u, t: t.cross(Z), r=lambda u: abs(2 * u - 1) ** 1.5, g=0.15, kama=-0.05).kur("yarik")

disa_aktar("futon_kazekiri_no_jutsu")
if "--onizle" in sys.argv:
    onizle_f("futon_kazekiri_no_jutsu", "fB", yerlesim={"savur": (0, -4, 0), "yarik": (4, -4, 0)},
             acilar=[("ust", (0, -2, 14), (0, -1.99, 0), 9.0), ("capraz", (6, 6, 5), (0, -1, 0), 8.0)])
