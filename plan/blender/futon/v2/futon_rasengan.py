# Fūton: Rasengan v2 (Fūton rehberi kart 016, palet R): ele bağlı, dışı rüzgâr lifli Rasengan (şuriken kanadı YOK).
# cekirdek: sıkı, burgulu bantlı chakra çekirdeği (yarıçap 0.2); lif0 / lif1: iki ayrı eksende çekirdeğin yüzeyini çapraz
# dolaşan uzun soluk lifler (Godot'ta farklı hız ve eksende döner); acil: temasta hedef üstünde açılıp içeri sarılan dört sarmal kol.
# Eksen: +Y ileri (Godot -Z), +Z yukarı. Çıkış godot/data/fx_futon_rasengan.bin
import sys, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/futon/v2")
from f11_20_yardim import *
from v2_kit import basla, disa_aktar

basla(16)
X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)

ob = kur(kutle_kure("cekirdek", 0.2, m=18, n=12, bant=3, burgu=1.2), "cekirdek")
ob["kutle"] = 1


def lifler(ad, eks_egim, n_lif, r, tur, evre):
    ls = []
    rot = Matrix.Rotation(eks_egim, 3, 'X')
    for k in range(n_lif):
        a0 = k / n_lif * math.tau + evre
        pts = []
        for i in range(30):
            u = i / 29
            th = 0.35 + (math.pi - 0.7) * u                     # kutuptan kutba değil: kutup yakınında açık kalır
            ph = a0 + tur * math.tau * u
            rr = r * (1.0 + 0.06 * math.sin(u * 9 + k))
            pts.append(rot @ V(math.sin(th) * math.cos(ph) * rr, math.sin(th) * math.sin(ph) * rr, math.cos(th) * rr))
        ls.append(serit(pts, lambda u: 0.045 * (1 - 0.4 * abs(2 * u - 1)), lambda i, u, t, pts=pts: pts[i].normalized().cross(t),
                        R=lambda u: abs(2 * u - 1) ** 1.5, G=lambda u, v: v, B=k / n_lif, nk=3))
    kur(birles(*ls), ad)


lifler("lif0", 0.0, 4, 0.27, 0.9, 0.0)
lifler("lif1", 1.15, 3, 0.31, -0.75, 0.6)

# ---------------------------------------------------------------- acil: XZ düzleminde (yüzü +Y) dışa açılıp içe kıvrılan dört kol
ac = []
for k in range(4):
    a0 = k / 4 * math.tau
    pts = []
    for i in range(22):
        u = i / 21
        a = a0 + 2.6 * u
        r = 0.15 + 0.85 * math.sin(u * math.pi * 0.85)          # dışa açılır, uçta içe sarılır
        pts.append(V(math.cos(a) * r, -0.25 * u, math.sin(a) * r))
    ac.append(serit(pts, lambda u: 0.16 * (1 - 0.7 * u), lambda i, u, t, pts=pts: V(pts[i].x, 0, pts[i].z).normalized(),
                    G=lambda u, v: v, B=k / 4, kama=0.12, nk=3))
kur(birles(*ac), "acil")

disa_aktar("futon_rasengan")
if "--onizle" in sys.argv:
    onizle_f("futon_rasengan", "fR", yerlesim={"acil": (2.0, 0, 0)},
             acilar=[("on", (0.8, -6, 0.3), (0.8, 0, 0), 3.2), ("yakin", (0.6, -1.4, 0.8), (0, 0, 0), 1.0), ("ust", (2.0, 0, 5), (2.0, 0, 0), 2.4)])
