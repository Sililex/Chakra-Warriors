# Suiton: Mizurappa v2 (Suiton rehberi kart 040, palet W): ağızdan borazan gibi yayılan alçak, dalgalı su örtüsü.
# boru: ağızdan yere uzanan akış (kök 0,0,0 = ağız, +Y boyunca 8 m; ağızda dar, yerde borazan gibi geniş). tepe: 7 m enli alçak örtü,
# önde sırtlar, iki yanı yukarı kıvrılır, ortası açık (kök yerde, +Y ileri). yarik: yol sonunda ikiye ayrılıp ayağa dökülen iki yarı.
# Çıkış: godot/data/fx_suiton_mizurappa.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from s3140_yardim import *

basla(40)

# ---------------------------------------------------------------- boru: borazan akışı
yol = [Vector((0.0, 8.0 * i / 15, -0.15 * math.sin(i / 15 * math.pi))) for i in range(16)]
def k_boru(u, a):
    r = 0.14 + 0.9 * u ** 2.2
    return (math.cos(a) * r * (1 + 0.6 * u), math.sin(a) * r * (1 - 0.45 * u) * (1 + 0.12 * math.sin(a * 5 + u * 12)))
govde(yol, k_boru, m=16, uc_bas=False, gfn=lambda u, a: 0.8 if math.sin(a * 5 + u * 12) > 0.85 else 0.0,
      afn=lambda u: 1.0 - 0.7 * u, rfn=lambda u: u).kur("boru")

# ---------------------------------------------------------------- tepe: kenarları kıvrık alçak örtü
def f_tepe(u, v):
    # u: arkadan (-3) öne (+1.2), v: soldan sağa
    s = v * 2 - 1
    x = s * 3.5
    yan = abs(s) ** 2.5                       # yanlar kıvrılır, orta açık
    y = -3.0 + 4.2 * u - 0.6 * yan * u
    on = sm((u - 0.55) / 0.35)
    z = (0.35 + 1.2 * yan) * math.sin(u * math.pi * 0.9) + 0.25 * on * (1 - abs(s)) * math.sin(x * 2.2) + 0.03
    if u > 0.85:
        z += 0.4 * yan * (u - 0.85) / 0.15
        x += s * 0.4 * (u - 0.85) / 0.15
    g = 0.85 if (u > 0.8 and (yan > 0.12 or math.sin(x * 2.2) > 0.4)) or (yan > 0.55 and u > 0.45) else 0.0
    return (Vector((x, y, z)), 0.2 + 0.6 * u, g, 1.0 - 0.6 * u - 0.2 * (1 - abs(s)))
kat(izgara(f_tepe, 14, 26, b=0.4), 0.12).kur("tepe")

# ---------------------------------------------------------------- yarik: ikiye ayrılan ve ayağa dökülen yarılar
yk = Y2()
for s_ in (-1, 1):
    def f_y(u, v, s_=s_):
        a = (v * 2 - 1)
        x = s_ * (0.8 + 2.4 * u) + a * 0.9 * (1 - 0.3 * u)
        y = 0.4 + 1.2 * u
        z = 2.0 * math.sin(u * math.pi) * (1 - 0.3 * abs(a)) * (1 - 0.6 * u) + 0.03
        return (Vector((x, y, z)), u, 0.85 if 0.3 < u < 0.6 and abs(a) < 0.5 else 0.0, 1.0 - 0.8 * u)
    yk.ekle(kat(izgara(f_y, 12, 10, b=0.5 + s_ * 0.2), 0.12))
yk.kur("yarik")

disa_aktar("suiton_mizurappa", {"islak": islak_doku(160, 29.1, uzun=1.6)})
if "--onizle" in sys.argv:
    onizle_su("suiton_mizurappa", "W", yerlesim={"boru": (-9, -2, 0), "yarik": (8, 0, 0)},
              acilar=[("capraz", (2, -12, 6), (0, 0, 0.6), 14.0), ("on", (0, 9, 2), (0, 0, 0.6), 12.0)])
